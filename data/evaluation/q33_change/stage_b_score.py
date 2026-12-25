"""Scores M3.3d Stage B: the weight edit carried through the export queries.

    python stage_b_score.py --stage-a DIR --stage-b DIR
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import m33d
from m33d import EXPORT, calc_records, calculator, changed, f1_overrides, read, tool_records

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def pct(a, b):
    return f"{a}/{b}"


def main(stage_a: Path, stage_b: Path) -> None:
    labels = {n["rdfs:label"]: n["@id"] for n in read(m33d.TOOL_DATA / EXPORT / "risk_export.jsonld")["@graph"] if n.get("@type") == "csro:ContextScenario"}
    shipped_base = tool_records(read(stage_a / "base_run" / "base.json"), labels)
    traits = sorted(shipped_base["traits"])
    overrides = f1_overrides()
    run = stage_b / "stage_b_run"
    tool_base = tool_records(read(run / "regen_base.json"), labels)
    tool_edit = tool_records(read(run / "regen_edited.json"), labels)
    calc_base = calc_records(calculator.load_snapshot(stage_b / "calc" / "base" / "risk_export.jsonld", stage_b / "calc" / "base" / "rule_export.jsonld"), traits, overrides)
    calc_edit = calc_records(calculator.load_snapshot(stage_b / "calc" / "edited" / "risk_export.jsonld", stage_b / "calc" / "edited" / "rule_export.jsonld"), traits, overrides)
    stage_a_rows = {r["edit"]: r for r in json.loads((RESULTS / "m33d_results.json").read_text(encoding="utf-8"))["rows"]}
    e2 = stage_a_rows["E2-weight"]
    result = {
        "regenerated_base_equals_shipped_base": tool_base["records"] == shipped_base["records"] and tool_base["states"] == shipped_base["states"] and tool_base["scenario"] == shipped_base["scenario"],
        "tool_change_after_regeneration": changed(tool_base, tool_edit), "calculator_change_after_regeneration": changed(calc_base, calc_edit),
        "tool_equals_calculator_after_regeneration": tool_edit["records"] == calc_edit["records"] and tool_edit["states"] == calc_edit["states"] and tool_edit["scenario"] == calc_edit["scenario"],
        "stage_a_tool_change_without_regeneration": e2["tool_change"], "stage_a_calculator_change": e2["calculator_change"],
    }
    result["same_changed_records_as_stage_a_calculator_expectation"] = json.loads(json.dumps(result["tool_change_after_regeneration"]["records"])) == e2["calculator_change"]["records"]
    (RESULTS / "m33d_stage_b_results.json").write_text(json.dumps(result, indent=1), encoding="utf-8", newline="\n")
    tc, cc, ta = result["tool_change_after_regeneration"], result["calculator_change_after_regeneration"], e2["tool_change"]
    parts = lambda d: ", ".join(f"{k} {v}" for k, v in d["parts"].items()) or "none"
    print(json.dumps({k: v for k, v in result.items() if "equals" in k or "same" in k}, indent=1))
    print("tool after regeneration:", len(tc["records"]), parts(tc), "| calculator:", len(cc["records"]), parts(cc), "| stage A tool (no regeneration):", len(ta["records"]), parts(ta))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage-a", type=Path, required=True)
    parser.add_argument("--stage-b", type=Path, required=True)
    a = parser.parse_args()
    main(a.stage_a, a.stage_b)
