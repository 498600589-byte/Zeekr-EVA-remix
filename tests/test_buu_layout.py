"""Layout selection uses local fixtures only, never a real drive."""
from pathlib import Path
import tempfile
import unittest

from tools import buu_pack as buu, family_pack as family


class BuuLayoutTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        standard = family.encode(dict(w=384, h=448, fr=25, ip=0, op=91))
        variant = family.encode(dict(w=390, h=450, fr=25, ip=0, op=125))
        keys = set(buu.VARIANTS) | {f"demo{i}.json" for i in range(122)}
        self.spec = dict(style="eva-buu-dragon", resource_version="layout",
                         files={k: family.digest(standard) for k in keys}, variants={})
        self.standard = {Path(k): standard for k in keys}
        self.variant = self.standard.copy()
        self.index = [dict(file=p.name, type=int(p.suffix == ".dat")) for p in self.standard]
        for key in buu.VARIANTS:
            # Minimal DAT with valid frame headers for the metadata reader.
            if key.endswith(".dat"):
                def dat(size):
                    frame = b"\xff\xd8\xff\xc0\x00\x07\x08" + size.to_bytes(2, "big") + b"\x01\x80\xff\xd9"
                    return buu.adapter.PAIR.pack(16, 1) + buu.adapter.PAIR.pack(16, len(frame)) + frame
                self.standard[Path(key)] = dat(500)
                self.spec["files"][key] = family.digest(self.standard[Path(key)])
                raw = dat(448)
            else:
                raw = variant
            path = self.root / "variants" / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            self.spec["variants"][key] = family.digest(raw)
            self.variant[Path(key)] = raw

    def select(self, current):
        return buu.select_layout(self.root, self.spec, self.index, current, self.standard)

    def test_match_and_reject(self):
        self.assertEqual(self.select(self.standard), self.standard)
        self.assertEqual(self.select(self.variant), self.variant)
        mixed = dict(self.standard)
        key = Path("FirstActivation.json")
        mixed[key] = self.variant[key]
        with self.assertRaisesRegex(ValueError, "Mixed"):
            self.select(mixed)
        mixed[key] = None
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.select(mixed)
        mixed[key] = family.encode(dict(w=384, h=448, fr=25, ip=0, op=123))
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            self.select(mixed)
        (self.root / "variants" / key).write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.select(self.variant)

    def test_label_is_not_compatibility(self):
        p = self.root / "version.txt"
        p.write_text("VERSION=55.8.0\n", encoding="utf-8")
        self.assertEqual(family.read_version(self.root), "55.8.0")
        with self.assertRaises(ValueError):
            family.resource_version(self.root)
        p.write_text("VERSION=1\nVERSION=2\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            family.read_version(self.root)
