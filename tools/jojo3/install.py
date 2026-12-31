"""JOJO 漫画 3.0.0 · EVA 0.0.14 · Windows / Python 3.9+ · 无第三方依赖。"""
import argparse
from binascii import crc_hqx
from contextlib import contextmanager, nullcontext
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
from struct import error as StructError, iter_unpack, unpack_from
import tempfile

HERE = Path(__file__).resolve().parent
BASE = Path("local/emoji")
LIST = Path("EmojiList.json")
MAP = Path("local/EmojiMapList.json")
VERSION = "0.0.14"
STYLE = "eva-jojo-3.0.0"
MAP_SHA256 = "2eb26c543644b1dc97e5dbad5e535a68eda01049344b935bc224853d6b5a32b6"
# SHA-256 of the 129 ordered tuples (path, width, height, ip, op, fps).
# This pins both the exact file allowlist and the .14 animation timings.
LAYOUT_SHA256 = "39205e30bee2bc32e231ecdd2809bdceac3088f231eba4b5124d65ef8182b409"
RESERVED = {"CON", "PRN", "NUL", "AUX"} | {k + str(i) for k in ("COM", "LPT") for i in range(1, 10)}
OPTIONAL = {30, 94, 95, 96, 97, 98, 99, 106, 109}
VALID_NAME = re.compile(r"(?:[A-Za-z0-9_]+\.json|jpg_merge/([A-Za-z0-9_]+)/\1_merged\.dat)")


def digest(data):
    return sha256(data).hexdigest() if data is not None else None


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("JSON 中含有重复字段。")
    return result


def checked(root, key):
    path = root / key
    if path.is_symlink() or path.resolve() != path.absolute():
        raise ValueError(f"不允许使用链接目录或文件 {key}")
    return path


def read(path):
    return path.read_bytes() if path.exists() else None


def jpg_size(image):
    """Read baseline JPEG dimensions, skipping complete metadata segments."""
    if image[:2] != b"\xff\xd8" or image[-2:] != b"\xff\xd9":
        raise ValueError("JPEG 帧不完整。")
    i = 2
    while i + 4 <= len(image) and image[i] == 255:
        marker = image[i + 1]
        length, = unpack_from(">H", image, i + 2)
        if length < 2 or i + 2 + length > len(image) or marker == 218:
            break
        if marker == 192 and length >= 8:
            height, width = unpack_from(">HH", image, i + 5)
            return width, height
        i += 2 + length
    raise ValueError("需要基线 JPEG 帧。")


def geometry(key, data):
    if key.endswith(".json"):
        obj = json.loads(data)
        if not obj["layers"]:
            raise ValueError(f"空动画 {key}")
        values = [obj[k] for k in ("w", "h", "ip", "op", "fr")]
        if any(type(x) not in (float, int) or int(x) != x for x in values):
            raise ValueError(f"矢量规格不符 {key}")
        return tuple(map(int, values))
    offset, count = unpack_from("<II", data)
    if count < 1 or offset != 8 + count * 8 or offset >= len(data):
        raise ValueError(f"DAT 文件头不符 {key}")
    size = None
    for start, length in iter_unpack("<II", data[8:offset]):
        if start != offset or length < 4 or start + length > len(data):
            raise ValueError(f"逐帧索引不符 {key}")
        offset += length
        current = jpg_size(data[start:offset])
        if size is not None and current != size:
            raise ValueError(f"逐帧尺寸不符 {key}")
        size = current
    if offset != len(data):
        raise ValueError(f"DAT 末尾不符 {key}")
    return (*size, 0, count, 25)


def verify_layout(files):
    layout = [(name, *geometry(name, data)) for name, data in files.items()]
    if digest(encode(layout)) != LAYOUT_SHA256:
        raise ValueError("包内资源文件名、编号顺序、尺寸或时间轴不符合 EVA 0.0.14。")
    return layout


def read_pack(package):
    raw = checked(package, "pack.json").read_bytes()
    spec = json.loads(raw, object_pairs_hook=unique)
    hashes = spec["files"]
    if (spec["style"] != STYLE or spec["resource_version"] != VERSION
            or spec["map_sha256"] != MAP_SHA256 or not isinstance(hashes, dict)
            or len(hashes) != 129):
        raise ValueError("需要 JOJO 漫画 3.0.0 的 129 项完整清单。")
    if digest(checked(package, "表情清单.csv").read_bytes()) != spec["catalog_sha256"]:
        raise ValueError("表情清单校验失败。请重新解压原包。")
    files = {}
    for name, expected in hashes.items():
        if (not VALID_NAME.fullmatch(name) or name.lower() == LIST.name.lower()
                or any(part.split(".")[0].upper() in RESERVED
                       for part in Path(name).parts)):
            raise ValueError(f"无效资源路径 {name}")
        data = checked(package, BASE / name).read_bytes()
        if digest(data) != expected:
            raise ValueError(f"包内资源校验失败 {name}")
        files[name] = data
    return files, verify_layout(files), digest(raw)


def validate_volume(volume):
    lines = checked(volume, "version.txt").read_text(encoding="utf-8-sig").splitlines()
    versions = [s.strip() for s in lines if s.strip().startswith("VERSION=")]
    if versions != ["VERSION=" + VERSION]:
        raise ValueError("需要唯一的 EVA 0.0.14 资源版本。")
    if digest(checked(volume, MAP).read_bytes()) != MAP_SHA256:
        raise ValueError("设备表情映射不匹配。请核对设备与版本。")


def validate_state(state, layout):
    registry = json.loads(state[LIST], object_pairs_hook=unique)
    rows = registry["files"]
    index = {row["file"].lower(): row for row in rows}
    if len(index) != len(rows):
        raise ValueError("资源登记有重名项。")
    for slot, (name, *expected) in enumerate(layout, 1):
        path = Path(name)
        data = state[path]
        row = index.get(path.name.lower())
        if data is None and row is None and slot in OPTIONAL:
            continue
        if (not data or not row or type(row["crc"]) is not int or type(row["type"]) is not int
                or row["type"] != int(path.suffix == ".dat") or row["crc"] != crc_hqx(data, 0xffff)):
            raise ValueError(f"原资源缺失、登记或校验异常 {name}")
        if geometry(name, data) != tuple(expected):
            raise ValueError(f"设备资源规格不符 {name}")
    return registry, index


def replace(data, path):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".eva-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


@contextmanager
def lock(base):
    guard = base / ".eva-swap.lock"
    with guard.open("x"):
        pass
    try:
        yield
    finally:
        guard.unlink(missing_ok=True)


def save_snapshot(backup, original, identity):
    backup.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=backup.parent) as tmp:
        folder = Path(tmp) / "snapshot"
        folder.mkdir()
        hashes = {}
        for path, data in original.items():
            hashes[path.as_posix()] = digest(data)
            if data is not None:
                replace(data, folder / path)
        replace(encode({"pack": identity, "version": VERSION, "hashes": hashes}),
                folder / "snapshot.json")
        # Do not replace any existing snapshot.
        os.rename(folder, backup)


def load_snapshot(backup, keys, identity):
    metadata = json.loads(checked(backup, "snapshot.json").read_bytes(), object_pairs_hook=unique)
    if metadata["pack"] != identity or metadata["version"] != VERSION:
        raise ValueError("备份与安装包不匹配。请使用原安装目录。")
    saved = {p: read(checked(backup, p)) for p in keys}
    if {p.as_posix(): digest(data) for p, data in saved.items()} != metadata["hashes"]:
        raise ValueError("备份校验失败。请保留原文件，核对完整备份。")
    return saved


def update(base, original, desired):
    if shutil.disk_usage(base).free < sum(len(data or b"") for data in desired.values()) + 1048576:
        raise ValueError("剩余空间不足。")
    changed = []
    try:
        # Registry must always be written last.
        for path, data in desired.items():
            dest = checked(base, path)
            if read(dest) != original[path]:
                raise ValueError(f"写入过程中资源被其他程序改动 {path}")
            if data == original[path]:
                continue
            replace(data, dest)
            changed.append(path)
            if read(dest) != data:
                raise IOError(f"回读校验失败 {path}")
    except BaseException:
        failed = []
        for path in reversed(changed):
            try:
                replace(original[path], checked(base, path))
                if read(base / path) != original[path]:
                    failed.append(str(path))
            except (OSError, ValueError):
                failed.append(str(path))
        if failed:
            raise IOError(f"回滚未完成，请保留整盘备份并核对这些文件 {failed}")
        raise


def deploy(package, volume, backup, restore=False, *, check_only=False):
    if Path(backup).is_symlink() or Path(backup).resolve() != Path(backup).absolute():
        raise ValueError("请使用本机的普通备份目录。")
    package, volume, backup = (Path(p).resolve() for p in (package, volume, backup))
    if (package.is_relative_to(volume) or volume.is_relative_to(package)
            or backup.is_relative_to(volume) or volume.is_relative_to(backup)
            or package.is_relative_to(backup) or backup.is_relative_to(package / BASE)):
        raise ValueError("备份必须独立存放在电脑上。")
    files, layout, identity = read_pack(package)
    validate_volume(volume)
    base = checked(volume, BASE)
    with (nullcontext() if check_only else lock(base)):
        validate_volume(volume)
        original = {Path(name): read(checked(base, name)) for name in files}
        original[LIST] = checked(base, LIST).read_bytes()
        registry, index = validate_state(original, layout)
        if not backup.exists():
            if restore:
                raise ValueError("未找到配套备份。请使用安装时的目录。")
            if all(original[Path(k)] == v for k, v in files.items()):
                raise ValueError("已是本版，当前目录没有原备份，请回到首次安装的目录。")
            if not check_only:
                save_snapshot(backup, original, identity)
        saved = load_snapshot(backup, original.keys(), identity) if backup.exists() else original
        _, previous = validate_state(saved, layout)
        desired = {}
        for name, data in files.items():
            path = Path(name)
            if original[path] not in (data, saved[path]):
                raise ValueError(f"已由其他版本更改 {name}，请先用原安装目录还原。")
            desired[path] = saved[path] if restore else data
            key = path.name.lower()
            if restore:
                if key in previous:
                    index[key] = previous[key]
                else:
                    index.pop(key, None)
            else:
                record = index.get(key, {"file": path.name, "type": int(path.suffix == ".dat")})
                index[key] = {**record, "crc": crc_hqx(data, 0xffff)}
        registry["files"] = list(index.values())
        desired[LIST] = saved[LIST] if registry == json.loads(saved[LIST]) else encode(registry)
        validate_state(desired, layout)
        if check_only:
            print("预检通过。129 项资源与设备布局匹配，未写入任何文件。")
            return
        update(base, original, desired)
    action = "还原" if restore else "安装"
    print(f"{action}完成，已核对 129 项资源和登记表。备份目录 {backup}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "check", "install", "restore"])
    parser.add_argument("volume", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action == "verify":
        if args.volume is not None:
            parser.error("verify 只检查本地包，无需输入盘符。")
        read_pack(HERE)
        print("本地包校验通过。128 项动态和 1 张绑定提示，文件名、哈希、尺寸、时间轴均符合清单。")
        return
    if os.name != "nt" or args.volume is None or not args.volume.is_absolute():
        parser.error("请选择 Windows 上的 EVA 可移动盘根目录，例如 H:\\")
    from ctypes import windll
    root = args.volume.resolve()
    if (args.volume != Path(args.volume.anchor) or root != args.volume
            or not re.fullmatch(r"[A-Za-z]:", root.drive)
            or windll.kernel32.GetDriveTypeW(str(root)) != 2):
        parser.error("仅支持 EVA 可移动盘根目录，例如 H:\\")
    deploy(HERE, root, HERE / "backup", restore=args.action == "restore",
           check_only=args.action == "check")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, StructError) as exc:
        raise SystemExit(f"已停止。{exc}") from None
