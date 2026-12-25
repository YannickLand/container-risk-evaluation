from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

DECISION_RELEVANT_PLACEHOLDER = None

PATTERNS = {
    "P01": ("Image identity trait never reported", "The oracle expects `container_image_name` for every active service with an image (R4); the tool never reports it.", "B: in the ontology, not in the snapshot", "design scope: the trait is not consumed by the knowledge base"),
    "P02": ("No capability expansion for `privileged: true` and `cap_add: ALL`", "The oracle expects every capability trait of the engine's capability list (R1, D55); the tool reports no per-capability traits for the expansion, so capability preconditions of attack techniques (`CAP_SYS_ADMIN`, `CAP_NET_ADMIN`, `CAP_SYS_PTRACE`, `CAP_SYS_MODULE`) are not met by privileged containers.", "C: extraction", "to be adjudicated: tool defect if the tool is meant to represent effective capabilities, design scope if `privileged_flag` and `cap_add_ALL` are meant to carry this meaning"),
    "P03": ("`include` not resolved", "The oracle expects the traits of the included service; the tool reports no service and no warning.", "D: robustness", "robustness limit; documented as such if the thesis states that composition features are out of scope"),
    "P04": ("`extends` not resolved", "The oracle expects the traits of the extended settings; the tool reports only the settings written in the service.", "D: robustness", "robustness limit"),
    "P05": ("Interpolation not resolved", "The oracle expects the traits of the interpolated value; the tool misses them, and for capability values reports malformed trait identifiers built from the unresolved text.", "D: robustness", "robustness limit; the malformed identifiers are a misreading and a separate defect"),
    "P06": ("Profiles ignored", "The oracle expects no traits for a service in an inactive profile; the tool reports the traits of the service.", "D: robustness", "robustness limit"),
    "P07": ("Relative, `~`, and `..` bind sources", "The oracle (R5) expects `privileged_host_volume` for `..` and `~` sources and no volume trait for `./` sources; the tool reports `named_volume` for relative sources and no `privileged_host_volume` for `..` and `~` sources.", "C: extraction", "tool defect (misreading of a bind source as a named volume); the `..` and `~` rule itself is an author ruling"),
    "P08": ("Bind-type named volume with a host path", "The oracle expects `privileged_host_volume` (and `named_volume`) for a top-level volume with bind-type driver options; the tool does not use the top-level volume definition.", "C: extraction", "tool defect or design scope; prediction 9 of Card Q3.1 expected this"),
    "P09": ("`volumes_from` donor mounts", "The oracle inherits the donor's mounts (D23); the tool does not follow `volumes_from`.", "C: extraction", "contested oracle choice; to be adjudicated"),
    "P10": ("Namespace and volume donors as `depends_on`", "The oracle reports `depends_on` for `pid`, `ipc`, `network_mode`, and `volumes_from` references to other services or containers (D24); the tool reports it only for the `depends_on` key.", "C: extraction", "contested oracle choice (broad reading of the trait description); to be adjudicated"),
    "P11": ("Host and bridge network modes are not external", "The oracle (R2, defensive rule) expects `external_network` for every attachment not marked internal, including `network_mode: host`, `bridge`, and `service:`/`container:` donors; the tool reports `host_network` without `external_network`.", "C: extraction, or ontology semantics", "to be adjudicated: tool defect under the defensive rule, or design scope if `host_network` is meant to subsume external connectivity"),
    "P12": ("Network classification of explicit internal, `none`, and mixed attachments", "The oracle expects no `external_network` for the `none` driver and `internal_network` only if all attachments are internal; the tool reports `external_network` for `none` and `internal_network` for mixed attachments.", "C: extraction", "to be adjudicated under the defensive rule (R2)"),
    "P13": ("User classification", "The oracle (R3) expects `non-root_user` only for an explicit UID above zero; the tool reports it for `root` with a group and for an unverifiable name.", "C: extraction", "tool defect for `root` with a group (misreading UID 0); the unverifiable name follows the author's ruling R3"),
    "P14": ("Privileged ports", "The oracle (D25, D26) classifies by the host binding and, for ranges, only if all candidates are below 1024; the tool classifies by the container target and does not handle ranges.", "C: extraction", "contested oracle choice (D25/D26 confirmed by the author); to be adjudicated"),
    "P15": ("Internal port with published ports", "The oracle (D28) does not report `internal_port` when a port is published; the tool reports it.", "C: extraction", "contested oracle choice; to be adjudicated"),
    "P16": ("Layer 2 network for `ipvlan` in L3 mode", "The oracle (D32, confirmed) reports `layer2_network` only for macvlan and `ipvlan_mode: l2`; the tool reports it for `ipvlan` in L3 mode.", "C: extraction", "tool defect under the confirmed oracle choice"),
    "P17": ("Tool traits outside the ontology vocabulary", "The tool reports per-capability `cap_drop_<NAME>` traits and `unprivileged_port`, which the vocabulary does not contain.", "B: outside the ontology", "informational: tool extension beyond the vocabulary, not consumed"),
    "P18": ("Network donors not followed", "The oracle (D33) lets a service that uses `network_mode: service:<name>` or `container:<name>` inherit the donor's host network classification; the tool does not follow the donor.", "C: extraction", "contested oracle choice; to be adjudicated"),
    "P99": ("Unassigned", "Deviation not covered by a pattern rule.", "?", "?"),
}


def assign(case_id: str, key: str, trait: str, direction: str) -> str:
    if trait == "container_image_name":
        return "P01"
    if case_id.startswith("include-"):
        return "P03"
    if case_id.startswith("extends-"):
        return "P04"
    if case_id.startswith("interpolation-") or case_id == "anchor-interpolation":
        return "P05"
    if case_id.startswith("profile-"):
        return "P06"
    if trait == "depends_on":
        return "P10"
    if case_id.startswith("volumes-from"):
        return "P09"
    if case_id.startswith("top-volume"):
        return "P08"
    if trait in ("named_volume", "privileged_host_volume"):
        return "P07"
    if trait == "non-root_user":
        return "P13"
    if trait == "privileged_port":
        return "P14"
    if trait == "internal_port":
        return "P15"
    if trait == "layer2_network":
        return "P16"
    if trait == "external_network" and direction == "missed":
        return "P11"
    if trait in ("external_network", "internal_network"):
        return "P12"
    if trait.startswith("cap_add_CAP_"):
        return "P02"
    if trait == "host_network" and case_id.startswith("network-mode-"):
        return "P18"
    return "P99"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--oracle", type=Path, required=True)
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--adjudications", type=Path, default=None)
    args = parser.parse_args()
    adjudications = (
        json.loads(args.adjudications.read_text(encoding="utf-8"))["patterns"] if args.adjudications else {}
    )
    data = json.loads(args.results.read_text(encoding="utf-8"))
    cases = {c["id"]: c for c in json.loads((args.oracle / "expected_traits.json").read_text(encoding="utf-8"))}
    raw = json.loads(args.raw.read_text(encoding="utf-8"))
    relevant = set(data["summary"]["decision_relevant_traits"])

    pairs = collections.defaultdict(list)
    for cid, record in data["cases"].items():
        if "missed" not in record:
            continue
        for trait in record["missed"]:
            pairs[assign(cid, record["key"], trait, "missed")].append((cid, trait, "missed"))
        for trait in record["spurious"]:
            pairs[assign(cid, record["key"], trait, "spurious")].append((cid, trait, "spurious"))
        for trait in record["outside_vocabulary"]:
            pairs["P17"].append((cid, trait, "outside"))

    lines = [
        "# M3.1b Deviation Catalogue",
        "",
        "Each deviation of the tool from the oracle (a missed or spurious trait in a fixture) is assigned to one pattern. The assignment is by rule (fixture family and trait); the cause column is a hypothesis from the observed output, not a diagnosis of the tool code.",
        "",
        "| Pattern | Title | Fixtures | Deviations | Decision-relevant | Proposed layer | Adjudication (author where given) |",
        "|---|---|---|---|---|---|---|",
    ]
    for pid in sorted(PATTERNS):
        if pid not in pairs:
            continue
        items = pairs[pid]
        fixtures = {i for i, _, _ in items}
        dr = sum(1 for _, t, d in items if t in relevant and d != "outside")
        title, _, layer, adjudication = PATTERNS[pid]
        lines.append(f"| {pid} | {title} | {len(fixtures)} | {len(items)} | {dr} | {layer} | {adjudications[pid]['decision'] if pid in adjudications else adjudication} |")
    lines.append("")
    if adjudications:
        tally = collections.Counter(adjudications[p]["decision"] for p in adjudications if p in pairs)
        lines += ["Adjudications: " + "; ".join(f"{k} {v}" for k, v in sorted(tally.items())) + ".", ""]
    for pid in sorted(PATTERNS):
        if pid not in pairs:
            continue
        items = pairs[pid]
        title, description, layer, adjudication = PATTERNS[pid]
        fixtures = sorted({i for i, _, _ in items})
        example = fixtures[0]
        record = data["cases"][example]
        observed = sorted((raw[example]["traits_by_service"] or {}).get(cases[example]["service"], []))
        interesting = sorted({t for i, t, _ in items if i == example})
        lines += [
            f"## {pid}: {title}",
            "",
            description,
            "",
            f"- Fixtures ({len(fixtures)}): " + ", ".join(f"`{f}`" for f in fixtures[:25]) + (" ..." if len(fixtures) > 25 else ""),
            f"- Example `{example}` ({cases[example]['description']}): deviating traits " + ", ".join(f"`{t}`" for t in interesting[:8]) + (" ..." if len(interesting) > 8 else "") + ".",
            f"- Proposed layer: {layer}. Proposed adjudication: {adjudication}.",
            "- Author adjudication: "
            + (
                f"**{adjudications[pid]['decision']}**" + (f" -- {adjudications[pid]['rationale']}" if adjudications[pid]["rationale"] else "")
                if pid in adjudications
                else "____"
            ),
            "",
        ]
    args.output.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print({pid: len({i for i, _, _ in v}) for pid, v in sorted(pairs.items())})


if __name__ == "__main__":
    main()
