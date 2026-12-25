"""M3.3d Stage B: one edit carried end to end through the export queries (GraphDB), then through the tool and the independent calculator.

    python stage_b.py --out DIR      (a GraphDB container with the repository `csro` loaded with csro.ttl must be running on port 7200)

Steps: (1) regenerate both exports from the unedited ontology and run the tool on them (reproduction check); (2) apply the Stage A weight edit (E2) to
the ontology in GraphDB, regenerate both exports, run the tool; (3) compare the tool with the calculator on the regenerated edited exports and with the
calculator expectation computed from the edit before regeneration (Stage A). The D3FEND technique descriptions (75 triples per export), which come from an
external ontology that is not part of csro.ttl, are added from the shipped exports.
"""

from __future__ import annotations
import os

import argparse
import json
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from rdflib import Graph, Namespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m33d  # noqa: E402

GRAPHDB = "http://localhost:7200/repositories/csro"
QUERIES = Path(os.environ.get("CSRO_REPO", "../CSRO")) / "sparql_queries"
D3F = "http://d3fend.mitre.org/ontologies/d3fend.owl#"
CSRO = "https://w3id.org/csro/ontology#"
RISK_NAME, RULE_NAME = "risk_export.jsonld", "rule_export.jsonld"


def post(path: str, data: bytes, content_type: str, accept: str | None = None) -> bytes:
    request = urllib.request.Request(GRAPHDB + path, data=data, headers={"Content-Type": content_type, **({"Accept": accept} if accept else {})}, method="POST")
    with urllib.request.urlopen(request, timeout=600) as r:
        return r.read()


def export(query_file: str) -> bytes:
    query = (QUERIES / query_file).read_text(encoding="utf-8")
    return post("", urllib.parse.urlencode({"query": query}).encode(), "application/x-www-form-urlencoded", "application/ld+json")


def to_tool_form(regenerated: bytes, shipped: Path, out: Path) -> None:
    graph = Graph().parse(data=regenerated.decode("utf-8"), format="json-ld")
    shipped_doc = json.loads(shipped.read_text(encoding="utf-8"))
    shipped_graph = Graph().parse(shipped, format="json-ld")
    for s, p, o in shipped_graph:
        if str(s).startswith(D3F):
            graph.add((s, p, o))
    context = shipped_doc["@context"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(graph.serialize(format="json-ld", context=context, auto_compact=True), encoding="utf-8")


def build_dataset(out: Path, name: str, risk: bytes, rule: bytes) -> None:
    target = out / "datasets" / name
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(m33d.TOOL_DATA, target)
    to_tool_form(risk, m33d.TOOL_DATA / m33d.EXPORT / RISK_NAME, target / m33d.EXPORT / RISK_NAME)
    to_tool_form(rule, m33d.TOOL_DATA / m33d.EXPORT / RULE_NAME, target / m33d.EXPORT / RULE_NAME)


def strip_for_calculator(path: Path, target: Path) -> None:
    doc = json.loads(path.read_text(encoding="utf-8"))
    for node in doc["@graph"]:
        if node.get("@type") == "csro:AttackAction":
            for key in ("csro:hasExploitabilityRating", "csro:hasExposureRating", "csro:hasLikelihood"):
                node.pop(key, None)
        if node.get("@type") == "csro:Risk":
            node.pop("csro:hasRiskLevel", None)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(doc), encoding="utf-8")


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    stage_a = json.loads((out.parent / "q33_d" / "chosen_parameters.json").read_text(encoding="utf-8"))
    weight = stage_a["weight"]
    risk0, rule0 = export("calculate_risk_ratings.sparql"), export("calculation_rules_export.sparql")
    build_dataset(out, "regen_base", risk0, rule0)
    weight_iri = CSRO + weight["weight"].split(":", 1)[1]
    update = f"PREFIX csro: <{CSRO}> DELETE {{ <{weight_iri}> csro:weightValue ?v }} INSERT {{ <{weight_iri}> csro:weightValue \"{weight['value']}\"^^<http://www.w3.org/2001/XMLSchema#decimal> }} WHERE {{ <{weight_iri}> csro:weightValue ?v }}"
    post("/statements", urllib.parse.urlencode({"update": update}).encode(), "application/x-www-form-urlencoded")
    risk1, rule1 = export("calculate_risk_ratings.sparql"), export("calculation_rules_export.sparql")
    build_dataset(out, "regen_edited", risk1, rule1)
    for name, r_bytes, u_bytes in (("base", risk0, rule0), ("edited", risk1, rule1)):
        strip_for_calculator(out / "datasets" / f"regen_{name}" / m33d.EXPORT / RISK_NAME, out / "calc" / name / RISK_NAME)
        shutil.copy(out / "datasets" / f"regen_{name}" / m33d.EXPORT / RULE_NAME, out / "calc" / name / RULE_NAME)
    specs = [{"name": n, "dataset": n, "compose": "/q11/fixtures/F1/base.yaml", "overrides": "/q11/fixtures/F1/assumptions.conf"} for n in ("regen_base", "regen_edited")]
    m33d.container(out, specs, "stage_b_run")
    print("done")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
