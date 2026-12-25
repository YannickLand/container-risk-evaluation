"""M2.1b (calculator part) and M2.1d on the exhaustive category-level lattice (Card Q2.1).

    python lattice.py [--snapshot-dir DIR] [--limit N] [--workers 4]

Nine categories with three states each give 19,683 postures (every assumption of a category carries the category's state).
Each posture is paired with every single-assumption change (90 per posture). No tool run; the independent calculator is used unchanged.
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import random
import time
from multiprocessing import Pool
from pathlib import Path

from common import HERE, STATES, snapshot_dir_default, load
from pairs import Context, approximation, new_counters, pairs_of

_CTX = None
CATEGORIES = None


def init(snapshot_dir: str) -> None:
    global _CTX, CATEGORIES
    _CTX = Context(load(Path(snapshot_dir)))
    CATEGORIES = sorted({a.split("-")[0] for a in _CTX.assumptions})


def posture_profile(posture: tuple[str, ...]) -> dict[str, str]:
    by_category = dict(zip(CATEGORIES, posture))
    return {a: by_category[a.split("-")[0]] for a in _CTX.assumptions}


def work(chunk: list[tuple[str, ...]]) -> dict:
    counters, samples = new_counters(), []
    selection, tie_base, margin = collections.Counter(), collections.Counter(), collections.Counter()
    approx = collections.Counter()
    distance = collections.Counter()
    for posture in chunk:
        profile = posture_profile(posture)
        selected, tie, gap = _CTX.match(profile)
        selection[selected] += 1
        tie_base[tie] += 1
        margin[min(gap, 20)] += 1
        a = approximation(_CTX, profile, selected)
        for key in ("likelihood_diff", "likelihood_n", "risk_diff", "risk_n"):
            approx[key] += a[key]
        approx["postures_with_likelihood_diff"] += a["likelihood_diff"] > 0
        approx["postures_with_risk_diff"] += a["risk_diff"] > 0
        distance[a["differing_states"]] += 1
        pairs_of(_CTX, profile, selected, counters, samples, "".join(s[0] for s in posture))
    return {"counters": {k: dict(v) for k, v in counters.items()}, "samples": samples, "selection": dict(selection), "tie_base": dict(tie_base), "margin": dict(margin), "approx": dict(approx), "distance": dict(distance)}


def merge(parts: list[dict]) -> dict:
    total = {"counters": {k: collections.Counter() for k in new_counters()}, "samples": [], "selection": collections.Counter(), "tie_base": collections.Counter(), "margin": collections.Counter(), "approx": collections.Counter(), "distance": collections.Counter()}
    for p in parts:
        for k, v in p["counters"].items():
            total["counters"][k].update(v)
        total["samples"] += p["samples"]
        for k in ("selection", "tie_base", "margin", "approx", "distance"):
            total[k].update(p[k])
    return total


def main(snapshot_dir: Path, limit: int | None, workers: int) -> None:
    init(str(snapshot_dir))
    postures = list(itertools.product(STATES, repeat=len(CATEGORIES)))
    if limit:
        postures = random.Random("q21-v1:lattice").sample(postures, limit)
    chunks = [postures[i:i + 50] for i in range(0, len(postures), 50)]
    started = time.time()
    with Pool(workers, initializer=init, initargs=(str(snapshot_dir),)) as pool:
        parts = pool.map(work, chunks)
    total = merge(parts)
    rng = random.Random("q21-v1:violation-sample")
    rng.shuffle(total["samples"])
    out = {
        "postures": len(postures), "pairs": sum(total["counters"]["pairs"].values()), "seconds": round(time.time() - started),
        "categories": CATEGORIES, "pairs_by": [[*k, v] for k, v in sorted(total["counters"]["pairs"].items())],
        "by_assumption": [[*k, v] for k, v in sorted(total["counters"]["by_assumption"].items())],
        "tie_changed": dict(total["counters"]["tie_changed"]), "switch": [[*k, v] for k, v in sorted(total["counters"]["switch"].items())],
        "violation_size": dict(sorted(total["counters"]["violation_size"].items())),
        "selection": dict(sorted(total["selection"].items())), "tie_base": dict(total["tie_base"]), "margin": dict(sorted(total["margin"].items())),
        "approximation": dict(total["approx"]), "distance": dict(sorted(total["distance"].items())), "violation_sample": total["samples"][:40],
    }
    name = "m21b_lattice_results.json" if not limit else "m21b_lattice_results_limited.json"
    (HERE / "results" / name).write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("postures", "pairs", "seconds", "tie_changed", "violation_size", "approximation")}, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    parser.add_argument("--limit", type=int)
    parser.add_argument("--workers", type=int, default=4)
    a = parser.parse_args()
    main(a.snapshot_dir, a.limit, a.workers)
