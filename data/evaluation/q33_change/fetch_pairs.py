"""Fetches the two revisions of every pair of `pairs_manifest.json` (raw files at the commit hashes) into a directory outside the repository.

    python fetch_pairs.py --manifest pairs_manifest.json --out DIR [--set development|held-out]

Third-party file contents are not stored in the repository; the sha256 of every fetched revision is written to `results/pair_hashes.json`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fetch(job: tuple[str, str, str, Path]) -> dict:
    repo, sha, path, target = job
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{urllib.parse.quote(path)}"
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-pair-fetch"}), timeout=60) as r:
                data = r.read()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return {"file": target.name, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "status": "ok"}
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503):
                time.sleep(2 ** attempt)
                continue
            return {"file": target.name, "status": f"http {error.code}"}
        except OSError:
            time.sleep(2 ** attempt)
    return {"file": target.name, "status": "failed"}


def main(manifest: Path, out: Path, only: str | None) -> None:
    pairs = [p for p in json.loads(manifest.read_text(encoding="utf-8"))["pairs"] if only in (None, p["set"])]
    jobs = []
    for p in pairs:
        for side in ("before", "after"):
            jobs.append((p["repo"], p[side], p["path"], out / p["set"] / f"{p['id']}_{side}.yml"))
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch, jobs))
    path = HERE / "results" / "pair_hashes.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    old.update({r["file"]: {k: v for k, v in r.items() if k != "file"} for r in results})
    path.write_text(json.dumps(old, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(len(results), "revisions", {s: sum(r["status"] == s for r in results) for s in {r["status"] for r in results}})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--set", choices=["development", "held-out"])
    a = parser.parse_args()
    main(a.manifest, a.out, a.set)
