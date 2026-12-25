"""Runs factsheet generation for a list of jobs inside the evaluated tool image.

Mounts: /jobs.json (read-only), /q11 and /oracle (read-only inputs), /out (writable).
Each job: {"job", "compose", "dockerfile"?, "overrides"?, "hashseed"}; paths are absolute inside the container.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path("/out")
EXPORTS = Path("/app/data/tra_model/query_results/15_full_csro")


def run(job: dict) -> dict:
    out_file = OUT / f"{job['job']}.json"
    command = [sys.executable, "-c", "from factsheet.cli import cli; cli()", "generate-factsheet", job["compose"], "-o", str(out_file)]
    if job.get("dockerfile"):
        command += ["--dockerfile", job["dockerfile"]]
    if job.get("overrides"):
        command += ["--overrides", job["overrides"]]
    env = {**os.environ, "PYTHONHASHSEED": str(job["hashseed"]), "PYTHONUTF8": "1"}
    started = time.monotonic()
    try:
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=180, env=env)
        status, stderr = done.returncode, done.stderr[-500:]
    except subprocess.TimeoutExpired:
        status, stderr = -1, "timeout"
    return {"job": job["job"], "exit_status": status, "stderr": stderr, "seconds": round(time.monotonic() - started, 2), "output_exists": out_file.exists()}


def main() -> None:
    jobs = json.loads(Path("/jobs.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run, jobs))
    environment = {
        "python": sys.version,
        "export_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(EXPORTS.glob("*.jsonld"))},
    }
    (OUT / "_runs.json").write_text(json.dumps({"environment": environment, "runs": results}, indent=1), encoding="utf-8")
    print(f"{len(results)} jobs, {sum(1 for r in results if r['exit_status'] != 0)} failed")


if __name__ == "__main__":
    main()
