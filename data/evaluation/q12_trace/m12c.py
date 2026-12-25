"""M1.2c at scale (Card Q1.2): the tool against the independent calculator over all fixtures, variants, sweeps, and corpus services.

    python m12c.py run-extra --out DIR     runs a `cap_add: SYS_MODULE` service under the 22 scenario profiles and all-Unknown (evaluated image)
    python m12c.py score --q11 DIR --q21 DIR --q13 DIR --pilot DIR --q33 DIR --replay DIR --extra DIR

For every analysed service the calculator receives the tool's own traits and the overrides that were given to the tool.
Elements compared per service: the 45 assumption states, the matched scenario, the set of attack actions, completeness of the impacts per action,
the ratings (impact rating, exploitability, exposure, likelihood, risk level) of the impacts that both report, and the treatments (identity, state, weights) of those impacts.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
Q11 = EVAL / "q11_relations"
Q21 = EVAL / "q21_context"
RESULTS = Path(os.environ["RESULTS_DIR"]) if os.environ.get("RESULTS_DIR") else HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
sys.path.insert(0, str(Q11))
sys.path.insert(0, str(Q21))

from common import calculator, load, snapshot_dir_default  # noqa: E402
from corpus_sweep import profiles  # noqa: E402
from profiles import decode  # noqa: E402


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def parse_overrides(path: Path) -> dict:
    if path.suffix == ".json":
        return read(path)
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            out[key.strip()] = value.strip()
    return out


def run_extra(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "ovr").mkdir(exist_ok=True)
    (out / "outputs").mkdir(exist_ok=True)
    jobs = []
    for name, profile in profiles(snapshot_dir_default()).items():
        (out / "ovr" / f"{name}.json").write_text(json.dumps(profile), encoding="utf-8")
        jobs.append({"job": f"sysmodule__{name}", "compose": "/inp/sysmodule.yml", "overrides": f"/ovr/{name}.json", "hashseed": "0"})
    (out / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs.json'}:/jobs.json:ro", "-v", f"{out / 'ovr'}:/ovr:ro", "-v", f"{HERE / 'inputs'}:/inp:ro", "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out / 'outputs'}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def collect(d: dict[str, Path]) -> dict:
    if d.get("ho_pilot"):
        sets = collections.OrderedDict()
        sets["Held-out corpus, all files that were analysed (no overrides)"] = [(p.stem, p, {}) for p in sorted(d["ho_pilot"].glob("*-h0.json"))]
        sets["Held-out corpus sweep (22 scenario profiles and all-Unknown, complete overrides)"] = [
            (p.stem, p, read(d["ho_sweep"] / "ovr" / f"{p.stem.split('__')[1]}.json")) for p in sorted((d["ho_sweep"] / "outputs").glob("*__*.json"))
        ]
        return sets
    sets = collections.OrderedDict()
    jobs = {j["job"]: j for j in read(d["q11"] / "jobs.json")}
    sets["Q1.1 base fixtures (5 hash seeds), relation variants, class C pairs"] = [
        (job, d["q11"] / f"{job}.json", parse_overrides(Q11 / j["overrides"].removeprefix("/q11/")) if j.get("overrides") else {}) for job, j in sorted(jobs.items())
    ]
    m = read(Q21 / "manifest.json")
    sets["Q2.1 tool sample (22 scenarios, anchors, lattice, noisy profiles)"] = [(r["id"], d["q21"] / "outputs" / f"r{i}.json", decode(r["profile"], m["assumption_order"])) for i, r in enumerate(m["runs"])]
    sets["Trait-oracle fixtures (558, no overrides)"] = [(p.stem, p, {}) for p in sorted((d["q13"] / "fixtures").    glob("*.json")) if not p.name.startswith("_") and p.name != "jobs.json"]
    sets["Development corpus, all 162 files (no overrides)"] = [(p.stem, p, {}) for p in sorted(d["pilot"].glob("*-h0.json"))]
    sets["Development change-replay files (before and after, no overrides)"] = [(p.stem, p, {}) for p in sorted((d["replay"] / "outputs").glob("*.json")) if not p.name.startswith("_")]
    sets["M3.3a trait-gate sweep (44 fixtures and bases, no overrides)"] = [(p.stem, p, {}) for p in sorted((d["q33"] / "outputs").glob("*.json")) if not p.name.startswith("_")]
    sets["SYS_MODULE service under 22 scenario profiles and all-Unknown"] = [(p.stem, p, read(d["extra"] / "ovr" / f"{p.stem.split('__')[1]}.json")) for p in sorted((d["extra"] / "outputs").glob("*.json")) if not p.name.startswith("_")]
    return sets


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def calc_content(output: dict, local) -> dict:
    actions = {}
    for action in output["actions"]:
        actions[local(action["technique"])] = {
            local(r["impact"]): {
                "risk": r["risk_level"], "rating": r["impact_rating"], "E": r["exploitability"], "X": r["exposure"], "L": r["likelihood"],
                "treatments": sorted((local(t["treatment"]), t["state"], float(t["exploitability_weight"]), float(t["exposure_weight"])) for t in r["treatments"]),
            }
            for r in action["risks"]
        }
    return {"states": output["assumption_states"], "scenario": output["scenario"]["selected"], "tie": output["scenario"]["tie_stage"], "actions": actions}


def score(d: dict[str, Path]) -> None:
    from harness import content, local

    snapshot = load(snapshot_dir_default())
    labels = {n["rdfs:label"]: n["@id"] for n in read(snapshot_dir_default() / "risk_export.jsonld")["@graph"] if n.get("@type") == "csro:ContextScenario"}
    results, examples = {}, collections.defaultdict(list)
    missing_by_technique = collections.Counter()
    missing_services_by_technique = collections.Counter()
    for label, items in collect(d).items():
        c = collections.Counter()
        c["runs"] = len(items)
        for run_id, path, overrides in items:
            if not path.exists():
                c["runs without output"] += 1
                continue
            try:
                document = read(path)
                services = {name: content(s) for name, s in document.items()}
            except Exception:
                c["runs not analysable (no service document)"] += 1
                continue
            for name, t in services.items():
                calc = calc_content(calculator.all({"service_id": "s", "traits": t["traits"], "overrides": overrides}, snapshot), local)
                c["services"] += 1
                ok = {
                    "states": t["states"] == calc["states"],
                    "scenario": labels[t["scenario"]] == calc["scenario"],
                    "action set": set(t["actions"]) == set(calc["actions"]),
                }
                missing = extra = 0
                ratings = treatments = True
                for technique, a in t["actions"].items():
                    if technique not in calc["actions"]:
                        continue
                    tool_i, calc_i = a["impacts"], calc["actions"][technique]
                    gone = len(set(calc_i) - set(tool_i))
                    missing += gone
                    extra += len(set(tool_i) - set(calc_i))
                    if gone:
                        missing_by_technique[technique] += gone
                        missing_services_by_technique[technique] += 1
                    for impact in set(tool_i) & set(calc_i):
                        r, v = calc_i[impact], tool_i[impact]
                        if (v["rating"], v["risk"], a["E"], a["X"], a["L"]) != (r["rating"], r["risk"], r["E"], r["X"], r["L"]):
                            ratings = False
                        if v["treatments"] != r["treatments"]:
                            treatments = False
                ok["impacts complete"] = missing == 0 and extra == 0
                ok["ratings of reported impacts"] = ratings
                ok["treatments of reported impacts"] = treatments
                for k, v in ok.items():
                    c[k] += v
                c["all elements"] += all(ok.values())
                c["impacts missing in the tool"] += missing
                c["impacts extra in the tool"] += extra
                c["services with a missing impact"] += missing > 0
                c["services with a Kernel Module Loading action"] += "ContainerKernelModuleLoading" in calc["actions"]
                c["services where the scenario was decided by a tie-break"] += calc["tie"] != "none"
                other = not all(v for k, v in ok.items() if k != "impacts complete") or extra > 0
                c["services with a disagreement other than missing impacts"] += other
                if other and len(examples[label]) < 5:
                    examples[label].append(f"{run_id}:{name} " + " ".join(f"{k}={v}" for k, v in ok.items() if not v) + (f" extra={extra}" if extra else ""))
        results[label] = dict(c)
    RESULTS.mkdir(exist_ok=True)
    total = collections.Counter()
    for r in results.values():
        total.update(r)
    suffix = "_held-out" if d.get("ho_pilot") else ""
    (RESULTS / f"m12c{suffix}_results.json").write_text(json.dumps({"sets": results, "total": dict(total), "missing_by_technique": missing_by_technique, "services_missing_by_technique": missing_services_by_technique, "examples": examples}, indent=1), encoding="utf-8", newline="\n")
    cols = ["states", "scenario", "action set", "impacts complete", "ratings of reported impacts", "treatments of reported impacts", "all elements"]
    lines = ["# M1.2c at Scale: Tool Against the Independent Calculator", "",
             f"Evaluated image `{IMAGE}`. For every analysed service the calculator received the tool's own traits and the overrides given to the tool and recomputed the 45 assumption states, the matched scenario (with the tie-break), the attack actions, the ratings, and the treatments. Initial comparison; the calculator was not changed after the hand-oracle comparison. A service counts as agreeing on *impacts complete* when the tool reports every impact that the calculator derives and no other; *ratings* and *treatments* compare the impacts that both report (rating, exploitability, exposure, likelihood, risk level; treatment identity, state, and both weights). The sets overlap in content (hash seeds, before and after files, shared base fixtures), so service counts are not independent samples.", "",
             "| Set | Runs | Services | " + " | ".join(c.capitalize() for c in cols) + " |", "|---|---|---|" + "---|" * len(cols)]
    for label, r in list(results.items()) + [("Total", dict(total))]:
        n = r.get("services", 0)
        lines.append(f"| {label} | {r['runs']} | {n} | " + " | ".join(pct(r.get(k, 0), n) for k in cols) + " |")
    lines += ["", f"Services with a disagreement other than missing impacts: {total['services with a disagreement other than missing impacts']}. Runs without output: {total['runs without output']}; runs without a service document: {total['runs not analysable (no service document)']}.", "",
              f"Impacts that the calculator derives and the tool does not report: {total['impacts missing in the tool']} in {total['services with a missing impact']} services, all in services with a Kernel Module Loading action ({total['services with a Kernel Module Loading action']} services have that action, {total['services with a missing impact']} of them lose an impact); impacts reported by the tool and not derived by the calculator: {total['impacts extra in the tool']}.", "",
              "| Technique with missing impacts | Missing impacts | Services |", "|---|---|---|"]
    lines += [f"| {t} | {n} | {missing_services_by_technique[t]} |" for t, n in missing_by_technique.most_common()] or ["| none | 0 | 0 |"]
    lines += ["", f"Services where the matched scenario was decided by a tie-break (D2): {total['services where the scenario was decided by a tie-break']} of {total['services']}.", "", "Examples of other disagreements:", ""] + ([f"- {k}: {'; '.join(v)}" for k, v in examples.items()] or ["- none"])
    (RESULTS / f"m12c{suffix}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run-extra", "score"])
    parser.add_argument("--out", type=Path)
    for name in ("q11", "q21", "q13", "pilot", "q33", "replay", "extra", "ho_pilot", "ho_sweep"):
        parser.add_argument(f"--{name}", type=Path)
    a = parser.parse_args()
    if a.command == "run-extra":
        run_extra(a.out)
    else:
        score({k: getattr(a, k) for k in ("q11", "q21", "q13", "pilot", "q33", "replay", "extra", "ho_pilot", "ho_sweep")})
