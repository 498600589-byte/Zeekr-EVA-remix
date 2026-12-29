"""Adapt an EVA expression pack to match a target EVA resource backup (e.g. 0.0.14 -> 0.0.16).

Reads each existing file's spec from --target (full stock backup folder) and
writes an adapted copy of --pack into --output without modifying either input:

- Packed JPEG DAT (`type 1`): uniform aspect-preserving resize onto a black canvas
  plus evenly spaced frame resampling (preserving first and last frames) whenever
  frame dimensions or frame counts differ from the target slot.
- Pure-vector Lottie JSON (`type 0`, no assets/expressions): updates canvas width/height
  via a centered null parent layer and retimes ip/op/st/keyframes when the target slot's
  canvas size or frame span differs.
- Updates `pack.json` SHA-256 digests and writes `compat-report.json`.

Requires Python 3.9+ and Pillow >=9.1 for DAT resizing. Use an intact stock backup.
"""
import argparse
from binascii import crc_hqx
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import os
import struct
import tempfile

if __package__:
    from . import family_pack as installer
else:
    import family_pack as installer

PAIR = struct.Struct("<II")
BASE = Path("local/emoji")


def file_sha256(data):
    return sha256(data).hexdigest()


def jpeg_size(data):
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack_from(">HH", data, i + 5)
            return (w, h)
        length = struct.unpack_from(">H", data, i + 2)[0]
        i += 2 + length
    raise ValueError("Unable to parse JPEG frame dimensions.")


def parse_dat(raw):
    if len(raw) < 8:
        raise ValueError("DAT file too short.")
    first, count = PAIR.unpack_from(raw, 0)
    if count == 0 or first != 8 * (count + 1) or len(raw) < first:
        raise ValueError(f"Unsupported DAT header: first={first}, count={count}")
    entries = []
    cursor = first
    dims = None
    for idx in range(count):
        pos, length = PAIR.unpack_from(raw, 8 + idx * 8)
        if pos != cursor or length < 4 or pos + length > len(raw):
            raise ValueError(f"Invalid DAT frame {idx}.")
        frame = raw[pos:pos+length]
        if not frame.startswith(b"\xff\xd8") or not frame.endswith(b"\xff\xd9"):
            raise ValueError(f"Invalid JPEG markers in frame {idx}.")
        size = jpeg_size(frame)
        if min(size) <= 0 or max(size) > 1024 or (dims and size != dims):
            raise ValueError("Invalid or inconsistent frame dimensions.")
        dims = size
        cursor += length
        entries.append((pos, length))
    if cursor != len(raw):
        raise ValueError("Trailing data in DAT.")
    max_len = max(length for _, length in entries)
    return {"first": first, "count": count, "size": dims, "max_jpeg_bytes": max_len, "entries": entries}


def resample_indices(src_count, dst_count):
    if dst_count <= 0:
        raise ValueError("Target frame count must be positive.")
    if dst_count == src_count:
        return list(range(src_count))
    if dst_count == 1:
        return [0]
    if src_count == 1:
        return [0] * dst_count
    return [round(i * (src_count - 1) / (dst_count - 1)) for i in range(dst_count)]


def encode_jpeg_fit(img, max_bytes, initial_quality=88, min_quality=55):
    for quality in range(initial_quality, min_quality - 1, -3):
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True, progressive=False, subsampling=2)
        data = buf.getvalue()
        if len(data) <= max_bytes:
            return data, quality
    raise ValueError(f"Frame exceeds max JPEG budget ({max_bytes} bytes) even at quality={min_quality}.")


def adapt_dat(src_raw, dst_spec, max_jpeg_bytes=None):
    from PIL import Image

    src_meta = parse_dat(src_raw)
    dst_w, dst_h = dst_spec["size"]
    dst_count = dst_spec["count"]
    budget = max_jpeg_bytes if max_jpeg_bytes is not None else 14000
    indices = resample_indices(src_meta["count"], dst_count)

    decoded_cache = {}
    frames = []
    min_quality = 100
    for src_idx in indices:
        if src_idx not in decoded_cache:
            pos, length = src_meta["entries"][src_idx]
            with Image.open(BytesIO(src_raw[pos : pos + length])) as im:
                rgb = im.convert("RGB")
                src_w, src_h = rgb.size
                if (src_w, src_h) == (dst_w, dst_h):
                    canvas = rgb.copy()
                else:
                    scale = min(dst_w / src_w, dst_h / src_h)
                    new_w = max(1, min(dst_w, round(src_w * scale)))
                    new_h = max(1, min(dst_h, round(src_h * scale)))
                    resized = rgb.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    canvas = Image.new("RGB", (dst_w, dst_h), (0, 0, 0))
                    canvas.paste(resized, ((dst_w - new_w) // 2, (dst_h - new_h) // 2))
            data, quality = encode_jpeg_fit(canvas, budget)
            decoded_cache[src_idx] = (data, quality)
        data, quality = decoded_cache[src_idx]
        min_quality = min(min_quality, quality)
        frames.append(data)

    first = 8 * (dst_count + 1)
    header = bytearray(PAIR.pack(first, dst_count))
    offset = first
    for data in frames:
        header.extend(PAIR.pack(offset, len(data)))
        offset += len(data)
    out = bytes(header) + b"".join(frames)
    return out, {
        "src_size": list(src_meta["size"]),
        "dst_size": [dst_w, dst_h],
        "src_frames": src_meta["count"],
        "dst_frames": dst_count,
        "src_bytes": len(src_raw),
        "dst_bytes": len(out),
        "max_jpeg_bytes": max(len(f) for f in frames),
        "min_quality": min_quality,
        "crc16": crc_hqx(out, 0xFFFF),
    }


def _retime_keyframes(obj, map_time):
    if isinstance(obj, dict):
        if "t" in obj and isinstance(obj["t"], (int, float)) and (
                len(obj) == 1 or any(k in obj for k in ("s", "e", "h", "i", "o"))):
            obj["t"] = round(map_time(obj["t"]), 4)
        for value in obj.values():
            _retime_keyframes(value, map_time)
    elif isinstance(obj, list):
        for item in obj:
            _retime_keyframes(item, map_time)


def adapt_lottie(src_raw, dst_raw):
    src = json.loads(src_raw.decode("utf-8"))
    dst = json.loads(dst_raw.decode("utf-8"))
    src_w, src_h = src["w"], src["h"]
    dst_w, dst_h = dst["w"], dst["h"]
    src_ip, src_op, src_fr = src["ip"], src["op"], src["fr"]
    dst_ip, dst_op, dst_fr = dst["ip"], dst["op"], dst["fr"]

    if src.get("assets"):
        raise ValueError("Refusing to auto-adapt Lottie with embedded assets.")
    if src_fr != dst_fr:
        raise ValueError(f"Frame rate differs (src={src_fr}, dst={dst_fr}); keep matching FPS or adapt explicitly.")

    def has_expr(node):
        if isinstance(node, dict):
            if isinstance(node.get("x"), str):
                return True
            return any(has_expr(v) for v in node.values())
        if isinstance(node, list):
            return any(has_expr(v) for v in node)
        return False

    if has_expr(src):
        raise ValueError("Refusing to auto-adapt Lottie containing expressions.")

    src_span = src_op - src_ip
    dst_span = dst_op - dst_ip
    if src_span <= 0 or dst_span <= 0:
        raise ValueError("Invalid Lottie frame span.")

    def map_time(t):
        return dst_ip + (t - src_ip) * (dst_span / src_span)

    if (src_ip, src_op) != (dst_ip, dst_op):
        src["ip"] = dst_ip
        src["op"] = dst_op
        for layer in src.get("layers", []):
            if "ip" in layer:
                layer["ip"] = round(map_time(layer["ip"]), 4)
            if "op" in layer:
                layer["op"] = round(map_time(layer["op"]), 4)
            if "st" in layer:
                layer["st"] = round(map_time(layer["st"]), 4)
            _retime_keyframes(layer.get("ks", {}), map_time)
            _retime_keyframes(layer.get("shapes", []), map_time)
            _retime_keyframes(layer.get("ef", []), map_time)
            _retime_keyframes(layer.get("tm", {}), map_time)
            _retime_keyframes(layer.get("masksProperties", []), map_time)

    if (src_w, src_h) != (dst_w, dst_h):
        scale = min(dst_w / src_w, dst_h / src_h) * 100.0
        layers = src.get("layers", [])
        next_ind = max((layer.get("ind", 0) for layer in layers), default=0) + 1
        parent_layer = {
            "ddd": 0,
            "ind": next_ind,
            "ty": 3,
            "nm": "compat_canvas_fit",
            "sr": 1,
            "ks": {
                "o": {"a": 0, "k": 0},
                "r": {"a": 0, "k": 0},
                "p": {"a": 0, "k": [dst_w / 2.0, dst_h / 2.0, 0]},
                "a": {"a": 0, "k": [src_w / 2.0, src_h / 2.0, 0]},
                "s": {"a": 0, "k": [round(scale, 6), round(scale, 6), 100]},
            },
            "ao": 0,
            "ip": dst_ip,
            "op": dst_op,
            "st": dst_ip,
            "bm": 0,
        }
        for layer in layers:
            if layer.get("parent") is None:
                layer["parent"] = next_ind
        layers.append(parent_layer)
        src["w"] = dst_w
        src["h"] = dst_h

    out = json.dumps(src, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return out, {
        "src_size": [src_w, src_h],
        "dst_size": [dst_w, dst_h],
        "src_span": [src_ip, src_op],
        "dst_span": [dst_ip, dst_op],
        "fps": dst_fr,
        "src_bytes": len(src_raw),
        "dst_bytes": len(out),
        "crc16": crc_hqx(out, 0xFFFF),
    }


OPTIONAL_SLOTS = {"seatventilation.json", "l00000106.json", "c00000109.json"} | {
    f"c{i:08}_merged.dat" for i in range(94, 100)
}


def convert(rel, raw, target, budget):
    if rel.endswith(".dat"):
        src, dst = parse_dat(raw), parse_dat(target)
        if (src["size"], src["count"]) == (dst["size"], dst["count"]):
            return raw, None
        result, info = adapt_dat(raw, dst, max_jpeg_bytes=budget)
        check = parse_dat(result)
        if check["size"] != dst["size"] or check["count"] != dst["count"]:
            raise ValueError(f"Converted DAT does not match {rel}")
    else:
        src, dst = json.loads(raw), json.loads(target)
        keys = ("w", "h", "ip", "op", "fr")
        if all(src[k] == dst[k] for k in keys):
            return raw, None
        result, info = adapt_lottie(raw, target)
        check = json.loads(result)
        if any(check[k] != dst[k] for k in keys):
            raise ValueError(f"Converted Lottie does not match {rel}")
    return result, info


def adapt_pack(pack_dir, target_dir, output_dir, max_jpeg_bytes=None, dry_run=False):
    pack = Path(pack_dir).resolve(strict=True)
    target = Path(target_dir).resolve(strict=True)
    output = Path(output_dir).resolve()
    if any(output.is_relative_to(p) or p.is_relative_to(output) for p in (pack, target)):
        raise ValueError("Choose an output folder outside the pack and backup.")
    if not dry_run and (output.exists() or Path(output_dir).is_symlink()):
        raise FileExistsError("Output already exists. Choose a new folder; keep any backups.")
    if max_jpeg_bytes is not None and max_jpeg_bytes <= 0:
        raise ValueError("Invalid per-frame JPEG budget.")

    # Validate both manifests and all source digests before creating any files.
    spec = json.loads(installer.checked_path(pack, "pack.json").read_bytes())
    version = installer.resource_version(target)
    source_version = installer.pack_version(spec)
    installer.validate_files(spec, installer.checked_path(target, installer.MAP).read_bytes())
    src = installer.checked_path(pack, BASE)
    dst = installer.checked_path(target, BASE)
    registry = json.loads(installer.checked_path(dst, installer.LIST).read_bytes())["files"]
    index = {item["file"].lower(): item["crc"] for item in registry}
    if len(index) != len(registry):
        raise ValueError("Duplicate file in target registry.")
    for rel, digest in spec["files"].items():
        if file_sha256(installer.checked_path(src, rel).read_bytes()) != digest:
            raise ValueError(f"Pack checksum mismatch: {rel}")

    report = {"source_version": source_version, "target_version": version,
              "adapted": {}, "unchanged": 0, "missing_in_target": []}
    catalog_file = installer.checked_path(pack, "catalog.json")
    catalog = json.loads(catalog_file.read_bytes()) if catalog_file.is_file() else None
    by_file = {item["file"]: item for item in catalog} if isinstance(catalog, list) else {}
    hashes = {}

    def build(stage):
        for rel, expected in spec["files"].items():
            raw = installer.checked_path(src, rel).read_bytes()
            if file_sha256(raw) != expected:
                raise ValueError(f"Source changed: {rel}")
            slot = installer.checked_path(dst, rel)
            key = slot.name.lower()
            if not slot.exists() and key in OPTIONAL_SLOTS and key not in index:
                report["missing_in_target"].append(rel)
            else:
                if not slot.is_file() or key not in index:
                    raise ValueError(f"Missing target resource or registry entry: {rel}")
                original = slot.read_bytes()
                if crc_hqx(original, 0xFFFF) != index[key]:
                    raise ValueError(f"Target CRC mismatch: {rel}")
                raw, info = convert(rel, raw, original, max_jpeg_bytes)
                if info is None:
                    report["unchanged"] += 1
                else:
                    report["adapted"][rel] = info
                    if rel in by_file:
                        entry = by_file[rel]
                        entry["width"], entry["height"] = info["dst_size"]
                        if "dst_frames" in info:
                            entry["frames"] = info["dst_frames"]
                        else:
                            start, end = info["dst_span"]
                            entry.update(frames=end-start, fps=info["fps"])
                            if "ip" in entry or "op" in entry:
                                entry.update(ip=start, op=end)
            hashes[rel] = file_sha256(raw)
            if stage is not None:
                path = stage / BASE / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
                if file_sha256(path.read_bytes()) != hashes[rel]:
                    raise OSError(f"Output verification failed: {rel}")

    if dry_run:
        build(None)
        return report

    output.parent.mkdir(parents=True, exist_ok=True)
    # Only this process's staging area is disposable. Never remove a caller's folder.
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".eva-adapt-") as temp:
        stage = Path(temp) / "pack"
        build(stage)
        result = dict(spec, files=hashes, source_resource_version=source_version,
                      resource_version=version, adapted_for_version=version)
        for name, data in (("pack.json", result), ("compat-report.json", report),
                           ("catalog.json", catalog)):
            if data is not None:
                (stage / name).write_text(json.dumps(data, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
        # Export the reviewed standalone installer, never a script from the input archive.
        (stage / "install.py").write_bytes(Path(installer.__file__).read_bytes())
        (stage / "README.md").write_text(
            f"# EVA {version}\n\n请保留整份目录与安装后生成的 backup。使用前核对资源盘盘符。\n\n"
            "Windows / Python 3.9+. Replace H: with the EVA drive. Keep this folder and backup.\n"
            "\n~~~powershell\npython .\\install.py install H:\\\n"
            "~~~\n\n仅在需要还原时执行以下命令。 Restore only when needed.\n"
            "\n~~~powershell\npython .\\install.py restore H:\\\n~~~\n", encoding="utf-8")
        if output.exists() or output.is_symlink():
            raise FileExistsError("Output appeared during conversion.")
        os.rename(stage, output)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, required=True, help="Folder containing pack.json")
    parser.add_argument("--target", type=Path, required=True, help="Full, unmodified EVA backup")
    parser.add_argument("--output", type=Path, required=True, help="New folder outside both inputs")
    parser.add_argument("--max-jpeg-bytes", type=int, help="Resized frames only (default 14000)")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing files")
    args = parser.parse_args()
    report = adapt_pack(args.pack, args.target, args.output, args.max_jpeg_bytes, args.dry_run)
    print(f"Unchanged: {report['unchanged']}, Adapted: {len(report['adapted'])}, "
          f"Missing in target: {len(report['missing_in_target'])}")
    for rel, info in report["adapted"].items():
        print(rel, info)


if __name__ == "__main__":
    main()
