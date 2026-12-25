"""M1.1d: input dependencies of the factsheet tool (Card Q1.1).

    python m11d.py run   --risk-export F       write inputs, run all probes (container and native), store raw outputs in temp
    python m11d.py score --run-dir DIR         analyse (D5 needs the outputs of harness.py run in DIR) and write results

Each dependency is probed by specified tests; the result records what the tool does, whether the factsheet exposes the
dependency, and where it is documented.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUTS = HERE / "m11d" / "inputs"
RESULTS = HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
NATIVE = Path(os.environ.get("TOOL_REPO", "../container-risk-factsheet")) / ".venv" / "Scripts" / "factsheet.exe"
sys.path.insert(0, str(ROOT / "tools"))

MIN = "service_min.yaml"
OVR: dict[str, str] = {}


def ovr(name: str, content: str) -> str:
    OVR[name] = content
    return f"m11d/inputs/o_{name}.json"
NET2 = '{"NET-2":"Satisfied"}'


def write_inputs() -> None:
    INPUTS.mkdir(parents=True, exist_ok=True)

    def put(name: str, data: bytes | str) -> None:
        (INPUTS / name).write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))

    for n, c in OVR.items():
        put(f"o_{n}.json", c)
    put(MIN, "services:\n  app:\n    image: alpine:3.20\n")
    put("d1_web_db.yaml", "services:\n  web:\n    image: alpine:3.20\n  db:\n    image: alpine:3.20\n")
    put("d1_db_web.yaml", "services:\n  db:\n    image: alpine:3.20\n  web:\n    image: alpine:3.20\n")
    put("d1_clean.dockerfile", 'FROM alpine:3.20\nUSER 1000\nCMD ["sleep", "1"]\n')
    put("d6_bom.yaml", b"\xef\xbb\xbf" + "services:\n  app:\n    image: alpine:3.20\n    labels:\n      note: \"gr\u00fc\u00dfe \u00e4\u00f6\u00fc\"\n".encode("utf-8"))
    both = {"NET": "Satisfied", "NET-2": "Dissatisfied"}
    put("f_json.json", json.dumps(both))
    put("f_yaml.yaml", "NET: Satisfied\nNET-2: Dissatisfied\n")
    put("f_conf.conf", "# comment\nNET=Satisfied\nNET-2=Dissatisfied\n")
    put("f_json_in.conf", json.dumps(both))
    put("f_conf_in.json", "NET=Satisfied\nNET-2=Dissatisfied\n")
    put("c_inline_comment.conf", "NET-2=Satisfied # note\n")
    put("c_line_comment.conf", "# note\nNET-2=Satisfied\n")
    put("c_spaces.conf", "NET-2 = Satisfied\n")
    put("c_quoted.conf", 'NET-2="Satisfied"\n')
    put("c_crlf.conf", "NET-2=Satisfied\r\nNET=Satisfied\r\n")
    put("c_bom.conf", b"\xef\xbb\xbfNET-2=Satisfied\n")
    put("c_duplicate.conf", "NET-2=Satisfied\nNET-2=Dissatisfied\n")
    put("c_colon.conf", "NET-2: Satisfied\n")
    put("c_trailing_space.conf", "NET-2=Satisfied \n")
    put("c_lowercase_value.conf", "NET-2=satisfied\n")
    from build_oracle_sheet import PROFILE_7, PROFILE_8

    for name, profile in (("d4_case7.conf", PROFILE_7), ("d4_case8.conf", PROFILE_8)):
        states = {}
        for state, ids in profile.items():
            for a in ids:
                states[a] = state
        put(name, "\n".join(f"{a}={s}" for a, s in states.items()) + "\n")


def probes(labels: tuple[str, str]) -> list[dict]:
    p = []

    def add(name, dep, **kw):
        p.append({"name": name, "dep": dep, **kw})

    analyzer = "fixtures/F1/analyzer.dockerfile"
    clean = "m11d/inputs/d1_clean.dockerfile"
    # D1
    add("d1-web-db-one", "D1", compose="m11d/inputs/d1_web_db.yaml", dockerfiles=[analyzer])
    add("d1-db-web-one", "D1", compose="m11d/inputs/d1_db_web.yaml", dockerfiles=[analyzer])
    add("d1-web-db-two", "D1", compose="m11d/inputs/d1_web_db.yaml", dockerfiles=[analyzer, clean])
    add("d1-db-web-two", "D1", compose="m11d/inputs/d1_db_web.yaml", dockerfiles=[analyzer, clean])
    add("d1-one-service-two", "D1", compose="m11d/inputs/" + MIN, dockerfiles=[analyzer, clean])
    # D2
    add("d2-hadolint", "D2", compose="fixtures/F1/base.yaml", dockerfiles=[analyzer], overrides_file="fixtures/F1/assumptions.conf")
    add("d2-no-hadolint", "D2", compose="fixtures/F1/base.yaml", dockerfiles=[analyzer], overrides_file="fixtures/F1/assumptions.conf", no_hadolint=True)
    add("d2-native", "D2", compose="fixtures/F1/base.yaml", dockerfiles=[analyzer], overrides_file="fixtures/F1/assumptions.conf", native=True, container=False)
    add("d2-clean-hadolint", "D2", compose="m11d/inputs/" + MIN, dockerfiles=[clean])
    add("d2-clean-no-hadolint", "D2", compose="m11d/inputs/" + MIN, dockerfiles=[clean], no_hadolint=True)
    # D3
    add("d3-baseline", "D3", compose="m11d/inputs/" + MIN)
    for key, value in [("k-dash", "NET-2"), ("k-underscore", "NET_2"), ("k-iri", "csro:NET_2"), ("k-lower", "net-2"), ("k-category", "NET"), ("k-category-lower", "net")]:
        add(f"d3-{key}", "D3", compose="m11d/inputs/" + MIN, overrides_file=ovr(key, json.dumps({value: "Satisfied"})))
    for key, value in [("v-lower", "satisfied"), ("v-upper", "SATISFIED"), ("v-padded", "Satisfied "), ("v-invalid", "Maybe"), ("v-empty", "")]:
        add(f"d3-{key}", "D3", compose="m11d/inputs/" + MIN, overrides_file=ovr(key, json.dumps({"NET-2": value})))
    add("d3-unknown-key", "D3", compose="m11d/inputs/" + MIN, overrides_file=ovr("unknown-key", json.dumps({"XYZ-9": "Satisfied"})))
    add("d3-malformed-json", "D3", compose="m11d/inputs/" + MIN, overrides_file=ovr("malformed-json", '{"NET-2": "Satisfied"'))
    add("d3-inline-cli", "D3", compose="m11d/inputs/" + MIN, overrides=NET2)
    for key, content in [
        ("p-cat-then-id", {"NET": "Satisfied", "NET-2": "Dissatisfied"}),
        ("p-id-then-cat", {"NET-2": "Dissatisfied", "NET": "Satisfied"}),
        ("p-dash-then-underscore", {"NET-2": "Dissatisfied", "NET_2": "Satisfied"}),
        ("p-underscore-then-dash", {"NET_2": "Satisfied", "NET-2": "Dissatisfied"}),
        ("p-iri-then-dash", {"csro:NET_2": "Satisfied", "NET-2": "Dissatisfied"}),
        ("p-dash-then-iri", {"NET-2": "Dissatisfied", "csro:NET_2": "Satisfied"}),
    ]:
        add(f"d3-{key}", "D3", compose="m11d/inputs/" + MIN, overrides_file=ovr(key, json.dumps(content)))
    add("d3-f-inline-as-json-file", "D3", compose="m11d/inputs/" + MIN, overrides_file=ovr("f-inline", json.dumps({"NET": "Satisfied", "NET-2": "Dissatisfied"})))
    for name, f in [("f-json-file", "f_json.json"), ("f-yaml-file", "f_yaml.yaml"), ("f-conf-file", "f_conf.conf"), ("f-json-in-conf", "f_json_in.conf"), ("f-conf-in-json", "f_conf_in.json")]:
        add(f"d3-{name}", "D3", compose="m11d/inputs/" + MIN, overrides_file="m11d/inputs/" + f)
    for name in ["inline_comment", "line_comment", "spaces", "quoted", "crlf", "bom", "duplicate", "colon", "trailing_space", "lowercase_value"]:
        add(f"d3-c-{name}", "D3", compose="m11d/inputs/" + MIN, overrides_file=f"m11d/inputs/c_{name}.conf")
    # D4
    for case in ("case7", "case8"):
        add(f"d4-{case}", "D4", compose="m11d/inputs/" + MIN, overrides_file=f"m11d/inputs/d4_{case}.conf")
        add(f"d4-{case}-swapped", "D4", compose="m11d/inputs/" + MIN, overrides_file=f"m11d/inputs/d4_{case}.conf", swap=list(labels))
    # D6
    for base in ("F1", "F2", "F3", "F4", "F5"):
        add(f"d6-{base}-container", "D6", compose=f"fixtures/{base}/base.yaml")
        add(f"d6-{base}-native", "D6", compose=f"fixtures/{base}/base.yaml", native=True, container=False)
    add("d6-cwd-root", "D6", compose="q11/fixtures/F4/base.yaml", cwd="/", relative_container=True, env={"PYTHONPATH": "/app"})
    add("d6-cwd-fixture", "D6", compose="base.yaml", cwd="/q11/fixtures/F4", relative_container=True, env={"PYTHONPATH": "/app"})
    add("d6-lc-all-c", "D6", compose="fixtures/F4/base.yaml", env={"LC_ALL": "C", "LANG": "C"})
    add("d6-tz", "D6", compose="fixtures/F4/base.yaml", env={"TZ": "Asia/Tokyo"})
    add("d6-bom-container", "D6", compose="m11d/inputs/d6_bom.yaml")
    add("d6-bom-native", "D6", compose="m11d/inputs/d6_bom.yaml", native=True, container=False)
    return p


def container_spec(p: dict) -> dict | None:
    if p.get("container", True) is False:
        return None
    spec = {"name": p["name"], "compose": p["compose"] if p.get("relative_container") else f"/q11/{p['compose']}"}
    if p.get("dockerfiles"):
        spec["dockerfiles"] = [f"/q11/{d}" for d in p["dockerfiles"]]
    if "overrides" in p:
        spec["overrides"] = p["overrides"]
    if "overrides_file" in p:
        spec["overrides"] = f"/q11/{p['overrides_file']}"
    for key in ("env", "cwd", "no_hadolint"):
        if key in p:
            spec[key] = p[key]
    if p.get("swap"):
        spec["swap_scenarios"] = p["swap"]
    return spec


def run_container(specs: list[dict], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "spec.json").write_text(json.dumps(specs, indent=1), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'spec.json'}:/spec.json:ro", "-v", f"{HERE}:/q11:ro", "-v", f"{HERE / 'm11d_container.py'}:/runner.py:ro", "-v", f"{out}:/out", IMAGE, "python", "/runner.py"]
    r = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip(), r.stderr.strip()[-300:])


def run_native(items: list[dict], out: Path) -> list[dict]:
    out.mkdir(parents=True, exist_ok=True)
    runs = []
    for p in items:
        command = [str(NATIVE), "generate-factsheet", str(HERE / p["compose"]), "-o", str(out / f"{p['name']}.json")]
        for d in p.get("dockerfiles", []):
            command += ["--dockerfile", str(HERE / d)]
        if "overrides_file" in p:
            command += ["--overrides", str(HERE / p["overrides_file"])]
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})
        runs.append({"name": p["name"], "exit_status": done.returncode, "stderr": done.stderr[-600:], "output_exists": (out / f"{p['name']}.json").exists()})
    (out / "_runs.json").write_text(json.dumps(runs, indent=1), encoding="utf-8")
    return runs


def labels_of_tie(risk_export: Path) -> tuple[str, str]:
    graph = json.loads(risk_export.read_text(encoding="utf-8"))["@graph"]
    names = {n["@id"]: n["rdfs:label"] for n in graph if n.get("@type") == "csro:ContextScenario"}
    return names["csro:HardenedScenario"], names["csro:HybridCloudScenario"]


def run(risk_export: Path, run_dir: Path) -> None:
    all_probes = probes(labels_of_tie(risk_export))
    write_inputs()
    specs = [s for s in (container_spec(p) for p in all_probes) if s]
    run_container(specs, run_dir / "container")
    natives = [p for p in all_probes if p.get("native")]
    runs = run_native(natives, run_dir / "native")
    print("native:", len(runs), "probes,", sum(1 for r in runs if r["exit_status"] != 0), "non-zero")
    (run_dir / "probes.json").write_text(json.dumps(all_probes, indent=1), encoding="utf-8")


# ---------------------------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------------------------


def load_run(dir_: Path) -> dict:
    runs = {r["name"]: r for r in json.loads((dir_ / "_runs.json").read_text(encoding="utf-8"))} if (dir_ / "_runs.json").exists() else {}
    return runs


def doc_of(dir_: Path, name: str):
    f = dir_ / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def states(service: dict) -> dict:
    return {a["AssumptionDetails"]["csro:assumptionId"]: a["CalculatedSatisfactionState"] for a in service["ContainerSecurityAssumptionStates"]}


def err_line(stderr: str) -> str:
    lines = [l for l in stderr.strip().splitlines() if "Error" in l or "Exception" in l]
    return (lines[0] if lines else (stderr.strip().splitlines() or [""])[-1])[:140]


def score(run_dir: Path) -> None:
    from harness import content

    probes_ = {p["name"]: p for p in json.loads((run_dir / "probes.json").read_text(encoding="utf-8"))}
    cdir, ndir = run_dir / "container", run_dir / "native"
    cruns, nruns = load_run(cdir), load_run(ndir)

    def get(name):
        native = probes_[name].get("container", True) is False
        d, runs = (ndir, nruns) if native else (cdir, cruns)
        return runs.get(name), doc_of(d, name)

    out = {"d1": [], "d2": [], "d3": [], "d4": [], "d5": {}, "d6": []}
    lines = ["# M1.1d Results: Input Dependencies", "", f"Evaluated image `{IMAGE}` (Python 3.12, Linux, Hadolint 2.12.0); native runs use the Windows virtual environment of the same tool commit (Python 3.14, no Hadolint).", ""]

    # D1
    lines += ["## D1 Positional Mapping of Dockerfiles to Services", "", "| Probe | Compose service order | Dockerfiles | Service with Dockerfile traits | Dockerfile traits per service | IMG-1 state per service |", "|---|---|---|---|---|---|"]
    for name in [n for n, p in probes_.items() if p["dep"] == "D1"]:
        meta, doc = get(name)
        if doc is None:
            row = {"probe": name, "exit_status": meta["exit_status"], "stderr": meta["stderr"][-160:]}
            out["d1"].append(row)
            lines.append(f"| {name} | | | run failed ({meta['exit_status']}): {meta['stderr'][-120:].strip()} | | |")
            continue
        per = {s: sorted(t["id"] for t in v["DeploymentTraits"] if t["id"].startswith("dockerfile_")) for s, v in doc.items()}
        img = {s: states(v)["IMG-1"] for s, v in doc.items()}
        service_field = sorted({json.dumps(t.get("sourceDetails", {}).get("service")) for v in doc.values() for t in v["DeploymentTraits"] if t["id"].startswith("dockerfile_")})
        row = {"probe": name, "order": list(doc), "dockerfiles": probes_[name].get("dockerfiles"), "traits": per, "img1": img, "service_field_in_source_details": service_field}
        out["d1"].append(row)
        with_traits = [s for s, ts in per.items() if any(t not in ("dockerfile_analyzed", "dockerfile_no_findings") for t in ts)]
        lines.append(f"| {name} | {', '.join(doc)} | {len(probes_[name]['dockerfiles'])} | {', '.join(with_traits) or 'none'} | " + "; ".join(f"{s}: {len(ts)}" for s, ts in per.items()) + " | " + "; ".join(f"{s}: {v}" for s, v in img.items()) + " |")
    lines.append("")

    # D2
    lines += ["## D2 Availability of Hadolint", "", "| Probe | Hadolint visible | Exit | Dockerfile traits | `dockerfile_analyzed` source details | IMG-1 |", "|---|---|---|---|---|---|"]
    for name in [n for n, p in probes_.items() if p["dep"] == "D2"]:
        meta, doc = get(name)
        if doc is None:
            lines.append(f"| {name} | | {meta['exit_status']} | run failed | | |")
            continue
        s = next(iter(doc.values()))
        dts = sorted(t["id"] for t in s["DeploymentTraits"] if t["id"].startswith("dockerfile_"))
        analyzed = next((t.get("sourceDetails") for t in s["DeploymentTraits"] if t["id"] == "dockerfile_analyzed"), None)
        visible = meta.get("hadolint_visible", False)
        out["d2"].append({"probe": name, "hadolint_visible": visible, "traits": dts, "analyzed_details": analyzed, "img1": states(s)["IMG-1"]})
        lines.append(f"| {name} | {visible} | {meta['exit_status']} | {', '.join(dts)} | `{json.dumps(analyzed)}` | {states(s)['IMG-1']} |")
    lines.append("")

    # D3
    base_meta, base_doc = get("d3-baseline")
    base_states = states(next(iter(base_doc.values())))
    lines += ["## D3 Override Keys, Values, and File Formats", "", "Effect on the 45 assumption states relative to the run without overrides (`d3-baseline`); only the changed assumptions are listed.", "", "| Probe | Exit | Changed assumptions | Note |", "|---|---|---|---|"]
    for name in [n for n, p in probes_.items() if p["dep"] == "D3" and n != "d3-baseline"]:
        meta, doc = get(name)
        if doc is None:
            row = {"probe": name, "exit_status": meta["exit_status"], "error": meta["stderr"][-200:]}
            out["d3"].append(row)
            lines.append(f"| {name} | {meta['exit_status']} | | error: {err_line(meta['stderr'])} |")
            continue
        st = states(next(iter(doc.values())))
        changed = {k: st[k] for k in st if st[k] != base_states[k]}
        shown = ", ".join(f"{k}={v}" for k, v in list(changed.items())[:6]) + (f" and {len(changed) - 6} more" if len(changed) > 6 else "")
        out["d3"].append({"probe": name, "exit_status": meta["exit_status"], "changed": changed})
        lines.append(f"| {name} | {meta['exit_status']} | {shown or 'none'} | |")
    lines.append("")

    # D4
    lines += ["## D4 Scenario Tie-Break and Export Order", "", "Profiles of cases 7 and 8 of the hand oracle (45 explicit states). Case 8 ties on total score and on exact matches between two scenarios; case 7 is decided by exact matches. The swapped runs use a copy of the knowledge snapshot in which the two tied scenarios exchange positions.", "", "| Probe | Matched scenario |", "|---|---|"]
    for name in [n for n, p in probes_.items() if p["dep"] == "D4"]:
        meta, doc = get(name)
        label = next(iter(doc.values()))["MatchingContextScenario"]["ScenarioLabel"] if doc else f"run failed ({meta['exit_status']})"
        out["d4"].append({"probe": name, "scenario": label})
        lines.append(f"| {name} | {label} |")
    import re

    base_doc_text = json.dumps(next(iter(doc_of(cdir, "d4-case8").values())))
    tie_words = len(re.findall(r"\btie[ds]?\b", base_doc_text, re.I))
    lines += ["", f"The factsheet contains no indication of a tie: the whole words `tie`, `tied`, `ties` occur {tie_words} times.", ""]

    # D5
    lines += _d5(run_dir, out)

    # D6
    lines += ["## D6 Environment: Native versus Container, Working Directory, Locale, Time Zone, Encoding", "", "| Probe | Exit | Risk content equal to container run | Raw bytes equal | Raw bytes equal after newline normalisation | Note |", "|---|---|---|---|---|---|"]
    for name in [n for n, p in probes_.items() if p["dep"] == "D6"]:
        meta, doc = get(name)
        reference = name.replace("-native", "-container")
        if name.endswith("-native"):
            rmeta, rdoc = get(reference)
        elif name.startswith(("d6-cwd", "d6-lc", "d6-tz")):
            rmeta, rdoc = get("d6-F4-container")
        else:
            rmeta, rdoc = (None, None) if not name.endswith("container") else (meta, doc)
        if doc is None:
            err = err_line(meta["stderr"])
            out["d6"].append({"probe": name, "exit_status": meta["exit_status"], "error": err})
            lines.append(f"| {name} | {meta['exit_status']} | | | | error: {err} |")
            continue
        same = rdoc is not None and {k: content(v) for k, v in doc.items()} == {k: content(v) for k, v in rdoc.items()}
        d = cdir if not name.endswith("-native") else ndir
        rd = cdir
        raw = (d / f"{name}.json").read_bytes()
        rraw = (rd / f"{reference if name.endswith('-native') else ('d6-F4-container' if name.startswith(('d6-cwd', 'd6-lc', 'd6-tz')) else name)}.json").read_bytes() if rdoc is not None else b""
        eq = raw == rraw
        eq_nl = raw.replace(b"\r\n", b"\n") == rraw.replace(b"\r\n", b"\n")
        out["d6"].append({"probe": name, "exit_status": meta["exit_status"], "content_equal": same, "raw_equal": eq, "raw_equal_after_newline_normalisation": eq_nl})
        lines.append(f"| {name} | {meta['exit_status']} | {'yes' if same else 'no'} | {'yes' if eq else 'no'} | {'yes' if eq_nl else 'no'} | |")
    lines.append("")

    lines += [
        "## Overview of the Dependencies",
        "",
        "| Dependency | Prediction (Card Q1.1) | Observed | Exposed in the factsheet | Documented in the tool documentation |",
        "|---|---|---|---|---|",
        "| D1 Dockerfile to service mapping | 2: reordering services changes which service receives the Dockerfile traits | Confirmed: the Dockerfile follows the position, not the service; a surplus Dockerfile is ignored silently | Partly: source details of Dockerfile traits name the service they were attached to, not the positional rule | Yes (CLI reference, Dockerfile how-to) |",
        "| D2 Hadolint availability | 5: without Hadolint the factsheet records `dockerfile_analyzed` as unavailable and IMG-1 stays Unknown | Confirmed; with Hadolint the same clean Dockerfile gives `dockerfile_no_findings` and IMG-1 Satisfied | Yes: `available: false` in the source details; the Hadolint version is not recorded | Yes (Dockerfile how-to) |",
        "| D3 Overrides | 6: inline comments in `.conf` files are not stripped; keys follow a priority order | Confirmed. Priority: full IRI over underscore form over dash form, individual identifiers over categories, independent of the order in the file. Silently ignored: lower-case keys, unknown keys, padded, empty, and invalid values, quoted values, `:` separators, a BOM before the first key, JSON content in a `.conf` file. Duplicate keys: last wins. `.conf` content in a `.json` file crashes with an `AttributeError`. The CLI rejects inline JSON because `--overrides` must name an existing file | No: the factsheet neither lists overrides nor reports ignored entries | Formats and key forms yes (including inline JSON for the CLI, which fails); priority between key forms, case handling, and comments no |",
        "| D4 Scenario tie-break | not predicted separately (Chapter 5) | Confirmed: exchanging the two tied scenarios in the snapshot changes the match of case 8 from Hardened to Hybrid Cloud; case 7, decided by exact matches, is unchanged | No: nothing in the factsheet indicates a tie | Only as \"breaking ties by score\" (the order rule is stated in Chapter 5) |",
        "| D5 Order of the output | 1: output key order follows input order | Confirmed: service order follows the input order in every A1 variant; trait order differs from the base in about half of them; the order of assumption states and attack actions never changes; risk content is unchanged | Not applicable | No |",
        "| D6 Environment | not predicted | Native Windows run (Python 3.14) and container run (Python 3.12) give identical risk content for all five bases; raw bytes differ only in line endings (CRLF natively); working directory, locale, time zone, a BOM, and non-ASCII values have no effect. The `factsheet` entry script of the image fails and the package is importable only from the application directory | No | No |",
        "",
    ]

    # exposure: does the factsheet mention overrides or tie breaking?
    sample = json.dumps(doc_of(cdir, "d4-case8"))
    out["exposure"] = {"mentions_override": bool(re.search(r"(?<![A-Za-z_])override", sample, re.I)), "mentions_tie": bool(re.search(r"\btie[ds]?\b", sample, re.I))}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "m11d_results.json").write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    text = "\n".join(lines).rstrip("\n") + "\n"
    (RESULTS / "m11d_summary.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


def _d5(run_dir: Path, out: dict) -> list[str]:
    import collections

    import yaml  # noqa: PLC0415

    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    harness_dir = run_dir.parent / "q11_run"
    lines = ["## D5 Order of Services and Lists in the Output", "", "A1 variants of every base (single and composed), compared with the base output of the same run set: order of the services in the output, and order of traits, assumption states, and attack actions within a service (all with identical risk content).", ""]
    if not harness_dir.exists():
        return lines + ["Outputs of `harness.py run` not found; not evaluated.", ""]
    tally = collections.Counter()
    examples = {}
    for e in manifest["entries"]:
        if "A1" not in e["relations"]:
            continue
        base = json.loads((harness_dir / f"a-{e['base']}-h0.json").read_text(encoding="utf-8"))
        var = json.loads((harness_dir / f"{e['id']}.json").read_text(encoding="utf-8"))
        input_order = list(yaml.safe_load((HERE / e["file"]).read_text(encoding="utf-8-sig"))["services"])
        tally["variants"] += 1
        tally["service order follows input order"] += list(var) == input_order
        if list(var) != list(base):
            tally["service order differs from base"] += 1
        for label, getter in (("trait order", lambda s: [t["id"] for t in s["DeploymentTraits"]]), ("state order", lambda s: [a["AssumptionDetails"]["csro:assumptionId"] for a in s["ContainerSecurityAssumptionStates"]]), ("action order", lambda s: [a["@id"] for a in s["PossibleAttackActions"]])):
            if any(getter(var[s]) != getter(base[s]) for s in base if s in var):
                tally[f"{label} differs from base"] += 1
                examples.setdefault(label, e["id"])
        if (harness_dir / f"{e['id']}.json").read_bytes() != (harness_dir / f"a-{e['base']}-h0.json").read_bytes():
            tally["raw output differs from base"] += 1
    out["d5"] = dict(tally)
    lines += ["| Measure | Variants |", "|---|---|"] + [f"| {k} | {v} of {tally['variants']} |" if k != "variants" else f"| variants evaluated | {v} |" for k, v in tally.items()]
    lines += ["", "Examples: " + ", ".join(f"{k}: `{v}`" for k, v in examples.items()) + "." if examples else "No order differences found.", ""]
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--risk-export", type=Path)
    parser.add_argument("--run-dir", type=Path, required=True)
    a = parser.parse_args()
    if a.command == "run":
        run(a.risk_export, a.run_dir)
    else:
        score(a.run_dir)
