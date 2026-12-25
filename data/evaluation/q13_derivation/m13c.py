"""M1.3c: evidence required per assumption (Card Q1.3). Author-judged mapping, drafted for the author's review.

    python m13c.py --risk-export F

Writes results/m13c_evidence_classes.md. Classification basis per entry: the assumption description and the standards it originates from
in the knowledge base. Roles use the stakeholder names of the thesis; "multiple" and "unknown owner" are allowed where the evidence has no single holder.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"

CLASSES = {
    "A": "Deployment descriptor (Compose file)",
    "B": "Image build definition (Dockerfile) and image metadata",
    "C": "Image scan, SBOM, or signature verification output",
    "D": "CI/CD pipeline definition and repository settings",
    "E": "Host configuration (firewall, security modules, runtime version, file system)",
    "F": "Orchestrator, management interface, or registry configuration",
    "G": "Monitoring and logging configuration",
    "H": "Secrets management configuration and secret scan results",
    "I": "Organisational document or record (policy, assessment, inventory, audit, procedure)",
}
CD, SO, SE = "Container Developers", "System Operators", "Security Experts"
# id: (evidence classes, role, derivable in principle from Compose or Dockerfile, remark)
JUDGEMENT = {
    "NET-1": ("A", CD + " or " + SO, "yes (Compose networks)", "network definitions and per-service network entries"),
    "NET-2": ("E", SO, "no", "firewall rules and network policies of the host"),
    "NET-3": ("A, E", "multiple", "no", "TLS settings sit in the application or a mesh; Compose gives no indication of encryption"),
    "NET-4": ("E, F", SO, "no", "ingress and egress rules outside the Compose file"),
    "RTS-1": ("A, B", CD, "yes (Compose `user`, Dockerfile `USER`)", "image default user is only visible in the image"),
    "RTS-2": ("A", CD, "yes (Compose `read_only`)", ""),
    "RTS-3": ("A", CD, "yes (Compose `cap_drop`, `cap_add`)", "effective set also depends on the runtime default"),
    "RTS-4": ("E", SO, "no", "`security_opt` mostly disables host-side configuration and says nothing about the host; excluded from the verifiable assumptions through traits"),
    "RTS-5": ("E", SO, "no", "see RTS-4; module must be enabled on the host"),
    "RTS-6": ("E", SO, "no", "see RTS-4; module must be enabled on the host"),
    "RTS-7": ("A", CD, "partly (vague)", "'minimal' leaves room for interpretation; arguably only the absence of volume, namespace, and device access verifies it; no detector in the evaluated tool"),
    "IMG-1": ("C", CD + " or " + SE, "no (scan output); a Dockerfile lint is an approximation", ""),
    "IMG-2": ("B", CD, "no", "there is no baseline for what makes an image 'minimal', so base-image checks were not included"),
    "IMG-3": ("C, F", "multiple", "no", "signing keys and verification policy"),
    "IMG-4": ("B", CD, "partly (Dockerfile pinning via Hadolint or similar)", "a Compose pin targets the deployed image, not necessarily the Dockerfile base image; a Dockerfile usually adjusts the base image and precedes the Compose file"),
    "IMG-5": ("D", "multiple", "no", "rebuild schedule and update records"),
    "IMG-6": ("F", SO, "no", "there is no baseline for what makes a registry 'trusted'; the registry host in `image` is visible but not its trust"),
    "CIC-1": ("D", CD + " or " + SE, "no", "several sub-properties of the pipeline"),
    "CIC-2": ("C, D", CD, "no", "SBOM artefacts of the build"),
    "CIC-3": ("D", CD, "no", "branch protection, review policy, test results"),
    "CIC-4": ("C, D", "multiple", "no", "dependency validation records"),
    "CIC-5": ("D", CD, "no", "build definition, lock files, pinned inputs"),
    "CIC-6": ("D, I", SO, "no", "environment inventory"),
    "CRM-1": ("I", SE, "no", "risk assessment reports"),
    "CRM-2": ("I", SO, "no", "asset inventory"),
    "CRM-3": ("I", SE, "no", "documented container security policies"),
    "CRM-4": ("I", SE, "no", "audit and review records"),
    "AUTH-1": ("A, F", "multiple", "no", "authentication is configured in the service or a gateway; port publishing does not affect it"),
    "AUTH-2": ("F", SO, "no", "role model of the orchestrator or management tool"),
    "AUTH-3": ("A, E", SO, "partly (default Docker socket location in Compose mounts)", "host permissions on the interface are not in Compose"),
    "HIS-1": ("E", SO, "no", "runtime version on the host"),
    "HIS-2": ("E", SO, "no", "host image and file system configuration"),
    "HIS-3": ("E, G", SO, "no", "integrity monitoring of the host"),
    "MON-1": ("A, G", CD + " or " + SO, "partly (Compose `logging` as an indication)", "the default logging driver is a daemon setting"),
    "MON-2": ("G", SO, "no", "host process monitoring"),
    "MON-3": ("G", SO, "no", "deployed runtime security tools"),
    "MON-4": ("I", SE, "no", "incident response procedures"),
    "MON-5": ("G", SO, "no", "log aggregation and protection"),
    "MON-6": ("G", SE, "no", "deployed decoys"),
    "MON-7": ("F, G", SO, "no", "audit of API calls and orchestration events"),
    "MON-8": ("G, F", SO, "no", "alert rules for registries and APIs"),
    "SCM-1": ("A, H", "multiple", "partly (Compose `secrets`, not sufficient)", "Compose `secrets` do not verify the assumption; secret scanning of the application would give more insight"),
    "SCM-2": ("H", CD, "partly (environment values in Compose)", "it is difficult to judge whether environment values are actually secrets; code needs a secret scan"),
    "SCM-3": ("E, H", SO, "no", "encryption at rest and in transit"),
    "SCM-4": ("H, I", "multiple", "no", "rotation and revocation policy and tool settings"),
}


def short_origin(identifier: str) -> str:
    if m := re.match(r"CIS_Docker_Benchmark_(.+)", identifier):
        return "CIS " + m.group(1).replace("_", ".")
    if m := re.match(r"NIST_SP_800_190_Section_(.+)", identifier):
        return "NIST SP 800-190 " + m.group(1).replace("_", ".")
    if m := re.match(r"OWASP_Docker_Security_Cheat_Sheet_(.+)", identifier):
        return "OWASP cheat sheet rule " + m.group(1)
    if m := re.match(r"OWASP_Docker_Top_10_(.+)", identifier):
        return "OWASP Top 10 " + m.group(1)
    return identifier


def main(risk_export: Path) -> None:
    graph = json.loads(risk_export.read_text(encoding="utf-8"))["@graph"]
    names = {n["@id"]: n.get("rdfs:label", n["@id"]) for n in graph if n.get("@type") == "csro:AssumptionCategory"}
    rows = []
    for node in graph:
        if node.get("@type") != "csro:ContainerSecurityAssumption":
            continue
        origins = node.get("csro:originatesFrom", [])
        origins = [origins] if isinstance(origins, dict) else origins
        rows.append((node["csro:assumptionId"], node["csro:belongsToCategory"]["@id"], node["csro:description"], [short_origin(o["@id"].split(":", 1)[1]) for o in origins]))
    order = lambda r: (r[0].split("-")[0], int(r[0].split("-")[1]))
    rows.sort(key=order)
    assert {r[0] for r in rows} == set(JUDGEMENT), set(JUDGEMENT) ^ {r[0] for r in rows}

    lines = ["# M1.3c: Evidence Required per Assumption (Author-Judged)", "",
             "The mapping is author-judged and labelled as such. Basis per entry: the assumption description and the standards it originates from in the knowledge base (the first three are shown). Several evidence classes or roles are allowed where the evidence has no single holder; the role column names the stakeholder who typically holds the evidence.", "",
             "## Evidence Classes", "", "| Class | Evidence |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in CLASSES.items()]
    lines += ["", "## Per Assumption", "", "| Assumption | Category | Description | Evidence class | Typical role | Derivable in principle from Compose or Dockerfile | Remark | Basis (origins) |", "|---|---|---|---|---|---|---|---|"]
    for key, category, description, origins in rows:
        cls, role, derivable, remark = JUDGEMENT[key]
        lines.append(f"| {key} | {names.get(category, category)} | {description} | {cls} | {role} | {derivable} | {remark} | {'; '.join(origins[:3])} |")
    per_category: dict[str, set[str]] = {}
    for key, category, *_ in rows:
        per_category.setdefault(names.get(category, category), set()).update(c.strip() for c in JUDGEMENT[key][0].split(","))
    yes = [k for k, v in JUDGEMENT.items() if v[2].startswith("yes")]
    partly = [k for k, v in JUDGEMENT.items() if v[2].startswith("partly")]
    lines += ["", "## By Category", "", "| Category | Assumptions | Evidence classes |", "|---|---|---|"]
    for category, classes in sorted(per_category.items()):
        count = sum(1 for _k, c, *_ in rows if names.get(c, c) == category)
        lines.append(f"| {category} | {count} | {', '.join(sorted(classes))} |")
    lines += ["", f"Derivable in principle from the Compose file or the Dockerfile: {len(yes)} assumptions ({', '.join(sorted(yes))}); partly derivable: {len(partly)} ({', '.join(sorted(partly))}); not derivable from these artefacts: {len(JUDGEMENT) - len(yes) - len(partly)}. The evaluated tool has a Compose detector for all {len(yes)} (NET-1, RTS-1, RTS-2, RTS-3); partly derivable assumptions have no detector, except that the tool derives IMG-1 from a Dockerfile lint result, which approximates the evidence class C (see M1.3a). Assumptions without a baseline for the property they name (IMG-2 'minimal', IMG-6 'trusted', RTS-7 'minimal') are classified as not or only partly derivable on that ground.", "",
              "## Override Entries", "",
              "- One category entry per category resolves every state of the category, including states the tool derives from the artefacts (an override takes precedence over evidence); nine entries cover all 45 assumptions. Category entries therefore encode convenience, not the evidence needed for truthful states.",
              "- To resolve only the Unknown states of a Compose-only service, one individual entry per Unknown state is needed: 42 to 44 entries per service on the development pilot (median 44) and 41 to 44 on the fixtures (see `m13b_summary.md`); 45 entries cover every assumption.",
              "- The Chapter 5 example supplies five entries (two category entries IMG and CIC, three individual entries); they set 17 of 45 states (28 remain Unknown).",
              "- Each override entry stands for evidence of the classes in the table; the number of the 40 assumptions without a working detector that name each class: " + ", ".join(f"{c} {n}" for c, n in sorted(collections.Counter(c.strip() for k, v in JUDGEMENT.items() if k not in ("NET-1", "RTS-1", "RTS-2", "RTS-3", "IMG-1") for c in v[0].split(",")).items())) + " (an assumption can name several classes).", ""]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "m13c_evidence_classes.md").write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[-14:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--risk-export", type=Path, required=True)
    main(parser.parse_args().risk_export)
