from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local(iri: str) -> str:
    return iri.split(":", 1)[1]


def as_list(value):
    return value if isinstance(value, list) else [value]


def decision_relevant(risk_export: Path) -> set[str]:
    graph = json.loads(risk_export.read_text(encoding="utf-8"))["@graph"]
    traits: set[str] = set()
    for node in graph:
        if node.get("@type") == "csro:ContainerAttackTechnique":
            traits |= {local(x["@id"]) for x in as_list(node["csro:requiresTrait"])}
        if node.get("@type") == "csro:ContainerSecurityAssumption":
            for key in ("csro:isVerifiableBy", "csro:isVerifiableByAbsence"):
                if key in node:
                    traits |= {local(x["@id"]) for x in as_list(node[key])}
    return traits


def pct(numerator: int, denominator: int) -> str:
    return f"{numerator}/{denominator} ({100 * numerator / denominator:.1f}%)" if denominator else f"{numerator}/0"


def score(oracle_dir: Path, results_path: Path, mapping_path: Path, risk_export: Path, vocabulary_path: Path, output: Path, image_id: str) -> None:
    cases = json.loads((oracle_dir / "expected_traits.json").read_text(encoding="utf-8"))
    results = json.loads(results_path.read_text(encoding="utf-8"))
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    rename = mapping["renames_oracle_to_tool"]
    oracle_only = set(mapping["oracle_traits_without_tool_counterpart"])
    vocabulary = {
        rename.get(t, t)
        for t in re.findall(r"^\| `([^`]+)` \|", vocabulary_path.read_text(encoding="utf-8"), re.M)
        if t not in oracle_only
    }
    relevant = decision_relevant(risk_export)
    supported = set()
    for entry in results.values():
        for traits in (entry["traits_by_service"] or {}).values():
            supported |= set(traits)
    outside_counts = collections.Counter()

    per_case = {}
    per_trait = collections.defaultdict(lambda: collections.Counter())
    per_category = collections.defaultdict(collections.Counter)
    per_key = collections.defaultdict(collections.Counter)
    totals = collections.Counter()
    invalid_outcomes = collections.Counter()
    invalid_detail = {}

    for case in cases:
        result = results[case["id"]]
        observed_all = None
        if result["traits_by_service"] is not None:
            observed_all = result["traits_by_service"].get(case["service"])
        if case["reference_status"] == "invalid":
            if result["exit_status"] != 0:
                outcome = "rejected with error"
            elif not result["traits_by_service"]:
                outcome = "accepted silently without traits"
            else:
                outcome = "accepted with traits"
            invalid_outcomes[outcome] += 1
            invalid_detail[case["id"]] = {"outcome": outcome, "exit_status": result["exit_status"], "stderr": result["stderr"][-200:]}
            per_case[case["id"]] = {"category": case["category"], "invalid_outcome": outcome}
            continue
        expected = {rename.get(t, t) for t in case["expected_traits"] if t not in oracle_only}
        expected_without_counterpart = sorted(t for t in case["expected_traits"] if t in oracle_only)
        status = "ok"
        if result["exit_status"] != 0:
            status = "tool failed"
        elif observed_all is None:
            status = "service not reported"
        observed = set(observed_all or [])
        outside = sorted(observed - vocabulary)
        observed_vocab = observed & vocabulary
        missed = sorted(expected - observed_vocab)
        spurious = sorted(observed_vocab - expected)
        record = {
            "category": case["category"],
            "key": case["key"],
            "status": status,
            "missed": missed,
            "spurious": spurious,
            "outside_vocabulary": outside,
            "expected_without_counterpart": expected_without_counterpart,
            "exact": status == "ok" and not missed and not spurious,
            "exact_among_supported": status == "ok" and not (set(missed) & supported) and not spurious,
        }
        per_case[case["id"]] = record
        totals["valid_cases"] += 1
        totals["exact"] += record["exact"]
        totals["exact_among_supported"] += record["exact_among_supported"]
        outside_counts.update(outside)
        totals["tool_failed"] += status == "tool failed"
        totals["service_not_reported"] += status == "service not reported"
        totals["cases_with_missed"] += bool(missed)
        totals["cases_with_spurious"] += bool(spurious)
        for bucket in (per_category[case["category"]], per_key[case["key"]]):
            bucket["cases"] += 1
            bucket["exact"] += record["exact"]
        for trait in expected | observed_vocab:
            counts = per_trait[trait]
            hit = trait in expected and trait in observed_vocab
            counts["tp"] += hit
            counts["fn"] += trait in expected and trait not in observed_vocab
            counts["fp"] += trait in observed_vocab and trait not in expected
            totals["tp"] += hit
            totals["fn"] += trait in expected and trait not in observed_vocab
            totals["fp"] += trait in observed_vocab and trait not in expected
            if trait in relevant:
                totals["dr_tp"] += hit
                totals["dr_fn"] += trait in expected and trait not in observed_vocab
                totals["dr_fp"] += trait in observed_vocab and trait not in expected
        totals["no_counterpart_expected"] += len(expected_without_counterpart)
        totals["outside_vocabulary_reported"] += len(outside)

    summary = {
        "provenance": {
            "oracle_expected_traits_sha256": sha(oracle_dir / "expected_traits.json"),
            "tool_results_sha256": sha(results_path),
            "mapping_sha256": sha(mapping_path),
            "tool_image_id": image_id,
        },
        "totals": dict(totals),
        "decision_relevant_traits": sorted(relevant),
        "traits_never_reported_by_tool": sorted(
            {rename.get(t, t) for c in cases for t in c["expected_traits"] if t not in oracle_only} - supported
        ),
        "outside_vocabulary_traits": dict(outside_counts),
        "invalid_outcomes": dict(invalid_outcomes),
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "m31b_results.json").write_text(
        json.dumps({"summary": summary, "cases": per_case, "per_trait": {k: dict(v) for k, v in per_trait.items()}, "invalid": invalid_detail}, indent=1, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    t = totals
    lines = [
        "# M3.1b Results: Tool Against the Trait Oracle",
        "",
        f"Oracle `expected_traits.json` sha256 `{summary['provenance']['oracle_expected_traits_sha256']}`; tool image id `{image_id}`; trait extraction run without overrides on each fixture.",
        "",
        "## Overall (valid fixtures)",
        "",
        "| Measure | Result |",
        "|---|---|",
        f"| Fixtures with exactly the expected traits | {pct(t['exact'], t['valid_cases'])} |",
        f"| Same, ignoring traits that the tool never reports in any fixture ({', '.join('`' + x + '`' for x in summary['traits_never_reported_by_tool'])}) | {pct(t['exact_among_supported'], t['valid_cases'])} |",
        f"| Fixtures with at least one missed trait | {pct(t['cases_with_missed'], t['valid_cases'])} |",
        f"| Fixtures with at least one spurious trait | {pct(t['cases_with_spurious'], t['valid_cases'])} |",
        f"| Tool failed or service not reported | {t['tool_failed']} and {t['service_not_reported']} |",
        f"| Trait level, all traits with a counterpart: recall | {pct(t['tp'], t['tp'] + t['fn'])} |",
        f"| Trait level, all traits with a counterpart: precision | {pct(t['tp'], t['tp'] + t['fp'])} |",
        f"| Decision-relevant traits ({len(relevant)} in the snapshot): recall | {pct(t['dr_tp'], t['dr_tp'] + t['dr_fn'])} |",
        f"| Decision-relevant traits: precision | {pct(t['dr_tp'], t['dr_tp'] + t['dr_fp'])} |",
        f"| Expected traits without any tool counterpart (case-trait pairs) | {t['no_counterpart_expected']} |",
        f"| Tool traits outside the ontology vocabulary reported (case-trait pairs) | {t['outside_vocabulary_reported']} |",
        "",
        "Decision-relevant traits: " + ", ".join(f"`{x}`" for x in sorted(relevant)) + ".",
        "",
        "## By Case Category",
        "",
        "| Category | Fixtures | Exact |",
        "|---|---|---|",
    ]
    lines += [f"| {k} | {v['cases']} | {pct(v['exact'], v['cases'])} |" for k, v in sorted(per_category.items())]
    lines += ["", "## By Trait (traits with any miss or spurious report, plus decision-relevant traits)", "", "| Trait | Decision-relevant | True positive | Missed | Spurious |", "|---|---|---|---|---|"]
    for trait, c in sorted(per_trait.items(), key=lambda kv: (-(kv[1]["fn"] + kv[1]["fp"]), kv[0])):
        if c["fn"] or c["fp"] or trait in relevant:
            lines.append(f"| `{trait}` | {'yes' if trait in relevant else ''} | {c['tp']} | {c['fn']} | {c['fp']} |")
    lines += ["", "## By Key (fixtures that are not exact)", "", "| Key | Fixtures | Exact |", "|---|---|---|"]
    for key, c in sorted(per_key.items(), key=lambda kv: (kv[1]["exact"] - kv[1]["cases"], kv[0])):
        if c["exact"] < c["cases"]:
            lines.append(f"| {key} | {c['cases']} | {pct(c['exact'], c['cases'])} |")
    lines += ["", "## Tool Traits Outside the Vocabulary (fixtures reporting them)", "", "| Trait | Fixtures |", "|---|---|"]
    lines += [f"| `{k}` | {v} |" for k, v in sorted(outside_counts.items())]
    lines += ["", "## Invalid Inputs", "", "| Outcome | Cases |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(invalid_outcomes.items())]
    (output / "m31b_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: summary["totals"].get(k) for k in ("valid_cases", "exact", "tp", "fn", "fp", "dr_tp", "dr_fn", "dr_fp")}))
    print(dict(invalid_outcomes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--oracle", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--risk-export", type=Path, required=True)
    parser.add_argument("--vocabulary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--image-id", required=True)
    a = parser.parse_args()
    score(a.oracle, a.results, a.mapping, a.risk_export, a.vocabulary, a.output, a.image_id)
