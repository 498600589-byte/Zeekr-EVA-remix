"""Offline JOJO tests. Only temporary folders are used for writing."""
import argparse
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch
from zipfile import ZipFile

import install
from install import BASE, LIST, HERE, MAP, digest
from package3 import build


def tree(root):
    return {p.relative_to(root): digest(p.read_bytes()) for p in root.rglob("*") if p.is_file()}


def rejected(func):
    try:
        func()
    except (OSError, ValueError):
        return
    raise AssertionError("Unexpected success")


def test_disk(source, folder, package, detailed):
    disk = folder / "volume"
    backup = folder / "backup"
    (disk / MAP).parent.mkdir(parents=True)
    shutil.copyfile(source / MAP, disk / MAP)
    shutil.copyfile(source / "version.txt", disk / "version.txt")
    shutil.copytree(source / BASE, disk / BASE)
    state = tree(disk)
    data, layout, _ = install.read_pack(package)
    def run(restore=False, *, check_only=False):
        with contextlib.redirect_stdout(io.StringIO()):
            install.deploy(package, disk, backup, restore, check_only=check_only)
    run(check_only=True)
    assert tree(disk) == state and not backup.exists()
    if detailed:
        reg = disk / BASE / LIST
        original = reg.read_bytes()
        rows = json.loads(original)
        rows["files"].append(rows["files"][0])
        reg.write_bytes(install.encode(rows))
        rejected(run)
        reg.write_bytes(original)
        for path in (disk / "version.txt", disk / MAP, package / BASE / "Blink.json",
                     disk / BASE / "Blink.json", package / "表情清单.csv"):
            prior = path.read_bytes()
            path.write_bytes(b"VERSION=0.0.16\n")
            rejected(run)
            path.write_bytes(prior)
        assert not backup.exists() and tree(disk) == state
        original_replace = install.replace
        def fail_registry(data, path):
            if path == reg:
                raise OSError("Simulated write failure just before registry update")
            return original_replace(data, path)
        with patch.object(install, "replace", fail_registry):
            rejected(run)
        assert tree(disk) == state
        rejected(lambda: install.deploy(package, disk, disk / "backup"))
    run()
    new, saved = tree(disk), tree(backup)
    assert saved and state != new
    assert all(new[BASE / name] == digest(d) for name,d in data.items())
    targets = {BASE / n for n in data} | {BASE / LIST}
    assert {k:v for k,v in state.items() if k not in targets} == {k:v for k,v in new.items() if k not in targets}
    install.validate_state({p.relative_to(BASE):(disk / p).read_bytes() for p in targets}, layout)
    run()
    assert saved == tree(backup) and tree(disk) == new
    if detailed:
        blink = backup / "Blink.json"
        good = blink.read_bytes()
        blink.write_bytes(b"broken")
        rejected(lambda: run(restore=True))
        assert tree(disk) == new
        blink.write_bytes(good)
    run(restore=True)
    assert state == tree(disk) and saved == tree(backup)
    print(f"{len(state)} original files restored byte for byte. 129 slots and unrelated files checked.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("volumes", nargs="+", type=Path, help="Paths of offline backups of 0.0.14")
    sources = parser.parse_args().volumes
    material = HERE / "build"
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        lane = Path(tmp) / "input"
        for row in json.loads((HERE / "slots3.json").read_bytes()):
            rel = BASE / row["file"]
            (lane / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(material / rel, lane / rel)
        archive = build(lane)
        assert digest(archive.read_bytes()) == digest((material / archive.name).read_bytes())
        package = Path(tmp) / "unpacked"
        with ZipFile(archive) as z:
            z.extractall(package)
        subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "install.py", "verify"],
                       cwd=package, check=True)
        for i,source in enumerate(sources):
            test_disk(source, Path(tmp) / f"case{i}", package, i==0)
    print("Passed: JOJO 3.0 package")


if __name__ == "__main__":
    main()
