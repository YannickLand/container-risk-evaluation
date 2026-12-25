"""Compose model, YAML emitter, and equivalence relations for the stability evaluation (Card Q1.1).

A Compose document is a plain Python structure (dict, list, str, int, bool, None) extended by
Anchor, Alias, and the merge key "<<".  Relations transform the model; the emitter renders it with
random layout options.  Everything is deterministic for a given random generator.
"""

from __future__ import annotations

import copy
import random
import re
from dataclasses import dataclass


@dataclass
class Anchor:
    name: str
    value: object


@dataclass
class Alias:
    name: str


# ---------------------------------------------------------------------------------------------
# Emitter
# ---------------------------------------------------------------------------------------------

RESERVED = {"true", "false", "yes", "no", "on", "off", "null", "~", "y", "n"}
PLAIN = re.compile(r"^[A-Za-z_/.~][A-Za-z0-9_./~-]*$")


@dataclass
class Style:
    indent: int = 2
    seq_indent: bool = False
    flow_lists: bool = False
    flow_maps: bool = False
    quote: str = "plain"  # plain | double | single
    comments: bool = False
    eol: str = "\n"
    final_newline: bool = True
    doc_start: bool = False

    def describe(self) -> dict:
        return dict(self.__dict__)


def scalar(value, style: Style) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    text = str(value)
    plain_ok = bool(PLAIN.match(text)) and text.lower() not in RESERVED
    if style.quote == "plain" and plain_ok:
        return text
    if style.quote == "single":
        return "'" + text.replace("'", "''") + "'"
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def inline(value, style: Style) -> str:
    if isinstance(value, Alias):
        return "*" + value.name
    if isinstance(value, Anchor):
        return "&" + value.name + " " + inline(value.value, style)
    if isinstance(value, list):
        return "[" + ", ".join(inline(v, style) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ", ".join(f"{k}: {inline(v, style)}" for k, v in value.items()) + "}"
    return scalar(value, style)


def _is_block(value, style: Style) -> bool:
    if isinstance(value, Anchor):
        return _is_block(value.value, style)
    if isinstance(value, list):
        return bool(value) and not style.flow_lists
    if isinstance(value, dict):
        return bool(value) and not style.flow_maps
    return False


def _emit_mapping(mapping: dict, indent: int, style: Style, out: list[str]) -> None:
    pad = " " * indent
    for key, value in mapping.items():
        head = f"{pad}{key}:"
        anchor = ""
        inner = value
        if isinstance(value, Anchor):
            anchor = " &" + value.name
            inner = value.value
        if isinstance(inner, Alias):
            out.append(f"{head}{anchor} *{inner.name}")
        elif _is_block(inner, style):
            out.append(head + anchor)
            if isinstance(inner, dict):
                _emit_mapping(inner, indent + style.indent, style, out)
            else:
                _emit_sequence(inner, indent + (style.indent if style.seq_indent else 0), style, out)
        elif inner is None and not anchor:
            out.append(head)
        else:
            out.append(f"{head}{anchor} {inline(inner, style)}")


def _emit_sequence(items: list, indent: int, style: Style, out: list[str]) -> None:
    pad = " " * indent
    for item in items:
        if isinstance(item, dict) and item and not style.flow_maps:
            sub: list[str] = []
            _emit_mapping(item, indent + style.indent, style, sub)
            out.append(pad + "-" + " " * (style.indent - 1) + sub[0][indent + style.indent :])
            out.extend(sub[1:])
        else:
            out.append(f"{pad}- {inline(item, style)}")


def emit(document: dict, style: Style, rng: random.Random | None = None) -> str:
    out: list[str] = []
    _emit_mapping(document, 0, style, out)
    if style.comments and rng is not None:
        decorated: list[str] = []
        for line in out:
            if rng.random() < 0.12:
                lead = len(line) - len(line.lstrip(" "))
                decorated.append(" " * lead + "# note " + str(rng.randrange(100)))
            if rng.random() < 0.15 and "#" not in line:
                line = line + "  # trailing note"
            decorated.append(line)
        out = decorated
    if style.doc_start:
        out.insert(0, "---")
    text = style.eol.join(out)
    return text + (style.eol if style.final_newline else "")


def random_style(rng: random.Random) -> Style:
    return Style(
        indent=rng.choice([2, 4]),
        seq_indent=rng.random() < 0.5,
        flow_lists=rng.random() < 0.3,
        flow_maps=rng.random() < 0.15,
        quote=rng.choice(["plain", "plain", "double", "single"]),
        comments=rng.random() < 0.5,
        eol=rng.choice(["\n", "\r\n"]),
        final_newline=rng.random() < 0.8,
        doc_start=rng.random() < 0.2,
    )


# ---------------------------------------------------------------------------------------------
# Relations (model level)
# ---------------------------------------------------------------------------------------------

INTERCHANGEABLE = ("cap_add", "cap_drop", "ports", "expose", "volumes", "devices")
B1_KEYS = ("labels", "container_name", "restart", "healthcheck", "logging", "stop_grace_period")


def _services(doc: dict) -> dict:
    return doc["services"]


def _shuffled(d: dict, rng: random.Random) -> dict:
    keys = list(d)
    rng.shuffle(keys)
    return {k: d[k] for k in keys}


def a1_order(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    for name, service in _services(new).items():
        for key in INTERCHANGEABLE:
            if isinstance(service.get(key), list) and len(service[key]) > 1:
                rng.shuffle(service[key])
        _services(new)[name] = _shuffled(service, rng)
    new["services"] = _shuffled(_services(new), rng)
    return _shuffled(new, rng)


def _normalise_cap(name: str, rng: random.Random) -> str:
    base = name[4:] if name.upper().startswith("CAP_") else name
    base = rng.choice([base.upper(), base.lower(), "".join(c.upper() if rng.random() < 0.5 else c.lower() for c in base)])
    return ("CAP_" + base) if rng.random() < 0.5 else base


def a2_capability_names(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    changed = False
    for service in _services(new).values():
        for key in ("cap_add", "cap_drop"):
            if isinstance(service.get(key), list) and service[key]:
                service[key] = [_normalise_cap(c, rng) for c in service[key]]
                changed = True
    return new if changed else None


_SHORT_PORT = re.compile(r"^(?:(?P<ip>[0-9.]+):)?(?P<pub>[0-9]+):(?P<target>[0-9]+)(?:/(?P<proto>tcp|udp))?$")


def a3_ports(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    changed = False
    for service in _services(new).values():
        ports = service.get("ports")
        if not isinstance(ports, list):
            continue
        out = []
        for entry in ports:
            m = _SHORT_PORT.match(entry) if isinstance(entry, str) else None
            if m:
                long = {"target": int(m["target"]), "published": m["pub"]}
                if m["ip"]:
                    long["host_ip"] = m["ip"]
                if m["proto"] or rng.random() < 0.5:
                    long["protocol"] = m["proto"] or "tcp"
                out.append(long)
                changed = True
            elif (
                isinstance(entry, dict)
                and set(entry) <= {"target", "published", "host_ip", "protocol", "mode"}
                and entry.get("mode", "ingress") == "ingress"
                and "published" in entry
                and "target" in entry
            ):
                text = f"{entry['published']}:{entry['target']}"
                if entry.get("host_ip"):
                    text = f"{entry['host_ip']}:{text}"
                if entry.get("protocol", "tcp") != "tcp":
                    text += "/" + entry["protocol"]
                out.append(text)
                changed = True
            else:
                out.append(entry)
        service["ports"] = out
    return new if changed else None


def _a4(doc: dict, wanted):
    new = copy.deepcopy(doc)
    changed = False
    for service in _services(new).values():
        volumes = service.get("volumes")
        if not isinstance(volumes, list):
            continue
        out = []
        for entry in volumes:
            parts = entry.split(":") if isinstance(entry, str) else []
            if parts and len(parts) in (2, 3) and wanted(parts[0]) and (len(parts) == 2 or parts[2] == "ro"):
                long = {"type": "bind", "source": parts[0], "target": parts[1]}
                if len(parts) == 3:
                    long["read_only"] = True
                out.append(long)
                changed = True
            elif (
                isinstance(entry, dict)
                and entry.get("type") == "bind"
                and set(entry) <= {"type", "source", "target", "read_only"}
                and wanted(entry["source"])
            ):
                out.append(f"{entry['source']}:{entry['target']}" + (":ro" if entry.get("read_only") else ""))
                changed = True
            else:
                out.append(entry)
        service["volumes"] = out
    return new if changed else None


def a4_volumes(doc: dict, rng: random.Random):
    return _a4(doc, lambda s: s.startswith("/"))


def a4_relative(doc: dict, rng: random.Random):
    return _a4(doc, lambda s: s.startswith("./"))


def a5_networks(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    changed = False
    for service in _services(new).values():
        nets = service.get("networks")
        if isinstance(nets, list):
            service["networks"] = {n: None for n in nets}
            changed = True
        elif isinstance(nets, dict) and nets and all(v is None for v in nets.values()):
            service["networks"] = list(nets)
            changed = True
    return new if changed else None


def a7_anchors(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    services = _services(new)
    changed = False
    counter = 0
    candidates = [n for n, s in services.items() if len([k for k in s if k != "image"]) >= 2]
    if candidates and rng.random() < 0.8:
        target = rng.choice(candidates)
        keys = [k for k in services[target] if k != "image"]
        subset = rng.sample(keys, rng.randint(2, min(3, len(keys))))
        counter += 1
        label = f"base{counter}"
        shared = {k: services[target][k] for k in subset}
        rest = {k: v for k, v in services[target].items() if k not in subset}
        services[target] = {"<<": Alias(label), **rest}
        top = {f"x-{label}": Anchor(label, shared)}
        top.update(new)
        new = top
        services = new["services"]
        changed = True
    occurrences: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for name, service in services.items():
        for key, value in service.items():
            if key != "<<" and isinstance(value, list) and value:
                occurrences.setdefault((key, repr(value)), []).append((name, key))
    for (key, _), places in occurrences.items():
        if len(places) >= 2:
            counter += 1
            label = f"v{counter}"
            first_service, first_key = places[0]
            services[first_service][first_key] = Anchor(label, services[first_service][first_key])
            for service_name, service_key in places[1:]:
                services[service_name][service_key] = Alias(label)
            changed = True
    return new if changed else None


def a9_version(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    if "version" in new:
        del new["version"]
        return new
    top = {"version": rng.choice(["3.8", "3", "3.9"])}
    top.update(new)
    return top


def b1_scope_bound(doc: dict, rng: random.Random):
    new = copy.deepcopy(doc)
    changed = False
    for name, service in _services(new).items():
        present = [k for k in B1_KEYS if k in service]
        if present and rng.random() < 0.5:
            del service[rng.choice(present)]
            changed = True
            continue
        key = rng.choice(B1_KEYS)
        if key in service:
            continue
        service[key] = {
            "labels": {"org.example.note": "stability-check"},
            "container_name": f"{name}-ctr",
            "restart": rng.choice(["unless-stopped", "always", "no"]),
            "healthcheck": {"test": ["CMD", "true"], "interval": "30s"},
            "logging": {"driver": "json-file", "options": {"max-size": "10m"}},
            "stop_grace_period": "20s",
        }[key]
        changed = True
    return new if changed else None


MODEL_RELATIONS = {
    "A1": (a1_order, "order of services, mapping keys, and entries of order-insensitive lists (cap_add, cap_drop, ports, expose, volumes, devices; network lists excluded because their order can select the primary network)"),
    "A2": (a2_capability_names, "capability names with or without the CAP_ prefix and in different letter case"),
    "A3": (a3_ports, "ports in short and long syntax"),
    "A4": (a4_volumes, "absolute bind volumes in short and long syntax"),
    "A5": (a5_networks, "service networks as list or as map without options"),
    "A7": (a7_anchors, "YAML anchors, aliases, and merge keys versus the expanded form"),
    "A9": (a9_version, "presence of the obsolete top-level version key"),
    "B1": (b1_scope_bound, "keys outside the modelled scope: labels, container_name, restart, healthcheck, logging, stop_grace_period"),
}
RELATION_TEXT = {
    **{k: v[1] for k, v in MODEL_RELATIONS.items()},
    "A8": "YAML layout: flow versus block style, comments, indentation, quoting, line endings, trailing newline, document start marker",
    "A4r": "relative bind volumes in short and long syntax (probe: prediction 3 of Card Q1.1 expects a violation)",
}
RELATION_CLASS = {"A1": "A", "A2": "A", "A3": "A", "A4": "A", "A4r": "A (probe)", "A5": "A", "A7": "A", "A8": "A", "A9": "A", "B1": "B"}
DEFERRED = {
    "A6": "struck: user as string versus number; the reference rejects a numeric user (services.<name>.user must be a string), so the pair is not valid Compose input",
    "A10": "tested in the harness, not generated here: override key forms (NET-2, NET_2, csro:NET_2, category) and override file formats (inline JSON, .conf, JSON file) are a tool interface, not Compose input",
}
