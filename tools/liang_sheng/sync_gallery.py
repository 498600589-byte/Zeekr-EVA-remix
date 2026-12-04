"""Refresh the offline gallery data after catalog.json is updated."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    source = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8-sig"))
    entries = source["entries"]
    ids = [str(entry["id"]) for entry in entries]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate expression IDs in catalog.json")
    if not all(re.fullmatch(r"[A-Za-z0-9_-]+", key) for key in ids):
        raise ValueError("Expression IDs must be safe media filenames")
    encoded = json.dumps(source, ensure_ascii=False, separators=(",", ":"))
    (ROOT / "catalog.js").write_text("window.LIANG_CATALOG=" + encoded + ";\n", encoding="utf-8")
    print(f"Offline gallery synchronized: {len(entries)} expressions")


if __name__ == "__main__":
    main()
