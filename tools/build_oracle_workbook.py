from __future__ import annotations

import argparse
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation

from build_oracle_sheet import (
    CASES_R3,
    OVERRIDES_9,
    PROFILE_7,
    PROFILE_8,
    TECHNIQUE_10,
    TRAITS_9,
    TRAITS_10,
    Data,
    as_list,
    local,
    sha,
)

INPUT = PatternFill("solid", fgColor="FFF2CC")
HELPER = PatternFill("solid", fgColor="E7E6E6")
HEAD = PatternFill("solid", fgColor="D9E1F2")
BOLD = Font(bold=True)
STATE_LETTER = {"Satisfied": "S", "Unknown": "U", "Dissatisfied": "D"}

LIKELIHOOD_MATRIX = [
    ["Very Unlikely", "Unlikely", "Possible"],
    ["Unlikely", "Possible", "Likely"],
    ["Possible", "Likely", "Very Likely"],
]
RISK_MATRIX = [
    ["Minor", "Minor", "Minor", "Moderate"],
    ["Minor", "Moderate", "Moderate", "Moderate"],
    ["Minor", "Moderate", "Moderate", "Significant"],
    ["Minor", "Moderate", "Significant", "Major"],
    ["Moderate", "Significant", "Major", "Major"],
]
LEVELS3 = ["Low", "Medium", "High"]
LIKELIHOODS = ["Very Unlikely", "Unlikely", "Possible", "Likely", "Very Likely"]
IMPACTS = ["Negligible", "Moderate", "Critical", "Disastrous"]
POINTS = [[3, 1, 0], [2, 3, 2], [0, 1, 3]]
SDU = ["S", "U", "D"]
FIRST = 9
LAST = FIRST + 44


def check_matrices(rule_path: Path) -> None:
    graph = json.loads(rule_path.read_text(encoding="utf-8"))["@graph"]
    names = {"VeryUnlikely": "Very Unlikely", "VeryLikely": "Very Likely"}
    pretty = lambda iri: names.get(local(iri), local(iri))
    for n in graph:
        if n.get("@type") == "csro:LikelihoodCalculationRule":
            e = pretty(n["csro:hasExploitabilityRating"]["@id"]).replace("Exploitability", "")
            x = pretty(n["csro:hasExposureRating"]["@id"]).replace("Exposure", "")
            assert LIKELIHOOD_MATRIX[LEVELS3.index(e)][LEVELS3.index(x)] == pretty(n["csro:resultsIn"]["@id"])
        if n.get("@type") == "csro:RiskCalculationRule":
            l = pretty(n["csro:hasLikelihoodRating"]["@id"])
            i = pretty(n["csro:hasImpactRating"]["@id"])
            assert RISK_MATRIX[LIKELIHOODS.index(l)][IMPACTS.index(i)] == pretty(n["csro:resultsIn"]["@id"])


def head(ws, row, values, start=1):
    for i, v in enumerate(values):
        c = ws.cell(row=row, column=start + i, value=v)
        c.font = BOLD
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="top")


def validation(ws, formula: str, cells: str):
    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(cells)


def mark(cell, fill):
    cell.fill = fill


def readings(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "Readings"
    ws["A1"] = "Hand oracle: readings and instructions"
    ws["A1"].font = Font(bold=True, size=14)
    rows = [
        ("Yellow cells are yours to fill; grey cells are formula checks (their columns are grouped and collapsed, expand them after you have filled the yellow cells). Do not run the tool or the calculator before the sheet is frozen.", None),
        ("Reading A: a rule whose total weight is zero", "If all weights are zero, no measure (reflected in an assumption) is effective against the attack. Therefore the respective dimension (exploitability or exposure) is always High."),
        ("Rating used by the formulas for a zero total weight", "High"),
        ("Reading B: final tie-break", "First encountered in the snapshot. The tied scenarios are expected to return the same ratings after calculation, so the name of the selected scenario is not relevant. In case 8, name the scenario you select anyway."),
        ("Other points where the text left a choice", ""),
    ]
    for i, (a, b) in enumerate(rows, start=3):
        ws.cell(row=i, column=1, value=a).alignment = Alignment(wrap_text=True, vertical="top")
        if b is not None:
            c = ws.cell(row=i, column=2, value=b)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.fill = INPUT
    ws["A8"] = "States are written as S (Satisfied), U (Unknown), D (Dissatisfied)."
    ws.column_dimensions["A"].width = 60
    ws.column_dimensions["B"].width = 90


def tables(wb: Workbook) -> None:
    ws = wb.create_sheet("Tables")
    ws["A1"] = "Scenario-fit points (rows: scenario state; columns: deployment state)"
    ws["A1"].font = BOLD
    head(ws, 2, [""] + SDU)
    for i, s in enumerate(SDU):
        ws.cell(row=3 + i, column=1, value=s).font = BOLD
        for j in range(3):
            ws.cell(row=3 + i, column=2 + j, value=POINTS[i][j])
    ws["A8"] = "State score (S = 1, U = 0.5, D = 0) is applied in the case sheets."
    ws["A10"] = "Likelihood matrix (rows: exploitability; columns: exposure)"
    ws["A10"].font = BOLD
    head(ws, 11, [""] + LEVELS3)
    for i, level in enumerate(LEVELS3):
        ws.cell(row=12 + i, column=1, value=level).font = BOLD
        for j in range(3):
            ws.cell(row=12 + i, column=2 + j, value=LIKELIHOOD_MATRIX[i][j])
    ws["A17"] = "Risk matrix (rows: likelihood; columns: impact rating)"
    ws["A17"].font = BOLD
    head(ws, 18, [""] + IMPACTS)
    for i, level in enumerate(LIKELIHOODS):
        ws.cell(row=19 + i, column=1, value=level).font = BOLD
        for j in range(4):
            ws.cell(row=19 + i, column=2 + j, value=RISK_MATRIX[i][j])
    ws.column_dimensions["A"].width = 18
    for c in "BCDE":
        ws.column_dimensions[c].width = 16


def w1(wb: Workbook, data: Data) -> None:
    ws = wb.create_sheet("W1")
    ws["A1"] = "Worksheet W1: scenario profiles (S, U, D); columns follow the snapshot order"
    ws["A1"].font = BOLD
    head(ws, 3, ["Code"] + [f"S{i + 1:02d}" for i in range(22)])
    head(ws, 4, ["Scenario"] + data.scenarios)
    for r, a in enumerate(data.order):
        ws.cell(row=FIRST - 4 + r, column=1, value=a).font = BOLD
        for c, name in enumerate(data.scenarios):
            ws.cell(row=FIRST - 4 + r, column=2 + c, value=STATE_LETTER[data.profile[name][a]])
    ws.column_dimensions["A"].width = 12
    ws.freeze_panes = "B5"


def r3_sheet(wb: Workbook, data: Data, number: int, technique: str, scenario: str) -> dict:
    ws = wb.create_sheet(f"Case{number}")
    ref = data.techniques["csro:" + technique]["csro:referencesAttackTechnique"]["@id"]
    ws["A1"] = f"Case {number} (stage R3)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Technique: {technique} (ATT&CK {data.attack_ids[ref]})"
    ws["A3"] = f"Scenario: {scenario}"
    ws["A4"] = "Task: scores, thresholds, ratings, likelihood, and the risk level for each impact."
    head(ws, FIRST - 1, ["Assumption", "Scenario state", "State score", "Exploitability weight", "Exposure weight", "E: weight x score", "X: weight x score"])
    for r, a in enumerate(data.order):
        row = FIRST + r
        ws.cell(row=row, column=1, value=a)
        ws.cell(row=row, column=2, value=STATE_LETTER[data.profile[scenario][a]])
        ws.cell(row=row, column=3, value=f'=IF(B{row}="S",1,IF(B{row}="U",0.5,IF(B{row}="D",0,"")))')
        ws.cell(row=row, column=4, value=float(data.weights["E"][technique][a]))
        ws.cell(row=row, column=5, value=float(data.weights["X"][technique][a]))
        ws.cell(row=row, column=6, value=f"=D{row}*C{row}")
        ws.cell(row=row, column=7, value=f"=E{row}*C{row}")
    rng = lambda c: f"{c}{FIRST}:{c}{LAST}"
    head(ws, FIRST - 1, ["", "Yours", "Formula check", "Match"], start=9)
    ws.cell(row=FIRST - 1, column=9, value="Result")
    layout = {
        "E": dict(total=9, score=10, third=11, twothird=12, rating=13, w="D", s="F"),
        "X": dict(total=16, score=17, third=18, twothird=19, rating=20, w="E", s="G"),
    }
    for key, name in (("E", "Exploitability"), ("X", "Exposure")):
        p = layout[key]
        ws.cell(row=p["total"], column=9, value=f"{name}: total weight")
        ws.cell(row=p["total"], column=10, value=f"=SUM({rng(p['w'])})")
        ws.cell(row=p["score"], column=9, value=f"{name}: weighted score")
        ws.cell(row=p["score"], column=10, value=f"=SUM({rng(p['s'])})")
        ws.cell(row=p["third"], column=9, value=f"{name}: one-third of total")
        ws.cell(row=p["third"], column=10, value=f"=J{p['total']}/3")
        ws.cell(row=p["twothird"], column=9, value=f"{name}: two-thirds of total")
        ws.cell(row=p["twothird"], column=10, value=f"=2*J{p['total']}/3")
        ws.cell(row=p["rating"], column=9, value=f"{name}: rating")
        mark(ws.cell(row=p["rating"], column=10), INPUT)
        t, s = f"J{p['total']}", f"J{p['score']}"
        ws.cell(row=p["rating"], column=11, value=f'=IF({t}=0,Readings!$B$5,IF({s}*3>=2*{t},"Low",IF({s}*3>={t},"Medium","High")))')
        ws.cell(row=p["rating"], column=12, value=f'=IF(J{p["rating"]}="","",J{p["rating"]}=K{p["rating"]})')
        validation(ws, '"Low,Medium,High"', f"J{p['rating']}")
    ws.cell(row=22, column=9, value="Likelihood")
    mark(ws.cell(row=22, column=10), INPUT)
    ws.cell(
        row=22,
        column=11,
        value="=INDEX(Tables!$B$12:$D$14,MATCH(K13,Tables!$A$12:$A$14,0),MATCH(K20,Tables!$B$11:$D$11,0))",
    )
    ws.cell(row=22, column=12, value='=IF(J22="","",J22=K22)')
    validation(ws, '"Very Unlikely,Unlikely,Possible,Likely,Very Likely"', "J22")
    head(ws, 24, ["Impact", "Risk level (yours)", "Risk level (formula)", "Match", "Impact rating (static)"], start=9)
    impact_rows = []
    for i, (impact, rating) in enumerate(data.action_impacts[(technique, scenario)]):
        row = 25 + i
        impact_rows.append(row)
        ws.cell(row=row, column=9, value=impact)
        mark(ws.cell(row=row, column=10), INPUT)
        ws.cell(row=row, column=13, value=rating)
        ws.cell(
            row=row,
            column=11,
            value=f"=INDEX(Tables!$B$19:$E$23,MATCH($K$22,Tables!$A$19:$A$23,0),MATCH(M{row},Tables!$B$18:$E$18,0))",
        )
        ws.cell(row=row, column=12, value=f'=IF(J{row}="","",J{row}=K{row})')
        validation(ws, '"Minor,Moderate,Significant,Major"', f"J{row}")
    ws.cell(row=28, column=9, value="Reading choices / remarks")
    mark(ws.cell(row=28, column=10), INPUT)
    for c in "KL":
        ws.column_dimensions[c].width = 18
        ws.column_dimensions[c].hidden = True
    ws.column_dimensions["I"].width = 34
    ws.column_dimensions["J"].width = 18
    ws.column_dimensions["M"].width = 20
    ws.column_dimensions["A"].width = 14
    for c in "BCDEFG":
        ws.column_dimensions[c].width = 15
    ws.freeze_panes = f"A{FIRST}"
    return {"layout": layout, "impact_rows": impact_rows, "impacts": data.action_impacts[(technique, scenario)]}


def r2_sheet(wb: Workbook, data: Data, number: int, profile: dict) -> dict:
    ws = wb.create_sheet(f"Case{number}")
    given = {a: s for s, items in profile.items() for a in items}
    ws["A1"] = f"Case {number} (stage R2)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Deployment profile (column B): " + "; ".join(f"{k}: {', '.join(v)}" for k, v in profile.items() if v) + "; all other assumptions U."
    st, cols = 14, 22
    first_col, last_col = 3, 3 + cols - 1
    lc = col(last_col)
    st_end = st + 44
    pt = st_end + 3
    pt_end = pt + 44
    sm = pt_end + 3
    rows = dict(total=sm, exact=sm + 1, flag1=sm + 2, exact_in=sm + 3, flag2=sm + 4)
    head(ws, 12, ["", ""] + [f"S{i + 1:02d}" for i in range(cols)])
    head(ws, 13, ["Assumption", "Deployment"] + data.scenarios)
    for r, a in enumerate(data.order):
        row = st + r
        ws.cell(row=row, column=1, value=a)
        ws.cell(row=row, column=2, value=STATE_LETTER[given.get(a, "Unknown")])
        for c in range(cols):
            ws.cell(row=row, column=first_col + c, value=f"=W1!{col(2 + c)}{FIRST - 4 + r}")
    ws.cell(row=pt - 2, column=1, value="Points per assumption (formula)").font = BOLD
    for r, a in enumerate(data.order):
        row = pt + r
        ws.cell(row=row, column=1, value=a)
        for c in range(cols):
            letter = col(first_col + c)
            ws.cell(
                row=row,
                column=first_col + c,
                value=f"=INDEX(Tables!$B$3:$D$5,MATCH({letter}{st + r},Tables!$A$3:$A$5,0),MATCH($B{st + r},Tables!$B$2:$D$2,0))",
            )
    labels = ["Total points", "Exact matches", "Highest total? (1/0)", "Exact matches if highest total (else -1)", "Highest exact matches among them? (1/0)"]
    for i, label in enumerate(labels):
        ws.cell(row=sm + i, column=1, value=label).font = BOLD
    for c in range(cols):
        letter = col(first_col + c)
        ws.cell(row=rows["total"], column=first_col + c, value=f"=SUM({letter}{pt}:{letter}{pt_end})")
        ws.cell(row=rows["exact"], column=first_col + c, value=f"=SUMPRODUCT(--({letter}{st}:{letter}{st_end}=$B${st}:$B${st_end}))")
        ws.cell(row=rows["flag1"], column=first_col + c, value=f"=IF({letter}{rows['total']}=MAX($C${rows['total']}:${lc}${rows['total']}),1,0)")
        ws.cell(row=rows["exact_in"], column=first_col + c, value=f"=IF({letter}{rows['flag1']}=1,{letter}{rows['exact']},-1)")
        ws.cell(row=rows["flag2"], column=first_col + c, value=f"=IF({letter}{rows['exact_in']}=MAX($C${rows['exact_in']}:${lc}${rows['exact_in']}),1,0)")
    summary = [
        ("Highest total score", f"=MAX(C{rows['total']}:{lc}{rows['total']})", False),
        ("Scenarios with that total (stage 1)", f"=SUM(C{rows['flag1']}:{lc}{rows['flag1']})", False),
        ("Highest exact matches among them", f"=MAX(C{rows['exact_in']}:{lc}{rows['exact_in']})", False),
        ("Scenarios left after exact matches (stage 2)", f"=SUM(C{rows['flag2']}:{lc}{rows['flag2']})", False),
        ("Selected scenario (yours)", None, True),
        ("Decided at stage: total / exact matches / order (yours)", None, True),
        ("Reading choices / remarks", None, True),
    ]
    for i, (label, formula, is_input) in enumerate(summary):
        ws.cell(row=4 + i, column=1, value=label).font = BOLD
        c = ws.cell(row=4 + i, column=2, value=formula)
        if is_input:
            mark(c, INPUT)
    validation(ws, '"total,exact matches,order"', "B9")
    validation(ws, "=" + f"$C$13:${lc}$13", "B8")
    ws.column_dimensions["A"].width = 44
    ws.column_dimensions["B"].width = 18
    for c in range(first_col, last_col + 1):
        ws.column_dimensions[col(c)].width = 13
    ws.freeze_panes = f"C{st}"
    return {"rows": rows, "first_col": first_col, "cols": cols}


def case9(wb: Workbook, data: Data) -> None:
    ws = wb.create_sheet("Case9")
    ws["A1"] = "Case 9 (stage R1)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Task: the evaluated state of all 45 assumptions (S, U, D) and its origin (trait / override / default)."
    head(ws, 3, ["Traits present"], start=14)
    for i, t in enumerate(TRAITS_9):
        ws.cell(row=4 + i, column=14, value=t)
    head(ws, 3, ["Override key", "State"], start=16)
    for i, (k, v) in enumerate(OVERRIDES_9.items()):
        ws.cell(row=4 + i, column=16, value=k)
        ws.cell(row=4 + i, column=17, value=STATE_LETTER[v])
    head(ws, FIRST - 1, ["Assumption", "Category", "Description", "Presence trait", "Absence trait 1", "Absence trait 2", "Presence present?", "Absence violated?", "Individual override", "Category override", "State (yours)", "Origin (yours)"])
    for r, a in enumerate(data.order):
        row = FIRST + r
        node = data.assumption_nodes[a]
        presence = [local(x["@id"]) for x in as_list(node.get("csro:isVerifiableBy", []))]
        absence = [local(x["@id"]) for x in as_list(node.get("csro:isVerifiableByAbsence", []))]
        ws.cell(row=row, column=1, value=a)
        ws.cell(row=row, column=2, value=f'=LEFT(A{row},FIND("-",A{row})-1)')
        ws.cell(row=row, column=3, value=node["csro:description"])
        ws.cell(row=row, column=4, value=presence[0] if presence else None)
        ws.cell(row=row, column=5, value=absence[0] if len(absence) > 0 else None)
        ws.cell(row=row, column=6, value=absence[1] if len(absence) > 1 else None)
        ws.cell(row=row, column=7, value=f'=IF(D{row}="","",COUNTIF($N$4:$N$20,D{row})>0)')
        ws.cell(row=row, column=8, value=f'=IF(AND(E{row}="",F{row}=""),"",OR(AND(E{row}<>"",COUNTIF($N$4:$N$20,E{row})>0),AND(F{row}<>"",COUNTIF($N$4:$N$20,F{row})>0)))')
        ws.cell(row=row, column=9, value=f'=IFERROR(VLOOKUP(A{row},$P$4:$Q$12,2,FALSE),"")')
        ws.cell(row=row, column=10, value=f'=IFERROR(VLOOKUP(B{row},$P$4:$Q$12,2,FALSE),"")')
        mark(ws.cell(row=row, column=11), INPUT)
        mark(ws.cell(row=row, column=12), INPUT)
        for c in range(7, 11):
            mark(ws.cell(row=row, column=c), HELPER)
    validation(ws, '"S,U,D"', f"K{FIRST}:K{LAST}")
    validation(ws, '"trait,override,default"', f"L{FIRST}:L{LAST}")
    ws["A56"] = "Reading choices / remarks"
    mark(ws["B56"], INPUT)
    ws.column_dimensions["C"].width = 60
    for c, w in zip("ABDEFGHIJKL", (12, 10, 0, 22, 22, 12, 12, 12, 12, 12, 14)):
        if c != "C":
            ws.column_dimensions[c].width = w or 22
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["N"].width = 26
    ws.column_dimensions["P"].width = 14
    ws.freeze_panes = f"B{FIRST}"


def case10(wb: Workbook, data: Data) -> None:
    ws = wb.create_sheet("Case10")
    ws["A1"] = "Case 10 (stages R4 and R5)"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Evaluated assumption states: the result of case 9 (column K of sheet Case9)."
    head(ws, 3, ["Traits present"], start=12)
    for i, t in enumerate(TRAITS_10):
        ws.cell(row=4 + i, column=12, value=t)
    head(ws, 7, ["Part A: technique", "Required trait 1", "Required trait 2", "All required traits present (formula)", "Applies (yours)"])
    keys = sorted(data.techniques)
    for i, key in enumerate(keys):
        row = 8 + i
        required = [local(x["@id"]) for x in as_list(data.techniques[key]["csro:requiresTrait"])]
        ws.cell(row=row, column=1, value=local(key))
        ws.cell(row=row, column=2, value=required[0])
        ws.cell(row=row, column=3, value=required[1] if len(required) > 1 else None)
        ws.cell(row=row, column=4, value=f'=AND(COUNTIF($L$4:$L$20,B{row})>0,OR(C{row}="",COUNTIF($L$4:$L$20,C{row})>0))')
        mark(ws.cell(row=row, column=4), HELPER)
        mark(ws.cell(row=row, column=5), INPUT)
    validation(ws, '"yes,no"', "E8:E22")
    base = 27
    ws.cell(row=base - 2, column=1, value=f"Part B: treatments for the risk of {TECHNIQUE_10}").font = BOLD
    head(ws, base - 1, ["Assumption", "State (case 9)", "Exploitability weight", "Exposure weight", "Treatment addressing it", "Linked (yours)", "Retained (yours)", "Linked (formula)", "Retained (formula)"])
    for r, a in enumerate(data.order):
        row = base + r
        ws.cell(row=row, column=1, value=a)
        ws.cell(row=row, column=2, value=f'=IF(Case9!K{FIRST + r}="","",Case9!K{FIRST + r})')
        ws.cell(row=row, column=3, value=float(data.weights["E"][TECHNIQUE_10][a]))
        ws.cell(row=row, column=4, value=float(data.weights["X"][TECHNIQUE_10][a]))
        ws.cell(row=row, column=5, value=data.treatment_of[a][1])
        mark(ws.cell(row=row, column=6), INPUT)
        mark(ws.cell(row=row, column=7), INPUT)
        ws.cell(row=row, column=8, value=f"=OR(C{row}>0,D{row}>0)")
        ws.cell(row=row, column=9, value=f'=IF(B{row}="","",AND(H{row},B{row}<>"S"))')
        mark(ws.cell(row=row, column=8), HELPER)
        mark(ws.cell(row=row, column=9), HELPER)
    validation(ws, '"yes,no"', f"F{base}:G{base + 44}")
    for c in "HI":
        ws.column_dimensions[c].hidden = True
    ws[f"A{base + 46}"] = "Reading choices / remarks"
    mark(ws[f"B{base + 46}"], INPUT)
    for c, w in zip("ABCDEFG", (34, 22, 22, 24, 34, 16, 16)):
        ws.column_dimensions[c].width = w
    ws.column_dimensions["L"].width = 26
    return {"base": base, "keys": keys}


def comparison(wb: Workbook, data: Data, r3_info: dict, r2_info: dict, c10: dict) -> None:
    ws = wb.create_sheet("Comparison")
    ws["A1"] = "Comparison of oracle, calculator, and tool (calculator and tool columns are filled by import)"
    ws["A1"].font = Font(bold=True, size=12)
    head(ws, 3, ["Case", "Stage", "Field", "Oracle", "Calculator", "Tool", "Calculator = oracle", "Tool = oracle", "Calculator = tool"])
    row = [4]

    def add(case, stage, field, oracle_ref):
        r = row[0]
        for i, v in enumerate((case, stage, field, f"={oracle_ref}" if oracle_ref else None)):
            ws.cell(row=r, column=1 + i, value=v)
        ws.cell(row=r, column=7, value=f'=IF(OR(D{r}="",E{r}=""),"",D{r}=E{r})')
        ws.cell(row=r, column=8, value=f'=IF(OR(D{r}="",F{r}=""),"",D{r}=F{r})')
        ws.cell(row=r, column=9, value=f'=IF(OR(E{r}="",F{r}=""),"",E{r}=F{r})')
        row[0] += 1

    for number, technique, scenario in CASES_R3:
        info = r3_info[number]
        sheet = f"Case{number}"
        lay = info["layout"]
        for key, name in (("E", "exploitability"), ("X", "exposure")):
            p = lay[key]
            add(number, "R3", f"{name} total weight", f"{sheet}!J{p['total']}")
            add(number, "R3", f"{name} score", f"{sheet}!J{p['score']}")
            add(number, "R3", f"{name} rating", f"{sheet}!J{p['rating']}")
        add(number, "R3", "likelihood", f"{sheet}!J22")
        for r, (impact, _) in zip(info["impact_rows"], info["impacts"]):
            add(number, "R3", f"risk level {impact}", f"{sheet}!J{r}")
    for number in (7, 8):
        sheet, info = f"Case{number}", r2_info[number]
        add(number, "R2", "selected scenario", f"{sheet}!B8")
        for c, name in enumerate(data.scenarios):
            letter = col(info["first_col"] + c)
            add(number, "R2", f"points {name}", f"{sheet}!{letter}{info['rows']['total']}")
            add(number, "R2", f"exact matches {name}", f"{sheet}!{letter}{info['rows']['exact']}")
    for r, a in enumerate(data.order):
        add(9, "R1", f"state {a}", f"Case9!K{FIRST + r}")
    for i, key in enumerate(c10["keys"]):
        add(10, "R4", f"applies {local(key)}", f"Case10!E{8 + i}")
    for r, a in enumerate(data.order):
        add(10, "R5", f"retained treatment for {a}", f"Case10!G{c10['base'] + r}")
    for c, w in zip("ABCDEFGHI", (7, 7, 52, 18, 18, 18, 18, 14, 18)):
        ws.column_dimensions[c].width = w
    ws.freeze_panes = "A4"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--risk-export", type=Path, required=True)
    parser.add_argument("--rule-export", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    check_matrices(args.rule_export)
    data = Data(args.risk_export, args.rule_export)
    wb = Workbook()
    readings(wb)
    tables(wb)
    w1(wb, data)
    r3_info = {n: r3_sheet(wb, data, n, t, s) for n, t, s in CASES_R3}
    r2_info = {7: r2_sheet(wb, data, 7, PROFILE_7), 8: r2_sheet(wb, data, 8, PROFILE_8)}
    case9(wb, data)
    c10 = case10(wb, data)
    comparison(wb, data, r3_info, r2_info, c10)
    wb["Readings"]["A10"] = f"Snapshot inputs: risk export {sha(args.risk_export)}; rule export {sha(args.rule_export)}"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    wb.calculation.fullCalcOnLoad = True
    wb.save(args.output)


if __name__ == "__main__":
    main()
