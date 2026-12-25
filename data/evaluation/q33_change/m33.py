"""Q3.3: change responsiveness (Card Q3.3), parts that need no repository history: M3.3a trait-gate sweep and M3.3c change propagation.

    python m33.py sweep-run   --out DIR      generate the factorial fixtures, validate them with the Compose reference, run the tool in the image
    python m33.py sweep-score --out DIR      M3.3a
    python m33.py prop-run    --out DIR      run the class C setting pairs of Card Q1.1 (trait-oracle fixtures)
    python m33.py prop-score  --out DIR --q21 DIR     M3.3c over setting changes, assumption-state changes, and scenario-level inputs

Expected results come from the ontology data (required traits per technique) and the intended presence or absence of each setting, not from the tool.
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q11 = ROOT / "data" / "evaluation" / "q11_relations"
Q21 = ROOT / "data" / "evaluation" / "q21_context"
ORACLE = ROOT / "data" / "evaluation" / "trait_oracle" / "oracle"
RESULTS = HERE / "results"
IMAGE = "thesis-factsheet-example:c4936bd"
sys.path.insert(0, str(Q21))
sys.path.insert(0, str(Q11))

from common import load, snapshot_dir_default  # noqa: E402

# trait: (service settings when present, top-level when present, service settings when absent, top-level when absent)
SETTINGS = {
    "host_cgroup": ({"cgroup": "host"}, {}, {}, {}),
    "privileged_host_volume": ({"volumes": ["/etc:/mnt/fixture"]}, {}, {}, {}),
    "external_network": ({}, {}, {"networks": ["backend"]}, {"networks": {"backend": {"internal": True}}}),
    "cap_add_CAP_NET_ADMIN": ({"cap_add": ["NET_ADMIN"]}, {}, {}, {}),
    "cap_add_CAP_SYS_MODULE": ({"cap_add": ["SYS_MODULE"]}, {}, {}, {}),
    "cap_add_CAP_SYS_ADMIN": ({"cap_add": ["SYS_ADMIN"]}, {}, {}, {}),
    "cap_add_CAP_SYS_PTRACE": ({"cap_add": ["SYS_PTRACE"]}, {}, {}, {}),
    "host_network": ({"network_mode": "host"}, {}, {}, {}),
    "layer2_network": ({"networks": ["lan"]}, {"networks": {"lan": {"driver": "macvlan"}}}, {}, {}),
    "cap_add_CAP_NET_BIND_SERVICE": ({}, {}, {"cap_drop": ["NET_BIND_SERVICE"]}, {}),
    "privileged_port": ({"ports": ["80:80"]}, {}, {}, {}),
    "host_pid": ({"pid": "host"}, {}, {}, {}),
}


def merge(service: dict, extra: dict) -> None:
    for key, value in extra.items():
        if isinstance(value, list) and isinstance(service.get(key), list):
            service[key] = sorted(set(service[key]) | set(value))
        else:
            service[key] = value


def yaml_text(service: dict, top: dict) -> str:
    import yaml

    document = {"services": {"app": {"image": "alpine:3.20", **service}}, **top}
    return yaml.safe_dump(document, sort_keys=False)


def fixtures(snapshot) -> list[dict]:
    out = []
    for technique, required in sorted(snapshot.techniques.items()):
        traits = sorted(required)
        for flags in itertools.product([True, False], repeat=len(traits)):
            service, top = {}, {}
            for trait, present in zip(traits, flags):
                s_on, t_on, s_off, t_off = SETTINGS[trait]
                merge(service, s_on if present else s_off)
                for k, v in (t_on if present else t_off).items():
                    top.setdefault(k, {}).update(v)
            name = technique.split(":")[1] + "_" + "".join("1" if f else "0" for f in flags)
            out.append({"name": name, "technique": technique, "traits": traits, "flags": list(flags), "expected_applies": all(flags), "text": yaml_text(service, top)})
    return out


def sh(command, timeout=600):
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=timeout)


def run_jobs(jobs: list[dict], mounts: list[str], out: Path, extra=None) -> None:
    (out / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    (out / "outputs").mkdir(exist_ok=True)
    command = ["docker", "run", "--rm", "-v", f"{out / 'jobs.json'}:/jobs.json:ro", *mounts, "-v", f"{Q11 / 'container_runner.py'}:/runner.py:ro", "-v", f"{out / 'outputs'}:/out", IMAGE, "python", "/runner.py"]
    done = sh(command, timeout=3000)
    print(done.stdout.strip(), done.stderr.strip()[-300:])


def sweep_run(out: Path) -> None:
    snapshot = load(snapshot_dir_default())
    items = fixtures(snapshot)
    (out / "fixtures").mkdir(parents=True, exist_ok=True)
    validity = {}
    for item in items:
        path = out / "fixtures" / f"{item['name']}.yaml"
        path.write_text(item["text"], encoding="utf-8", newline="\n")
        done = sh(["docker", "compose", "--project-name", "q33", "-f", str(path), "config", "-q"])
        validity[item["name"]] = done.returncode == 0
    (out / "manifest.json").write_text(json.dumps({"fixtures": [{k: v for k, v in i.items() if k != "text"} for i in items], "valid": validity}, indent=1), encoding="utf-8")
    jobs = [{"job": i["name"], "compose": f"/fix/{i['name']}.yaml", "hashseed": "0"} for i in items]
    run_jobs(jobs, ["-v", f"{out / 'fixtures'}:/fix:ro"], out)


def local(iri: str) -> str:
    return iri.split(":", 1)[1] if ":" in iri else iri


def sweep_score(out: Path) -> None:
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for item in manifest["fixtures"]:
        document = json.loads((out / "outputs" / f"{item['name']}.json").read_text(encoding="utf-8"))
        service = document["app"]
        techniques = {local(a["csro:appliesTechnique"]["@id"]) for a in service["PossibleAttackActions"]}
        tool_traits = {t["id"] for t in service["DeploymentTraits"]}
        wanted = local(item["technique"])
        reported = wanted in techniques
        missed_traits = [t for t, f in zip(item["traits"], item["flags"]) if f and t not in tool_traits]
        spurious = [t for t, f in zip(item["traits"], item["flags"]) if not f and t in tool_traits]
        rows.append({**item, "valid": manifest["valid"][item["name"]], "reported": reported, "equal": reported == item["expected_applies"], "missed_traits": missed_traits, "spurious_traits": spurious})
    total = len(rows)
    equal = sum(r["equal"] for r in rows)
    by_technique = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        by_technique[local(r["technique"])][0] += r["equal"]
        by_technique[local(r["technique"])][1] += 1
    deviations = [r for r in rows if not r["equal"]]
    (RESULTS / "m33a_results.json").write_text(json.dumps(rows, indent=1), encoding="utf-8", newline="\n")
    lines = ["# M3.3a Results: Trait-Gate Sweep", "",
             f"Evaluated image `{IMAGE}`. For each of the 15 attack techniques, the full factorial of presence and absence of the Compose settings that produce its required traits (taken from the ontology data) in a one-service fixture: {total} fixtures, of which {sum(r['valid'] for r in rows)} are valid for the Compose reference (Docker Compose 5.7.0). Expected: the action applies if and only if all required traits are present (intended presence by construction of the setting, not the tool's output).", "",
             f"Action set equals the expected one in {equal}/{total} ({100 * equal / total:.1f}%) of the combinations.", "",
             "| Technique | Required traits | Combinations | Equal |", "|---|---|---|---|"]
    for t, (e, n) in sorted(by_technique.items()):
        req = next(", ".join(r["traits"]) for r in rows if local(r["technique"]) == t)
        lines.append(f"| {t} | {req} | {n} | {e}/{n} |")
    lines += ["", "Deviations (with the extraction gap that causes them):", "", "| Fixture | Expected applies | Reported | Required traits missed by the tool | Absent traits reported by the tool |", "|---|---|---|---|---|"]
    lines += [f"| {r['name']} | {r['expected_applies']} | {r['reported']} | {', '.join(r['missed_traits']) or 'none'} | {', '.join(r['spurious_traits']) or 'none'} |" for r in deviations] or ["| none | | | | |"]
    lines.append("")
    (RESULTS / "m33a_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


def prop_run(out: Path) -> None:
    manifest = json.loads((Q11 / "manifest.json").read_text(encoding="utf-8"))
    jobs = []
    for i, pair in enumerate(manifest["sensitivity_pairs"]):
        for side in ("a", "b"):
            jobs.append({"job": f"c{i:02d}{side}", "compose": f"/oracle/{pair[side + '_file']}", "hashseed": "0"})
    run_jobs(jobs, ["-v", f"{ORACLE}:/oracle:ro"], out)


def components(document: dict) -> dict:
    from harness import content

    s = next(iter(document.values()))
    c = content(s)
    actions = {}
    for technique, a in c["actions"].items():
        actions[technique] = {"rating": (a["E"], a["X"], a["L"]), "impacts": {i: (v["rating"], v["risk"]) for i, v in a["impacts"].items()}, "treatments": {i: tuple(sorted((t[0], t[1], t[2], t[3]) for t in v["treatments"])) for i, v in a["impacts"].items()}}
    return {"traits": set(c["traits"]), "states": c["states"], "scenario": c["scenario"], "actions": actions}


def compare(a: dict, b: dict) -> dict:
    changed = set()
    if a["traits"] != b["traits"]:
        changed.add("traits")
    if a["states"] != b["states"]:
        changed.add("assumption states")
    if a["scenario"] != b["scenario"]:
        changed.add("matched scenario")
    if set(a["actions"]) != set(b["actions"]):
        changed.add("attack action set")
    common = set(a["actions"]) & set(b["actions"])
    rating_changed = [t for t in common if a["actions"][t]["rating"] != b["actions"][t]["rating"] or a["actions"][t]["impacts"] != b["actions"][t]["impacts"]]
    treatment_changed = [t for t in common if a["actions"][t]["treatments"] != b["actions"][t]["treatments"]]
    if rating_changed:
        changed.add("ratings")
    if treatment_changed:
        changed.add("treatments")
    identical = [t for t in common if t not in rating_changed and t not in treatment_changed]
    ratings_identical = [t for t in common if t not in rating_changed]
    return {"changed": sorted(changed), "common_actions": len(common), "identical_records": len(identical), "identical_ratings": len(ratings_identical), "scenario_changed": a["scenario"] != b["scenario"]}


def prop_score(out: Path, q21: Path) -> None:
    manifest = json.loads((Q11 / "manifest.json").read_text(encoding="utf-8"))
    groups = collections.OrderedDict((k, []) for k in ("Setting change (class C pairs of the trait oracle)", "Assumption-state change (Q2.1 tool sample pairs)", "Scenario-level input (22 scenario profiles against all-Unknown)"))
    for i, pair in enumerate(manifest["sensitivity_pairs"]):
        a = components(json.loads((out / "outputs" / f"c{i:02d}a.json").read_text(encoding="utf-8")))
        b = components(json.loads((out / "outputs" / f"c{i:02d}b.json").read_text(encoding="utf-8")))
        groups["Setting change (class C pairs of the trait oracle)"].append({"name": pair["setting"], **compare(a, b)})
    q21_manifest = json.loads((Q21 / "manifest.json").read_text(encoding="utf-8"))
    runs = q21_manifest["runs"]
    index = {r["id"]: i for i, r in enumerate(runs)}
    cache = {}

    def comp(run_id):
        if run_id not in cache:
            cache[run_id] = components(json.loads((q21 / "outputs" / f"r{index[run_id]}.json").read_text(encoding="utf-8")))
        return cache[run_id]

    for r in runs:
        if r["kind"] in ("lattice-change", "noisy-change", "anchor-change"):
            groups["Assumption-state change (Q2.1 tool sample pairs)"].append({"name": r["id"], **compare(comp(r["parent"]), comp(r["id"]))})
    reference = comp("sweep:AllUnknown")
    for r in runs:
        if r["kind"] == "sweep":
            groups["Scenario-level input (22 scenario profiles against all-Unknown)"].append({"name": r["id"], **compare(reference, comp(r["id"]))})
    result = {}
    lines = ["# M3.3c Results: Change Propagation", "",
             f"Evaluated image `{IMAGE}`. A change is *global* when the matched scenario changes (all actions are re-rated) and *local* otherwise. *Identical record* means that an action present before and after has the same ratings, risk levels, and treatment lists. Re-derivation is a full re-run of the tool on the changed input.", "",
             "| Change type | Pairs | Scenario changes (global) | Local changes | Local: actions with identical ratings | Local: actions with identical complete record | Components changed (pairs) |", "|---|---|---|---|---|---|---|"]
    for label, rows in groups.items():
        glob = [r for r in rows if r["scenario_changed"]]
        local_rows = [r for r in rows if not r["scenario_changed"]]
        common = sum(r["common_actions"] for r in local_rows)
        comp_counts = collections.Counter(c for r in rows for c in r["changed"])
        lines.append(f"| {label} | {len(rows)} | {len(glob)} | {len(local_rows)} | {sum(r['identical_ratings'] for r in local_rows)}/{common} | {sum(r['identical_records'] for r in local_rows)}/{common} | " + ", ".join(f"{k} {v}" for k, v in comp_counts.most_common()) + " |")
        result[label] = {"pairs": len(rows), "global": len(glob), "components": dict(comp_counts), "local_identical_ratings": sum(r["identical_ratings"] for r in local_rows), "local_identical_records": sum(r["identical_records"] for r in local_rows), "local_common": common}
    lines += ["", "Setting changes (class C pairs) in detail:", "", "| Setting | Components changed | Scenario changed |", "|---|---|---|"]
    lines += [f"| {r['name']} | {', '.join(r['changed']) or 'none'} | {'yes' if r['scenario_changed'] else 'no'} |" for r in groups["Setting change (class C pairs of the trait oracle)"]]
    lines.append("")
    (RESULTS / "m33c_summary.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (RESULTS / "m33c_results.json").write_text(json.dumps(result, indent=1), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["sweep-run", "sweep-score", "prop-run", "prop-score"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--q21", type=Path)
    a = parser.parse_args()
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    {"sweep-run": lambda: sweep_run(out), "sweep-score": lambda: sweep_score(out), "prop-run": lambda: prop_run(out), "prop-score": lambda: prop_score(out, a.q21)}[a.command]()
