"""Public OT corpus (P2) selection for the evaluation of the factsheet tool.

    python search.py discover   repository search by OT and IIoT topics and keywords -> candidates.json, search_log.json
    python search.py scan       Compose files of every qualifying candidate at the default-branch head -> compose_scan.json
    python search.py select     seeded order of qualifying repositories (60 proposed + 15 reserves) -> selection_proposal.json, vetting_table.md
    python search.py finalise   applies the author's vetoes (vetoes.txt), fills from the reserves, splits by repository, caps files -> selection_record.json, selection.md

The GitHub token is read from the environment variable GITHUB_TOKEN or the user-level Windows variable of the same name.
It is only used in request headers and is never printed, logged, or stored.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://api.github.com"
SEED = "p2-v1"
TARGET = 60
RESERVES = 15
FILE_CAP = 10
DEV_SHARE = 1 / 3
OWNER_CAP = 2
MONTHS = 12

TOPIC_QUERIES = [
    "iiot", "industrial-iot", "scada", "opc-ua", "modbus", "industry-4-0", "industry40", "plc", "industrial-automation",
    "industrial-control-systems", "ics-security", "digital-twin", "asset-administration-shell", "bacnet", "dnp3", "iec61850", "iec-61850",
    "profinet", "fieldbus", "mqtt-sparkplug", "ot-security",
]
TEXT_QUERIES = [
    "SCADA docker compose in:readme",
    "OPC UA docker compose in:readme",
    "Modbus docker compose in:readme",
    "industrial IoT docker compose in:readme",
    "industrial edge docker compose in:readme",
    "ICS honeypot docker in:readme",
    "OT cyber range docker in:readme",
    "PLC simulator docker compose in:readme",
]
NAMED_PILOTS = [
    "edgexfoundry/edgex-compose", "eclipse-basyx/basyx-java-server-sdk", "apache/streampipes", "riclolsen/json-scada",
    "arrowhead-f/core-java-spring", "apache/plc4x", "eclipse-ditto/ditto", "mushorg/conpot",
]
OT_PATTERN = re.compile(
    r"iiot|industrial|scada|opc[- ]?ua|modbus|\bplc\b|profinet|\bics\b|industry[ -]?4|manufactur|automation|asset administration shell|"
    r"digital twin|\bot security\b|honeypot|bacnet|dnp3|iec[ -]?61850|iec[ -]?104|fieldbus|canopen|ethercat|edgex|sparkplug",
    re.I,
)
COMPOSE_PATTERN = re.compile(r"(^|/)(docker-)?compose([._-][\w.-]*)?\.ya?ml$", re.I)
EXCLUDED_SEGMENTS = {"node_modules", "vendor", ".git"}
AUTHOR_INCLUDES = {"eclipse-basyx/basyx-java-server-sdk": "author exception 2026-12-18: Asset Administration Shell project without OT keywords in name, description, or topics"}


def token() -> str:
    value = os.environ.get("GITHUB_TOKEN")
    if not value and sys.platform == "win32":
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            try:
                value = winreg.QueryValueEx(key, "GITHUB_TOKEN")[0]
            except FileNotFoundError:
                value = None
    if not value:
        raise SystemExit("GITHUB_TOKEN is not set")
    return value


class Client:
    def __init__(self) -> None:
        self.headers = {"Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "thesis-corpus-selection"}
        self.requests = 0

    def get(self, path: str, params: dict | None = None):
        url = API + path + (("?" + urllib.parse.urlencode(params)) if params else "")
        for attempt in range(6):
            request = urllib.request.Request(url, headers=self.headers)
            try:
                with urllib.request.urlopen(request, timeout=60) as response:
                    self.requests += 1
                    remaining = int(response.headers.get("X-RateLimit-Remaining", "1"))
                    reset = int(response.headers.get("X-RateLimit-Reset", "0"))
                    body = json.loads(response.read())
                    if path.startswith("/search") and remaining <= 1:
                        time.sleep(max(1, reset - time.time()) + 1)
                    return body
            except urllib.error.HTTPError as error:
                if error.code in (403, 429):
                    reset = int(error.headers.get("X-RateLimit-Reset", "0"))
                    time.sleep(min(max(5, reset - time.time() + 2), 70))
                    continue
                if error.code in (404, 409, 451):
                    return None
                if error.code >= 500:
                    time.sleep(2 ** attempt)
                    continue
                raise
        raise SystemExit(f"giving up on {path}")


def slim(item: dict) -> dict:
    return {
        "full_name": item["full_name"],
        "owner": item["owner"]["login"],
        "html_url": item["html_url"],
        "stars": item["stargazers_count"],
        "pushed_at": item["pushed_at"],
        "license": (item.get("license") or {}).get("spdx_id"),
        "fork": item["fork"],
        "archived": item["archived"],
        "default_branch": item["default_branch"],
        "topics": item.get("topics", []),
        "description": item.get("description") or "",
    }


def discover() -> None:
    client = Client()
    today = dt.date.today()
    cutoff = (today - dt.timedelta(days=round(MONTHS * 30.44))).isoformat()
    base = f"fork:false archived:false is:public pushed:>={cutoff}"
    queries = [(f"topic:{t} {base}", "topic") for t in TOPIC_QUERIES] + [(f"{t} {base}", "text") for t in TEXT_QUERIES]
    candidates, log = {}, []
    for query, kind in queries:
        retrieved, total = 0, None
        for page in (1, 2, 3):
            body = client.get("/search/repositories", {"q": query, "sort": "stars", "order": "desc", "per_page": 100, "page": page})
            if not body:
                break
            total = body["total_count"]
            for item in body["items"]:
                entry = candidates.setdefault(item["full_name"], slim(item))
                entry["matched_queries"] = entry.get("matched_queries", []) + [query]
            retrieved += len(body["items"])
            if len(body["items"]) < 100:
                break
        log.append({"query": query, "kind": kind, "total_count": total, "retrieved": retrieved})
        print(f"{retrieved:4d}/{total}  {query[:60]}")
    for name in NAMED_PILOTS:
        item = client.get(f"/repos/{name}")
        if item and name not in candidates:
            candidates[name] = {**slim(item), "matched_queries": ["named pilot candidate"]}
        elif item:
            candidates[name]["matched_queries"].append("named pilot candidate")
        log.append({"query": f"named pilot candidate {name}", "kind": "named", "found": bool(item)})
    HERE.joinpath("search_log.json").write_text(json.dumps({"search_date": today.isoformat(), "pushed_since": cutoff, "queries": log, "requests": client.requests}, indent=1), encoding="utf-8", newline="\n")
    HERE.joinpath("candidates.json").write_text(json.dumps(candidates, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(len(candidates), "distinct candidates;", client.requests, "requests")


def exclusion_reason(c: dict) -> str | None:
    if re.search(r"siemens", c["full_name"], re.I):
        return "organisation of the case study platform"
    if c["fork"]:
        return "fork"
    if c["archived"]:
        return "archived"
    if not c["license"] or c["license"] == "NOASSERTION":
        return "no licence reported by GitHub"
    text = " ".join([c["full_name"], c["description"], " ".join(c["topics"])])
    if not OT_PATTERN.search(text) and c["full_name"] not in AUTHOR_INCLUDES:
        return "no explicit OT or IIoT keyword in name, description, or topics"
    return None


def scan(only: list[str] | None = None) -> None:
    client = Client()
    candidates = json.loads(HERE.joinpath("candidates.json").read_text(encoding="utf-8"))
    scanned = json.loads(HERE.joinpath("compose_scan.json").read_text(encoding="utf-8")) if only else {}
    reasons = collections.Counter()
    for name, c in sorted(candidates.items()):
        if only and name not in only:
            continue
        reason = exclusion_reason(c)
        if reason:
            reasons[reason] += 1
            scanned[name] = {"excluded": reason}
            continue
        commit = client.get(f"/repos/{name}/commits/{c['default_branch']}")
        if not commit:
            scanned[name] = {"excluded": "default branch not readable"}
            reasons["default branch not readable"] += 1
            continue
        tree = client.get(f"/repos/{name}/git/trees/{commit['sha']}", {"recursive": "1"})
        files = []
        for entry in (tree or {}).get("tree", []):
            path = entry["path"]
            if entry["type"] == "blob" and COMPOSE_PATTERN.search(path) and not (set(path.split("/")) & EXCLUDED_SEGMENTS):
                files.append({"path": path, "blob_sha": entry["sha"], "size": entry.get("size")})
        info = {"revision": commit["sha"], "revision_date": commit["commit"]["committer"]["date"], "tree_truncated": bool((tree or {}).get("truncated")), "compose_files": files}
        if not files:
            info["excluded"] = "no Compose file at the head revision"
            reasons[info["excluded"]] += 1
        scanned[name] = info
    HERE.joinpath("compose_scan.json").write_text(json.dumps(scanned, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    qualifying = sum(1 for v in scanned.values() if "excluded" not in v)
    print(dict(reasons), "| qualifying:", qualifying, "| requests:", client.requests)


def ordered_selection(candidates: dict, scanned: dict) -> tuple[list[str], list[str], list[tuple[str, str]], list[str]]:
    """Seeded order of qualifying repositories: named pilots first, then a seeded shuffle; owner cap and template-family check."""
    rng = random.Random(SEED)
    pool = sorted(n for n, s in scanned.items() if "excluded" not in s)
    pilots = [n for n in NAMED_PILOTS if n in pool]
    others = [n for n in pool if n not in pilots]
    rng.shuffle(others)
    ordered, owners, seen_blobs, skipped = [], collections.Counter(), set(), []

    def blobs(n):
        return {f["blob_sha"] for f in scanned[n]["compose_files"]}

    for name in pilots + others:
        if len(ordered) >= TARGET + RESERVES:
            break
        owner = candidates[name]["owner"]
        if owners[owner] >= OWNER_CAP:
            skipped.append((name, f"owner already has {OWNER_CAP} selected repositories"))
            continue
        if blobs(name) <= seen_blobs:
            skipped.append((name, "all Compose files are identical (same blob) to files of selected repositories (template family)"))
            continue
        ordered.append(name)
        owners[owner] += 1
        seen_blobs |= blobs(name)
    return ordered, pilots, skipped, pool


def select() -> None:
    candidates = json.loads(HERE.joinpath("candidates.json").read_text(encoding="utf-8"))
    scanned = json.loads(HERE.joinpath("compose_scan.json").read_text(encoding="utf-8"))
    ordered, pilots, skipped, pool = ordered_selection(candidates, scanned)
    proposal = {"seed": SEED, "target": TARGET, "reserves": RESERVES, "ordered": ordered, "named_pilots_in_pool": pilots}
    HERE.joinpath("selection_proposal.json").write_text(json.dumps(proposal, indent=1), encoding="utf-8", newline="\n")
    lines = [
        "# Pre-Screened Table for the Author's Veto", "",
        f"The first {TARGET} rows are the proposed corpus, the following {RESERVES} rows are reserves that replace vetoed repositories in this order. Matched terms are the OT or IIoT keywords found in name, description, and topics. Veto a repository that is not an OT or IIoT project (enter the repository name in `vetoes.txt`, one per line).", "",
        "| # | Repository | Role | Licence | Stars | Compose files | Matched terms | Topics | Description |", "|---|---|---|---|---|---|---|---|---|",
    ]
    for i, name in enumerate(ordered, start=1):
        c = candidates[name]
        text = " ".join([c["full_name"], c["description"], " ".join(c["topics"])])
        terms = sorted({m.lower() for m in OT_PATTERN.findall(text)})
        desc = c["description"].replace("|", "/").replace("\n", " ")[:120]
        role = ("proposed" if i <= TARGET else "reserve") + (", named pilot" if name in pilots else "")
        lines.append(f"| {i} | {name} | {role} | {c['license']} | {c['stars']} | {len(scanned[name]['compose_files'])} | {', '.join(terms)} | {', '.join(c['topics'][:6])} | {desc} |")
    HERE.joinpath("vetting_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(pool)} qualifying; {len(ordered)} ordered ({TARGET} proposed + {RESERVES} reserves); pilots in pool: {pilots}")


def finalise() -> None:
    candidates = json.loads(HERE.joinpath("candidates.json").read_text(encoding="utf-8"))
    scanned = json.loads(HERE.joinpath("compose_scan.json").read_text(encoding="utf-8"))
    log = json.loads(HERE.joinpath("search_log.json").read_text(encoding="utf-8"))
    proposal = json.loads(HERE.joinpath("selection_proposal.json").read_text(encoding="utf-8"))
    veto_file = HERE / "vetoes.txt"
    vetoes = {l.strip() for l in veto_file.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")} if veto_file.exists() else set()
    unknown = vetoes - set(proposal["ordered"])
    if unknown:
        raise SystemExit(f"vetoed names not in the proposal: {sorted(unknown)}")
    pilots = proposal["named_pilots_in_pool"]
    _, _, skipped, pool = ordered_selection(candidates, scanned)
    chosen = [n for n in proposal["ordered"] if n not in vetoes][:TARGET]
    rng = random.Random(SEED + ":split")
    dev_count = round(len(chosen) * DEV_SHARE)
    dev = [n for n in chosen if n in pilots][:dev_count]
    rest = [n for n in chosen if n not in dev]
    rng.shuffle(rest)
    dev += rest[: dev_count - len(dev)]
    record = {
        "seed": SEED,
        "search_date": log["search_date"],
        "pushed_since": log["pushed_since"],
        "parameters": {"target_repositories": TARGET, "licence": "reported by GitHub, none excluded", "recency_months": MONTHS, "owner_cap": OWNER_CAP, "development_share": "one third by repository", "headline_file_cap_per_repository": FILE_CAP, "vetoed_by_author": sorted(vetoes)},
        "counts": {"candidates": len(candidates), "qualifying": len(pool), "selected": len(chosen), "development": len(dev), "held_out": len(chosen) - len(dev)},
        "repositories": {},
        "not_selected_after_qualifying": {n: r for n, r in skipped},
    }
    for name in sorted(chosen):
        c, s = candidates[name], scanned[name]
        files = sorted(s["compose_files"], key=lambda f: f["path"])
        headline = sorted(random.Random(f"{SEED}:files:{name}").sample(files, min(FILE_CAP, len(files))), key=lambda f: f["path"])
        record["repositories"][name] = {
            "set": "development" if name in dev else "held-out",
            "named_pilot_candidate": name in pilots,
            "url": c["html_url"], "license": c["license"], "stars": c["stars"], "pushed_at": c["pushed_at"], "topics": c["topics"], "description": c["description"],
            "revision": s["revision"], "revision_date": s["revision_date"], "tree_truncated": s["tree_truncated"],
            "compose_files": files, "headline_files": [f["path"] for f in headline],
        }
    HERE.joinpath("selection_record.json").write_text(json.dumps(record, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    exclusions = collections.Counter(s.get("excluded", "") for s in scanned.values())
    lines = [
        "# Public OT Corpus (P2): Selection Record", "",
        f"Search date {log['search_date']}, repositories pushed since {log['pushed_since']}, seed `{SEED}`. Only repositories, revisions, licences, and Compose file paths are recorded; no file contents.", "",
        "## Counts", "", f"- Distinct candidates from {len(log['queries'])} queries: {len(candidates)}",
        *[f"- Excluded: {reason or 'qualifying'}: {n}" for reason, n in exclusions.most_common()],
        f"- Qualifying after the Compose scan: {len(pool)}; selected: {len(chosen)} (development {len(dev)}, held-out {len(chosen) - len(dev)}); skipped after qualifying: {len(skipped)}", "",
        "## Selected Repositories", "", "Compose files: all files at the revision (files in the headline sample of at most " + str(FILE_CAP) + " per repository).", "", "| Repository | Set | Licence | Stars | Compose files | Revision | Named pilot |", "|---|---|---|---|---|---|---|",
    ]
    for name in sorted(chosen, key=lambda n: (n not in dev, n)):
        r = record["repositories"][name]
        lines.append(f"| {name} | {r['set']} | {r['license']} | {r['stars']} | {len(r['compose_files'])} ({len(r['headline_files'])}) | `{r['revision'][:10]}` | {'yes' if r['named_pilot_candidate'] else ''} |")
    lines += ["", "Named pilot candidates that did not qualify: " + (", ".join(f"{n} ({scanned.get(n, {}).get('excluded', 'not found')})" for n in NAMED_PILOTS if n not in pilots) or "none"), ""]
    HERE.joinpath("selection.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(record["counts"], "| pilots qualifying:", pilots)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["discover", "scan", "select", "finalise"])
    parser.add_argument("--only", nargs="*", help="scan only these repositories and merge into compose_scan.json")
    args = parser.parse_args()
    if args.command == "scan":
        scan(args.only)
    else:
        {"discover": discover, "select": select, "finalise": finalise}[args.command]()
