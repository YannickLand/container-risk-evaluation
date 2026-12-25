"""M2.1b and M2.1d on noisy scenario variants (calculator part, Card Q2.1).

    python noisy.py [--draws 20] [--workers 4]

Each of the 22 scenario profiles with k = 1 to 10 assumption states flipped (seeded draws). Every noisy profile is a base profile for the
paired-context test (90 single-assumption changes) and for the approximation analysis; recovery of the source scenario is recorded by k.
"""

from __future__ import annotations

import argparse
import collections
import json
import time
from multiprocessing import Pool
from pathlib import Path

from common import HERE, load, snapshot_dir_default
from pairs import Context, approximation, new_counters, pairs_of
from profiles import noisy_profile

_CTX = None


def init(snapshot_dir: str) -> None:
    global _CTX
    _CTX = Context(load(Path(snapshot_dir)))


def work(task: tuple[str, int, list[int]]) -> dict:
    source, k, draws = task
    base = _CTX.snapshot.profiles[source]
    counters, samples = new_counters(), []
    recovered = collections.Counter()
    approx = collections.Counter()
    group = {tuple(sorted(_CTX.vectors[s].items())): s for s in _CTX.scenarios}
    source_signature = tuple(sorted(_CTX.vectors[source].items()))
    for draw in draws:
        profile = noisy_profile(base, _CTX.assumptions, source, k, draw)
        selected, tie, _gap = _CTX.match(profile)
        recovered["draws"] += 1
        recovered["scenario"] += selected == source
        recovered["signature"] += tuple(sorted(_CTX.vectors[selected].items())) == source_signature
        recovered["tie_" + tie] += 1
        a = approximation(_CTX, profile, selected)
        for key in ("likelihood_diff", "likelihood_n", "risk_diff", "risk_n"):
            approx[key] += a[key]
        approx["differing_states"] += a["differing_states"]
        pairs_of(_CTX, profile, selected, counters, samples, f"{source}:{k}:{draw}")
    return {"k": k, "counters": {c: dict(v) for c, v in counters.items()}, "recovered": dict(recovered), "approx": dict(approx), "samples": samples}


def main(snapshot_dir: Path, draws: int, workers: int) -> None:
    init(str(snapshot_dir))
    tasks = [(s, k, list(range(1, draws + 1))) for s in _CTX.scenarios for k in range(1, 11)]
    started = time.time()
    with Pool(workers, initializer=init, initargs=(str(snapshot_dir),)) as pool:
        parts = pool.map(work, tasks)
    by_k = collections.defaultdict(lambda: {"recovered": collections.Counter(), "approx": collections.Counter()})
    pairs = collections.Counter()
    violation_by_k = collections.defaultdict(collections.Counter)
    for p in parts:
        by_k[p["k"]]["recovered"].update(p["recovered"])
        by_k[p["k"]]["approx"].update(p["approx"])
        for key, v in p["counters"]["pairs"].items():
            pairs[key] += v
        for key, v in p["counters"]["pairs"].items():
            violation_by_k[p["k"]][key[2]] += v
    out = {"draws": draws, "base_profiles": len(tasks) * draws, "seconds": round(time.time() - started),
           "by_k": {str(k): {"recovered": dict(v["recovered"]), "approx": dict(v["approx"]), "pair_outcomes": dict(violation_by_k[k])} for k, v in sorted(by_k.items())},
           "pairs": [[*(str(x) for x in key[:2]), key[2], v] for key, v in sorted(pairs.items())]}
    (HERE / "results" / "m21b_noisy_results.json").write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("draws", "base_profiles", "seconds")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--workers", type=int, default=4)
    a = parser.parse_args()
    main(a.snapshot_dir, a.draws, a.workers)
