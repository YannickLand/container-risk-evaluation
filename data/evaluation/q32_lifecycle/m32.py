"""Q3.2: lifecycle integration (Card Q3.2): M3.2a run time, M3.2b interface inventory, M3.2d lifecycle coverage table.

    python m32.py timing     --files DIR --out DIR      M3.2a: warm analysis time, CLI start-up, container start (local machine)
    python m32.py interfaces --out DIR                  M3.2b: command line, REST interface, image, offline operation, exit codes
    python m32.py report     --out DIR                  writes results/m32_summary.md

The wrapper policy and the pipeline demonstration (M3.2c) are in `demo/`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
RESULTS = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"
CORPUS = ROOT / "data" / "evaluation" / "corpus"
IMAGE = "thesis-factsheet-example:c4936bd"


def sh(command: list[str], timeout=600) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=timeout)


def hardware() -> dict:
    cpu = sh(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Select-Object -First 1).Name + ' | ' + (Get-CimInstance Win32_Processor | Select-Object -First 1).NumberOfLogicalProcessors + ' logical processors | ' + [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB) + ' GB RAM'"]).stdout.strip()
    docker = sh(["docker", "version", "--format", "{{.Server.Version}} on {{.Server.Os}}/{{.Server.Arch}}"]).stdout.strip()
    image = sh(["docker", "image", "inspect", IMAGE, "--format", "{{.Id}}"]).stdout.strip()
    return {"cpu": cpu, "docker": docker, "image_id": image, "python_host": sys.version.split()[0], "os": platform.platform()}


def stats(values: list[float]) -> dict:
    values = sorted(values)
    p95 = values[min(len(values) - 1, int(round(0.95 * (len(values) - 1))))]
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values), "p95": p95, "max": values[-1], "min": values[0]}


def timing(files: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (CORPUS / "selection_record.json")).read_text(encoding="utf-8"))
    fetched = [r for r in json.loads((files / "_fetch.json").read_text(encoding="utf-8")) if r["status"] == "ok"]
    listing = [{"id": r["repo"] + "/" + r["path"], "path": "/corpus/" + r["repo"].replace("/", "__") + "/" + r["path"]} for r in fetched]
    listing += [{"id": f"F{i}", "path": f"/q11/fixtures/F{i}/base.yaml"} for i in range(1, 6)]
    (out / "list.json").write_text(json.dumps(listing), encoding="utf-8")
    command = ["docker", "run", "--rm", "--entrypoint", "python", "-v", f"{out / 'list.json'}:/list.json:ro", "-v", f"{files}:/corpus:ro", "-v", f"{Q11}:/q11:ro", "-v", f"{HERE / 'timing_container.py'}:/t.py:ro", "-v", f"{out}:/out", IMAGE, "/t.py"]
    done = sh(command, timeout=3000)
    print(done.stdout.strip(), done.stderr.strip()[-300:])
    host = {"container_trivial": [], "container_cli_f1": []}
    for _ in range(10):
        started = time.perf_counter()
        sh(["docker", "run", "--rm", "--entrypoint", "python", IMAGE, "-c", "pass"])
        host["container_trivial"].append(time.perf_counter() - started)
    for _ in range(10):
        started = time.perf_counter()
        sh(["docker", "run", "--rm", "--entrypoint", "python", "-v", f"{Q11}:/q11:ro", IMAGE, "-c", "from factsheet.cli import cli; cli()", "generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/tmp/f1.json"])
        host["container_cli_f1"].append(time.perf_counter() - started)
    (out / "timing_host.json").write_text(json.dumps({"hardware": hardware(), **host}), encoding="utf-8")


def curl(args: list[str]) -> tuple[str, str]:
    done = sh(["curl.exe", "-s", "-w", "\n%{http_code} %{content_type}", *args])
    body, _, tail = done.stdout.rpartition("\n")
    return body, tail.strip()


def interfaces(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    result = {"cli": {}, "rest": {}, "offline": {}}
    shell = ["docker", "run", "--rm", "--entrypoint", "python", "-v", f"{Q11}:/q11:ro", "-v", f"{HERE / 'demo'}:/demo:ro"]

    def cli(args: list[str], network=None) -> dict:
        command = shell[:3] + (["--network", network] if network else []) + shell[3:] + [IMAGE, "-c", "from factsheet.cli import cli; cli()", *args]
        done = sh(command)
        return {"exit_status": done.returncode, "stdout_bytes": len(done.stdout), "stderr_last": done.stderr.strip().splitlines()[-1][:200] if done.stderr.strip() else ""}

    cases = {
        "valid file": ["generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/tmp/o.json"],
        "valid file with a risk that reaches Significant": ["generate-factsheet", "/demo/compose.s2.yml", "-o", "/tmp/o.json"],
        "missing input file": ["generate-factsheet", "/nonexistent.yml", "-o", "/tmp/o.json"],
        "empty Compose file": ["generate-factsheet", "/demo/empty.yml", "-o", "/tmp/o.json"],
        "malformed YAML": ["generate-factsheet", "/demo/malformed.yml", "-o", "/tmp/o.json"],
        "override file missing": ["generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/tmp/o.json", "--overrides", "/nonexistent.json"],
        "unwritable output path": ["generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/proc/nonexistent/o.json"],
        "extract-traits": ["extract-traits", "/q11/fixtures/F1/base.yaml"],
    }
    result["cli"] = {name: cli(args) for name, args in cases.items()}
    result["offline"] = {"cli with network none": cli(cases["valid file"], network="none")}

    name = "q32api"
    sh(["docker", "rm", "-f", name])
    sh(["docker", "run", "-d", "--name", name, "-p", "5004:5004", IMAGE])
    try:
        for _ in range(60):
            try:
                if urllib.request.urlopen("http://localhost:5004/api/v1/health", timeout=2).status == 200:
                    break
            except (urllib.error.URLError, OSError):
                time.sleep(1)
        f1 = str(Q11 / "fixtures" / "F1" / "base.yaml")
        dockerfile = str(Q11 / "fixtures" / "F1" / "analyzer.dockerfile")
        demo = str(HERE / "demo")
        rest = {}
        rest["GET /api/v1/health"] = curl(["http://localhost:5004/api/v1/health"])
        rest["GET /api/v1/version"] = curl(["http://localhost:5004/api/v1/version"])
        rest["GET /api/docs (Swagger UI)"] = curl(["-L", "http://localhost:5004/api/docs"])[1:]
        rest["POST generate-factsheet"] = curl(["-X", "POST", "-F", f"compose_file=@{f1}", "http://localhost:5004/api/v1/generate-factsheet"])
        rest["POST generate-factsheet, inline JSON overrides"] = curl(["-X", "POST", "-F", f"compose_file=@{f1}", "-F", 'overrides={"NET":"Satisfied"}', "http://localhost:5004/api/v1/generate-factsheet"])
        rest["POST generate-factsheet, Dockerfile"] = curl(["-X", "POST", "-F", f"compose_file=@{f1}", "-F", f"dockerfile_0=@{dockerfile}", "http://localhost:5004/api/v1/generate-factsheet"])
        rest["POST extract-traits"] = curl(["-X", "POST", "-F", f"compose_file=@{f1}", "http://localhost:5004/api/v1/extract-traits"])
        rest["POST generate-treatment-report"] = curl(["-X", "POST", "-F", f"compose_file=@{f1}", "http://localhost:5004/api/v1/generate-treatment-report"])
        rest["POST generate-factsheet, no file"] = curl(["-X", "POST", "http://localhost:5004/api/v1/generate-factsheet"])
        rest["POST generate-factsheet, malformed YAML"] = curl(["-X", "POST", "-F", f"compose_file=@{demo}/malformed.yml", "http://localhost:5004/api/v1/generate-factsheet"])
        rest["POST generate-factsheet, risk at Significant"] = curl(["-X", "POST", "-F", f"compose_file=@{demo}/compose.s2.yml", "http://localhost:5004/api/v1/generate-factsheet"])
        result["rest"] = {k: {"status": v[1] if isinstance(v, tuple) and len(v) == 2 else v[-1], "body_bytes": len(v[0]) if isinstance(v, tuple) and len(v) == 2 else 0} for k, v in rest.items()}
        result["rest_body_samples"] = {k: v[0][:200] for k, v in rest.items() if isinstance(v, tuple) and len(v) == 2 and ("health" in k or "version" in k or "no file" in k or "malformed" in k)}
        rest_factsheet = json.loads(rest["POST generate-factsheet"][0]) if rest["POST generate-factsheet"][1].startswith("200") else None
        cli_run = sh(["docker", "run", "--rm", "--entrypoint", "python", "-v", f"{Q11}:/q11:ro", IMAGE, "-c", "import sys; from factsheet.cli import cli; sys.argv=['f','generate-factsheet','/q11/fixtures/F1/base.yaml','-o','/dev/stdout']; cli()"])
        try:
            cli_factsheet = json.loads(cli_run.stdout[cli_run.stdout.index("{"): cli_run.stdout.rindex("}") + 1])
        except ValueError:
            cli_factsheet = None
        result["rest_equals_cli"] = rest_factsheet is not None and cli_factsheet is not None and rest_factsheet == cli_factsheet
        server = sh(["curl.exe", "-s", "-I", "http://localhost:5004/api/v1/health"]).stdout
        result["rest_server_header"] = [l for l in server.splitlines() if l.lower().startswith("server")]
    finally:
        sh(["docker", "rm", "-f", name])
    # offline REST inside a container without network
    sh(["docker", "rm", "-f", "q32off"])
    sh(["docker", "run", "-d", "--name", "q32off", "--network", "none", IMAGE])
    try:
        time.sleep(8)
        probe = sh(["docker", "exec", "q32off", "python", "-c", "import urllib.request; print(urllib.request.urlopen('http://localhost:5004/api/v1/health').read().decode())"])
        result["offline"]["REST health inside a container with network none"] = {"exit_status": probe.returncode, "stdout": probe.stdout.strip()[:100]}
    finally:
        sh(["docker", "rm", "-f", "q32off"])
    cfg = sh(["docker", "image", "inspect", IMAGE, "--format", "{{json .Config.Cmd}} | user={{.Config.User}} | exposed={{json .Config.ExposedPorts}} | workdir={{.Config.WorkingDir}} | created={{.Created}}"]).stdout.strip()
    tools = sh(["docker", "run", "--rm", "--entrypoint", "sh", IMAGE, "-c", "python --version; hadolint --version; pip list 2>/dev/null | grep -i -E '^(flask|gunicorn|click|pyyaml|rdflib)'"]).stdout.strip()
    result["image"] = {"config": cfg, "tools": tools, "hardware": hardware()}
    (out / "interfaces.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1)[:3000])


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def report(out: Path, out_label: str | None = None) -> None:
    timing_c = json.loads((out / "timing.json").read_text(encoding="utf-8"))
    timing_h = json.loads((out / "timing_host.json").read_text(encoding="utf-8"))
    interfaces_r = json.loads((out / "interfaces.json").read_text(encoding="utf-8")) if (out / "interfaces.json").exists() else None
    warm = timing_c["warm"]
    per_file = [statistics.mean(w["times"]) for w in warm]
    per_service = [statistics.mean(w["times"]) / w["services"] for w in warm if w["services"]]
    f = stats(per_file)
    s = stats(per_service)
    buckets = {}
    for w in warm:
        b = "1" if w["services"] == 1 else "2--5" if w["services"] <= 5 else "6--15" if w["services"] <= 15 else "more than 15"
        buckets.setdefault(b, []).append((w["services"], statistics.mean(w["times"])))
    lines = ["# Q3.2 Results: Lifecycle Integration", "", "## M3.2a Run Time", "",
             f"Machine: {timing_h['hardware']['cpu']}; Docker {timing_h['hardware']['docker']}; image id `{timing_h['hardware']['image_id']}`; Python 3.12 in the image. Warm analysis: `generate_factsheet` on the parsed Compose file after one warm-up call, {timing_c['repeats']} repeats per file, {len(warm)} files (the 162 development files and F1 to F5). Start-up and container times are wall clock times of separate processes (10 repeats; image cached locally). Development corpus and fixtures; no pass or fail threshold.", "",
             "| Measure | n | Mean | Median | 95th percentile | Maximum |", "|---|---|---|---|---|---|",
             f"| Warm analysis per file (s) | {f['n']} | {f['mean']:.3f} | {f['median']:.3f} | {f['p95']:.3f} | {f['max']:.3f} |",
             f"| Warm analysis per service (s) | {s['n']} | {s['mean']:.3f} | {s['median']:.3f} | {s['p95']:.3f} | {s['max']:.3f} |"]
    for label, key in (("Python start (`python -c pass`)", "python_start"), ("Package import (`import factsheet.factsheet_generator`)", "package_import"), ("CLI `--help`", "cli_help"), ("CLI full run on F1 (process start included)", "cli_full_f1"), ("CLI full run on F1 with Dockerfile and Hadolint", "cli_full_f1_dockerfile")):
        v = stats(timing_c[key])
        lines.append(f"| {label} (s) | {v['n']} | {v['mean']:.3f} | {v['median']:.3f} | {v['p95']:.3f} | {v['max']:.3f} |")
    for label, key in (("Container start (`docker run`, trivial command)", "container_trivial"), ("Container run of the CLI on F1", "container_cli_f1")):
        v = stats(timing_h[key])
        lines.append(f"| {label} (s) | {v['n']} | {v['mean']:.3f} | {v['median']:.3f} | {v['p95']:.3f} | {v['max']:.3f} |")
    lines += ["", "Warm analysis time against the number of services in the file:", "", "| Services in the file | Files | Mean time per file (s) | Mean time per service (s) |", "|---|---|---|---|"]
    for b in ("1", "2--5", "6--15", "more than 15"):
        if b in buckets:
            vals = buckets[b]
            lines.append(f"| {b} | {len(vals)} | {statistics.mean(t for _n, t in vals):.3f} | {statistics.mean(t / n for n, t in vals):.3f} |")
    if timing_c.get("warm_skipped"):
        lines += ["", f"Files not timed because the warm path (PyYAML parse and `generate_factsheet`) failed: {timing_c['warm_skipped']}."]
    if out_label:
        (RESULTS / f"m32a_{out_label}_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
        print("\n".join(lines))
        return
    if interfaces_r:
        lines += ["", "## M3.2b Interface Inventory (Verified by Running)", "", "Image: " + interfaces_r["image"]["config"], "", "```", interfaces_r["image"]["tools"], "```", "",
                  "### Command line", "", "| Case | Exit status | stdout bytes | Last line on stderr |", "|---|---|---|---|"]
        lines += [f"| {k} | {v['exit_status']} | {v['stdout_bytes']} | {v['stderr_last']} |" for k, v in interfaces_r["cli"].items()]
        lines += ["", "### REST interface (the image's default command; port 5004)", "", "| Request | HTTP status and content type | Response bytes |", "|---|---|---|"]
        lines += [f"| {k} | {v['status']} | {v['body_bytes']} |" for k, v in interfaces_r["rest"].items()]
        lines += ["", f"The factsheet returned by the REST interface equals the factsheet written by the command line for F1: {interfaces_r['rest_equals_cli']}. Server header: {', '.join(interfaces_r['rest_server_header']) or 'none'}.", "",
                  "### Offline operation", "", "| Case | Exit status | Output |", "|---|---|---|"]
        lines += [f"| {k} | {v['exit_status']} | {v.get('stdout', '') or ('stdout bytes ' + str(v.get('stdout_bytes', '')))} |" for k, v in interfaces_r["offline"].items()]
    lines += ["", "## M3.2d Lifecycle Coverage (Design Analysis)", "",
              "Placements mentioned in the records are marked with the record identifiers (E1 to E6; pointers from the card, no statement content).", "",
              "| Lifecycle point | Status | Basis | Mentioned in |", "|---|---|---|---|",
              "| Editing (developer's machine) | possible with existing interfaces | command line or container on a local file; no editor integration | |",
              "| Pre-commit | possible with existing interfaces | a hook can call the container or the command line; offline; about 2 s per file including container start (M3.2a); not demonstrated | E1 (hook on the device) |",
              "| Pipeline (pull request) | demonstrated (local dry run and hosted run on a public repository) | workflow, wrapper, and four pull request scenarios in `demo/` (M3.2c) | E2, E3, E4, E6 |",
              "| Release or deployment decision | possible with existing interfaces | the wrapper can gate a release branch or an environment; the policy for pre-existing findings and the threshold are configuration of the wrapper, not of the tool | E4 (risk-based release policy) |",
              "| Central on-demand service | possible with existing interfaces | the REST interface in the published image (port 5004, upload of the Compose file); development server only | E1 |",
              "| Runtime monitoring | not provided | the tool analyses descriptors, not running containers | |",
              "| Comparison of Compose version histories | not provided | each run analyses one revision; the replay of changes is in Card Q3.3 | E3 |",
              "| Update of the knowledge base | not provided as a function | a new image or a replaced data directory (`--data-dir`) is needed; stored factsheets are not flagged (Card Q3.3) | E1 |", ""]
    (RESULTS / "m32_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["timing", "interfaces", "report"])
    parser.add_argument("--files", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--label")
    a = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    {"timing": lambda: timing(a.files, a.out), "interfaces": lambda: interfaces(a.out), "report": lambda: report(a.out, a.label)}[a.command]()
