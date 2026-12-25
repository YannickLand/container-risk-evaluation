"""Key occurrence counts for M3.1b (static, from the YAML only) joined with the per-key fixture verdicts of the trait oracle.

    python key_coverage.py --files DIR --out results/key_coverage_development.md [--set development]

Occurrences are counted per file, per service, and per repository, for all fetched files and for the headline sample
(at most ten files per repository). The tool is not involved: the verdict per key comes from the frozen trait oracle run.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ORACLE = HERE.parent / "trait_oracle"

SERVICE_KEYS = ["privileged", "cap_add", "cap_drop", "pid", "ipc", "uts", "network_mode", "cgroup", "cgroup_parent", "userns_mode", "security_opt", "devices", "volumes", "volumes_from", "ports", "expose", "networks", "user", "read_only", "sysctls", "secrets", "configs", "extra_hosts", "image", "tmpfs", "depends_on"]
TOP_KEYS = ["networks", "volumes", "configs", "secrets"]
FEATURE_KEYS = ["extends", "include", "profiles", "interpolation", "anchors", "merge keys", "extension fields", "env_file"]
SHORT_PORT = re.compile(r"^(?:(?P<addr>[^:]+):)?(?:(?P<host>[\d\-${}A-Za-z_:]+):)?(?P<target>[\d\-]+)(?:/(?P<proto>\w+))?$")


def load(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        docs = [d for d in yaml.safe_load_all(text) if d is not None]
    except yaml.YAMLError:
        return text, None
    return text, docs[0] if docs and isinstance(docs[0], dict) else {}


def entries(value):
    return value if isinstance(value, list) else list(value.items()) if isinstance(value, dict) else [value]


def volume_variants(entry) -> list[str]:
    if isinstance(entry, dict):
        kind = entry.get("type", "volume")
        out = [f"long syntax ({kind})"]
        if kind == "bind":
            src = str(entry.get("source", ""))
            out.append("absolute bind" if src.startswith("/") else "relative bind")
        if entry.get("read_only"):
            out.append("read-only")
        if kind == "bind" and entry.get("bind"):
            out.append("long syntax with bind options")
        return out
    text = str(entry)
    parts = text.split(":")
    out = ["short syntax"]
    if len(parts) == 1:
        return out + ["anonymous volume"]
    src = parts[0]
    out.append("absolute bind" if src.startswith("/") else "relative bind" if src.startswith((".", "~")) else "interpolated source" if "$" in src else "named volume")
    if parts[-1] in ("ro", "z:ro", "ro,z") or ":ro" in text:
        out.append("read-only")
    return out


def port_variants(entry) -> list[str]:
    if isinstance(entry, dict):
        out = ["long syntax"]
        if entry.get("host_ip"):
            out.append("host address")
        published = str(entry.get("published", ""))
        target = str(entry.get("target", ""))
        proto = entry.get("protocol")
    else:
        text = str(entry)
        if "$" in text:
            return ["short syntax", "interpolated"]
        m = SHORT_PORT.match(text)
        out = ["short syntax"]
        if not m:
            return out + ["unparsed form"]
        if m["addr"] and m["host"]:
            out.append("host address")
        published, target, proto = m["host"] or "", m["target"], m["proto"]
    if proto and proto != "tcp":
        out.append(f"protocol {proto}")
    if "-" in published + target:
        out.append("range")
    first = re.match(r"\d+", published or target)
    if first and int(first.group()) < 1024:
        out.append("privileged port")
    return out


def analyse(path: Path) -> dict | None:
    text, doc = load(path)
    if doc is None:
        return None
    features = collections.Counter()
    features["interpolation"] += bool(re.search(r"\$\{[^}]*\}|\$[A-Za-z_]", text))
    features["anchors"] += bool(re.search(r"(^|\s)&[A-Za-z]", text))
    features["merge keys"] += bool(re.search(r"<<:", text))
    features["extension fields"] += bool(re.search(r"^\s*x-", text, re.M))
    features["include"] += "include" in doc
    services = doc.get("services") if isinstance(doc.get("services"), dict) else {}
    svc_keys, svc_variants = [], []
    for sname, svc in services.items():
        if not isinstance(svc, dict):
            svc = {}
        present = {k for k in SERVICE_KEYS if k in svc}
        variants = collections.Counter()
        if "privileged" in svc:
            variants[f"privileged: {svc['privileged']}"] += 1
        for k in ("pid", "ipc", "uts", "cgroup", "userns_mode", "network_mode"):
            if k in svc:
                variants[f"{k}: {str(svc[k]).split(':')[0]}"] += 1
        if "cap_drop" in svc and any(str(c).upper() == "ALL" for c in entries(svc["cap_drop"])):
            variants["cap_drop: ALL"] += 1
        if "cap_add" in svc and any(str(c).upper() in ("ALL", "CAP_ALL") for c in entries(svc["cap_add"])):
            variants["cap_add: ALL"] += 1
        for e in entries(svc.get("volumes", [])) if "volumes" in svc else []:
            for v in volume_variants(e):
                variants[f"volumes: {v}"] += 1
        for e in entries(svc.get("ports", [])) if "ports" in svc else []:
            for v in port_variants(e):
                variants[f"ports: {v}"] += 1
        if "networks" in svc:
            variants["networks: map" if isinstance(svc["networks"], dict) else "networks: list"] += 1
        if "image" in svc:
            img = str(svc["image"])
            variants["image: digest" if "@sha256:" in img else "image: tag" if re.search(r":[^/]+$", img) else "image: untagged"] += 1
        for f in ("extends", "profiles", "env_file", "build"):
            if f in svc:
                features[f] += 1
        svc_keys.append(present)
        svc_variants.append(variants)
    top = {k: isinstance(doc.get(k), dict) and bool(doc.get(k)) for k in TOP_KEYS}
    top_variants = collections.Counter()
    for k in ("networks", "volumes"):
        for name, definition in (doc.get(k) or {}).items() if isinstance(doc.get(k), dict) else []:
            definition = definition if isinstance(definition, dict) else {}
            if k == "networks" and definition.get("driver"):
                top_variants[f"top-level networks: driver {definition['driver']}"] += 1
            if k == "volumes" and definition.get("driver"):
                top_variants[f"top-level volumes: driver {definition['driver']}"] += 1
            for flag in ("internal", "external", "driver_opts", "ipam"):
                if definition.get(flag):
                    top_variants[f"top-level {k}: {flag}"] += 1
    return {"services": len(services), "svc_keys": svc_keys, "svc_variants": svc_variants, "top": top, "top_variants": top_variants, "features": features}


def key_class() -> dict[str, dict]:
    oracle = {c["id"]: c for c in json.loads((ORACLE / "oracle" / "expected_traits.json").read_text(encoding="utf-8"))}
    results = json.loads((ORACLE / "results" / "m31b_results.json").read_text(encoding="utf-8"))["cases"]
    per_key = collections.defaultdict(lambda: collections.Counter())
    for cid, res in results.items():
        if res.get("exact_among_supported") is None or res["category"] in ("negative", "invalid"):
            continue
        k = oracle[cid]["key"]
        if k in FEATURE_KEYS and res["category"] != "evasion":
            continue
        per_key[k]["fixtures"] += 1
        per_key[k]["exact"] += bool(res["exact_among_supported"])
        per_key[k][res["category"]] += 1
        per_key[k]["spurious"] += bool(res["spurious"])
    out = {}
    for k, c in per_key.items():
        if c["unmodelled"] == c["fixtures"]:
            cls = "ignored by design (no trait expected)" if c["exact"] == c["fixtures"] else "ignored, but a trait is reported"
        elif c["evasion"] == c["fixtures"]:
            cls = "detected through the indirection" if c["exact"] == c["fixtures"] else "missed through the indirection" if c["exact"] == 0 else "partly detected through the indirection"
        else:
            cls = "all fixtures correct" if c["exact"] == c["fixtures"] else "no fixture correct" if c["exact"] == 0 else "partly correct"
        out[k] = {"class": cls, "fixtures": c["fixtures"], "exact": c["exact"], "spurious": c["spurious"]}
    evasion = json.loads((ORACLE / "results" / "m31e_evasion.json").read_text(encoding="utf-8"))["rows"]
    for feature in FEATURE_KEYS:
        rows = [r for r in evasion if r["mechanism"] == feature and r["setting"]]
        if not rows:
            continue
        detected = sum(r["outcome"] == "detected" for r in rows)
        inactive = [r for r in evasion if r["mechanism"] == feature and "inactive; tool reports traits" in r["outcome"]]
        cls = ("critical setting detected through the indirection" if detected == len(rows) else "critical setting missed through the indirection" if detected == 0 else "critical setting partly detected through the indirection") + (f"; inactive configuration reported ({len(inactive)} fixtures)" if inactive else "")
        out[feature] = {"class": cls, "fixtures": len(rows), "exact": detected, "spurious": len(inactive)}
    return out


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--set", default="development")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (HERE / "selection_record.json")).read_text(encoding="utf-8"))
    fetch = json.loads((args.files / "_fetch.json").read_text(encoding="utf-8"))
    headline = {(r, p) for r, i in record["repositories"].items() for p in i["headline_files"]}
    classes = key_class()

    def tally(sample: str):
        rows = collections.defaultdict(lambda: {"files": 0, "services": 0, "repos": set()})
        total = {"files": 0, "services": 0, "repos": set(), "yaml_error": 0}
        for r in fetch:
            if r["status"] != "ok" or (sample == "headline" and (r["repo"], r["path"]) not in headline):
                continue
            result = analyse(args.files / r["repo"].replace("/", "__") / r["path"])
            total["files"] += 1
            if result is None:
                total["yaml_error"] += 1
                continue
            total["services"] += result["services"]
            total["repos"].add(r["repo"])
            seen_file = set()

            def add(label, services=0):
                row = rows[label]
                if label not in seen_file:
                    row["files"] += 1
                    row["repos"].add(r["repo"])
                    seen_file.add(label)
                row["services"] += services

            for present, variants in zip(result["svc_keys"], result["svc_variants"]):
                for k in present:
                    add(f"service: {k}", 1)
                for v in variants:
                    add(f"variant: {v}", variants[v] if v.split(":")[0] in ("volumes", "ports") else 1)
            for k, on in result["top"].items():
                if on:
                    add(f"top-level: {k}", 1)
            for v in result["top_variants"]:
                add(f"variant: {v}", result["top_variants"][v])
            for k, on in result["features"].items():
                if on:
                    add(f"feature: {k}", on)
        return rows, total

    lines = [f"# M3.1b Key Occurrences and Per-Key Verdict ({args.set} set{', pilot' if args.set == 'development' else ''})", "",
             "Occurrences are counted statically from the YAML (first document; anchors resolved by the parser; the tool is not involved). `Files` counts files containing the key, `Services` counts services with the key (for volume and port variants, entries; for features, services or one per file), `Repositories` counts repositories with at least one occurrence. The verdict column is the outcome of the frozen trait oracle for that key (`results/m31b_summary.md`); it is a key-level class, and per-variant verdicts are in the deviation catalogue.", ""]
    for sample in ("headline", "all"):
        rows, total = tally(sample)
        label = "Headline sample (at most ten files per repository)" if sample == "headline" else "All fetched files"
        lines += [f"## {label}", "", f"Files {total['files']} (YAML not parsed: {total['yaml_error']}), repositories {len(total['repos'])}, services {total['services']}.", "",
                  "| Key | Files | Services or entries | Repositories | Fixtures (exact) | Verdict class |", "|---|---|---|---|---|---|"]
        for label2 in sorted(rows):
            base = label2.split(": ", 1)[1] if label2.startswith(("service: ", "top-level: ", "feature: ")) else None
            c = classes.get(base) if base else None
            verdict = f"{c['exact']}/{c['fixtures']}" if c else ""
            cls = c["class"] if c else ""
            row = rows[label2]
            if label2.startswith("variant:"):
                verdict, cls = "", ""
            lines.append(f"| {label2} | {pct(row['files'], total['files'])} | {row['services']} | {pct(len(row['repos']), len(total['repos']))} | {verdict} | {cls} |")
        known = {k for k in classes}
        occurring = {l.split(": ", 1)[1] for l in rows if l.startswith(("service: ", "top-level: ", "feature: "))}
        lines += ["", "Keys of the fixed key list without an occurrence: " + (", ".join(sorted((set(SERVICE_KEYS) | set(TOP_KEYS) | set(FEATURE_KEYS)) - occurring)) or "none") + ".", ""]
        listed = lambda l: l.startswith(("service: ", "top-level: ")) and l != "service: depends_on"
        occ_total = sum(rows[l]["services"] for l in rows if listed(l))
        by_class = collections.Counter()
        for l in rows:
            if listed(l):
                k = l.split(": ", 1)[1]
                by_class[classes.get(k, {"class": "not in the oracle"})["class"]] += rows[l]["services"]
        lines += ["Occurrence-weighted coverage (service-level and top-level occurrences of the fixed key list, by key-level class; `depends_on`, which is not in the key list, and the feature rows are excluded):", "", "| Verdict class | Occurrences |", "|---|---|", *[f"| {k} | {pct(v, occ_total)} |" for k, v in by_class.most_common()], ""]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:90]))


if __name__ == "__main__":
    main()
