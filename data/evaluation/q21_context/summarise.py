"""Writes the summaries of the calculator parts of M2.1b and M2.1d from the result files of `lattice.py` and `noisy.py`.

    python summarise.py
"""

from __future__ import annotations

import collections
import json

from common import HERE


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def name(s: str) -> str:
    return s.split(":", 1)[1]


def lattice() -> None:
    r = json.loads((HERE / "results" / "m21b_lattice_results.json").read_text(encoding="utf-8"))
    total = r["pairs"]
    by_outcome, by_transition, switched = collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter()
    for transition, changed, outcome, n in r["pairs_by"]:
        by_outcome[outcome] += n
        by_transition[transition][outcome] += n
        switched[changed] += n
    approx = r["approximation"]
    lines = ["# M2.1b and M2.1d on the Category-Level Lattice (Calculator)", "",
             f"Independent calculator, no tool run. {r['postures']} postures (nine categories, three states each, every assumption of a category carrying the category's state), each paired with all 90 single-assumption changes: {total} pairs; run time {r['seconds']} s. Pair outcome: *violated* when a likelihood (per technique) or risk level (per technique and consequence) moves against the intended relation (increase after an improvement, decrease after a worsening); *held* when ratings move only in the intended direction; *ratings unchanged* otherwise.", "",
             "## M2.1b Paired-Context Relation", "", "| Outcome | Pairs |", "|---|---|"]
    lines += [f"| {k} | {pct(v, total)} |" for k, v in by_outcome.most_common()]
    lines += ["", f"Pairs in which the matched scenario changes: {pct(switched[True], total)}; pairs without a scenario change have unchanged ratings by construction (ratings come from the matched scenario).", "",
              "| Transition | Pairs | Violated | Held | Ratings unchanged |", "|---|---|---|---|---|"]
    for t, c in sorted(by_transition.items()):
        n = sum(c.values())
        held = sum(v for k, v in c.items() if k.startswith("held"))
        lines.append(f"| {t} | {n} | {pct(c['violated'], n)} | {pct(held, n)} | {pct(c['ratings unchanged'], n)} |")
    size = r["violation_size"]
    lines += ["", f"Largest violating step (ordinal levels) per violated pair: " + ", ".join(f"{k} level(s): {v}" for k, v in sorted(size.items(), key=lambda x: int(x[0]))) + ".", ""]
    by_assumption = collections.defaultdict(collections.Counter)
    for a, outcome, n in r["by_assumption"]:
        by_assumption[a][outcome] += n
    lines += ["Violated pairs by the assumption that changes (top 10):", "", "| Assumption | Pairs | Violated |", "|---|---|---|"]
    for a, c in sorted(by_assumption.items(), key=lambda x: -x[1]["violated"])[:10]:
        lines.append(f"| {a} | {sum(c.values())} | {pct(c['violated'], sum(c.values()))} |")
    lines += ["", f"Ties in the changed profile: " + ", ".join(f"{k} {v}" for k, v in r["tie_changed"].items()) + "; ties in the base postures: " + ", ".join(f"{k} {v}" for k, v in r["tie_base"].items()) + ".", "",
              "Fit margin (points of the best scenario minus the second best) among the base postures, capped at 20:", "", "| Margin | Postures |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(r["margin"].items(), key=lambda x: int(x[0]))[:8]]
    switches = collections.Counter()
    for base, new, outcome, n in r["switch"]:
        switches[name(base), name(new), outcome] += n
    lines += ["", "Most frequent scenario switches that violate the relation:", "", "| From | To | Violating pairs |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {n} |" for (a, b, o), n in switches.most_common() if o == "violated"][:8]
    lines += ["", "## M2.1d Scenario Selection and Approximation", "", "| Scenario | Postures selecting it |", "|---|---|"]
    selection = r["selection"]
    lines += [f"| {name(s)} | {pct(n, r['postures'])} |" for s, n in sorted(selection.items(), key=lambda x: -x[1])]
    scenarios = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))["scenarios"]
    never = sorted(name(s) for s in scenarios if s not in selection)
    distance = {int(k): v for k, v in r["distance"].items()}
    count = sum(distance.values())
    mean = sum(k * v for k, v in distance.items()) / count
    running, median = 0, None
    for k in sorted(distance):
        running += distance[k]
        if median is None and running >= count / 2:
            median = k
    lines += ["", f"Scenarios never selected: {len(never)} of 22 ({', '.join(never) or 'none'}).", "",
              f"Deployment-based rating versus reported rating (same rule, own states versus matched scenario's states): likelihood differs for {pct(approx['likelihood_diff'], approx['likelihood_n'])} of technique cases and for at least one technique in {pct(approx['postures_with_likelihood_diff'], r['postures'])} of the postures; risk level differs for {pct(approx['risk_diff'], approx['risk_n'])} of technique and consequence cases and in at least one case for {pct(approx['postures_with_risk_diff'], r['postures'])} of the postures.", "",
              f"Assumptions that differ between a posture and its matched scenario (of 45): mean {mean:.1f}, median {median}, minimum {min(distance)}, maximum {max(distance)}.", ""]
    (HERE / "results" / "m21b_lattice_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


def noisy() -> None:
    path = HERE / "results" / "m21b_noisy_results.json"
    if not path.exists():
        return
    r = json.loads(path.read_text(encoding="utf-8"))
    lines = ["# M2.1b and M2.1d on Noisy Scenario Variants (Calculator)", "",
             f"Independent calculator, no tool run. Each of the 22 scenario profiles with k = 1 to 10 assumption states flipped ({r['draws']} seeded draws each): {r['base_profiles']} base profiles, each paired with all 90 single-assumption changes. Run time {r['seconds']} s.", "",
             "| k | Draws | Source scenario recovered | Same rating signature | Mean differing states (of 45) to matched scenario | Likelihood differs | Risk level differs | Pairs violated |", "|---|---|---|---|---|---|---|---|"]
    for k, v in sorted(r["by_k"].items(), key=lambda x: int(x[0])):
        rec, ap, po = v["recovered"], v["approx"], v["pair_outcomes"]
        pairs = sum(po.values())
        lines.append(f"| {k} | {rec['draws']} | {pct(rec['scenario'], rec['draws'])} | {pct(rec['signature'], rec['draws'])} | {ap['differing_states'] / rec['draws']:.1f} | {pct(ap['likelihood_diff'], ap['likelihood_n'])} | {pct(ap['risk_diff'], ap['risk_n'])} | {pct(po.get('violated', 0), pairs)} |")
    (HERE / "results" / "m21b_noisy_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    lattice()
    noisy()
