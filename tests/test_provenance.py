from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from daedalus.model import load, validate
from daedalus.analysis import conventions

DEMO = ROOT / "examples/demo.json"


class ProvenanceSignals(unittest.TestCase):
    """D08: naming coincidence is never ownership, and provenance stays unverified."""

    def setUp(self):
        self.data = load(DEMO)
        self.vault, self.demo, self.model, self.exit = self.data["qubes"]

    def linked_pair(self):
        self.exit["name"] = self.demo["netvm"]["value"] = "sys-wireguard"
        self.model["name"] = "tpl-sys-wireguard"
        for q in (self.vault, self.demo, self.exit):
            q["template"] = self.model["name"]
        return validate(self.data)

    def test_hint_never_claims_ownership(self):
        hint = conventions(self.linked_pair())[0]
        self.assertEqual(hint["managed"], "unknown")
        self.assertEqual(hint["provenance"], "unverified")

    def test_name_only_coincidence_is_not_reported(self):
        self.exit["name"] = self.demo["netvm"]["value"] = "sys-wireguard"
        self.model["name"] = "tpl-sys-wireguard"
        # Names match the convention but no template relationship exists.
        self.assertEqual(conventions(validate(self.data)), [])

    def test_non_template_class_is_not_reported(self):
        data = self.linked_pair()
        for q in data["qubes"]:
            if q["name"] == "tpl-sys-wireguard":
                q["class"] = "AppVM"
        self.assertEqual(conventions(data), [])


if __name__ == "__main__":
    unittest.main()
