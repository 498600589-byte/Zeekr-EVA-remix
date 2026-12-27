"""Adapt an EVA expression pack to match a target EVA resource backup (e.g. 0.0.14 -> 0.0.16).

Reads each existing file's spec from --target (backup folder or EVA drive root) and
writes an adapted copy of --pack into --output without modifying either input:

- Packed JPEG DAT (`type 1`): uniform aspect-preserving resize onto a black canvas
  plus evenly spaced frame resampling (preserving first and last frames) whenever
  frame dimensions or frame counts differ from the target slot.
- Pure-vector Lottie JSON (`type 0`, no assets/expressions): updates canvas width/height
  via a centered null parent layer and retimes ip/op/st/keyframes when the target slot's
  canvas size or frame span differs.
- Updates `pack.json` SHA-256 digests and writes `compat-report.json` when present.

Requires Python 3.9+ and Pillow (`pip install pillow`) for DAT resizing.
"""
import argparse
from binascii import crc_hqx
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil
import struct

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
    for idx in range(count):
        pos, length = PAIR.unpack_from(raw, 8 + idx * 8)
        if pos + length > len(raw):
            raise ValueError(f"DAT frame {idx} out of bounds.")
        entries.append((pos, length))
    dims = jpeg_size(raw[entries[0][0] : entries[0][0] + entries[0][1]])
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
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        data = buf.getvalue()
        if len(data) <= max_bytes:
            return data, quality
    raise ValueError(f"Frame exceeds max JPEG budget ({max_bytes} bytes) even at quality={min_quality}.")


def adapt_dat(src_raw, dst_spec, max_jpeg_bytes=None):
    from PIL import Image

    src_meta = parse_dat(src_raw)
    dst_w, dst_h = dst_spec["size"]
    dst_count = dst_spec["count"]
    budget = max_jpeg_bytes if max_jpeg_bytes is not None else max(src_meta["max_jpeg_bytes"], dst_spec["max_jpeg_bytes"])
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
        if "t" in obj and isinstance(obj["t"], (int, float)) and any(k in obj for k in ("s", "e", "h", "i", "o")):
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


def adapt_pack(pack_dir, target_dir, output_dir, max_jpeg_bytes=None, dry_run=False):
    pack_dir = Path(pack_dir).resolve()
    target_dir = Path(target_dir).resolve()
    output_dir = Path(output_dir).resolve()
    if output_dir == pack_dir or output_dir == target_dir:
        raise ValueError("Choose a separate --output directory.")

    pack_json = pack_dir / "pack.json"
    spec = json.loads(pack_json.read_text(encoding="utf-8")) if pack_json.is_file() else None
    src_base = pack_dir / BASE
    dst_base = target_dir / BASE
    if not src_base.is_dir() or not dst_base.is_dir():
        raise ValueError("Both --pack and --target must contain local/emoji/.")

    if spec is not None:
        rel_keys = list(spec["files"].keys())
    else:
        rel_keys = sorted(
            p.relative_to(src_base).as_posix()
            for p in src_base.rglob("*")
            if p.is_file() and (p.suffix == ".json" or p.name.endswith("_merged.dat")) and p.name != "EmojiList.json"
        )

    report = {"pack": str(pack_dir), "target": str(target_dir), "adapted": {}, "unchanged": 0, "missing_in_target": []}
    if not dry_run:
        if output_dir.exists():
            shutil.rmtree(output_dir)
        shutil.copytree(pack_dir, output_dir, ignore=shutil.ignore_patterns("backup", "backup_*", "__pycache__"))

    new_hashes = {}
    for rel in rel_keys:
        src_path = src_base / rel
        dst_path = dst_base / rel
        src_raw = src_path.read_bytes()
        if not dst_path.is_file():
            report["missing_in_target"].append(rel)
            new_hashes[rel] = file_sha256(src_raw)
            continue
        dst_raw = dst_path.read_bytes()
        if rel.endswith(".dat"):
            src_meta = parse_dat(src_raw)
            dst_meta = parse_dat(dst_raw)
            if src_meta["size"] == dst_meta["size"] and src_meta["count"] == dst_meta["count"]:
                report["unchanged"] += 1
                new_hashes[rel] = file_sha256(src_raw)
                continue
            out_raw, info = adapt_dat(src_raw, dst_meta, max_jpeg_bytes=max_jpeg_bytes)
        elif rel.endswith(".json"):
            src_json = json.loads(src_raw.decode("utf-8"))
            dst_json = json.loads(dst_raw.decode("utf-8"))
            if (
                src_json.get("w") == dst_json.get("w")
                and src_json.get("h") == dst_json.get("h")
                and src_json.get("ip") == dst_json.get("ip")
                and src_json.get("op") == dst_json.get("op")
                and src_json.get("fr") == dst_json.get("fr")
            ):
                report["unchanged"] += 1
                new_hashes[rel] = file_sha256(src_raw)
                continue
            out_raw, info = adapt_lottie(src_raw, dst_raw)
        else:
            report["unchanged"] += 1
            new_hashes[rel] = file_sha256(src_raw)
            continue

        report["adapted"][rel] = info
        new_hashes[rel] = file_sha256(out_raw)
        if not dry_run:
            out_path = output_dir / BASE / rel
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(out_raw)

    if not dry_run:
        if spec is not None:
            new_spec = dict(spec)
            new_spec["files"] = new_hashes
            ver_file = target_dir / "version.txt"
            if ver_file.is_file():
                for line in ver_file.read_text(encoding="utf-8-sig").splitlines():
                    if line.startswith("VERSION="):
                        new_spec["adapted_for_version"] = line.split("=", 1)[1].strip()
                        break
            (output_dir / "pack.json").write_text(json.dumps(new_spec, ensure_ascii=False, indent=2), encoding="utf-8")
        (output_dir / "compat-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, required=True, help="Source pack directory containing local/emoji/.")
    parser.add_argument("--target", type=Path, required=True, help="Target EVA backup folder or drive root containing local/emoji/.")
    parser.add_argument("--output", type=Path, required=True, help="Output directory for the adapted pack.")
    parser.add_argument("--max-jpeg-bytes", type=int, default=None, help="Optional per-frame JPEG byte cap for resized DAT files.")
    parser.add_argument("--dry-run", action="store_true", help="Inspect mismatches without writing output files.")
    args = parser.parse_args()
    report = adapt_pack(args.pack, args.target, args.output, max_jpeg_bytes=args.max_jpeg_bytes, dry_run=args.dry_run)
    print(f"Unchanged: {report['unchanged']}, Adapted: {len(report['adapted'])}, Missing in target: {len(report['missing_in_target'])}")
    for rel, info in report["adapted"].items():
        print(f"  {rel}: {info}")


if __name__ == "__main__":
    main()
