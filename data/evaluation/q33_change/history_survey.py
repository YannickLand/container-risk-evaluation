"""History survey for M3.3b: commits that change each Compose file of the selected corpus repositories (metadata only).

    python history_survey.py --out results/history_survey.json

Counts commits per file path (up to 300) at the pinned revision of the selection record. No file content is downloaded and the tool is not run.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import winreg
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORD = HERE.parent / "corpus" / "selection_record.json"


def token() -> str:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
        return winreg.QueryValueEx(key, "GITHUB_TOKEN")[0]


def get(url: str, headers: dict) -> tuple[list, dict]:
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return json.loads(r.read()), dict(r.headers)
        except urllib.error.HTTPError as error:
            if error.code in (403, 429, 502, 503):
                time.sleep(2 ** attempt * 3)
                continue
            raise
    raise RuntimeError(url)


def main(out: Path) -> None:
    headers = {"Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json", "User-Agent": "thesis-history-survey"}
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    rows = []
    for repo, info in sorted(record["repositories"].items()):
        for f in info["compose_files"]:
            commits, page = [], 1
            while page <= 3:
                url = f"https://api.github.com/repos/{repo}/commits?" + urllib.parse.urlencode({"path": f["path"], "sha": info["revision"], "per_page": 100, "page": page})
                try:
                    batch, _h = get(url, headers)
                except urllib.error.HTTPError as error:
                    batch = []
                    rows.append({"repo": repo, "path": f["path"], "error": error.code})
                    break
                commits += [{"sha": c["sha"], "date": c["commit"]["committer"]["date"], "parents": len(c["parents"])} for c in batch]
                if len(batch) < 100:
                    break
                page += 1
            if commits:
                rows.append({"repo": repo, "set": info["set"], "path": f["path"], "headline": f["path"] in info["headline_files"], "commits": len(commits), "non_merge": sum(c["parents"] == 1 for c in commits), "first": commits[-1]["date"], "last": commits[0]["date"], "history": commits})
    out.write_text(json.dumps(rows, indent=1), encoding="utf-8", newline="\n")
    print(len(rows), "files surveyed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
