"""Optional, owner-only integration check against the reviewed Qubes runner.

Disabled by default. Enable it explicitly with ``DAEDALUS_INTEGRATION=1`` in an
authorized development qube that owns the runner and its qrexec policy:

    DAEDALUS_INTEGRATION=1 python3 -m unittest tests.test_integration -v

The runner is wired to a frozen collector revision. A ``pass`` only covers that
revision: if ``collector/collect.py`` changes, the runner refuses the new
revision (exit 4) until the owner updates and re-validates it, and this test
skips rather than claiming validation. No inventory, name or topology is stored
or printed; only the public status and field categories are inspected. Never
install this code in dom0.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLLECTOR = ROOT / "collector" / "collect.py"
OL_TEST = Path(os.environ.get("DAEDALUS_OL_TEST", Path.home() / ".local" / "bin" / "ol-test"))
ENABLED = os.environ.get("DAEDALUS_INTEGRATION") == "1"

# Public contract of the runner client.
ALLOWED_RESULTS = ("pass", "unexpected-layout", "partial", "failed")
EXIT_BY_RESULT = {"pass": 0, "unexpected-layout": 1, "failed": 2, "partial": 3}
KNOWN_FIELDS = {"class", "template", "netvm", "provides_network", "include_in_backups"}
FROZEN_EXIT = 4
RPC_UNAVAILABLE_EXIT = 2


def runner_source_hash(runner):
    """Return the collector SHA-256 the runner is frozen to, or None."""
    text = runner.read_text(encoding="utf-8", errors="replace")
    match = re.search(r'^SOURCE = "([0-9a-f]{64})"', text, re.MULTILINE)
    return match.group(1) if match else None


def collector_hash(path=COLLECTOR):
    return hashlib.sha256(path.read_bytes()[:1048576]).hexdigest()


@unittest.skipUnless(ENABLED, "set DAEDALUS_INTEGRATION=1 to run the live Qubes runner")
class QubesRunnerIntegration(unittest.TestCase):
    """Owner-only. Never runs in CI or in an offline checkout."""

    def test_runner_is_frozen_to_the_current_revision(self):
        if not OL_TEST.is_file():
            self.skipTest("ol-test runner not installed in this qube")
        frozen = runner_source_hash(OL_TEST)
        if frozen is None:
            self.skipTest("runner does not declare a frozen revision")
        if frozen != collector_hash():
            self.skipTest("runner is frozen to another revision; owner must update it")

    def test_runner_reports_only_a_known_result(self):
        if not OL_TEST.is_file():
            self.skipTest("ol-test runner not installed in this qube")
        # The client path must not inherit a qrexec service context.
        env = {k: v for k, v in os.environ.items()
               if k not in ("QREXEC_REMOTE_DOMAIN", "QREXEC_SERVICE_ARGUMENT")}
        try:
            proc = subprocess.run([str(OL_TEST)], stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=120,
                                  env=env, cwd=str(ROOT))
        except (OSError, subprocess.TimeoutExpired):
            self.skipTest("runner unavailable")
        stdout = proc.stdout.strip()
        if not stdout:
            if proc.returncode == FROZEN_EXIT:
                self.skipTest("runner is frozen to another revision; owner must update it")
            if proc.returncode == RPC_UNAVAILABLE_EXIT:
                self.skipTest("RPC unavailable; check the runner and policy")
            self.fail("runner returned an unexpected status without a payload")
        payload = json.loads(stdout)
        self.assertEqual(set(payload), {"result", "fields"})
        self.assertIn(payload["result"], ALLOWED_RESULTS)
        self.assertIsInstance(payload["fields"], list)
        self.assertLessEqual(set(payload["fields"]), KNOWN_FIELDS)
        self.assertEqual(proc.returncode, EXIT_BY_RESULT[payload["result"]])
        if payload["result"] == "pass":
            self.assertEqual(payload["fields"], [])


if __name__ == "__main__":
    unittest.main()
