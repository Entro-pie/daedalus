import argparse
import json
import sys
from . import __version__
from .model import load, sanitize, dumps, Invalid
from .analysis import diagnose, mermaid, trace, changes, conventions


def parser():
    root = argparse.ArgumentParser(prog="daedalus", description="Offline Qubes inventory analysis")
    root.add_argument("--version", action="version", version=__version__)
    commands = root.add_subparsers(dest="action", required=True)
    view = commands.add_parser("map", help="Offline HTML inventory with pseudonyms")
    view.add_argument("file")
    view.add_argument("--private", action="store_true", help="Retain real names")
    diff = commands.add_parser("diff", help="Compare private files by name")
    diff.add_argument("file")
    diff.add_argument("after")
    for name in ("inventory", "doctor", "export", "network", "templates", "report", "conventions"):
        cmd = commands.add_parser(name)
        if name in ("network", "templates"):
            cmd.add_argument("operation", choices=("graph", "trace"))
        cmd.add_argument("file")
        if name in ("network", "templates"):
            cmd.add_argument("--from", dest="start")
        if name in ("export", "report"):
            mode = cmd.add_mutually_exclusive_group(required=name == "export")
            if name == "export":
                mode.add_argument("--private", action="store_true")
            mode.add_argument("--strict", action="store_true",
                              help="Pseudonymize and omit roles and backup settings. Complete input only.")
            mode.add_argument("--sanitize", action="store_true")
        else:
            cmd.add_argument("--sanitize", action="store_true")
        if name in ("doctor", "inventory"):
            cmd.add_argument("--json", action="store_true")
    return root


def rows(data):
    for q in data["qubes"]:
        net = q["netvm"]
        yield (q["name"], q["class"], q["template"] or "-",
               net["value"] or ("?" if net["origin"] == "unknown" else "-"),
               net["origin"], q.get("role", "-"))


def format_finding(item):
    rel = item["related"]
    extra = " -> ".join(rel + [rel[0]]) if isinstance(rel, list) else rel
    return f"{item['level']} {item['code']} {item['qube']}" + (f" ({extra})" if extra else "")


def report(data, strict=False):
    status = "complete" if data["complete"] else "partial"
    print(f"# Daedalus · {len(data['qubes'])} qubes · {status}\n")
    if strict:
        print("> Limited checks: roles and backup settings omitted. Topology remains.\n")
    print("Configured links only. Live routing, VPN and backup status are not tested.\n")
    print("| Qube | Class | Template | NetVM | Origin | Role |")
    print("|---|---|---|---|---|---|")
    for row in rows(data):
        print("| " + " | ".join(row) + " |")
    print("\n## Diagnostics\n")
    findings = diagnose(data)
    for item in findings:
        print("- " + format_finding(item))
    if not findings:
        print("No finding in the available fields.")
    for graph in ("network", "template"):
        print(f"\n## {graph.capitalize()} dependencies\n\n```mermaid")
        print(mermaid(data, graph))
        print("```")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        data = load(args.file)
        if args.action == "diff":
            after = load(args.after)
            delta = changes(data, after)
            print(json.dumps(delta, sort_keys=True, indent=2))
            if not (data["complete"] and after["complete"]):
                print("Partial comparison. Review warnings.", file=sys.stderr)
                return 3
            return int(bool(delta))
    except (Invalid, OSError) as exc:
        print(str(exc) if isinstance(exc, Invalid) else "Cannot read file", file=sys.stderr)
        return 2
    if args.action == "map":
        from .visual import render
        print(render(data, private=args.private))
        return 0 if data["complete"] else 3
    if args.action == "conventions" and args.sanitize:
        print("Naming evidence unavailable after sanitization", file=sys.stderr)
        return 2
    if args.action in ("network", "templates"):
        if (args.operation == "trace") != bool(args.start):
            print("Use --from NAME with trace only", file=sys.stderr)
            return 2
        if args.start and args.sanitize:
            print("Trace an already sanitized file instead", file=sys.stderr)
            return 2
    if getattr(args, "strict", False):
        if not data["complete"]:
            print("Strict mode requires a complete inventory. No output generated.", file=sys.stderr)
            return 3
        data = sanitize(data)
        for q in data["qubes"]:
            q.pop("role", None)
            q.pop("include_in_backups", None)
        print("Limited checks: roles and backup settings omitted. Topology remains.", file=sys.stderr)
    elif args.sanitize:
        data = sanitize(data)
    if args.action == "export":
        print(dumps(data), end="")
    elif args.action == "inventory":
        if args.json:
            print(dumps(data), end="")
        else:
            print("QUBE\tCLASS\tTEMPLATE\tNETVM\tORIGIN\tROLE")
            for row in rows(data):
                print("\t".join(row))
    elif args.action == "doctor":
        issues = diagnose(data)
        if args.json:
            print(json.dumps(issues, sort_keys=True))
        else:
            for finding in issues:
                print(format_finding(finding))
            if not issues:
                print("No finding in the available fields.")
        if data["complete"] and issues:
            return 1
    elif args.action == "conventions":
        print(json.dumps(conventions(data), indent=2))
    elif args.action == "report":
        report(data, strict=args.strict)
    else:
        graph = "network" if args.action == "network" else "template"
        if args.operation == "graph":
            print(mermaid(data, graph))
        else:
            route, status = trace(data, args.start, graph)
            print(" -> ".join(route), "[" + status + "]")
            if status != "end" and data["complete"]:
                return 1
    if not data["complete"]:
        print("Partial inventory. Review warnings.", file=sys.stderr)
        return 3
    return 0
