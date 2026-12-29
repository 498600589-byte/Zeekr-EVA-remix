"""Match EVA Buu resources to the drive's actual files before installing."""
import argparse
import json
from pathlib import Path

if __package__:
    from . import adapt_pack_compat as adapter, family_pack as installer
else:
    import adapt_pack_compat as adapter
    import family_pack as installer

HERE = Path(__file__).resolve().parent
VARIANTS = {"FirstActivation.json"} | {
    f"jpg_merge/C{i:08}/C{i:08}_merged.dat" for i in range(111, 117)
}


def geometry(path, raw):
    if path.suffix == ".dat":
        metadata = adapter.parse_dat(raw)
        return (*metadata["size"], metadata["count"])
    entry = json.loads(raw)
    result = tuple(entry[k] for k in ("w", "h", "ip", "op", "fr"))
    if any(type(x) not in (int, float) for x in result):
        raise ValueError(f"Invalid animation header: {path}")
    return result


def select_layout(package, spec, rows, original, files):
    if (spec.get("style") != "eva-buu-dragon" or spec.get("resource_version") != "layout"
            or len(files) != 129 or set(spec["variants"]) != VARIANTS
            or not VARIANTS.issubset(spec["files"])):
        raise ValueError("Incomplete Buu pack.")
    index = {row["file"].lower(): row for row in rows}
    if len(index) != len(rows):
        raise ValueError("Duplicate resource in EVA index.")
    modes = set()
    selected = {}
    for path, default in files.items():
        key = path.as_posix()
        name = path.name.lower()
        current = original[path]
        if current is None:
            if name not in adapter.OPTIONAL_SLOTS:
                raise ValueError(f"Missing required resource: {name}")
            selected[path] = default
            continue
        if index[name].get("type") != int(path.suffix == ".dat"):
            raise ValueError(f"Wrong resource type: {name}")
        actual = geometry(path, current)
        standard = geometry(path, default)
        if key in VARIANTS:
            alt = installer.checked_path(package, Path("variants") / path).read_bytes()
            if installer.digest(alt) != spec["variants"][key]:
                raise ValueError(f"Variant checksum failed: {name}")
            if actual == geometry(path, alt):
                modes.add("alternate")
                selected[path] = alt
                continue
            modes.add("standard")
        if actual != standard:
            raise ValueError(f"Unrecognized resource layout: {name} {actual}")
        selected[path] = default
    if len(modes) != 1:
        raise ValueError("Mixed resource layouts. Check the original EVA backup.")
    print(f"Matched {modes.pop()} animation layout.")
    return selected


def deploy(package, volume, backup, restore=False, *, check_only=False):
    installer.deploy(package, volume, backup, restore, select_layout=select_layout,
                     check_only=check_only)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "install", "restore"])
    parser.add_argument("volume", type=Path)
    parser.add_argument("--backup", type=Path, default=HERE / "backup")
    args = parser.parse_args()
    root = args.volume.resolve()
    if args.action != "check":
        from ctypes import windll
        if root != Path(root.anchor) or windll.kernel32.GetDriveTypeW(str(root)) != 2:
            parser.error("Select the EVA removable drive root, e.g. H:\\")
    deploy(HERE, root, args.backup, args.action == "restore", check_only=args.action == "check")
