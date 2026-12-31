"""D06: privacy regression tests on synthetic inputs with unique names.

Every fixture is synthetic. It uses unique names and a dangling reference so a
leak is detectable, and never stores private output in the repository.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from daedalus.model import loads

NAMES = ("zq-secret-vault", "zq-gateway", "zq-base", "zq-client", "zq-absent-provider")


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "run.py"), *args],
                          capture_output=True, text=True, timeout=10)


def synthetic():
    """Unique synthetic names plus a dangling NetVM reference."""
    return {
        "schema_version": 1,
        "complete": True,
        "qubes": [
            {"name": "zq-secret-vault", "class": "AppVM", "template": "zq-base",
             "netvm": {"origin": "explicit", "value": "zq-gateway"},
             "provides_network": False, "role": "vault", "include_in_backups": False},
            {"name": "zq-gateway", "class": "AppVM", "template": "zq-base",
             "netvm": {"origin": "explicit", "value": None}, "provides_network": True},
            {"name": "zq-base", "class": "TemplateVM", "template": None,
             "netvm": {"origin": "explicit", "value": None}, "provides_network": False},
            {"name": "zq-client", "class": "AppVM", "template": "zq-base",
             "netvm": {"origin": "explicit", "value": "zq-absent-provider"},
             "provides_network": False},
        ],
        "warnings": [],
    }


class Privacy(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "in.json"
        self.path.write_text(json.dumps(synthetic()))

    def assert_no_names(self, text):
        for name in NAMES:
            self.assertNotIn(name, text)

    def test_sanitized_export_hides_names_and_keeps_topology(self):
        r = cli("export", str(self.path), "--sanitize")
        self.assertEqual(r.returncode, 0)
        self.assert_no_names(r.stdout)
        data = loads(r.stdout.encode())
        self.assertEqual(len(data["qubes"]), 4)
        # The dangling reference is aliased, not dropped.
        self.assertTrue(all(q["netvm"]["value"] is None or q["netvm"]["value"].startswith("node-")
                            for q in data["qubes"]))

    def test_strict_export_drops_role_and_backup(self):
        r = cli("export", str(self.path), "--strict")
        self.assertEqual(r.returncode, 0)
        self.assert_no_names(r.stdout)
        self.assertNotIn("role", r.stdout)
        self.assertNotIn("include_in_backups", r.stdout)
        self.assertIn("role", cli("export", str(self.path), "--sanitize").stdout)

    def test_strict_report_partial_refusal(self):
        data = synthetic()
        data["complete"] = False
        q = data["qubes"][0]
        q["include_in_backups"] = None
        data["warnings"] = [{"qube": q["name"], "field": "include_in_backups"}]
        self.path.write_text(json.dumps(data))
        r = cli("report", str(self.path), "--strict")
        self.assertEqual(r.returncode, 3)
        self.assertEqual(r.stdout, "")
        self.assertNotIn(q["name"], r.stderr)

    def test_map_default_hides_names_keeps_topology(self):
        r = cli("map", str(self.path))
        self.assertEqual(r.returncode, 0)
        self.assert_no_names(r.stdout)
        for token in ("<script", "https://", "include_in_backups"):
            self.assertNotIn(token, r.stdout)
        self.assertIn("Missing", r.stdout)
        self.assertIn("href=\"#q", r.stdout)

    def test_sanitized_report_discloses_topology_not_names(self):
        r = cli("report", str(self.path), "--sanitize")
        self.assertEqual(r.returncode, 0)
        self.assert_no_names(r.stdout)
        self.assertIn("node-", r.stdout)
        self.assertIn("vault", r.stdout)


if __name__ == "__main__":
    unittest.main()
