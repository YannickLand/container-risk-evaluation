"""Local dry run of the wrapper (M3.2c preparation): three change scenarios, five repeats each, plus invalid-input and threshold-equality cases.

    python dry_run.py --out DIR

This is not the hosted demonstration: it runs the same wrapper logic against the local image on the local machine. The hosted run on GitHub Actions
(pull requests, job durations with and without a cached image) is done separately in the public repository.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = "thesis-factsheet-example:c4936bd"

SCENARIOS = [
    ("S1 no relevant change (image tag)", "compose.baseline.yml", "compose.s1.yml", 0),
    ("S2 change introducing pid: host", "compose.baseline.yml", "compose.s2.yml", 1),
    ("S3 change removing pid: host", "compose.s2.yml", "compose.baseline.yml", 0),
]


def analyse(source: Path, target: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "run", "--rm", "--entrypoint", "python", "-v", f"{source.parent}:/work:ro", "-v", f"{target.parent}:/out", IMAGE, "-c", "from factsheet.cli import cli; cli()", "generate-factsheet", f"/work/{source.name}", "-o", f"/out/{target.name}"], capture_output=True, text=True, encoding="utf-8")


def gate(head: Path, base: Path | None, fail_at: str = "Significant") -> subprocess.CompletedProcess:
    command = [sys.executable, str(HERE / "risk_gate.py"), "--fail-at", fail_at, "--head", str(head), "--name", head.stem]
    if base is not None:
        command += ["--base", str(base)]
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8")


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    result = {"scenarios": [], "cases": []}
    for name, base_file, head_file, expected in SCENARIOS:
        runs = []
        for repeat in range(5):
            started = time.perf_counter()
            analyse(HERE / head_file, out / f"head_{repeat}.json")
            analyse(HERE / base_file, out / f"base_{repeat}.json")
            tool_seconds = time.perf_counter() - started
            verdict = gate(out / f"head_{repeat}.json", out / f"base_{repeat}.json")
            runs.append({"exit_status": verdict.returncode, "tool_seconds": round(tool_seconds, 2), "wrapper_seconds": round(time.perf_counter() - started - tool_seconds, 3), "message": verdict.stdout.strip().splitlines()[-1]})
        result["scenarios"].append({"name": name, "expected_exit_status": expected, "runs": runs})
    # invalid input and missing output
    for label, source in (("malformed YAML", "malformed.yml"), ("empty file", "empty.yml")):
        tool = analyse(HERE / source, out / "invalid.json")
        verdict = gate(out / "invalid.json", None)
        result["cases"].append({"case": label, "tool_exit_status": tool.returncode, "output_written": (out / "invalid.json").exists() and (out / "invalid.json").stat().st_size > 0, "wrapper_exit_status": verdict.returncode, "message": verdict.stdout.strip().splitlines()[-1]})
        (out / "invalid.json").unlink(missing_ok=True)
    missing = gate(out / "does_not_exist.json", None)
    result["cases"].append({"case": "missing factsheet file", "tool_exit_status": "", "output_written": False, "wrapper_exit_status": missing.returncode, "message": missing.stdout.strip().splitlines()[-1]})
    # threshold equality: S2 reaches Significant
    analyse(HERE / "compose.s2.yml", out / "eq.json")
    for level in ("Moderate", "Significant", "Major"):
        verdict = gate(out / "eq.json", None, level)
        result["cases"].append({"case": f"threshold {level} on S2 (risk level Significant)", "tool_exit_status": 0, "output_written": True, "wrapper_exit_status": verdict.returncode, "message": verdict.stdout.strip().splitlines()[-1]})
    # pre-existing finding: head equals base (S2 against S2)
    verdict = gate(out / "eq.json", out / "eq.json")
    result["cases"].append({"case": "pre-existing finding (S2 against S2)", "tool_exit_status": 0, "output_written": True, "wrapper_exit_status": verdict.returncode, "message": verdict.stdout.strip().splitlines()[-1]})
    (out / "dry_run.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1)[:3500])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
