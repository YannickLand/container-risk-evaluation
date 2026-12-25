"""Paired-context analysis (M2.1b) and scenario approximation (M2.1d) with the independent calculator.

A pair differs in exactly one assumption state. Ratings reported by the tool come from the matched scenario, so the reported rating
signature of a profile is the signature of the scenario that `calculator.scenario` selects for it. Expected relation (fixed in advance):
after an improvement (Dissatisfied to Unknown, Unknown to Satisfied, Dissatisfied to Satisfied) no likelihood or risk level increases;
after a worsening (the reverse) none decreases. Likelihood is compared per technique and risk level per technique and consequence.
"""

from __future__ import annotations

import collections
import itertools

from common import RANK, STATES, calculator, consequence, scenario_signature

ORDER = {s: i for i, s in enumerate(STATES)}


class Context:
    def __init__(self, snapshot):
        self.snapshot = snapshot
        self.assumptions = sorted(snapshot.assumptions, key=lambda a: (a.split("-")[0], int(a.split("-")[1])))
        self.scenarios = sorted(snapshot.profiles)
        self.vectors = {}
        for s in self.scenarios:
            self.vectors[s] = {(t, kind, c): RANK[kind][level] for t, kind, c, level in scenario_signature(snapshot, s)}
        self.keys = sorted(next(iter(self.vectors.values())))
        self.diff = {}
        for a, b in itertools.product(self.scenarios, repeat=2):
            va, vb = self.vectors[a], self.vectors[b]
            deltas = [vb[k] - va[k] for k in self.keys]
            self.diff[a, b] = (sum(d > 0 for d in deltas), sum(d < 0 for d in deltas), max(deltas), -min(deltas))
        # impact rating per (technique, consequence) for the deployment-based comparison
        self.impact_rating = {}
        for action in snapshot.actions.values():
            for impact in action.impacts:
                self.impact_rating[action.technique, consequence(impact, action.scenario)] = snapshot.impacts[impact].rating

    def match(self, profile: dict[str, str]) -> tuple[str, str, int]:
        result = calculator.scenario({"assumption_states": profile}, self.snapshot)
        points = sorted((s["points"] for s in result["scores"]), reverse=True)
        return result["selected"], result["tie_stage"], points[0] - points[1]

    def relation(self, transition: str, old: str, new: str) -> tuple[str, int]:
        """Outcome of the intended relation for a change between the scenarios selected for the two profiles."""
        up, down, max_up, max_down = self.diff[old, new]
        improvement = ORDER[transition.split("->")[1]] > ORDER[transition.split("->")[0]]
        if improvement:
            return ("violated" if up else "held, ratings decreased" if down else "ratings unchanged"), max_up
        return ("violated" if down else "held, ratings increased" if up else "ratings unchanged"), max_down


def pairs_of(ctx: Context, profile: dict[str, str], base_scenario: str, counters: dict, samples: list, label: str) -> None:
    for assumption in ctx.assumptions:
        old = profile[assumption]
        for new in STATES:
            if new == old:
                continue
            changed = dict(profile)
            changed[assumption] = new
            selected, tie, _margin = ctx.match(changed)
            transition = f"{old}->{new}"
            if selected == base_scenario:
                outcome, size = "ratings unchanged", 0
            else:
                outcome, size = ctx.relation(transition, base_scenario, selected)
            counters["pairs"][transition, selected != base_scenario, outcome] += 1
            counters["by_assumption"][assumption, outcome] += 1
            counters["tie_changed"][tie] += 1
            if selected != base_scenario:
                counters["switch"][base_scenario, selected, outcome] += 1
            if outcome == "violated":
                counters["violation_size"][size] += 1
                if len(samples) < 40:
                    samples.append({"base": label, "assumption": assumption, "transition": transition, "from": base_scenario, "to": selected})


def new_counters() -> dict:
    return {"pairs": collections.Counter(), "by_assumption": collections.Counter(), "tie_changed": collections.Counter(), "switch": collections.Counter(), "violation_size": collections.Counter()}


def approximation(ctx: Context, profile: dict[str, str], selected: str) -> dict:
    """Deployment-based ratings (profile) versus reported ratings (matched scenario), per technique and consequence."""
    own = calculator.ratings({"profile": profile}, ctx.snapshot)["techniques"]
    reported = ctx.vectors[selected]
    likelihood_diff = risk_diff = likelihood_n = risk_n = 0
    for row in own:
        technique = row["technique"]
        likelihood_n += 1
        likelihood_diff += RANK["likelihood"][row["likelihood"]] != reported[technique, "likelihood", ""]
        own_risk = {r["impact_rating"]: r["risk_level"] for r in row["risks"]}
        for (t, kind, consequence_name), rank in reported.items():
            if t == technique and kind == "risk":
                risk_n += 1
                expected = own_risk[ctx.impact_rating[t, consequence_name]]
                risk_diff += RANK["risk"][expected] != rank
    differing_states = sum(profile[a] != ctx.snapshot.profiles[selected][a] for a in ctx.assumptions)
    return {"likelihood_diff": likelihood_diff, "likelihood_n": likelihood_n, "risk_diff": risk_diff, "risk_n": risk_n, "differing_states": differing_states}
