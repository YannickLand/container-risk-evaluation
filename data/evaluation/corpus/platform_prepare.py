"""Prepares the platform files for the final run without exposing any identifier.

    python platform_prepare.py --source DIR --out DIR

Every Compose file below the source directory is copied to `<out>/files/platform/NNN.yml` (NNN in sorted order of the original path; the mapping is not stored),
together with a file list (`_fetch.json`) and a selection record in the format of the public corpus (one pseudo-repository, every file in the headline sample),
so that the corpus scripts run unchanged with `SELECTION_RECORD` set. Only counts are printed.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    sources = sorted(p for p in a.source.rglob("*") if p.is_file() and p.suffix.lower() in (".yml", ".yaml"))
    files = a.out / "files" / "platform"
    files.mkdir(parents=True, exist_ok=True)
    names = []
    for i, p in enumerate(sources, 1):
        name = f"{i:03d}.yml"
        shutil.copyfile(p, files / name)
        names.append(name)
    (a.out / "files" / "_fetch.json").write_text(json.dumps([{"repo": "platform", "path": n, "status": "ok"} for n in names], indent=1), encoding="utf-8")
    record = {"repositories": {"platform": {"set": "held-out", "headline_files": names, "compose_files": [{"path": n, "blob_sha": ""} for n in names], "revision": ""}}}
    (a.out / "selection_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(len(names), "files prepared")


if __name__ == "__main__":
    main()
