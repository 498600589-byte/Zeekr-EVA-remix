"""Public tests need neither an EVA nor the original backup."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[1] / '使用说明/原厂还原'
spec = importlib.util.spec_from_file_location('stock_restore', ROOT / 'restore.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class StockRestoreTests(unittest.TestCase):
    def test_scope(self):
        keys = r.catalog(ROOT)
        self.assertEqual(132, len(keys))
        self.assertEqual([i for i, v in enumerate(keys.values(), 1) if v is None],
                         [30, 94, 95, 96, 97, 98, 99, 106, 109])
        self.assertEqual(list(keys)[-3:], ['AlmOverTemp.jpg', 'AlmUnderTemp.jpg', r.REG])
        self.assertTrue(all('/' not in k or k.startswith('jpg_merge/') for k in keys))
        self.assertTrue(all('..' not in k and not Path(k).is_absolute() for k in keys))

    def test_version_and_mapping(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp).resolve()
            for version in ('0.0.16', '0.0.14\nVERSION=0.0.16'):
                (p / 'version.txt').write_text('VERSION=' + version)
                with self.assertRaises(ValueError):
                    r.device(p)
            (p / 'version.txt').write_text('VERSION=0.0.14')
            (p / 'local').mkdir()
            (p / 'local/EmojiMapList.json').write_bytes(b'{}')
            with self.assertRaises(ValueError):
                r.device(p)

    def test_registry_failure_rolls_back_including_deleted_slot(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp).resolve()
            previous = {r.REG: b'index', 'Blink.json': b'current', 'SeatVentilation.json': b'custom'}
            desired = {r.REG: b'final', 'Blink.json': b'stock', 'SeatVentilation.json': None}
            for k, v in previous.items():
                (p / k).write_bytes(v)
            write = r.replace
            def fail_index(path, data):
                if path.name == r.REG:
                    self.assertFalse((p / 'SeatVentilation.json').exists())
                    self.assertEqual((p / 'Blink.json').read_bytes(), b'stock')
                    raise OSError('test')
                write(path, data)
            with patch.object(r, 'replace', fail_index), self.assertRaises(OSError):
                r.update(p, previous, desired, previous)
            self.assertEqual(previous, r.read_state(p, previous))

    def test_snapshot_does_not_overwrite_existing_backup(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp).resolve() / 'backup'
            current = {'Blink.json': b'old', 'SeatVentilation.json': None}
            r.snapshot(p, current)
            with self.assertRaises(ValueError):
                r.snapshot(p, {'Blink.json': b'new'})
            self.assertEqual(r.read_state(p, current), current)
