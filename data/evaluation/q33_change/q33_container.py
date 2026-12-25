"""Runs the tool inside the evaluated image with a replaced data directory (M3.3d).

Mounts: /spec.json (read-only), /datasets (read-only, one data directory per name), /q11 (read-only), /out (writable).
Spec entry: {"name", "dataset", "compose", "overrides"?}.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

OUT = Path("/out")


def main() -> None:
    results = []
    for spec in json.loads(Path("/spec.json").read_text(encoding="utf-8")):
        command = [sys.executable, "-c", "from factsheet.cli import cli; cli()", "generate-factsheet", spec["compose"], "-o", str(OUT / f"{spec['name']}.json"), "--data-dir", f"/datasets/{spec['dataset']}"]
        if spec.get("overrides"):
            command += ["--overrides", spec["overrides"]]
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONHASHSEED": "0"}
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=180, env=env, cwd="/app")
        results.append({"name": spec["name"], "exit_status": done.returncode, "stderr": done.stderr[-400:]})
    (OUT / "_runs.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(len(results), "runs,", sum(r["exit_status"] != 0 for r in results), "failed")


if __name__ == "__main__":
    main()
