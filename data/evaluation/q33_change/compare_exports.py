"""Compares a regenerated JSON-LD export with the shipped export at the triple level (M3.3d Stage B).

    python compare_exports.py --regenerated FILE --shipped FILE [--out FILE]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rdflib import Graph


def triples(path: Path) -> set:
    graph = Graph()
    graph.parse(path, format="json-ld")
    return {(str(s), str(p), str(o) if not hasattr(o, "datatype") or o.datatype is None else f"{o}^^{o.datatype}") for s, p, o in graph}


def main(regenerated: Path, shipped: Path, out: Path | None) -> None:
    a, b = triples(regenerated), triples(shipped)
    only_a, only_b = sorted(a - b), sorted(b - a)
    result = {"regenerated_triples": len(a), "shipped_triples": len(b), "common": len(a & b), "only_regenerated": len(only_a), "only_shipped": len(only_b), "equal": not only_a and not only_b,
              "examples_only_regenerated": only_a[:15], "examples_only_shipped": only_b[:15]}
    text = json.dumps(result, indent=1)
    if out:
        out.write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--regenerated", type=Path, required=True)
    parser.add_argument("--shipped", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    main(a.regenerated, a.shipped, a.out)
