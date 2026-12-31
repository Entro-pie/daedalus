from pathlib import Path
import importlib.util
import random
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace as Obj

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from daedalus.model import Invalid, validate, load, loads, dumps, sanitize, MAX_BYTES
from daedalus.analysis import diagnose, trace, mermaid, changes, conventions
spec = importlib.util.spec_from_file_location('collector', ROOT / 'collector/collect.py')
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)
DEMO = ROOT / 'examples/demo.json'
ALERTS = ROOT / 'examples/alerts.json'


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT/'run.py'), *args], capture_output=True,
                          text=True, timeout=10)


class Cases(unittest.TestCase):
    def setUp(self):
        self.data = load(DEMO)
        self.vault, self.demo, self.model, self.exit = self.data["qubes"]

    def codes(self):
        return [v['code'] for v in diagnose(validate(self.data))]

    def test_t01_reference(self):
        self.assertEqual(self.codes(), [])
        self.assertEqual(trace(self.data, 'demo'), (['demo', 'sortie'], 'end'))
        self.assertEqual(mermaid(self.data, 'template').count('-->'), 3)
        self.assertEqual(mermaid(self.data, 'network').count('-->'), 1)

    def test_t02_missing(self):
        self.demo['netvm']['value'] = 'absent'
        self.assertIn('missing_netvm', self.codes())
        self.assertEqual(trace(self.data, 'demo')[1], 'missing')
        self.assertNotIn('absent', dumps(sanitize(self.data)))

    def test_t03_cycle(self):
        self.exit['netvm']['value'] = 'demo'
        self.assertEqual(set(self.codes()), {'network_cycle', 'not_a_provider'})
        self.assertEqual(trace(self.data, 'demo')[1], 'cycle')

    def test_t04_vault(self):
        self.vault['netvm']['value'] = 'sortie'
        self.assertEqual(self.codes(), ['vault_connected'])

    def test_t05_unknown(self):
        self.vault['netvm']['origin'] = 'unknown'
        self.data.update(complete=False, warnings=[dict(qube='coffre', field='netvm')])
        self.assertEqual(self.codes(), ['unknown_netvm'])
        self.assertEqual(trace(self.data, 'coffre')[1], 'unknown')
        self.assertNotIn('coffre', dumps(sanitize(self.data)))
        self.data['warnings'] = []
        self.assertRaises(Invalid, validate, self.data)

    def test_t06_duplicate_and_unknown_fields(self):
        self.demo['name'] = 'coffre'
        self.assertRaises(Invalid, validate, self.data)
        self.demo.update(name='demo', ip='hidden')
        self.assertRaises(Invalid, validate, self.data)
        self.assertRaises(Invalid, loads, b'{"a":1,"a":2}')

    def test_t07_privacy(self):
        a = dumps(sanitize(self.data))
        self.data['qubes'].reverse()
        self.assertEqual(a, dumps(sanitize(self.data)))
        for q in self.data['qubes']:
            self.assertNotIn(q['name'], a)
        self.assertEqual(mermaid(loads(a.encode()), 'template').count('-->'), 3)

    def test_t08_no_vendor_guess(self):
        self.exit['name'] = self.demo['netvm']['value'] = 'sys-wireguard'
        self.assertEqual(self.codes(), [])
        self.assertNotIn('qusal', dumps(self.data))
        self.assertEqual(conventions(self.data), [])

    def test_qusal_hint_is_not_ownership(self):
        self.exit["name"] = self.demo["netvm"]["value"] = "sys-wireguard"
        self.model["name"] = "tpl-sys-wireguard"
        for q in (self.vault, self.demo, self.exit):
            q["template"] = self.model["name"]
        self.assertEqual(conventions(validate(self.data))[0]["managed"], "unknown")

    def test_schema(self):
        for bad in (True, 1.0, '1', 2, None):
            self.assertRaises(Invalid, validate, dict(self.data, schema_version=bad))
        self.assertRaises(Invalid, loads, b' '*(MAX_BYTES+1))
        self.assertRaises(Invalid, loads, b'\xff')
        self.demo['name'] = 'bad"] --> injection'
        self.assertRaises(Invalid, validate, self.data)

    def test_backup(self):
        self.exit['include_in_backups'] = False
        self.assertIn('backup_excluded', self.codes())

    def test_template_missing(self):
        self.demo["template"] = "absent"
        self.assertEqual(self.codes(), ["missing_template"])

    def test_template_cycle(self):
        self.model['template'] = 'modele'
        self.assertEqual(self.codes(), ['template_cycle'])

    def test_long_chain(self):
        qs = [dict(self.exit, template=None, name=f"x{i}", netvm=dict(origin='explicit',value=f'x{(i+1)%1024}')) for i in range(1024)]
        self.data['qubes'] = qs
        self.assertEqual(self.codes(), ['network_cycle'])
        self.assertEqual(len(trace(self.data, 'x0')[0]), 1025)
        self.data['qubes'].append(self.vault)
        self.assertRaises(Invalid, validate, self.data)

    def test_random_permutations(self):
        rng = random.Random(42)
        for size in range(1, 60):
            qs = [dict(self.exit, template=None, name=f'vm{i}', netvm=dict(origin='explicit',value=f'vm{rng.randrange(size)}')) for i in range(size)]
            a = dict(self.data, qubes=qs)
            s = sanitize(a)
            rng.shuffle(qs)
            self.assertEqual(sanitize(a), s)
            self.assertEqual(len(diagnose(validate(a))),len(diagnose(s)))

    def test_diff(self):
        self.assertEqual(changes(self.data, load(DEMO)), [])
        self.assertEqual(len(changes(self.data, load(ALERTS))), 3)

    def test_cli(self):
        self.assertEqual(cli('doctor', DEMO).returncode, 0)
        self.assertEqual(cli('doctor', ALERTS).returncode, 1)
        self.assertEqual(cli('diff', DEMO, ALERTS).returncode, 1)
        self.assertEqual(cli('export', DEMO).returncode, 2)
        self.assertEqual(cli('network','trace',DEMO,'--from','demo').returncode,0)
        self.assertEqual(cli('templates','graph',DEMO).stdout.count('-->'),3)
        self.assertNotIn('coffre',cli('report',ALERTS,'--sanitize').stdout)
        self.assertEqual(cli('export',DEMO,'--sanitize').stdout,dumps(sanitize(self.data)))

    def test_private_errors(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/'secret-name'
            f.write_text('{"sensitive": true}')
            r = cli('inventory', f)
            self.assertEqual(r.returncode, 2)
            self.assertNotIn('sensitive', r.stderr)
            self.assertNotIn(f.name, r.stderr)


class Collector(unittest.TestCase):
    class VM:
        klass = 'StandaloneVM'
        name = 'isolated'
        netvm = None
        provides_network = False
        include_in_backups = True
        def property_is_default(self, prop):
            if prop != "netvm":
                raise AssertionError
            return False
        def start(self):
            raise AssertionError("Guest must not start")

    def test_skips_admin(self):
        q = validate(collector.collect([Obj(name="dom0"), self.VM()], ['isolated']))
        self.assertEqual(len(q['qubes']),1)
        self.assertTrue(q['complete'])
        self.assertEqual(q['qubes'][0]['role'],'vault')

    def test_inheritance(self):
        vm=self.VM()
        vm.property_is_default=lambda prop:True
        vm.netvm=Obj(name='provider')
        row=validate(collector.collect([vm]))['qubes'][0]
        self.assertEqual(row['netvm'],{'origin':'inherited','value':'provider'})

    def test_failure_is_partial(self):
        class Broken(self.VM):
            @property
            def netvm(self):
                raise RuntimeError('private exception')
        q=validate(collector.collect([Broken()]))
        self.assertFalse(q['complete'])
        self.assertNotIn('private exception',dumps(q))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'input'
            path.write_text(dumps(q))
            self.assertEqual(cli('doctor', path).returncode, 3)

    def test_unknown_vault(self):
        self.assertRaises(ValueError,collector.collect,[self.VM()],['other'])
