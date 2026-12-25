"""Builds the Q1.1 stability fixtures and checks every pair against the pinned Compose reference.

    python build.py generate        writes fixtures/ and manifest.json (deterministic)
    python build.py gate            runs `docker compose config` on every file; writes reference_gate.json
    python build.py report          writes RELATIONS.md from the manifest and the gate results
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import random
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORACLE = ROOT / "data" / "evaluation" / "trait_oracle" / "oracle"
F1_SOURCE = ROOT / "data" / "phase_iii_example"
SEED = "q11-v1"
COMPOSITIONS = 200
SINGLES_PER_RELATION = 3
PROJECT = "q11"

BASES = {}


def base(name):
    def register(fn):
        BASES[name] = fn
        return fn

    return register


@base("F1")
def f1():
    return {
        "version": "3.8",
        "services": {
            "analyzer": {
                "image": "analyzer:latest",
                "user": "1001:1001",
                "ports": ["3000:3000"],
                "pid": "host",
                "cgroup": "host",
                "cap_drop": ["ALL"],
                "cap_add": ["SYS_PTRACE"],
                "networks": ["reverse-proxy"],
                "volumes": ["/var:/host-var"],
            }
        },
        "networks": {"reverse-proxy": {"external": True}},
    }


@base("F2")
def f2():
    return {
        "services": {
            "app": {
                "image": "alpine:3.20",
                "user": "10001:10001",
                "read_only": True,
                "cap_drop": ["ALL"],
                "security_opt": ["no-new-privileges:true"],
                "networks": ["backend"],
                "expose": ["8080"],
                "tmpfs": ["/tmp"],
                "volumes": ["data:/data"],
            }
        },
        "networks": {"backend": {"internal": True}},
        "volumes": {"data": {}},
    }


@base("F3")
def f3():
    return {
        "services": {
            "tool": {
                "image": "alpine:3.20",
                "privileged": True,
                "pid": "host",
                "network_mode": "host",
                "cgroup": "host",
                "ipc": "host",
                "uts": "host",
                "cap_add": ["SYS_ADMIN", "SYS_PTRACE", "NET_ADMIN", "SYS_MODULE", "NET_BIND_SERVICE"],
                "devices": ["/dev/sda:/dev/xvda"],
                "volumes": ["/:/host", "/var/run/docker.sock:/var/run/docker.sock", "/etc:/host_etc:ro"],
                "sysctls": {"net.core.somaxconn": "1024"},
            }
        }
    }


@base("F4")
def f4():
    return {
        "services": {
            "web": {
                "image": "nginx:1.27-alpine",
                "ports": ["80:80", "127.0.0.1:8443:443/tcp"],
                "networks": ["front", "back"],
                "cap_drop": ["ALL"],
                "cap_add": ["NET_BIND_SERVICE"],
                "read_only": True,
            },
            "api": {
                "image": "alpine:3.20",
                "user": "1000:1000",
                "networks": {"back": {"aliases": ["api"]}, "ext": None},
                "expose": ["8000"],
            },
            "db": {
                "image": "alpine:3.20",
                "user": "999:999",
                "networks": ["back"],
                "volumes": ["db:/var/lib/data", "/srv/backup:/backup:ro", "./conf:/conf"],
                "cap_drop": ["ALL"],
            },
            "edge": {
                "image": "alpine:3.20",
                "networks": ["lan"],
                "cap_add": ["NET_ADMIN", "NET_RAW"],
                "cap_drop": ["ALL"],
            },
        },
        "networks": {
            "front": {},
            "back": {"internal": True},
            "lan": {"driver": "macvlan", "driver_opts": {"parent": "eth0"}},
            "ext": {"external": True, "name": "shared-net"},
        },
        "volumes": {"db": {}},
    }


@base("F5")
def f5():
    return {
        "services": {
            "app": {
                "image": "alpine:3.20",
                "user": "1000:1000",
                "ports": [
                    {"target": 80, "published": "8080", "protocol": "tcp", "mode": "ingress"},
                    {"target": 53, "published": "5353", "host_ip": "127.0.0.1", "protocol": "udp"},
                ],
                "volumes": [
                    {"type": "bind", "source": "/srv/data", "target": "/data", "read_only": True},
                    {"type": "bind", "source": "/var/log/app", "target": "/logs"},
                    {"type": "bind", "source": "./conf", "target": "/conf", "read_only": True},
                    {"type": "volume", "source": "cache", "target": "/cache"},
                    {"type": "tmpfs", "target": "/run"},
                ],
                "networks": {"front": None, "back": None},
                "cap_add": ["SYS_PTRACE"],
                "cap_drop": ["ALL"],
            },
            "worker": {
                "image": "alpine:3.20",
                "networks": {"back": {"aliases": ["worker"]}},
                "volumes": [{"type": "volume", "source": "cache", "target": "/cache"}],
                "read_only": True,
            },
        },
        "networks": {"front": {}, "back": {"internal": True}},
        "volumes": {"cache": {}},
    }


PENDING = {}

F6_SOURCE = HERE / "sources" / "F6_compose.yml"


@base("F6")
def f6():
    import yaml

    return yaml.safe_load(F6_SOURCE.read_text(encoding="utf-8"))


SENSITIVITY = [
    ("privileged", "privileged-false", "privileged-true"),
    ("pid: host", "image-bare", "pid-host"),
    ("cgroup: host", "image-bare", "cgroup-host"),
    ("network_mode: host", "image-bare", "network-mode-host"),
    ("cap_add SYS_PTRACE", "image-bare", "cap-add-sys-ptrace-bare"),
    ("cap_add NET_ADMIN", "image-bare", "cap-add-net-admin-bare"),
    ("cap_add SYS_ADMIN", "image-bare", "cap-add-sys-admin-bare"),
    ("cap_add SYS_MODULE", "image-bare", "cap-add-sys-module-bare"),
    ("cap_drop of default capabilities (CHOWN, NET_RAW)", "image-bare", "cap-drop-default-subset"),
    ("cap_drop ALL", "image-bare", "cap-drop-all-upper"),
    ("read_only", "read-only-false", "read-only-true"),
    ("user", "user-root-id", "user-uid"),
    ("absolute bind volume", "image-bare", "volume-bind-absolute"),
    ("published port at 1024 versus 1023", "ports-short-threshold-1024", "ports-short-threshold-1023"),
    ("network internal", "networks-internal-false", "networks-internal-true"),
]


def render(doc: dict, style: lib.Style, rng: random.Random | None = None) -> str:
    return lib.emit(doc, style, rng)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def applicable(doc: dict) -> dict[str, bool]:
    out = {}
    for rel, (fn, _) in lib.MODEL_RELATIONS.items():
        out[rel] = any(fn(doc, random.Random(f"{SEED}:applicable:{rel}:{k}")) is not None for k in range(10))
    out["A4r"] = lib.a4_relative(doc, random.Random(0)) is not None
    out["A8"] = True
    return out


def generate() -> None:
    out_dir = HERE / "fixtures"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    entries = []
    applicability = {}
    for name, factory in BASES.items():
        doc = factory()
        default = lib.Style()
        base_text = render(doc, default)
        write(out_dir / name / "base.yaml", base_text)
        if name == "F1":
            for source, target in (("analyzer.dockerfile", "analyzer.dockerfile"), ("assumptions.conf", "assumptions.conf")):
                shutil.copyfile(F1_SOURCE / source, out_dir / name / target)
        applicability[name] = applicable(doc)
        extra = {"dockerfile": f"fixtures/{name}/analyzer.dockerfile", "overrides": f"fixtures/{name}/assumptions.conf"} if name == "F1" else {}
        entries.append({"id": f"{name}-base", "base": name, "kind": "base", "relations": [], "file": f"fixtures/{name}/base.yaml", **extra})

        singles = [r for r in list(lib.MODEL_RELATIONS) + ["A4r", "A8"] if applicability[name][r]]
        for rel in singles:
            seen = {base_text}
            distinct = 0
            for s in range(SINGLES_PER_RELATION):
                rng = random.Random(f"{SEED}:{name}:{rel}:{s}")
                if rel == "A8":
                    variant, style = doc, lib.random_style(rng)
                else:
                    fn = lib.a4_relative if rel == "A4r" else lib.MODEL_RELATIONS[rel][0]
                    variant, style = fn(doc, rng), lib.Style()
                    if variant is None:
                        continue
                text = render(variant, style, rng)
                if text in seen:
                    continue
                seen.add(text)
                write(out_dir / name / "single" / f"{rel}-{distinct}.yaml", text)
                entries.append({"id": f"{name}-single-{rel}-{distinct}", "base": name, "kind": "single", "relations": [rel], "seed": s, "file": f"fixtures/{name}/single/{rel}-{distinct}.yaml", **extra})
                distinct += 1

        model_rels = [r for r in lib.MODEL_RELATIONS if applicability[name][r]]
        for i in range(COMPOSITIONS):
            rng = random.Random(f"{SEED}:{name}:composed:{i}")
            for _attempt in range(20):
                chosen = rng.sample(model_rels, rng.randint(1, min(4, len(model_rels))))
                chosen.sort(key=lambda r: (r == "A7", rng.random()))
                variant, applied = doc, []
                for rel in chosen:
                    result = lib.MODEL_RELATIONS[rel][0](variant, rng)
                    if result is not None:
                        variant, applied = result, applied + [rel]
                style = lib.random_style(rng) if rng.random() < 0.7 else lib.Style()
                if style != default:
                    applied = applied + ["A8"]
                text = render(variant, style, rng)
                if applied and text != base_text:
                    break
            write(out_dir / name / "composed" / f"c{i:03d}.yaml", text)
            entries.append({"id": f"{name}-composed-{i:03d}", "base": name, "kind": "composed", "relations": applied, "file": f"fixtures/{name}/composed/c{i:03d}.yaml", **extra})

    sens = []
    oracle = {c["id"]: c for c in json.loads((ORACLE / "expected_traits.json").read_text(encoding="utf-8"))}
    for setting, a, b in SENSITIVITY:
        for ident in (a, b):
            assert ident in oracle, ident
        ea, eb = set(oracle[a]["expected_traits"]), set(oracle[b]["expected_traits"])
        sens.append(
            {
                "setting": setting,
                "a": a,
                "b": b,
                "a_file": oracle[a]["compose_file"],
                "b_file": oracle[b]["compose_file"],
                "predicted_added_traits": sorted(eb - ea),
                "predicted_removed_traits": sorted(ea - eb),
            }
        )
    manifest = {
        "seed": SEED,
        "compositions_per_base": COMPOSITIONS,
        "singles_per_relation": SINGLES_PER_RELATION,
        "applicability": applicability,
        "entries": entries,
        "sensitivity_pairs": sens,
        "pending_bases": PENDING,
        "deferred_relations": lib.DEFERRED,
        "file_sha256": {e["file"]: sha(HERE / e["file"]) for e in entries},
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(collections.Counter(e["kind"] for e in entries), len(entries))


# ---------------------------------------------------------------------------------------------
# Reference gate
# ---------------------------------------------------------------------------------------------


def compose_config(path: Path, project_dir: Path | None = None) -> dict:
    result = subprocess.run(
        ["docker", "compose", "--project-name", PROJECT, "--project-directory", str(project_dir or path.parent), "-f", str(path), "config", "--format", "json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        return {"valid": False, "error": result.stderr.strip()[-300:]}
    return {"valid": True, "config": json.loads(result.stdout), "warnings": result.stderr.strip()[-200:]}


def canonical(config: dict, caps: bool, bind: bool = False) -> str:
    cfg = {k: v for k, v in config.items() if not k.startswith("x-")}
    services = {}
    for name, service in cfg.get("services", {}).items():
        s = {k: v for k, v in service.items() if k not in lib.B1_KEYS}
        for key in lib.INTERCHANGEABLE:
            if isinstance(s.get(key), list):
                items = s[key]
                if caps and key in ("cap_add", "cap_drop"):
                    items = [i.upper()[4:] if i.upper().startswith("CAP_") else i.upper() for i in items]
                if bind and key == "volumes":
                    items = [{k: v for k, v in i.items() if not (k == "bind" and v == {})} if isinstance(i, dict) else i for i in items]
                s[key] = sorted(items, key=lambda x: json.dumps(x, sort_keys=True))
        services[name] = s
    cfg["services"] = services
    return json.dumps(cfg, sort_keys=True)


def verdict_of(variant: dict, base: dict) -> str:
    if canonical(variant, False) == canonical(base, False):
        return "reference-identical"
    if canonical(variant, False, True) == canonical(base, False, True):
        return "identical-after-empty-option-normalisation"
    if canonical(variant, True, True) == canonical(base, True, True):
        return "identical-after-capability-normalisation"
    return "DIFFERENT"


def gate() -> None:
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    entries = manifest["entries"]
    targets = [HERE / e["file"] for e in entries]
    dirs = [HERE / "fixtures" / e["base"] for e in entries]
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(compose_config, targets, dirs))
    by_id = {e["id"]: r for e, r in zip(entries, results)}
    version = subprocess.run(["docker", "compose", "version", "--short"], capture_output=True, text=True).stdout.strip()
    f1_original = compose_config(F1_SOURCE / "docker-compose.yml", HERE / "fixtures" / "F1")
    report = {"compose_version": version, "project_name": PROJECT, "entries": {}}
    for e in entries:
        r = by_id[e["id"]]
        item = {"relations": e["relations"], "kind": e["kind"], "valid": r["valid"]}
        if not r["valid"]:
            item["verdict"] = "INVALID"
            item["error"] = r["error"]
        elif e["kind"] != "base":
            b = by_id[f"{e['base']}-base"]
            item["verdict"] = verdict_of(r["config"], b["config"])
        else:
            item["verdict"] = "base"
        report["entries"][e["id"]] = item
    f1_base = by_id["F1-base"]
    report["f1_model_matches_source_file"] = bool(
        f1_original["valid"] and f1_base["valid"] and canonical(f1_original["config"], False) == canonical(f1_base["config"], False)
    )
    f6_original = compose_config(F6_SOURCE, HERE / "fixtures" / "F6")
    f6_base = by_id["F6-base"]
    report["f6_model_matches_source_file"] = bool(
        f6_original["valid"] and f6_base["valid"] and canonical(f6_original["config"], False) == canonical(f6_base["config"], False)
    )
    (HERE / "reference_gate.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    tally = collections.Counter(v["verdict"] for v in report["entries"].values())
    print(dict(tally), "F1 model matches source:", report["f1_model_matches_source_file"], "F6:", report["f6_model_matches_source_file"])
    bad = [(k, v["verdict"]) for k, v in report["entries"].items() if v["verdict"] in ("INVALID", "DIFFERENT")]
    print(len(bad), bad[:12])


def report() -> None:
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    gate_report = json.loads((HERE / "reference_gate.json").read_text(encoding="utf-8"))
    per_rel = collections.defaultdict(collections.Counter)
    for e in manifest["entries"]:
        if e["kind"] == "single":
            per_rel[e["relations"][0]][gate_report["entries"][e["id"]]["verdict"]] += 1
    lines = [
        "# Q1.1 Equivalence Relations and Fixtures",
        "",
        f"Pinned reference: Docker Compose {gate_report['compose_version']}, `config --format json`, project name `{gate_report['project_name']}`, project directory = directory of the file, no environment file, no profile, empty environment.",
        "",
        "Gate: for every variant the effective configuration (reference output) is compared with that of its base fixture after removing top-level extension fields and the scope-bound keys of B1 and sorting the order-insensitive lists. A member counts as reference-identical when the two agree; as identical after empty-option normalisation when they agree only after dropping the empty `bind: {}` object that the short volume syntax produces (the long syntax omits it); as identical after capability normalisation when they agree only after upper-casing capability names and removing the `CAP_` prefix (the reference passes capability names through unchanged, so this rests on engine behaviour and not on the Compose file reference); any other outcome is a failed pair.",
        "",
        "## Relations",
        "",
        "| Relation | Class | Meaning | Single-relation pairs | Reference-identical | After empty-option normalisation | After capability normalisation | Failed |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for rel in ["A1", "A2", "A3", "A4", "A4r", "A5", "A7", "A8", "A9", "B1"]:
        c = per_rel.get(rel, collections.Counter())
        total = sum(c.values())
        failed = c.get("DIFFERENT", 0) + c.get("INVALID", 0)
        lines.append(f"| {rel} | {lib.RELATION_CLASS[rel]} | {lib.RELATION_TEXT[rel]} | {total} | {c.get('reference-identical', 0)} | {c.get('identical-after-empty-option-normalisation', 0)} | {c.get('identical-after-capability-normalisation', 0)} | {failed} |")
    lines += ["", "Relations not generated here:", ""]
    lines += [f"- {k}: {v}" for k, v in manifest["deferred_relations"].items()]
    lines += ["", "## Base Fixtures", ""]
    for name in BASES:
        app = manifest["applicability"][name]
        lines.append(f"- {name}: relations applicable: " + ", ".join(k for k, v in app.items() if v) + ".")
    lines += [f"- {k}: pending ({v})." for k, v in manifest["pending_bases"].items()]
    comp = collections.Counter()
    verdict = collections.Counter()
    for e in manifest["entries"]:
        if e["kind"] == "composed":
            comp[e["base"]] += 1
            verdict[gate_report["entries"][e["id"]]["verdict"]] += 1
    lines += [
        "",
        f"Seeded compositions: {manifest['compositions_per_base']} per base fixture ({sum(comp.values())} in total, seed `{manifest['seed']}`); each composition applies one to four model-level relations and, with probability 0.7, a random layout (A8). Reference verdicts of the compositions: " + ", ".join(f"{k} {v}" for k, v in sorted(verdict.items())) + ".",
        f"Dependencies of the base F1: Dockerfile and override file are supplied unchanged with every F1 variant; order relations are Compose-only (dependency D1 of Card Q1.1).",
        "",
        "## Sensitivity Pairs (class C, M1.1c)",
        "",
        "Pairs of frozen trait-oracle fixtures that differ in one setting; the predicted change is the difference of the oracle's expected traits (documentation-derived, not from running the tool). Downstream components (assumption states, scenario, actions, treatments) are predicted later with the independent calculator.",
        "",
        "| Setting | From | To | Predicted added traits | Predicted removed traits |",
        "|---|---|---|---|---|",
    ]
    for p in manifest["sensitivity_pairs"]:
        added = [t for t in p["predicted_added_traits"]]
        removed = [t for t in p["predicted_removed_traits"]]
        short = lambda ts: ("none" if not ts else (", ".join(f"`{t}`" for t in ts[:6]) + (f" and {len(ts) - 6} more" if len(ts) > 6 else "")))
        lines.append(f"| {p['setting']} | `{p['a']}` | `{p['b']}` | {short(added)} | {short(removed)} |")
    (HERE / "RELATIONS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["generate", "gate", "report"])
    args = parser.parse_args()
    {"generate": generate, "gate": gate, "report": report}[args.command]()
