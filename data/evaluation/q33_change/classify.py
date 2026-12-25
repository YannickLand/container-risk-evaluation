"""Rule-based classification of commit pairs for the change replay (M3.3b, Card Q3.3). The rules are fixed before the tool is run on any pair.

    python classify.py --manifest pairs_manifest.json --files DIR --set development|held-out --out results/classification_<set>.json [--sheet FILE]

Classes (from the resolved before and after configurations, never from tool output):
  service-level         a service is added or removed (a change of the application's architecture; author decision of 2026-12-24, amending the first version of the rules);
                        other changes in the same pair are listed in the details
  modelled-relevant     the expected decision-relevant traits (expected.py) change within existing services
  modelled-other        a key that the tool maps to traits changes, the decision-relevant traits do not
  unmodelled-relevant   a key of the fixed key list without a trait in the tool changes (ipc, uts, cgroup_parent, userns_mode, security_opt, devices,
                        sysctls, secrets, configs, extra_hosts, tmpfs) or the form of image pinning changes (digest, tag, untagged)
  mixed                 modelled-relevant together with unmodelled-relevant
  irrelevant            other changes (keys outside the key list)
  identical             the parsed configurations are identical (comments, order, formatting)
  unresolved            the change is only visible through interpolation, extends, include, profiles, or the file cannot be parsed
"""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

import yaml

from expected import TRAITS, expected_traits, unresolved_settings

MODELLED_KEYS = {"privileged", "cap_add", "cap_drop", "pid", "network_mode", "cgroup", "volumes", "ports", "expose", "networks", "user", "read_only", "volumes_from"}
UNMODELLED_KEYS = {"ipc", "uts", "cgroup_parent", "userns_mode", "security_opt", "devices", "sysctls", "secrets", "configs", "extra_hosts", "tmpfs"}
FEATURE_KEYS = {"extends", "profiles", "include", "env_file"}
SET_LIKE = {"cap_add", "cap_drop", "ports", "volumes", "networks", "expose", "devices", "security_opt", "extra_hosts", "tmpfs", "volumes_from", "secrets", "configs", "sysctls"}


def canonical(key: str, value):
    if key in SET_LIKE and isinstance(value, list):
        return sorted(json.dumps(v, sort_keys=True, default=str) for v in value)
    if isinstance(value, dict):
        return json.dumps(value, sort_keys=True, default=str)
    return json.dumps(value, sort_keys=True, default=str)


def pin_form(image) -> str:
    text = str(image)
    if "$" in text:
        return "interpolated"
    if "@sha256:" in text:
        return "digest"
    return "tag" if re.search(r":[^/:]+$", text) else "untagged"


def load(path: Path):
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        documents = [d for d in yaml.safe_load_all(text) if d is not None]
    except (yaml.YAMLError, OSError):
        return None
    document = documents[0] if documents and isinstance(documents[0], dict) else {}
    return document


def analyse(before: dict | None, after: dict | None) -> dict:
    if before is None or after is None:
        return {"class": "unresolved", "reason": "not parsable", "details": []}
    if json.dumps(before, sort_keys=True, default=str) == json.dumps(after, sort_keys=True, default=str):
        return {"class": "identical", "reason": "parsed configurations equal", "details": []}
    sb, sa = (before.get("services") or {}), (after.get("services") or {})
    sb = sb if isinstance(sb, dict) else {}
    sa = sa if isinstance(sa, dict) else {}
    topb = {k: before.get(k) for k in ("networks", "volumes")}
    topa = {k: after.get(k) for k in ("networks", "volumes")}
    details, modelled_key, unmodelled_key, feature, unresolved_change = [], False, False, False, False
    relevant, service_level = False, False
    for name in sorted(set(sb) | set(sa)):
        b, a = sb.get(name), sa.get(name)
        if b is None or a is None:
            details.append(f"service {'added' if b is None else 'removed'}: {name}")
            service_level = True
            continue
        b, a = b or {}, a or {}
        for key in sorted(MODELLED_KEYS | UNMODELLED_KEYS | FEATURE_KEYS | {"image"}):
            vb, va = b.get(key), a.get(key)
            if canonical(key, vb) == canonical(key, va):
                continue
            interpolated = "$" in json.dumps([vb, va], default=str)
            if key in FEATURE_KEYS:
                feature = True
                details.append(f"{name}.{key} changed")
            elif interpolated and key in MODELLED_KEYS:
                unresolved_change = True
                details.append(f"{name}.{key} changed (interpolated)")
            elif key in MODELLED_KEYS:
                modelled_key = True
                details.append(f"{name}.{key} changed")
            elif key in UNMODELLED_KEYS:
                unmodelled_key = True
                details.append(f"{name}.{key} changed")
            elif key == "image":
                if pin_form(vb) != pin_form(va) and "interpolated" not in (pin_form(vb), pin_form(va)):
                    unmodelled_key = True
                    details.append(f"{name}.image pinning {pin_form(vb)} -> {pin_form(va)}")
        tb = expected_traits(name, b, sb, topb)
        ta = expected_traits(name, a, sa, topa)
        if tb != ta:
            relevant = True
            details.append(f"{name} decision-relevant traits: +{sorted(ta - tb)} -{sorted(tb - ta)}")
    for key in ("networks", "volumes", "secrets", "configs"):
        if canonical(key, before.get(key)) != canonical(key, after.get(key)):
            if key in ("secrets", "configs"):
                unmodelled_key = True
            else:
                modelled_key = True
            details.append(f"top-level {key} changed")
    for key in ("include",):
        if canonical(key, before.get(key)) != canonical(key, after.get(key)):
            feature = True
            details.append("top-level include changed")
    if service_level:
        cls = "service-level"
    elif relevant and unmodelled_key:
        cls = "mixed"
    elif relevant:
        cls = "modelled-relevant"
    elif unmodelled_key:
        cls = "unmodelled-relevant"
    elif modelled_key:
        cls = "modelled-other"
    elif unresolved_change or feature:
        cls = "unresolved"
    else:
        cls = "irrelevant"
    return {"class": cls, "reason": "", "details": details, "flags": {"feature_change": feature, "interpolated_change": unresolved_change}}


def main(manifest: Path, files: Path, only: str, out: Path, sheet: Path | None) -> None:
    pairs = [p for p in json.loads(manifest.read_text(encoding="utf-8"))["pairs"] if p["set"] == only]
    results = []
    for p in pairs:
        before = load(files / only / f"{p['id']}_before.yml")
        after = load(files / only / f"{p['id']}_after.yml")
        r = analyse(before, after)
        results.append({"id": p["id"], "repo": p["repo"], "path": p["path"], **r})
    counts = {}
    for r in results:
        counts[r["class"]] = counts.get(r["class"], 0) + 1
    out.write_text(json.dumps({"set": only, "rules": "classify.py (fixed before the tool run)", "counts": counts, "pairs": results}, indent=1), encoding="utf-8", newline="\n")
    print(only, len(results), counts)
    if sheet:
        rng = random.Random(f"q33-v1:review:{only}")
        always = [r for r in results if r["class"] in ("unmodelled-relevant", "mixed")]
        others = [r for r in results if r["class"] not in ("unmodelled-relevant", "mixed")]
        sample = rng.sample(others, min(30, len(others)))
        lines = [f"# Review sheet for the classification of commit pairs ({only})", "", "Third-party content is not reproduced; the details list the changed keys from the resolved comparison. Review every pair below: confirm or change the class. Pairs: all unmodelled-relevant and mixed pairs, plus 30 seeded pairs from the other classes.", "", "| Pair | Repository | File | Rule class | Details | Your class |", "|---|---|---|---|---|---|"]
        for r in always + sorted(sample, key=lambda r: r["id"]):
            lines.append(f"| {r['id']} | {r['repo']} | `{r['path']}` | {r['class']} | {'; '.join(r['details'][:6]) or r['reason']} | |")
        sheet.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print("review pairs:", len(always) + len(sample))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--set", dest="only", choices=["development", "held-out"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sheet", type=Path)
    a = parser.parse_args()
    main(a.manifest, a.files, a.only, a.out, a.sheet)
