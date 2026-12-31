"""Build a self-contained release from build/local/emoji. No device access."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from install import BASE, HERE, VERSION, STYLE, MAP_SHA256, checked, digest, verify_layout, read_pack

CATALOG = "表情清单.csv"
MANUAL = "安装与还原.md"
ARCHIVE = "eva-jojo-3.0.0.zip"


def make_catalog(rows, files):
    stream = io.StringIO(newline="")
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(["编号", "位置", "原厂场景", "文件名", "帧数", "动静", "格式", "宽", "高",
                  "入点", "出点", "资源字节", "SHA-256"])
    for i, (row, spec) in enumerate(zip(rows, verify_layout(files)), 1):
        name, w, h, ip, op, fps = spec
        if (i, name, w, h, ip, op, fps, op-ip, int(name.endswith(".dat"))) != tuple(
                row[key] for key in ("id", "file", "width", "height", "ip", "op", "fps", "frames", "type")):
            raise ValueError(f"编号 {i} 与 slots3.json 不符。")
        out.writerow([f"{i:03d}", "主编号" if i <= 116 else "兼容文件",
                      row["oem_label"], name, op-ip, "静态" if i == 1 else "动态",
                      "DAT" if row["type"] else "Lottie", w, h, ip, op,
                      len(files[name]), digest(files[name])])
    return stream.getvalue().encode("utf-8-sig")


def build(root=HERE / "build"):
    root = Path(root).resolve()
    source = checked(root, BASE)
    if not source.is_dir():
        raise ValueError(f"请先准备 129 项表情资源 {source}")
    rows = json.loads((HERE / "slots3.json").read_bytes())
    names = [r["file"] for r in rows]
    present = {path.relative_to(source).as_posix() for path in source.rglob("*") if path.is_file()}
    if len(names) != 129 or len(set(names)) != 129 or set(names) != present:
        raise ValueError(f"包内文件与清单不符 {set(names) ^ present}")
    files = {n: checked(source, n).read_bytes() for n in names}
    catalog = make_catalog(rows, files)
    manifest = {"style": STYLE, "resource_version": VERSION, "map_sha256": MAP_SHA256,
                "catalog_sha256": digest(catalog), "files": {n: digest(d) for n, d in files.items()}}
    payload = {
        "install.py": (HERE / "install.py").read_bytes(),
        MANUAL: (HERE / MANUAL).read_bytes(),
        CATALOG: catalog,
        "pack.json": (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode(),
    }
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        for name, data in payload.items():
            (Path(tmp) / name).write_bytes(data)
        package = Path(tmp) / ARCHIVE
        with ZipFile(package, "w") as z:
            for name, data in list(payload.items()) + [(f"{BASE.as_posix()}/{n}", v) for n, v in files.items()]:
                item = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                z.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=6)
        with ZipFile(package) as z:
            if z.testzip() or len(z.infolist()) != 133:
                raise ValueError("压缩包回读失败。")
        for name in payload:
            os.replace(Path(tmp) / name, root / name)
        read_pack(root)
        os.replace(package, root / ARCHIVE)
    result = root / ARCHIVE
    print(f"{result.name} · 129 项 / 10,109 帧 · {result.stat().st_size} 字节")
    print("SHA-256", digest(result.read_bytes()))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=HERE / "build", help="包含 local/emoji 的独立构建目录")
    build(parser.parse_args().build)
