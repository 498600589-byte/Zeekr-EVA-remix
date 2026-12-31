"""Export a local /jojo3/ viewer from the actual JOJO 3.0 device files.

python -B -X utf8 gallery3.py    # requires ffmpeg, ffprobe and lottie-web
Static assets only. The output can be hosted under any HTTP(S) subdirectory.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
OUT = HERE / "preview/gallery"
SOURCE = HERE / "build/local/emoji"
RUNTIME = Path("使用说明/nailoong/jester/full/lottie.min.js")
DAT_CODEC = "h264-crf19-25-v1"


def category(i):
    if i in (1, 2, 3, 4, 5, 24, 25, 26, 120, 122):
        return "开机待机"
    if 6 <= i <= 14 or 47 <= i <= 49 or 100 <= i <= 101 or i in (121, 125):
        return "问候聆听"
    if 15 <= i <= 20 or 58 <= i <= 66 or i >= 127:
        return "音乐舞蹈"
    if 70 <= i <= 73 or i in (117, 126):
        return "节日"
    if i in (21, 37, 38, 40, 41, 74, 75, 119) or any(
            a <= i <= b for a, b in [(27, 30), (33, 36), (53, 57), (67, 69)]):
        return "用车提示"
    if 76 <= i <= 93 or 110 <= i <= 116:
        return "道具手势"
    return "心情日常"


def load_runtime():
    for parent in (HERE, *HERE.parents):
        for candidate in (parent / "lottie.min.js", parent / RUNTIME, parent / "EVA_GitHub_EN" / RUNTIME):
            if candidate.is_file():
                return candidate
    raise FileNotFoundError("Place lottie.min.js beside gallery3.py.")


def export(r):
    raw = (SOURCE / r["file"]).read_bytes()
    ident = r["id"]
    digest = sha256(raw).hexdigest()
    filename = f"{ident:03d}-" + digest[:10] + (".mp4" if r["type"] else ".json")
    target = OUT / "clips" / filename
    if r["type"]:
        offset, count = struct.unpack_from("<II", raw)
        assert offset == 8 * (count + 1) and count == r["frames"]
        for start, size in struct.iter_unpack("<II", raw[8:offset]):
            assert start == offset and raw[start:start+2] == b"\xff\xd8"
            offset += size
            assert raw[offset-2:offset] == b"\xff\xd9"
        assert offset == len(raw)
        if not target.exists():
            seq = memoryview(raw)[8*(count+1):]
            with tempfile.TemporaryDirectory(dir=OUT) as temp:
                path = Path(temp) / target.name
                subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-threads", "1",
                                "-filter_threads", "1", "-f", "mjpeg", "-framerate", str(r["fps"]),
                                "-i", "pipe:0", "-an", "-vf", "transpose=2,scale=in_range=full:out_range=tv,format=yuv420p",
                                "-c:v", "libx264", "-threads", "2", "-preset", "veryfast",
                                "-crf", "19", "-movflags", "+faststart", str(path)],
                               input=seq, check=True)
                path.replace(target)
        stats = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "json", str(target)]))["streams"][0]
        assert (stats["width"], stats["height"], stats["r_frame_rate"], int(stats["nb_frames"])) == (
            r["height"], r["width"], f"{r['fps']}/1", r["frames"]), (stats, r)
    else:
        obj = json.loads(raw)
        assert [obj[k] for k in ["w", "h", "ip", "op", "fr"]] == [r[k] for k in ["width", "height", "ip", "op", "fps"]]
        assert all("p" not in a or a["p"].startswith("data:image/") for a in obj.get("assets", []))
        target.write_bytes(raw)
    return {"id": ident, "title":r["oem_label"], "group":category(ident),
            "frames":r["frames"], "fps":r["fps"], "path":filename, "w":r["height"], "h":r["width"],
            "name":Path(r["file"]).stem.removesuffix("_merged")}


def main():
    entries = json.loads((HERE / "slots3.json").read_bytes())
    assert [r["id"] for r in entries] == list(range(1, 130))
    assert [r["id"] for r in entries if r["frames"] == 1] == [1]
    assert sum(r["frames"] for r in entries) == 10109
    runtime = load_runtime()
    clips = OUT / "clips"
    clips.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        items = list(pool.map(export, entries))
    shutil.copyfile(runtime, OUT / "lottie.min.js")
    data = json.dumps(items, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (HERE / "gallery3.html").read_text("utf-8").replace("/* SLOTS */[]", data)
    assert data in html
    (OUT / "index.html").write_text(html, encoding="utf-8")
    active = {r["path"] for r in items}
    for existing in clips.iterdir():
        if (existing.is_file() and existing.suffix in (".json", ".mp4") and len(existing.stem) == 14
                and existing.name[:3].isdigit() and existing.name not in active):
            existing.unlink()
    print(f"Gallery {OUT}: {len(items)} slots, {sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6:.2f} MB")
    print(Counter(i["group"] for i in items))


if __name__ == "__main__":
    main()
