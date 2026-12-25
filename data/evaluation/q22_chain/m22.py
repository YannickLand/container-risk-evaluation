"""Q2.2: actionable artefact-to-treatment chain (Card Q2.2).

    python m22.py guidance                                           guidance coverage over the 45 treatments and the link check (needs network)
    python m22.py tool --q21 DIR --pilot-out DIR --pilot-files DIR --examples DIR   M2.2a, M2.2b, M2.2c on tool outputs
    python m22.py lattice --q21 DIR                                  list size over the 19,683 lattice postures (calculator)

Tool outputs come from the evaluated image (Q2.1 tool sample and sweep, the development pilot, F1--F5, the Chapter 5 example).
The expected treatment sets come from the independent calculator (rule R5 of the specification). Ratings and treatment lists of
corpus services are not risk findings.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import html
import itertools
import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "q21_context"))
sys.path.insert(0, str(HERE.parent / "q11_relations"))

from common import STATES, calculator, load, snapshot_dir_default  # noqa: E402

TOOL_EXPORT = Path(os.environ.get("TOOL_REPO", "../container-risk-factsheet")) / "data" / "tra_model" / "query_results" / "15_full_csro" / "risk_export.jsonld"
CORPUS = HERE.parent / "corpus"
POOL, SUFFIX = "Development pilot", ""
RESULTS = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"


def local(iri: str) -> str:
    return iri.split(":", 1)[1] if ":" in iri else iri


def as_list(value):
    return value if isinstance(value, list) else [value]


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def export_data():
    graph = json.loads(TOOL_EXPORT.read_text(encoding="utf-8"))["@graph"]
    risks = {n["@id"]: [t["@id"] for t in as_list(n["csro:isTreatedBy"])] for n in graph if n.get("@type") == "csro:Risk" and "csro:isTreatedBy" in n}
    treatments = {n["@id"]: n for n in graph if n.get("@type") == "csro:RiskTreatment"}
    guidelines = {n["@id"]: n for n in graph if n.get("@type") == "csro:ContainerSecurityGuideline"}
    return graph, risks, treatments, guidelines


def check_link(url: str) -> dict:
    result = {"url": url}
    try:
        request = urllib.request.Request(url.split("#")[0], headers={"User-Agent": "Mozilla/5.0 (thesis link check)"})
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", errors="replace")
            result.update({"status": response.status, "final_url": response.geturl()})
            title = re.search(r"<title>(.*?)</title>", body, re.S)
            result["title"] = html.unescape(title.group(1).strip()) if title else ""
            if "#" in url:
                fragment = url.split("#", 1)[1]
                result["fragment_present"] = bool(re.search(r'(?:id|name)=["\']?' + re.escape(fragment) + r'["\'\s>]', body))
    except urllib.error.HTTPError as error:
        result.update({"status": error.code})
    except Exception as error:  # a network failure is a result, not an exception
        result.update({"status": f"error: {type(error).__name__}"})
    return result


def guidance() -> None:
    _graph, _risks, treatments, guidelines = export_data()
    implemented = {t for t, n in treatments.items() if "csro:isImplementedBy" in n}
    guided = {t for t, n in treatments.items() if "csro:hasGuideline" in n}
    both = implemented & guided
    links = {g: check_link(n["csro:referenceUrl"]) for g, n in guidelines.items()}
    rows = [{"treatment": local(t), "addresses": local(n["csro:addresses"]["@id"]), "implemented_by": [local(x["@id"]) for x in as_list(n.get("csro:isImplementedBy", []))], "guideline": local(n["csro:hasGuideline"]["@id"]) if "csro:hasGuideline" in n else ""} for t, n in sorted(treatments.items()) if t in implemented | guided]
    result = {"treatments": len(treatments), "implemented": sorted(local(t) for t in implemented), "guideline": sorted(local(t) for t in guided), "both": sorted(local(t) for t in both), "links": links, "rows": rows}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "m22_guidance_results.json").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    lines = ["# M2.2a Guidance Coverage over the 45 Treatments", "",
             f"Treatments with an implementing trait: {len(implemented)} of {len(treatments)}; with a guideline link: {len(guided)}; with both: {len(both)}. {len(guidelines)} guideline nodes exist.", "",
             "| Treatment | Addresses | Implementing trait | Guideline |", "|---|---|---|---|"]
    lines += [f"| {r['treatment']} | {r['addresses']} | {', '.join(r['implemented_by']) or 'none'} | {r['guideline'] or 'none'} |" for r in rows]
    lines += ["", f"Guideline links (checked on {datetime.date.today().isoformat()}; redirects are followed):", "", "| Guideline | URL | Status | Final URL | Fragment present | Page title |", "|---|---|---|---|---|---|"]
    for g, r in sorted(links.items()):
        lines.append(f"| {local(g)} | {r['url']} | {r.get('status')} | {r.get('final_url', '')} | {r.get('fragment_present', '')} | {r.get('title', '')} |")
    lines.append("")
    (RESULTS / "m22_guidance_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


def analyse(documents, label: str, risks: dict) -> dict:
    c = collections.Counter()
    per_action, per_service = [], []
    for document in documents:
        for service in document.values():
            service_set = set()
            c["services"] += 1
            for action in service["PossibleAttackActions"]:
                c["actions"] += 1
                action_set = set()
                for impact in as_list(action["csro:causesImpact"]):
                    risk = impact["csro:indicates"]
                    listed = [t for t in as_list(risk.get("csro:isTreatedBy", [])) if isinstance(t, dict) and "TreatmentContext" in t]
                    export_order = risks.get(risk["@id"], [])
                    c["risks"] += 1
                    c["pruned"] += max(len(export_order) - len(listed), 0)
                    c["export_listed"] += len(export_order)
                    ids = [t["@id"] for t in listed]
                    positions = [export_order.index(i) for i in ids if i in export_order]
                    c["lists"] += 1
                    c["lists_in_export_order"] += positions == sorted(positions) and len(positions) == len(ids)
                    weights = [float(t["TreatmentContext"]["Exploitability"]["WeightValue"]) + float(t["TreatmentContext"]["Exposure"]["WeightValue"]) for t in listed]
                    if len(set(weights)) > 1:
                        c["lists_with_unequal_weights"] += 1
                        c["lists_sorted_by_weight"] += weights == sorted(weights, reverse=True)
                    for t in listed:
                        ctx = t["TreatmentContext"]
                        c["treatments"] += 1
                        c["with_assumption"] += bool(t.get("csro:addresses", {}).get("csro:assumptionId"))
                        c["with_state"] += ctx.get("AssumptionSatisfactionState") in STATES
                        c["with_weights"] += "WeightValue" in ctx.get("Exploitability", {}) and "WeightValue" in ctx.get("Exposure", {})
                        c["with_effect"] += bool(ctx["Exploitability"].get("EffectDescription")) and bool(ctx["Exposure"].get("EffectDescription"))
                        e, x = float(ctx["Exploitability"]["WeightValue"]), float(ctx["Exposure"]["WeightValue"])
                        c["nonzero_total"] += (e + x) > 0
                        action_set.add(t["@id"])
                if action_set:
                    c["actions_with_treatment"] += 1
                per_action.append(len(action_set))
                service_set |= action_set
            per_service.append(len(service_set))
    stats = lambda v: {"n": len(v), "min": min(v), "median": statistics.median(v), "max": max(v), "mean": round(sum(v) / len(v), 1)} if v else {}
    return {"label": label, "counts": dict(c), "per_action": stats(per_action), "per_service": stats(per_service)}


def expected_sets(snapshot, traits: list[str], scenario_id: str, states: dict[str, str]) -> dict:
    out = calculator.treatments({"scenario": scenario_id, "traits": traits, "assumption_states": states}, snapshot)
    return {(local(snapshot.actions[r["action"]].technique), local(r["impact"])): {(local(t["treatment"]), t["state"]) for t in r["treatments"]} for r in out["risks"]}


def tool(q21: Path, pilot_out: Path, pilot_files: Path, examples: Path, snapshot_dir: Path) -> None:
    _graph, risks, _treatments, _guidelines = export_data()
    snapshot = load(snapshot_dir)
    manifest = json.loads((HERE.parent / "q21_context" / "manifest.json").read_text(encoding="utf-8"))
    assumptions = manifest["assumption_order"]
    names = {"D": "Dissatisfied", "U": "Unknown", "S": "Satisfied"}
    label_to_id = {n["rdfs:label"]: n["@id"] for n in json.loads(snapshot_dir.joinpath("risk_export.jsonld").read_text(encoding="utf-8"))["@graph"] if n.get("@type") == "csro:ContextScenario"}

    def load_json(path: Path):
        return json.loads(path.read_text(encoding="utf-8"))

    sweep_docs, sample_docs = [], []
    filtering, discriminating = collections.Counter(), collections.Counter()
    for i, run in enumerate(manifest["runs"]):
        document = load_json(q21 / "outputs" / f"r{i}.json")
        sample_docs.append(document)
        if run["kind"] in ("sweep", "sweep-ref"):
            sweep_docs.append(document)
        service = next(iter(document))
        s = document[service]
        profile = {a: names[ch] for a, ch in zip(assumptions, run["profile"])}
        traits = sorted(t["id"] for t in s["DeploymentTraits"])
        scenario_id = label_to_id[s["MatchingContextScenario"]["ScenarioLabel"]]
        expected = expected_sets(snapshot, traits, scenario_id, profile)
        alternative = expected_sets(snapshot, traits, scenario_id, snapshot.profiles[scenario_id])
        for action in s["PossibleAttackActions"]:
            technique = local(action["csro:appliesTechnique"]["@id"])
            for impact in as_list(action["csro:causesImpact"]):
                listed = {(local(t["@id"]), t["TreatmentContext"]["AssumptionSatisfactionState"]) for t in as_list(impact["csro:indicates"].get("csro:isTreatedBy", [])) if isinstance(t, dict) and "TreatmentContext" in t}
                key = (technique, local(impact["@id"]))
                if key not in expected:
                    continue
                filtering["risks"] += 1
                filtering["equal_expected"] += listed == expected[key]
                if expected[key] != alternative[key]:
                    discriminating["risks"] += 1
                    discriminating["tool_equals_deployment_rule"] += listed == expected[key]
                    discriminating["tool_equals_matched_profile_rule"] += listed == alternative[key]

    sets = [analyse(sweep_docs, "F1, 22 scenario profiles and all-Unknown (sweep)", risks), analyse(sample_docs, "F1, Q2.1 tool sample (all runs)", risks)]
    fetch = json.loads((pilot_files / "_fetch.json").read_text(encoding="utf-8"))
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (CORPUS / "selection_record.json")).read_text(encoding="utf-8"))
    headline = {(r, p) for r, i in record["repositories"].items() for p in i["headline_files"]}
    corpus_all, corpus_head = [], []
    for r in fetch:
        if r["status"] != "ok":
            continue
        key = hashlib.sha1((r["repo"].replace("/", "__") + "/" + r["path"]).encode()).hexdigest()[:12]
        document = None
        if (pilot_out / f"{key}-h0.json").exists():
            document = load_json(pilot_out / f"{key}-h0.json")
        if document is None:
            continue
        corpus_all.append(document)
        if (r["repo"], r["path"]) in headline:
            corpus_head.append(document)
    sets += [analyse(corpus_head, f"{POOL}, headline sample (no overrides)", risks), analyse(corpus_all, f"{POOL}, all files (no overrides)", risks)]
    sets.append(analyse([load_json(examples / f"f{i}-base.json") for i in range(1, 6)], "Fixtures F1--F5, no overrides", risks))
    sets.append(analyse([load_json(examples / "ex-overrides.json")], "Chapter 5 example, with its overrides", risks))

    result = {"sets": sets, "filtering": dict(filtering), "filtering_discriminating": dict(discriminating)}
    (RESULTS / f"m22_tool{SUFFIX}_results.json").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8", newline="\n")

    lines = ["# M2.2a--M2.2c Results: Treatment Chain on Tool Output", "",
             "Evaluated image `thesis-factsheet-example:c4936bd`. An *action* is a reported attack action of a service; a *risk* is an action with one of its impacts; treatments are counted as listed in the factsheet after pruning. Corpus rows are " + ("the development pilot (not headline evidence)" if not SUFFIX else "the held-out set (final run)") + "; treatment lists of corpus services reflect an under-specified context and are not risk findings.", "",
             "## M2.2a Chain Completeness", "", "| Set | Services | Actions | Actions with at least one treatment | Listed treatments | With addressed assumption | With state | With both weights | With both effect descriptions |", "|---|---|---|---|---|---|---|---|---|"]
    for s in sets:
        c = s["counts"]
        lines.append(f"| {s['label']} | {c.get('services', 0)} | {c.get('actions', 0)} | {pct(c.get('actions_with_treatment', 0), c.get('actions', 0))} | {c.get('treatments', 0)} | {pct(c.get('with_assumption', 0), c.get('treatments', 0))} | {pct(c.get('with_state', 0), c.get('treatments', 0))} | {pct(c.get('with_weights', 0), c.get('treatments', 0))} | {pct(c.get('with_effect', 0), c.get('treatments', 0))} |")
    lines += ["", "Implementing trait and guideline coverage over the 45 treatments: see `m22_guidance_summary.md`.", "",
              "## M2.2b Filtering Rule Check (Q2.1 tool sample)", "",
              f"Expected treatment set per risk (action and impact) = treatments of the risk in the matched scenario minus those addressing a Satisfied assumption in the deployment's states (independent calculator). Risks compared: {filtering['risks']}; listed set equals expected set: {pct(filtering['equal_expected'], filtering['risks'])}.", "",
              f"Risks in which the deployment-state rule and a matched-profile rule (states of the matched scenario instead of the deployment's) give different sets: {discriminating['risks']}; the tool equals the deployment-state rule in {pct(discriminating['tool_equals_deployment_rule'], discriminating['risks'])} and the matched-profile rule in {pct(discriminating['tool_equals_matched_profile_rule'], discriminating['risks'])} of them.", "",
              "The factsheet has no field or text on pruned treatments; the treatments removed are absent (see the share of the export list pruned below).", "",
              "## M2.2c Proportionality (List Burden)", "", "| Set | Treatments per action (min, median, mean, max) | Treatments per service, deduplicated (min, median, mean, max) | Listed treatments with non-zero total weight | Lists in export order | Lists with unequal weights sorted by weight | Share of the export list pruned |", "|---|---|---|---|---|---|---|"]
    for s in sets:
        c, a, v = s["counts"], s["per_action"], s["per_service"]
        fmt = lambda d: f"{d['min']}, {d['median']}, {d['mean']}, {d['max']}" if d else ""
        lines.append(f"| {s['label']} | {fmt(a)} | {fmt(v)} | {pct(c.get('nonzero_total', 0), c.get('treatments', 0))} | {pct(c.get('lists_in_export_order', 0), c.get('lists', 0))} | {pct(c.get('lists_sorted_by_weight', 0), c.get('lists_with_unequal_weights', 0))} | {pct(c.get('pruned', 0), c.get('export_listed', 0))} |")
    lines.append("")
    (RESULTS / f"m22_tool{SUFFIX}_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


def lattice(q21: Path, snapshot_dir: Path) -> None:
    snapshot = load(snapshot_dir)
    manifest = json.loads((HERE.parent / "q21_context" / "manifest.json").read_text(encoding="utf-8"))
    document = json.loads((q21 / "outputs" / "r0.json").read_text(encoding="utf-8"))
    service = next(iter(document))
    traits = sorted(t["id"] for t in document[service]["DeploymentTraits"])
    assumptions, categories = manifest["assumption_order"], manifest["categories"]
    per_action, per_service, unknown_actions = [], [], None
    for posture in itertools.product(STATES, repeat=len(categories)):
        by_category = dict(zip(categories, posture))
        profile = {a: by_category[a.split("-")[0]] for a in assumptions}
        scenario_id = calculator.scenario({"assumption_states": profile}, snapshot)["selected"]
        out = calculator.treatments({"scenario": scenario_id, "traits": traits, "assumption_states": profile}, snapshot)
        actions = collections.defaultdict(set)
        for r in out["risks"]:
            actions[r["action"]].update(t["treatment"] for t in r["treatments"])
        sizes = [len(v) for v in actions.values()]
        per_action += sizes
        per_service.append(len(set().union(*actions.values())) if actions else 0)
        if posture == ("Unknown",) * len(categories):
            unknown_actions = sorted(sizes)
    stat = lambda v: {"min": min(v), "median": statistics.median(v), "mean": round(sum(v) / len(v), 1), "max": max(v), "n": len(v)}
    result = {"postures": len(per_service), "traits": traits, "all_unknown_sizes": unknown_actions, "per_action": stat(per_action), "per_service": stat(per_service)}
    (RESULTS / "m22_lattice_results.json").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    a, s = result["per_action"], result["per_service"]
    lines = ["# M2.2c List Size Over the Lattice (Calculator)", "",
             f"F1 traits ({', '.join(traits)}) with each of the {len(per_service)} category-level postures as deployment states and the scenario matched by the calculator. Treatments per action (deduplicated over the action's impacts): min {a['min']}, median {a['median']}, mean {a['mean']}, max {a['max']} over {a['n']} actions. Treatments per service (deduplicated over actions): min {s['min']}, median {s['median']}, mean {s['mean']}, max {s['max']}. All-Unknown posture (prunes nothing): per-action sizes {unknown_actions}.", ""]
    (RESULTS / "m22_lattice_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["guidance", "tool", "lattice"])
    parser.add_argument("--q21", type=Path)
    parser.add_argument("--pilot-out", type=Path)
    parser.add_argument("--pilot-files", type=Path)
    parser.add_argument("--examples", type=Path)
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    parser.add_argument("--set", choices=["development", "held-out"], default="development")
    a = parser.parse_args()
    if a.set == "held-out":
        POOL, SUFFIX = "Held-out", "_held-out"
    if a.command == "guidance":
        guidance()
    elif a.command == "tool":
        tool(a.q21, a.pilot_out, a.pilot_files, a.examples, a.snapshot_dir)
    else:
        lattice(a.q21, a.snapshot_dir)
