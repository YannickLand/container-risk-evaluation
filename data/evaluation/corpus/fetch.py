"""Fetches corpus Compose files at the pinned revisions of the selection record.

    python fetch.py --set development --out DIR [--headline-only]

Files are stored outside the repository (copies of third-party files are not published); every file is verified against the
git blob hash recorded in the selection record. Raw downloads need no token.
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


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def fetch(job: tuple[str, str, str, str, Path]) -> dict:
    repo, revision, path, blob, out = job
    target = out / repo.replace("/", "__") / path
    url = f"https://raw.githubusercontent.com/{repo}/{revision}/{urllib.parse.quote(path)}"
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-corpus-fetch"}), timeout=60) as response:
                data = response.read()
            break
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503):
                time.sleep(2 ** attempt)
                continue
            return {"repo": repo, "path": path, "status": f"http {error.code}"}
        except OSError:
            time.sleep(2 ** attempt)
    else:
        return {"repo": repo, "path": path, "status": "failed"}
    ok = git_blob_sha(data) == blob
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return {"repo": repo, "path": path, "status": "ok" if ok else "hash mismatch", "bytes": len(data), "blob_sha": blob}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--set", choices=["development", "held-out"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--headline-only", action="store_true")
    args = parser.parse_args()
    record = json.loads((HERE / "selection_record.json").read_text(encoding="utf-8"))
    jobs = []
    for repo, info in sorted(record["repositories"].items()):
        if info["set"] != args.set:
            continue
        wanted = set(info["headline_files"]) if args.headline_only else {f["path"] for f in info["compose_files"]}
        for f in info["compose_files"]:
            if f["path"] in wanted:
                jobs.append((repo, info["revision"], f["path"], f["blob_sha"], args.out))
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch, jobs))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "_fetch.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(args.set, len(results), "files", counts)


if __name__ == "__main__":
    main()
