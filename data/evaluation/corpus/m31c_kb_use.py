"""M3.1c, knowledge-base side: which Dockerfile-derived trait identifiers that the tool can emit are used by the knowledge base.

    python m31c_kb_use.py

The identifiers the tool can emit are taken from the tool's rule table and its two summary traits; a Hadolint rule that is not in the table yields the open-ended
identifier `dockerfile_<rule>`. Use by the knowledge base is read from the snapshot: as a verifier of an assumption (presence or absence) and as a required trait of a technique.
"""

from __future__ import annotations
import os

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
sys.path.insert(0, str(EVAL / "q21_context"))

from common import calculator, load, snapshot_dir_default  # noqa: E402

TOOL = Path(os.environ.get("TOOL_REPO", "../container-risk-factsheet")) / "factsheet" / "dockerfile_analyzer.py"


def main() -> None:
    text = TOOL.read_text(encoding="utf-8")
    table = dict(re.findall(r'"((?:DL|SC)\d{4})": "(dockerfile_[a-z_]+)"', text))
    emitted = sorted(set(table.values()) | {"dockerfile_analyzed", "dockerfile_no_findings"})
    snapshot = load(snapshot_dir_default())
    verifiers = {}
    for assumption, a in snapshot.assumptions.items():
        for t in a.presence:
            verifiers.setdefault(t, []).append(f"{assumption} (presence)")
        for t in a.absence:
            verifiers.setdefault(t, []).append(f"{assumption} (absence)")
    required = {}
    for technique, traits in snapshot.techniques.items():
        for t in traits:
            required.setdefault(t, []).append(technique)
    kb_docker = sorted(t for t in set(verifiers) | set(required) | set(snapshot.traits) if "dockerfile" in t.lower() or t.startswith("dl"))
    used = [t for t in emitted if t in verifiers or t in required]
    referenced = [t for t in emitted if t in snapshot.traits]
    rows = []
    for t in emitted:
        rows.append(f"| `{t}` | {', '.join(sorted(k for k, v in table.items() if v == t)) or 'summary trait'} | {', '.join(verifiers.get(t, [])) or '-'} | {', '.join(sorted(r.split(':')[-1] for r in required.get(t, []))) or '-'} |")
    lines = [
        "# M3.1c Dockerfile-Derived Traits and the Knowledge Base",
        "",
        f"The tool maps {len(table)} Hadolint rules to {len(set(table.values()))} identifiers and emits two summary traits (`dockerfile_analyzed`, `dockerfile_no_findings`); any other Hadolint rule yields an open-ended identifier `dockerfile_<rule>`. Identifiers the tool can emit with a fixed name: {len(emitted)}.",
        "",
        f"Used by the knowledge base as a verifier of an assumption or as a required trait of a technique: {len(used)} of {len(emitted)} ({', '.join(f'`{t}`' for t in used) or 'none'}). Referenced anywhere in the snapshot as a trait node: {len(referenced)} of {len(emitted)}. Dockerfile-related trait identifiers in the snapshot: {', '.join(f'`{t}`' for t in kb_docker) or 'none'}.",
        "",
        "| Identifier | Hadolint rules | Verifier of | Required by techniques |",
        "|---|---|---|---|",
        *rows,
        "",
    ]
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "m31c_kb_use.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (HERE / "results" / "m31c_kb_use.json").write_text(json.dumps({"emitted": emitted, "used": used, "referenced": referenced, "kb_dockerfile_traits": kb_docker}, indent=1), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
