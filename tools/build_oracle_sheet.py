from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

CASES_R3 = [
    (1, "ContainerPrivilegedPortNetworkDoS", "AirGappedScenario"),
    (2, "ContainerPrivilegedPortNetworkDoS", "NetworkHardenedScenario"),
    (3, "ContainerDataFromLocalSystem", "BasicContainerSecurityScenario"),
    (4, "ContainerExploitPublicFacingApp", "HybridCloudScenario"),
    (5, "ContainerPtraceProcessDiscovery", "ProductionScenario"),
    (6, "ContainerKernelModuleLoading", "HardenedScenario"),
]
PROFILE_7 = {"Satisfied": ["AUTH-1", "AUTH-2", "NET-2", "RTS-3", "SCM-1"], "Dissatisfied": []}
PROFILE_8 = {
    "Satisfied": ["CIC-1", "MON-6", "NET-1", "RTS-1", "RTS-5", "SCM-1"],
    "Dissatisfied": ["RTS-3"],
}
TRAITS_9 = ["cap_drop_all", "cap_add_CAP_NET_ADMIN", "read_only_filesystem", "dockerfile_analyzed", "host_pid", "privileged_port"]
OVERRIDES_9 = {"CIC": "Satisfied", "CIC-5": "Dissatisfied", "IMG-1": "Satisfied", "RTS-2": "Dissatisfied"}
TRAITS_10 = ["host_pid", "cap_add_CAP_SYS_PTRACE", "cap_add_CAP_NET_ADMIN", "privileged_port", "layer2_network"]
TECHNIQUE_10 = "ContainerPtraceProcessDiscovery"


def as_list(value):
    return value if isinstance(value, list) else [value]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local(iri: str) -> str:
    return iri.split(":", 1)[1]


def assumption_key(assumption_id: str):
    code, number = assumption_id.split("-")
    return code, int(number)


class Data:
    def __init__(self, risk_path: Path, rule_path: Path):
        risk = json.loads(risk_path.read_text(encoding="utf-8"))["@graph"]
        rule = json.loads(rule_path.read_text(encoding="utf-8"))["@graph"]
        by_type = lambda graph, t: [n for n in graph if n.get("@type") == t]
        self.assumption_ids = {n["@id"]: n["csro:assumptionId"] for n in by_type(risk, "csro:ContainerSecurityAssumption")}
        self.assumption_nodes = {n["csro:assumptionId"]: n for n in by_type(risk, "csro:ContainerSecurityAssumption")}
        self.order = sorted(self.assumption_ids.values(), key=assumption_key)
        in_scenario = {n["@id"]: n for n in by_type(risk, "csro:AssumptionInScenario")}
        self.scenarios = []
        self.profile = {}
        for node in by_type(risk, "csro:ContextScenario"):
            name = local(node["@id"])
            self.scenarios.append(name)
            self.profile[name] = {
                self.assumption_ids[in_scenario[x["@id"]]["csro:forAssumption"]["@id"]]: local(
                    in_scenario[x["@id"]]["csro:hasSatisfactionState"]["@id"]
                )
                for x in node["csro:includesAssumption"]
            }
        weights = {
            n["@id"]: (self.assumption_ids[n["csro:refersToAssumption"]["@id"]], Fraction(n["csro:weightValue"]["@value"]))
            for n in by_type(rule, "csro:AssumptionWeight")
        }
        self.weights = {"E": {}, "X": {}}
        for t, key in (("csro:ExploitabilityCalculationRule", "E"), ("csro:ExposureCalculationRule", "X")):
            for n in by_type(rule, t):
                self.weights[key][local(n["csro:appliesTo"]["@id"])] = dict(weights[w["@id"]] for w in n["csro:hasWeight"])
        self.techniques = {n["@id"]: n for n in by_type(risk, "csro:ContainerAttackTechnique")}
        self.attack_ids = {
            n["@id"]: n["d3f:attack-id"] for n in by_type(risk, "d3f:ATTACKEnterpriseTechnique")
        }
        impacts = {n["@id"]: n for n in by_type(risk, "csro:Impact")}
        self.action_impacts = {}
        for n in by_type(risk, "csro:AttackAction"):
            key = (local(n["csro:appliesTechnique"]["@id"]), local(n["csro:inContext"]["@id"]))
            self.action_impacts[key] = [
                (local(i["@id"]), local(impacts[i["@id"]]["csro:hasImpactRating"]["@id"]))
                for i in as_list(n["csro:causesImpact"])
            ]
        self.treatment_of = {}
        for n in by_type(risk, "csro:RiskTreatment"):
            self.treatment_of[self.assumption_ids[n["csro:addresses"]["@id"]]] = (local(n["@id"]), n["rdfs:label"])


def short(state: str) -> str:
    return {"Satisfied": "S", "Unknown": "U", "Dissatisfied": "D"}[state]


def num(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else str(float(value))


def r3_case(data: Data, number: int, technique: str, scenario: str) -> str:
    reference = data.techniques["csro:" + technique]["csro:referencesAttackTechnique"]["@id"]
    attack = data.attack_ids[reference]
    lines = [
        f"### Case {number} (stage R3)",
        "",
        f"- Technique: `{technique}` (ATT&CK `{attack}`).",
        f"- Scenario: `{scenario}`.",
        "- Impacts of this action in this scenario (static data): "
        + "; ".join(f"`{i}` with impact rating {r}" for i, r in data.action_impacts[(technique, scenario)])
        + ".",
        "- Task: weighted exploitability and exposure scores, thresholds, ratings, likelihood, and the risk level for each impact.",
        "",
        "| Assumption | Scenario state | Exploitability weight | Exposure weight | E: weight x score | X: weight x score |",
        "|---|---|---|---|---|---|",
    ]
    for a in data.order:
        lines.append(
            f"| {a} | {short(data.profile[scenario][a])} | {num(data.weights['E'][technique][a])} | {num(data.weights['X'][technique][a])} | | |"
        )
    lines += [
        "",
        "```",
        f"Case {number}",
        "Exploitability: score ____  total weight ____  one-third ____  two-thirds ____  rating ____",
        "Exposure:       score ____  total weight ____  one-third ____  two-thirds ____  rating ____",
        "Likelihood: ____",
        "Risk level per impact (impact id: level): ____",
        "Reading choices / remarks: ____",
        "```",
        "",
    ]
    return "\n".join(lines)


def r2_case(data: Data, number: int, profile: dict) -> str:
    codes = {name: f"S{idx + 1:02d}" for idx, name in enumerate(data.scenarios)}
    given = {a: s for s, items in profile.items() for a in items}
    lines = [
        f"### Case {number} (stage R2)",
        "",
        "- Evaluated deployment profile: "
        + "; ".join(f"{state}: {', '.join(items)}" for state, items in profile.items() if items)
        + "; all other assumptions Unknown.",
        "- Task: points and exact matches of every scenario (worksheet W1 gives the scenario states), the selected scenario, and the stage of the selection rule that decided it.",
        "",
        "| Scenario code | Scenario | Points | Exact matches |",
        "|---|---|---|---|",
    ]
    for name in data.scenarios:
        lines.append(f"| {codes[name]} | {name} | | |")
    lines += [
        "",
        "```",
        f"Case {number}",
        "Highest total score: ____  scenarios with that score: ____",
        "Highest exact-match count among them: ____  scenarios with that count: ____",
        "Selected scenario: ____  decided at stage (total / exact matches / order): ____",
        "Reading choices / remarks: ____",
        "```",
        "",
        "Deployment state of each assumption (for convenience):",
        "",
        "| " + " | ".join(data.order) + " |",
        "|" + "---|" * len(data.order),
        "| " + " | ".join(short(given.get(a, "Unknown")) for a in data.order) + " |",
        "",
    ]
    return "\n".join(lines)


def case9(data: Data) -> str:
    lines = [
        "### Case 9 (stage R1)",
        "",
        f"- Traits present: {', '.join('`' + t + '`' for t in TRAITS_9)}.",
        "- Overrides: " + ", ".join(f"`{k}` = {v}" for k, v in OVERRIDES_9.items()) + ".",
        "- Task: the evaluated state of all 45 assumptions.",
        "- Verification relations in the snapshot (all assumptions that have one):",
        "",
        "| Assumption | Verifiable by presence of | Verifiable by absence of |",
        "|---|---|---|",
    ]
    for a in data.order:
        node = data.assumption_nodes[a]
        if "csro:isVerifiableBy" in node or "csro:isVerifiableByAbsence" in node:
            presence = ", ".join(f"`{local(x['@id'])}`" for x in as_list(node.get("csro:isVerifiableBy", []))) or "-"
            absence = ", ".join(f"`{local(x['@id'])}`" for x in as_list(node.get("csro:isVerifiableByAbsence", []))) or "-"
            lines.append(f"| {a} | {presence} | {absence} |")
    lines += ["", "| Assumption | Description | State | Origin (trait / override / default) |", "|---|---|---|---|"]
    for a in data.order:
        lines.append(f"| {a} | {data.assumption_nodes[a]['csro:description']} | | |")
    lines += ["", "```", "Case 9", "Reading choices / remarks: ____", "```", ""]
    return "\n".join(lines)


def case10(data: Data) -> str:
    lines = [
        "### Case 10 (stages R4 and R5)",
        "",
        f"- Traits present: {', '.join('`' + t + '`' for t in TRAITS_10)}.",
        "- Evaluated assumption states: the result of case 9.",
        "- Task part A: which of the 15 techniques have an attack action that applies (stage R4).",
        "",
        "| Technique | Required traits | Applies (yes/no) |",
        "|---|---|---|",
    ]
    for key in sorted(data.techniques):
        node = data.techniques[key]
        required = ", ".join(f"`{local(x['@id'])}`" for x in as_list(node["csro:requiresTrait"]))
        lines.append(f"| {local(key)} | {required} | |")
    lines += [
        "",
        f"- Task part B: the treatments listed for the risk of technique `{TECHNIQUE_10}` (stage R5), with their exploitability and exposure weights. The treatment links of a risk are the treatments addressing assumptions that have a positive weight in either rule of the technique.",
        "",
        "| Assumption | State (from case 9) | Exploitability weight | Exposure weight | Treatment addressing it | Linked (yes/no) | Retained (yes/no) |",
        "|---|---|---|---|---|---|---|",
    ]
    for a in data.order:
        lines.append(
            f"| {a} | | {num(data.weights['E'][TECHNIQUE_10][a])} | {num(data.weights['X'][TECHNIQUE_10][a])} | {data.treatment_of[a][1]} | | |"
        )
    lines += ["", "```", "Case 10", "Reading choices / remarks: ____", "```", ""]
    return "\n".join(lines)


def worksheet_w1(data: Data) -> str:
    codes = [f"S{idx + 1:02d}" for idx in range(len(data.scenarios))]
    lines = [
        "## Worksheet W1: Scenario Profiles",
        "",
        "S = Satisfied, U = Unknown, D = Dissatisfied. Columns follow the order of the scenarios in the snapshot.",
        "",
        "| Code | Scenario |",
        "|---|---|",
    ]
    lines += [f"| {c} | {n} |" for c, n in zip(codes, data.scenarios)]
    lines += ["", "| Assumption | " + " | ".join(codes) + " |", "|---|" + "---|" * len(codes)]
    for a in data.order:
        lines.append(f"| {a} | " + " | ".join(short(data.profile[n][a]) for n in data.scenarios) + " |")
    lines.append("")
    return "\n".join(lines)


HEADER = """# Hand Oracle: Case Sheet

Purpose: an independent, hand-computed reading of the written specification, fixed before any program output is seen.
The sheet contains inputs only (states, weights, relations from the snapshot); it contains no results.

## Rules for Filling the Sheet

1. Compute only with the procedure of the specification (Chapter 5) and the weights and profiles in the tables; do not estimate new weights and do not run the tool or the calculator before the sheet is frozen.
2. Write your reading of a point where the text may admit more than one answer in the reading section below before computing the cases that depend on it.
3. If the text does not decide a point, write `gap`, name the two readings, and compute the case under both readings.
4. Fill the answer blocks; leave nothing implicit. Put reasoning only in the remarks fields.
5. Freeze the sheet in a commit before any comparison.

## Readings Fixed Before Computing

```
Reading A (rule whose weights are all zero; cases 5 and 10): ____
Reading B (final tie-break "first encountered in the snapshot"; case 8): ____
Other points where the text left a choice: ____
```

## Source of the Inputs

Snapshot data: {risk_hash} (risk export without computed ratings), {rule_hash} (rule export).

"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--risk-export", type=Path, required=True)
    parser.add_argument("--rule-export", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = Data(args.risk_export, args.rule_export)
    parts = [HEADER.format(risk_hash=sha(args.risk_export), rule_hash=sha(args.rule_export))]
    parts.append(worksheet_w1(data))
    parts.append("## Cases\n")
    for number, technique, scenario in CASES_R3:
        parts.append(r3_case(data, number, technique, scenario))
    parts.append(r2_case(data, 7, PROFILE_7))
    parts.append(r2_case(data, 8, PROFILE_8))
    parts.append(case9(data))
    parts.append(case10(data))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(parts), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
