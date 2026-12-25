"""M2.1a: variation of the ratings across the 22 scenarios and the rule properties (Card Q2.1).

    python m21a.py [--snapshot-dir DIR]

Uses the independent calculator and the snapshot only; no tool run.
"""

from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

from common import HERE, RANK, STATES, calculator, load, scenario_signature, snapshot_dir_default

BAND = ["Low", "Medium", "High"]
IMPACT = ["Negligible", "Moderate", "Critical", "Disastrous"]


def main(snapshot_dir: Path) -> None:
    snapshot = load(snapshot_dir)
    scenarios = sorted(snapshot.profiles)
    signatures = {s: scenario_signature(snapshot, s) for s in scenarios}
    groups = collections.defaultdict(list)
    for s, sig in signatures.items():
        groups[sig].append(s)

    per_technique = {}
    for technique in sorted(snapshot.techniques):
        likelihood, risk = set(), set()
        for sig in signatures.values():
            for t, kind, _c, level in sig:
                if t == technique:
                    (likelihood if kind == "likelihood" else risk).add(level)
        distinct = {tuple(x for x in sig if x[0] == technique) for sig in signatures.values()}
        per_technique[technique] = {"likelihood_levels": sorted(likelihood, key=RANK["likelihood"].get), "risk_levels": sorted(risk, key=RANK["risk"].get), "signatures": len(distinct)}

    negative = [(t, a, str(w)) for table in (snapshot.exploitability_weights, snapshot.exposure_weights) for t, ws in table.items() for a, w in ws.items() if w < 0]
    score = calculator.calculation._SATISFACTION
    state_order = score["Dissatisfied"] < score["Unknown"] < score["Satisfied"]
    likelihood_ok = all(
        RANK["likelihood"][snapshot.likelihood_matrix[a, b]] <= RANK["likelihood"][snapshot.likelihood_matrix[c, d]]
        for a in BAND for b in BAND for c in BAND for d in BAND if BAND.index(a) <= BAND.index(c) and BAND.index(b) <= BAND.index(d)
    )
    risk_ok = all(
        RANK["risk"][snapshot.risk_matrix[a, b]] <= RANK["risk"][snapshot.risk_matrix[c, d]]
        for a in RANK["likelihood"] for b in IMPACT for c in RANK["likelihood"] for d in IMPACT
        if RANK["likelihood"][a] <= RANK["likelihood"][c] and IMPACT.index(b) <= IMPACT.index(d)
    )
    checks = {"all assumption weights non-negative": not negative, "state scores order Dissatisfied < Unknown < Satisfied": state_order, "likelihood matrix non-decreasing in exploitability and exposure": likelihood_ok, "risk matrix non-decreasing in likelihood and impact": risk_ok}
    result = {"scenarios": len(scenarios), "techniques": len(per_technique), "distinct_signatures": len(groups), "groups": sorted((sorted(g) for g in groups.values()), key=lambda g: (-len(g), g)), "per_technique": per_technique, "checks": checks, "negative_weights": negative}
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "m21a_results.json").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8", newline="\n")

    name = lambda s: s.split(":", 1)[1]
    lines = ["# M2.1a Results: Knowledge-Base Variation and Rule Properties", "",
             f"Computed with the independent calculator on the snapshot (no tool run): {len(scenarios)} scenarios, {len(per_technique)} techniques. A rating signature is the likelihood per technique together with the risk level per technique and consequence (impact without the scenario suffix, Amendment 3).", "",
             f"Distinct rating signatures across the scenarios: {len(groups)}. Scenario groups that share one signature:", ""]
    for g in sorted(groups.values(), key=lambda g: (-len(g), g)):
        if len(g) > 1:
            lines.append(f"- {', '.join(name(s) for s in sorted(g))}")
    lines += ["", "| Technique | Likelihood levels | Distinct likelihood levels | Risk levels | Distinct risk levels | Distinct signatures |", "|---|---|---|---|---|---|"]
    for t, v in per_technique.items():
        lines.append(f"| {name(t)} | {', '.join(v['likelihood_levels'])} | {len(v['likelihood_levels'])} | {', '.join(v['risk_levels'])} | {len(v['risk_levels'])} | {v['signatures']} |")
    lines += ["", "## Property Checks on the Data", "", "| Check | Result |", "|---|---|"]
    lines += [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in checks.items()]
    (out / "m21a_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    main(parser.parse_args().snapshot_dir)
