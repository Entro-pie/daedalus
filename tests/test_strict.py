import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from daedalus.model import loads


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "run.py"), *args],
                          capture_output=True, text=True, timeout=10)


class StrictSharing(unittest.TestCase):
    def test_strict_export(self):
        src = ROOT / "examples/alerts.json"
        r = cli("export", src, "--strict")
        self.assertEqual(r.returncode, 0)
        data = loads(r.stdout.encode())
        self.assertTrue(data["complete"])
        for word in ("coffre", "sortie", "include_in_backups", "role", "vault"):
            self.assertNotIn(word, r.stdout)
        self.assertIn("role", cli("export", src, "--sanitize").stdout)
        self.assertEqual(cli("export", src, "--private", "--strict").returncode, 2)

    def test_partial(self):
        data = json.loads((ROOT / "examples/alerts.json").read_text())
        data["complete"] = False
        q = data["qubes"][-1]
        q["include_in_backups"] = None
        data["warnings"] = [{"qube": q["name"], "field": "include_in_backups"}]
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.json"
            src.write_text(json.dumps(data))
            result = cli("export", src, "--strict")
            self.assertEqual(result.returncode, 3)
            self.assertEqual(result.stdout, "")
            self.assertNotIn(q["name"], result.stderr)

    def test_report(self):
        r = cli("report", ROOT / "examples/alerts.json", "--strict")
        self.assertEqual(r.returncode, 0)
        self.assertIn("network_cycle", r.stdout)
        self.assertIn("Limited", r.stdout)
        for word in ("vault_connected", "backup_excluded", "coffre", "sortie", "vault"):
            self.assertNotIn(word, r.stdout)
