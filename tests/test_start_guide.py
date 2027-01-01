"""Check that the two prompts, the downloadable files and the catalog agree."""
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
            self.assertEqual(len(pack.namelist()), 4)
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

    def test_catalog(self):
        page = (DOCS / "index.html").read_text("utf-8")
        catalog, _ = json.JSONDecoder().raw_decode(page.split("const catalog = ", 1)[1])
        self.assertEqual(len(catalog), len({p["sha"] for p in catalog}))
        by_sha = {p["sha"]: p for p in catalog}
        with (ROOT / "表情包/数量核对.csv").open(encoding="utf-8-sig", newline="") as f:
            for item in csv.DictReader(f):
                p = by_sha[item["ZIP SHA-256"]]
                self.assertEqual(p["url"], item["下载地址"])
                self.assertEqual(p["version"], item["版本"])
        self.assertIn("default-src 'none'", page)
        self.assertNotRegex(page, r"<script[^>]+src=|\bfetch\s*\(")
