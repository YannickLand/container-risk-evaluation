"""M2.1e (pilot): context effect at scale on the development headline files (Card Q2.1).

    python corpus_sweep.py run   --files DIR --out DIR
    python corpus_sweep.py score --files DIR --out DIR

Every headline file of the development set is analysed in the evaluated image under each of the 22 scenario profiles and the all-Unknown
profile (supplied as complete override files). Per attack action (service, technique, consequence): the number of distinct risk levels across
the 22 profiles and the share of profiles whose level differs from the all-Unknown run (the stand-in for a context-free label).
Ratings of corpus services are not risk findings. Development pilot; the final run adds the held-out and platform files.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from common import HERE, RANK, load, snapshot_dir_default

ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
CORPUS = ROOT / "data" / "evaluation" / "corpus"
IMAGE = "thesis-factsheet-example:c4936bd"
sys.path.insert(0, str(Q11))


RESULTS_DIR = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"
LABEL = "pilot"


def headline_files(files: Path) -> list[tuple[str, str]]:
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (CORPUS / "selection_record.json")).read_text(encoding="utf-8"))
    fetched = {(r["repo"], r["path"]) for r in json.loads((files / "_fetch.json").read_text(encoding="utf-8")) if r["status"] == "ok"}
    return sorted((repo, p) for repo, info in record["repositories"].items() if info["set"] == SET for p in info["headline_files"] if (repo, p) in fetched)


def key_of(repo: str, path: str) -> str:
    return hashlib.sha1((repo.replace("/", "__") + "/" + path).encode()).hexdigest()[:12]


def profiles(snapshot_dir: Path) -> dict[str, dict[str, str]]:
    snapshot = load(snapshot_dir)
    result = {s.split(":")[1]: dict(p) for s, p in snapshot.profiles.items()}
    result["AllUnknown"] = dict.fromkeys(snapshot.assumptions, "Unknown")
    return result


def run(files: Path, out: Path, snapshot_dir: Path) -> None:
    (out / "ovr").mkdir(parents=True, exist_ok=True)
    (out / "outputs").mkdir(exist_ok=True)
    profile_set = profiles(snapshot_dir)
    for name, p in profile_set.items():
        (out / "ovr" / f"{name}.json").write_text(json.dumps(p), encoding="utf-8")
    jobs = [{"job": f"{key_of(repo, path)}__{name}", "compose": "/corpus/" + repo.replace("/", "__") + "/" + path, "overrides": f"/ovr/{name}.json", "hashseed": "0"} for repo, path in headline_files(files) for name in profile_set]
    (out / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs.json'}:/jobs.json:ro", "-v", f"{out / 'ovr'}:/ovr:ro", "-v", f"{files}:/corpus:ro", "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out / 'outputs'}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(len(jobs), "jobs;", done.stdout.strip(), done.stderr.strip()[-300:])


def retry(files: Path, out: Path) -> None:
    runs = json.loads((out / "outputs" / "_runs.json").read_text(encoding="utf-8"))
    failed = {r["job"] for r in runs["runs"] if r["exit_status"] != 0 or not r["output_exists"]}
    jobs = [j for j in json.loads((out / "jobs.json").read_text(encoding="utf-8")) if j["job"] in failed]
    if not jobs:
        print("nothing to retry")
        return
    (out / "jobs_retry.json").write_text(json.dumps(jobs), encoding="utf-8")
    (out / "outputs_retry").mkdir(exist_ok=True)
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs_retry.json'}:/jobs.json:ro", "-v", f"{out / 'ovr'}:/ovr:ro", "-v", f"{files}:/corpus:ro", "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out / 'outputs_retry'}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(len(jobs), "retried;", done.stdout.strip())
    again = {r["job"]: r for r in json.loads((out / "outputs_retry" / "_runs.json").read_text(encoding="utf-8"))["runs"]}
    for job, r in again.items():
        if r["exit_status"] == 0 and r["output_exists"]:
            (out / "outputs" / f"{job}.json").write_bytes((out / "outputs_retry" / f"{job}.json").read_bytes())
    runs["runs"] = [again[r["job"]] if r["job"] in again and again[r["job"]]["exit_status"] == 0 else r for r in runs["runs"]]
    runs["retried"] = sorted(again)
    (out / "outputs" / "_runs.json").write_text(json.dumps(runs, indent=1), encoding="utf-8")


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def score(files: Path, out: Path, snapshot_dir: Path) -> None:
    from harness import content

    snapshot = load(snapshot_dir)
    risk_graph = json.loads((snapshot_dir / "risk_export.jsonld").read_text(encoding="utf-8"))["@graph"]
    label_to_id = {n["rdfs:label"]: n["@id"] for n in risk_graph if n.get("@type") == "csro:ContextScenario"}
    names = sorted(profiles(snapshot_dir))
    scenarios = [n for n in names if n != "AllUnknown"]
    runs = {r["job"]: r for r in json.loads((out / "outputs" / "_runs.json").read_text(encoding="utf-8"))["runs"]}
    actions = collections.defaultdict(dict)  # (file, service, technique, consequence) -> profile -> (risk rank, likelihood rank)
    failed = 0
    services = collections.Counter()
    selected_self = collections.Counter()
    for repo, path in headline_files(files):
        for name in names:
            job = f"{key_of(repo, path)}__{name}"
            target = out / "outputs" / f"{job}.json"
            if runs[job]["exit_status"] != 0 or not target.exists():
                failed += 1
                continue
            document = json.loads(target.read_text(encoding="utf-8"))
            for service, s in document.items():
                c = content(s)
                if name != "AllUnknown":
                    selected_self["runs"] += 1
                    selected_self["self"] += label_to_id[c["scenario"]] == f"csro:{name}"
                suffix = "_" + label_to_id[c["scenario"]].split(":")[1]
                for technique, a in c["actions"].items():
                    for impact, v in a["impacts"].items():
                        consequence = impact[: -len(suffix)] if impact.endswith(suffix) else impact
                        actions[repo, path, service, technique, consequence][name] = (RANK["risk"][v["risk"]], RANK["likelihood"][a["L"]])
                services[name] += 1
    per_technique = collections.defaultdict(lambda: {"actions": 0, "distinct_sum": 0, "differs_sum": 0.0, "varying": 0})
    total = {"actions": 0, "varying": 0, "distinct_sum": 0, "differs_sum": 0.0, "complete": 0}
    distinct_hist = collections.Counter()
    for (repo, path, service, technique, consequence), by_profile in actions.items():
        if "AllUnknown" not in by_profile or any(n not in by_profile for n in scenarios):
            continue
        levels = [by_profile[n][0] for n in scenarios]
        distinct = len(set(levels))
        differs = sum(level != by_profile["AllUnknown"][0] for level in levels) / len(levels)
        for bucket in (per_technique[technique], total):
            bucket["actions"] += 1
            bucket["distinct_sum"] += distinct
            bucket["differs_sum"] += differs
            bucket["varying"] += distinct > 1
        distinct_hist[distinct] += 1
    lines = ["# M2.1e Results (" + ("Development Pilot" if SET == "development" else "Held-Out Final Run") + "): Context Effect on Corpus Services", "",
             f"Evaluated image `{IMAGE}`. {len(headline_files(files))} headline files of the {SET} set, each analysed under the 22 scenario profiles and the all-Unknown profile as complete overrides ({failed} failed runs). An *action* is a service, a technique, and a consequence of the technique; its risk level is compared across the 22 profiles and with the all-Unknown run. Ratings of corpus services are not risk findings and the result does not show that context-aware levels are more correct. Development pilot, not headline evidence.", "",
             f"Complete profiles select their own scenario in {pct(selected_self['self'], selected_self['runs'])} of the service runs.", "",
             "| Scope | Actions | Mean distinct risk levels across 22 profiles | Share of actions with more than one level | Mean share of profiles differing from all-Unknown |", "|---|---|---|---|---|"]
    row = lambda label, b: f"| {label} | {b['actions']} | {b['distinct_sum'] / b['actions']:.2f} | {pct(b['varying'], b['actions'])} | {100 * b['differs_sum'] / b['actions']:.1f}% |" if b["actions"] else f"| {label} | 0 | | | |"
    lines.append(row("All actions", total))
    for technique, b in sorted(per_technique.items()):
        lines.append(row(technique, b))
    lines += ["", "Distinct risk levels across the 22 profiles per action: " + ", ".join(f"{k}: {v}" for k, v in sorted(distinct_hist.items())) + ".", ""]
    (RESULTS_DIR / f"m21e_{LABEL}_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    (RESULTS_DIR / f"m21e_{LABEL}_results.json").write_text(json.dumps({"failed": failed, "total": total, "per_technique": per_technique, "distinct_hist": dict(distinct_hist), "self_selection": dict(selected_self)}, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "retry", "score"])
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--snapshot-dir", type=Path, default=snapshot_dir_default())
    parser.add_argument("--set", choices=["development", "held-out"], default="development")
    a = parser.parse_args()
    SET = a.set
    LABEL = "pilot" if SET == "development" else "held-out"
    {"run": lambda: run(a.files, a.out, a.snapshot_dir), "retry": lambda: retry(a.files, a.out), "score": lambda: score(a.files, a.out, a.snapshot_dir)}[a.command]()
