"""Executes M1.1d probes inside the evaluated tool image.

Mounts: /spec.json (read-only), /q11 (read-only), /out (writable).
Spec entry: {"name", "compose", "dockerfiles"?, "overrides"?, "env"?, "cwd"?, "no_hadolint"?, "swap_scenarios"?}
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

OUT = Path("/out")
DATA = Path("/app/data")


def swapped_data(labels: list[str], name: str) -> str:
    target = Path(f"/tmp/data_swapped_{name}")
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(DATA, target)
    path = target / "tra_model" / "query_results" / "15_full_csro" / "risk_export.jsonld"
    document = json.loads(path.read_text(encoding="utf-8"))
    graph = document["@graph"]
    positions = [i for i, n in enumerate(graph) if n.get("@type") == "csro:ContextScenario" and n.get("rdfs:label") in labels]
    assert len(positions) == 2, positions
    graph[positions[0]], graph[positions[1]] = graph[positions[1]], graph[positions[0]]
    path.write_text(json.dumps(document), encoding="utf-8")
    return str(target)


def run(spec: dict) -> dict:
    out_file = OUT / f"{spec['name']}.json"
    command = [sys.executable, "-c", "from factsheet.cli import cli; cli()", "generate-factsheet", spec["compose"], "-o", str(out_file)]
    for dockerfile in spec.get("dockerfiles", []):
        command += ["--dockerfile", dockerfile]
    if "overrides" in spec:
        command += ["--overrides", spec["overrides"]]
    if spec.get("swap_scenarios"):
        command += ["--data-dir", swapped_data(spec["swap_scenarios"], spec["name"])]
    env = {**os.environ, "PYTHONUTF8": "1", **spec.get("env", {})}
    if spec.get("no_hadolint"):
        env["PATH"] = "/usr/bin:/bin"
    meta = {"name": spec["name"], "hadolint_visible": shutil.which("hadolint", path=env["PATH"]) is not None}
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=180, env=env, cwd=spec.get("cwd"))
    meta.update({"exit_status": done.returncode, "stderr": done.stderr[-600:], "output_exists": out_file.exists()})
    return meta


def main() -> None:
    specs = json.loads(Path("/spec.json").read_text(encoding="utf-8"))
    results = [run(s) for s in specs]
    (OUT / "_runs.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(len(results), "probes,", sum(1 for r in results if r["exit_status"] != 0), "with non-zero exit")


if __name__ == "__main__":
    main()
