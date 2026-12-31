"""Strict, closed inventory format. Never reproduce untrusted values in errors."""
import json
import re
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024
MAX_NODES = 1024
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,62}")
CLASSES = {"AppVM", "TemplateVM", "StandaloneVM", "DispVM", "AdminVM", "Unknown"}
REQUIRED = {"name", "class", "template", "netvm", "provides_network"}
WARN_FIELDS = {"class", "template", "netvm", "provides_network", "include_in_backups"}
OPTIONAL = {"include_in_backups", "role"}


class Invalid(ValueError):
    """Invalid or unsupported input."""


def require(condition, reason):
    if not condition:
        raise Invalid(reason)


def _unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def _name(value):
    require(type(value) is str and NAME.fullmatch(value), "invalid qube name")


def _choice(value, choices):
    require(type(value) is str and value in choices, "invalid field value")


def _fields(obj, keys, optional=frozenset()):
    require(type(obj) is dict and keys <= obj.keys() <= keys | optional,
            "missing or unexpected field")


def validate(data):
    _fields(data, {"schema_version", "complete", "qubes", "warnings"})
    require(type(data["schema_version"]) is int and data["schema_version"] == 1,
            "unsupported schema version")
    require(type(data["complete"]) is bool, "complete must be boolean")
    nodes = data["qubes"]
    warnings = data["warnings"]
    require(type(nodes) is list and 0 < len(nodes) <= MAX_NODES, "invalid qube count")
    require(type(warnings) is list and len(warnings) <= len(WARN_FIELDS)*len(nodes),
            "invalid warning count")
    names = set()
    required_warnings = set()
    for q in nodes:
        _fields(q, REQUIRED, OPTIONAL)
        name = q["name"]
        _name(name)
        require(name not in names, "duplicate qube")
        names.add(name)
        _choice(q["class"], CLASSES)
        if q["class"] == "Unknown":
            required_warnings.add((name, "class"))
        if "role" in q:
            _choice(q["role"], {"vault"})
        if q["template"] is not None:
            _name(q["template"])
        for key in ("provides_network", "include_in_backups"):
            if key in q:
                require(type(q[key]) is bool or q[key] is None, "invalid property")
                if q[key] is None:
                    required_warnings.add((name, key))
        net = q["netvm"]
        _fields(net, {"origin", "value"})
        _choice(net["origin"], {"explicit", "inherited", "unknown"})
        if net["origin"] == "unknown":
            require(net["value"] is None, "unknown network must be null")
            required_warnings.add((name, "netvm"))
        elif net["value"] is not None:
            _name(net["value"])
    seen = set()
    by_name = {q["name"]: q for q in nodes}
    for warn in warnings:
        _fields(warn, {"qube", "field"})
        _name(warn["qube"])
        _choice(warn["field"], WARN_FIELDS)
        pair = warn["qube"], warn["field"]
        require(pair[0] in names and pair not in seen, "orphan or duplicate warning")
        require(pair in required_warnings or
                (pair[1] == "template" and by_name[pair[0]]["template"] is None),
                "warning contradicts property")
        seen.add(pair)
    require(required_warnings <= seen, "unknown field without warning")
    require(data["complete"] == (not warnings), "inconsistent completeness")
    return dict(data, qubes=sorted(nodes, key=lambda q: q["name"]),
                warnings=sorted(warnings, key=lambda w: (w["qube"], w["field"])))


def loads(raw):
    require(len(raw) <= MAX_BYTES, "input exceeds 2 MiB")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    except Invalid:
        raise
    except (ValueError, RecursionError):
        raise Invalid("invalid UTF-8 JSON") from None
    return validate(data)


def load(path):
    p = Path(path)
    require(p.is_file(), "regular input file required")
    with p.open("rb") as stream:
        return loads(stream.read(MAX_BYTES + 1))


def dumps(data):
    return json.dumps(validate(data), sort_keys=True, indent=2, allow_nan=False) + "\n"


def sanitize(data):
    """Stable aliases within this snapshot, including dangling references."""
    data = validate(data)
    names = {q["name"] for q in data["qubes"]}
    for q in data["qubes"]:
        names.update(x for x in (q["template"], q["netvm"]["value"]) if x)
    prefix = "node"
    while any(n.startswith(prefix + "-") for n in names):
        prefix += "x"
    aliases = {name: f"{prefix}-{i:04d}" for i, name in enumerate(sorted(names), 1)}
    nodes = []
    for q in data["qubes"]:
        net = q["netvm"]
        nodes.append(dict(q, name=aliases[q["name"]], template=aliases.get(q["template"]),
                          netvm=dict(net, value=aliases.get(net["value"]))))
    warnings = [dict(w, qube=aliases[w["qube"]]) for w in data["warnings"]]
    return validate(dict(data, qubes=nodes, warnings=warnings))
