"""Check that the platform prompts, the downloadable files and the catalog agree."""
import csv
import json
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "使用说明/新手助手"


class StartGuideTest(unittest.TestCase):
    def test_offline_bundle(self):
        with ZipFile(next(DOCS.glob("*.zip"))) as pack:
            self.assertIsNone(pack.testzip())
            self.assertEqual(len(pack.namelist()), 10)
            self.assertEqual(set(pack.namelist()), {p.name for p in DOCS.glob("*.txt")} | {"EVA-新手助手.html"})
            for name in pack.namelist():
                src = "index.html" if name.endswith(".html") else name
                self.assertIn(Path(name).suffix, (".html", ".txt"))
                self.assertEqual(pack.read(name).decode("utf-8-sig").splitlines(),
                                 (DOCS / src).read_text("utf-8-sig").splitlines())

    def test_prompts(self):
        doc = (DOCS / "README.md").read_text("utf-8")
        for i in ["01", "02"]:
            text = next(DOCS.glob(i + "*.txt")).read_text("utf-8-sig")
            self.assertIn(text.strip(), doc)
            self.assertEqual("https://github.com/" in text, i == "02")
            for key in ("备份", "可移动盘", "每轮只给一步", "明确同意", "校验", "还原"):
                self.assertIn(key, text)

    def test_platform_prompts(self):
        for i in range(1, 9):
            text = next(DOCS.glob(f"{i:02}*.txt")).read_text("utf-8-sig")
            self.assertEqual("https://" in text, i % 2 == 0)
            if i in (1, 2, 7, 8):
                self.assertIn("第一轮只问我用的是 Windows 还是 macOS", text)
            if i in (3, 4):
                self.assertIn("Win + E", text)
                self.assertIn("只读", text)
            if i in (5, 6):
                for key in ("访达", "系统信息", "USB", "下载", "不写设备", "SHA-256"):
                    self.assertIn(key, text)
                for key in ("Win + E", "PowerShell", "115200", "python ", "<盘>"):
                    self.assertNotIn(key, text)
            if i in (7, 8):
                for key in ("挑选表情", "11 个主包", "车友共创", "开机", "待机", "迎宾", "下载"):
                    self.assertIn(key, text)

    def test_catalog(self):
        page = (DOCS / "index.html").read_text("utf-8")
        catalog, _ = json.JSONDecoder().raw_decode(page.split("const catalog = ", 1)[1])
        self.assertEqual(len(catalog), 13)
        self.assertEqual(len(catalog), len({p["sha"] for p in catalog}))
        pick = next(DOCS.glob("08*.txt")).read_text("utf-8-sig")
        for pack in catalog:
            self.assertIn(pack["url"], pick)
            self.assertIn(pack["title"], pick)
        by_sha = {p["sha"]: p for p in catalog}
        with (ROOT / "表情包/数量核对.csv").open(encoding="utf-8-sig", newline="") as f:
            for item in csv.DictReader(f):
                p = by_sha[item["ZIP SHA-256"]]
                self.assertEqual(p["url"], item["下载地址"])
                self.assertEqual(p["version"], item["版本"])
        self.assertIn("default-src 'none'", page)
        self.assertNotRegex(page, r"<script[^>]+src=|\bfetch\s*\(")
