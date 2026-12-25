"""Q1.2: traceable rationale (Card Q1.2): M1.2a link completeness, M1.2b provenance of states, M1.2d conflict probe.

    python m12.py trace    --pilot-out DIR --pilot-files DIR --examples DIR --q21 DIR --q13 DIR    M1.2a and M1.2b on existing tool outputs
    python m12.py conflict-run --out DIR                                                           M1.2d probes in the evaluated image
    python m12.py conflict-score --out DIR

Layers (Card Q1.2): L1 action to required traits, L2 trait to source, L3 assumption state to verifier, L4 matched scenario to profile,
L6 treatment to assumption, state, and weights. L5 is covered by M1.2c. "Resolvable from the factsheet alone" means the information is
in the factsheet; links that point into input files are additionally checked against the files where they are available.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
RESULTS = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"
INPUTS = HERE / "inputs"
IMAGE = "thesis-factsheet-example:c4936bd"
Q11 = HERE.parent / "q11_relations"
Q13 = HERE.parent / "q13_derivation"
CORPUS = HERE.parent / "corpus"
POOL, SUFFIX = "Development pilot", ""


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def as_list(value):
    return value if isinstance(value, list) else [value]


def local(iri: str) -> str:
    return iri.split(":", 1)[1] if ":" in iri else iri


def derive(required: list[str], present: set[str]) -> str:
    """Rule R1 applied to the verifier traits listed in the factsheet."""
    absence = {t[: -len("(absence)")] for t in required if t.endswith("(absence)")}
    presence = {t for t in required if not t.endswith("(absence)")}
    if present & absence:
        return "Dissatisfied"
    if (presence or absence) and presence <= present:
        return "Satisfied"
    return "Unknown"


def layers(document: dict, compose: dict | None, counters: collections.Counter, examples: dict) -> None:
    for service_name, service in document.items():
        counters["services"] += 1
        traits = service["DeploymentTraits"]
        present = {t["id"] for t in traits}
        for action in service["PossibleAttackActions"]:
            technique = action["csro:appliesTechnique"]
            required = [local(t["@id"]) for t in as_list(technique.get("csro:requiresTrait", []))]
            counters["l1_actions"] += 1
            counters["l1_required_listed"] += bool(required)
            ok = bool(required) and all(r in present for r in required)
            counters["l1_resolvable"] += ok
            if not ok:
                examples.setdefault("L1", f"{service_name}: {technique['@id']} requires {required}")
        for trait in traits:
            counters["l2_traits"] += 1
            details = trait.get("sourceDetails")
            if trait.get("source") == "dockerfile":
                counters["l2_dockerfile"] += 1
                counters["l2_dockerfile_line"] += bool(isinstance(details, dict) and details.get("lines"))
                continue
            if isinstance(details, dict) and "services" in details:
                counters["l2_service_key"] += 1
                if compose is not None:
                    keys_ok = True
                    for svc, content in details["services"].items():
                        node = (compose.get("services") or {}).get(svc)
                        if node is None or not all(k in node or k in compose for k in (content or {})):
                            keys_ok = False
                    counters["l2_checked"] += 1
                    counters["l2_checked_ok"] += keys_ok
                    if not keys_ok:
                        examples.setdefault("L2", f"{service_name}: {trait['id']} cites {details}")
            elif isinstance(details, dict) and "Docker Default Capability" in details:
                counters["l2_engine_default"] += 1
            else:
                counters["l2_other"] += 1
        for state in service["ContainerSecurityAssumptionStates"]:
            counters["l3_states"] += 1
            required = state.get("RequiredTraits") or []
            value = state["CalculatedSatisfactionState"]
            if not required:
                counters["l3_no_verifier"] += 1
                counters["l3_no_verifier_unknown"] += value == "Unknown"
                continue
            counters["l3_with_verifier"] += 1
            reproduced = derive(required, present) == value
            counters["l3_verifier_reproduces"] += reproduced
            if value != "Unknown":
                counters["l3_derived_states"] += 1
                counters["l3_derived_reproduced"] += reproduced
        profile = service["MatchingContextScenario"].get("csro:includesAssumption", [])
        counters["l4_services"] += 1
        counters["l4_profile_listed"] += len(as_list(profile)) == len(service["ContainerSecurityAssumptionStates"])
        counters["l4_score_listed"] += any("score" in k.lower() for k in service["MatchingContextScenario"])
        for action in service["PossibleAttackActions"]:
            for impact in as_list(action["csro:causesImpact"]):
                for t in as_list(impact["csro:indicates"].get("csro:isTreatedBy", [])):
                    if isinstance(t, dict) and "TreatmentContext" in t:
                        ctx = t["TreatmentContext"]
                        counters["l6_treatments"] += 1
                        counters["l6_complete"] += bool(t.get("csro:addresses", {}).get("csro:assumptionId")) and bool(ctx.get("AssumptionSatisfactionState")) and "WeightValue" in ctx.get("Exploitability", {}) and "WeightValue" in ctx.get("Exposure", {})
        counters["l6_pruning_text"] += "prun" in json.dumps(service).lower()


def provenance(document: dict, override_keys: set[str] | None, counters: collections.Counter) -> None:
    for service in document.values():
        present = {t["id"] for t in service["DeploymentTraits"]}
        for state in service["ContainerSecurityAssumptionStates"]:
            assumption = state["AssumptionDetails"]["csro:assumptionId"]
            value = state["CalculatedSatisfactionState"]
            required = state.get("RequiredTraits") or []
            evidence = derive(required, present) if required else "Unknown"
            overridden = override_keys is not None and (assumption in override_keys or assumption.split("-")[0] in override_keys)
            truth = "override" if overridden else "artefact" if evidence != "Unknown" else "default"
            counters["states"] += 1
            counters[f"truth_{truth}"] += 1
            unique = value != evidence
            counters["unique_from_factsheet"] += unique
            counters[f"unique_{truth}"] += unique


def trace(pilot_out: Path, pilot_files: Path, examples: Path, q21: Path, q13: Path) -> None:
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (CORPUS / "selection_record.json")).read_text(encoding="utf-8"))
    headline = {(r, p) for r, i in record["repositories"].items() for p in i["headline_files"]}
    fetch = json.loads((pilot_files / "_fetch.json").read_text(encoding="utf-8"))
    sets = collections.OrderedDict((k, []) for k in (f"{POOL}, headline sample (no overrides)", "F1--F5, no overrides", "Chapter 5 example, with its overrides", "Q2.1 sweep on F1 (complete overrides)", "M1.3a probes (no overrides)"))
    for r in fetch:
        if r["status"] != "ok" or (r["repo"], r["path"]) not in headline:
            continue
        key = hashlib.sha1((r["repo"].replace("/", "__") + "/" + r["path"]).encode()).hexdigest()[:12]
        if not (pilot_out / f"{key}-h0.json").exists():
            continue
        document = json.loads((pilot_out / f"{key}-h0.json").read_text(encoding="utf-8"))
        try:
            compose = yaml.safe_load((pilot_files / r["repo"].replace("/", "__") / r["path"]).read_text(encoding="utf-8", errors="replace"))
        except yaml.YAMLError:
            compose = None
        sets[f"{POOL}, headline sample (no overrides)"].append((document, compose, None))
    for i in range(1, 6):
        sets["F1--F5, no overrides"].append((json.loads((examples / f"f{i}-base.json").read_text(encoding="utf-8")), yaml.safe_load((Q11 / "fixtures" / f"F{i}" / "base.yaml").read_text(encoding="utf-8")), None))
    sets["Chapter 5 example, with its overrides"].append((json.loads((examples / "ex-overrides.json").read_text(encoding="utf-8")), None, {"IMG", "CIC", "CIC-5", "NET-2", "RTS-4"}))
    manifest = json.loads((HERE.parent / "q21_context" / "manifest.json").read_text(encoding="utf-8"))
    for i, run in enumerate(manifest["runs"]):
        if run["kind"] in ("sweep", "sweep-ref"):
            sets["Q2.1 sweep on F1 (complete overrides)"].append((json.loads((q21 / "outputs" / f"r{i}.json").read_text(encoding="utf-8")), None, set(manifest["assumption_order"])))
    for p in sorted(q13.glob("*.json")):
        if p.name.startswith(("_", "spec")):
            continue
        sets["M1.3a probes (no overrides)"].append((json.loads(p.read_text(encoding="utf-8")), None, None))

    results = {}
    for label, items in sets.items():
        counters, examples_found, prov = collections.Counter(), {}, collections.Counter()
        for document, compose, override_keys in items:
            layers(document, compose, counters, examples_found)
            provenance(document, override_keys, prov)
        results[label] = {"counters": dict(counters), "provenance": dict(prov), "examples": examples_found}

    lines = ["# M1.2a and M1.2b Results: Traceable Rationale on Tool Output", "",
             "Evaluated image `thesis-factsheet-example:c4936bd`. *Resolvable from the factsheet alone* means that the information that the layer links to is contained in the factsheet. Corpus rows are " + ("the development pilot (not headline evidence)" if not SUFFIX else "the held-out set (final run)") + ".", "",
             "## M1.2a Link Completeness", "", "| Set | L1 actions with all required traits listed and present | L2 traits with service and key | L2 traits from the Docker default set | L2 Dockerfile traits with line | L3 derived states reproduced by the listed verifier traits | L4 scenario profile listed | L4 fit score listed | L6 treatments with assumption, state, weights |", "|---|---|---|---|---|---|---|---|---|"]
    for label, r in results.items():
        c = r["counters"]
        lines.append(f"| {label} | {pct(c.get('l1_resolvable', 0), c.get('l1_actions', 0))} | {pct(c.get('l2_service_key', 0), c.get('l2_traits', 0))} | {pct(c.get('l2_engine_default', 0), c.get('l2_traits', 0))} | {pct(c.get('l2_dockerfile_line', 0), c.get('l2_dockerfile', 0))} | {pct(c.get('l3_derived_reproduced', 0), c.get('l3_derived_states', 0))} | {pct(c.get('l4_profile_listed', 0), c.get('l4_services', 0))} | {pct(c.get('l4_score_listed', 0), c.get('l4_services', 0))} | {pct(c.get('l6_complete', 0), c.get('l6_treatments', 0))} |")
    checked = ", ".join(f"{label}: {pct(r['counters'].get('l2_checked_ok', 0), r['counters'].get('l2_checked', 0))}" for label, r in results.items() if r["counters"].get("l2_checked"))
    lines += ["", "Source-location granularity of the Compose traits: service and key are given (a trait cites the service and the Compose key with its value); the file name and the line are never given. Traits derived from Docker's default capability set (`cap_add_CAP_*` without a `cap_add` key) cite no location in the file; Dockerfile traits carry rule, lines, and messages. Cited service and key exist in the input file (checked where the input file is available): " + (checked or "not checked") + ".", "",
              "Counterexamples: " + ("; ".join(f"{label} {layer}: {text}" for label, r in results.items() for layer, text in r["examples"].items()) or "none") + ".", "",
              "Treatment pruning text in the factsheet (L6): " + ", ".join(f"{label}: {r['counters'].get('l6_pruning_text', 0)} services" for label, r in results.items()) + ".", "",
              "## M1.2b Provenance of States", "", "A state's origin is artefact-derived (verifier traits), override, or default Unknown. From the factsheet alone, the origin is unique only when the state differs from what the listed verifier traits give (then it must be an override); every other state is consistent with an override that sets the same value.", "",
              "| Set | States | Truth: artefact | Truth: override | Truth: default | Origin unique from the factsheet alone | of which overrides | From factsheet plus input files |", "|---|---|---|---|---|---|---|---|"]
    for label, r in results.items():
        p = r["provenance"]
        lines.append(f"| {label} | {p.get('states', 0)} | {p.get('truth_artefact', 0)} | {p.get('truth_override', 0)} | {p.get('truth_default', 0)} | {pct(p.get('unique_from_factsheet', 0), p.get('states', 0))} | {p.get('unique_override', 0)} | decided by the override file, the Compose file, and the verifier rule |")
    lines.append("")
    (RESULTS / f"m12ab{SUFFIX}_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (RESULTS / f"m12ab{SUFFIX}_results.json").write_text(json.dumps(results, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print("\n".join(lines))


CONFLICTS = [
    ("c-rts1", "RTS-1", 'user: "1000:1000"', None, {"RTS-1": "Dissatisfied"}, "evidence Satisfied (non-root user), override Dissatisfied"),
    ("c-rts2", "RTS-2", "read_only: true", None, {"RTS-2": "Dissatisfied"}, "evidence Satisfied (read-only), override Dissatisfied"),
    ("c-rts3-a", "RTS-3", "cap_drop: [ALL]", None, {"RTS-3": "Dissatisfied"}, "evidence Satisfied (drop all), override Dissatisfied"),
    ("c-rts3-b", "RTS-3", "cap_add: [NET_ADMIN]", None, {"RTS-3": "Satisfied"}, "evidence Dissatisfied (NET_ADMIN), override Satisfied"),
    ("c-net1-a", "NET-1", "networks: [backend]@@networks:\n  backend:\n    internal: true\n", None, {"NET-1": "Dissatisfied"}, "evidence Satisfied (internal network), override Dissatisfied"),
    ("c-net1-b", "NET-1", "", None, {"NET-1": "Satisfied"}, "evidence Dissatisfied (default network), override Satisfied"),
    ("c-img1-a", "IMG-1", "", "clean", {"IMG-1": "Dissatisfied"}, "evidence Satisfied (clean Hadolint run), override Dissatisfied"),
    ("c-img1-b", "IMG-1", "", "findings", {"IMG-1": "Satisfied"}, "evidence Unknown (findings), override Satisfied"),
]


def compose_text(body: str) -> str:
    text = "services:\n  app:\n    image: alpine:3.20\n"
    service, _, top = body.partition("@@")
    if service.strip():
        text += "".join("    " + line + "\n" for line in service.strip("\n").split("\n"))
    return text + top


def conflict_run(out: Path) -> None:
    INPUTS.mkdir(parents=True, exist_ok=True)
    for name in ("clean", "findings"):
        (INPUTS / f"{name}.dockerfile").write_bytes((Q13 / "inputs" / f"{name}.dockerfile").read_bytes())
    (INPUTS / "empty-compose.yaml").write_text("services:\n  app:\n    image: alpine:3.20\n", encoding="utf-8", newline="\n")
    out.mkdir(parents=True, exist_ok=True)
    specs = []
    for name, _assumption, body, dockerfile, override, _note in CONFLICTS:
        (INPUTS / f"{name}.yaml").write_text(compose_text(body), encoding="utf-8", newline="\n")
        (INPUTS / f"{name}.json").write_text(json.dumps(override), encoding="utf-8", newline="\n")
        base = {"compose": f"/q13/inputs/{name}.yaml"}
        if dockerfile:
            base["dockerfiles"] = [f"/q13/inputs/{dockerfile}.dockerfile"]
        specs.append({"name": f"{name}-both", **base, "overrides": f"/q13/inputs/{name}.json"})
        specs.append({"name": f"{name}-artefact", **base})
        specs.append({"name": f"{name}-override", "compose": "/q13/inputs/empty-compose.yaml", "overrides": f"/q13/inputs/{name}.json"})
    (out / "spec.json").write_text(json.dumps(specs, indent=1), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'spec.json'}:/spec.json:ro", "-v", f"{HERE}:/q13:ro", "-v", f"{Q13 / 'shims'}:/shims:ro", "-v", f"{Q13 / 'q13_container.py'}:/runner.py:ro", "-v", f"{out}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def conflict_score(out: Path) -> None:
    def load(name):
        return json.loads((out / f"{name}.json").read_text(encoding="utf-8"))

    def view(document):
        s = next(iter(document.values()))
        return s, {a["AssumptionDetails"]["csro:assumptionId"]: a["CalculatedSatisfactionState"] for a in s["ContainerSecurityAssumptionStates"]}

    rows = []
    for name, assumption, _body, _dockerfile, override, note in CONFLICTS:
        sb, states_b = view(load(f"{name}-both"))
        sa, states_a = view(load(f"{name}-artefact"))
        _so, states_o = view(load(f"{name}-override"))
        both_text, artefact_text = json.dumps(load(f"{name}-both")).lower(), json.dumps(load(f"{name}-artefact")).lower()
        markers = [w for w in ("conflict", "contradict", "overrid", "manual") if w in both_text and w not in artefact_text]
        same_traits = sorted(t["id"] for t in sb["DeploymentTraits"]) == sorted(t["id"] for t in sa["DeploymentTraits"])
        wanted = list(override.values())[0]
        rows.append({"probe": name, "assumption": assumption, "case": note, "artefact_state": states_a[assumption], "override": wanted, "state_used": states_b[assumption], "override_wins": states_b[assumption] == wanted, "traits_unchanged": same_traits, "factsheet_markers": markers, "identical_to_override_only": states_b == states_o})
    wins = sum(r["override_wins"] for r in rows)
    lines = ["# M1.2d Conflict Probe: Override Against Artefact Evidence", "",
             f"Evaluated image `{IMAGE}`. For each of the five artefact-derivable assumptions an override that contradicts the evidence in the Compose file or the Dockerfile. *Override wins* means that the factsheet reports the override state. *Factsheet marker* is any of the words conflict, contradict, override, or manual that appears in the factsheet of the conflict run but not in the factsheet of the run without the override.", "",
             "| Probe | Assumption | Case | State from the artefact alone | Override | State in the factsheet | Override wins | Evidence trait still listed | Factsheet marker |", "|---|---|---|---|---|---|---|---|---|"]
    lines += [f"| {r['probe']} | {r['assumption']} | {r['case']} | {r['artefact_state']} | {r['override']} | {r['state_used']} | {'yes' if r['override_wins'] else 'no'} | {'yes' if r['traits_unchanged'] else 'no'} | {', '.join(r['factsheet_markers']) or 'none'} |" for r in rows]
    lines += ["", f"Override wins in {pct(wins, len(rows))} of the probes; the factsheet shows no marker of the conflict in {pct(sum(not r['factsheet_markers'] for r in rows), len(rows))}; in {pct(sum(r['identical_to_override_only'] for r in rows), len(rows))} the states equal those of a run with the override and no artefact evidence (the evidence has no effect on the output).", ""]
    (RESULTS / "m12d_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (RESULTS / "m12d_results.json").write_text(json.dumps(rows, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["trace", "conflict-run", "conflict-score"])
    for name in ("pilot-out", "pilot-files", "examples", "q21", "q13", "out"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--set", choices=["development", "held-out"], default="development")
    a = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    if a.set == "held-out":
        POOL, SUFFIX = "Held-out", "_held-out"
    if a.command == "trace":
        trace(a.pilot_out, a.pilot_files, a.examples, a.q21, a.q13)
    elif a.command == "conflict-run":
        conflict_run(a.out)
    else:
        conflict_score(a.out)
