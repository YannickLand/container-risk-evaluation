"""Manifest of the seeded tool sample for Q2.1 (written and committed before any tool run).

    python manifest.py [--snapshot-dir DIR]

Runs: the 22 scenario profiles and the all-Unknown profile on the running example F1 (M2.1c), the all-Unknown and the Chapter 5 example profiles each with all 90 single-assumption changes, 300 seeded lattice postures each with 6 seeded single-assumption
changes, and noisy scenario variants (the first 2 of the 20 draws per scenario and k = 1 to 10) each with 3 seeded changes (M2.1b, M2.1d).
Profiles are coded as strings of D, U, S in the assumption order given in the manifest.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from common import HERE, load, snapshot_dir_default
from profiles import decode, encode, lattice_sample, noisy_profile, posture_profile, sampled_changes

POSTURES, POSTURE_CHANGES, NOISY_DRAWS, NOISY_CHANGES = 300, 6, 2, 3


def main(snapshot_dir: Path) -> None:
    snapshot = load(snapshot_dir)
    assumptions = sorted(snapshot.assumptions, key=lambda a: (a.split("-")[0], int(a.split("-")[1])))
    categories = sorted({a.split("-")[0] for a in assumptions})
    scenarios = sorted(snapshot.profiles)
    runs = []

    def add(run_id, kind, profile, parent=None, change=None):
        runs.append({"id": run_id, "kind": kind, "profile": encode(profile, assumptions), "parent": parent, "change": change})

    for s in scenarios:
        add(f"sweep:{s.split(':')[1]}", "sweep", snapshot.profiles[s])
    all_unknown = dict.fromkeys(assumptions, "Unknown")
    example = json.loads((HERE / "inputs" / "example_profile.json").read_text(encoding="utf-8"))["states"]
    add("sweep:AllUnknown", "sweep-ref", all_unknown)
    for anchor_id, anchor in (("anchor:AllUnknown", all_unknown), ("anchor:Chapter5Example", example)):
        add(anchor_id, "anchor-base", anchor)
        for a in assumptions:
            for new in ("Dissatisfied", "Unknown", "Satisfied"):
                if new != anchor[a]:
                    changed = dict(anchor)
                    changed[a] = new
                    add(f"{anchor_id}:{a}:{new[0]}", "anchor-change", changed, anchor_id, [a, new])
    for posture in lattice_sample(categories, POSTURES):
        code = "".join(x[0] for x in posture)
        base = posture_profile(assumptions, categories, posture)
        add(f"lattice:{code}", "lattice-base", base)
        for a, new in sampled_changes(base, assumptions, POSTURE_CHANGES, f"lattice:{code}"):
            changed = dict(base)
            changed[a] = new
            add(f"lattice:{code}:{a}:{new[0]}", "lattice-change", changed, f"lattice:{code}", [a, new])
    for s in scenarios:
        for k in range(1, 11):
            for draw in range(1, NOISY_DRAWS + 1):
                base = noisy_profile(snapshot.profiles[s], assumptions, s, k, draw)
                run_id = f"noisy:{s.split(':')[1]}:{k}:{draw}"
                add(run_id, "noisy-base", base)
                for a, new in sampled_changes(base, assumptions, NOISY_CHANGES, run_id):
                    changed = dict(base)
                    changed[a] = new
                    add(f"{run_id}:{a}:{new[0]}", "noisy-change", changed, run_id, [a, new])
    body = {"seed_prefix": "q21-v1", "assumption_order": assumptions, "categories": categories, "scenarios": scenarios,
            "parameters": {"lattice_postures": POSTURES, "changes_per_posture": POSTURE_CHANGES, "noisy_draws_in_tool_sample": NOISY_DRAWS, "changes_per_noisy_base": NOISY_CHANGES, "noisy_draws_calculator": 20},
            "runs": runs}
    text = json.dumps(body, indent=0, sort_keys=True)
    body["runs_sha256"] = hashlib.sha256(json.dumps(runs, sort_keys=True).encode()).hexdigest()
    (HERE / "manifest.json").write_text(json.dumps(body, indent=0, sort_keys=True), encoding="utf-8", newline="\n")
    kinds = {}
    for r in runs:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(len(runs), "runs", kinds, body["runs_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    main(parser.parse_args().snapshot_dir)
