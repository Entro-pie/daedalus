"""Partial collection must preserve unknowns without exposing raw exceptions."""
import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from daedalus.model import validate, dumps

spec = importlib.util.spec_from_file_location("collect", ROOT / "collector/collect.py")
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class Disposable:
    klass = "DispVM"
    name = "disp123"
    template = SimpleNamespace(name="base-dvm")
    netvm = SimpleNamespace(name="gateway")
    provides_network = False
    include_in_backups = False

    def property_is_default(self, prop):
        return True


class PartialRead(unittest.TestCase):
    def test_dispvm(self):
        data = validate(collector.collect([Disposable()]))
        q = data["qubes"][0]
        self.assertTrue(data["complete"])
        self.assertEqual(q["class"], "DispVM")
        self.assertEqual(q["template"], "base-dvm")
        self.assertEqual(q["netvm"], {"origin": "inherited", "value": "gateway"})

    def test_property_failures(self):
        def denied(*args):
            raise PermissionError("private-detail")
        for field in ("property_is_default", "netvm", "provides_network",
                      "include_in_backups", "template", "klass"):
            with self.subTest(field=field):
                attr = denied if field == "property_is_default" else property(denied)
                broken = type("Broken", (Disposable,), {field: attr})
                data = validate(collector.collect([broken()]))
                key = {"property_is_default": "netvm", "klass": "class"}.get(field, field)
                expected = {"netvm": {"origin": "unknown", "value": None},
                            "class": "Unknown"}.get(key)
                self.assertFalse(data["complete"])
                self.assertEqual(data["qubes"][0][key], expected)
                self.assertEqual(data["warnings"], [{"qube": "disp123", "field": key}])
                self.assertNotIn("private-detail", dumps(data))

    def test_non_boolean_is_not_false(self):
        vm = Disposable()
        vm.include_in_backups = 0
        vm.provides_network = "false"
        data = validate(collector.collect([vm]))
        for field in ("provides_network", "include_in_backups"):
            self.assertIsNone(data["qubes"][0][field])

    def test_class_read_once(self):
        class Changing(Disposable):
            reads = 0

            @property
            def klass(self):
                self.reads += 1
                return "DispVM" if self.reads == 1 else "unsupported"
        vm = Changing()
        result = validate(collector.collect([vm]))
        self.assertEqual(result["qubes"][0]["class"], "DispVM")
        self.assertEqual(vm.reads, 1)
