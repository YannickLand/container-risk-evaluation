"""Evidence for predictions 4, 5, 9, and 10 of Card Q3.1: expected and reported traits of the fixtures that exercise the keys named in each prediction.

    python m31_predictions.py

Capability traits of the default set and the image identity trait (pattern P01) are left out of the comparison.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CAPS = {"AUDIT_WRITE", "CHOWN", "DAC_OVERRIDE", "FOWNER", "FSETID", "KILL", "MKNOD", "NET_BIND_SERVICE", "NET_RAW", "SETFCAP", "SETGID", "SETPCAP", "SETUID", "SYS_CHROOT"}

GROUPS = {
    "4 host address of a published port": ["ports-short-mapping", "ports-short-host-ipv4", "ports-short-host-ipv4-range", "ports-short-host-ipv6-brackets", "ports-short-host-ipv6-plain", "ports-long-host-mode"],
    "5 keys expected to give no trait": ["cgroup-parent", "ipc-shareable", "ipc-service", "userns-host", "security-bare", "security-disabled", "device-paths", "device-cdi", "sysctls-map", "tmpfs-scalar", "tmpfs-list", "image-digest"],
    "9 definitions and keys not modelled": ["top-volume-driver", "volumes-from-service", "volumes-from-container", "secrets-file-short", "configs-file-short", "uts-host", "extra-hosts-equals", "top-network-ipam", "top-network-driver-opts", "top-network-driver-host", "top-network-driver-none"],
    "10 network attributes": ["networks-internal-true", "networks-internal-false", "networks-external", "networks-external-false", "top-network-driver-macvlan", "top-network-driver-ipvlan", "network-mode-none", "network-mode-host"],
}


def trim(traits) -> list[str]:
    out = []
    for t in sorted(traits):
        if t == "container_image_name":
            continue
        m = re.fullmatch(r"cap_add_CAP_(\w+)", t)
        if m and m.group(1) in DEFAULT_CAPS:
            continue
        out.append(t)
    return out


def tool_traits(entry, service: str) -> list[str]:
    return entry.get("traits_by_service", {}).get(service, [])


def probe_cgroup_parent_host() -> str:
    import subprocess
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "cg.yml").write_text("services:\n  app:\n    image: alpine:3.20\n    cgroup_parent: host\n", encoding="utf-8")
        run = subprocess.run(["docker", "run", "--rm", "-e", "PYTHONUTF8=1", "-v", f"{d}:/p:ro", "thesis-factsheet-example:c4936bd", "sh", "-c", "cd /app && python -c 'from factsheet.cli import cli; cli()' extract-traits /p/cg.yml --pretty"], capture_output=True, text=True, encoding="utf-8")
    ids = sorted({t["id"] for traits in json.loads(run.stdout).values() for t in traits}) if run.returncode == 0 else []
    return ", ".join(f"`{t}`" for t in trim(ids)) or "-"


def main() -> None:
    oracle = {c["id"]: c for c in json.loads((HERE / "oracle" / "expected_traits.json").read_text(encoding="utf-8"))}
    raw = json.loads((HERE / "results" / "m31b_raw_tool_output.json").read_text(encoding="utf-8"))
    lines = ["# Card Q3.1 predictions 4, 5, 9, 10: fixture evidence", ""]
    for group, ids in GROUPS.items():
        lines += [f"## Prediction {group}", "", "| Fixture | Expected (without image and default capabilities) | Reported |", "|---|---|---|"]
        for i in ids:
            if i not in oracle or i not in raw:
                lines.append(f"| {i} | not available | |")
                continue
            lines.append(f"| `{i}` | {', '.join(f'`{t}`' for t in trim(oracle[i]['expected_traits'])) or '-'} | {', '.join(f'`{t}`' for t in trim(tool_traits(raw[i], oracle[i]['service']))) or '-'} |")
        lines.append("")
    lines += ["## Probe for prediction 5: `cgroup_parent: host`", "", f"The oracle fixture uses an ordinary parent path and gives no trait. A service with `cgroup_parent: host` (alpine image, nothing else) is reported with: {probe_cgroup_parent_host()}.", ""]
    (HERE / "results" / "m31_predictions.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
