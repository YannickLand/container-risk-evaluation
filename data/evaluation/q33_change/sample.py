"""Selection of commit pairs for the change replay (M3.3b, Card Q3.3). The selection procedure is fixed here and frozen with the manifest.

    python sample.py --survey results/history_survey.json --out pairs_manifest.json

Procedure (fixed in advance):
  - Population: the Compose files of the repositories of the public OT corpus selection (`corpus/selection_record.json`, search date 2026-12-18, pinned revisions), both sets.
  - Pair: two consecutive non-merge commits that change the same Compose file on the history of the pinned revision (the file at the older and at the newer commit).
  - Cap: at most 15 pairs per repository, drawn by a seeded shuffle over all pairs of the repository (seed `q33-v1:<repository>`).
  - Headline: held-out repositories; development repositories are used to write the rules and as a pilot.
The history survey comes from `history_survey.py` (commit metadata only); no file content has been fetched and the tool has not been run.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

CAP = 15
SEED = "q33-v1"


def main(survey: Path, out: Path) -> None:
    rows = [r for r in json.loads(survey.read_text(encoding="utf-8")) if "history" in r]
    per_repo: dict[str, list[dict]] = {}
    for r in rows:
        commits = [c for c in r["history"] if c["parents"] == 1]  # newest first
        for newer, older in zip(commits, commits[1:]):
            per_repo.setdefault(r["repo"], []).append({"repo": r["repo"], "set": r["set"], "path": r["path"], "before": older["sha"], "after": newer["sha"], "after_date": newer["date"]})
    pairs, population = [], {}
    for repo, items in sorted(per_repo.items()):
        items.sort(key=lambda p: (p["path"], p["after"]))
        chosen = items if len(items) <= CAP else random.Random(f"{SEED}:{repo}").sample(items, CAP)
        population[repo] = {"available": len(items), "selected": len(chosen), "set": items[0]["set"]}
        pairs += sorted(chosen, key=lambda p: (p["path"], p["after_date"]))
    for i, p in enumerate(pairs):
        p["id"] = f"P{i:04d}"
    summary = {s: {"repositories": sum(v["set"] == s for v in population.values()), "available_pairs": sum(v["available"] for v in population.values() if v["set"] == s), "selected_pairs": sum(v["selected"] for v in population.values() if v["set"] == s)} for s in ("development", "held-out")}
    out.write_text(json.dumps({"seed": SEED, "cap_per_repository": CAP, "search_date": "2026-12-18", "pairs": pairs, "population": population, "summary": summary}, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    main(a.survey, a.out)
