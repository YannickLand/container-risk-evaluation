"""M1.3a: which assumptions have a working detector, with positive and negative probes (Card Q1.3).

    python probes.py write                       write probe inputs under inputs/
    python probes.py run   --out DIR             run the probes and the 540 trait-oracle fixtures in the evaluated image
    python probes.py score --out DIR --risk-export F   write results/m13a_summary.md and results/m13a_results.json

Expected states below were written before any probe was run. They follow rule R1 of the specification (an absence trait
present gives Dissatisfied; presence traits present, or an absence verifier without its trait, gives Satisfied; otherwise Unknown)
applied to the effective Compose setting, not to the tool's output.
"""

from __future__ import annotations

import argparse
import collections
import json
import subprocess
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUTS = HERE / "inputs"
RESULTS = HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
ORACLE = ROOT / "data" / "evaluation" / "trait_oracle" / "oracle"
CLEAN = 'FROM alpine:3.20\nUSER 1000\nCMD ["sleep", "1"]\n'
FINDINGS = 'FROM debian:12\nRUN apt-get update && apt-get install -y curl\nCMD ["sleep", "1"]\n'
INTERNAL = "networks: [backend]@@networks:\n  backend:\n    internal: true\n"


def compose(body: str = "") -> str:
    text = "services:\n  app:\n    image: alpine:3.20\n"
    service_part, _, top = body.partition("@@")
    if service_part.strip():
        text += textwrap.indent(service_part.strip("\n"), "    ") + "\n"
    return text + top


# (name, assumption, role, compose body, dockerfile, shim, no_hadolint, expected state, note)
PROBES = [
    ("r1-uid-gid", "RTS-1", "positive", 'user: "1000:1000"', None, None, False, "Satisfied", ""),
    ("r1-uid", "RTS-1", "positive", 'user: "1000"', None, None, False, "Satisfied", ""),
    ("r1-name", "RTS-1", "negative", "user: appuser", None, None, False, "Unknown", "a named user cannot be classified without the image"),
    ("r1-none", "RTS-1", "negative", "", None, None, False, "Unknown", ""),
    ("r1-root-uid", "RTS-1", "negative", 'user: "0"', None, None, False, "Unknown", "positive-evidence detector: root gives Unknown, not Dissatisfied"),
    ("r1-root-name", "RTS-1", "negative", "user: root", None, None, False, "Unknown", ""),
    ("r1-root-pair", "RTS-1", "negative", 'user: "0:0"', None, None, False, "Unknown", ""),
    ("r1-dockerfile-user", "RTS-1", "negative", "", "clean", None, False, "Unknown", "Dockerfile USER is not read (card prediction 2)"),
    ("r2-true", "RTS-2", "positive", "read_only: true", None, None, False, "Satisfied", ""),
    ("r2-false", "RTS-2", "negative", "read_only: false", None, None, False, "Unknown", ""),
    ("r2-none", "RTS-2", "negative", "", None, None, False, "Unknown", ""),
    ("r2-tmpfs", "RTS-2", "negative", "tmpfs:\n- /tmp", None, None, False, "Unknown", ""),
    ("r3-drop-all", "RTS-3", "positive", "cap_drop:\n- ALL", None, None, False, "Satisfied", ""),
    ("r3-drop-all-lower", "RTS-3", "positive", "cap_drop: [all]", None, None, False, "Satisfied", ""),
    ("r3-none", "RTS-3", "negative", "", None, None, False, "Unknown", ""),
    ("r3-drop-subset", "RTS-3", "negative", "cap_drop: [NET_RAW]", None, None, False, "Unknown", ""),
    ("r3-add-net-admin", "RTS-3", "negative", "cap_add: [NET_ADMIN]", None, None, False, "Dissatisfied", ""),
    ("r3-add-sys-admin", "RTS-3", "negative", "cap_add: [SYS_ADMIN]", None, None, False, "Dissatisfied", ""),
    ("r3-drop-all-add-net-admin", "RTS-3", "negative", "cap_drop: [ALL]\ncap_add: [NET_ADMIN]", None, None, False, "Dissatisfied", ""),
    ("r3-drop-all-add-ptrace", "RTS-3", "positive", "cap_drop: [ALL]\ncap_add: [SYS_PTRACE]", None, None, False, "Satisfied", "only NET_ADMIN and SYS_ADMIN are absence traits (partial coverage)"),
    ("r3-privileged", "RTS-3", "negative", "privileged: true", None, None, False, "Dissatisfied", "privileged grants all capabilities including NET_ADMIN and SYS_ADMIN"),
    ("r3-add-all", "RTS-3", "negative", "cap_add: [ALL]", None, None, False, "Dissatisfied", "ALL includes NET_ADMIN and SYS_ADMIN"),
    ("n1-default", "NET-1", "negative", "", None, None, False, "Dissatisfied", "no network entry: default network, external"),
    ("n1-internal", "NET-1", "positive", INTERNAL, None, None, False, "Satisfied", ""),
    ("n1-bridge", "NET-1", "negative", "networks: [front]@@networks:\n  front:\n    driver: bridge\n", None, None, False, "Dissatisfied", ""),
    ("n1-mixed", "NET-1", "negative", "networks: [front, backend]@@networks:\n  front:\n    driver: bridge\n  backend:\n    internal: true\n", None, None, False, "Dissatisfied", "one external network is enough"),
    ("n1-none", "NET-1", "positive", "network_mode: none", None, None, False, "Satisfied", ""),
    ("n1-host", "NET-1", "negative", "network_mode: host", None, None, False, "Dissatisfied", "the host network is external"),
    ("n1-macvlan", "NET-1", "negative", "networks: [lan]@@networks:\n  lan:\n    driver: macvlan\n", None, None, False, "Dissatisfied", ""),
    ("i1-clean", "IMG-1", "positive", "", "clean", None, False, "Satisfied", ""),
    ("i1-findings", "IMG-1", "negative", "", "findings", None, False, "Unknown", "presence-only verifier: findings give Unknown"),
    ("i1-no-dockerfile", "IMG-1", "negative", "", None, None, False, "Unknown", ""),
    ("i1-no-hadolint", "IMG-1", "negative", "", "clean", None, True, "Unknown", ""),
    ("i1-shim-timeout", "IMG-1", "negative", "", "clean", "timeout", False, "Unknown", "analysis did not complete: no verification"),
    ("i1-shim-garbage", "IMG-1", "negative", "", "clean", "garbage", False, "Unknown", "unparsable output: no verification"),
    ("i1-shim-empty", "IMG-1", "negative", "", "clean", "empty", False, "Unknown", "empty output: no verification"),
    ("i1-shim-crash", "IMG-1", "negative", "", "clean", "crash", False, "Unknown", "exit status 2, empty output: no verification"),
    ("n2-label", "NET-2", "negative", "labels:\n  firewall: host-level", None, None, False, "Unknown", "no detector expected; no Compose input can establish a host firewall"),
    ("n2-all-caps-net", "NET-2", "negative", "cap_drop: [ALL]\nnetwork_mode: none", None, None, False, "Unknown", "hardest Compose evidence for network protection; still no host firewall evidence"),
]
VERIFIER_KINDS = {"NET-1": "absence of `external_network` (Compose)", "IMG-1": "presence of `dockerfile_no_findings` (Hadolint)", "RTS-1": "presence of `non-root_user` (Compose)", "RTS-2": "presence of `read_only_filesystem` (Compose)", "RTS-3": "presence of `cap_drop_all`, absence of `cap_add_CAP_NET_ADMIN` and `cap_add_CAP_SYS_ADMIN` (Compose)", "NET-2": "presence of `host-level_firewall` (no emitting source)"}
JUDGEMENT = {
    "RTS-1": ("partly", "Only the Compose `user` field is read; a numeric non-root UID is Satisfied, named users and image defaults are not classified, and a Dockerfile `USER` is ignored."),
    "RTS-2": ("covers", "`read_only: true` is the Compose expression of a read-only root filesystem; the assumption is not about writable `tmpfs` mounts."),
    "RTS-3": ("partly", "Only `cap_drop` ALL, `cap_add` NET_ADMIN and SYS_ADMIN are used; other capabilities and the privileged flag are not treated."),
    "NET-1": ("approximates", "Segmentation is reduced to the absence of an external network; internal networks and `network_mode: none` count, other kinds of segmentation (several internal networks) are not distinguished."),
    "IMG-1": ("approximates", "A Hadolint run without findings stands for an image that was scanned and hardened; it says nothing about vulnerability scanning of the image."),
    "NET-2": ("no detector", "The Compose file cannot express a host-level firewall; the verifier trait has no emitting source."),
}


def write() -> None:
    INPUTS.mkdir(parents=True, exist_ok=True)
    (INPUTS / "clean.dockerfile").write_text(CLEAN, encoding="utf-8", newline="\n")
    (INPUTS / "findings.dockerfile").write_text(FINDINGS, encoding="utf-8", newline="\n")
    for name, _a, _r, body, *_ in PROBES:
        (INPUTS / f"{name}.yaml").write_text(compose(body), encoding="utf-8", newline="\n")


def run(out: Path) -> None:
    write()
    out.mkdir(parents=True, exist_ok=True)
    specs = []
    for name, _a, _r, _b, dockerfile, shim, no_hadolint, *_ in PROBES:
        spec = {"name": name, "compose": f"/q13/inputs/{name}.yaml"}
        if dockerfile:
            spec["dockerfiles"] = [f"/q13/inputs/{dockerfile}.dockerfile"]
        if shim:
            spec["shim"] = shim
        if no_hadolint:
            spec["no_hadolint"] = True
        specs.append(spec)
    (out / "spec.json").write_text(json.dumps(specs, indent=1), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'spec.json'}:/spec.json:ro", "-v", f"{HERE}:/q13:ro", "-v", f"{HERE / 'shims'}:/shims:ro", "-v", f"{HERE / 'q13_container.py'}:/runner.py:ro", "-v", f"{out}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])
    fixtures = out / "fixtures"
    fixtures.mkdir(exist_ok=True)
    ids = sorted(p.parent.name for p in (ORACLE / "fixtures").glob("*/compose.yaml"))
    jobs = [{"job": i, "compose": f"/oracle/fixtures/{i}/compose.yaml", "hashseed": "0"} for i in ids]
    (fixtures / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    runner = ROOT / "data" / "evaluation" / "q11_relations" / "container_runner.py"
    command = ["docker", "run", "--rm", "-v", f"{fixtures / 'jobs.json'}:/jobs.json:ro", "-v", f"{ORACLE}:/oracle:ro", "-v", f"{runner}:/runner.py:ro", "-v", f"{fixtures}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def states_of(path: Path, service: str | None = None) -> dict | None:
    if not path.exists():
        return None
    document = json.loads(path.read_text(encoding="utf-8"))
    name = service or next(iter(document))
    return {a["AssumptionDetails"]["csro:assumptionId"]: a["CalculatedSatisfactionState"] for a in document[name]["ContainerSecurityAssumptionStates"]}


def traits_of(path: Path) -> list[str]:
    document = json.loads(path.read_text(encoding="utf-8"))
    return sorted(t["id"] for t in document[next(iter(document))]["DeploymentTraits"])


def score(out: Path, risk_export: Path) -> None:
    graph = json.loads(risk_export.read_text(encoding="utf-8"))["@graph"]
    assumptions = {}
    for node in graph:
        if node.get("@type") == "csro:ContainerSecurityAssumption":
            ids = lambda key: [x["@id"].split(":", 1)[1] for x in ([node[key]] if isinstance(node.get(key), dict) else node.get(key, []))]
            assumptions[node["csro:assumptionId"]] = {"description": node["csro:description"], "category": node["csro:belongsToCategory"]["@id"].split(":", 1)[1], "presence": ids("csro:isVerifiableBy"), "absence": ids("csro:isVerifiableByAbsence")}
    runs = {r["name"]: r for r in json.loads((out / "_runs.json").read_text(encoding="utf-8"))}
    fixture_runs = {r["job"]: r for r in json.loads((out / "fixtures" / "_runs.json").read_text(encoding="utf-8"))["runs"]}

    probe_rows, per_assumption = [], collections.defaultdict(lambda: collections.Counter())
    emitted = collections.Counter()
    baseline = states_of(out / "r1-none.json")
    for name, assumption, role, body, dockerfile, shim, no_hadolint, expected, note in PROBES:
        path = out / f"{name}.json"
        observed = states_of(path)
        state = observed[assumption] if observed else "tool failed"
        traits = traits_of(path) if observed else []
        emitted.update(traits)
        other_changed = sorted(a for a, s in (observed or {}).items() if s != baseline[a] and a != assumption)
        agree = state == expected
        per_assumption[assumption]["probes"] += 1
        per_assumption[assumption]["agree"] += agree
        probe_rows.append({"name": name, "assumption": assumption, "role": role, "setting": body.replace("@@", "; top-level: ").replace("\n", "; ").rstrip("; ") or "(none)", "dockerfile": dockerfile or "", "shim": shim or ("no Hadolint" if no_hadolint else ""), "expected": expected, "observed": state, "agree": agree, "other_non_unknown": other_changed, "note": note, "traits": [t for t in traits if t.startswith("dockerfile_")]})

    constant = collections.defaultdict(collections.Counter)
    failed_fixtures = 0
    for job, r in fixture_runs.items():
        if r["exit_status"] != 0 or not r["output_exists"]:
            failed_fixtures += 1
            continue
        document = json.loads((out / "fixtures" / f"{job}.json").read_text(encoding="utf-8"))
        for service in document.values():
            for a in service["ContainerSecurityAssumptionStates"]:
                constant[a["AssumptionDetails"]["csro:assumptionId"]][a["CalculatedSatisfactionState"]] += 1
    for row in probe_rows:
        for a in row["other_non_unknown"]:
            constant[a]["(probe)"] += 0

    inventory = []
    for key, a in assumptions.items():
        verifier = key in VERIFIER_KINDS
        if not (a["presence"] or a["absence"]):
            kind = "no verifier"
        elif key == "IMG-1":
            kind = "detector from Dockerfile (Hadolint)"
        elif key == "NET-2":
            kind = "verifier without detector"
        else:
            kind = "detector from Compose"
        states = constant.get(key, collections.Counter())
        inventory.append({"id": key, "category": a["category"], "description": a["description"], "kind": kind, "verifier": VERIFIER_KINDS.get(key, ""), "fixture_states": dict(states)})
    kinds = collections.Counter(i["kind"] for i in inventory)
    non_unknown_without_detector = {i["id"]: i["fixture_states"] for i in inventory if i["kind"] in ("no verifier", "verifier without detector") and set(i["fixture_states"]) - {"Unknown"}}

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "m13a_results.json").write_text(json.dumps({"inventory": inventory, "probes": probe_rows, "kinds": dict(kinds), "fixtures_run": len(fixture_runs), "fixtures_failed": failed_fixtures, "non_unknown_without_detector": non_unknown_without_detector}, indent=1), encoding="utf-8", newline="\n")

    lines = ["# M1.3a Results: Detector Applicability", "",
             f"Evaluated image `{IMAGE}`. Expected states were fixed before the run (`probes.py`); each probe is a one-service Compose file (`inputs/`), run without overrides. The Hadolint failure probes use stand-in executables (`shims/`) that report the version and then time out, print text that is not JSON, print nothing, or exit with status 2.", "",
             "## Inventory of the 45 Assumptions", "", "| Class | Assumptions |", "|---|---|"]
    for kind in ("detector from Compose", "detector from Dockerfile (Hadolint)", "verifier without detector", "no verifier"):
        lines.append(f"| {kind} | {kinds[kind]} |")
    lines += ["", "Assumptions with a verifier in the knowledge base:", "", "| Assumption | Category | Verifier | Class | Coverage judgement (author-judged, labelled as such) |", "|---|---|---|---|---|"]
    for i in inventory:
        if i["verifier"]:
            judgement = JUDGEMENT[i["id"]]
            lines.append(f"| {i['id']} | {i['category']} | {i['verifier']} | {i['kind']} | {judgement[0]}: {judgement[1]} |")
    ran_assumptions = sum(1 for i in inventory if i["kind"] in ("no verifier", "verifier without detector"))
    lines += ["", f"No-detector check: across the {len(fixture_runs) - failed_fixtures} trait-oracle fixtures that the tool analysed ({failed_fixtures} failed or were rejected) and all probes, the {ran_assumptions} assumptions without a working detector " + ("were Unknown in every run." if not non_unknown_without_detector else f"left Unknown in some runs: {non_unknown_without_detector}."), "",
              "## Probes (positive and negative)", "", "| Probe | Assumption | Role | Setting | Dockerfile or Hadolint | Expected | Observed | Agree | Note |", "|---|---|---|---|---|---|---|---|---|"]
    for r in probe_rows:
        lines.append(f"| {r['name']} | {r['assumption']} | {r['role']} | `{r['setting']}` | {(r['dockerfile'] + ' ' + r['shim']).strip()} | {r['expected']} | {r['observed']} | {'yes' if r['agree'] else '**no**'} | {r['note']} |")
    lines += ["", "Agreement per assumption:", "", "| Assumption | Probes | Observed as expected |", "|---|---|---|"]
    for a, c in per_assumption.items():
        lines.append(f"| {a} | {c['probes']} | {c['agree']} |")
    side = [r for r in probe_rows if r["other_non_unknown"]]
    lines += ["", "## Hadolint Path in Four States (Amendment 3)", "", "| Probe | State of the analysis | Dockerfile traits emitted | IMG-1 |", "|---|---|---|---|"]
    state_of = {"i1-no-dockerfile": "not run (no Dockerfile)", "i1-no-hadolint": "not run (Hadolint unavailable)", "i1-shim-timeout": "failed (timeout after 30 s)", "i1-shim-garbage": "failed (output is not JSON)", "i1-shim-empty": "failed (empty output)", "i1-shim-crash": "failed (exit status 2, empty output)", "i1-clean": "completed, no findings", "i1-findings": "completed, with findings"}
    for r in probe_rows:
        if r["name"] in state_of:
            lines.append(f"| {r['name']} | {state_of[r['name']]} | {', '.join(f'`{t}`' for t in r['traits']) or 'none'} | {r['observed']} |")
    lines += ["", f"Baseline (a service without settings, probe `r1-none`): every assumption is Unknown except NET-1, which is Dissatisfied because the default network counts as external (card prediction 4). Probes in which an assumption other than the probed one differs from this baseline: {len(side)}" + (": " + "; ".join(f"{r['name']} ({', '.join(r['other_non_unknown'])})" for r in side) if side else "") + ".", ""]
    (RESULTS / "m13a_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:80]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["write", "run", "score"])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--risk-export", type=Path)
    a = parser.parse_args()
    {"write": lambda: write(), "run": lambda: run(a.out), "score": lambda: score(a.out, a.risk_export)}[a.command]()
