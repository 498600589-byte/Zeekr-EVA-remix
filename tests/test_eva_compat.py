"""Offline conversion, installation and rollback. Never touch an EVA drive."""
from binascii import crc_hqx
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image
from tools import adapt_pack_compat as adapter
from tools import family_pack as installer


def encode(obj):
    return json.dumps(obj).encode("utf-8")


def diagram(w, h, end):
    return encode(dict(w=w, h=h, ip=0, op=end, fr=25, layers=[
        dict(ind=1, ty=4, ip=0, op=end, st=0, shapes=[], ks={
            "o": {"a": 1, "k": [{"t": 0, "s": [100]}, {"t": end}]}})]))


def dat(w, h, count):
    offset = (count + 1) * 8
    result = bytearray(adapter.PAIR.pack(offset, count))
    content = bytearray()
    for i in range(count):
        buf = BytesIO()
        Image.new("RGB", (w, h), color=(80+i, 240-i, 180)).save(buf, "JPEG")
        result.extend(adapter.PAIR.pack(offset + len(content), buf.tell()))
        content.extend(buf.getvalue())
    return bytes(result + content)


def store(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def snapshot(root):
    return {p.relative_to(root): sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


class TestAdapt(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.pack = self.root / "pack"
        self.target = self.root / "target"
        self.out = self.root / "output"
        self.asset = "jpg_merge/Speaker/Speaker_merged.dat"
        names = ["Speaker", "SeatVentilation"] + [f"slot{i}" for i in range(114)]
        mapping = encode({"data": [{"name": n, "type": int(n == "Speaker")} for n in names]})
        store(self.target / installer.MAP, mapping)
        store(self.target / "version.txt", b"VERSION=0.0.16\n")
        names = [f"{n}.json" for n in names[1:]] + [self.asset]
        names.extend([name for name in sorted(installer.EXTRAS) if name.endswith(".json")])
        names.append("jpg_merge/DragonBoatFestival/DragonBoatFestival_merged.dat")
        self.spec = dict(style="fixture", resource_version="0.0.14",
                         map_sha256=sha256(mapping).hexdigest(), files={})
        registry = []
        for name in names:
            if name.endswith(".dat"):
                before = dat(32, 36, 5)
                after = dat(28, 32, 3) if name == self.asset else before
            else:
                before = diagram(384, 448, 91)
                after = diagram(390, 450, 125) if name == "firstactivation.json" else before
            self.spec["files"][name] = sha256(before).hexdigest()
            store(self.pack / installer.BASE / name, before)
            if name != "SeatVentilation.json":
                store(self.target / installer.BASE / name, after)
                registry.append(dict(file=Path(name).name, type=int(name.endswith(".dat")),
                                     crc=crc_hqx(after, 65535)))
        store(self.target / installer.BASE / installer.LIST, encode(dict(files=registry)))
        store(self.pack / "pack.json", encode(self.spec))
        store(self.pack / "install.py", b"raise RuntimeError('old installer')\n")
        store(self.pack / "catalog.json", encode([{"file": self.asset, "frames": 5}]))
        self.initial = snapshot(self.target)

    def adapt(self, **kw):
        return adapter.adapt_pack(self.pack, self.target, self.out, **kw)

    def test_install_129_restore_and_reject_mismatch(self):
        report = self.adapt()
        self.assertEqual(len(report["adapted"]), 2)
        self.assertEqual(report["missing_in_target"], ["SeatVentilation.json"])
        self.assertEqual(json.loads((self.out / "catalog.json").read_bytes())[0]["frames"], 3)
        item = json.loads((self.out / installer.BASE / "firstactivation.json").read_bytes())
        self.assertEqual(item["layers"][0]["ks"]["o"]["k"][-1]["t"], 125)
        self.assertEqual(item["layers"][0]["parent"], item["layers"][1]["ind"])
        self.assertFalse(adapter.adapt_pack(self.out, self.target, self.root / "repeat",
                                           dry_run=True)["adapted"])
        install = runpy.run_path(str(self.out / "install.py"))["deploy"]
        backup = self.out / "backup"
        with self.assertRaisesRegex(ValueError, "does not match"):
            install(self.pack, self.target, backup)
        self.assertFalse(backup.exists())
        install(self.out, self.target, backup)
        self.assertTrue((self.target / installer.BASE / "SeatVentilation.json").is_file())
        current = snapshot(self.out)
        with self.assertRaises(FileExistsError):
            self.adapt()
        self.assertEqual(snapshot(self.out), current)
        install(self.out, self.target, backup, restore=True)
        self.assertEqual(snapshot(self.target), self.initial)
        store(self.target / "version.txt", b"VERSION=0.0.14\n")
        with self.assertRaisesRegex(ValueError, "does not match"):
            install(self.out, self.target, backup)

    def test_incomplete_compat_set_and_paths(self):
        for path in [self.root, self.pack, self.pack / "child", self.target / "child"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                adapter.adapt_pack(self.pack, self.target, path)
        self.spec["files"].pop("firstactivation.json")
        store(self.pack / "pack.json", encode(self.spec))
        with self.assertRaisesRegex(ValueError, "compatibility"):
            self.adapt()
        self.spec["files"] = {"../bad.json": "x"}
        store(self.pack / "pack.json", encode(self.spec))
        with self.assertRaisesRegex(ValueError, "Invalid pack entry"):
            self.adapt()
        self.assertFalse(self.out.exists())

    def test_input_integrity_and_failed_conversion(self):
        self.adapt(dry_run=True)
        self.assertFalse(self.out.exists())
        with self.assertRaisesRegex(ValueError, "JPEG budget"):
            self.adapt(max_jpeg_bytes=1)
        self.assertFalse(self.out.exists())
        store(self.pack / installer.BASE / "slot0.json", b"changed")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            self.adapt()
        self.assertFalse(self.out.exists())
        self.assertEqual(snapshot(self.target), self.initial)

    def test_bad_backup_and_rollback(self):
        self.adapt()
        original = installer.replace
        def fail_after_two(data, path):
            if path == self.target / installer.BASE / "firstactivation.json":
                raise OSError("simulated write failure")
            original(data, path)
        with patch.object(installer, "replace", fail_after_two), self.assertRaises(OSError):
            installer.deploy(self.out, self.target, self.out / "backup")
        self.assertEqual(snapshot(self.target), self.initial)
        store(self.target / installer.BASE / "slot0.json", b"bad CRC")
        with self.assertRaisesRegex(ValueError, "CRC"):
            adapter.adapt_pack(self.pack, self.target, self.root / "new")


if __name__ == "__main__":
    unittest.main()
