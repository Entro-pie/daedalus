"""Only configured dependencies. No network observations or active probes."""


def parent(q, graph):
    return q["netvm"]["value"] if graph == "network" else q["template"]


def trace(data, name, graph="network"):
    nodes = {q["name"]: q for q in data["qubes"]}
    unknown = {(w["qube"], w["field"]) for w in data["warnings"]}
    field = "netvm" if graph == "network" else "template"
    route = []
    seen = set()
    while name is not None:
        route.append(name)
        if name in seen:
            return route, "cycle"
        if name not in nodes:
            return route, "missing"
        if (name, field) in unknown:
            return route, "unknown"
        seen.add(name)
        name = parent(nodes[name], graph)
    return route, "end"


def cycles(nodes, graph):
    done = set()
    for start in sorted(nodes):
        path, positions = [], {}
        name = start
        while name in nodes and name not in done:
            if name in positions:
                loop = path[positions[name]:]
                first = loop.index(min(loop))
                yield loop[first:] + loop[:first]
                break
            positions[name] = len(path)
            path.append(name)
            name = parent(nodes[name], graph)
        done.update(path)


def diagnose(data):
    result = []
    nodes = {q["name"]: q for q in data["qubes"]}

    def add(level, code, name, related=None):
        result.append(dict(level=level, code=code, qube=name, related=related))

    for w in data["warnings"]:
        add("unknown", "unknown_" + w["field"], w["qube"])
    for name, q in nodes.items():
        dest = parent(q, "network")
        if q.get("role") == "vault" and dest:
            add("error", "vault_connected", name, dest)
        if dest and dest not in nodes:
            add("error", "missing_netvm", name, dest)
        elif dest and nodes[dest]["provides_network"] is False:
            add("error", "not_a_provider", name, dest)
        if q["template"] and q["template"] not in nodes:
            add("error", "missing_template", name, q["template"])
        if q.get("include_in_backups") is False:
            add("review", "backup_excluded", name)
    for graph in ("network", "template"):
        for loop in cycles(nodes, graph):
            add("error", graph + "_cycle", loop[0], loop)
    return result


def mermaid(data, graph):
    ids = {q["name"]: f"q{i}" for i, q in enumerate(data["qubes"])}
    lines = ["flowchart TD"]
    for name, key in ids.items():
        lines.append(f'  {key}["{name}"]')
    field = "netvm" if graph == "network" else "template"
    unknown = {(w["qube"], w["field"]) for w in data["warnings"]}
    for q in data["qubes"]:
        key, dest = ids[q["name"]], parent(q, graph)
        if (q["name"], field) in unknown:
            lines.append(f'  {key} -.-> u{key}["?"]')
        elif dest:
            if dest not in ids:
                ids[dest] = f"missing{len(ids)}"
                lines.append(f'  {ids[dest]}["{dest} (missing)"]')
            lines.append(f"  {key} --> {ids[dest]}")
    return "\n".join(lines)


def changes(before, after):
    """Compare private snapshots by exact name. Never infer a rename or removal."""
    old, new = [{q["name"]: q for q in inv["qubes"]} for inv in (before, after)]
    out = []
    for name in sorted(old.keys() | new.keys()):
        if name not in old or name not in new:
            out.append({"qube": name, "change": "only_after" if name in new else "only_before"})
            continue
        for key in sorted(old[name].keys() | new[name].keys()):
            a, b = old[name], new[name]
            if key not in a or key not in b or a[key] != b[key]:
                out.append({"qube": name, "field": key, "change": "property",
                            "before": a.get(key, "not_collected"), "after": b.get(key, "not_collected")})
    if before["warnings"] != after["warnings"]:
        out.append({"change": "warnings", "before": before["warnings"], "after": after["warnings"]})
    return out


def conventions(data):
    """Report naming coincidences only. Provenance stays unverified.

    The strongest offline signal used here is a naming convention combined with
    the matching template relationship and class. Qubes tags, labels or Salt
    state records would be stronger evidence, but they are not collected and
    Salt content is never executed. A name match alone is never ownership.
    """
    nodes = {q["name"]: q for q in data["qubes"]}
    hints = []
    for name in ("sys-wireguard", "sys-ssh-agent", "sys-bitcoin", "sys-electrs"):
        tpl = "tpl-" + name
        if (name in nodes and tpl in nodes and nodes[name]["template"] == tpl
                and nodes[tpl]["class"] == "TemplateVM"):
            hints.append(dict(qube=name, template=tpl, convention="Qusal-like",
                              evidence="naming_only", managed="unknown",
                              provenance="unverified"))
    return hints
