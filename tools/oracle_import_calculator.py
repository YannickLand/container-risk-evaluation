from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "data" / "evaluation"))
import calculator  # noqa: E402

from build_oracle_sheet import CASES_R3, OVERRIDES_9, TRAITS_9, TRAITS_10, TECHNIQUE_10  # noqa: E402

LETTER = {"Satisfied": "S", "Unknown": "U", "Dissatisfied": "D"}
FULL = {"S": "Satisfied", "U": "Unknown", "D": "Dissatisfied"}
CALCULATOR_COLUMN = 5


def number(text: str) -> float:
    return float(text)


def run(workbook_in: Path, workbook_out: Path, risk: Path, rule: Path) -> None:
    snapshot = calculator.load_snapshot(str(risk), str(rule))
    wb = load_workbook(workbook_in)
    ws = wb["Comparison"]
    r3 = {n: (t, s) for n, t, s in CASES_R3}

    oracle_states = {}
    case9 = wb["Case9"]
    for row in range(9, 54):
        oracle_states[case9.cell(row, 1).value] = FULL[
            wb["Case9"].cell(row, 11).value
        ] if case9.cell(row, 11).value else None

    states9 = calculator.states(
        {"traits": TRAITS_9, "overrides": {k: v for k, v in OVERRIDES_9.items()}}, snapshot
    )["assumption_states"]
    scen_cache = {}
    ratings_cache = {}

    def scenario_for(case: int, profile: dict[str, str]):
        if case not in scen_cache:
            scen_cache[case] = calculator.scenario({"assumption_states": profile}, snapshot)
        return scen_cache[case]

    profiles = {7: None, 8: None}
    for case in (7, 8):
        sheet = wb[f"Case{case}"]
        profiles[case] = {
            sheet.cell(row, 1).value: FULL[sheet.cell(row, 2).value] for row in range(14, 59)
        }

    actions10 = calculator.actions({"scenario": "csro:HybridCloudScenario", "traits": TRAITS_10}, snapshot)
    applied = {a["technique"] for a in actions10["actions"]}
    states10 = {a: s for a, s in oracle_states.items()}
    treatments10 = calculator.treatments(
        {"scenario": "csro:HybridCloudScenario", "traits": TRAITS_10, "assumption_states": states10}, snapshot
    )
    retained10 = {
        t["assumption"]
        for entry in treatments10["risks"]
        if entry["action"].startswith("csro:" + TECHNIQUE_10)
        for t in entry["treatments"]
    }

    for row in range(4, ws.max_row + 1):
        case, stage, field = ws.cell(row, 1).value, ws.cell(row, 2).value, ws.cell(row, 3).value
        value = None
        if stage == "R3":
            technique, scenario = r3[case]
            if case not in ratings_cache:
                ratings_cache[case] = calculator.ratings({"scenario": "csro:" + scenario}, snapshot)
            entry = next(t for t in ratings_cache[case]["techniques"] if t["technique"] == "csro:" + technique)
            if field.startswith("exploitability") or field.startswith("exposure"):
                key, what = field.split(" ", 1)
                part = entry[key]
                value = {
                    "total weight": number(part["total_weight"]),
                    "score": number(part["score"]),
                    "rating": part["rating"],
                }[what]
            elif field == "likelihood":
                value = entry["likelihood"]
            elif field.startswith("risk level "):
                impact = "csro:" + field[len("risk level "):]
                value = next(r["risk_level"] for r in entry["risks"] if r["impact"] == impact)
        elif stage == "R2":
            result = scenario_for(case, profiles[case])
            if field == "selected scenario":
                value = result["selected"].split(":", 1)[1]
            else:
                kind, name = field.split(" ", 1) if field.startswith("points") else ("exact", field[len("exact matches "):])
                item = next(s for s in result["scores"] if s["scenario"] == "csro:" + name)
                value = item["points"] if kind == "points" else item["exact_matches"]
        elif stage == "R1":
            value = LETTER[states9[field.split(" ", 1)[1]]]
        elif stage == "R4":
            value = "yes" if "csro:" + field.split(" ", 1)[1] in applied else "no"
        elif stage == "R5":
            assumption = field.rsplit(" ", 1)[1]
            value = "yes" if assumption in retained10 else "no"
        ws.cell(row, CALCULATOR_COLUMN, value=value)
    wb.save(workbook_out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--risk-export", type=Path, required=True)
    parser.add_argument("--rule-export", type=Path, required=True)
    args = parser.parse_args()
    run(args.workbook, args.output, args.risk_export, args.rule_export)
