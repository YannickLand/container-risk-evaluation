"""Harness for Card Q1.1: output stability of the factsheet tool in its evaluated container image.

    python harness.py run   --out DIR --image IMAGE [--tool-id ID]   run all jobs in the container
    python harness.py score --out DIR --risk-export F --rule-export F   score M1.1a-c, write results/

Raw factsheets stay in DIR (about 250 kB each); the results directory keeps hashes, deviations, and summaries.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORACLE = ROOT / "data" / "evaluation" / "trait_oracle" / "oracle"
MAPPING = ROOT / "data" / "evaluation" / "trait_oracle" / "trait_mapping.json"
VOCAB = ROOT / "data" / "evaluation" / "trait_oracle" / "trait_vocabulary.md"
SPEC_MANIFEST = ROOT / "data" / "evaluation" / "calculator_spec" / "manifest.json"
RESULTS = HERE / "results"
SEEDS = ["0", "1", "2", "3", "4"]
sys.path.insert(0, str(ROOT / "data" / "evaluation"))


def jobs_for(manifest: dict) -> list[dict]:
    jobs = []
    for base in sorted({e["base"] for e in manifest["entries"]}):
        base_entry = next(e for e in manifest["entries"] if e["id"] == f"{base}-base")
        for seed in SEEDS:
            jobs.append({"job": f"a-{base}-h{seed}", "entry": base_entry["id"], "hashseed": seed, **_paths(base_entry)})
    for e in manifest["entries"]:
        if e["kind"] != "base":
            jobs.append({"job": e["id"], "entry": e["id"], "hashseed": "0", **_paths(e)})
    for i, pair in enumerate(manifest["sensitivity_pairs"]):
        for side in ("a", "b"):
            oracle_case = _oracle()[pair[side]]
            jobs.append({"job": f"c-{i:02d}-{side}", "entry": pair[side], "hashseed": "0", "compose": "/oracle/" + oracle_case["compose_file"], "service": oracle_case["service"]})
    return jobs


def _paths(entry: dict) -> dict:
    out = {"compose": "/q11/" + entry["file"]}
    if entry.get("dockerfile"):
        out["dockerfile"] = "/q11/" + entry["dockerfile"]
    if entry.get("overrides"):
        out["overrides"] = "/q11/" + entry["overrides"]
    return out


_ORACLE = None


def _oracle() -> dict:
    global _ORACLE
    if _ORACLE is None:
        _ORACLE = {c["id"]: c for c in json.loads((ORACLE / "expected_traits.json").read_text(encoding="utf-8"))}
    return _ORACLE


def run(out: Path, image: str) -> None:
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    jobs = jobs_for(manifest)
    out.mkdir(parents=True, exist_ok=True)
    (out / "jobs.json").write_text(json.dumps(jobs, indent=1), encoding="utf-8")
    command = [
        "docker", "run", "--rm",
        "-v", f"{out / 'jobs.json'}:/jobs.json:ro",
        "-v", f"{HERE}:/q11:ro",
        "-v", f"{ORACLE}:/oracle:ro",
        "-v", f"{HERE / 'container_runner.py'}:/runner.py:ro",
        "-v", f"{out}:/out",
        image, "python", "/runner.py",
    ]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(result.stdout.strip(), result.stderr.strip()[-400:])


# ---------------------------------------------------------------------------------------------
# Canonical risk content
# ---------------------------------------------------------------------------------------------


def as_list(value):
    return value if isinstance(value, list) else ([] if value is None else [value])


def local(iri: str) -> str:
    return iri.split(":", 1)[1] if ":" in iri else iri


def rating(iri: str) -> str:
    name = local(iri)
    for suffix in ("Exploitability", "Exposure"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    return re.sub(r"(?<!^)(?=[A-Z])", " ", name)


def content(service: dict) -> dict:
    traits = sorted(t["id"] for t in service["DeploymentTraits"])
    states = {a["AssumptionDetails"]["csro:assumptionId"]: a["CalculatedSatisfactionState"] for a in service["ContainerSecurityAssumptionStates"]}
    actions = {}
    for action in service["PossibleAttackActions"]:
        technique = local(action["csro:appliesTechnique"]["@id"])
        impacts = {}
        for impact in as_list(action.get("csro:causesImpact")):
            risk = impact.get("csro:indicates", {})
            treatments = sorted(
                (
                    local(t["@id"]),
                    t["TreatmentContext"]["AssumptionSatisfactionState"],
                    float(t["TreatmentContext"]["Exploitability"]["WeightValue"]),
                    float(t["TreatmentContext"]["Exposure"]["WeightValue"]),
                )
                for t in as_list(risk.get("csro:isTreatedBy"))
                if isinstance(t, dict) and "TreatmentContext" in t
            )
            impacts[local(impact["@id"])] = {
                "rating": local(impact["csro:hasImpactRating"]["@id"]),
                "risk": risk.get("csro:hasRiskLevel", {}).get("rdfs:label"),
                "treatments": treatments,
            }
        actions[technique] = {
            "E": rating(action["csro:hasExploitabilityRating"]["@id"]),
            "X": rating(action["csro:hasExposureRating"]["@id"]),
            "L": rating(action["csro:hasLikelihood"]["@id"]),
            "impacts": impacts,
        }
    return {"traits": traits, "states": states, "scenario": service["MatchingContextScenario"]["ScenarioLabel"], "actions": actions}


def provenance(service: dict) -> list:
    return sorted(
        (t["id"], json.dumps(t.get("sourceDetails"), sort_keys=True), t.get("source"), t.get("type")) for t in service["DeploymentTraits"]
    )


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def load(out: Path, job: str):
    path = out / f"{job}.json"
    if not path.exists():
        return None
    raw = path.read_bytes()
    document = json.loads(raw)
    services = {name: content(s) for name, s in document.items()}
    prov = {name: provenance(s) for name, s in document.items()}
    return {"raw": hashlib.sha256(raw).hexdigest(), "content": services, "provenance": prov, "document": document}


def diff(a: dict, b: dict) -> dict:
    """Component-wise difference of two service-name keyed contents."""
    result = {}
    for name in sorted(set(a) | set(b)):
        if name not in a or name not in b:
            result[name] = {"service": "missing in " + ("variant" if name in a else "base")}
            continue
        x, y = a[name], b[name]
        d = {}
        if x["traits"] != y["traits"]:
            d["traits"] = {"only_base": sorted(set(x["traits"]) - set(y["traits"])), "only_variant": sorted(set(y["traits"]) - set(x["traits"]))}
        if x["states"] != y["states"]:
            d["states"] = sorted(k for k in x["states"] if x["states"].get(k) != y["states"].get(k))
        if x["scenario"] != y["scenario"]:
            d["scenario"] = [x["scenario"], y["scenario"]]
        if x["actions"] != y["actions"]:
            d["actions"] = {
                "only_base": sorted(set(x["actions"]) - set(y["actions"])),
                "only_variant": sorted(set(y["actions"]) - set(x["actions"])),
                "changed": sorted(k for k in set(x["actions"]) & set(y["actions"]) if x["actions"][k] != y["actions"][k]),
            }
        if d:
            result[name] = d
    return result


# ---------------------------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------------------------


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n / d:.1f}%)" if d else f"{n}/0"


def tool_vocabulary() -> tuple[set, dict, set]:
    mapping = json.loads(MAPPING.read_text(encoding="utf-8"))
    rename = mapping["renames_oracle_to_tool"]
    oracle_only = set(mapping["oracle_traits_without_tool_counterpart"])
    vocabulary = {rename.get(t, t) for t in re.findall(r"^\| `([^`]+)` \|", VOCAB.read_text(encoding="utf-8"), re.M) if t not in oracle_only}
    return vocabulary, rename, oracle_only


def score(out: Path, risk_export: Path, rule_export: Path) -> None:
    import calculator

    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    gate = json.loads((HERE / "reference_gate.json").read_text(encoding="utf-8"))["entries"]
    runs = json.loads((out / "_runs.json").read_text(encoding="utf-8"))
    status = {r["job"]: r for r in runs["runs"]}
    jobs = {j["job"]: j for j in json.loads((out / "jobs.json").read_text(encoding="utf-8"))}
    spec = json.loads(SPEC_MANIFEST.read_text(encoding="utf-8"))
    original = spec["snapshot_sources_sha256"]
    export_ok = {
        "risk_export_matches_calculator_input_source": runs["environment"]["export_sha256"].get("risk_export.jsonld") == original["risk_export.jsonld (original, before stripping)"],
        "rule_export_matches_calculator_input_source": runs["environment"]["export_sha256"].get("rule_export.jsonld") == original["rule_export.jsonld"],
    }
    cache = {}

    def get(job):
        if job not in cache:
            cache[job] = load(out, job) if status.get(job, {}).get("exit_status") == 0 else None
        return cache[job]

    results = {"environment": runs["environment"], "export_check": export_ok}
    lines = ["# Q1.1 Results: Output Stability of the Evaluated Tool", ""]
    lines += [f"Tool image run with the jobs of `harness.py`; snapshot exports in the image match the calculator's source: {export_ok}.", ""]

    # M1.1a
    lines += ["## M1.1a Repeat Stability (base fixtures, five runs, PYTHONHASHSEED 0--4)", "", "| Fixture | Runs | Distinct raw outputs | Distinct risk contents | Failed runs |", "|---|---|---|---|---|"]
    m11a = {}
    for base in sorted({e["base"] for e in manifest["entries"]}):
        loaded = [get(f"a-{base}-h{s}") for s in SEEDS]
        ok = [x for x in loaded if x]
        raw = len({x["raw"] for x in ok})
        cont = len({digest(x["content"]) for x in ok})
        m11a[base] = {"runs": len(SEEDS), "failed": len(SEEDS) - len(ok), "distinct_raw": raw, "distinct_content": cont}
        lines.append(f"| {base} | {len(SEEDS)} | {raw} | {cont} | {len(SEEDS) - len(ok)} |")
    results["m11a"] = m11a

    # M1.1b
    deviations, per_single, per_composed, probe = [], collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter()
    prov_same = collections.Counter()
    failed_runs = []
    for e in manifest["entries"]:
        if e["kind"] == "base":
            continue
        base = get(f"a-{e['base']}-h0")
        variant = get(e["id"])
        rels = e["relations"]
        if variant is None or base is None:
            failed_runs.append(e["id"])
            outcome = "tool run failed"
            d = {}
        else:
            d = diff(base["content"], variant["content"])
            outcome = "identical" if not d else "different"
            prov_same[("same" if base["provenance"] == variant["provenance"] else "different", e["kind"])] += 1
        record = {"id": e["id"], "base": e["base"], "relations": rels, "outcome": outcome, "diff": d, "reference_verdict": gate[e["id"]]["verdict"]}
        if e["kind"] == "single":
            key = rels[0]
            (probe if key == "A4r" else per_single[key])[outcome] += 1
        else:
            for r in rels:
                per_composed[r][outcome] += 1
        if outcome != "identical":
            deviations.append(record)
    results["m11b"] = {"single": {k: dict(v) for k, v in per_single.items()}, "probe_A4r": dict(probe), "composed_by_relation": {k: dict(v) for k, v in per_composed.items()}, "provenance_same": {f"{a}|{b}": n for (a, b), n in prov_same.items()}, "failed_runs": failed_runs}
    lines += ["", "## M1.1b Equivalence Stability", "", "Risk content = trait identifiers, assumption states, matched scenario, attack actions with all ratings and impacts, and treatments with their states and weights. Provenance (source details) is compared separately.", "", "### Single-relation pairs", "", "| Relation | Pairs | Identical | Different | Tool run failed |", "|---|---|---|---|---|"]
    for r in sorted(per_single):
        c = per_single[r]
        lines.append(f"| {r} | {sum(c.values())} | {c['identical']} | {c['different']} | {c['tool run failed']} |")
    c = probe
    lines += ["", f"Probe A4r (relative bind sources, prediction 3 expects a violation): {sum(c.values())} pairs, identical {c['identical']}, different {c['different']}.", "", "### Compositions (each composition counted once per relation it contains)", "", "| Relation | Compositions | Identical | Different | Tool run failed |", "|---|---|---|---|---|"]
    for r in sorted(per_composed):
        c = per_composed[r]
        lines.append(f"| {r} | {sum(c.values())} | {c['identical']} | {c['different']} | {c['tool run failed']} |")
    comp = [e for e in manifest["entries"] if e["kind"] == "composed"]
    comp_ok = sum(1 for d in deviations if d["id"] in {e["id"] for e in comp})
    lines += ["", f"Compositions with a deviation: {pct(comp_ok, len(comp))}. Provenance (source details) identical in {pct(sum(n for (a, _), n in prov_same.items() if a == 'same'), sum(prov_same.values()))} of the pairs with a tool output; by kind: " + ", ".join(f"{a}/{b} {n}" for (a, b), n in sorted(prov_same.items())) + ".", ""]

    # Deviation catalogue by pattern (single relation + component signature)
    signature = collections.defaultdict(list)
    for d in deviations:
        comps = sorted({c for v in d["diff"].values() if isinstance(v, dict) for c in v})
        traits = sorted({t for v in d["diff"].values() if isinstance(v, dict) for t in v.get("traits", {}).get("only_base", []) + v.get("traits", {}).get("only_variant", [])})
        key = ("+".join(d["relations"]) if len(d["relations"]) == 1 else "composed", d["base"], ",".join(comps), ",".join(traits[:6]))
        signature[key].append(d["id"])
    lines += ["## Deviations of M1.1b (grouped by relation, base, components, and traits)", "", "| Relation | Base | Differing components | Differing traits | Pairs | Example |", "|---|---|---|---|---|---|"]
    for (rel, base, comps, traits), ids in sorted(signature.items(), key=lambda kv: -len(kv[1])):
        lines.append(f"| {rel} | {base} | {comps or 'service missing or run failed'} | {traits} | {len(ids)} | `{ids[0]}` |")
    results["m11b_deviations"] = deviations

    # M1.1c
    vocabulary, rename, oracle_only = tool_vocabulary()
    snapshot = calculator.load_snapshot(str(risk_export), str(rule_export))
    risk_graph = json.loads(risk_export.read_text(encoding="utf-8"))["@graph"]
    scenario_label = {n["rdfs:label"]: n["@id"] for n in risk_graph if n.get("@type") == "csro:ContextScenario"}

    def predicted(traits: set, overrides=None):
        return calculator.all({"service_id": "s", "traits": sorted(traits), "overrides": overrides or {}}, snapshot)

    def calc_content(output: dict) -> dict:
        actions = {}
        for action in output["actions"]:
            technique = local(action["technique"])
            actions[technique] = {"impacts": {local(r["impact"]): {"risk": r["risk_level"], "rating": r["impact_rating"], "E": r["exploitability"], "X": r["exposure"], "L": r["likelihood"], "treatments": sorted((local(t["treatment"]), t["state"], float(t["exploitability_weight"]), float(t["exposure_weight"])) for t in r["treatments"])} for r in action["risks"]}}
        return {"states": output["assumption_states"], "scenario": output["scenario"]["selected"], "actions": actions}

    rows, m11c = [], []
    for i, pair in enumerate(manifest["sensitivity_pairs"]):
        a, b = get(f"c-{i:02d}-a"), get(f"c-{i:02d}-b")
        if a is None or b is None:
            m11c.append({"setting": pair["setting"], "outcome": "tool run failed"})
            rows.append(f"| {pair['setting']} | tool run failed | | | |")
            continue
        sa = a["content"][jobs[f'c-{i:02d}-a']["service"]]
        sb = b["content"][jobs[f'c-{i:02d}-b']["service"]]
        keep = lambda ts: {t for t in ts if t in vocabulary}
        map_oracle = lambda ts: {rename.get(t, t) for t in ts if t not in oracle_only}
        pred_add, pred_rem = keep(map_oracle(pair["predicted_added_traits"])), keep(map_oracle(pair["predicted_removed_traits"]))
        obs_add, obs_rem = keep(set(sb["traits"]) - set(sa["traits"])), keep(set(sa["traits"]) - set(sb["traits"]))
        trait_ok = (pred_add == obs_add) and (pred_rem == obs_rem)
        base_traits = set(sa["traits"])
        expected_traits = (base_traits | pred_add) - pred_rem
        calc_b = calc_content(predicted(expected_traits))
        scenario_ok = scenario_label.get(sb["scenario"]) == calc_b["scenario"]
        states_ok = {k: v for k, v in sb["states"].items()} == calc_b["states"]
        actions_ok = {t: {"impacts": {k: {"risk": v["risk"], "rating": v["rating"], "E": sb["actions"][t]["E"], "X": sb["actions"][t]["X"], "L": sb["actions"][t]["L"], "treatments": v["treatments"]} for k, v in sb["actions"][t]["impacts"].items()}} for t in sb["actions"]}
        comparable = {t: {"impacts": {k: v for k, v in calc_b["actions"][t]["impacts"].items() if k in actions_ok.get(t, {"impacts": {}})["impacts"]}} for t in calc_b["actions"] if t in actions_ok}
        action_set_ok = set(sb["actions"]) == set(calc_b["actions"])
        impact_ok = actions_ok == comparable
        unreported = sum(len(calc_b["actions"][t]["impacts"]) - len(comparable[t]["impacts"]) for t in comparable)
        changed_tool = diff({"s": sa}, {"s": sb}).get("s", {})
        m11c.append({"setting": pair["setting"], "a": pair["a"], "b": pair["b"], "trait_delta_ok": trait_ok, "predicted_added": sorted(pred_add), "predicted_removed": sorted(pred_rem), "observed_added": sorted(obs_add), "observed_removed": sorted(obs_rem), "scenario_ok": scenario_ok, "states_ok": states_ok, "action_set_ok": action_set_ok, "impact_content_ok": impact_ok, "impacts_not_reported_by_tool": unreported, "changed_components_in_tool": sorted(changed_tool)})
        rows.append(f"| {pair['setting']} | {'yes' if trait_ok else 'no'} | {'yes' if scenario_ok else 'no'} | {'yes' if states_ok else 'no'} | {'yes' if action_set_ok else 'no'} | {'yes' if impact_ok else 'no'} | {unreported} | {', '.join(sorted(changed_tool)) or 'none'} |")
    results["m11c"] = m11c
    lines += ["", "## M1.1c Sensitivity (class C pairs of frozen oracle fixtures)", "", "Predicted trait change = the oracle's trait difference restricted to traits with a tool counterpart. Predicted downstream content = the independent calculator applied to the tool's own base traits plus the predicted change. A pair passes a column when the tool's output for the second fixture equals the prediction.", "", "| Setting | Trait change as predicted | Scenario | Assumption states | Attack action set | Ratings, impacts, treatments | Impacts the tool does not report | Components changed in the tool |", "|---|---|---|---|---|---|---|---|"] + rows
    passed = sum(1 for m in m11c if m.get("trait_delta_ok"))
    lines += ["", f"Pairs with exactly the predicted trait change: {pct(passed, len(m11c))}.", ""]

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "m11_results.json").write_text(json.dumps(results, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    (RESULTS / "m11_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:60]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--image", default="thesis-factsheet-example:c4936bd")
    parser.add_argument("--risk-export", type=Path)
    parser.add_argument("--rule-export", type=Path)
    a = parser.parse_args()
    if a.command == "run":
        run(a.out, a.image)
    else:
        score(a.out, a.risk_export, a.rule_export)
