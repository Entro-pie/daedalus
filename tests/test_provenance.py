from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from daedalus.model import validate
from daedalus.analysis import diagnose, conventions


def qube(name, klass, template, provides_network=False):
    return {"name": name, "class": klass, "template": template,
            "netvm": {"origin": "explicit", "value": None},
            "provides_network": provides_network}


def inventory(link):
    """Structurally coherent inventory. link=True links sys-wireguard to its tpl- template."""
    return {
        "schema_version": 1,
        "complete": True,
        "qubes": [
            qube("sys-wireguard", "AppVM", "tpl-sys-wireguard" if link else "modele"),
            qube("tpl-sys-wireguard", "TemplateVM", None),
            qube("modele", "TemplateVM", None),
        ],
        "warnings": [],
    }


class ProvenanceSignals(unittest.TestCase):
    """D08: naming coincidence is never ownership, and provenance stays unverified."""

    def test_hint_never_claims_ownership(self):
        hint = conventions(validate(inventory(link=True)))[0]
        self.assertEqual(hint["managed"], "unknown")
        self.assertEqual(hint["provenance"], "unverified")

    def test_name_only_coincidence_is_not_reported(self):
        data = validate(inventory(link=False))
        self.assertEqual(diagnose(data), [])
        self.assertEqual(conventions(data), [])

    def test_non_template_class_is_not_reported(self):
        data = validate(inventory(link=True))
        for q in data["qubes"]:
            if q["name"] == "tpl-sys-wireguard":
                q["class"] = "AppVM"
        self.assertEqual(diagnose(data), [])
        self.assertEqual(conventions(data), [])


if __name__ == "__main__":
    unittest.main()
