"""Runs the representation commands of the evaluated tool inside its image (M2.3a).

Mounts: /spec.json (read-only), /q11 and /example (read-only inputs), /out (writable).
Spec entry: {"name", "args": [...], "stdout"?: "file name in /out"}; the command is `python -c "from factsheet.cli import cli; cli()" <args>`.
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
        command = [sys.executable, "-c", "from factsheet.cli import cli; cli()", *spec["args"]]
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONHASHSEED": "0"}
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=180, env=env)
        if spec.get("stdout"):
            (OUT / spec["stdout"]).write_text(done.stdout, encoding="utf-8")
        results.append({"name": spec["name"], "exit_status": done.returncode, "stderr": done.stderr[-400:], "stdout_bytes": len(done.stdout)})
    (OUT / "_runs.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(len(results), "commands,", sum(r["exit_status"] != 0 for r in results), "failed")


if __name__ == "__main__":
    main()
