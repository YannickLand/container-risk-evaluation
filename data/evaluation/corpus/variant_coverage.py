"""Variant-level join of corpus occurrences with the fixtures of the trait oracle (M3.1b, by occurrence).

    python variant_coverage.py --files DIR --out results/variant_coverage_development.md

Each occurrence of a key of the fixed key list (a service-level entry, a service, or a top-level definition) is assigned
to one variant; each variant is mapped to the oracle fixtures that exercise it (the mapping rules are the functions below
and are fixed independently of the corpus results). The verdict of a variant is derived from the frozen trait oracle run:
correct (all mapped fixtures give exactly the expected traits, ignoring the image trait), missing (no mapped fixture exact,
traits missed only), wrong (some spurious trait reported), mixed (some fixtures exact and some not), or no fixture.
Keys that the oracle treats as ignored by design are reported as ignored. The tool is not involved.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
from pathlib import Path

from key_coverage import HERE, ORACLE, entries, load, pct

CAP_FORMS = ["bare", "prefix", "lower", "lower-prefix", "mixed"]


def cap_form(raw: str) -> str:
    prefixed = raw.upper().startswith("CAP_")
    if raw == raw.upper():
        return "prefix" if prefixed else "bare"
    if raw == raw.lower():
        return "lower-prefix" if prefixed else "lower"
    return "mixed"


def volume_occurrences(svc) -> list:
    out = []
    for e in entries(svc["volumes"]) if "volumes" in svc else []:
        if isinstance(e, dict):
            kind, src = e.get("type", "volume"), str(e.get("source", ""))
            if kind == "bind":
                if "$" in src:
                    out.append(("long bind, interpolated source", "interpolation"))
                elif src.startswith("/"):
                    out.append(("long bind, absolute", ["volume-bind-long", "volume-bind-long-options"]))
                elif src.startswith("~"):
                    out.append(("long bind, home", ["volume-bind-long-home"]))
                elif src.startswith(".."):
                    out.append(("long bind, relative parent", ["volume-bind-long-relative-parent"]))
                else:
                    out.append(("long bind, relative", ["volume-bind-long-relative"]))
            elif kind == "tmpfs":
                out.append(("long tmpfs", ["volume-tmpfs-bytes", "volume-tmpfs-unit"]))
            elif kind == "volume":
                out.append(("long named volume", ["volume-named-long"]))
            elif kind in ("image", "npipe", "cluster"):
                out.append((f"long {kind}", [f"volume-{kind}-long"]))
            else:
                out.append((f"long {kind}", []))
            continue
        text, parts = str(e), str(e).split(":")
        if "$" in parts[0]:
            out.append(("short, interpolated source", "interpolation"))
        elif len(parts) == 1:
            out.append(("short anonymous", ["volume-anonymous"]))
        elif parts[0].startswith("/"):
            out.append(("short absolute bind", ["volume-bind-absolute", "volume-bind-rw", "volume-bind-ro", "volume-bind-selinux-shared", "volume-bind-selinux-private", "volume-bind-ordinary", "volume-bind-var", "volume-bind-socket"]))
        elif parts[0].startswith("~"):
            out.append(("short bind, home", ["volume-bind-home"]))
        elif parts[0].startswith(".."):
            out.append(("short bind, relative parent", ["volume-bind-relative-parent", "volume-bind-relative-inner-parent"]))
        elif parts[0].startswith("."):
            out.append(("short bind, relative", ["volume-bind-relative-dot", "volume-bind-relative-dotted-name"]))
        else:
            out.append(("short named volume", ["volume-named-short", "volume-named-ro"]))
    return out


def port_occurrences(svc) -> list:
    out = []
    for e in entries(svc["ports"]) if "ports" in svc else []:
        if isinstance(e, dict):
            published, target = str(e.get("published", "")), str(e.get("target", ""))
            if "$" in published + target:
                out.append(("long, interpolated", "interpolation"))
            elif e.get("host_ip"):
                ip = str(e["host_ip"])
                out.append(("long, host address (IPv6)" if ":" in ip else "long, host address (IPv4 loopback or other)", ["ports-long-ipv6"] if ":" in ip else ["ports-long-loopback"]))
            elif e.get("protocol") == "udp":
                out.append(("long, udp", ["ports-long-udp"]))
            elif e.get("mode") in ("host", "ingress"):
                out.append((f"long, mode {e['mode']}", [f"ports-long-{e['mode']}-mode" if e["mode"] == "ingress" else "ports-long-host-mode"]))
            elif "-" in published + target:
                out.append(("long, range", ["ports-long-range", "ports-long-cross-range"]))
            elif not published:
                out.append(("long, target only", ["ports-long-target-only"]))
            elif int(re.match(r"\d+", published).group() if re.match(r"\d+", published) else 99999) < 1024:
                out.append(("long, privileged published port", ["ports-long-published"]))
            else:
                out.append(("long, unprivileged published port", ["ports-long-published-unprivileged"]))
            continue
        text = str(e)
        if "$" in text:
            out.append(("short, interpolated", "interpolation"))
            continue
        proto = "udp" if text.endswith("/udp") else "tcp" if text.endswith("/tcp") else ""
        body = re.sub(r"/\w+$", "", text)
        bracket = body.startswith("[")
        parts = re.match(r"^\[[^\]]+\]:(.*)$", body).group(1).split(":") if bracket else body.split(":")
        has_addr = bracket or len(parts) == 3 or (len(parts) > 3)
        host, target = (parts[-2], parts[-1]) if len(parts) >= 2 else ("", parts[0])
        ranged = "-" in host + target
        number = lambda s: int(re.match(r"\d+", s).group()) if re.match(r"\d+", s) else 99999
        if bracket:
            out.append(("short, host address (bracketed IPv6)", ["ports-short-host-ipv6-brackets"]))
        elif has_addr:
            out.append(("short, host address (IPv4)", ["ports-short-host-ipv4-range"] if ranged else ["ports-short-host-ipv4"]))
        elif proto == "udp":
            out.append(("short, udp", ["ports-short-udp"]))
        elif ranged and host and number(host) < 1024:
            out.append(("short, privileged published range", ["ports-short-privileged-range", "ports-short-paired-cross-range", "ports-short-candidate-range", "ports-short-candidate-cross-range"]))
        elif ranged and (not host) and number(target) < 1024:
            out.append(("short, privileged target range", ["ports-short-target-range"]))
        elif ranged:
            out.append(("short, unprivileged range", ["ports-short-paired-ranges", "ports-short-candidate-high-range", "ports-short-target-range"]))
        elif host and number(host) < 1024:
            out.append(("short, privileged published port", ["ports-short-published-low", "ports-short-threshold-1023"]))
        elif host:
            out.append(("short, mapping to a low container port" if number(target) < 1024 else "short, mapping", ["ports-short-target-low-mapping"] if number(target) < 1024 else ["ports-short-mapping", "ports-short-threshold-1024"]))
        elif number(target) < 1024:
            out.append(("short, low container port only", ["ports-short-target-low"]))
        else:
            out.append(("short, container port only", ["ports-short-target"]))
    return out


def expose_occurrences(svc) -> list:
    out = []
    for e in entries(svc["expose"]) if "expose" in svc else []:
        t = str(e)
        if "$" in t:
            out.append(("interpolated", "interpolation"))
            continue
        n = int(re.match(r"\d+", t).group()) if re.match(r"\d+", t) else 99999
        out.append(("udp" if t.endswith("/udp") else "range" if "-" in t else "low port" if n < 1024 else "single port", ["expose-udp"] if t.endswith("/udp") else ["expose-range", "expose-range-udp"] if "-" in t else ["expose-low"] if n < 1024 else ["expose-single", "expose-tcp"]))
    return out


def user_occurrence(value) -> tuple:
    t = str(value)
    if "$" in t:
        return ("interpolated", "interpolation")
    if t in ("0", "root") or t in ("0:0", "root:root", "root:0", "0:root"):
        form = {"0": "user-root-id", "root": "user-root-name", "0:0": "user-root-idgroup", "root:root": "user-root-namegroup"}.get(t)
        return ("root user", [form] if form else ["user-root-idgroup", "user-root-namegroup"])
    if re.fullmatch(r"\d+", t):
        return ("numeric non-root user", ["user-uid"])
    if re.fullmatch(r"\d+:\d+", t):
        return ("numeric non-root user and group", ["user-usergroup"])
    return ("named user", ["user-name-unknown"])


def image_occurrence(value) -> tuple:
    t = str(value)
    if "$" in t:
        return ("interpolated", "interpolation")
    first = t.split("/")[0]
    if "@sha256:" in t:
        return ("digest", ["image-digest"])
    if "/" in t and re.search(r":\d+$", first):
        return ("registry with port", ["image-registry-port"])
    if "/" in t and ("." in first or first == "localhost"):
        return ("registry host", ["image-registry"])
    if re.search(r":[^/]+$", t):
        return ("tag", ["image-tag"])
    if "/" in t:
        return ("namespace", ["image-namespace"])
    return ("bare name", ["image-bare"])


def service_occurrences(svc: dict) -> list[tuple[str, str, object]]:
    """Returns (key, variant label, fixture ids | 'interpolation' | 'key:<key>')."""
    out = []
    add = lambda key, items: out.extend((key, v, f) for v, f in items)
    if "privileged" in svc:
        add("privileged", [("true", ["privileged-true"])] if svc["privileged"] in (True, "true") else [("false", ["privileged-false"])])
    for k in ("pid",):
        if k in svc:
            v = str(svc[k])
            add(k, [("host", ["pid-host"])] if v == "host" else [("service", ["pid-service"])] if v.startswith("service:") else [("container", ["pid-container"])])
    if "network_mode" in svc:
        v = str(svc["network_mode"])
        add("network_mode", [("host", ["network-mode-host"])] if v == "host" else [("none", ["network-mode-none"])] if v == "none" else [("service", ["network-mode-service"])] if v.startswith("service:") else [("container", ["network-mode-container"])] if v.startswith("container:") else [("bridge or other", ["network-mode-bridge"])])
    if "read_only" in svc and svc["read_only"] in (True, "true"):
        add("read_only", [("true", ["read-only-true"])])
    if "devices" in svc:
        for e in entries(svc["devices"]):
            t = str(e)
            add("devices", [("CDI device", ["device-cdi"])] if "=" in t and not t.startswith("/") else [("path with permissions", ["device-permissions"])] if t.count(":") >= 2 else [("path", ["device-paths"])])
    if "user" in svc:
        add("user", [user_occurrence(svc["user"])])
    if "image" in svc:
        add("image", [image_occurrence(svc["image"])])
    if "cap_add" in svc:
        for e in entries(svc["cap_add"]):
            raw = str(e)
            if raw.upper() in ("ALL", "CAP_ALL"):
                add("cap_add", [("ALL", [f"cap-add-all-{'upper' if raw.upper() == raw else 'lower' if raw.lower() == raw else 'mixed'}"])])
                continue
            name = re.sub(r"^cap_", "", raw, flags=re.I).lower().replace("_", "-")
            add("cap_add", [(f"{name}", [f"cap-add-{name}-{cap_form(raw)}"])])
    if "cap_drop" in svc:
        for e in entries(svc["cap_drop"]):
            raw = str(e)
            add("cap_drop", [("ALL", ["cap-drop-all-upper", "cap-drop-all-lower", "cap-drop-all-mixed"])] if raw.upper() in ("ALL", "CAP_ALL") else [("subset", ["cap-drop-subset", "cap-drop-default-subset"])])
    add_volumes = volume_occurrences(svc)
    out.extend(("volumes", v, f) for v, f in add_volumes)
    out.extend(("ports", v, f) for v, f in port_occurrences(svc))
    out.extend(("expose", v, f) for v, f in expose_occurrences(svc))
    if "volumes_from" in svc:
        for e in entries(svc["volumes_from"]):
            t = str(e)
            add("volumes_from", [("container", ["volumes-from-container", "volumes-from-container-ro", "volumes-from-container-rw"])] if t.startswith("container:") else [("service", ["volumes-from-service", "volumes-from-service-ro", "volumes-from-service-rw", "volumes-from-service-parent"])])
    if "networks" in svc:
        n = svc["networks"]
        if isinstance(n, dict):
            attrs = [v for v in n.values() if isinstance(v, dict) and v]
            if attrs:
                a = attrs[0]
                add("networks", [("map with endpoint attributes", ["networks-aliases"] if "aliases" in a else ["networks-v4"] if "ipv4_address" in a else ["networks-v6"] if "ipv6_address" in a else ["networks-endpoint-opts"])])
            elif not n:
                add("networks", [("empty map", ["networks-empty-map"])])
            else:
                add("networks", [("map", ["networks-map", "networks-map-null"])])
        elif isinstance(n, list):
            add("networks", [("list", ["networks-list"])] if n else [("empty list", ["networks-empty-list"])])
    for k in ("ipc", "uts", "cgroup", "cgroup_parent", "userns_mode", "security_opt", "sysctls", "secrets", "configs", "extra_hosts", "tmpfs", "depends_on"):
        if k in svc:
            out.append((k, "any form", f"key:{k}"))
    return out


def top_occurrences(doc: dict) -> list[tuple[str, str, object]]:
    out = []
    for name, d in (doc.get("networks") or {}).items() if isinstance(doc.get("networks"), dict) else []:
        d = d if isinstance(d, dict) else {}
        driver = str(d.get("driver", "bridge"))
        opts = d.get("driver_opts") or {}
        if driver == "ipvlan":
            mode = str(opts.get("ipvlan_mode", "")).lower()
            out.append(("networks (top-level)", "driver ipvlan" + (f" {mode}" if mode else ""), ["top-network-ipvlan-l3-literal"] if mode == "l3" else ["top-network-ipvlan-l2-literal"] if mode == "l2" else ["top-network-driver-ipvlan"]))
        else:
            out.append(("networks (top-level)", f"driver {driver}" if driver in ("bridge", "overlay", "macvlan", "host", "none") else "other driver", [f"top-network-driver-{driver}"] if driver in ("bridge", "overlay", "macvlan", "host", "none") else []))
        for flag, fixtures in (("internal", ["networks-internal-true"]), ("external", ["networks-external", "networks-external-name"])):
            if d.get(flag) is True or (flag == "external" and isinstance(d.get(flag), dict)):
                out.append(("networks (top-level)", flag, fixtures))
        if opts and driver != "ipvlan":
            out.append(("networks (top-level)", "driver_opts", ["top-network-driver-opts"]))
        if d.get("ipam"):
            out.append(("networks (top-level)", "ipam", ["top-network-ipam"]))
    for name, d in (doc.get("volumes") or {}).items() if isinstance(doc.get("volumes"), dict) else []:
        d = d if isinstance(d, dict) else {}
        opts = d.get("driver_opts") or {}
        if d.get("external") not in (None, False):
            out.append(("volumes (top-level)", "external", ["top-volume-external", "top-volume-external-name"]))
        elif opts and str(opts.get("o", "")).find("bind") >= 0:
            out.append(("volumes (top-level)", "bind-type driver options", ["top-volume-bind", "top-volume-bind-application"]))
        elif str(opts.get("type", "")) == "nfs" or str(d.get("driver", "")) not in ("", "local"):
            out.append(("volumes (top-level)", "driver (nfs or other)", ["top-volume-driver", "top-volume-nfs"]))
        elif d.get("driver"):
            out.append(("volumes (top-level)", "driver local", ["top-volume-driver"]))
        else:
            out.append(("volumes (top-level)", "plain definition", ["volume-named-short"]))
    return out


def classify(ids, fixtures: dict, key_fixtures: dict) -> tuple[str, int, int]:
    """Returns (verdict, fixtures, exact)."""
    if isinstance(ids, str):
        if ids == "interpolation":
            found = [fixtures[i] for i in key_fixtures["interpolation"]]
            return "unresolved interpolation", len(found), sum(f["exact_among_supported"] for f in found)
        ids = key_fixtures.get(ids[4:], [])
    found = [fixtures[i] for i in ids if i in fixtures]
    if not found:
        return "no fixture", 0, 0
    exact = sum(f["exact_among_supported"] for f in found)
    if all(f["category"] == "unmodelled" for f in found):
        return ("ignored by design" if exact == len(found) else "ignored, trait reported"), len(found), exact
    if exact == len(found):
        return "correct", len(found), exact
    if any(f["spurious"] for f in found if not f["exact_among_supported"]):
        return ("wrong" if exact == 0 else "mixed"), len(found), exact
    return ("missing" if exact == 0 else "mixed"), len(found), exact


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--files", type=Path, required=True)
    parser.add_argument("--set", default="development")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    record = json.loads(Path(os.environ.get("SELECTION_RECORD") or (HERE / "selection_record.json")).read_text(encoding="utf-8"))
    fetch = json.loads((args.files / "_fetch.json").read_text(encoding="utf-8"))
    headline = {(r, p) for r, i in record["repositories"].items() for p in i["headline_files"]}
    oracle = {c["id"]: c for c in json.loads((ORACLE / "oracle" / "expected_traits.json").read_text(encoding="utf-8"))}
    results = json.loads((ORACLE / "results" / "m31b_results.json").read_text(encoding="utf-8"))["cases"]
    fixtures = {cid: {"category": r["category"], "exact_among_supported": bool(r["exact_among_supported"]), "spurious": bool(r["spurious"])} for cid, r in results.items() if r.get("exact_among_supported") is not None}
    key_fixtures = collections.defaultdict(list)
    for cid, c in oracle.items():
        if cid in fixtures and fixtures[cid]["category"] != "negative":
            key_fixtures[c["key"]].append(cid)
    key_fixtures["interpolation"] = [c for c in key_fixtures["interpolation"] if fixtures[c]["category"] == "evasion"]

    lines = [f"# M3.1b by Occurrence: Corpus Variants Joined With Fixture Verdicts ({args.set} set{', pilot' if args.set == 'development' else ''})", "",
             "Each occurrence (a service-level entry, a service, or a top-level definition) is assigned to one variant; each variant is mapped to the trait-oracle fixtures that exercise it (rules in `variant_coverage.py`, fixed independently of the corpus results). Verdicts: correct (all mapped fixtures give exactly the expected traits, ignoring the image trait), missing (no mapped fixture exact, traits missed only), wrong (a spurious trait is reported), mixed (some mapped fixtures exact and some not), ignored by design (the oracle expects no trait), no fixture. Occurrences containing interpolation are reported as unresolved interpolation: the tool does not resolve interpolation, so the effective setting is unknown, and the fixture column shows the evasion fixtures for interpolation.", ""]
    for sample in ("headline", "all"):
        counts = collections.defaultdict(lambda: {"n": 0, "files": set(), "repos": set(), "verdict": None, "fx": 0, "ex": 0})
        files = repos = services = errors = 0
        repo_verdict = collections.defaultdict(collections.Counter)
        repo_set = set()
        for r in fetch:
            if r["status"] != "ok" or (sample == "headline" and (r["repo"], r["path"]) not in headline):
                continue
            files += 1
            text, doc = load(args.files / r["repo"].replace("/", "__") / r["path"])
            if doc is None:
                errors += 1
                continue
            repo_set.add(r["repo"])
            occ = []
            for sname, svc in (doc.get("services") or {}).items() if isinstance(doc.get("services"), dict) else []:
                services += 1
                occ += service_occurrences(svc if isinstance(svc, dict) else {})
            occ += top_occurrences(doc)
            for key, variant, ids in occ:
                if key == "depends_on":
                    continue
                c = counts[(key, variant)]
                v, nfx, nex = classify(ids, fixtures, key_fixtures)
                c.update({"verdict": v, "fx": nfx, "ex": nex})
                c["n"] += 1
                c["files"].add((r["repo"], r["path"]))
                c["repos"].add(r["repo"])
                repo_verdict[r["repo"]][v] += 1
        label = "Headline sample (at most ten files per repository)" if sample == "headline" else "All fetched files"
        lines += [f"## {label}", "", f"Files {files} (YAML not parsed: {errors}), repositories {len(repo_set)}, services {services}.", "", "| Key | Variant | Occurrences | Files | Repositories | Fixtures (exact) | Verdict |", "|---|---|---|---|---|---|---|"]
        by_verdict, by_key = collections.Counter(), collections.defaultdict(collections.Counter)
        for (key, variant), c in sorted(counts.items()):
            lines.append(f"| {key} | {variant} | {c['n']} | {len(c['files'])} | {len(c['repos'])} | {c['ex']}/{c['fx']} | {c['verdict']} |")
            by_verdict[c["verdict"]] += c["n"]
            by_key[key][c["verdict"]] += c["n"]
        total = sum(by_verdict.values())
        weighted = collections.Counter()
        for counter in repo_verdict.values():
            for k, v in counter.items():
                weighted[k] += v / sum(counter.values())
        lines += ["", "Occurrences by verdict (excluding `depends_on`, which is not in the key list):", "", "| Verdict | Occurrences | Repository-weighted share |", "|---|---|---|", *[f"| {k} | {pct(v, total)} | {100 * weighted[k] / len(repo_verdict):.1f}% |" for k, v in by_verdict.most_common()], "",
                  "Per key:", "", "| Key | Occurrences | Verdicts |", "|---|---|---|", *[f"| {k} | {sum(c.values())} | " + "; ".join(f"{a} {b}" for a, b in c.most_common()) + " |" for k, c in sorted(by_key.items())], ""]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(l for l in lines if not l.startswith("| ") or "Verdict" in l)[:3000])


if __name__ == "__main__":
    main()
