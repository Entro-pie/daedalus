"""Experimental single file for trusted review. No installation, no guest calls."""
import argparse
import json
import re
import sys


def name_of(vm):
    if vm is None:
        return None
    name = vm.name
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,62}", name):
        raise ValueError("invalid name")
    return name


def boolean(value):
    if type(value) is not bool:
        raise ValueError("non-boolean")
    return value


def collect(domains, vaults=()):
    warnings, nodes = [], []
    names = set()
    for vm in domains:
        name = name_of(vm)
        if name == "dom0":
            continue
        if name is None or name in names:
            raise ValueError("missing or duplicate name")
        names.add(name)

        def read(field, getter, fallback=None):
            try:
                return getter()
            except Exception:
                # Exceptions may embed host paths, domain names or daemon messages.
                warnings.append({"qube": name, "field": field})
                return fallback

        def get_network():
            inherited = boolean(vm.property_is_default("netvm"))
            return {"origin": "inherited" if inherited else "explicit",
                    "value": name_of(vm.netvm)}

        def get_class():
            kind = vm.klass
            if kind not in ("AppVM", "DispVM", "StandaloneVM", "TemplateVM"):
                raise ValueError("unrecognized VM class")
            return kind

        kind = read("class", get_class, "Unknown")
        template = None
        if kind not in ("StandaloneVM", "TemplateVM"):
            template = read("template", lambda: name_of(vm.template))
        item = {
            "name": name, "class": kind, "template": template,
            "netvm": read("netvm", get_network, {"origin": "unknown", "value": None}),
            "provides_network": read("provides_network", lambda: boolean(vm.provides_network)),
            "include_in_backups": read("include_in_backups", lambda: boolean(vm.include_in_backups)),
        }
        if name in vaults:
            item["role"] = "vault"
        nodes.append(item)
    if not nodes or set(vaults) - names:
        raise ValueError("empty inventory or unresolved vault")
    return {"schema_version": 1, "complete": not warnings,
            "qubes": sorted(nodes, key=lambda x: x["name"]),
            "warnings": sorted(warnings, key=lambda w: (w["qube"], w["field"]))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", action="append", default=[], help="Explicit vault role, repeatable")
    args = parser.parse_args()
    try:
        import qubesadmin
        data = collect(qubesadmin.Qubes().domains, args.vault)
    except Exception:
        print("Collection failed. Check Qubes Admin API access and vault names.", file=sys.stderr)
        return 2
    print(json.dumps(data, sort_keys=True, indent=2))
    return 0 if data["complete"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
