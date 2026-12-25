"""Timing inside the evaluated image (M3.2a): warm analysis time per file and per service, CLI process times.

Mounts: /corpus (read-only development files), /q11 (fixtures), /list.json (files to time), /out (writable).
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import yaml

OUT = Path("/out")
REPEATS = 5
sys.path.insert(0, "/app")


def warm(files: list[dict]) -> list[dict]:
    from factsheet.factsheet_generator import generate_factsheet

    results = []
    skipped = 0
    for entry in files:
        try:
            compose = yaml.safe_load(Path(entry["path"]).read_text(encoding="utf-8", errors="replace"))
            generate_factsheet(compose)
        except Exception:
            skipped += 1
            continue
        times = []
        for _ in range(REPEATS):
            started = time.perf_counter()
            document = generate_factsheet(compose)
            times.append(time.perf_counter() - started)
        results.append({"id": entry["id"], "services": len(document), "times": times})
    return results, skipped


def timed(command: list[str], repeats: int) -> list[float]:
    out = []
    for _ in range(repeats):
        started = time.perf_counter()
        subprocess.run(command, capture_output=True, text=True, timeout=180)
        out.append(time.perf_counter() - started)
    return out


def main() -> None:
    files = json.loads(Path("/list.json").read_text(encoding="utf-8"))
    cli = [sys.executable, "-c", "from factsheet.cli import cli; cli()"]
    warm_results, skipped = warm(files)
    result = {"repeats": REPEATS, "warm": warm_results, "warm_skipped": skipped, "python_start": timed([sys.executable, "-c", "pass"], 10), "package_import": timed([sys.executable, "-c", "import factsheet.factsheet_generator"], 10), "cli_help": timed(cli + ["--help"], 10),
              "cli_full_f1": timed(cli + ["generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/tmp/f1.json"], 10),
              "cli_full_f1_dockerfile": timed(cli + ["generate-factsheet", "/q11/fixtures/F1/base.yaml", "-o", "/tmp/f1d.json", "--dockerfile", "/q11/fixtures/F1/analyzer.dockerfile"], 10)}
    (OUT / "timing.json").write_text(json.dumps(result), encoding="utf-8")
    print("timed", len(result["warm"]), "files")


if __name__ == "__main__":
    main()
