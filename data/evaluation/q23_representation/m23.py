"""Q2.3: adaptable representation (Card Q2.3).

    python m23.py run   --out DIR                       run the three representation commands on the running example F1 (evaluated image)
    python m23.py report --out DIR --pilot-out DIR --pilot-files DIR     M2.3a inventory, M2.3c demonstration views, M2.3b matrix, M2.3c needs table

M2.3a is verified by running the commands. M2.3b and the classification of the needs in M2.3c are author-judged design analysis (drafts for the
author's review); the needs refer to statement identifiers of the coded interview records (no content of the statements is reproduced).
"""

from __future__ import annotations
import os

import argparse
import collections
import hashlib
import json
import random
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
RESULTS = HERE / "results"
CORPUS = ROOT / "data" / "evaluation" / "corpus"
IMAGE = "thesis-factsheet-example:c4936bd"
TOOL_EXPORT = Path(os.environ.get("TOOL_REPO", "../container-risk-factsheet")) / "data" / "tra_model" / "query_results" / "15_full_csro" / "risk_export.jsonld"
EXAMPLE = ROOT / "data" / "phase_iii_example"
LEVELS = ["Negligible", "Minor", "Moderate", "Significant", "Major"]


def as_list(value):
    return value if isinstance(value, list) else [value]


def local(iri: str) -> str:
    return iri.split(":", 1)[1] if ":" in iri else iri


def run(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    specs = [{"name": "help-main", "args": ["--help"], "stdout": "help_main.txt"}]
    specs += [{"name": f"help-{c}", "args": [c, "--help"], "stdout": f"help_{c}.txt"} for c in ("generate-factsheet", "extract-traits", "treatment-report")]
    specs += [
        {"name": "f1-factsheet", "args": ["generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/out/f1_factsheet.json", "--overrides", "/q11/fixtures/F1/assumptions.conf", "--dockerfile", "/q11/fixtures/F1/analyzer.dockerfile"]},
        {"name": "f1-traits", "args": ["extract-traits", "/q11/fixtures/F1/base.yaml", "--pretty"], "stdout": "f1_traits.json"},
        {"name": "f1-treatments", "args": ["treatment-report", "/out/f1_factsheet.json", "--pretty"], "stdout": "f1_treatments.json"},
    ]
    (out / "spec.json").write_text(json.dumps(specs, indent=1), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'spec.json'}:/spec.json:ro", "-v", f"{Q11}:/q11:ro", "-v", f"{HERE / 'q23_container.py'}:/runner.py:ro", "-v", f"{out}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def key_paths(value, prefix="", depth=0, limit=3) -> set[str]:
    paths = set()
    if isinstance(value, dict) and depth < limit:
        for k, v in value.items():
            p = f"{prefix}.{k}" if prefix else k
            paths.add(p)
            paths |= key_paths(v, p, depth + 1, limit)
    elif isinstance(value, list) and value:
        paths |= key_paths(value[0], prefix + "[]", depth, limit)
    return paths


def export_guidance():
    graph = json.loads(TOOL_EXPORT.read_text(encoding="utf-8"))["@graph"]
    guidelines = {n["@id"]: n for n in graph if n.get("@type") == "csro:ContainerSecurityGuideline"}
    out = {}
    for n in graph:
        if n.get("@type") == "csro:RiskTreatment":
            guideline = guidelines.get(n["csro:hasGuideline"]["@id"]) if "csro:hasGuideline" in n else None
            out[n["@id"]] = {"implemented_by": [local(x["@id"]) for x in as_list(n.get("csro:isImplementedBy", []))], "guideline": guideline["csro:referenceUrl"] if guideline else ""}
    return out


def service_treatments(service: dict):
    """Listed treatments per action with total weights (E + X) and risk level."""
    rows = []
    for action in service["PossibleAttackActions"]:
        technique = local(action["csro:appliesTechnique"]["@id"])
        likelihood = local(action["csro:hasLikelihood"]["@id"])
        for impact in as_list(action["csro:causesImpact"]):
            risk = impact["csro:indicates"]
            level = risk.get("csro:hasRiskLevel", {}).get("rdfs:label", "")
            for t in as_list(risk.get("csro:isTreatedBy", [])):
                if isinstance(t, dict) and "TreatmentContext" in t:
                    ctx = t["TreatmentContext"]
                    rows.append({"technique": technique, "likelihood": likelihood, "risk": level, "treatment": t.get("rdfs:label", local(t["@id"])), "id": t["@id"], "assumption": t["csro:addresses"]["csro:assumptionId"], "state": ctx["AssumptionSatisfactionState"], "weight": float(ctx["Exploitability"]["WeightValue"]) + float(ctx["Exposure"]["WeightValue"])})
    return rows


def operator_view(name: str, service: dict, top: int = 5) -> list[str]:
    rows = service_treatments(service)
    lines = [f"### Operator view of service `{name}` (condensed)", "", f"Matched scenario: {service['MatchingContextScenario']['ScenarioLabel']}.", "", "| Attack technique | Likelihood | Risk level |", "|---|---|---|"]
    seen = set()
    for r in rows:
        if (r["technique"], r["risk"]) not in seen:
            seen.add((r["technique"], r["risk"]))
            lines.append(f"| {r['technique']} | {r['likelihood']} | {r['risk']} |")
    best = {}
    for r in rows:
        if r["id"] not in best or r["weight"] > best[r["id"]]["weight"]:
            best[r["id"]] = r
    ranked = sorted(best.values(), key=lambda r: (-r["weight"], r["id"]))[:top]
    lines += ["", f"Top {top} treatments by the largest modelled total weight over the actions (computed here; the factsheet lists treatments in export order):", "", "| Treatment | Addresses | State | Largest total weight |", "|---|---|---|---|"]
    lines += [f"| {r['treatment']} | {r['assumption']} | {r['state']} | {r['weight']:g} |" for r in ranked]
    return lines + [""]


def developer_view(name: str, service: dict, guidance: dict, top: int = 5) -> list[str]:
    traits = {t["id"]: t for t in service["DeploymentTraits"]}
    lines = [f"### Development-focused view of service `{name}`", ""]
    for action in service["PossibleAttackActions"]:
        technique = action["csro:appliesTechnique"]
        required = [local(t["@id"]) for t in as_list(technique.get("csro:requiresTrait", []))]
        lines += [f"**{local(technique['@id'])}**", "", "Required traits and their source in the artefact:", ""]
        for r in required:
            t = traits.get(r)
            source = json.dumps(t.get("sourceDetails"), sort_keys=True) if t else "not present"
            lines.append(f"- `{r}`: {t.get('source') if t else ''} {source}")
        break
    rows = service_treatments(service)
    best = {}
    for r in rows:
        if r["id"] not in best or r["weight"] > best[r["id"]]["weight"]:
            best[r["id"]] = r
    with_guidance = [r for r in sorted(best.values(), key=lambda r: (-r["weight"], r["id"])) if guidance.get(r["id"], {}).get("guideline") or guidance.get(r["id"], {}).get("implemented_by")]
    lines += ["", f"Listed treatments with implementation guidance (joined from the knowledge snapshot; the factsheet carries no guideline or implementing trait): {len(with_guidance)} of {len(best)} distinct treatments.", "", "| Treatment | Addresses | State | Implementing trait | Guideline |", "|---|---|---|---|---|"]
    lines += [f"| {r['treatment']} | {r['assumption']} | {r['state']} | {', '.join(guidance[r['id']]['implemented_by']) or 'none'} | {guidance[r['id']]['guideline'] or 'none'} |" for r in with_guidance[:top]]
    return lines + [""]


ELEMENTS = [
    ("Deployment traits with their sources", {"CD": ("primary", "Role definition: the Container Developer owns application functionality and implementation constraints, and the trait source (service and key) points to the setting to change"), "SO": ("secondary", "Role definition: operational context and deployment constraints; E4-P2-S8 (operators benefit from knowing what can go wrong)"), "SE": ("secondary", "Role definition: threats and risk interpretation; E4-P2-S15 (where risks come from and why)")}),
    ("Assumption states and verifiers", {"CD": ("secondary", "Role definition: deployment requirements; the five derivable states concern settings the developer controls"), "SO": ("primary", "Role definition: protection goals and operational context; most of the 40 states without a detector name host and organisational evidence (M1.3c)"), "SE": ("primary", "Role definition: risk interpretation; E4-P2-S15")}),
    ("Matched context scenario", {"CD": ("not needed", "Role definition: no stated need for context matching; E4-P2-S14 (developers need no detailed risk information)"), "SO": ("secondary", "Role definition: operational context; E3-P2-S19, E4-P2-S13 (granularity depends on the use case and the users)"), "SE": ("primary", "Role definition: risk interpretation; E4-P2-S15 (why risks are rated as they are)")}),
    ("Attack actions and techniques", {"CD": ("secondary", "E4-P2-S7 (developers care about solving the setting quickly rather than the implied risk)"), "SO": ("primary", "E4-P2-S8 (operators benefit from information on what can go wrong)"), "SE": ("primary", "Role definition: threats; E4-P2-S14 (as many insights as possible)")}),
    ("Likelihood and risk levels", {"CD": ("secondary", "E4-P2-S3 (rating supports prioritisation), E6-P2-S13 (most critical findings first)"), "SO": ("primary", "E4-P2-S3, E4-P2-S16 (reporting to supervisors)"), "SE": ("primary", "Role definition: risk interpretation; E4-P2-S3")}),
    ("Treatments with addressed assumption and state", {"CD": ("primary", "E4-P2-S14 (prioritised list with concrete treatment instructions), E4-P2-S7"), "SO": ("primary", "E4-P2-S8 (implement countermeasures)"), "SE": ("primary", "Role definition: suitable treatments")}),
    ("Treatment weights and effect descriptions", {"CD": ("not needed", "E4-P2-S14 (no detailed risk information needed)"), "SO": ("secondary", "Role definition: protection goals; supports ordering of measures"), "SE": ("primary", "E4-P2-S14 (as many insights as possible); role definition: suitable treatments")}),
    ("Guideline links and implementing traits", {"CD": ("primary", "E4-P2-S14 (concrete instructions); E2-P2-S7 (support in deciding how to harden)"), "SO": ("secondary", "Role definition: workflow requirements"), "SE": ("secondary", "Role definition: suitable treatments; knows the guidance")}),
]

NEEDS = [
    ("N1", "Condensed basic view for common users and developers next to a detailed view for security experts", ["E1-P2-S12", "E4-P2-S13", "E4-P2-S14"], "derivable", "The operator and development-focused views of M2.3c are condensed transformations of the factsheet; the full factsheet is the detailed view", "none for the views shown; role selection needs an input from the user (which role)"),
    ("N2", "Adjustable level of detail and a stepwise approach from an overview to detail", ["E5-P2-S18", "E6-P2-S13", "E6-P2-S14", "E2-P2-S14"], "derivable", "Levels (overview of the critical findings, then actions, then treatments with weights) are filters over the factsheet; adjustment by the user at run time is an interface function", "an interactive interface; the tool offers command-line output only"),
    ("N3", "Prioritised list of risks with concrete treatment instructions for developers", ["E4-P2-S14", "E4-P2-S3", "E6-P2-S13"], "partly derivable", "Ordering by risk level and modelled total weight is a transformation (derivable; the factsheet lists treatments in export order); concrete instructions exist as guideline links for 5 of the 45 treatments only (requires a new function: guidance content)", "implementation guidance for 40 of 45 treatments; the factsheet does not carry the guideline link (it is joined from the snapshot)"),
    ("N4", "Origin and reason of a risk (where it comes from and why it is rated so)", ["E4-P2-S15"], "partly derivable", "Trait sources (service, key), states, the matched scenario and its profile are in the factsheet; the explanation of the rating needs the published rule weights (L5)", "line-level root cause (no line in Compose sources), the fit score of the scenario, the origin of each state (M1.2b)"),
    ("N5", "Granularity determined by the related treatment measure", ["E1-P2-S11"], "derivable", "Grouping of risks by treatment is a transformation of the treatment lists", "none"),
    ("N6", "Template or framework in which risks are represented", ["E3-P2-S18"], "requires a new function", "A fixed schema for views is a design decision of the tool; the factsheet is one schema and the treatment report a second", "a representation standard that the maintainer defines"),
    ("N7", "High-level summary for supervisors, managers, or C-level reports", ["E4-P2-S16", "E4-P4-S8"], "requires a new function", "A deterministic count-based summary (number of risks per level, top treatments) is derivable; a management summary in the sense stated needs business impact and asset criticality and an explanation in natural language", "business context (protection goals, asset criticality), natural-language generation (no language model is integrated), the record of pruned treatments for completeness"),
    ("N8", "Human-readable output for non-technical stakeholders, for instance through language models", ["E4-P1-S11", "E4-P1-S15", "E5-P2-S5", "E6-P1-S8"], "requires a new function", "The text of the factsheet is machine-oriented; a template-based condensed view is derivable (N1) but a language-model presentation is a new function; E5-P2-S19 questions whether such a function would make a granularity feature unnecessary", "language-model integration and its evaluation"),
    ("N9", "User-friendly interface", ["E5-P2-S1"], "requires a new function", "The tool offers a command line (interfaces are inventoried in M3.2b)", "an interface for the views"),
    ("N10", "Support for different stakeholder backgrounds and perspectives", ["E2-P2-S3", "E2-P2-S4", "E4-P1-S18", "E4-P2-S12"], "requires missing information", "Role-specific views are derivable only for the roles whose needs are modelled (M2.3b); a balance of technical and business perspectives needs business context", "stakeholder background and perspective metadata, business impact"),
    ("N11", "Low barrier and high-level warnings early in a DevSecOps adoption", ["E6-P2-S8", "E6-P2-S9", "E6-P2-S15", "E6-P1-S14", "E2-P2-S13"], "derivable", "The condensed operator view reduces the output to techniques, risk levels, and a few treatments", "none; whether it meets the barrier requirement is not evaluated"),
]


def inventory(out: Path) -> list[str]:
    factsheet = json.loads((out / "f1_factsheet.json").read_text(encoding="utf-8"))
    traits_view = json.loads((out / "f1_traits.json").read_text(encoding="utf-8"))
    report = json.loads((out / "f1_treatments.json").read_text(encoding="utf-8"))
    service_name = next(iter(factsheet))
    service = factsheet[service_name]
    rows = service_treatments(service)
    by_level = collections.defaultdict(set)
    for r in rows:
        by_level[r["risk"]].add(r["id"])
    report_service = report[service_name]
    report_items = report_service["all_treatments"]
    summary = {k: v for k, v in report_service["summary"].items() if v}
    expected = {k: len(v) for k, v in by_level.items()}
    weights_omitted = all("TreatmentContext" not in t for t in report_items)
    factsheet_paths = sorted(key_paths(service))
    treatment_item_keys = sorted(report_items[0]) if report_items else []
    trait_view_ids = {t["id"] for t in (traits_view if isinstance(traits_view, list) else next(iter(traits_view.values())))} if traits_view else set()
    factsheet_trait_ids = {t["id"] for t in service["DeploymentTraits"]}
    helps = {c: (out / f"help_{c}.txt").read_text(encoding="utf-8") for c in ("generate-factsheet", "extract-traits", "treatment-report")}
    options = {c: sorted(set(re.findall(r"^\s+(--?[\w-]+(?:, --[\w-]+)?)", h, re.M))) for c, h in helps.items()}
    lines = ["## M2.3a Representation Inventory", "",
             f"Commands of the evaluated tool run on the running example F1 (with its Dockerfile and override file) in the image `{IMAGE}`: `generate-factsheet`, `extract-traits`, and `treatment-report`. The tool offers no other view (`--help` lists three commands) and no role-specific output.", "",
             "| Representation | Command | Options | Content | Transformations applied |", "|---|---|---|---|---|",
             f"| Factsheet | `generate-factsheet` | {', '.join(f'`{o}`' for o in options['generate-factsheet'])} | one entry per service: {len(service['ContainerSecurityAssumptionStates'])} assumption states (with descriptions, categories, required verifier traits, origins), {len(service['DeploymentTraits'])} deployment traits with sources, the matched scenario with its {len(as_list(service['MatchingContextScenario']['csro:includesAssumption']))}-state profile, {len(service['PossibleAttackActions'])} attack actions with technique, ratings, risks, and {len(rows)} listed treatments with state, weights, and effect descriptions | pruning of treatments addressing Satisfied assumptions; embedding of the knowledge nodes |",
             f"| Trait view | `extract-traits` | {', '.join(f'`{o}`' for o in options['extract-traits'])} | deployment traits with sources for one service or all services; {len(trait_view_ids)} traits for F1 without the Dockerfile (the factsheet lists {len(factsheet_trait_ids)} including Dockerfile traits) | none beyond trait extraction; Dockerfile traits are not included |",
             f"| Treatment report | `treatment-report` | {', '.join(f'`{o}`' for o in options['treatment-report'])} | summary counts per risk level, treatments by risk level, and a flat list ({len(report_items)} entries) | grouping by the risk level of the action, deduplication by treatment identifier within a level, omission of the treatment context (state, weights, effect descriptions) |", "",
             f"Verification on F1: the treatment report lists {sum(summary.values())} treatments in {len([v for v in summary.values() if v])} risk-level group(s) ({', '.join(f'{k} {v}' for k, v in summary.items())}); counted independently from the factsheet the distinct treatments per risk level are {', '.join(f'{k} {v}' for k, v in expected.items())}; match: {summary == expected}. Items of the report carry the keys {', '.join(f'`{k}`' for k in treatment_item_keys)}; the treatment context (state and action-specific weights) is omitted in every item: {weights_omitted}. The factsheet lists {len(rows)} treatment entries over {len(service['PossibleAttackActions'])} actions, of which {len({r['id'] for r in rows})} are distinct.", "",
             f"Layering is limited to these three representations: the factsheet (full, {len(json.dumps(service)) // 1024} KiB for the service), the trait view, and the treatment report ({len(json.dumps(report_service)) // 1024} KiB). The tool has no field that selects a role.", ""]
    return lines


def report(out: Path, pilot_out: Path, pilot_files: Path) -> None:
    RESULTS.mkdir(exist_ok=True)
    lines = ["# Q2.3 Results: Adaptable Representation", "",
             "Design analysis and demonstration; the role matrix and the classification of needs are author-judged. Statement identifiers refer to the coded interview records; no statement content is reproduced.", ""]
    lines += inventory(out)
    guidance = export_guidance()
    factsheet = json.loads((out / "f1_factsheet.json").read_text(encoding="utf-8"))
    name, service = next(iter(factsheet.items()))
    record = json.loads((CORPUS / "selection_record.json").read_text(encoding="utf-8"))
    headline = {(r, p) for r, i in record["repositories"].items() for p in i["headline_files"]}
    candidates = []
    for r in json.loads((pilot_files / "_fetch.json").read_text(encoding="utf-8")):
        if r["status"] == "ok" and (r["repo"], r["path"]) in headline:
            key = hashlib.sha1((r["repo"].replace("/", "__") + "/" + r["path"]).encode()).hexdigest()[:12]
            document = json.loads((pilot_out / f"{key}-h0.json").read_text(encoding="utf-8"))
            for svc, s in document.items():
                if s["PossibleAttackActions"]:
                    candidates.append((r["repo"], r["path"], svc, s))
    repo, path, svc_name, corpus_service = random.Random("q21-v1:q23-view").choice(sorted(candidates, key=lambda c: c[:3]))
    lines += ["## M2.3c Demonstration Views (Derived Without Recomputation)", "",
              "Two small transformations of the factsheet: a condensed view for operators (risk levels and the top treatments ordered by modelled weight) and a development-focused view (trait source and treatments with guidance). They are run on the running example F1 and on one corpus service chosen by a seeded draw among the development headline services with at least one action (`q21-v1:q23-view`): " + f"`{svc_name}` in `{repo}` (`{path}`). They show that the information exists, not that stakeholders can use it.", "",
              "### Running example F1", ""]
    lines += operator_view(name, service) + developer_view(name, service, guidance)
    lines += [f"### Corpus service (`{repo}`, service `{svc_name}`)", ""] + operator_view(svc_name, corpus_service) + developer_view(svc_name, corpus_service, guidance)
    lines += ["### Information missing for the views", "",
              "- Operator view: the order by modelled weight is computed in the transformation (the factsheet lists treatments in export order); no business context or asset criticality; no record of pruned treatments; the matched scenario's fit is not stated.",
              "- Development-focused view: the factsheet carries no guideline link or implementing trait for a treatment, so these are joined from the published knowledge snapshot; only 5 of the 45 treatments have guidance (M2.2a); the trait source gives service and key but no file name or line; traits from Docker's default capabilities have no location (M1.2a).", ""]
    lines += ["## M2.3b Role-by-Information Matrix (Design Analysis)", "",
              "Cells are primary, secondary, or not needed, with the basis stated: the role definition of Chapter 4 (`Container Developers`: application functionality, deployment requirements, implementation constraints; `System Operators`: operational context, deployment constraints, protection goals, workflow requirements; `Security Experts`: threats, risk interpretation, suitable treatments) or the identifiers of the statements in which a participant stated the need. The matrix is design analysis and not a measure of preference; role and case are confounded in the interview evidence (no between-role claims). The `Platform Stakeholder` is not a core role and is reported separately (E1-P2-S10 and E1-P2-S12 are statements of that role).", "",
              "| Information element | Container Developers | System Operators | Security Experts |", "|---|---|---|---|"]
    for element, cells in ELEMENTS:
        lines.append(f"| {element} | " + " | ".join(f"{cells[r][0]}: {cells[r][1]}" for r in ("CD", "SO", "SE")) + " |")
    lines += ["", "## M2.3c Needs Coverage", "",
              "Needs on level of detail and presentation drawn from the statements linked to Q2.3 (stances F, Q, S, C and the descriptive context). Each need is classified as met by an existing representation, derivable by a deterministic transformation of the factsheet, or requiring a new function or missing information. Statements flagged out of scope (E3-P2-S20, E5-P2-S2) are not used. The extraction is a draft for the author's confirmation under the codebook.", "",
              "| # | Need | Statements | Classification | Basis | Missing information or function |", "|---|---|---|---|---|---|"]
    lines += [f"| {n[0]} | {n[1]} | {', '.join(n[2])} | {n[3]} | {n[4]} | {n[5]} |" for n in NEEDS]
    counts = collections.Counter(n[3] for n in NEEDS)
    lines += ["", f"Needs: {len(NEEDS)}; classification counts: " + "; ".join(f"{k} {v}" for k, v in counts.most_common()) + ". Not derivable without new functions: line-level root cause (no line in Compose sources), a record of pruned treatments, and management-level or natural-language summaries (no language model is integrated).", ""]
    (RESULTS / "m23_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "report"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pilot-out", type=Path)
    parser.add_argument("--pilot-files", type=Path)
    a = parser.parse_args()
    run(a.out) if a.command == "run" else report(a.out, a.pilot_out, a.pilot_files)
