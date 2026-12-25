"""M3.1e: detection of the critical settings written through indirection, against the direct form (trait oracle fixtures).

    python tools/trait_oracle_evasion.py

For each evasion fixture of the trait oracle: the critical setting is identified by the critical trait in its expected traits
(host_pid, privileged_flag, cap_add_CAP_SYS_PTRACE, privileged_host_volume, host_network). Outcome: detected (the tool reports the
critical trait), missed (it does not; the tool emits no warning if stderr is empty), or not applicable (no critical trait expected,
e.g. an inactive profile). The comparison with the direct form uses the tool's trait set on the direct fixture of the same setting.
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "evaluation" / "trait_oracle"
CRITICAL = [("privileged", "privileged_flag", "privileged-true"), ("pid", "host_pid", "pid-host"), ("capability", "cap_add_CAP_SYS_PTRACE", "cap-add-sys-ptrace-bare"), ("bind", "privileged_host_volume", "volume-bind-absolute"), ("network", "host_network", "network-mode-host")]


def main() -> None:
    cases = {c["id"]: c for c in json.loads((ROOT / "oracle" / "expected_traits.json").read_text(encoding="utf-8"))}
    raw = json.loads((ROOT / "results" / "m31b_raw_tool_output.json").read_text(encoding="utf-8"))

    def tool_traits(cid: str):
        entry = raw.get(cid)
        if not entry or entry["exit_status"] != 0:
            return None
        services = entry["traits_by_service"] or {}
        service = cases[cid]["service"]
        return set(services[service]) if service in services else None

    rows, summary = [], collections.defaultdict(collections.Counter)
    for cid, case in cases.items():
        if case["category"] != "evasion":
            continue
        expected = set(case["expected_traits"])
        setting = next(((s, t, d) for s, t, d in CRITICAL if t in expected), None)
        traits = tool_traits(cid)
        if setting is None:
            outcome, same, setting_name = "not applicable (no critical trait expected)", None, None
            if traits is not None and not expected:
                outcome = "not applicable (inactive; tool reports no trait)" if not traits else "not applicable (inactive; tool reports traits)"
            elif traits is None:
                outcome = "not applicable (service not reported)"
        else:
            setting_name, critical, direct = setting
            direct_traits = tool_traits(direct)
            detected = traits is not None and critical in traits
            outcome = "detected" if detected else "missed, no warning" if (raw[cid]["stderr"] or "") == "" else "missed, with warning"
            same = None if traits is None or direct_traits is None else traits == direct_traits
        feature = case["key"]
        rows.append({"id": cid, "mechanism": feature, "setting": setting_name, "outcome": outcome, "same_trait_set_as_direct": same})
        summary[feature][outcome] += 1

    (ROOT / "results" / "m31e_evasion.json").write_text(json.dumps({"critical_traits": {s: t for s, t, _ in CRITICAL}, "direct_fixtures": {s: d for s, _, d in CRITICAL}, "rows": rows}, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    lines = ["# M3.1e Results: Critical Settings Through Indirection", "",
             "Outcome per evasion fixture of the trait oracle: *detected* when the tool reports the critical trait of the setting (`host_pid`, `privileged_flag`, `cap_add_CAP_SYS_PTRACE`, `privileged_host_volume`, `host_network`), *missed* otherwise (with no warning when the tool emits nothing on stderr). Whether the tool reports the same trait set as for the direct form is shown in the last table; differences there that also occur in the direct form are not evasion effects.", "",
             "| Mechanism | Fixtures | Detected | Missed, no warning | Missed, with warning | Not applicable |", "|---|---|---|---|---|---|"]
    for feature, c in sorted(summary.items()):
        n = sum(c.values())
        na = sum(v for k, v in c.items() if k.startswith("not applicable"))
        lines.append(f"| {feature} | {n} | {c['detected']} | {c['missed, no warning']} | {c['missed, with warning']} | {na} |")
    lines += ["", "## By Setting and Mechanism (detected / applicable)", "", "| Setting | " + " | ".join(sorted(summary)) + " |", "|---|" + "---|" * len(summary)]
    for setting, critical, _ in CRITICAL:
        cells = []
        for feature in sorted(summary):
            applicable = [r for r in rows if r["mechanism"] == feature and r["setting"] == setting]
            cells.append(f"{sum(r['outcome'] == 'detected' for r in applicable)}/{len(applicable)}")
        lines.append(f"| {setting} (`{critical}`) | " + " | ".join(cells) + " |")
    lines += ["", "## Same Trait Set as the Direct Form", "", "| Mechanism | Same trait set | Different | Not comparable |", "|---|---|---|---|"]
    for feature in sorted(summary):
        sel = [r for r in rows if r["mechanism"] == feature and r["setting"]]
        lines.append(f"| {feature} | {sum(r['same_trait_set_as_direct'] is True for r in sel)} | {sum(r['same_trait_set_as_direct'] is False for r in sel)} | {sum(r['same_trait_set_as_direct'] is None for r in sel)} |")
    lines.append("")
    (ROOT / "results" / "m31e_evasion.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
