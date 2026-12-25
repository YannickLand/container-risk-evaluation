"""Runs the analysis tool's trait extraction on every case of the oracle, inside the tool's container.

Usage inside the container (the oracle directory mounted read-only at /oracle):
    python /runner.py > results.json
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ORACLE = Path("/oracle")


def main() -> None:
    cases = json.loads((ORACLE / "expected_traits.json").read_text(encoding="utf-8"))
    results = {}
    for case in cases:
        started = time.monotonic()
        try:
            completed = subprocess.run(
                [sys.executable, "-c", "from factsheet.cli import cli; cli()", "extract-traits", str(ORACLE / case["compose_file"])],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=120,
            )
            exit_status, stdout, stderr = completed.returncode, completed.stdout, completed.stderr
        except subprocess.TimeoutExpired:
            exit_status, stdout, stderr = -1, "", "timeout"
        entry = {"exit_status": exit_status, "stderr": stderr[-600:], "seconds": round(time.monotonic() - started, 2)}
        try:
            document = json.loads(stdout) if stdout.strip() else None
        except json.JSONDecodeError:
            document = None
            entry["stdout_unparsable"] = stdout[:600]
        if isinstance(document, dict):
            entry["traits_by_service"] = {
                service: sorted({t["id"] for t in traits if isinstance(t, dict) and "id" in t})
                for service, traits in document.items()
                if isinstance(traits, list)
            }
        else:
            entry["traits_by_service"] = None
            if document is not None:
                entry["stdout_shape"] = type(document).__name__
        results[case["id"]] = entry
    json.dump(results, sys.stdout, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
