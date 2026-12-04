"""Prepare Liang Sheng's complete preview for the existing GitHub repository.

This is a local copy operation only. It never commits, pushes, creates a release,
or accesses an EVA device. Missing media prevents all copy operations.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return sha256(handle.read()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT)
    parser.add_argument("--repo", type=Path, default=ROOT.parent / "EVA_GitHub_EN")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    source, repo = args.source.resolve(), args.repo.resolve()
    if not (repo / ".git").exists():
        raise SystemExit(f"Not a Git repository: {repo}")
    catalog = json.loads((source / "catalog.json").read_text(encoding="utf-8-sig"))
    entries = catalog["entries"]
    actual_ids = {str(entry["id"]) for entry in entries}
    categories = {category["key"] for category in catalog["categories"]}
    screen_ids = {f"{key}-{state}" for key in categories for state in ("startup", "idle")}
    expected_ids = {str(number) for number in range(1, 117)} | {"shush", "eyebrow", "sly"} | screen_ids
    if len(entries) != len(expected_ids) or actual_ids != expected_ids:
        raise SystemExit("Every EVA ID, signature action and category screen state must be present.")
    page_target = repo / "docs" / "nailoong" / "liang-sheng"
    code_target = repo / "tools" / "liang_sheng"
    for target in (page_target, code_target):
        if not target.resolve().is_relative_to(repo):
            raise SystemExit("Publication target escaped the intended repository.")

    required = ["index.html", "catalog.json", "README.md", "signature-preview.gif"]
    required += [f"{folder}/{entry['id']}.{ext}" for entry in entries
                 for folder, ext in (("motions", "mp4"), ("stills", "png"))]
    missing = [relative for relative in required
               if not (source / relative).is_file() or (source / relative).stat().st_size == 0]
    if missing:
        print(json.dumps({"ready": False, "missing_count": len(missing), "missing": missing}, ensure_ascii=False, indent=2))
        raise SystemExit(1)

    optional = [name for name in ("contact.png", "screen-states.png", "signature-preview.png", "signature-preview.mp4")
                if (source / name).is_file()]
    sources = [path for path in source.glob("*.py") if not path.name.startswith(".")]
    generated_atlases = [source / "assets" / name for name in
                        ("liang-expression-atlas.png", "liang-signature-atlas.png")]
    # The downloaded reference portrait is intentionally not redistributed.
    generated_atlases = [path for path in generated_atlases if path.is_file()]
    summary = {"ready": True, "preview_count": len(entries), "required_files": len(required),
               "optional_files": optional, "source_files": [p.name for p in sources],
               "page_target": str(page_target), "code_target": str(code_target),
               "push_performed": False, "device_accessed": False}
    if args.check_only:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    page_target.mkdir(parents=True, exist_ok=True)
    code_target.mkdir(parents=True, exist_ok=True)
    file_hashes = {}
    for relative in required + optional:
        src, dst = source / relative, page_target / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.suffix in {'.html', '.json', '.md'}:
            expected = src.read_text(encoding='utf-8').encode('utf-8')
        else:
            expected = src.read_bytes()
        dst.write_bytes(expected)
        if sha256(expected).hexdigest() != digest(dst):
            raise RuntimeError(f"Copy verification failed: {relative}")
        file_hashes[relative] = digest(dst)

    # Generate the browser wrapper directly from authoritative JSON, not a stale file.
    (page_target / "catalog.js").write_text(
        "window.LIANG_CATALOG=" + json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8", newline="\n")
    published_html = (page_target / "index.html").read_text(encoding="utf-8")
    published_html = published_html.replace("本地动态预览", "在线动态预览").replace("独立风格 / 本地预览", "独立风格 / 在线预览")
    (page_target / "index.html").write_text(published_html, encoding="utf-8", newline="\n")
    file_hashes["index.html"] = digest(page_target / "index.html")
    file_hashes["catalog.js"] = digest(page_target / "catalog.js")

    for path in sources:
        shutil.copy2(path, code_target / path.name)
    for name in ("catalog.json", "DESIGN.md", "PROMPTS.md", "GENERATION.json"):
        if (source / name).is_file():
            shutil.copy2(source / name, code_target / name)
    for path in generated_atlases:
        (code_target / "assets").mkdir(exist_ok=True)
        shutil.copy2(path, code_target / "assets" / path.name)
    provenance = source / "assets" / "GENERATION.json"
    if provenance.is_file():
        shutil.copy2(provenance, code_target / "assets" / provenance.name)
    if (source / "native_compatibility.json").is_file():
        report = json.loads((source / "native_compatibility.json").read_text(encoding="utf-8-sig"))
        report["baseline_directory"] = "User-provided stock EVA 0.0.14 backup (not distributed)"
        (code_target / "native_compatibility.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (code_target / "README.md").write_text(
        "# Liang Sheng preview sources\n\n"
        "Generated fan-art atlases, action catalog, preview renderer and offline DAT audit/build scripts.\n\n"
        "The original EVA backup and the downloaded reference portrait are not distributed here. "
        "Native candidate generation requires a user-provided, matching stock 0.0.14 backup; "
        "read build_native.py --help and the compatibility report before any research use. "
        "These scripts do not provide an installer or claim physical-device validation.\n\n"
        "The complete browser gallery is in ../../docs/nailoong/liang-sheng/. "
        "The 60 FPS preview does not establish a device frame-rate capability.\n", encoding="utf-8")
    (page_target / "publication-manifest.json").write_text(
        json.dumps({"preview_count": len(entries), "device_tested": False, "sha256": file_hashes},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
