"""Check the Chinese download index against the per-theme file lists."""
import csv
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "表情包"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class CatalogTest(unittest.TestCase):
    def test_coverage(self):
        catalog = rows(PACKS / "数量核对.csv")
        names = {r["主题"] for r in catalog}
        self.assertEqual(len(names), len(catalog))
        self.assertEqual(names, {p.name for p in PACKS.iterdir() if p.is_dir()})
        for entry in catalog:
            folder = PACKS / entry["主题"]
            with self.subTest(theme=folder.name):
                data = rows(folder / "表情清单.csv")
                ids = [int(r["编号"]) for r in data]
                self.assertEqual(ids, sorted(set(ids)))
                self.assertTrue(all(1 <= n <= 129 for n in ids))
                main = sum(r["位置"] == "主编号" for r in data)
                aux = sum(r["位置"] == "兼容文件" for r in data)
                moving = sum(r["动静"] == "动态" for r in data)
                still = sum(r["动静"] == "静态" for r in data)
                self.assertEqual(main + aux, len(ids))
                self.assertEqual(moving + still, len(ids))
                for key, n in zip(("主编号", "兼容文件", "设备包合计", "动态", "单帧"),
                                  (main, aux, len(ids), moving, still)):
                    self.assertEqual(int(entry[key]), n)
                for key, n in (("含开机026", 26), ("含待机004", 4)):
                    self.assertEqual(entry[key], "有" if n in ids else "无")
                self.assertRegex(entry["ZIP SHA-256"], r"^[0-9a-fA-F]{64}$")
                for directory in (ROOT, PACKS, folder):
                    self.assertIn(entry["下载地址"], (directory / "README.md").read_text("utf-8"))

    def test_full_motion_and_intro(self):
        for item in rows(PACKS / '数量核对.csv'):
            with self.subTest(pack=item['主题']):
                assets = rows(PACKS / item['主题'] / '表情清单.csv')
                self.assertEqual([int(a['编号']) for a in assets], list(range(1, 130)))
                self.assertEqual([int(a['编号']) for a in assets if a['动静'] != '动态'], [1])
                self.assertEqual([a['位置'] for a in assets], ['主编号']*116 + ['兼容文件']*13)
                self.assertEqual(len({a['文件名'] for a in assets}), 129)
                self.assertTrue(assets[25]['文件名'].endswith('PowerOn_merged.dat'))
                self.assertTrue(all(int(a['帧数']) > 1 for a in assets[1:]))
