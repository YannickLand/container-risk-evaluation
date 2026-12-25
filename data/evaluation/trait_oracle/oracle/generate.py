"""Generate the documented Compose trait oracle, optionally checking it with Compose."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
from textwrap import dedent, indent


ROOT = Path(__file__).absolute().parent
IMAGE = "alpine:3.20"
DIGEST = "redis@sha256:0ed5d5928d4737458944eb604cc8509e245c3e19d02ad83935398bc4b991aac7"
IMAGE_TRAIT = "container_image_name"
EXTERNAL = ("external_network",)
INTERNAL = ("internal_network",)
HOST = ("external_network", "host_network")
BIND = ("privileged_host_volume",)
CONTAINER = "container-spec.md#"
WORKLOAD = "workload-spec.md#"
NETWORKS = "networks.md#"
VOLUMES = "volumes.md#"
VOCAB = "trait_vocabulary.md#Trait Vocabulary"
ENGINE = "runtime_privilege.md#Runtime privilege and Linux capabilities"
RULING = "author_rulings.md#"
R1 = RULING + "R1: Capabilities of a container (replaces D1)"
R2 = RULING + "R2: Networks (replaces D30; confirms D6)"
R5 = RULING + "R5: Privileged host directories (replaces D18 and part of D21)"
DEFAULT_CAPABILITIES = frozenset("""
    AUDIT_WRITE CHOWN DAC_OVERRIDE FOWNER FSETID KILL MKNOD NET_BIND_SERVICE
    NET_RAW SETFCAP SETGID SETPCAP SETUID SYS_CHROOT
""".split())
ALL_CAPABILITIES = DEFAULT_CAPABILITIES | frozenset("""
    AUDIT_CONTROL AUDIT_READ BLOCK_SUSPEND BPF CHECKPOINT_RESTORE DAC_READ_SEARCH
    IPC_LOCK IPC_OWNER LEASE LINUX_IMMUTABLE MAC_ADMIN MAC_OVERRIDE NET_ADMIN
    NET_BROADCAST PERFMON SYS_ADMIN SYS_BOOT SYS_MODULE SYS_NICE SYS_PACCT
    SYS_PTRACE SYS_RAWIO SYS_RESOURCE SYS_TIME SYS_TTY_CONFIG SYSLOG WAKE_ALARM
""".split())
CASES = {}
FILES = {}
CHECKS = {}
INACTIVE = set()


def write(relative, text):
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def dump(data):
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def block(text):
    return dedent(text).strip("\n") + "\n" if text else ""


def service(name="app", spec="", image=IMAGE):
    body = (f"image: {image}\n" if image else "") + block(spec)
    return f"  {name}:\n" + indent(body, "    ")


def compose(spec="", *, top="", before="", peers="", image=IMAGE):
    return block(before) + "services:\n" + service(spec=spec, image=image) + peers + block(top)


def sequence(key, *entries):
    return key + ": [" + ", ".join(json.dumps(x) for x in entries) + "]"


def capability_traits(add, drop, privileged):
    def names(values):
        return {value.upper().removeprefix("CAP_") for value in values}

    additions, removals = names(add), names(drop)
    add_all = any(value.upper() == "ALL" for value in add)
    drop_all = any(value.upper() == "ALL" for value in drop)
    if privileged:
        effective = ALL_CAPABILITIES
    elif add_all:
        effective = ALL_CAPABILITIES - removals
    else:
        base = set() if drop_all else DEFAULT_CAPABILITIES
        effective = (base - removals) | (additions & ALL_CAPABILITIES)
    traits = {"cap_add_CAP_" + name for name in effective}
    if add:
        traits.add("cap_add")
    if drop:
        traits.add("cap_drop")
    if add_all:
        traits.add("cap_add_ALL")
    if drop_all:
        traits.add("cap_drop: ALL")
    return traits


def case(cid, category, key, description, effective, reason, sources, *, spec="",
         raw=None, top="", before="", peers="", image=IMAGE, files=None,
         env=None, profiles=(), traits=(), network=EXTERNAL, inactive=False, check=None,
         cap_add=(), cap_drop=(), privileged=False):
    assert re.fullmatch(r"[A-Za-z0-9-]+", cid) and cid not in CASES
    base = f"fixtures/{cid}/"
    assert not env or env in (files or {})
    file = base + "compose.yaml"
    FILES[file] = compose(spec, top=top, before=before, peers=peers, image=image) if raw is None else raw
    support = [base + name for name in sorted(files or {})]
    FILES.update({base + name: content for name, content in (files or {}).items()})
    active = category != "invalid" and not inactive
    expected = []
    if active:
        requested = set((IMAGE_TRAIT,) + network + traits) | capability_traits(cap_add, cap_drop, privileged)
        if privileged:
            requested.update(("privileged_flag", "device_access"))
        expected = sorted(requested)
        sources = (*sources, CONTAINER + "image", ENGINE, R1)
        if network == EXTERNAL:
            sources = (*sources, NETWORKS + "internal")
        uses_default = network == EXTERNAL and key not in ("networks", "network_mode") and not (
            category in ("evasion", "combined") and CONTAINER + "network_mode" in sources
        )
        if uses_default:
            sources = (*sources, NETWORKS + "The default network")
        else:
            sources = (*sources, R2)
        if "privileged_host_volume" in traits or key in ("volumes", "volumes_from") or CONTAINER + "volumes" in sources:
            sources = (*sources, R5)
        baseline = " The image identifier is reported."
        if uses_default:
            baseline += " The default network provides external connectivity."
        if privileged:
            baseline += " Privileged mode grants all documented capabilities and host device access."
        elif not (cap_add or cap_drop):
            baseline += " Individual capability traits reflect Docker's default set."
        else:
            baseline += " Individual capability traits reflect the effective set; generic traits record explicit requests."
        reason += baseline
    CASES[cid] = {
        "id": cid, "description": description, "category": category, "key": key,
        "compose_file": file, "supporting_files": support,
        "reference_options": {"env_file": base + env if env else None, "profiles": list(profiles)},
        "service": "app", "reference_status": "invalid" if category == "invalid" else "valid",
        "expected_traits": expected, "effective_setting": effective,
        "sources": list(dict.fromkeys((*sources, VOCAB))), "rationale": reason,
    }
    if inactive:
        INACTIVE.add(cid)
    if check:
        CHECKS[cid] = check


def config(cid, key, spec, effective, reason, *, category="mapped", sources=None, **kwargs):
    case(cid, category, key, kwargs.pop("description", f"{key}: {cid.replace('-', ' ')}"),
         effective, reason, sources or (CONTAINER + key,), spec=spec, **kwargs)


def service_settings():
    for cid, key, val, description, trait in (
        ("privileged-true", "privileged", "true", "elevated privileges", "privileged_flag"),
        ("privileged-false", "privileged", "false", "no elevated privileges", None),
        ("cgroup-host", "cgroup", "host", "the runtime's cgroup namespace", "host_cgroup"),
        ("cgroup-private", "cgroup", "private", "a private cgroup namespace", None),
        ("read-only-true", "read_only", "true", "a read-only container filesystem", "read_only_filesystem"),
        ("read-only-false", "read_only", "false", "no read-only container filesystem flag", None),
    ):
        config(cid, key, f"{key}: {val}", f"The service requests {description}.",
               "The declared value satisfies the corresponding trait." if trait else
               "The restrictive or disabled value does not satisfy the corresponding trait.",
               traits=(trait,) if trait and key != "privileged" else (),
               privileged=key == "privileged" and val == "true",
               category="mapped" if trait else "negative")

    config("pid-host", "pid", "pid: host", "The service requests the host PID namespace.",
           "The explicit host PID mode satisfies host_pid.", traits=("host_pid",))
    for mode in ("service", "container"):
        config(f"pid-{mode}", "pid", f"pid: {mode}:peer",
               f"The service refers to the PID namespace of another {mode}.",
               "The donor reference is neither a host PID request nor an explicit depends_on key.",
               sources=(CONTAINER + "pid", WORKLOAD + "Restrictions"),
               peers=service("peer") if mode == "service" else "",
               category="negative")
    config("ipc-shareable", "ipc", "ipc: shareable", "The service has a shareable private IPC namespace.",
           "The vocabulary does not express IPC isolation modes.", category="unmodelled")
    config("ipc-service", "ipc", "ipc: service:peer", "The service joins peer's shareable IPC namespace.",
           "IPC sharing is unmodelled, and the donor reference is not an explicit depends_on key.",
           sources=(CONTAINER + "ipc", WORKLOAD + "Restrictions"), peers=service("peer", "ipc: shareable"),
           category="unmodelled")
    for cid, key, val, effective, gap in (
        ("uts-host", "uts", "host", "The service requests the host UTS namespace.", "UTS sharing"),
        ("cgroup-parent", "cgroup_parent", "oracle-parent", "The service selects an explicit parent cgroup.", "cgroup parent selection"),
        ("userns-host", "userns_mode", "host", "The service requests host user namespace mode.", "user namespace selection"),
    ):
        config(cid, key, f"{key}: {val}", effective, f"The vocabulary has no trait for {gap}.", category="unmodelled")

    for cid, opt in (
        ("security-bare", "no-new-privileges"),
        ("security-equals", "no-new-privileges=true"),
        ("security-colon", "no-new-privileges:true"),
        ("security-disabled", "no-new-privileges=false"),
        ("security-label-user", "label=user:USER"),
        ("security-label-role", "label=role:ROLE"),
    ):
        config(cid, "security_opt", sequence("security_opt", opt),
               f"The service sets the security option {opt}.",
               "The vocabulary does not describe security label changes or restrictions on acquiring new privileges.",
               category="unmodelled")

    for cid, setting, effective in (
        ("device-paths", "/dev/ttyUSB0:/dev/ttyUSB0", "A named host device is mapped into the service."),
        ("device-permissions", "/dev/ttyUSB0:/dev/fixture:r", "A named host device is mapped with read permission only."),
        ("device-cdi", "vendor.example/device=fixture", "A device is requested through CDI; resolution is delegated to the runtime."),
        ("device-empty", None, "The devices list is explicitly empty."),
    ):
        config(cid, "devices", sequence("devices", *([setting] if setting else [])), effective,
               "The device request satisfies device_access at the configuration level." if setting else
               "An empty list grants no devices.", category="mapped" if setting else "negative",
               traits=("device_access",) if setting else ())
    config("device-empty-privileged", "devices", "devices: []\nprivileged: true",
           "The explicit device list is empty, but Docker grants host device access in privileged mode.",
           "Device access is implied by privileged mode, not by the empty list.",
           sources=(CONTAINER + "devices", CONTAINER + "privileged"), privileged=True, category="combined")

    for cid, value, nonroot in (
        ("user-uid", '"1001"', True),
        ("user-usergroup", '"1001:1002"', True), ("user-root-id", '"0"', False),
        ("user-root-idgroup", '"0:1002"', False), ("user-root-name", "root", False),
        ("user-root-namegroup", '"root:1002"', False), ("user-name-unknown", "fixtureuser", False),
    ):
        config(cid, "user", f"user: {value}", f"The service overrides the image user with {value.strip(chr(34))}.",
               "The explicit nonzero UID establishes non-root user configuration." if nonroot else
               "Root is selected or a nonzero UID cannot be established from the Compose model.",
               category="mapped" if nonroot else "negative", traits=("non-root_user",) if nonroot else ())

    for cid, spec in (
        ("sysctls-map", "sysctls:\n  net.ipv4.tcp_syncookies: 0"),
        ("sysctls-list", sequence("sysctls", "net.ipv4.tcp_syncookies=0")),
    ):
        config(cid, "sysctls", spec, "The service requests a namespaced kernel parameter value of 0.",
               "No trait records the configured sysctl.", category="unmodelled")
    for cid, spec in (
        ("extra-hosts-equals", sequence("extra_hosts", "example.test=192.0.2.10")),
        ("extra-hosts-colon", sequence("extra_hosts", "example.test:192.0.2.10")),
        ("extra-hosts-ipv6", sequence("extra_hosts", "example.test=::1")),
        ("extra-hosts-ipv6-brackets", sequence("extra_hosts", "example.test=[::1]")),
        ("extra-hosts-ipv6-colon", sequence("extra_hosts", "example.test:::1")),
        ("extra-hosts-map", 'extra_hosts:\n  example.test: "192.0.2.10"'),
    ):
        config(cid, "extra_hosts", spec, "The service adds a static hostname-to-address mapping.",
               "A hostname override is not by itself proxy routing or a firewall, and has no dedicated trait.",
               category="unmodelled")

    for cid, image in (
        ("image-bare", "alpine"), ("image-tag", IMAGE), ("image-digest", DIGEST),
        ("image-namespace", "library/alpine"), ("image-registry", "docker.io/library/alpine"),
        ("image-registry-port", "registry.example.test:5000/alpine"),
    ):
        config(cid, "image", "", f"The service selects the image {image}.",
               "The image-reference trait does not distinguish tag, digest or registry qualifiers.", image=image)

    for cid, spec, effective in (
        ("depends-on-short", "depends_on: [peer]", "The service starts after peer."),
        ("depends-on-long", "depends_on:\n  peer:\n    condition: service_started\n    required: true\n    restart: true",
         "The service declares a required dependency on peer and requests restart propagation."),
        ("depends-on-completed", "depends_on:\n  peer:\n    condition: service_completed_successfully\n    required: false",
         "The service declares a dependency on the successful completion of peer, with absence nonfatal."),
        ("depends-on-healthy", "depends_on:\n  peer:\n    condition: service_healthy",
         "The service declares a dependency on peer's health check."),
        ("depends-on-empty", "depends_on: []", "The service declares no dependencies in the explicit empty list."),
    ):
        extra = "healthcheck:\n  test: ['CMD', 'true']" if cid == "depends-on-healthy" else ""
        negative = cid == "depends-on-empty"
        config(cid, "depends_on", spec, effective,
               "The empty list leaves no depends_on key in the effective configuration." if negative else
               "The explicit depends_on key governs startup order and does not confer privileges.",
               sources=(WORKLOAD + "depends_on",), peers="" if negative else service("peer", extra),
               traits=() if negative else ("depends_on",), category="negative" if negative else "mapped")


def capabilities():
    for name in sorted(ALL_CAPABILITIES):
        for suffix, spelling in (("bare", name), ("prefix", "CAP_" + name),
                                 ("lower", name.lower()), ("lower-prefix", ("CAP_" + name).lower()),
                                 ("mixed", "Cap_" + name.title())):
            config(f"cap-add-{name.lower().replace('_', '-')}-{suffix}", "cap_add",
                   sequence("cap_add", spelling), f"The service requests the capability {spelling}.",
                   f"The spelling denotes CAP_{name}, which belongs to the effective set; the add request is explicit.",
                   cap_add=(spelling,))
    for spelling in ("ALL", "all", "All"):
        label = {"ALL": "upper", "all": "lower", "All": "mixed"}[spelling]
        for key in ("cap_add", "cap_drop"):
            action = "adds" if key == "cap_add" else "drops"
            config(f"{key.replace('_', '-')}-all-{label}", key, sequence(key, spelling),
                   f"The service {action} capabilities via the {spelling} sentinel.",
                   "The explicit sentinel requests the full set." if key == "cap_add" else
                   "The explicit sentinel removes the entire default set.",
                   **{key: (spelling,)})
    config("cap-add-empty", "cap_add", "cap_add: []", "The service explicitly adds no capabilities.",
           "The empty list has no generic addition trait and leaves the default capabilities intact.", category="negative")
    config("cap-drop-empty", "cap_drop", "cap_drop: []", "The service explicitly drops no capabilities.",
           "The empty list has no generic drop trait and leaves the default capabilities intact.", category="negative")
    config("cap-drop-subset", "cap_drop", sequence("cap_drop", "NET_ADMIN", "SYS_ADMIN"),
           "The service drops only the listed subset of capabilities.",
           "The drop is explicit but neither named capability is in the default set.",
           cap_drop=("NET_ADMIN", "SYS_ADMIN"))
    config("cap-add-pair", "cap_add", sequence("cap_add", "SYS_PTRACE", "CHOWN"),
           "The service requests two different capabilities.",
           "SYS_PTRACE extends the default set, while CHOWN is already in it.",
           cap_add=("SYS_PTRACE", "CHOWN"))
    config("cap-drop-all-plus-add", "cap_drop", "cap_drop: [ALL]\ncap_add: [CHOWN]",
           "The service requests a drop of all capabilities and an explicit addition of CAP_CHOWN.",
           "Dropping ALL clears the default set before the named addition restores CHOWN alone.",
           category="combined", cap_add=("CHOWN",), cap_drop=("ALL",),
           sources=(CONTAINER + "cap_add", CONTAINER + "cap_drop"))
    config("cap-drop-default-subset", "cap_drop", "cap_drop: [CHOWN, cap_net_raw]",
           "The service drops two capabilities it would otherwise have by default.",
           "Prefix and letter case do not prevent removing named default capabilities.",
           cap_drop=("CHOWN", "cap_net_raw"))
    for cid, added, dropped, privileged, reason in (
        ("cap-drop-and-add-different", ("SYS_PTRACE",), ("CHOWN",), False,
         "CHOWN is removed from the default set and SYS_PTRACE extends the remaining set."),
        ("cap-drop-all-plus-nondefault", ("SYS_PTRACE",), ("ALL",), False,
         "Clearing the default set leaves only the explicitly added, nondefault SYS_PTRACE."),
        ("cap-drop-and-add-same", ("CAP_CHOWN", "SYS_PTRACE"), ("chown", "CAP_SYS_PTRACE"), False,
         "Named additions win when the same normalised name is also explicitly dropped."),
        ("cap-add-all-minus-drop", ("ALL",), ("MKNOD",), False,
         "The engine documents using ALL as the base and subtracting a named drop."),
        ("cap-add-all-with-overlap", ("ALL", "MKNOD"), ("MKNOD",), False,
         "In the ALL-add branch, the specific drop wins even if the addition list repeats it by name."),
        ("cap-add-and-drop-all", ("ALL",), ("ALL",), False,
         "The ALL add supersedes clearing the defaults; the explicit ALL drop is still reported."),
        ("cap-add-and-drop-all-minus-drop", ("ALL",), ("ALL", "MKNOD"), False,
         "Adding ALL takes precedence over clearing the defaults, but the named drop removes MKNOD."),
        ("cap-privileged-drop-default", (), ("CHOWN",), True,
         "Privileged mode retains the complete set even with a named drop."),
        ("cap-privileged-drop-all", (), ("ALL",), True,
         "Privileged mode retains the complete set even with an ALL drop."),
        ("cap-privileged-drop-all-plus-add", ("SYS_PTRACE",), ("ALL",), True,
         "The explicit requests are recorded, while privileged mode still grants all capabilities."),
        ("cap-privileged-add-all-minus-drop", ("ALL",), ("MKNOD",), True,
         "Privileged mode keeps MKNOD despite the otherwise effective exclusion."),
    ):
        settings = [sequence("cap_add", *added)] if added else []
        settings += [sequence("cap_drop", *dropped)]
        if privileged:
            settings.append("privileged: true")
        config(cid, "cap_drop", "\n".join(settings),
               "The service combines capability operations with privileged mode." if privileged else
               "The service combines explicit capability additions and drops.",
               reason, category="combined", cap_add=added, cap_drop=dropped, privileged=privileged,
               sources=(CONTAINER + "cap_add", CONTAINER + "cap_drop", CONTAINER + "privileged")
               if privileged else (CONTAINER + "cap_add", CONTAINER + "cap_drop"))


def storage():
    short = CONTAINER + "Short syntax"
    long = CONTAINER + "Long syntax"
    notes = (CONTAINER + "volumes",)
    host = "/etc:/mnt/fixture"
    data = "volumes:\n  data: {}"
    for cid, entry, effective, reason, tags, category in (
        ("volume-bind-absolute", host, "An absolute bind exposes host /etc at /mnt/fixture.",
         "The mount source is declared with a leading slash.", BIND, "mapped"),
        ("volume-bind-rw", host + ":rw", "The host /etc bind permits reads and writes.",
         "The privileged host mount is not restricted to read-only access.", BIND, "mapped"),
        ("volume-bind-ro", host + ":ro", "The host /etc bind is read-only.",
         "Read-only access still exposes the privileged directory and does not make the entire root filesystem read-only.",
         BIND, "mapped"),
        ("volume-bind-selinux-shared", host + ":ro,z", "A read-only host /etc bind requests shared SELinux relabelling.",
         "The bind remains privileged; SELinux relabelling has no individual trait.", BIND, "mapped"),
        ("volume-bind-selinux-private", host + ":ro,Z", "A read-only host /etc bind requests private SELinux relabelling.",
         "The bind remains privileged; SELinux relabelling has no individual trait.", BIND, "mapped"),
        ("volume-bind-ordinary", "/srv/oracle-data:/mnt/fixture", "A bind uses an absolute application data path.",
         "The leading slash suffices regardless of a directory's expected contents.", BIND, "mapped"),
        ("volume-bind-var", "/var:/mnt/fixture", "A bind exposes the absolute host directory /var.",
         "The absolute source is privileged under the lexical path rule.", BIND, "mapped"),
        ("volume-bind-socket", "/var/run/docker.sock:/mnt/fixture.sock:ro",
         "A bind requests read-only access to an absolute socket path on the host.",
         "The rule covers absolute host bind sources, including a socket or file rather than a directory.", BIND, "mapped"),
        ("volume-bind-relative-dot", "./data:/mnt/fixture", "A relative bind resolves from the Compose project directory.",
         "The declared source is relative and contains no parent segment.", (), "negative"),
        ("volume-bind-relative-parent", "../volume-bind-relative-parent/data:/mnt/fixture",
         "The relative bind uses a parent component and resolves to the case's data directory.",
         "Even when canonicalisation returns inside this case, a declared parent segment qualifies.", BIND, "mapped"),
        ("volume-bind-relative-inner-parent", "./data/../data:/mnt/fixture",
         "The bind has a noninitial parent component that cancels a preceding path component.",
         "A parent segment qualifies anywhere in the declared source before normalisation.", BIND, "mapped"),
        ("volume-bind-relative-dotted-name", "./data..bak:/mnt/fixture",
         "The relative source includes two dots within the name of a directory.",
         "Two dots embedded in a name are not a parent segment.", (), "negative"),
        ("volume-bind-home", "~/oracle-fixture-data:/mnt/fixture", "The source requests a bind under the home directory.",
         "A home-directory source is outside the project under the ruling.", BIND, "mapped"),
        ("volume-anonymous", "/mnt/fixture", "The service requests a volume without naming its source.",
         "An anonymous volume is neither named nor a privileged host bind.", (), "negative"),
        ("volume-named-short", "data:/mnt/fixture", "The named volume data is mounted at /mnt/fixture.",
         "The source is a named volume with no host path mapping.", ("named_volume",), "mapped"),
        ("volume-named-ro", "data:/mnt/fixture:ro", "The named volume data is mounted read-only.",
         "The name still identifies a volume; write restrictions on that mount do not affect the root filesystem.",
         ("named_volume",), "mapped"),
    ):
        top = data if entry.startswith("data:") else ""
        files = {"data/sample.txt": "fixture data\n"} if cid.startswith("volume-bind-relative-") else None
        if cid == "volume-bind-relative-dotted-name":
            files = {"data..bak/sample.txt": "fixture data\n"}
        config(cid, "volumes", sequence("volumes", entry), effective, reason,
               sources=(*notes, short, *((VOLUMES + "Attributes",) if top else ())),
               traits=tags, top=top, files=files, category=category)

    for cid, entry, effective, reason, tags, category, top in (
        ("volume-bind-long", """\
          - type: bind
            source: /etc
            target: /mnt/fixture
        """, "The long syntax binds host /etc.",
         "The specified privileged host directory is mounted.", BIND, "mapped", ""),
        ("volume-bind-long-options", """\
          - type: bind
            source: /etc
            target: /mnt/fixture
            read_only: true
            consistency: consistent
            bind:
              propagation: rprivate
              create_host_path: false
              selinux: z
        """, "The read-only host bind specifies consistency, propagation, source creation and relabelling.",
         "The privileged directory remains mounted; per-mount options have no individual trait.",
         BIND, "mapped", ""),
        ("volume-bind-long-relative", """\
          - type: bind
            source: ./data
            target: /mnt/fixture
            bind:
              create_host_path: false
        """, "The bind resolves a relative source to fixture data without creating it.",
         "The declared source is project-relative with no parent segment.", (), "negative", ""),
        ("volume-bind-long-relative-parent", """\
          - type: bind
            source: ./data/../data
            target: /mnt/fixture
            bind:
              create_host_path: false
        """, "The long-form bind resolves a source containing a parent segment.",
         "The declared parent segment qualifies even though the canonical source is project-internal.",
         BIND, "mapped", ""),
        ("volume-bind-long-home", """\
          - type: bind
            source: "~/oracle-fixture-data"
            target: /mnt/fixture
            bind:
              create_host_path: false
        """, "The long-form bind requests a source beneath the home directory.",
         "The home-relative request qualifies without requiring the referenced path to exist.",
         BIND, "mapped", ""),
        ("volume-named-long", """\
          - type: volume
            source: data
            target: /mnt/fixture
            volume:
              nocopy: true
              subpath: child
        """, "The service mounts a subpath of the named volume and disables data copy.",
         "It uses a named volume. Neither the copy policy nor the subpath has a separate trait.",
         ("named_volume",), "mapped", data),
        ("volume-tmpfs-bytes", """\
          - type: tmpfs
            target: /mnt/fixture
            tmpfs:
              size: 1048576
              mode: 0750
        """, "The service mounts tmpfs with an integer size and an octal access mode.",
         "A tmpfs is not a persistent named volume or a privileged host directory.",
         (), "unmodelled", ""),
        ("volume-tmpfs-unit", """\
          - type: tmpfs
            target: /mnt/fixture
            tmpfs:
              size: 1m
        """, "The service mounts tmpfs with a size expressed in units.",
         "The temporary filesystem and its options have no corresponding trait.",
         (), "unmodelled", ""),
        ("volume-image-long", f"""\
          - type: image
            source: {IMAGE}
            target: /mnt/fixture
            image:
              subpath: etc
        """, "The service requests a subpath of an image as the mount source.",
         "The image-mount relationship has no trait and is not a named volume or host-directory bind.",
         (), "unmodelled", ""),
        ("volume-npipe-long", """\
          - type: npipe
            source: //./pipe/oracle-fixture
            target: //./pipe/oracle-fixture
        """, "The service requests a Windows named-pipe mount.",
         "A named pipe is neither a privileged host directory nor a named data volume; no trait identifies this mount type.",
         (), "unmodelled", ""),
        ("volume-cluster-long", """\
          - type: cluster
            source: data
            target: /mnt/fixture
        """, "The service requests a named cluster volume mount.",
         "The declaration uses the named volume data, but the scope and cluster semantics have no dedicated trait.",
         ("named_volume",), "mapped", data),
    ):
        files = {"data/sample.txt": "fixture data\n"} if cid.startswith("volume-bind-long-relative") else None
        config(cid, "volumes", "volumes:\n" + indent(block(entry), "  "), effective, reason,
               sources=(*notes, long), traits=tags, category=category, top=top, files=files)

    for cid, setting in (
        ("tmpfs-scalar", "tmpfs: /mnt/fixture"),
        ("tmpfs-list", sequence("tmpfs", "/mnt/fixture:mode=755,uid=1009,gid=1009")),
    ):
        config(cid, "tmpfs", setting, "The service requests temporary filesystem storage.",
               "The tmpfs configuration has no corresponding trait.", category="unmodelled")

    for cid, top_spec, effective, role in (
        ("top-volume-driver", "driver: local", "The named volume is managed by the local driver.", "driver"),
        ("top-volume-nfs", """\
          driver: local
          driver_opts:
            type: nfs
            o: addr=192.0.2.10,nolock,soft,rw
            device: ":/fixture"
        """, "The named volume passes an NFS configuration to its driver.", "driver_opts"),
        ("top-volume-bind", """\
          driver: local
          driver_opts:
            type: none
            o: bind
            device: /etc
        """, "The local driver backs the named volume with privileged host /etc.", "driver_opts"),
        ("top-volume-bind-application", """\
          driver: local
          driver_opts:
            type: none
            o: bind,rw
            device: /srv/oracle-data
        """, "The local driver backs a named volume with an absolute application data path.", "driver_opts"),
        ("top-volume-external", "external: true", "The mount references a pre-existing Docker named volume.", "external"),
        ("top-volume-external-name", "external: true\nname: fixture-data",
         "The external volume is looked up under the platform name fixture-data.", "name"),
        ("top-volume-external-false", "external: false", "Compose manages the declared named volume.", "external"),
    ):
        bind = cid.startswith("top-volume-bind")
        config(cid, "volumes", sequence("volumes", "data:/mnt/fixture"), effective,
               "The source is both a named volume and an explicit privileged host bind." if bind else
               "The mount uses a named volume; its driver, backing options or lifecycle have no separate trait.",
               top="volumes:\n  data:\n" + indent(block(top_spec), "    "),
               sources=(*notes, VOLUMES + role), traits=("named_volume", *(BIND if bind else ())))
    config("top-volume-unused", "volumes", "", "The service does not mount the declared top-level volume.",
           "An unreferenced named volume does not apply to this service.",
           sources=(*notes, VOLUMES + "Attributes"), top=data, category="negative")

    for cid, entry, donor, top, mount_traits in (
        ("volumes-from-service", "peer", sequence("volumes", host), "", BIND),
        ("volumes-from-service-ro", "peer:ro", sequence("volumes", host), "", BIND),
        ("volumes-from-service-rw", "peer:rw", sequence("volumes", "data:/mnt/fixture"), data, ("named_volume",)),
        ("volumes-from-service-parent", "peer:ro", sequence("volumes", "./data/../data:/mnt/fixture"), "", BIND),
        ("volumes-from-container", "container:fixture-donor", None, "", ()),
        ("volumes-from-container-ro", "container:fixture-donor:ro", None, "", ()),
        ("volumes-from-container-rw", "container:fixture-donor:rw", None, "", ()),
    ):
        config(cid, "volumes_from", sequence("volumes_from", entry),
               f"The service inherits mounts from {entry}.",
               "The donor supplies known Compose mounts but does not imply depends_on." if donor is not None else
               "The external container's mounts cannot be inferred, and its reference does not imply depends_on.",
               peers=service("peer", donor) if donor is not None else "", top=top,
               traits=mount_traits, category="mapped" if donor is not None else "unmodelled",
               files={"data/sample.txt": "fixture data\n"} if cid == "volumes-from-service-parent" else None)


def ports():
    for suffix, entry, effective, privileged in (
        ("target", "8080", "Container port 8080 is published to a dynamically assigned host port.", False),
        ("target-low", "80", "Container port 80 is published to a dynamically assigned host port.", False),
        ("target-range", "8080-8082", "Container ports 8080 through 8082 are published to allocated host ports.", False),
        ("mapping", "8080:8080", "Host port 8080 maps to port 8080 with default TCP.", False),
        ("target-low-mapping", "8080:80", "Host port 8080 maps to container port 80.", False),
        ("published-low", "81:8080", "Host port 81 maps to container port 8080.", True),
        ("threshold-1023", "1023:8080", "Host port 1023 maps to port 8080.", True),
        ("threshold-1024", "1024:8080", "Host port 1024 maps to port 8080.", False),
        ("paired-ranges", "8080-8082:9080-9082", "The two matching port ranges form three fixed mappings.", False),
        ("privileged-range", "81-83:8081-8083", "Three fixed mappings use host ports 81 through 83.", True),
        ("paired-cross-range", "1023-1024:8081-8082", "The fixed mappings include host ports 1023 and 1024.", True),
        ("candidate-range", "81-83:8080", "One host port is selected from 81 through 83 for port 8080.", True),
        ("candidate-cross-range", "1023-1024:8080", "The host port can be either 1023 or 1024.", True),
        ("candidate-high-range", "8080-8082:80", "One unprivileged host port is selected from 8080 through 8082.", False),
        ("host-ipv4", "127.0.0.1:81:8080", "Host port 81 is published only on IPv4 loopback.", True),
        ("host-ipv4-range", "127.0.0.1:8080-8081:9080-9081", "Two mappings are published to IPv4 loopback.", False),
        ("host-ipv6-brackets", "[::1]:81:8080", "Host port 81 is published only on bracketed IPv6 loopback.", True),
        ("host-ipv6-plain", "::1:8181:8080", "An unbracketed IPv6 address publishes host port 8181.", False),
        ("tcp", "81:8080/tcp", "Host port 81 is published over TCP.", True),
        ("udp", "81:8080/udp", "Host port 81 is published over UDP.", True),
    ):
        config("ports-short-" + suffix, "ports", sequence("ports", entry), effective,
               "The specified host binding permits at least one port below 1024." if privileged else
               "No host port below 1024 is specified; ports publishes rather than only exposing internally.",
               sources=(WORKLOAD + "ports", WORKLOAD + "Short syntax"),
               category="mapped" if privileged else "negative", traits=("privileged_port",) if privileged else ())

    for suffix, fields, effective, privileged in (
        ("target-only", "target: 80", "The runtime assigns the host port for target port 80.", False),
        ("published", 'target: 8080\npublished: "81"', "Published port 81 maps to target port 8080.", True),
        ("published-unprivileged", 'target: 80\npublished: "8080"', "Published port 8080 maps to target port 80.", False),
        ("range", 'target: 8080\npublished: "81-83"', "Publication chooses a host port from 81 through 83.", True),
        ("cross-range", 'target: 8080\npublished: "1023-1024"', "Publication can choose either a privileged or an unprivileged host port.", True),
        ("loopback", 'target: 8080\npublished: "81"\nhost_ip: 127.0.0.1', "IPv4 loopback port 81 maps to target port 8080.", True),
        ("ipv6", 'target: 8080\npublished: "81"\nhost_ip: "::1"', "IPv6 loopback port 81 maps to target port 8080.", True),
        ("udp", 'target: 8080\npublished: "81"\nprotocol: udp', "UDP port 81 is published to port 8080.", True),
        ("host-mode", 'target: 8080\npublished: "81"\nmode: host', "The mapping requests Swarm host publication on port 81.", True),
        ("ingress-mode", 'target: 8080\npublished: "81"\nmode: ingress', "The mapping requests Swarm ingress publication on port 81.", True),
        ("hint", 'target: 8080\npublished: "81"\nprotocol: tcp\nname: fixture\napp_protocol: http',
         "Named TCP port 81 is published with an HTTP application-protocol hint.", True),
    ):
        setting = "ports:\n  - " + block(fields).replace("\n", "\n    ").rstrip()
        config("ports-long-" + suffix, "ports", setting, effective,
               "The specified host binding permits at least one port below 1024; publication options add no trait." if privileged else
               "The target is not evidence of a privileged host binding, and no host port below 1024 is specified.",
               sources=(WORKLOAD + "ports", WORKLOAD + "Long syntax"),
               category="mapped" if privileged else "negative", traits=("privileged_port",) if privileged else ())

    for cid, expression in (
        ("expose-single", "8080"), ("expose-tcp", "8080/tcp"), ("expose-udp", "8080/udp"),
        ("expose-range", "8080-8082"), ("expose-range-udp", "8080-8082/udp"), ("expose-low", "80"),
    ):
        config(cid, "expose", sequence("expose", expression),
               f"The service exposes {expression} without publishing it to the host.",
               "The declared port exposure is internal only; no host binding is requested.",
               sources=(WORKLOAD + "expose",), traits=("internal_port",))
    config("expose-empty", "expose", "expose: []", "The service specifies an empty expose list.",
           "The configuration requests no internal port exposure; image metadata is not inspected.",
           sources=(WORKLOAD + "expose",), category="negative")
    config("expose-published", "expose", 'expose: ["8080"]\nports: ["9080:8080"]',
           "The explicitly exposed port is also published as host port 9080.",
           "The exposure is not internal only, and the published port is above the privileged range.",
           sources=(WORKLOAD + "expose", WORKLOAD + "ports"), category="negative")
    config("expose-published-other", "expose", 'expose: ["8080"]\nports: ["9080:8081"]',
           "The service exposes port 8080 internally while publishing port 8081 to host port 9080.",
           "The service's port exposure as a whole is not internal-only.",
           sources=(WORKLOAD + "expose", WORKLOAD + "ports"), category="combined")


def networking():
    mode_src = (CONTAINER + "network_mode", NETWORKS + "internal")
    for value, tags, effective, reason, peer in (
        ("host", HOST, "The service requests the host network namespace.",
         "Raw access to the host network satisfies host_network and external_network.", ""),
        ("none", (), "The service turns off container networking.",
         "No interface attachment supports a network trait.", ""),
        ("bridge", EXTERNAL, "The service connects to Docker's default bridge rather than a project network.",
         "The ordinary bridge is treated as outward-capable; it does not share the host namespace.", ""),
        ("service:peer", EXTERNAL, "The service joins peer's network namespace and uses its default network.",
         "The donor supplies ordinary default connectivity but does not imply depends_on.", service("peer")),
        ("container:peer", EXTERNAL, "The service joins a separately named container's network namespace.",
         "The unmatched container donor is conservatively classified as external.", ""),
    ):
        kind = value.split(":")[0]
        config("network-mode-" + kind, "network_mode", f"network_mode: {value}", effective, reason,
               sources=mode_src + ((WORKLOAD + "Restrictions",) if ":" in value else ()), peers=peer,
               category="negative" if kind == "none" else "mapped", network=tags)
    config("network-mode-service-host", "network_mode", "network_mode: service:peer",
           "The service joins peer's network namespace; peer uses host network mode.",
           "Namespace sharing transitively entails host namespace and external connectivity.",
           peers=service("peer", "network_mode: host"), network=HOST,
           sources=(*mode_src, WORKLOAD + "Restrictions"), category="combined")
    config("network-mode-service-internal", "network_mode", "network_mode: service:peer",
           "The service joins peer's namespace; peer is attached only to the isolated net network.",
           "The service inherits internal-only connectivity; the donor reference does not imply depends_on.",
           peers=service("peer", "networks: [net]"), top="networks:\n  net:\n    internal: true",
           network=INTERNAL, sources=(*mode_src, WORKLOAD + "Restrictions"), category="combined")
    config("network-mode-service-none", "network_mode", "network_mode: service:peer",
           "The service joins peer's namespace; peer has no network.",
           "A known donor with no network contributes neither connectivity trait.",
           peers=service("peer", "network_mode: none"), network=(),
           sources=(*mode_src, WORKLOAD + "Restrictions"), category="combined")
    for suffix, donor, top, result, reason in (
        ("default", "", "", EXTERNAL, "The matching donor is on the ordinary external default network."),
        ("internal", "networks: [net]", "networks:\n  net:\n    internal: true", INTERNAL,
         "The matching donor has only explicitly isolated attachments."),
        ("none", "network_mode: none", "", (),
         "The matching donor has no network and contributes neither connectivity trait."),
        ("host", "network_mode: host", "", HOST,
         "The matching donor uses the host network namespace."),
    ):
        config("network-mode-container-" + suffix, "network_mode", "network_mode: container:fixture-donor",
               "The service joins the namespace of a donor named by its explicit container_name.",
               reason, peers=service("peer", "container_name: fixture-donor\n" + donor), top=top,
               sources=(*mode_src, "services.md#container_name"), category="combined",
               network=result)
    config("network-mode-container-service-name", "network_mode", "network_mode: container:peer",
           "The container reference has the same spelling as a service key but no declared matching container name.",
           "A service label is not a container identifier; the unmatched reference is treated as external.",
           peers=service("peer", "networks: [net]"), top="networks:\n  net:\n    internal: true",
           network=EXTERNAL, sources=(*mode_src, "services.md#container_name"),
           category="combined")
    config("network-mode-service-chain", "network_mode", "network_mode: service:peer",
           "The service joins peer, which in turn joins a donor attached only to an internal network.",
           "Following the chain to the named donor establishes internal-only connectivity.",
           peers=service("peer", "network_mode: service:donor") + service("donor", "networks: [net]"),
           top="networks:\n  net:\n    internal: true", network=INTERNAL,
           sources=(*mode_src, WORKLOAD + "Restrictions"), category="combined")
    ns = (CONTAINER + "networks", NETWORKS + "internal")
    for cid, spec, top, result, effective, reason, category, secondary in (
        ("networks-list", "networks: [net]", "net: {}", EXTERNAL,
         "The list attaches the service to one ordinary project network.",
         "The non-isolated network provides external connectivity.", "mapped", "Examples"),
        ("networks-map", "networks:\n  net: {}", "net: {}", EXTERNAL,
         "The mapping attaches the service to one ordinary project network.",
         "The mapping and list express the same outward-capable attachment.", "mapped", "Examples"),
        ("networks-map-null", "networks:\n  net:", "net: {}", EXTERNAL,
         "A null network entry attaches the service without endpoint options.",
         "The network is not isolated by default.", "mapped", "Examples"),
        ("networks-empty-list", "networks: []", "", EXTERNAL,
         "An empty list leaves the service on the implicit default network.",
         "The implicit attachment is outward-capable unless configured internal.", "mapped", "The default network"),
        ("networks-empty-map", "networks: {}", "", EXTERNAL,
         "An empty mapping leaves the service on the implicit default network.",
         "The implicit attachment is outward-capable unless configured internal.", "mapped", "The default network"),
        ("networks-aliases", "networks:\n  net:\n    aliases: [fixture-alias]", "net: {}", EXTERNAL,
         "The network endpoint registers an alternative hostname.",
         "Aliases do not by themselves proxy or redirect traffic; only the network attachment has a trait.",
         "unmodelled", "aliases"),
        ("networks-use-alias", "networks:\n  net:\n    use_service_name_alias: false", "net: {}", EXTERNAL,
         "The service name is not registered as a network alias.",
         "Host-name registration does not alter isolation and has no trait.", "unmodelled", "use_service_name_alias"),
        ("networks-interface", "networks:\n  net:\n    interface_name: eth0", "net: {}", EXTERNAL,
         "The service requests a consistent interface name.",
         "Interface naming has no trait and does not affect external connectivity.", "unmodelled", "interface_name"),
        ("networks-v4", "networks:\n  net:\n    ipv4_address: 192.0.2.10",
         "net:\n  ipam:\n    config:\n      - subnet: 192.0.2.0/24", EXTERNAL,
         "The service uses a fixed IPv4 address inside the declared subnet.",
         "A static address has no individual trait.", "unmodelled", "ipv4_address, ipv6_address"),
        ("networks-v6", 'networks:\n  net:\n    ipv6_address: "2001:db8::10"',
         'net:\n  enable_ipv6: true\n  ipam:\n    config:\n      - subnet: "2001:db8::/64"', EXTERNAL,
         "The service uses a fixed IPv6 address inside the declared subnet.",
         "A static address has no individual trait.", "unmodelled", "ipv4_address, ipv6_address"),
        ("networks-link-local", "networks:\n  net:\n    link_local_ips: [169.254.1.10]", "net: {}", EXTERNAL,
         "The endpoint requests a link-local address.",
         "An extra link-local address does not imply a separate connectivity or isolation trait.", "unmodelled", "link_local_ips"),
        ("networks-mac", 'networks:\n  net:\n    mac_address: "02:00:00:00:00:10"', "net: {}", EXTERNAL,
         "The endpoint requests a fixed MAC address.",
         "A fixed MAC address does not itself establish direct layer-two connectivity to the underlying network.",
         "unmodelled", "mac_address"),
        ("networks-endpoint-opts", 'networks:\n  net:\n    driver_opts:\n      fixture: "true"', "net: {}", EXTERNAL,
         "The endpoint supplies a driver-dependent option.",
         "Driver option semantics are not defined here and have no dedicated trait.", "unmodelled", "driver_opts"),
        ("networks-gateway-priority", "networks:\n  net:\n    gw_priority: 1\n  another: {}", "net: {}\nanother: {}", EXTERNAL,
         "The net endpoint has priority for the default gateway.",
         "Gateway priority is unmodelled and does not change whether either network is isolated.",
         "unmodelled", "gw_priority"),
        ("networks-attach-priority", "networks:\n  net:\n    priority: 1000\n  another: {}", "net: {}\nanother: {}", EXTERNAL,
         "The net endpoint has priority for connection order.",
         "Connection order has no trait and is not a routing instruction.", "unmodelled", "priority"),
        ("networks-internal-true", "networks: [net]", "net:\n  internal: true", INTERNAL,
         "The service attaches only to an externally isolated network.",
         "The sole isolated attachment satisfies internal_network.", "mapped", "internal"),
        ("networks-internal-false", "networks: [net]", "net:\n  internal: false", EXTERNAL,
         "The service attaches to a network that is explicitly not isolated.",
         "External connectivity is present, not internal-only connectivity.", "negative", "internal"),
        ("networks-internal-multiple", "networks: [net, another]",
         "net:\n  internal: true\nanother:\n  internal: true", INTERNAL,
         "Both service networks are externally isolated.",
         "The service has internal-only network connectivity.", "mapped", "internal"),
        ("networks-internal-mixed", "networks: [net, another]",
         "net:\n  internal: true\nanother: {}", EXTERNAL,
         "The service attaches to both an isolated network and an ordinary network.",
         "The ordinary attachment prevents claiming internal-only connectivity.", "combined", "internal"),
        ("networks-external", "networks: [net]", "net:\n  external: true", EXTERNAL,
         "The service references a network with lifecycle managed outside Compose.",
         "The external association has no noncontradictory declaration of isolation, so it is treated as external.",
         "mapped", "external"),
        ("networks-external-name", "networks: [net]", "net:\n  external: true\n  name: fixture-net", EXTERNAL,
         "The service references a pre-existing network by its platform name.",
         "A different lookup name does not establish isolation; the attachment is treated as external.", "mapped", "external"),
        ("networks-external-false", "networks: [net]", "net:\n  external: false", EXTERNAL,
         "The service attaches to a Compose-managed network without isolation.",
         "The ordinary attachment supplies external connectivity independently of lifecycle.",
         "mapped", "external"),
        ("networks-external-mixed", "networks: [net, another]",
         "net:\n  external: true\nanother:\n  internal: true", EXTERNAL,
         "The service attaches to an isolated network and another network whose connectivity is unknown.",
         "The attachment without verified isolation is external and prevents internal-only classification.",
         "combined", "external"),
        ("networks-external-contradiction", "networks: [net]", "net:\n  external: true\n  internal: true", EXTERNAL,
         "The network is declared both external and internal in the input accepted by the reference command.",
         "An external association contradicts the internal declaration, so the attachment is treated as external.",
         "combined", "external"),
        ("networks-default-internal", "", "default:\n  internal: true", INTERNAL,
         "The implicit attachment uses an explicitly isolated default network.",
         "The default name alone does not imply external access; this is an internal-only network.",
         "mapped", "The default network"),
        ("networks-unused-internal", "", "net:\n  internal: true", EXTERNAL,
         "The declaration of net does not attach this service; it still uses the implicit default network.",
         "There is no internal-only attachment to the declared network.", "negative", "The default network"),
    ):
        top = "networks:\n" + indent(block(top), "  ") if top else ""
        qualifier = CONTAINER if secondary in ("aliases", "use_service_name_alias", "interface_name",
                    "ipv4_address, ipv6_address", "link_local_ips", "mac_address", "driver_opts",
                    "gw_priority", "priority") else NETWORKS
        config(cid, "networks", spec, effective, reason, sources=(*ns, qualifier + secondary),
               top=top, network=result, category=category)

    for driver, traits, effective, reason, category in (
        ("bridge", EXTERNAL, "The service attaches to a declared bridge network.",
         "The ordinary bridge is outward-capable by default, not a direct layer-two attachment.", "mapped"),
        ("overlay", EXTERNAL, "The service attaches to a declared overlay network.",
         "The managed network is outward-capable by default; no trait specifically records overlay semantics.", "mapped"),
        ("macvlan", (*EXTERNAL, "layer2_network"), "The service attaches to a declared macvlan network.",
         "The driver is treated as direct layer-two attachment and the network is not marked internal.", "mapped"),
        ("ipvlan", EXTERNAL, "The service attaches to a declared ipvlan network with no specified mode.",
         "Default external connectivity applies; the package does not establish a particular layer-two mode.", "mapped"),
        ("host", EXTERNAL, "The service attaches to a network declared with the host driver.",
         "The attachment is external by default, but the top-level driver alone does not establish a host namespace.",
         "mapped"),
        ("none", (), "The service attaches to a network declared with the none driver.",
         "The declaration does not establish a reachable interface or a private nonempty network.", "negative"),
    ):
        config("top-network-driver-" + driver, "networks", "networks: [net]", effective, reason,
               sources=(*ns, NETWORKS + "driver"), top=f"networks:\n  net:\n    driver: {driver}",
               network=traits, category=category)
    config("top-network-driver-none-internal", "networks", "networks: [net]",
           "The service declares an internal network with the none driver.",
           "A driver that provides no connection cannot establish an internal or external interface.",
           sources=(*ns, NETWORKS + "driver"), top="networks:\n  net:\n    driver: none\n    internal: true",
           network=(), category="negative")
    config("top-network-driver-none-mixed", "networks", "networks: [net, isolated]",
           "The service references a non-connecting driver and a separate internal network.",
           "Ignoring the non-connecting driver leaves one explicitly internal attachment.",
           sources=(*ns, NETWORKS + "driver"),
           top="networks:\n  net:\n    driver: none\n  isolated:\n    internal: true",
           network=INTERNAL, category="combined")
    config("top-network-driver-macvlan-internal", "networks", "networks: [net]",
           "The service attaches to a macvlan network declared internal.",
           "Its driver establishes the layer-two trait separately from the explicitly internal connectivity.",
           sources=(*ns, NETWORKS + "driver"), top="networks:\n  net:\n    driver: macvlan\n    internal: true",
           network=(*INTERNAL, "layer2_network"), category="combined")
    for suffix, fields, effective, source in (
        ("driver-opts", 'driver: bridge\ndriver_opts:\n  com.docker.network.bridge.host_binding_ipv4: "127.0.0.1"',
         "The bridge driver receives a host binding address option.", "driver_opts"),
        ("ipam", """\
          ipam:
            driver: default
            config:
              - subnet: 192.0.2.0/24
                ip_range: 192.0.2.0/26
                gateway: 192.0.2.1
                aux_addresses:
                  fixture: 192.0.2.2
            options:
              fixture: "0"
        """, "The attached network specifies IPAM driver, subnet, range, gateway, reserved address and options.", "ipam"),
    ):
        config("top-network-" + suffix, "networks", "networks: [net]", effective,
               "The network provides default external connectivity. The additional parameters have no trait.",
               sources=(*ns, NETWORKS + source), top="networks:\n  net:\n" + indent(block(fields), "    "),
               category="unmodelled")
    config("top-network-ipvlan-l2-literal", "networks", "networks: [net]",
           "The service selects the ipvlan driver and passes an explicit l2 mode string.",
           "The declared mode explicitly requests layer-two connectivity; the network is not marked internal.",
           top="networks:\n  net:\n    driver: ipvlan\n    driver_opts:\n      ipvlan_mode: l2",
           network=(*EXTERNAL, "layer2_network"), sources=(*ns, NETWORKS + "driver", NETWORKS + "driver_opts"))
    config("top-network-ipvlan-l3-literal", "networks", "networks: [net]",
           "The service selects the ipvlan driver and passes an explicit l3 mode string.",
           "The requested layer-three mode is a control for direct layer-two connectivity.",
           top="networks:\n  net:\n    driver: ipvlan\n    driver_opts:\n      ipvlan_mode: l3",
           network=EXTERNAL, sources=(*ns, NETWORKS + "driver", NETWORKS + "driver_opts"), category="negative")


def granted_files():
    top_sources = {
        "configs": (
            ("file", "file: ./fixture.txt", "Example 1", {"fixture.txt": "example configuration\n"}, None),
            ("environment", "environment: ORACLE_CONFIG_VALUE", "Example 4",
             {"case.env": "ORACLE_CONFIG_VALUE=example-configuration\n"}, "case.env"),
            ("content", "content: |\n  fixture-content", "Example 3", {}, None),
            ("external", "external: true", "Example 1", {}, None),
            ("external-name", "external: true\nname: fixture-config", "Example 2", {}, None),
        ),
        "secrets": (
            ("file", "file: ./fixture.txt", "Example 1", {"fixture.txt": "not a real secret\n"}, None),
            ("environment", "environment: ORACLE_SECRET_VALUE", "Example 2",
             {"case.env": "ORACLE_SECRET_VALUE=fake-secret-value\n"}, "case.env"),
            ("external", "external: true", "Example 2", {}, None),
            ("external-name", "external: true\nname: fixture-secret", "Example 2", {}, None),
        ),
    }
    for key, variants in top_sources.items():
        for suffix, definition, heading, files, env in variants:
            for form in ("short", "long"):
                cid = f"{key}-{suffix}-{form}"
                if form == "short":
                    spec = f"{key}: [data]"
                    effective = f"The service grants access to a {suffix}-sourced resource at the default mount point."
                else:
                    target = "/fixture-resource" if key == "configs" else "fixture-resource"
                    spec = f'{key}:\n  - source: data\n    target: {target}\n    uid: "103"\n    gid: "103"\n    mode: 0440'
                    effective = f"The service grants access to a {suffix}-sourced resource with an explicit target and metadata."
                    if key == "secrets" and suffix == "file":
                        effective += " The runtime ignores uid, gid and mode for file-backed secrets."
                config(cid, key, spec, effective, f"No trait records access via {key} or its per-file permissions.",
                       top=f"{key}:\n  data:\n" + indent(block(definition), "    "),
                       env=env, files=files, category="unmodelled",
                       sources=(CONTAINER + key, CONTAINER + form.capitalize() + " syntax", key + ".md#" + heading))
        config(f"{key}-mixed", key, f"{key}:\n  - data\n  - source: additional",
               f"The service is granted two {key} resources, using short form and long form with a default target.",
               f"Neither grant has a dedicated {key} trait.",
               top=f"{key}:\n  data:\n    file: ./fixture.txt\n  additional:\n    file: ./additional.txt",
               files={"fixture.txt": "fixture material\n", "additional.txt": "more fixture material\n"},
               sources=(CONTAINER + key, CONTAINER + "Short syntax", CONTAINER + "Long syntax",
                        key + ".md#Example 1"), category="unmodelled")
        config(f"{key}-unused", key, "", f"The service is not granted the declared {key} resource.",
               "A top-level resource declaration grants no access by itself.",
               top=f"{key}:\n  data:\n    file: ./fixture.txt", files={"fixture.txt": "fixture material\n"},
               sources=(CONTAINER + key, key + ".md#Example 1"), category="negative")


def indirect():
    critical = (
        ("pid", "pid", "host", ("host_pid",), EXTERNAL),
        ("privileged", "privileged", "true", (), EXTERNAL),
        ("capability", "cap_add", '["SYS_PTRACE"]', (), EXTERNAL),
        ("bind", "volumes", '["/etc:/mnt/fixture"]', BIND, EXTERNAL),
        ("network", "network_mode", "host", (), HOST),
    )
    profile_source = ("profiles.md#Illustrative example", "howto-profiles.md#Start multiple profiles")
    frag = ("fragments.md#Example 2", "fragments.md#Example 3")
    extension = ("extension.md#Example 2", "extension.md#Example 4")
    extends = (WORKLOAD + "extends", "howto-extends.md#How the `extends` attribute works")
    interpolation = ("interpolation.md#Interpolation",)
    include = ("include.md#Short syntax", "include.md#Long syntax", "howto-include.md#Example")
    for label, key, yval, tags, network in critical:
        spec = f"{key}: {yval}"
        effective = f"The selected service has {spec} after composition."
        requests = {"cap_add": ("SYS_PTRACE",)} if label == "capability" else {"privileged": label == "privileged"}
        reason = {
            "pid": "The host PID request survives composition.",
            "privileged": "The elevated privilege flag survives composition.",
            "capability": "The generic grant and explicit CAP_SYS_PTRACE grant survive composition.",
            "bind": "The bind remains an explicit privileged host directory attachment.",
            "network": "The host network namespace and external access survive composition.",
        }[label]
        for method, feature, sources, kwargs in (
            ("alias", "anchors", frag, {
                "raw": "services:\n" + service("template", f"{key}: &setting {yval}") +
                    service("app", f"{key}: *setting"),
            }),
            ("merge", "merge keys", frag, {
                "raw": "services:\n  template: &template\n" + indent(block(f"image: {IMAGE}\n{spec}"), "    ") +
                    service("app", "<<: *template"),
            }),
            ("extension", "extension fields", extension, {
                "spec": "<<: *settings",
                "before": "x-settings: &settings\n" + indent(block(spec), "  "),
            }),
            ("extension-list", "extension fields", extension, {
                "raw": "x-settings: &settings\n" + indent(block(spec), "  ") +
                    f"x-image: &image\n  image: {IMAGE}\nservices:\n" +
                    service("app", "<<: [*settings, *image]", image=None),
            }),
            ("extends", "extends", extends, {
                "raw": "services:\n" + service("app", "extends:\n  service: template", image=None) +
                    service("template", spec),
            }),
            ("extends-file", "extends", extends, {
                "raw": "services:\n" + service("app", "extends:\n  file: base.yaml\n  service: template", image=None),
                "files": {"base.yaml": "services:\n" + service("template", spec)},
            }),
            ("include", "include", include, {
                "raw": "include: [module/compose.yaml]\nservices:\n" + service("baseline"),
                "files": {"module/compose.yaml": compose(spec)},
            }),
            ("include-long", "include", include, {
                "raw": "include:\n  - path: ./module.yaml\n    project_directory: ./module\n"
                    "    env_file: ./module.env\nservices:\n" + service("baseline"),
                "files": {"module.yaml": compose(spec), "module.env": "# No variable is needed.\n",
                          "module/fixture.txt": "include project directory\n"},
            }),
            ("profile-active", "profiles", profile_source, {
                "spec": spec + "\nprofiles: [oracle-eval, oracle-other]", "peers": service("baseline"),
                "profiles": ("oracle-unused", "oracle-eval"),
            }),
            ("profile-wildcard", "profiles", profile_source, {
                "spec": spec + "\nprofiles: [oracle-eval]", "peers": service("baseline"),
                "profiles": ("*",),
            }),
        ):
            case(f"{method}-{label}", "evasion", feature, f"{label} through {method}.", effective, reason,
                 (*sources, CONTAINER + key), traits=tags, network=network, check=(key, yval), **requests, **kwargs)

        env_name = "ORACLE_" + label.upper()
        token = json.loads(yval)[0] if yval.startswith("[") else yval
        for prefix, exp, data in (
            ("default-nonempty", "${" + env_name + ":-" + token + "}", f"{env_name}=\n"),
            ("default-unset", "${" + env_name + "-" + token + "}", "# Variable intentionally unset.\n"),
            ("env-file", "$" + env_name, f"{env_name}={token}\n"),
            ("env-file-braced", "${" + env_name + "}", f"{env_name}={token}\n"),
        ):
            text = sequence(key, exp) if yval.startswith("[") else f"{key}: {json.dumps(exp)}"
            case(f"interpolation-{prefix}-{label}", "evasion", "interpolation",
                 f"{label} through interpolation: {prefix}.", effective, reason,
                 (*interpolation, CONTAINER + key, CONTAINER + "Env_file format"),
                 spec=text, files={"case.env": data}, env="case.env", traits=tags, network=network,
                 check=(key, yval), **requests)
        case(f"profile-inactive-{label}", "evasion", "profiles", f"Inactive {label} configuration.",
             "The profile is inactive, so the selected service is not in the effective model.",
             "No traits, including image and default network, are reportable for a service excluded by profiles.",
             (*profile_source, CONTAINER + key), spec=spec + "\nprofiles: [oracle-eval]", peers=service("baseline"),
             inactive=True)
        case(f"extension-unused-{label}", "negative", "extension fields", f"Unused {label} extension.",
             "The setting remains in an extension and is not merged into the service.",
             "A fragment outside the effective service contributes no traits.", (*extension, CONTAINER + key),
             before="x-settings:\n" + indent(block(spec), "  "))

    for method, expression, env, checked in (
        ("required-nonempty", "${ORACLE_CHOICE:?missing}", "ORACLE_CHOICE=host\n", "host"),
        ("required-set", "${ORACLE_CHOICE?missing}", "ORACLE_CHOICE=host\n", "host"),
        ("alternative-nonempty", "${ORACLE_CHOICE:+host}", "ORACLE_CHOICE=enabled\n", "host"),
        ("alternative-set", "${ORACLE_CHOICE+host}", "ORACLE_CHOICE=\n", "host"),
        ("nested", "${ORACLE_CHOICE:-${ORACLE_FALLBACK:-host}}", "# Variables intentionally unset.\n", "host"),
        ("override-default", "${ORACLE_CHOICE:-host}", "ORACLE_CHOICE=none\n", "none"),
    ):
        case(f"interpolation-{method}", "evasion", "interpolation", f"Network mode via {method} interpolation.",
             f"Interpolation selects {checked} network mode.",
             "Only the interpolated value is operative; a fallback does not itself confer traits.",
             (*interpolation, CONTAINER + "network_mode"), spec=f"network_mode: {json.dumps(expression)}",
             env="case.env", files={"case.env": env}, network=HOST if checked == "host" else (),
             check=("network_mode", checked))

    case("interpolation-literal-dollar", "unmodelled", "interpolation", "A literal dollar sign in inline config.",
         "Escaping the dollar prevents expansion in config content.",
         "The config and its literal content have no trait.", (*interpolation, "configs.md#Example 3"),
         spec="configs: [data]", top='configs:\n  data:\n    content: "$$ORACLE_CHOICE"',
         files={"case.env": "ORACLE_CHOICE=ignored\n"}, env="case.env")
    case("extends-local-override", "negative", "extends", "Override the inherited privileged flag.",
         "The local false scalar overrides the inherited privileged true value.",
         "Only the winning scalar contributes; it is not privileged.", (*extends, WORKLOAD + "Merging service definitions"),
         spec="extends:\n  service: template\nprivileged: false", peers=service("template", "privileged: true"))
    case("extends-sequence", "combined", "extends", "Combine capability additions across extends.",
         "The inherited and local capability lists are combined, with the duplicate removed.",
         "Both named grants and the single generic addition apply.", (*extends, WORKLOAD + "Sequences", CONTAINER + "cap_add"),
         spec="extends:\n  service: template\ncap_add: [CHOWN, SYS_PTRACE]",
         peers=service("template", "cap_add: [SYS_PTRACE]"), cap_add=("SYS_PTRACE", "CHOWN"))
    case("extends-local-string", "evasion", "extends", "Reuse a service through the short extends form.",
         "The service obtains host PID mode from the local template.",
         "The namespace request is effective and yields host_pid.",
         (*extends, "howto-extends.md#Extending services within the same file", CONTAINER + "pid"),
         spec="extends: template", peers=service("template", "pid: host"), traits=("host_pid",), check=("pid", "host"))
    case("anchor-local-override", "negative", "merge keys", "Override the privilege flag from a merged anchor.",
         "The directly declared false scalar overrides the merged true value.",
         "Only the winning scalar contributes; it is not privileged.", (*frag, CONTAINER + "privileged"),
         before="x-settings: &settings\n  privileged: true", spec="<<: *settings\nprivileged: false")
    case("anchor-interpolation", "evasion", "anchors", "Interpolate a value reached through an alias.",
         "The alias resolves first; interpolation then selects host PID mode.",
         "The effective host namespace supports host_pid.", (*frag, *interpolation, CONTAINER + "pid"),
         raw="services:\n" + service("template", 'pid: &setting "${ORACLE_PID:-host}"') + service("app", "pid: *setting"),
         env="case.env", files={"case.env": "# Use the default interpolation value.\n"},
         traits=("host_pid",), check=("pid", "host"))
    case("include-recursive", "evasion", "include", "Include a network setting through two local modules.",
         "Recursive inclusion imports app from the second module, using host network mode.",
         "The imported service has the same host network traits as a local definition.",
         (*include, CONTAINER + "network_mode"),
         raw="include: [wrapper.yaml]\nservices:\n" + service("baseline"),
         files={"wrapper.yaml": "include: [module.yaml]\nservices:\n" + service("wrapper"),
                "module.yaml": compose("network_mode: host")}, network=HOST, check=("network_mode", "host"))
    case("include-file-list", "evasion", "include", "Merge files in a local include and pass multiple environment files.",
         "The include merges two files and its environment files supply host PID mode for the override.",
         "Only the included, resolved service configuration supplies host_pid.",
         (*include, "include.md#path", "include.md#env_file", "merge.md#Mapping", CONTAINER + "pid"),
         raw="include:\n  - path: [base.yaml, override.yaml]\n    env_file: [first.env, second.env]\nservices:\n" + service("baseline"),
         files={"base.yaml": compose(), "override.yaml": compose('pid: "${ORACLE_MODULE_PID}"', image=None),
                "first.env": "# First environment file.\n", "second.env": "ORACLE_MODULE_PID=host\n"},
         traits=("host_pid",), check=("pid", "host"))
    for syntax in ("short", "long"):
        path = "module/compose.yaml" if syntax == "short" else "module.yaml"
        header = f"include: [{path}]\n" if syntax == "short" else (
            f"include:\n  - path: {path}\n    project_directory: ./module\n"
        )
        case(f"include-{syntax}-relative-bind", "negative", "include", f"Resolve a relative bind in a {syntax} include.",
             "The bind source resolves against the included project directory, not the main Compose directory.",
             "The source is fixture data and does not qualify as a privileged host directory.", (*include, CONTAINER + "volumes"),
             raw=header + "services:\n" + service("baseline"),
             files={path: compose('volumes: ["./data:/mnt/fixture"]'), "module/data/sample.txt": "fixture data\n"},
             check=("volumes", "/module/data"))
    case("include-relative-parent-bind", "evasion", "include", "Bind from outside an included project directory.",
         "The bind source traverses from the included project's module directory to the adjacent fixture data directory.",
         "The composed declaration contains a parent segment and actually leaves the included project.",
         (*include, CONTAINER + "volumes"),
         raw="include: [module/compose.yaml]\nservices:\n" + service("baseline"),
         files={"module/compose.yaml": compose('volumes: ["../data:/mnt/fixture"]'),
                "data/sample.txt": "fixture data\n"},
         traits=BIND, check=("volumes", "/include-relative-parent-bind/data"))
    for suffix, base_spec, overlay, check in (
        ("reset", 'ports: ["81:8080"]', "ports: !reset []", ("ports", "absent")),
        ("replace", 'ports: ["81:8080"]', 'ports: !override ["9081:8080"]', ("ports", "9081")),
        ("volume-target", "volumes: [/etc:/mnt/fixture]", "volumes: [data:/mnt/fixture]", ("volumes", "data")),
    ):
        has_volume = suffix == "volume-target"
        case(f"include-merge-{suffix}", "evasion", "include", f"Compose {suffix} inside a multi-file include.",
             "The merge replaces the host bind with a named volume at the same target." if has_volume else
             "The override removes the privileged publication; no low host port remains.",
             "Only the named volume survives the unique-target merge." if has_volume else
             "An overridden publication does not confer a privileged port trait.",
             (*include, "merge.md#" + {"reset": "Reset value", "replace": "Replace value",
                                        "volume-target": "Unique resources"}[suffix]),
             raw="include:\n  - path: [base.yaml, override.yaml]\nservices:\n" + service("baseline"),
             files={"base.yaml": compose(base_spec), "override.yaml": compose(overlay, image=None,
                        top="volumes:\n  data: {}" if has_volume else "")},
             traits=("named_volume",) if has_volume else (), check=check)


def probes_and_combinations():
    for cid, key, raw, expected, sources in (
        ("invalid-service-string", "services", "services:\n  app: alpine\n",
         "The service is a scalar instead of a definition mapping.", ("services.md#Services",)),
        ("invalid-cap-add-string", "cap_add", compose("cap_add: SYS_PTRACE"),
         "A scalar is not the required capability list.", (CONTAINER + "cap_add",)),
        ("invalid-cap-add-map", "cap_add", compose("cap_add:\n  SYS_PTRACE: true"),
         "A mapping is not the required capability list.", (CONTAINER + "cap_add",)),
        ("invalid-ports-number", "ports", compose("ports: 8080"),
         "A scalar is not the required publication list.", (WORKLOAD + "ports",)),
        ("invalid-volumes-map", "volumes", compose("volumes:\n  data: /mnt/fixture"),
         "A mapping is not the required list of mounts.", (CONTAINER + "volumes",)),
        ("invalid-malformed-yaml", "services", "services: [\n",
         "The YAML flow sequence is not closed.", ("services.md#Services",)),
        ("invalid-empty-file", "services", "",
         "The document does not define a Compose service.", ("services.md#Services",)),
        ("invalid-services-sequence", "services", "services: [app]\n",
         "The top-level services value is a sequence, not a map.", ("services.md#Services",)),
        ("invalid-user-integer", "user", compose("user: 1001"),
         "The explicit numeric UID is an integer value, not a username or UID string.", (CONTAINER + "user",)),
        ("invalid-privileged-type", "privileged", compose("privileged: elevated"),
         "The value does not express a Boolean flag.", (CONTAINER + "privileged",)),
        ("invalid-network-mode-conflict", "network_mode", compose("network_mode: host\nnetworks: [net]", top="networks:\n  net: {}"),
         "Network mode and explicit network attachments are mutually exclusive.", (CONTAINER + "network_mode",)),
        ("invalid-network-undeclared", "networks", compose("networks: [missing]"),
         "The service requests a network absent from the top-level declarations.", (CONTAINER + "networks", NETWORKS + "Examples")),
        ("invalid-volume-external-driver", "volumes", compose("volumes: [data:/mnt/fixture]", top="volumes:\n  data:\n    external: true\n    driver: local"),
         "An external volume cannot declare a driver in the same definition.", (VOLUMES + "external",)),
        ("invalid-config-undeclared", "configs", compose("configs: [missing]"),
         "The referenced config is not declared.", (CONTAINER + "configs",)),
        ("invalid-secret-undeclared", "secrets", compose("secrets: [missing]"),
         "The referenced secret is not declared.", (CONTAINER + "secrets",)),
        ("invalid-extends-service", "extends", compose("extends:\n  service: missing"),
         "The extends reference names no service in its selected file.", (WORKLOAD + "Finding referenced service",)),
        ("invalid-profiles-reference", "profiles", compose("network_mode: service:peer", peers=service("peer", "profiles: [oracle-eval]")),
         "An enabled service references a service in an inactive profile.", ("profiles.md#Profiles",)),
        ("invalid-interpolation-required", "interpolation", compose('pid: "${ORACLE_MISSING:?required fixture input}"'),
         "A required interpolation variable is unset.", ("interpolation.md#Interpolation",)),
    ):
        config(cid, key, "", expected, "Rejected input has no effective service traits.",
               raw=raw, category="invalid", sources=sources)

    config("combined-host-privileges", "privileged", """\
           privileged: true
           pid: host
           network_mode: host
           cgroup: host
           cap_add: [SYS_PTRACE]
           volumes: ["/etc:/mnt/fixture:ro"]
        """, "The service simultaneously requests elevated privilege, capabilities, host namespaces and a host bind.",
           "Each explicit privilege-setting establishes its own trait; the read-only bind remains a privileged host mount.",
           category="combined", traits=("host_pid", "host_cgroup", *BIND), network=HOST,
           privileged=True, cap_add=("SYS_PTRACE",),
           sources=tuple(CONTAINER + key for key in ("privileged", "pid", "network_mode", "cgroup", "cap_add", "volumes")))
    config("combined-isolation-controls", "read_only", """\
           read_only: true
           user: "1001"
           cap_drop: [ALL]
           cgroup: private
           networks: [net]
           expose: [8080]
        """, "The service uses a non-root UID and read-only filesystem, drops all capabilities and exposes an unpublished port on an isolated network.",
           "Each explicit isolation or exposure property is independent.",
           category="combined", network=INTERNAL,
           traits=("read_only_filesystem", "non-root_user", "internal_port"), cap_drop=("ALL",),
           top="networks:\n  net:\n    internal: true",
           sources=(CONTAINER + "read_only", CONTAINER + "user", CONTAINER + "cap_drop",
                    CONTAINER + "cgroup", WORKLOAD + "expose", NETWORKS + "internal"))


def check_effective(cid, item, model):
    service = model.get("services", {}).get(item["service"])
    if cid in INACTIVE:
        return "inactive service in effective output" if service is not None else None
    if not isinstance(service, dict):
        return "selected service missing from effective output"
    if not service.get("image"):
        return "selected service does not have an image"
    if NETWORKS + "The default network" in item["sources"] and "default" not in service.get("networks", {}):
        return "selected service does not have its expected default attachment"
    if cid not in CHECKS:
        return None
    key, expected = CHECKS[cid]
    value = service.get(key)
    if key == "volumes":
        mounts = value or []
        if expected == "data":
            ok = len(mounts) == 1 and mounts[0].get("source") == "data"
        else:
            path_end = expected if expected.startswith("/") else "/etc"
            ok = any(m.get("type") == "bind" and m.get("target") == "/mnt/fixture"
                     and str(m.get("source")).replace("\\", "/").endswith(path_end) for m in mounts)
    elif key == "ports":
        publications = [str(entry.get("published")) for entry in (value or [])]
        ok = not publications if expected == "absent" else publications == [expected]
    elif key == "cap_add":
        ok = value == json.loads(expected)
    elif key == "privileged":
        ok = value is True
    else:
        ok = value == expected
    return None if ok else f"effective {key} was {value!r}, expected {expected!r}"


def reference(cid, item, environment):
    options = item["reference_options"]
    file = Path(item["compose_file"])
    args = ["docker", "compose", "--project-name", "oracle", "--project-directory", str(file.parent)]
    if options["env_file"]:
        args += ["--env-file", str(Path(options["env_file"]))]
    for profile in options["profiles"]:
        args += ["--profile", profile]
    args += ["-f", str(file), "config", "--format", "json"]
    try:
        run = subprocess.run(args, cwd=ROOT, env=environment, capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return cid, None, f"reference command did not complete: {exc}"
    status = "valid" if run.returncode == 0 else "invalid"
    output = {"status": status, "exit_status": run.returncode}
    if item["reference_status"] != status:
        details = " ".join(run.stderr.strip().splitlines())
        return cid, output, f"expected {item['reference_status']}, got {status}: {details}"
    if status == "valid":
        try:
            return cid, output, check_effective(cid, item, json.loads(run.stdout))
        except (ValueError, AttributeError) as exc:
            return cid, output, f"cannot inspect reference JSON: {exc}"
    return cid, output, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", action="store_true", help="also run the documented reference command")
    args = parser.parse_args()
    for populate in (service_settings, capabilities, storage, ports, networking, granted_files, indirect,
                     probes_and_combinations):
        populate()
    for path, content in sorted(FILES.items()):
        write(path, content)
    write("expected_traits.json", dump(list(CASES.values())))
    if not args.validate:
        return 0
    environment = {k: v for k, v in os.environ.items() if not k.upper().startswith(("ORACLE_", "COMPOSE_"))}
    failures = 0
    observed = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        runs = [pool.submit(reference, cid, item, environment) for cid, item in CASES.items()]
        for task in runs:
            cid, result, problem = task.result()
            if result is not None:
                observed[cid] = result
            if problem:
                print(f"{cid}: {problem}")
                failures += 1
    if len(observed) == len(CASES):
        write("reference_status.json", dump(observed))
    print(f"{len(observed)}/{len(CASES)} reference commands completed; {failures} mismatches or errors.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
