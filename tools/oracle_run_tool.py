from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_oracle_sheet import CASES_R3, OVERRIDES_9, PROFILE_7, PROFILE_8, TECHNIQUE_10, Data, as_list, local  # noqa: E402

FULL = {"S": "Satisfied", "U": "Unknown", "D": "Dissatisfied"}
LETTER = {v: k for k, v in FULL.items()}
TOOL_COLUMN = 6
SERVICE_OF_CASE = {1: "portdos", 2: "portdos", 3: "datalocal", 4: "publicapp", 5: "ptracedisc", 6: "kernelmod"}


def pretty(iri: str) -> str:
    name = local(iri)
    for suffix in ("Exploitability", "Exposure"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    out = ""
    for ch in name:
        out += (" " + ch) if ch.isupper() and out else ch
    return out


class ToolRunner:
    def __init__(self, executable: Path, inputs: Path, work: Path):
        self.executable, self.inputs, self.work = executable, inputs, work
        self.runs = []

    def run(self, label: str, compose: str, overrides: dict[str, str]) -> dict:
        conf = self.work / f"{label}.conf"
        conf.write_text("".join(f"{k}={v}\n" for k, v in overrides.items()), encoding="utf-8")
        out = self.work / f"{label}.json"
        result = subprocess.run(
            [str(self.executable), "generate-factsheet", str(self.inputs / compose), "--overrides", str(conf), "-o", str(out)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        if result.returncode != 0:
            raise SystemExit(f"tool failed for {label}: {result.stderr[-400:]}")
        self.runs.append({"label": label, "compose": compose, "overrides": overrides})
        return json.loads(out.read_text(encoding="utf-8"))


def action_values(action: dict) -> dict:
    values = {
        "exploitability rating": pretty(action["csro:hasExploitabilityRating"]["@id"]),
        "exposure rating": pretty(action["csro:hasExposureRating"]["@id"]),
        "likelihood": pretty(action["csro:hasLikelihood"]["@id"]),
    }
    for impact in as_list(action["csro:causesImpact"]):
        level = impact["csro:indicates"]["csro:hasRiskLevel"]["rdfs:label"]
        values["risk level " + local(impact["@id"])] = level
    return values


def run(workbook_in: Path, workbook_out: Path, risk: Path, rule: Path, executable: Path, inputs: Path) -> dict:
    data = Data(risk, rule)
    labels = {}
    for node in json.loads(risk.read_text(encoding="utf-8"))["@graph"]:
        if node.get("@type") == "csro:ContextScenario":
            labels[node["rdfs:label"]] = local(node["@id"])
    wb = load_workbook(workbook_in)
    work = Path(tempfile.mkdtemp(prefix="oracle_tool_"))
    runner = ToolRunner(executable, inputs, work)
    r3 = {n: (t, s) for n, t, s in CASES_R3}
    values: dict[tuple, object] = {}
    notes = []

    for case, (technique, scenario) in r3.items():
        profile = {a: data.profile[scenario][a] for a in data.order}
        factsheet = runner.run(f"case{case}", "r3.yml", profile)[SERVICE_OF_CASE[case]]
        selected = labels[factsheet["MatchingContextScenario"]["ScenarioLabel"]]
        if selected != scenario:
            notes.append(f"case {case}: tool selected {selected} instead of {scenario}")
        action = next(
            (a for a in factsheet["PossibleAttackActions"] if local(a["csro:appliesTechnique"]["@id"]) == technique),
            None,
        )
        if action is None:
            notes.append(f"case {case}: tool reported no action for {technique}")
            continue
        for field, value in action_values(action).items():
            values[(case, "R3", field)] = value

    for case, spec in ((7, PROFILE_7), (8, PROFILE_8)):
        profile = {a: "Unknown" for a in data.order}
        for state, items in spec.items():
            for a in items:
                profile[a] = state
        factsheet = runner.run(f"case{case}", "empty.yml", profile)["empty"]
        values[(case, "R2", "selected scenario")] = labels[factsheet["MatchingContextScenario"]["ScenarioLabel"]]

    factsheet = runner.run("case9", "case9.yml", OVERRIDES_9)["case9"]
    for entry in factsheet["ContainerSecurityAssumptionStates"]:
        assumption = entry["AssumptionDetails"]["csro:assumptionId"]
        values[(9, "R1", f"state {assumption}")] = LETTER[entry["CalculatedSatisfactionState"]]

    case9 = wb["Case9"]
    pinned = {case9.cell(r, 1).value: FULL[case9.cell(r, 11).value] for r in range(9, 54)}
    factsheet = runner.run("case10", "case10.yml", pinned)["case10"]
    applied = {local(a["csro:appliesTechnique"]["@id"]): a for a in factsheet["PossibleAttackActions"]}
    for key in data.techniques:
        values[(10, "R4", f"applies {local(key)}")] = "yes" if local(key) in applied else "no"
    retained = set()
    if TECHNIQUE_10 in applied:
        for impact in as_list(applied[TECHNIQUE_10]["csro:causesImpact"]):
            for treatment in impact["csro:indicates"]["csro:isTreatedBy"]:
                retained.add(treatment["csro:addresses"]["csro:assumptionId"])
    for a in data.order:
        values[(10, "R5", f"retained treatment for {a}")] = "yes" if a in retained else "no"

    ws = wb["Comparison"]
    for row in range(4, ws.max_row + 1):
        key = (ws.cell(row, 1).value, ws.cell(row, 2).value, ws.cell(row, 3).value)
        if key in values:
            ws.cell(row, TOOL_COLUMN, value=values[key])
    wb.save(workbook_out)
    return {"notes": notes, "runs": runner.runs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--risk-export", type=Path, required=True)
    parser.add_argument("--rule-export", type=Path, required=True)
    parser.add_argument("--tool", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    info = run(args.workbook, args.output, args.risk_export, args.rule_export, args.tool, args.inputs)
    print(json.dumps(info["notes"], indent=2))
