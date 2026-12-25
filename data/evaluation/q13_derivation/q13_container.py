"""Runs M1.3a probes inside the evaluated tool image.

Mounts: /spec.json (read-only), /q13 (read-only inputs), /shims (read-only Hadolint stand-ins), /out (writable).
Spec entry: {"name", "compose", "dockerfiles"?, "overrides"?, "shim"?, "no_hadolint"?}
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

OUT = Path("/out")


def prepare_shims() -> None:
    target = Path("/tmp/shims")
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree("/shims", target)
    for path in target.rglob("hadolint"):
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
        path.chmod(0o755)


def run(spec: dict) -> dict:
    out_file = OUT / f"{spec['name']}.json"
    command = [sys.executable, "-c", "from factsheet.cli import cli; cli()", "generate-factsheet", spec["compose"], "-o", str(out_file)]
    for dockerfile in spec.get("dockerfiles", []):
        command += ["--dockerfile", dockerfile]
    if "overrides" in spec:
        command += ["--overrides", spec["overrides"]]
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONHASHSEED": "0"}
    if spec.get("no_hadolint"):
        env["PATH"] = "/usr/bin:/bin"
    if spec.get("shim"):
        env["PATH"] = f"/tmp/shims/{spec['shim']}:{env['PATH']}"
    meta = {"name": spec["name"], "hadolint": shutil.which("hadolint", path=env["PATH"])}
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=180, env=env)
    meta.update({"exit_status": done.returncode, "stderr": done.stderr[-600:], "output_exists": out_file.exists()})
    return meta


def main() -> None:
    specs = json.loads(Path("/spec.json").read_text(encoding="utf-8"))
    prepare_shims()
    results = [run(s) for s in specs]
    (OUT / "_runs.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(len(results), "probes,", sum(1 for r in results if r["exit_status"] != 0), "with non-zero exit")


if __name__ == "__main__":
    main()
