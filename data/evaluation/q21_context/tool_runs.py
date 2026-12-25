"""Tool runs for Q2.1: the seeded sample of the manifest end to end in the evaluated image, compared with the calculator.

    python tool_runs.py prepare --out DIR
    python tool_runs.py run     --out DIR
    python tool_runs.py score   --out DIR

Every run analyses the running example F1 (artefact fixed) with a complete override profile from `manifest.json`. Scored: M2.1c (sweep),
M2.1b (paired contexts on tool output), M2.1d (approximation and recovery on tool output), and the agreement of the tool with the calculator
for every run (reconstruction agreement of Card Q1.2 at scale).
"""

from __future__ import annotations

import argparse
import collections
import json
import statistics
import subprocess
import sys
from pathlib import Path

from common import HERE, RANK, calculator, consequence, load, snapshot_dir_default
from pairs import Context, approximation
from profiles import decode

ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
IMAGE = "thesis-factsheet-example:c4936bd"
sys.path.insert(0, str(Q11))


def manifest() -> dict:
    return json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))


def prepare(out: Path) -> None:
    m = manifest()
    (out / "ovr").mkdir(parents=True, exist_ok=True)
    jobs = []
    for i, run in enumerate(m["runs"]):
        profile = decode(run["profile"], m["assumption_order"])
        (out / "ovr" / f"r{i}.json").write_text(json.dumps(profile), encoding="utf-8")
        jobs.append({"job": f"r{i}", "compose": "/q11/fixtures/F1/base.yaml", "overrides": f"/ovr/r{i}.json", "hashseed": "0"})
    (out / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    print(len(jobs), "jobs prepared")


def run(out: Path) -> None:
    (out / "outputs").mkdir(exist_ok=True)
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs.json'}:/jobs.json:ro", "-v", f"{out / 'ovr'}:/ovr:ro", "-v", f"{Q11}:/q11:ro", "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out / 'outputs'}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def score(out: Path, snapshot_dir: Path) -> None:
    from harness import content, local

    m = manifest()
    snapshot = load(snapshot_dir)
    ctx = Context(snapshot)
    risk_graph = json.loads((snapshot_dir / "risk_export.jsonld").read_text(encoding="utf-8"))["@graph"]
    label_to_id = {n["rdfs:label"]: n["@id"] for n in risk_graph if n.get("@type") == "csro:ContextScenario"}
    assumptions = m["assumption_order"]
    runs = {r["job"]: r for r in json.loads((out / "outputs" / "_runs.json").read_text(encoding="utf-8"))["runs"]}

    tool = {}
    for i, run_ in enumerate(m["runs"]):
        job = f"r{i}"
        path = out / "outputs" / f"{job}.json"
        if runs[job]["exit_status"] != 0 or not path.exists():
            tool[run_["id"]] = None
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        service = next(iter(document))
        c = content(document[service])
        scenario_id = label_to_id[c["scenario"]]
        vector = {}
        for technique, a in c["actions"].items():
            vector[technique, "likelihood", ""] = RANK["likelihood"][a["L"]]
            for impact, v in a["impacts"].items():
                name = impact[: -len("_" + scenario_id.split(":")[1])] if impact.endswith("_" + scenario_id.split(":")[1]) else impact
                vector[technique, "risk", name] = RANK["risk"][v["risk"]]
        tool[run_["id"]] = {"content": c, "scenario": scenario_id, "vector": vector, "traits": c["traits"]}
    failed = sum(v is None for v in tool.values())

    # agreement of the tool with the calculator, per run
    agreement = collections.Counter()
    unreported = 0
    for run_ in m["runs"]:
        t = tool[run_["id"]]
        if t is None:
            continue
        profile = decode(run_["profile"], assumptions)
        calc = calculator.all({"service_id": "s", "traits": sorted(t["traits"]), "overrides": profile}, snapshot)
        c = t["content"]
        agreement["runs"] += 1
        agreement["states"] += c["states"] == calc["assumption_states"]
        agreement["scenario"] += t["scenario"] == calc["scenario"]["selected"]
        calc_actions = {local(a["technique"]): {local(r["impact"]): (r["risk_level"], r["exploitability"], r["exposure"], r["likelihood"]) for r in a["risks"]} for a in calc["actions"]}
        tool_actions = {tq: {i: (v["risk"], a["E"], a["X"], a["L"]) for i, v in a["impacts"].items()} for tq, a in c["actions"].items()}
        agreement["action_set"] += set(calc_actions) == set(tool_actions)
        same = all(tool_actions[tq].get(i) == calc_actions[tq][i] for tq in tool_actions if tq in calc_actions for i in tool_actions[tq] if i in calc_actions[tq])
        agreement["ratings_of_reported_impacts"] += same
        missing = sum(len(calc_actions[tq]) - len(tool_actions[tq]) for tq in tool_actions if tq in calc_actions)
        unreported += missing
        agreement["runs_with_unreported_impacts"] += missing > 0
        calc_treat = {local(a["technique"]): {local(r["impact"]): sorted((local(x["treatment"]), x["state"]) for x in r["treatments"]) for r in a["risks"]} for a in calc["actions"]}
        tool_treat = {tq: {i: sorted((tr[0], tr[1]) for tr in v["treatments"]) for i, v in a["impacts"].items()} for tq, a in c["actions"].items()}
        agreement["treatments_of_reported_impacts"] += all(tool_treat[tq][i] == calc_treat[tq][i] for tq in tool_treat if tq in calc_treat for i in tool_treat[tq] if i in calc_treat[tq])

    # M2.1c sweep
    ref = tool["sweep:AllUnknown"]
    ref_actions = set(ref["content"]["actions"]) if ref else set()
    sweep = collections.Counter()
    likelihood_distribution = collections.defaultdict(collections.Counter)
    for s in m["scenarios"]:
        t = tool[f"sweep:{s.split(':')[1]}"]
        if t is None:
            continue
        sweep["runs"] += 1
        sweep["self"] += t["scenario"] == s
        sweep["identical_profile"] += snapshot.profiles[t["scenario"]] == snapshot.profiles[s]
        sweep["identical_signature"] += ctx.vectors[t["scenario"]] == ctx.vectors[s]
        sweep["action_set_equals_all_unknown"] += set(t["content"]["actions"]) == ref_actions
        for (tq, kind, _c), rank in t["vector"].items():
            if kind == "likelihood":
                likelihood_distribution[tq][rank] += 1

    # M2.1b on tool output
    by_run = {r["id"]: r for r in m["runs"]}
    pairs = collections.Counter()
    predicted_agreement = collections.Counter()
    violations = []
    for run_ in m["runs"]:
        if run_["parent"] is None:
            continue
        child, parent = tool[run_["id"]], tool[run_["parent"]]
        if child is None or parent is None:
            continue
        a, new = run_["change"]
        old = decode(by_run[run_["parent"]]["profile"], assumptions)[a]
        transition = f"{old}->{new}"
        improvement = ["Dissatisfied", "Unknown", "Satisfied"].index(new) > ["Dissatisfied", "Unknown", "Satisfied"].index(old)
        keys = sorted(set(child["vector"]) & set(parent["vector"]))
        deltas = [child["vector"][k] - parent["vector"][k] for k in keys]
        if improvement:
            outcome = "violated" if any(d > 0 for d in deltas) else "held, ratings decreased" if any(d < 0 for d in deltas) else "ratings unchanged"
        else:
            outcome = "violated" if any(d < 0 for d in deltas) else "held, ratings increased" if any(d > 0 for d in deltas) else "ratings unchanged"
        switched = child["scenario"] != parent["scenario"]
        pairs[run_["kind"].split("-")[0], transition, switched, outcome] += 1
        expected_scenario = ctx.match(decode(run_["profile"], assumptions))[0]
        predicted_agreement["pairs"] += 1
        predicted_agreement["scenario"] += expected_scenario == child["scenario"]
        if outcome == "violated" and len(violations) < 20:
            violations.append({"id": run_["id"], "parent_scenario": parent["scenario"], "child_scenario": child["scenario"], "transition": transition})

    # M2.1d on tool output
    approx = collections.Counter()
    recovery = collections.defaultdict(collections.Counter)
    selected_counts = collections.Counter()
    for run_ in m["runs"]:
        t = tool[run_["id"]]
        if t is None or run_["kind"] not in ("lattice-base", "noisy-base", "anchor-base"):
            continue
        profile = decode(run_["profile"], assumptions)
        a = approximation(ctx, profile, t["scenario"])
        key = run_["kind"]
        for field in ("likelihood_diff", "likelihood_n", "risk_diff", "risk_n", "differing_states"):
            approx[key, field] += a[field]
        approx[key, "bases"] += 1
        selected_counts[key, t["scenario"]] += 1
        if run_["kind"] == "noisy-base":
            _n, source, k, _d = run_["id"].split(":")
            recovery[int(k)]["draws"] += 1
            recovery[int(k)]["scenario"] += f"csro:{source}" == t["scenario"]
            recovery[int(k)]["signature"] += ctx.vectors[t["scenario"]] == ctx.vectors[f"csro:{source}"]

    result = {"runs": len(m["runs"]), "failed": failed, "runs_sha256": m["runs_sha256"], "agreement": dict(agreement), "unreported_impacts": unreported, "sweep": dict(sweep),
              "likelihood_distribution": {t: dict(v) for t, v in likelihood_distribution.items()}, "pairs": [[*k, v] for k, v in sorted(pairs.items(), key=str)], "predicted_agreement": dict(predicted_agreement),
              "violations": violations, "approx": {f"{k[0]}|{k[1]}": v for k, v in approx.items()}, "recovery": {str(k): dict(v) for k, v in sorted(recovery.items())},
              "selected": {f"{k[0]}|{k[1]}": v for k, v in sorted(selected_counts.items())}}
    (HERE / "results" / "tool_sample_results.json").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8", newline="\n")

    lines = ["# Q2.1 Tool Sample: Sweep, Paired Contexts, Approximation, and Agreement With the Calculator", "",
             f"Evaluated image `{IMAGE}`; running example F1 with complete override profiles from `manifest.json` (runs sha256 `{m['runs_sha256'][:12]}...`); {len(m['runs'])} runs, {failed} failed.", "",
             "## Agreement of the Tool With the Calculator (all runs)", "", "| Element | Agreeing runs |", "|---|---|"]
    n = agreement["runs"]
    for k, label in (("states", "assumption states"), ("scenario", "matched scenario"), ("action_set", "set of attack actions (by technique)"), ("ratings_of_reported_impacts", "ratings of the impacts the tool reports"), ("treatments_of_reported_impacts", "treatments of the impacts the tool reports")):
        lines.append(f"| {label} | {pct(agreement[k], n)} |")
    lines += ["", f"Runs in which the tool omits impacts that the calculator derives: {agreement['runs_with_unreported_impacts']} of {n} ({unreported} impacts in total; tool defect T1, only the first impact of an action is read).", "",
              "## M2.1c Scenario Sweep (22 scenario profiles on F1)", "", f"- Profile selects itself: {pct(sweep['self'], sweep['runs'])}; selects itself or a scenario with an identical profile: {pct(sweep['identical_profile'], sweep['runs'])}; identical rating signature: {pct(sweep['identical_signature'], sweep['runs'])}.",
              f"- Attack action set identical to the all-Unknown run: {pct(sweep['action_set_equals_all_unknown'], sweep['runs'])}.", "", "| Technique | Likelihood levels across the 22 runs (count per level) |", "|---|---|"]
    for t, v in sorted(likelihood_distribution.items()):
        lines.append(f"| {t} | " + ", ".join(f"{['Very Unlikely', 'Unlikely', 'Possible', 'Likely', 'Very Likely'][k]} {c}" for k, c in sorted(v.items())) + " |")
    lines += ["", "## M2.1b Paired Contexts on Tool Output", "", "| Base kind | Transition | Scenario changed | Outcome | Pairs |", "|---|---|---|---|---|"]
    lines += [f"| {k[0]} | {k[1]} | {'yes' if k[2] else 'no'} | {k[3]} | {v} |" for k, v in sorted(pairs.items(), key=str)]
    total = sum(pairs.values())
    viol = sum(v for k, v in pairs.items() if k[3] == "violated")
    lines += ["", f"Pairs {total}; violated {pct(viol, total)}; scenario selected by the tool equals the calculator's selection for the changed profile in {pct(predicted_agreement['scenario'], predicted_agreement['pairs'])} of the pairs.", "",
              "## M2.1d Approximation and Recovery on Tool Output", "", "| Base kind | Bases | Likelihood differs (technique level) | Risk level differs (technique and consequence) | Mean differing states to matched scenario |", "|---|---|---|---|---|"]
    for kind in ("anchor-base", "lattice-base", "noisy-base"):
        b = approx[kind, "bases"]
        if b:
            lines.append(f"| {kind} | {b} | {pct(approx[kind, 'likelihood_diff'], approx[kind, 'likelihood_n'])} | {pct(approx[kind, 'risk_diff'], approx[kind, 'risk_n'])} | {approx[kind, 'differing_states'] / b:.1f} |")
    lines += ["", "Recovery of the source scenario by the number k of flipped states (tool sample, 2 draws per scenario):", "", "| k | Draws | Same scenario | Same rating signature |", "|---|---|---|---|"]
    lines += [f"| {k} | {v['draws']} | {pct(v['scenario'], v['draws'])} | {pct(v['signature'], v['draws'])} |" for k, v in sorted(recovery.items())]
    (HERE / "results" / "tool_sample_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:60]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["prepare", "run", "score"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    a = parser.parse_args()
    {"prepare": lambda: prepare(a.out), "run": lambda: run(a.out), "score": lambda: score(a.out, a.snapshot_dir)}[a.command]()
