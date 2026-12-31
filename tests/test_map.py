import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def render(path, *args):
    return subprocess.run([sys.executable, str(ROOT / 'run.py'), 'map', path, *args],
                          capture_output=True, text=True)


class MapTests(unittest.TestCase):
    def test_default(self):
        src = ROOT / 'examples/alerts.json'
        result = render(src)
        self.assertEqual(result.returncode, 0)
        for token in ('coffre', 'vault_connected', 'backup_excluded', '<script', 'https://'):
            self.assertNotIn(token, result.stdout)
        for token in ('network cycle', 'node-0001', 'href="#q', 'TemplateVM'):
            self.assertIn(token, result.stdout)
        self.assertIn('coffre', render(src, '--private').stdout)

    def test_partial(self):
        data = json.loads((ROOT / 'examples/alerts.json').read_text())
        data['complete'] = False
        data['qubes'][0].update(template=None, netvm=dict(origin='explicit', value='absent'))
        data['warnings'] = [dict(qube='coffre', field='template')]
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'data.json'
            src.write_text(json.dumps(data))
            result = render(src)
            self.assertEqual(result.returncode, 3)
            self.assertIn('Unknown', result.stdout)
            self.assertIn('Missing', result.stdout)
            self.assertNotIn('absent', result.stdout)
            src.write_text('{}')
            self.assertEqual(render(src).returncode, 2)
            self.assertEqual(render(src).stdout, '')
