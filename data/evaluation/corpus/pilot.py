"""Pilot on the development set of the public OT corpus (P2): outcomes, trait prevalence, repeat stability, reference validity.

    python pilot.py run   --files DIR --out DIR      run the tool five times per file in the evaluated image; Compose reference per file
    python pilot.py score --files DIR --out DIR      write results/pilot_development_summary.md and .json

Development-set results are for pilots and fixtures only; they are not headline evidence.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
RESULTS = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
SEEDS = ["0", "1", "2", "3", "4"]
sys.path.insert(0, str(Q11))


def files_of(root: Path) -> list[Path]:
    fetch = json.loads((root / "_fetch.json").read_text(encoding="utf-8"))
    return [root / r["repo"].replace("/", "__") / r["path"] for r in fetch if r["status"] == "ok"]


def rel(p: Path, root: Path) -> str:
    return p.relative_to(root).as_posix()


def run(files: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    paths = files_of(files)
    jobs = [{"job": f"{hashlib.sha1(rel(p, files).encode()).hexdigest()[:12]}-h{s}", "compose": "/corpus/" + rel(p, files), "hashseed": s} for p in paths for s in SEEDS]
    (out / "jobs.json").write_text(json.dumps(jobs, indent=1), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs.json'}:/jobs.json:ro", "-v", f"{files}:/corpus:ro", "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out}:/out", IMAGE, "python", "/runner.py"]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(result.stdout.strip(), result.stderr.strip()[-300:])

    def reference(p: Path) -> dict:
        r = subprocess.run(["docker", "compose", "--project-name", "p2", "--project-directory", str(p.parent), "-f", str(p), "config", "--format", "json"], capture_output=True, text=True, encoding="utf-8")
        return {"file": rel(p, files), "valid": r.returncode == 0, "error": r.stderr.strip().splitlines()[-1][:200] if r.returncode else ""}

    with ThreadPoolExecutor(max_workers=8) as pool:
        refs = list(pool.map(reference, paths))
    (out / "reference.json").write_text(json.dumps(refs, indent=1), encoding="utf-8")
    print("reference valid:", sum(r["valid"] for r in refs), "of", len(refs))


FEATURES = {
    "extends": lambda s: "extends" in s,
    "env_file": lambda s: "env_file" in s,
    "build": lambda s: "build" in s,
    "profiles": lambda s: "profiles" in s,
}


def features(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    found = {"interpolation": bool(re.search(r"\$\{[^}]*\}|\$[A-Za-z_]", text)), "include": False, "anchors_or_merge": bool(re.search(r"(^|\s)&[A-Za-z]|<<:|(^|\s)\*[A-Za-z]", text)), "x_extension": bool(re.search(r"^x-", text, re.M)), "yaml_error": False, "services": 0}
    try:
        documents = [d for d in yaml.safe_load_all(text) if d is not None]
    except yaml.YAMLError:
        found["yaml_error"] = True
        return found
    found["documents"] = len(documents)
    doc = documents[0] if documents and isinstance(documents[0], dict) else {}
    found["include"] = "include" in doc
    services = doc.get("services") if isinstance(doc.get("services"), dict) else {}
    found["services"] = len(services)
    for name, check in FEATURES.items():
        found[name] = any(isinstance(s, dict) and check(s) for s in services.values())
    return found


def score(files: Path, out: Path, label: str = "development") -> None:
    from harness import content, digest

    paths = files_of(files)
    runs = {r["job"]: r for r in json.loads((out / "_runs.json").read_text(encoding="utf-8"))["runs"]}
    refs = {r["file"]: r for r in json.loads((out / "reference.json").read_text(encoding="utf-8"))}
    selection = json.loads(Path(os.environ.get("SELECTION_RECORD") or (HERE / "selection_record.json")).read_text(encoding="utf-8"))
    per_file, outcome = [], collections.Counter()
    trait_services, actions, scenarios, causes = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    feature_counts = collections.Counter()
    services_total, repeat = 0, collections.Counter()
    seconds = []
    for p in paths:
        name = rel(p, files)
        key = hashlib.sha1(name.encode()).hexdigest()[:12]
        feat = features(p)
        for k, v in feat.items():
            if v is True:
                feature_counts[k] += 1
        run_results = [runs[f"{key}-h{s}"] for s in SEEDS]
        seconds += [r["seconds"] for r in run_results]
        ok_runs = [r for r in run_results if r["exit_status"] == 0 and r["output_exists"]]
        row = {"file": name, "reference_valid": refs[name]["valid"], "features": feat, "runs_ok": len(ok_runs)}
        if len(ok_runs) < len(SEEDS):
            err = next((r["stderr"].strip().splitlines()[-1][:160] for r in run_results if r["exit_status"] != 0 and r["stderr"].strip()), "")
            kind = "failed"
            causes["YAML parse error (file not well-formed)" if re.search(r"line \d+, column \d+", err) else (re.sub(r"[\d'\"].*", "", err)[:70] or err[:70])] += 1
            row["error"] = err
        else:
            docs = [json.loads((out / f"{key}-h{s}.json").read_text(encoding="utf-8")) for s in SEEDS]
            raws = {hashlib.sha256((out / f"{key}-h{s}.json").read_bytes()).hexdigest() for s in SEEDS}
            contents = [{n: content(s) for n, s in d.items()} for d in docs]
            repeat["files"] += 1
            repeat["one raw output"] += len(raws) == 1
            repeat["one risk content"] += len({digest(c) for c in contents}) == 1
            doc = docs[0]
            services = len(doc)
            kind = "analysed with semantic-changing features present" if any(feat.get(k) for k in ("interpolation", "include", "extends", "profiles", "env_file")) else "analysed"
            if services == 0:
                kind = "analysed, no service in output"
            services_total += services
            row["services"] = services
            for s in contents[0].values():
                for t in set(s["traits"]):
                    trait_services[t] += 1
                for t in s["actions"]:
                    actions[t] += 1
                scenarios[s["scenario"]] += 1
            row["declared_services"] = feat.get("services", 0)
        outcome[kind] += 1
        per_file.append({**row, "outcome": kind})
    repo_of = lambda f: f.split("/", 1)[0].replace("__", "/")
    by_repo = collections.defaultdict(collections.Counter)
    for r in per_file:
        by_repo[repo_of(r["file"])][r["outcome"]] += 1
    mismatch = [r["file"] for r in per_file if r["outcome"].startswith("analysed") and r.get("declared_services", 0) != r.get("services", 0)]
    n = len(per_file)
    ref_causes = collections.Counter()
    for r in refs.values():
        if not r["valid"]:
            e = r["error"]
            ref_causes["service without image or build" if "neither an image nor a build" in e else "undefined service or network" if "undefined" in e else "missing required variable" if "required variable" in e else "other schema or syntax error"] += 1
    lines = [
        f"# {'Pilot on the Development Set' if label == 'development' else 'Final Run on the Held-Out Set'} of the Public OT Corpus (P2)", "",
        f"Evaluated image `{IMAGE}`; {n} Compose files from {len(by_repo)} {label} repositories at their pinned revisions (all files, not only the headline sample); five runs per file with `PYTHONHASHSEED` 0--4. " + ("Pilot results inform the design and are not headline evidence." if label == "development" else "Held-out run: scripts, rules, and expected results were frozen before the files were opened."), "",
        "## Outcome per File", "", "| Outcome | Files |", "|---|---|",
        *[f"| {k} | {pct(v, n)} |" for k, v in outcome.most_common()], "",
        f"Pinned Compose reference (`config`, project directory = file folder, empty environment): valid for {pct(sum(r['reference_valid'] for r in per_file), n)} of the files; the tool analysed {pct(sum(1 for r in per_file if r['outcome'].startswith('analysed')), n)}.", "",
        "Failure causes: " + ("; ".join(f"{k} ({v})" for k, v in causes.most_common(8)) or "none") + ".", "",
        "Reference rejections by cause: " + "; ".join(f"{k} ({v})" for k, v in ref_causes.most_common()) + ".", "",
        "## Semantic-Changing and Other Features (files containing them)", "", "| Feature | Files |", "|---|---|",
        *[f"| {k} | {pct(feature_counts[k], n)} |" for k in ("interpolation", "include", "extends", "env_file", "profiles", "build", "anchors_or_merge", "x_extension", "yaml_error")], "",
        f"Services in the output: {services_total}; files whose number of services in the output differs from the number of services declared in the first YAML document: {len(mismatch)}" + (f" (e.g. `{mismatch[0]}`)" if mismatch else "") + ".", "",
        "## Repeat Stability (M1.1a on the corpus)", "", f"Files with five successful runs: {repeat['files']}; one distinct raw output: {pct(repeat['one raw output'], repeat['files'])}; one distinct risk content: {pct(repeat['one risk content'], repeat['files'])}.", "",
        f"Time per run: mean {sum(seconds) / len(seconds):.2f} s, maximum {max(seconds):.2f} s.", "",
        "## Matched Scenario (outcome for an under-specified context, not a risk finding)", "", "| Scenario | Services |", "|---|---|",
        *[f"| {k} | {v} |" for k, v in scenarios.most_common(6)], "",
        "## Trait Prevalence (services with the trait, of the analysed services)", "", "| Trait | Services |", "|---|---|",
        *[f"| `{t}` | {pct(c, services_total)} |" for t, c in trait_services.most_common() if not t.startswith("cap_add_CAP_") or t in ("cap_add_CAP_SYS_PTRACE", "cap_add_CAP_NET_ADMIN", "cap_add_CAP_SYS_ADMIN", "cap_add_CAP_SYS_MODULE", "cap_add_CAP_NET_BIND_SERVICE")], "",
        "## Enabled Attack Actions (services with the technique)", "", "| Technique | Services |", "|---|---|",
        *[f"| `{t}` | {pct(c, services_total)} |" for t, c in actions.most_common()], "",
        "## Repositories", "", f"The largest repository contributes {max(sum(c.values()) for c in by_repo.values())} of {n} files; counts above are per file and service and are therefore dominated by large repositories. Headline analyses cap each repository at ten files.", "", "| Repository | Files | Analysed | Failed |", "|---|---|---|---|",
        *[f"| {r} | {sum(c.values())} | {sum(v for k, v in c.items() if k.startswith('analysed'))} | {c['failed']} |" for r, c in sorted(by_repo.items())], "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"pilot_{label}_results.json").write_text(json.dumps({"files": per_file, "causes": dict(causes), "mismatch": mismatch}, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    (RESULTS / f"pilot_{label}_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:60]))


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--set", choices=["development", "held-out"], default="development")
    a = parser.parse_args()
    {"run": lambda: run(a.files, a.out), "score": lambda: score(a.files, a.out, a.set)}[a.command]()
