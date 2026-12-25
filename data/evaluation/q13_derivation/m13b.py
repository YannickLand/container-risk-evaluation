"""M1.3b: Unknown rates of the assumption states (Card Q1.3).

    python m13b.py run   --out DIR                       run the fixtures and the Chapter 5 example in the evaluated image
    python m13b.py score --out DIR --pilot-out DIR --pilot-files DIR --q13-out DIR

Sets: development pilot of the public corpus (Compose only, no overrides), Q1.1 base fixtures F1--F5 (no overrides),
trait-oracle fixtures (run by `probes.py`, no overrides), and the Chapter 5 example without and with its Dockerfile and overrides.
The platform files are added at the final run and reported in aggregate only.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import statistics
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IMAGE = "thesis-factsheet-example:c4936bd"
EXAMPLE = ROOT / "data" / "phase_iii_example"
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
RESULTS = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"
CORPUS = ROOT / "data" / "evaluation" / "corpus"
SETLABEL, SUFFIX = "development pilot", ""


def run(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    specs = [{"name": f"f{i}-base", "compose": f"/q11/fixtures/F{i}/base.yaml"} for i in range(1, 6)]
    specs += [
        {"name": "ex-compose", "compose": "/example/docker-compose.yml"},
        {"name": "ex-dockerfile", "compose": "/example/docker-compose.yml", "dockerfiles": ["/example/analyzer.dockerfile"]},
        {"name": "ex-overrides", "compose": "/example/docker-compose.yml", "dockerfiles": ["/example/analyzer.dockerfile"], "overrides": "/example/assumptions.conf"},
    ]
    (out / "spec.json").write_text(json.dumps(specs, indent=1), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'spec.json'}:/spec.json:ro", "-v", f"{Q11}:/q11:ro", "-v", f"{EXAMPLE}:/example:ro", "-v", f"{HERE / 'shims'}:/shims:ro", "-v", f"{HERE / 'q13_container.py'}:/runner.py:ro", "-v", f"{out}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def service_states(document: dict) -> dict[str, dict[str, str]]:
    return {name: {a["AssumptionDetails"]["csro:assumptionId"]: a["CalculatedSatisfactionState"] for a in s["ContainerSecurityAssumptionStates"]} for name, s in document.items()}


def summarise(rows: list[dict[str, str]], label: str) -> dict:
    """rows: one dict of assumption id to state per service."""
    n = len(rows)
    if not n:
        return {"set": label, "services": 0}
    total_states = collections.Counter()
    by_category = collections.defaultdict(collections.Counter)
    per_assumption = collections.defaultdict(collections.Counter)
    unknown_counts, derived_services, beyond_default = [], 0, 0
    for states in rows:
        unknown_counts.append(sum(s == "Unknown" for s in states.values()))
        derived_services += any(s != "Unknown" for s in states.values())
        beyond_default += any(s != "Unknown" and not (a == "NET-1" and s == "Dissatisfied") for a, s in states.items())
        for a, s in states.items():
            total_states[s] += 1
            by_category[a.split("-")[0]][s] += 1
            per_assumption[a][s] += 1
    size = len(rows[0])
    return {
        "set": label, "services": n, "assumptions": size,
        "unknown_share": total_states["Unknown"] / (n * size),
        "states": dict(total_states),
        "unknown_per_service": {"min": min(unknown_counts), "median": statistics.median(unknown_counts), "max": max(unknown_counts)},
        "services_below_41_unknown": sum(c < 41 for c in unknown_counts),
        "services_with_derived_state": derived_services,
        "services_with_derived_state_beyond_default_network": beyond_default,
        "by_category": {c: {"states": sum(v.values()), "unknown": v["Unknown"]} for c, v in sorted(by_category.items())},
        "derived_assumptions": {a: {k: v for k, v in c.items() if k != "Unknown"} for a, c in per_assumption.items() if set(c) - {"Unknown"}},
    }


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def score(out: Path, pilot_out: Path, pilot_files: Path, q13_out: Path) -> None:
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (CORPUS / "selection_record.json")).read_text(encoding="utf-8"))
    headline = {(r, p) for r, i in record["repositories"].items() for p in i["headline_files"]}
    fetch = json.loads((pilot_files / "_fetch.json").read_text(encoding="utf-8"))
    sets, repo_rows = collections.OrderedDict(), collections.defaultdict(list)
    pilot_all, pilot_head = [], []
    for r in fetch:
        if r["status"] != "ok":
            continue
        key = hashlib.sha1((r["repo"].replace("/", "__") + "/" + r["path"]).encode()).hexdigest()[:12]
        path = pilot_out / f"{key}-h0.json"
        if not path.exists():
            continue
        for states in service_states(json.loads(path.read_text(encoding="utf-8"))).values():
            pilot_all.append(states)
            repo_rows[r["repo"]].append(states)
            if (r["repo"], r["path"]) in headline:
                pilot_head.append(states)
    sets[f"Public corpus, {SETLABEL}, headline sample"] = pilot_head
    sets[f"Public corpus, {SETLABEL}, all files"] = pilot_all
    sets["Q1.1 base fixtures F1--F5"] = [next(iter(service_states(json.loads((out / f"f{i}-base.json").read_text(encoding="utf-8"))).values())) for i in range(1, 6)]
    fixture_rows = []
    for p in sorted((q13_out / "fixtures").glob("*.json")):
        if p.name.startswith("_") or p.name == "jobs.json":
            continue
        fixture_rows += list(service_states(json.loads(p.read_text(encoding="utf-8"))).values())
    sets["Trait-oracle fixtures (555 files)"] = fixture_rows
    example = {}
    for name, label in (("ex-compose", "Chapter 5 example, Compose only, no overrides"), ("ex-dockerfile", "Chapter 5 example, Compose and Dockerfile, no overrides"), ("ex-overrides", "Chapter 5 example, with its overrides")):
        example[label] = list(service_states(json.loads((out / f"{name}.json").read_text(encoding="utf-8"))).values())
    sets.update(example)

    summaries = [summarise(rows, label) for label, rows in sets.items()]
    per_repo = {r: sum(any(s != "Unknown" and not (a == "NET-1" and s == "Dissatisfied") for a, s in st.items()) for st in rows) / len(rows) for r, rows in repo_rows.items()}
    categories = sorted({c for s in summaries if s["services"] for c in s["by_category"]})
    (RESULTS / f"m13b{SUFFIX}_results.json").write_text(json.dumps({"summaries": summaries, "pilot_repository_share_with_derived_state": per_repo}, indent=1, sort_keys=True), encoding="utf-8", newline="\n")

    lines = ["# M1.3b Results: Unknown Rates of the Assumption States", "",
             f"Evaluated image `{IMAGE}`; no overrides unless stated. The corpus rows are {'the development pilot (not headline evidence)' if not SUFFIX else 'the held-out set (final run)'}. Platform files are added at the final run (aggregate only). A state is *derived* when it is Satisfied or Dissatisfied without an override.", "",
             "## Overview", "", "| Set | Services | Unknown share of all states | Unknown per service (min, median, max) | Services below 41 Unknown | Services with at least one derived state | Services with a derived state other than NET-1 Dissatisfied |", "|---|---|---|---|---|---|---|"]
    for s in summaries:
        if s["services"]:
            u = s["unknown_per_service"]
            lines.append(f"| {s['set']} | {s['services']} | {100 * s['unknown_share']:.1f}% | {u['min']}, {u['median']}, {u['max']} | {s['services_below_41_unknown']} | {pct(s['services_with_derived_state'], s['services'])} | {pct(s['services_with_derived_state_beyond_default_network'], s['services'])} |")
    lines += ["", "NET-1 is Dissatisfied for every service on the default network, so the second-to-last column is trivially high; the last column counts services whose artefact evidence derives a state beyond that default.", "",
              "The card expects at least 41 of 45 states Unknown for Compose-only inputs, because at most four assumptions have a Compose detector; sets with overrides or a Dockerfile are shown for comparison.", "",
              "## Unknown by Category", "", "| Set | " + " | ".join(categories) + " |", "|---|" + "---|" * len(categories)]
    for s in summaries:
        if s["services"]:
            lines.append(f"| {s['set']} | " + " | ".join(pct(s["by_category"][c]["unknown"], s["by_category"][c]["states"]) if c in s["by_category"] else "" for c in categories) + " |")
    lines += ["", "## States Derived Without Overrides (assumption: state counts)", ""]
    for s in summaries:
        if s["services"] and "overrides" not in s["set"]:
            lines.append(f"- {s['set']}: " + "; ".join(f"{a} {', '.join(f'{k} {v}' for k, v in sorted(c.items()))}" for a, c in sorted(s["derived_assumptions"].items())))
    lines += ["", "## Corpus Pilot per Repository", "", f"Share of services with a derived state other than NET-1 Dissatisfied, per repository: min {100 * min(per_repo.values()):.1f}%, median {100 * statistics.median(per_repo.values()):.1f}%, max {100 * max(per_repo.values()):.1f}% over {len(per_repo)} repositories; repositories with no such service: {sum(v == 0 for v in per_repo.values())}.", ""]
    (RESULTS / f"m13b{SUFFIX}_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pilot-out", type=Path)
    parser.add_argument("--pilot-files", type=Path)
    parser.add_argument("--q13-out", type=Path)
    parser.add_argument("--set", choices=["development", "held-out"], default="development")
    a = parser.parse_args()
    if a.set == "held-out":
        SETLABEL, SUFFIX = "held-out", "_held-out"
    run(a.out) if a.command == "run" else score(a.out, a.pilot_out, a.pilot_files, a.q13_out)
