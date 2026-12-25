"""Aggregate-only extract of the platform run (Card Q1.1, Q1.2, Q1.3, Q2.1, Q2.2, Q3.1, Q3.2): copies the summary tables of a run into the repository after a leak check.

    python platform_aggregate.py --results DIR --source DIR --out DIR

The platform files are confidential and are reported in aggregate only. The summaries written by the corpus scripts (to a directory outside the repository) are filtered:
sections that list per-file or per-repository rows and lines with examples are dropped, the wording that refers to the public corpus is replaced, and every output line is checked
against the identifiers of the platform files (service, image, container, network, volume, folder, and file names). A line that contains an identifier stops the extract; only line numbers and counts are printed.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

DROP_SECTIONS = ("Repositories", "Corpus Pilot per Repository")
DROP_LINE = re.compile(r"Counterexample|Examples? of|\(e\.g\.|`[^`]*/[^`]*\.ya?ml`|^- [^:]+: .* cites ")
FILES = {
    "pilot_held-out_summary.md": ("platform_m31a_m11a_summary.md", "Platform Files: Analysis Outcome and Repeat Stability (M3.1a, M1.1a)"),
    "m31a_warnings_held-out.md": ("platform_m31a_warnings.md", "Platform Files: Warnings (M3.1a)"),
    "key_coverage_platform.md": ("platform_m31b_key_coverage.md", "Platform Files: Key Occurrences (M3.1b, M3.1c)"),
    "variant_coverage_platform.md": ("platform_m31b_variant_coverage.md", "Platform Files: Variants by Occurrence (M3.1b)"),
    "m13b_held-out_summary.md": ("platform_m13b_summary.md", "Platform Files: Unknown Rates (M1.3b)"),
    "m12ab_held-out_summary.md": ("platform_m12ab_summary.md", "Platform Files: Traceable Rationale (M1.2a, M1.2b)"),
    "m22_tool_held-out_summary.md": ("platform_m22_summary.md", "Platform Files: Treatment Chain (M2.2a, M2.2c)"),
    "m21e_held-out_summary.md": ("platform_m21e_summary.md", "Platform Files: Context Effect (M2.1e)"),
    "m12c_held-out_summary.md": ("platform_m12c_summary.md", "Platform Files: Tool Against the Independent Calculator (M1.2c)"),
    "m32a_platform_summary.md": ("platform_m32a_summary.md", "Platform Files: Run Time (M3.2a)"),
}


def identifiers(source: Path) -> set[str]:
    found = set()
    for p in source.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".yml", ".yaml"):
            found.update({p.stem, p.parent.name})
            try:
                doc = yaml.safe_load(p.read_text(encoding="utf-8", errors="replace"))
            except yaml.YAMLError:
                continue
            if not isinstance(doc, dict):
                continue
            for key in ("services", "networks", "volumes"):
                if isinstance(doc.get(key), dict):
                    found.update(str(k) for k in doc[key])
            for service in (doc.get("services") or {}).values() if isinstance(doc.get("services"), dict) else []:
                if isinstance(service, dict):
                    image = service.get("image")
                    if isinstance(image, str):
                        found.update(re.split(r"[/:@]", image))
                    if isinstance(service.get("container_name"), str):
                        found.add(service["container_name"])
    return {i.lower() for i in found if isinstance(i, str) and len(i) >= 4}


SUBSTITUTIONS = [
    (re.compile(r"from \d+ held-out repositories at their pinned revisions \(all files, not only the headline sample\)"), "from the platform"),
    (re.compile(r" Held-out run: scripts, rules, and expected results were frozen before the files were opened\."), ""),
    (re.compile(r"Held-out corpus, all files that were analysed"), "Platform files, all files that were analysed"),
    (re.compile(r"Held-out corpus sweep"), "Platform files, sweep"),
    (re.compile(r"Held-out, headline sample"), "Platform files, all files"),
    (re.compile(r"Held-out, all files"), "Platform files, all files (repeated row)"),
    (re.compile(r"Public corpus, held-out, headline sample"), "Platform files, all files"),
    (re.compile(r"Public corpus, held-out, all files"), "Platform files, all files (repeated row)"),
    (re.compile(r"the held-out set \(final run\)"), "the platform files"),
    (re.compile(r"headline files of the held-out set"), "files of the platform"),
    (re.compile(r"\(held-out set\)"), "(platform files)"),
    (re.compile(r"Held-Out Final Run"), "Platform Files"),
]


def filter_text(text: str, title: str) -> list[str]:
    out, skipping = [], False
    lines = text.split("\n")
    for line in lines:
        if line.startswith("# "):
            out += [f"# {title}", "", "Aggregate figures for the platform files (confidential; no file, service, or image names). The evaluated image is `thesis-factsheet-example:c4936bd`; the scripts are those of the held-out run with the platform files in place of the public corpus. Every file counts as a headline file; rows that repeat the same files are marked.", ""]
            continue
        if line.startswith("## "):
            skipping = line[3:].strip() in DROP_SECTIONS
        if skipping or DROP_LINE.search(line):
            continue
        for pattern, replacement in SUBSTITUTIONS:
            line = pattern.sub(replacement, line)
        out.append(line)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    vocabulary = identifiers(a.source)
    benign = set()
    for p in Path(__file__).resolve().parent.parent.rglob("results/*.md"):
        if not p.name.startswith("platform_"):
            benign.update(re.findall(r"[a-z0-9_-]{4,}", p.read_text(encoding="utf-8", errors="replace").lower()))
    problems = 0
    written = 0
    for name, (target, title) in FILES.items():
        path = a.results / name
        if not path.exists():
            print("missing:", target)
            continue
        lines = filter_text(path.read_text(encoding="utf-8"), title)
        for number, line in enumerate(lines, 1):
            lowered = line.lower()
            hits = [i for i in vocabulary if re.search(r"(?<![a-z0-9_-])" + re.escape(i) + r"(?![a-z0-9_-])", lowered) and i not in benign]
            if hits:
                problems += 1
                print(f"{target}: line {number}: {len(hits)} identifier(s)")
        if not problems:
            (a.out / target).write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
            written += 1
    print("written", written, "files; lines with identifiers:", problems)


if __name__ == "__main__":
    main()
