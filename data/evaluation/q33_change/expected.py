"""Expected decision-relevant traits of a Compose service, for the change replay (M3.3b, Card Q3.3).

Used only to derive the *expected change* between two revisions of a file, independently of the tool. It follows the author rulings R1--R6 of the
trait oracle and is validated against the frozen trait oracle (`validate_expected.py`) before use. Only the Compose-derived decision-relevant
traits are covered; values that contain unresolved interpolation make a setting `unresolved`.
"""

from __future__ import annotations

import re

DEFAULT_CAPS = {"CHOWN", "DAC_OVERRIDE", "FSETID", "FOWNER", "MKNOD", "NET_RAW", "SETGID", "SETUID", "SETFCAP", "SETPCAP", "NET_BIND_SERVICE", "SYS_CHROOT", "KILL", "AUDIT_WRITE"}
ALL_CAPS = DEFAULT_CAPS | {"AUDIT_CONTROL", "AUDIT_READ", "BLOCK_SUSPEND", "BPF", "CHECKPOINT_RESTORE", "DAC_READ_SEARCH", "IPC_LOCK", "IPC_OWNER", "LEASE", "LINUX_IMMUTABLE", "MAC_ADMIN", "MAC_OVERRIDE", "NET_ADMIN", "NET_BROADCAST", "PERFMON", "SYSLOG", "SYS_ADMIN", "SYS_BOOT", "SYS_MODULE", "SYS_NICE", "SYS_PACCT", "SYS_PTRACE", "SYS_RAWIO", "SYS_RESOURCE", "SYS_TIME", "SYS_TTY_CONFIG", "WAKE_ALARM"}
DECISION_CAPS = ["NET_ADMIN", "NET_BIND_SERVICE", "SYS_ADMIN", "SYS_MODULE", "SYS_PTRACE"]
TRAITS = [f"cap_add_CAP_{c}" for c in DECISION_CAPS] + ["cap_drop_all", "external_network", "host_cgroup", "host_network", "host_pid", "layer2_network", "non-root_user", "privileged_flag", "privileged_host_volume", "privileged_port", "read_only_filesystem"]
UNRESOLVED = "$"


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def has_interpolation(value) -> bool:
    return UNRESOLVED in str(value)


def truthy(value) -> bool:
    return value is True or str(value).lower() in ("true", "yes", "on", "1")


def cap_name(raw) -> str:
    name = str(raw).strip().upper()
    return name[4:] if name.startswith("CAP_") else name


def effective_caps(service: dict) -> set[str]:
    if truthy(service.get("privileged")):
        return set(ALL_CAPS)
    drops = {cap_name(c) for c in as_list(service.get("cap_drop"))}
    adds = {cap_name(c) for c in as_list(service.get("cap_add"))}
    caps = set() if "ALL" in drops else DEFAULT_CAPS - drops
    return (set(ALL_CAPS) if "ALL" in adds else caps | adds)


def listify_dict(value) -> list[str]:
    if isinstance(value, dict):
        return list(value)
    return [str(v) for v in as_list(value)]


def host_candidates(entry) -> list[int] | None:
    """Host-side port candidates of one `ports` entry (None when only the container port is given)."""
    if isinstance(entry, dict):
        published = entry.get("published")
        text = "" if published is None else str(published)
    else:
        text = str(entry)
        text = re.sub(r"/\w+$", "", text)
        if text.startswith("["):
            text = re.sub(r"^\[[^\]]*\]:", "", text)
        parts = text.split(":")
        if len(parts) == 1:
            return None
        text = parts[-2]
    if not text:
        return None
    nums = [int(n) for n in re.findall(r"\d+", text)]
    if "-" in text and len(nums) == 2:
        return list(range(nums[0], nums[1] + 1))[:2000]
    return nums


def privileged_port(service: dict) -> bool:
    for entry in as_list(service.get("ports")):
        candidates = host_candidates(entry)
        if candidates and any(c < 1024 for c in candidates):
            return True
    return False


def bind_source(entry) -> str | None:
    if isinstance(entry, dict):
        return str(entry.get("source", "")) if entry.get("type") == "bind" else None
    parts = str(entry).split(":")
    if len(parts) < 2:
        return None
    return parts[0]


def host_path(source: str) -> bool:
    if source.startswith(("/", "~")):
        return True
    return ".." in re.split(r"[\\/]", source)


def privileged_volume(service: dict, top: dict) -> bool:
    for entry in as_list(service.get("volumes")):
        source = bind_source(entry)
        if source is None:
            if isinstance(entry, dict) and entry.get("type") == "volume":
                source = str(entry.get("source", ""))
            else:
                continue
        definition = (top.get("volumes") or {}).get(source) if isinstance(top.get("volumes"), dict) else None
        if isinstance(definition, dict):
            options = definition.get("driver_opts") or {}
            if "bind" in str(options.get("o", "")) and host_path(str(options.get("device", ""))):
                return True
            continue
        if source and (source.startswith(("/", "~", ".")) or ".." in source or isinstance(entry, dict) and entry.get("type") == "bind"):
            if host_path(source):
                return True
    return False


def donor(mode_value: str, services: dict) -> tuple[str, dict] | None:
    match = re.match(r"(service|container):(.+)", mode_value)
    if not match:
        return None
    kind, ref = match.groups()
    for name, svc in services.items():
        svc = svc or {}
        if (kind == "service" and name == ref) or (kind == "container" and svc.get("container_name") == ref):
            return name, svc
    return None


def network_kind(service: dict, name: str, services: dict, top: dict, depth=0) -> set[str]:
    """Classification of a service's networks: subset of {external, internal, none, layer2}."""
    mode = service.get("network_mode")
    if mode is not None:
        mode = str(mode)
        if mode == "none":
            return {"none"}
        if mode in ("host", "bridge", "default"):
            return {"external"}
        found = donor(mode, services)
        if found and depth < 5:
            return network_kind(found[1], found[0], services, top, depth + 1)
        return {"external"}
    attached = listify_dict(service.get("networks")) if service.get("networks") is not None else ["default"]
    if not attached:
        attached = ["default"]
    kinds = set()
    definitions = top.get("networks") if isinstance(top.get("networks"), dict) else {}
    for net in attached:
        definition = definitions.get(net)
        definition = definition if isinstance(definition, dict) else {}
        driver = str(definition.get("driver", "bridge" if net == "default" or not definition else "bridge"))
        options = definition.get("driver_opts") or {}
        if driver == "none":
            continue
        if driver == "macvlan" or (driver == "ipvlan" and str(options.get("ipvlan_mode", "")).lower() == "l2"):
            kinds.add("layer2")
        if truthy(definition.get("internal")) and not definition.get("external"):
            kinds.add("internal")
        else:
            kinds.add("external")
    return kinds or {"none"}


def inherited_host_network(service: dict, services: dict, depth=0) -> bool:
    mode = str(service.get("network_mode", ""))
    if mode == "host":
        return True
    found = donor(mode, services) if mode else None
    return bool(found) and depth < 5 and inherited_host_network(found[1], services, depth + 1)


def inherited_volume(service: dict, services: dict, top: dict, depth=0) -> bool:
    if privileged_volume(service, top):
        return True
    for ref in as_list(service.get("volumes_from")):
        text = str(ref).split(":")
        found = donor("container:" + text[1], services) if text[0] == "container" and len(text) > 1 else donor("service:" + text[0], services)
        if found and depth < 5 and inherited_volume(found[1], services, top, depth + 1):
            return True
    return False


def expected_traits(name: str, service: dict, services: dict, top: dict) -> set[str]:
    traits = set()
    caps = effective_caps(service)
    traits |= {f"cap_add_CAP_{c}" for c in DECISION_CAPS if c in caps}
    if any(cap_name(c) == "ALL" for c in as_list(service.get("cap_drop"))):
        traits.add("cap_drop_all")
    if truthy(service.get("privileged")):
        traits.add("privileged_flag")
    if str(service.get("pid")) == "host":
        traits.add("host_pid")
    if str(service.get("cgroup")) == "host":
        traits.add("host_cgroup")
    if inherited_host_network(service, services):
        traits.add("host_network")
    if truthy(service.get("read_only")):
        traits.add("read_only_filesystem")
    user = service.get("user")
    if user is not None:
        uid = str(user).split(":")[0]
        if uid.isdigit() and int(uid) > 0:
            traits.add("non-root_user")
    if privileged_port(service):
        traits.add("privileged_port")
    if inherited_volume(service, services, top):
        traits.add("privileged_host_volume")
    kinds = network_kind(service, name, services, top)
    if "external" in kinds:
        traits.add("external_network")
    if "layer2" in kinds:
        traits.add("layer2_network")
    return traits


def unresolved_settings(service: dict) -> set[str]:
    """Modelled keys whose values contain unresolved interpolation."""
    keys = ("privileged", "cap_add", "cap_drop", "pid", "cgroup", "network_mode", "read_only", "user", "ports", "volumes", "networks")
    return {k for k in keys if k in service and has_interpolation(service[k])}
