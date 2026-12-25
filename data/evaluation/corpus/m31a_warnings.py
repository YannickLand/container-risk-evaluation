"""M3.1a: does the tool emit any warning, and for which files? Reads the run records of a corpus run (stderr of every successful run).

    python m31a_warnings.py --out DIR --files DIR --set held-out

A run counts as warning-free when stderr holds only the line `Factsheet written to ...`. The feature flags come from `pilot.py`.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pilot  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--set", choices=["development", "held-out"], required=True)
    a = parser.parse_args()
    runs = {r["job"]: r for r in json.loads((a.out / "_runs.json").read_text(encoding="utf-8"))["runs"]}
    c = collections.Counter()
    for p in pilot.files_of(a.files):
        name = pilot.rel(p, a.files)
        key = hashlib.sha1(name.encode()).hexdigest()[:12]
        feat = pilot.features(p)
        flagged = any(feat.get(k) for k in ("interpolation", "include", "extends", "profiles", "env_file"))
        for seed in pilot.SEEDS:
            r = runs[f"{key}-h{seed}"]
            if r["exit_status"] != 0:
                continue
            extra = [line for line in r["stderr"].strip().splitlines() if not line.startswith("Factsheet written to")]
            c["successful runs"] += 1
            c["runs with a warning"] += bool(extra)
            if flagged:
                c["successful runs, file with semantic-changing features"] += 1
                c["warnings, file with semantic-changing features"] += bool(extra)
    lines = [f"# M3.1a Warnings ({a.set} set)", "",
             f"Successful runs: {c['successful runs']}; runs with any output on stderr other than the confirmation line: {c['runs with a warning']}. Runs on files with semantic-changing features (interpolation, `include`, `extends`, `profiles`, `env_file`): {c['successful runs, file with semantic-changing features']}, of which with a warning: {c['warnings, file with semantic-changing features']}.", ""]
    ((Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results") / f"m31a_warnings_{a.set}.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
