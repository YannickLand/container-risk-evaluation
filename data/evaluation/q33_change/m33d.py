"""M3.3d: knowledge change and stale results (Card Q3.3), Stage A: edits of a copy of the knowledge snapshot.

    python m33d.py run   --out DIR      build the edited data directories, run the tool in the evaluated image (F1 with its override file)
    python m33d.py score --out DIR      compare the tool with the independent calculator on the edited data

Each edit is applied to the tool's original exports and to the calculator's copy of the snapshot (computed ratings stripped). Edits that need a search
(weight, scenario) are chosen with the calculator on the baseline before any edited run (rules in `choose_*`). The tool reads precomputed ratings and
precomputed risk levels from the risk export and the weights of treatments from the rule export.
"""

from __future__ import annotations
import os

import argparse
import collections
import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
Q21 = ROOT / "data" / "evaluation" / "q21_context"
RESULTS = HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
TOOL_DATA = Path(os.environ.get("TOOL_REPO", "../container-risk-factsheet")) / "data"
EXPORT = Path("tra_model/query_results/15_full_csro")
sys.path.insert(0, str(Q21))
sys.path.insert(0, str(Q11))

from common import calculator, load, snapshot_dir_default  # noqa: E402

TECHNIQUE = "csro:ContainerPtraceInjection"
CLONE_SOURCE = "ContainerPtraceProcessDiscovery"
IMPACT_ORDER = ["Negligible", "Moderate", "Critical", "Disastrous"]


def as_list(value):
    return value if isinstance(value, list) else [value]


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, document) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document), encoding="utf-8")


def index(graph):
    return {n["@id"]: n for n in graph}


def f1_overrides() -> dict:
    out = {}
    for line in (Q11 / "fixtures" / "F1" / "assumptions.conf").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            key, _, value = line.partition("=")
            out[key.strip()] = value.strip()
    return out


# ---- edits (each takes risk graph, rule graph, parameters; returns nothing) -----------------------------------------

def edit_impact(risk, rule, p):
    node = index(risk)[p["impact"]]
    node["csro:hasImpactRating"] = {"@id": p["to"]}


def edit_weight(risk, rule, p):
    node = index(rule)[p["weight"]]
    node["csro:weightValue"] = {"@value": p["value"], "@type": "xsd:decimal"}


def edit_scenario(risk, rule, p):
    node = index(risk)[p["node"]]
    node["csro:hasSatisfactionState"] = {"@id": p["state"]}


def clone_node(node, old: str, new: str):
    text = json.dumps(node).replace(old, new)
    return json.loads(text)


def edit_new_technique(risk, rule, p):
    idx_r, idx_u = index(risk), index(rule)
    old = CLONE_SOURCE
    new = old + "Clone"
    additions_r, additions_u = [], []
    for n in risk:
        if n.get("@type") == "csro:AttackAction" and n.get("csro:appliesTechnique", {}).get("@id") == "csro:" + old:
            action = clone_node(n, old, new)
            for impact_ref in as_list(n["csro:causesImpact"]):
                impact = copy.deepcopy(idx_r[impact_ref["@id"]])
                impact["@id"] += "Clone"
                risk_node = copy.deepcopy(idx_r[impact["csro:indicates"]["@id"]])
                risk_node["@id"] += "Clone"
                impact["csro:indicates"] = {"@id": risk_node["@id"]}
                additions_r += [impact, risk_node]
            action["csro:causesImpact"] = [{"@id": r["@id"] + "Clone"} for r in as_list(n["csro:causesImpact"])]
            action["@id"] = n["@id"].replace(old, new)
            additions_r.append(action)
        if n["@id"] == "csro:" + old:
            technique = copy.deepcopy(n)
            technique["@id"] = "csro:" + new
            technique["csro:requiresTrait"] = [{"@id": "csro:host_pid"}]
            additions_r.append(technique)
    for n in rule:
        if old in n["@id"] and n["@id"] not in ("csro:" + old,) and n.get("@type") != "csro:LikelihoodCalculationRule":
            additions_u.append(clone_node(n, old, new))
        if n["@id"] == "csro:" + old:
            technique = copy.deepcopy(n)
            technique["@id"] = "csro:" + new
            additions_u.append(technique)
    risk.extend(additions_r)
    rule.extend(additions_u)


def edit_verifier_existing(risk, rule, p):
    for graph in (risk, rule):
        for n in graph:
            if n["@id"] == "csro:RTS_7":
                n["csro:isVerifiableByAbsence"] = [{"@id": "csro:host_network"}]


def edit_verifier_new(risk, rule, p):
    risk.append({"@id": "csro:selinux_enabled", "@type": "csro:ContainerDeploymentTrait", "csro:description": "SELinux is enabled (fixture trait without an extractor)"})
    for graph in (risk, rule):
        for n in graph:
            if n["@id"] == "csro:RTS_6":
                n["csro:isVerifiableBy"] = [{"@id": "csro:selinux_enabled"}]


EDITS = {"E1-impact-rating": edit_impact, "E2-weight": edit_weight, "E3-scenario-profile": edit_scenario, "E4-new-technique": edit_new_technique, "E5a-verifier-existing-trait": edit_verifier_existing, "E5b-verifier-new-trait": edit_verifier_new}
KINDS = {
    "E1-impact-rating": "an impact rating", "E2-weight": "an assumption weight", "E3-scenario-profile": "a scenario assignment (one assumption state of a scenario profile)",
    "E4-new-technique": "a new technique (clone of an existing one with its own trait requirement)", "E5a-verifier-existing-trait": "a new detector from an existing trait (verifier link only)", "E5b-verifier-new-trait": "a new detector from a new trait (verifier link and trait node)",
}
COMPONENTS = {
    "E1-impact-rating": "ontology source; ratings export query (the risk level is precomputed from likelihood and impact rating); tool code none; image or data directory",
    "E2-weight": "ontology source; rule export; ratings export query (exploitability, exposure, likelihood, risk are precomputed); tool code none; image or data directory",
    "E3-scenario-profile": "ontology source (scenario assignment); ratings export query (ratings of the scenario depend on its profile); tool code none; image or data directory",
    "E4-new-technique": "ontology source (technique, actions, impacts, weights); both export queries; tool code none; image or data directory",
    "E5a-verifier-existing-trait": "ontology source (verifier link); risk export; tool code none (the trait is already extracted); image or data directory",
    "E5b-verifier-new-trait": "ontology source (verifier link and trait); risk export; tool code (trait extractor must emit the trait); image or data directory",
}


# ---- choices made with the calculator on the baseline ----------------------------------------------------------------

def deployment(base_out: dict):
    service = next(iter(base_out.values()))
    traits = sorted(t["id"] for t in service["DeploymentTraits"])
    return service, traits


def reported_ratings(output: dict) -> dict:
    """(technique, consequence) -> ratings and risk level as reported (without treatments) from a calculator `all` output."""
    scenario = output["scenario"]["selected"].split(":")[1]
    records = {}
    for action in output["actions"]:
        for r in action["risks"]:
            impact = r["impact"].split(":")[1]
            consequence = impact[: -len("_" + scenario)] if impact.endswith("_" + scenario) else impact
            records[action["technique"], consequence] = (r["impact_rating"], r["exploitability"], r["exposure"], r["likelihood"], r["risk_level"])
    return records


def choose_params(snapshot, traits: list[str], overrides: dict, risk_graph, rule_graph) -> dict:
    request = {"service_id": "s", "traits": traits, "overrides": overrides}
    baseline = calculator.all(request, snapshot)
    scenario0 = baseline["scenario"]["selected"]
    states = baseline["assumption_states"]
    base_records = reported_ratings(baseline)
    f1_techniques = sorted({a["technique"] for a in baseline["actions"]})
    idx = index(risk_graph)
    # E1: first impact (sorted by technique) of the reported actions whose risk level changes when its impact rating is set to another value
    chosen_impact = None
    for action in sorted(baseline["actions"], key=lambda a: a["technique"]):
        for impact_id in action["impacts"]:
            current = snapshot.impacts[impact_id].rating
            for name in ("Moderate", "Critical", "Disastrous"):
                if name == current:
                    continue
                snap = snapshot_with(snapshot, impacts={impact_id: name})
                after = reported_ratings(calculator.all(request, snap))
                if {k: v[4] for k, v in after.items()} != {k: v[4] for k, v in base_records.items()}:
                    chosen_impact = {"impact": impact_id, "from": f"csro:{current}", "to": f"csro:{name}"}
                    break
            if chosen_impact:
                break
        if chosen_impact:
            break
    # E2: first (technique, assumption) of the reported techniques whose exploitability weight, set to 0 or 9, changes a reported rating
    rules = index(rule_graph)
    chosen_weight = None
    for technique in f1_techniques:
        rule = next(n for n in rule_graph if n.get("@type") == "csro:ExploitabilityCalculationRule" and n["csro:appliesTo"]["@id"] == technique)
        for ref in sorted(as_list(rule["csro:hasWeight"]), key=lambda x: x["@id"]):
            node = rules[ref["@id"]]
            value = node["csro:weightValue"]["@value"]
            assumption_key = node["csro:refersToAssumption"]["@id"].replace("csro:", "").replace("_", "-")
            for new_value in ("0.0", "9.0"):
                if float(new_value) == float(value):
                    continue
                snap2 = snapshot_with(snapshot, weights={(technique, assumption_key): new_value})
                if reported_ratings(calculator.all(request, snap2)) != base_records:
                    chosen_weight = {"weight": ref["@id"], "value": new_value, "assumption": node["csro:refersToAssumption"]["@id"], "technique": technique, "old": value}
                    break
            if chosen_weight:
                break
        if chosen_weight:
            break
    # E3: flip one state of a non-matched scenario profile to the deployment state so that this scenario becomes the match and the ratings of the
    # reported techniques of that scenario (computed from its edited profile) differ from the precomputed ones (computed from its original profile)
    flip = None
    fallback = None
    scores = sorted(calculator.scenario({"assumption_states": states}, snapshot)["scores"], key=lambda s: (-s["points"], s["scenario"]))
    restrict = lambda techniques: [(t["technique"], t["likelihood"], [x["risk_level"] for x in t["risks"]]) for t in techniques if t["technique"] in f1_techniques]
    for candidate in scores:
        s = candidate["scenario"]
        if s == scenario0:
            continue
        for assumption in sorted(states, key=lambda a: (a.split("-")[0], int(a.split("-")[1]))):
            if snapshot.profiles[s][assumption] == states[assumption]:
                continue
            modified = copy.deepcopy(snapshot.profiles[s])
            modified[assumption] = states[assumption]
            snap3 = snapshot_with(snapshot, profile=(s, modified))
            if calculator.scenario({"assumption_states": states}, snap3)["selected"] != s:
                continue
            entry = {"scenario": s, "assumption": assumption, "state": states[assumption], "node": f"{s}_{assumption.replace('-', '_')}", "ratings_change": False}
            if restrict(calculator.ratings({"scenario": s}, snapshot)["techniques"]) != restrict(calculator.ratings({"scenario": s}, snap3)["techniques"]):
                entry["ratings_change"] = True
                flip = entry
                break
            fallback = fallback or entry
        if flip:
            break
    flip = flip or fallback
    return {"baseline_scenario": scenario0, "impact": chosen_impact, "weight": chosen_weight, "scenario": flip}


def snapshot_with(snapshot, weights=None, profile=None, impacts=None):
    """Calculator snapshot with a changed exploitability weight (technique, assumption), one changed scenario profile, or changed impact ratings."""
    from fractions import Fraction
    from dataclasses import replace
    from calculator.snapshot import Impact

    kwargs = {}
    if impacts:
        table = dict(snapshot.impacts)
        for impact_id, rating in impacts.items():
            table[impact_id] = Impact(rating, table[impact_id].risk)
        kwargs["impacts"] = table
    if weights:
        table = {t: dict(w) for t, w in snapshot.exploitability_weights.items()}
        for (technique, assumption), value in weights.items():
            table[technique][assumption] = Fraction(value)
        kwargs["exploitability_weights"] = table
    if profile:
        profiles = {k: dict(v) for k, v in snapshot.profiles.items()}
        profiles[profile[0]] = profile[1]
        kwargs["profiles"] = profiles
    return replace(snapshot, **kwargs)


# ---- run -------------------------------------------------------------------------------------------------------------

def container(out: Path, specs: list[dict], tag: str) -> None:
    out_dir = out / tag
    out_dir.mkdir(exist_ok=True)
    (out / f"spec_{tag}.json").write_text(json.dumps(specs), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / f'spec_{tag}.json'}:/spec.json:ro", "-v", f"{out / 'datasets'}:/datasets:ro", "-v", f"{Q11}:/q11:ro", "-v", f"{HERE / 'q33_container.py'}:/runner.py:ro", "-v", f"{out_dir}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def run(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    base_dir = out / "datasets" / "base"
    if base_dir.exists():
        shutil.rmtree(base_dir)
    shutil.copytree(TOOL_DATA, base_dir)
    spec = lambda name, dataset: {"name": name, "dataset": dataset, "compose": "/q11/fixtures/F1/base.yaml", "overrides": "/q11/fixtures/F1/assumptions.conf"}
    container(out, [spec("base", "base")], "base_run")
    base = read(out / "base_run" / "base.json")
    _service, traits = deployment(base)
    snapshot_dir = snapshot_dir_default()
    snapshot = load(snapshot_dir)
    calc_risk, calc_rule = read(snapshot_dir / "risk_export.jsonld")["@graph"], read(snapshot_dir / "rule_export.jsonld")["@graph"]
    params = choose_params(snapshot, traits, f1_overrides(), calc_risk, calc_rule)
    (out / "chosen_parameters.json").write_text(json.dumps(params, indent=1), encoding="utf-8")
    edit_params = {"E1-impact-rating": params["impact"], "E2-weight": params["weight"], "E3-scenario-profile": params["scenario"], "E4-new-technique": {}, "E5a-verifier-existing-trait": {}, "E5b-verifier-new-trait": {}}
    risk_doc, rule_doc = read(TOOL_DATA / EXPORT / "risk_export.jsonld"), read(TOOL_DATA / EXPORT / "rule_export.jsonld")
    calc_risk_doc, calc_rule_doc = read(snapshot_dir / "risk_export.jsonld"), read(snapshot_dir / "rule_export.jsonld")
    specs = []
    for name, function in EDITS.items():
        p = edit_params[name]
        if p is None:
            print("no parameters found for", name)
            continue
        for src_r, src_u, target in ((risk_doc, rule_doc, out / "datasets" / name / EXPORT), (calc_risk_doc, calc_rule_doc, out / "calc" / name)):
            r, u = copy.deepcopy(src_r), copy.deepcopy(src_u)
            function(r["@graph"], u["@graph"], p)
            write(target / "risk_export.jsonld", r)
            write(target / "rule_export.jsonld", u)
        if (out / "datasets" / name).exists():
            for item in TOOL_DATA.iterdir():
                if item.name != "tra_model" and not (out / "datasets" / name / item.name).exists():
                    (shutil.copytree if item.is_dir() else shutil.copy)(item, out / "datasets" / name / item.name)
            for sibling in (TOOL_DATA / "tra_model").iterdir():
                if sibling.name != "query_results" and not (out / "datasets" / name / "tra_model" / sibling.name).exists():
                    (shutil.copytree if sibling.is_dir() else shutil.copy)(sibling, out / "datasets" / name / "tra_model" / sibling.name)
        specs.append({"name": name, "dataset": name, "compose": "/q11/fixtures/F1/base.yaml", "overrides": "/q11/fixtures/F1/assumptions.conf"})
    container(out, specs, "edited_run")


# ---- score -----------------------------------------------------------------------------------------------------------

def tool_records(document: dict, label_to_id: dict) -> dict:
    from harness import content

    service = next(iter(document.values()))
    c = content(service)
    scenario = label_to_id[c["scenario"]].split(":")[1]
    records = {}
    for technique, a in c["actions"].items():
        for impact, v in a["impacts"].items():
            consequence = impact[: -len("_" + scenario)] if impact.endswith("_" + scenario) else impact
            records[technique, consequence] = (v["rating"], a["E"], a["X"], a["L"], v["risk"], tuple(sorted((t[0], t[1], t[2], t[3]) for t in v["treatments"])))
    return {"scenario": scenario, "states": c["states"], "records": records, "traits": c["traits"]}


def calc_records(snapshot, traits, overrides) -> dict:
    out = calculator.all({"service_id": "s", "traits": traits, "overrides": overrides}, snapshot)
    scenario = out["scenario"]["selected"].split(":")[1]
    records = {}
    for action in out["actions"]:
        technique = action["technique"].split(":")[1]
        for r in action["risks"]:
            impact = r["impact"].split(":")[1]
            consequence = impact[: -len("_" + scenario)] if impact.endswith("_" + scenario) else impact
            records[technique, consequence] = (r["impact_rating"], r["exploitability"], r["exposure"], r["likelihood"], r["risk_level"], tuple(sorted((t["treatment"].split(":")[1], t["state"], float(t["exploitability_weight"]), float(t["exposure_weight"])) for t in r["treatments"])))
    return {"scenario": scenario, "states": out["assumption_states"], "records": records}


def changed(base: dict, edited: dict) -> dict:
    keys = set(base["records"]) | set(edited["records"])
    diff = {k for k in keys if base["records"].get(k) != edited["records"].get(k)}
    parts = collections.Counter()
    for k in diff:
        b, e = base["records"].get(k), edited["records"].get(k)
        if b is None or e is None:
            parts["action added or removed"] += 1
            continue
        for i, name in enumerate(("impact rating", "exploitability", "exposure", "likelihood", "risk level", "treatments")):
            if b[i] != e[i]:
                parts[name] += 1
    return {"records": sorted(diff), "parts": dict(parts), "scenario_changed": base["scenario"] != edited["scenario"], "states_changed": sorted(a for a in base["states"] if base["states"][a] != edited["states"].get(a))}


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def score(out: Path) -> None:
    snapshot_dir = snapshot_dir_default()
    labels = {n["rdfs:label"]: n["@id"] for n in read(TOOL_DATA / EXPORT / "risk_export.jsonld")["@graph"] if n.get("@type") == "csro:ContextScenario"}
    base_tool = tool_records(read(out / "base_run" / "base.json"), labels)
    traits = sorted(base_tool["traits"])
    overrides = f1_overrides()
    base_calc = calc_records(load(snapshot_dir), traits, overrides)
    params = json.loads((out / "chosen_parameters.json").read_text(encoding="utf-8"))
    runs = {r["name"]: r for r in json.loads((out / "edited_run" / "_runs.json").read_text(encoding="utf-8"))}
    rows = []
    for name in EDITS:
        if name not in runs:
            continue
        run_info = runs[name]
        row = {"edit": name, "kind": KINDS[name], "components": COMPONENTS[name], "tool_exit": run_info["exit_status"]}
        if run_info["exit_status"] != 0:
            row["error"] = run_info["stderr"][-200:]
            rows.append(row)
            continue
        edited_labels = {n["rdfs:label"]: n["@id"] for n in read(out / "datasets" / name / EXPORT / "risk_export.jsonld")["@graph"] if n.get("@type") == "csro:ContextScenario"}
        tool_after = tool_records(read(out / "edited_run" / f"{name}.json"), edited_labels)
        snap = calculator.load_snapshot(out / "calc" / name / "risk_export.jsonld", out / "calc" / name / "rule_export.jsonld")
        extra = ["selinux_enabled"] if name == "E5b-verifier-new-trait" else []
        calc_after = calc_records(snap, traits + extra, overrides)
        tool_change, calc_change = changed(base_tool, tool_after), changed(base_calc, calc_after)
        row.update({
            "tool_change": tool_change, "calculator_change": calc_change,
            "tool_changed_records": len(tool_change["records"]), "calculator_changed_records": len(calc_change["records"]),
            "same_changed_set": tool_change["records"] == calc_change["records"],
            "tool_equals_calculator_after": tool_after["records"] == calc_after["records"] and tool_after["scenario"] == calc_after["scenario"] and tool_after["states"] == calc_after["states"],
            "scenario_equal": tool_after["scenario"] == calc_after["scenario"], "states_equal": tool_after["states"] == calc_after["states"],
            "records_total": len(calc_after["records"]),
        })
        rows.append(row)
    (RESULTS / "m33d_results.json").write_text(json.dumps({"parameters": params, "rows": rows}, indent=1), encoding="utf-8", newline="\n")
    lines = ["# M3.3d Results (Stage A): Knowledge Change and Stale Results", "",
             f"Evaluated image `{IMAGE}`; running example F1 with its override file. One edit of each kind in a copy of the knowledge snapshot (the tool reads the edited copy through `--data-dir`; the independent calculator reads the same edit applied to its copy of the snapshot). *Changed records* are the (technique, consequence) records of the factsheet whose impact rating, ratings, risk level, or treatment list differ from the unedited run. The calculator recomputes ratings from the weights and profiles; the tool reads precomputed ratings and risk levels.", "",
             "Chosen parameters (chosen with the calculator on the baseline before the edited runs):", "", "```", json.dumps(params, indent=1), "```", "",
             "| Edit | Tool exit | Changed records: tool | Changed records: calculator | Same set | Tool equals calculator after the edit | Matched scenario equal | Changed parts (tool) | Changed parts (calculator) |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "error" in r:
            lines.append(f"| {r['edit']} | {r['tool_exit']} | tool failed: {r['error']} | | | | | | |")
            continue
        lines.append(f"| {r['edit']} | {r['tool_exit']} | {r['tool_changed_records']} | {r['calculator_changed_records']} | {'yes' if r['same_changed_set'] else 'no'} | {'yes' if r['tool_equals_calculator_after'] else 'no'} | {'yes' if r['scenario_equal'] else 'no'} | {', '.join(f'{k} {v}' for k, v in r['tool_change']['parts'].items()) or 'none'}{' (scenario changed)' if r['tool_change']['scenario_changed'] else ''}{(' (states: ' + ', '.join(r['tool_change']['states_changed']) + ')') if r['tool_change']['states_changed'] else ''} | {', '.join(f'{k} {v}' for k, v in r['calculator_change']['parts'].items()) or 'none'}{' (scenario changed)' if r['calculator_change']['scenario_changed'] else ''}{(' (states: ' + ', '.join(r['calculator_change']['states_changed']) + ')') if r['calculator_change']['states_changed'] else ''} |")
    lines += ["", "## Components That Have to Change per Kind of Edit", "", "| Kind of edit | Components |", "|---|---|"]
    lines += [f"| {r['kind']} | {r['components']} |" for r in rows]
    lines += ["", "## Identification of Outdated Stored Factsheets", "",
              "The factsheet of the unedited run and the factsheet of an edited run contain no snapshot identifier, version, hash, or date (Card Q1.2, prediction 5); a stored factsheet cannot be identified as outdated from its content, and nothing in the tool compares a factsheet with the current snapshot. See `m12ab_summary.md`.", ""]
    (RESULTS / "m33d_stage_a_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    run(a.out) if a.command == "run" else score(a.out)
