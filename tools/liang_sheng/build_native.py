"""Offline-only EVA DAT candidate builder. Never opens or writes a device.

Default: audit the known 0.0.14 baseline and write native_compatibility.json.
Explicit --build: render ordinary, existing type-1 slots through
render_liang.render_entry(entry, t), where t is normalized progress [0, 1].
No device installer, map replacement, startup or preload replacement is provided.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import importlib
from io import BytesIO
import json
from pathlib import Path
import re
from struct import Struct
import sys
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT.parent / "EVA_全量备份_20261124"
PAIR = Struct("<II")
PROTECTED = {
    2: "First activation / binding screen",
    3: "Connection / binding status screen",
    26: "Power-on animation",
    38: "Overspeed safety warning",
    67: "Sentinel/security status",
    75: "Rear cross traffic / door opening safety warning",
}
REPORT = ROOT / "native_compatibility.json"


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def parse_dat(raw: bytes) -> list[bytes]:
    """Validate the complete offset table, contiguous payloads and JPEG decoding."""
    if len(raw) < 16:
        raise ValueError("DAT header is truncated")
    offset, count = PAIR.unpack_from(raw)
    if count < 1 or offset != PAIR.size * (count + 1) or offset >= len(raw):
        raise ValueError("Invalid DAT count or header offset")
    frames = []
    for i in range(count):
        start, length = PAIR.unpack_from(raw, PAIR.size * (i + 1))
        if start != offset or length < 4 or start + length > len(raw):
            raise ValueError(f"Invalid DAT frame {i} offset/size")
        jpeg = raw[start : start + length]
        if jpeg[:2] != b"\xff\xd8" or jpeg[-2:] != b"\xff\xd9":
            raise ValueError(f"DAT frame {i} is not a complete JPEG")
        with Image.open(BytesIO(jpeg)) as frame:
            if frame.format != "JPEG" or frame.info.get("progressive"):
                raise ValueError(f"DAT frame {i} is not baseline JPEG")
            frame.load()
        frames.append(jpeg)
        offset += length
    if offset != len(raw):
        raise ValueError("DAT trailing or unreferenced bytes")
    return frames


def pack_dat(frames: list[bytes]) -> bytes:
    offset = PAIR.size * (len(frames) + 1)
    header = bytearray(PAIR.pack(offset, len(frames)))
    for frame in frames:
        header.extend(PAIR.pack(offset, len(frame)))
        offset += len(frame)
    return bytes(header) + b"".join(frames)


def read_catalog() -> dict:
    path = ROOT / "catalog.json"
    if not path.exists():
        return {"entries": []}
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict) or not isinstance(payload.get("entries"), list):
        raise ValueError("catalog.json must contain an entries array")
    return payload


def source_path(row: dict) -> Path:
    name = row["name"]
    if not re.fullmatch(r"[A-Za-z0-9_]+", name):
        raise ValueError(f"Unexpected native resource key: {name!r}")
    if row["type"] == 1:
        return Path("local/emoji/jpg_merge") / name / (name + "_merged.dat")
    return Path("local/emoji") / (name + ".json")


def audit() -> dict:
    raw_map = (BASELINE / "local/EmojiMapList.json").read_bytes()
    payload = json.loads(raw_map)
    version_text = (BASELINE / "version.txt").read_text(encoding="utf-8-sig")
    version_match = re.search(r"^VERSION=(\S+)", version_text, re.MULTILINE)
    device_version = version_match.group(1) if version_match else None
    if device_version != "0.0.14":
        raise ValueError("This audit only supports the known EVA 0.0.14 baseline")
    catalog = read_catalog()
    by_id = {entry["id"]: entry for entry in catalog["entries"]}
    records = []
    for row in payload["data"]:
        rel = source_path(row)
        path = BASELINE / rel
        record = {
            "id": row["id"],
            "name": by_id.get(row["id"], {}).get("name", row["name"]),
            "native_key": row["name"],
            "source_type": row["type"],
            "need_preload": row["need_preload"],
            "source_path": rel.as_posix(),
            "source_exists": path.is_file(),
            "eligible_offline_dat_candidate": False,
            "device_tested": False,
        }
        if path.is_file():
            data = path.read_bytes()
            record.update(source_bytes=len(data), source_sha256=digest(data))
            if row["type"] == 1:
                frames = parse_dat(data)
                dimensions = []
                for jpeg in frames:
                    with Image.open(BytesIO(jpeg)) as image:
                        dimensions.append(list(image.size))
                record.update(
                    original_frame_count=len(frames),
                    original_frame_dimensions=sorted({tuple(x) for x in dimensions}),
                    original_max_jpeg_bytes=max(map(len, frames)),
                    jpeg_target_bytes=min(max(map(len, frames)), 14000),
                    candidate_total_bytes_limit=len(data) * 2,
                )
        if row["id"] in PROTECTED:
            record["status"] = "protected_original_resource"
            record["reason"] = PROTECTED[row["id"]]
        elif row["need_preload"]:
            record["status"] = "protected_preload_resource"
            record["reason"] = "Keep the original preloaded resource and registration"
        elif not path.is_file():
            record["status"] = "missing_original_resource"
            record["reason"] = "Do not invent native resources or use earlier custom files as OEM"
        elif row["type"] != 1:
            record["status"] = "lottie_preview_only"
            record["reason"] = "This builder does not convert bitmap portraits to device Lottie"
        else:
            record["status"] = "eligible_not_built"
            record["eligible_offline_dat_candidate"] = True
            record["reason"] = "Ordinary existing DAT slot; offline structural candidate only"
        records.append(record)
    for entry in catalog["entries"]:
        if isinstance(entry["id"], str):
            records.append({
                "id": entry["id"], "name": entry["name"],
                "native_key": None, "source_exists": False,
                "eligible_offline_dat_candidate": False,
                "status": "custom_preview_only", "device_tested": False,
                "reason": ("Category startup or standby animation is an independent video preview"
                           if entry.get("screen_state") else "Signature action has no allocated OEM slot"),
            })
    summary = dict(Counter(record["status"] for record in records))
    summary.update(
        mapped_oem_entries=len(payload["data"]),
        dat_type_entries=sum(row["type"] == 1 for row in payload["data"]),
        lottie_type_entries=sum(row["type"] == 0 for row in payload["data"]),
        existing_dat_files=sum(r["source_type"] == 1 and r["source_exists"] for r in records if "source_type" in r),
        expected_catalog_entries=len(catalog["entries"]),
        eligible_candidate_source_total_bytes=sum(r.get("source_bytes", 0) for r in records if r["eligible_offline_dat_candidate"]),
    )
    return {
        "schema_version": 1,
        "style": "liang-sheng-v1",
        "mode": "offline_structural_audit_only",
        "baseline_directory": str(BASELINE),
        "source_version": device_version,
        "source_map_version": payload.get("version"),
        "source_map_sha256": digest(raw_map),
        "device_tested": False,
        "installer_included": False,
        "map_modified": False,
        "notes": [
            "All 116 registered actions may have web previews; this does not imply 116 native-compatible replacements.",
            "The 60 fps preview rate is independent of EVA device playback scheduling.",
            "Preserve the original mapping, frame counts, dimensions, startup, binding, preload and safety resources.",
            "Generated DAT files are offline candidates. No actual device memory, frame scheduling or black-screen testing is claimed.",
            "No mounted disk, serial port or USB device is accessed by this script.",
        ],
        "summary": summary,
        "entries": records,
    }


def encode_jpeg(image: Image.Image, budget: int) -> tuple[bytes, int, bool]:
    """Choose the highest quality meeting the OEM max-frame target (floor 20)."""
    def encoded(quality: int) -> bytes:
        out = BytesIO()
        image.save(out, "JPEG", quality=quality, optimize=True, progressive=False, subsampling=2)
        return out.getvalue()

    lowest = encoded(20)
    if len(lowest) > budget:
        return lowest, 20, False
    best, chosen = lowest, 20
    lo, hi = 21, 85
    while lo <= hi:
        quality = (lo + hi) // 2
        data = encoded(quality)
        if len(data) <= budget:
            best, chosen, lo = data, quality, quality + 1
        else:
            hi = quality - 1
    return best, chosen, True


def build_one(record: dict, entry: dict, renderer: Callable) -> dict:
    original = (BASELINE / record["source_path"]).read_bytes()
    if digest(original) != record["source_sha256"]:
        raise ValueError("Baseline changed since audit")
    old_frames = parse_dat(original)
    frames, qualities, frames_within_budget = [], [], []
    for i, old in enumerate(old_frames):
        with Image.open(BytesIO(old)) as reference:
            width, height = reference.size
        upright = renderer(entry, i / max(len(old_frames) - 1, 1))
        if not isinstance(upright, Image.Image) or upright.size != (448, 384):
            raise ValueError("render_entry must return a PIL 448 x 384 image")
        native = upright.convert("RGB").resize((height, width), Image.Resampling.LANCZOS)
        native = native.transpose(Image.Transpose.ROTATE_270)
        jpeg, quality, within = encode_jpeg(native, record["jpeg_target_bytes"])
        frames.append(jpeg)
        qualities.append(quality)
        frames_within_budget.append(within)
    raw = pack_dat(frames)
    decoded = parse_dat(raw)
    if decoded != frames or len(decoded) != len(old_frames):
        raise ValueError("Native candidate failed round-trip")
    for generated, reference in zip(decoded, old_frames):
        with Image.open(BytesIO(generated)) as image, Image.open(BytesIO(reference)) as stock:
            if image.size != stock.size:
                raise ValueError("Frame dimensions changed")
    if len(set(frames)) < min(3, len(frames)):
        raise ValueError("Candidate has no meaningful unique animation frames")
    flags = []
    if not all(frames_within_budget):
        flags.append("one_or_more_frames_exceed_oem_max_jpeg_target")
    if len(raw) > record["candidate_total_bytes_limit"]:
        flags.append("dat_total_exceeds_two_times_original")
    if min(qualities) <= 25:
        flags.append("low_jpeg_quality_visual_review_required")
    bucket = "review_required" if flags else "within_budget"
    destination = ROOT / "native_candidates" / bucket / record["source_path"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(raw)
    if digest(destination.read_bytes()) != digest(raw):
        raise ValueError("Written candidate readback failed")
    return {
        "status": "candidate_needs_review" if flags else "candidate_structurally_verified",
        "candidate_path": destination.relative_to(ROOT).as_posix(),
        "candidate_bytes": len(raw),
        "candidate_sha256": digest(raw),
        "candidate_frames": len(frames),
        "candidate_unique_frames": len(set(frames)),
        "candidate_max_jpeg_bytes": max(map(len, frames)),
        "candidate_min_jpeg_quality": min(qualities),
        "candidate_max_jpeg_quality": max(qualities),
        "candidate_size_ratio": round(len(raw) / len(original), 4),
        "jpeg_target_met": all(frames_within_budget),
        "total_size_target_met": len(raw) <= record["candidate_total_bytes_limit"],
        "review_flags": flags,
        "device_tested": False,
    }


def save_report(report: dict) -> None:
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Explicitly render offline candidates")
    parser.add_argument("--ids", type=int, nargs="+", help="Optional ordinary OEM ids to build")
    parser.add_argument("--render-module", default="render_liang", help="Module exposing render_entry(entry,t)")
    args = parser.parse_args()
    report = audit()
    save_report(report)
    print(json.dumps(report["summary"], ensure_ascii=False), flush=True)
    if not args.build:
        print("Audit only. No candidates rendered and no device accessed.")
        return
    catalog = read_catalog()
    by_id = {entry["id"]: entry for entry in catalog["entries"]}
    if not by_id:
        raise ValueError("catalog.json entries are required for rendering")
    eligible = [row for row in report["entries"] if row["eligible_offline_dat_candidate"]]
    if args.ids:
        unknown = set(args.ids) - {row["id"] for row in eligible}
        if unknown:
            raise ValueError(f"Requested protected, missing or unsupported native ids: {sorted(unknown)}")
        eligible = [row for row in eligible if row["id"] in args.ids]
    render_module = importlib.import_module(args.render_module)
    renderer = render_module.render_entry
    report["mode"] = "offline_candidate_build"
    for index, record in enumerate(eligible, 1):
        record.update(build_one(record, by_id[record["id"]], renderer))
        print(f"{index}/{len(eligible)} id={record['id']} {record['status']} bytes={record['candidate_bytes']}", flush=True)
        save_report(report)
    built = [r for r in report["entries"] if "candidate_bytes" in r]
    original_total = sum(r["source_bytes"] for r in built)
    candidate_total = sum(r["candidate_bytes"] for r in built)
    report["build_summary"] = {
        "built_candidates": len(built),
        "structurally_verified_within_budget": sum(r["status"] == "candidate_structurally_verified" for r in built),
        "review_required": sum(r["status"] == "candidate_needs_review" for r in built),
        "source_total_bytes": original_total,
        "candidate_total_bytes": candidate_total,
        "aggregate_total_limit_bytes": 2 * original_total,
        "aggregate_two_times_original_met": candidate_total <= 2 * original_total,
        "device_tested": False,
    }
    save_report(report)
    print(json.dumps(report["build_summary"], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
