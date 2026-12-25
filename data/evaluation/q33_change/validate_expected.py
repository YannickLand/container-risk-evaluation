"""Validates `expected.py` against the frozen trait oracle: the decision-relevant, Compose-derived expected traits per fixture.

    python validate_expected.py

Fixtures are compared on the 16 traits that `expected.py` covers, ignoring interpolation, include, extends, and profile fixtures (the replay
does not resolve them either; they are classified as unresolved). Deviations are listed; the extractor is corrected only where the oracle is right.
"""

from __future__ import annotations

import collections
import json
import re
from pathlib import Path

import yaml

from expected import TRAITS, expected_traits

ORACLE = Path(__file__).resolve().parents[1] / "trait_oracle" / "oracle"
RESULTS = Path(__file__).resolve().parent / "results"
SKIP_KEYS = {"interpolation", "include", "extends", "profiles", "extension fields"}


def main() -> None:
    cases = json.loads((ORACLE / "expected_traits.json").read_text(encoding="utf-8"))
    rows, skipped = [], collections.Counter()
    for case in cases:
        if case["category"] == "invalid" or case["key"] in SKIP_KEYS:
            skipped[case["category"] if case["category"] == "invalid" else case["key"]] += 1
            continue
        text = (ORACLE / case["compose_file"]).read_text(encoding="utf-8")
        if "${" in text or re.search(r"\$[A-Za-z_]", text):
            skipped["interpolation in file"] += 1
            continue
        try:
            document = yaml.safe_load(text)
        except yaml.YAMLError:
            skipped["yaml"] += 1
            continue
        services = document.get("services") or {}
        name = case.get("service") or next(iter(services))
        if name not in services:
            skipped["service missing"] += 1
            continue
        top = {k: v for k, v in document.items() if k in ("networks", "volumes")}
        got = expected_traits(name, services[name] or {}, services, top)
        want = {("cap_drop_all" if t == "cap_drop: ALL" else t) for t in case["expected_traits"]} & set(TRAITS)
        rows.append({"id": case["id"], "key": case["key"], "got": sorted(got), "want": sorted(want), "equal": got == want, "missing": sorted(want - got), "extra": sorted(got - want)})
    wrong = [r for r in rows if not r["equal"]]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "validate_expected.json").write_text(json.dumps({"compared": len(rows), "equal": len(rows) - len(wrong), "skipped": dict(skipped), "deviations": wrong}, indent=1), encoding="utf-8", newline="\n")
    print(f"compared {len(rows)}, equal {len(rows) - len(wrong)}, skipped {dict(skipped)}")
    for r in wrong[:60]:
        print(r["id"], "missing", r["missing"], "extra", r["extra"])


if __name__ == "__main__":
    main()
