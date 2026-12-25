"""Change replay (M3.3b, Card Q3.3): runs the evaluated tool on both revisions of the pairs and compares the change with the expected change.

    python run_replay.py run   --files DIR --set development|held-out --out DIR
    python run_replay.py score --files DIR --set development|held-out --out DIR [--review FILE]

Expected change (independent of the tool): the decision-relevant traits of `expected.py` before and after; expected action set from the ontology (a technique applies iff
its required traits are all present among the decision-relevant traits). Classes come from `classify.py`, overridden by the author's review where given.
The held-out set is run only after the author's classification is committed.
"""

from __future__ import annotations

import argparse
import collections
import json
import statistics
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
Q21 = ROOT / "data" / "evaluation" / "q21_context"
RESULTS = HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
sys.path.insert(0, str(Q11))
sys.path.insert(0, str(Q21))

from expected import TRAITS, expected_traits  # noqa: E402


def run(files: Path, only: str, out: Path) -> None:
    pairs = [p for p in json.loads((HERE / "pairs_manifest.json").read_text(encoding="utf-8"))["pairs"] if p["set"] == only]
    jobs = []
    for p in pairs:
        for side in ("before", "after"):
            if (files / only / f"{p['id']}_{side}.yml").exists():
                jobs.append({"job": f"{p['id']}_{side}", "compose": f"/pairs/{only}/{p['id']}_{side}.yml", "hashseed": "0"})
    out.mkdir(parents=True, exist_ok=True)
    (out / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    (out / "outputs").mkdir(exist_ok=True)
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs.json'}:/jobs.json:ro", "-v", f"{files}:/pairs:ro", "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out / 'outputs'}:/out", IMAGE, "python", "/runner.py"]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    print(len(jobs), "jobs;", done.stdout.strip(), done.stderr.strip()[-300:])


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def local(iri: str) -> str:
    return iri.split(":", 1)[1] if ":" in iri else iri


def tool_side(out: Path, runs: dict, job: str):
    r = runs.get(job)
    path = out / "outputs" / f"{job}.json"
    if r is None or r["exit_status"] != 0 or not path.exists():
        return None
    from harness import content

    document = json.loads(path.read_text(encoding="utf-8"))
    return {name: content(s) for name, s in document.items()}, r["seconds"]


def compose_expected(path: Path):
    try:
        documents = [d for d in yaml.safe_load_all(path.read_text(encoding="utf-8", errors="replace")) if d is not None]
    except (yaml.YAMLError, OSError):
        return None
    document = documents[0] if documents and isinstance(documents[0], dict) else {}
    services = document.get("services") if isinstance(document.get("services"), dict) else {}
    top = {k: v for k, v in document.items() if k in ("networks", "volumes")}
    return {name: expected_traits(name, svc or {}, services, top) for name, svc in services.items()}


def score(files: Path, only: str, out: Path, review: Path | None) -> None:
    from common import load, snapshot_dir_default

    snapshot = load(snapshot_dir_default())
    requirements = {local(t): {x for x in req} for t, req in snapshot.techniques.items()}
    classes = {p["id"]: p for p in json.loads((RESULTS / f"classification_{only.replace('-', '')}.json").read_text(encoding="utf-8"))["pairs"]}
    overridden = json.loads(review.read_text(encoding="utf-8")) if review else {}
    overridden = overridden.get("overrides", overridden)
    runs = {r["job"]: r for r in json.loads((out / "outputs" / "_runs.json").read_text(encoding="utf-8"))["runs"]}
    rows = []
    for pid, info in classes.items():
        cls = overridden.get(pid, info["class"])
        before, after = tool_side(out, runs, f"{pid}_before"), tool_side(out, runs, f"{pid}_after")
        row = {"id": pid, "repo": info["repo"], "class": cls, "rule_class": info["class"], "service_level": any(d.startswith("service ") for d in info["details"])}
        if before is None or after is None:
            row.update({"status": "tool failed or no revision", "seconds": None})
            rows.append(row)
            continue
        (tb, sb), (ta, sa) = before, after
        exp_b, exp_a = compose_expected(files / only / f"{pid}_before.yml"), compose_expected(files / only / f"{pid}_after.yml")
        row["seconds"] = round(sb + sa, 2)
        common = sorted(set(tb) & set(ta))
        row["services_added_removed"] = sorted(set(tb) ^ set(ta))
        dr_equal, dr_changed_tool, dr_changed_expected, content_changed = True, False, False, False
        action_equal, action_changed_expected, action_changed_tool = True, False, False
        components = set()
        for name in common:
            b, a = tb[name], ta[name]
            t_dr = {t for t in TRAITS if (t in a["traits"]) != (t in b["traits"])}
            t_dir = {(t, t in a["traits"]) for t in t_dr}
            e_dir = set()
            if exp_b is not None and exp_a is not None and name in exp_b and name in exp_a:
                e_dir = {(t, t in exp_a[name]) for t in TRAITS if (t in exp_a[name]) != (t in exp_b[name])}
                e_actions_b = {t for t, req in requirements.items() if {r.split(":")[-1] for r in req} <= exp_b[name]}
                e_actions_a = {t for t, req in requirements.items() if {r.split(":")[-1] for r in req} <= exp_a[name]}
                action_changed_expected |= e_actions_a != e_actions_b
                t_actions_changed = set(a["actions"]) != set(b["actions"])
                action_changed_tool |= t_actions_changed
                action_equal &= (e_actions_a ^ e_actions_b) == (set(a["actions"]) ^ set(b["actions"])) and (set(a["actions"]) - set(b["actions"])) == (e_actions_a - e_actions_b)
            dr_equal &= t_dir == e_dir
            dr_changed_tool |= bool(t_dir)
            dr_changed_expected |= bool(e_dir)
            if set(a["traits"]) != set(b["traits"]):
                components.add("traits")
            if a["states"] != b["states"]:
                components.add("states")
            if a["scenario"] != b["scenario"]:
                components.add("scenario")
            if a["actions"] != b["actions"]:
                components.add("actions or ratings")
        content_changed = bool(components) or bool(row["services_added_removed"])
        new_ok = True
        for name in set(ta) - set(tb):
            if exp_a is not None and name in exp_a:
                new_ok &= {t for t in TRAITS if t in ta[name]["traits"]} == exp_a[name]
        for name in set(tb) - set(ta):
            if exp_b is not None and name in exp_b:
                new_ok &= {t for t in TRAITS if t in tb[name]["traits"]} == exp_b[name]
        row["added_removed_services_equal"] = new_ok
        deviations = []
        for name in common:
            b, a = tb[name], ta[name]
            t_dir = {(t, t in a["traits"]) for t in TRAITS if (t in a["traits"]) != (t in b["traits"])}
            if exp_b is not None and exp_a is not None and name in exp_b and name in exp_a:
                e_dir = {(t, t in exp_a[name]) for t in TRAITS if (t in exp_a[name]) != (t in exp_b[name])}
                deviations += [{"service": name, "trait": t, "kind": "expected change missing in the tool", "direction": "added" if present else "removed"} for t, present in sorted(e_dir - t_dir)]
                deviations += [{"service": name, "trait": t, "kind": "tool change not expected", "direction": "added" if present else "removed"} for t, present in sorted(t_dir - e_dir)]
        for name in set(ta) - set(tb):
            if exp_a is not None and name in exp_a:
                got = {t for t in TRAITS if t in ta[name]["traits"]}
                deviations += [{"service": name, "trait": t, "kind": "added service: expected trait missing in the tool", "direction": "added"} for t in sorted(exp_a[name] - got)]
                deviations += [{"service": name, "trait": t, "kind": "added service: tool trait not expected", "direction": "added"} for t in sorted(got - exp_a[name])]
        for name in set(tb) - set(ta):
            if exp_b is not None and name in exp_b:
                got = {t for t in TRAITS if t in tb[name]["traits"]}
                deviations += [{"service": name, "trait": t, "kind": "removed service: expected trait missing in the tool", "direction": "removed"} for t in sorted(exp_b[name] - got)]
                deviations += [{"service": name, "trait": t, "kind": "removed service: tool trait not expected", "direction": "removed"} for t in sorted(got - exp_b[name])]
        row["deviations"] = deviations
        row["service_set_equal"] = exp_b is not None and exp_a is not None and set(tb) == set(exp_b) and set(ta) == set(exp_a)
        dr_equal &= new_ok
        row.update({"status": "ok", "dr_equal": dr_equal, "dr_changed_tool": dr_changed_tool, "dr_changed_expected": dr_changed_expected, "action_equal": action_equal, "action_changed_expected": action_changed_expected, "action_changed_tool": action_changed_tool, "content_changed": content_changed, "components": sorted(components), "common_services": len(common)})
        rows.append(row)
    ok = [r for r in rows if r["status"] == "ok"]
    by = collections.defaultdict(list)
    for r in ok:
        by[r["class"]].append(r)
    lines = [f"# M3.3b Results ({only}): Change Replay", "",
             f"Evaluated image `{IMAGE}`; pairs of the frozen manifest (`pairs_manifest.json`), both revisions analysed in one container run per set. Classes from `classify.py`" + (", overridden by the author's review where given" if review else " (no author review applied: pilot)") + f". Pairs {len(rows)}, tool runs without a result: {len(rows) - len(ok)}. Time per pair (two analyses including process starts in the container): " + (f"mean {statistics.mean(r['seconds'] for r in ok):.2f} s, maximum {max(r['seconds'] for r in ok):.2f} s." if ok else "n/a"), "",
             "| Class | Pairs | Decision-relevant trait change equals expected | Action change equals expected | Factsheet changed | Factsheet unchanged |", "|---|---|---|---|---|---|"]
    for cls in ("service-level", "modelled-relevant", "mixed", "modelled-other", "unmodelled-relevant", "irrelevant", "identical", "unresolved"):
        v = by.get(cls, [])
        if v:
            lines.append(f"| {cls} | {len(v)} | {pct(sum(r['dr_equal'] for r in v), len(v))} | {pct(sum(r['action_equal'] for r in v), len(v))} | {pct(sum(r['content_changed'] for r in v), len(v))} | {pct(sum(not r['content_changed'] for r in v), len(v))} |")
    sl = by.get("service-level", [])
    lines += ["", "Service-level pairs (a service added or removed): the decision-relevant trait change includes the traits of the added or removed services compared with the expected traits of those services.", "",
              f"Tool service set equals the services parsed from the file at both revisions (all pairs): {pct(sum(bool(r.get('service_set_equal')) for r in ok), len(ok))}; service-level pairs: {pct(sum(bool(r.get('service_set_equal')) for r in sl), len(sl))}. Service-level pairs with a setting change in a common service as well: {sum(1 for r in sl if r.get('dr_changed_expected') and r['common_services'])}.", ""]
    noop = by.get("identical", []) + by.get("irrelevant", [])
    lines += ["", f"No-operation stability (identical and irrelevant pairs): factsheet unchanged in {pct(sum(not r['content_changed'] for r in noop), len(noop))}; of the identical pairs {pct(sum(not r['content_changed'] for r in by.get('identical', [])), len(by.get('identical', [])))}.", ""]
    changed_noop = [r for r in noop if r["content_changed"]]
    if changed_noop:
        counts = collections.Counter(c for r in changed_noop for c in (r["components"] or ["services added or removed"]))
        lines += ["Components that changed in no-operation pairs: " + ", ".join(f"{k} {v}" for k, v in counts.most_common()) + ".", ""]
    unmod = by.get("unmodelled-relevant", [])
    dev_rows = [r for r in ok if r.get("deviations")]
    trait_counts = collections.Counter()
    pair_sets = collections.defaultdict(set)
    for r in dev_rows:
        for d in r["deviations"]:
            key = (d["trait"], "expected but absent in the tool" if "expected trait missing" in d["kind"] or "change missing" in d["kind"] else "reported by the tool but not expected")
            trait_counts[key] += 1
            pair_sets[key].add(r["id"])
    lines += ["Deviations of the decision-relevant traits from the expected ones, by trait (pairs in which it occurs):", "", "| Trait | Deviation | Pairs | Examples |", "|---|---|---|---|"]
    lines += [f"| `{t}` | {kind} | {len(pair_sets[(t, kind)])} | {', '.join(sorted(pair_sets[(t, kind)])[:4])} |" for (t, kind), _n in trait_counts.most_common()] or ["| none | | | |"]
    lines.append("")
    lines += [f"Unmodelled security-relevant pairs with unchanged output: {pct(sum(not r['content_changed'] for r in unmod), len(unmod))}.", "",
              f"Pairs per repository (max {max(collections.Counter(r['repo'] for r in rows).values())}); repositories: {len({r['repo'] for r in rows})}.", ""]
    RESULTS.mkdir(exist_ok=True)
    tag = only.replace("-", "")
    (RESULTS / f"m33b_{tag}_results.json").write_text(json.dumps(rows, indent=1), encoding="utf-8", newline="\n")
    (RESULTS / f"m33b_{tag}_summary.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--set", dest="only", choices=["development", "held-out"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--review", type=Path)
    a = parser.parse_args()
    run(a.files, a.only, a.out) if a.command == "run" else score(a.files, a.only, a.out, a.review)
