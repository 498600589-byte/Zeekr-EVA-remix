"""EVA 0.0.14 原厂表情还原 · 仅限对应资源盘 · Python 3.9+。"""
import argparse
from binascii import crc_hqx
from contextlib import contextmanager, nullcontext
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

VERSION = '0.0.14'
HERE = Path(__file__).resolve().parent
BASE = Path('local/emoji')
REG = 'EmojiList.json'
MAP_SHA = '2eb26c543644b1dc97e5dbad5e535a68eda01049344b935bc224853d6b5a32b6'
CATALOG_SHA = '60281c18e6a06b43d7b9abcac6d74288c9e4d8220df51d522d4e4bc12af9f8d7'
# These legacy list files are present on this layout. Never copy or change them.
REFERENCES = {'EmojiList.json.mine': 55047, 'EmojiList.json.r2651': 51399, 'EmojiList.json.r2664': 8027}


def digest(data):
    return sha256(data).hexdigest() if data is not None else None


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('发现重复 JSON 字段。')
    return obj


def safe(root, name):
    # Reject symlink/junction components, including dangling reparse points.
    here = root
    for part in Path(name).parts:
        here = here / part
        try:
            attrs = here.lstat()
        except FileNotFoundError:
            continue
        if here.is_symlink() or getattr(attrs, 'st_file_attributes', 0) & 0x400:
            raise ValueError(f'请勿使用链接文件或目录 {name}')
    if here.resolve() != here.absolute():
        raise ValueError(f'无效路径 {name}')
    return here


def content(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def catalog(folder):
    # Pin the entire path whitelist before interpreting any path from the CSV.
    raw = safe(folder, '表情清单.csv').read_bytes().replace(b'\r\n', b'\n')
    if digest(raw) != CATALOG_SHA:
        raise ValueError('表情清单校验未通过，请重新解压原包。')
    rows = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    return {r['路径']: r['SHA-256'] or None for r in rows}


def validate(state, keys):
    registry = json.loads(state[REG], object_pairs_hook=unique)
    if registry['version'] != '0.0.1' or not isinstance(registry['files'], list):
        raise ValueError('表情索引版本不匹配。')
    rows = {r['file']: r for r in registry['files']}
    expected = set(REFERENCES)
    for name, signature in keys.items():
        data = state[name]
        if data is None and signature is None:
            continue
        basename = Path(name).name
        expected.add(basename)
        entry = rows.get(basename)
        if (not data or not entry or entry['type'] != int(name.endswith('.dat'))
                or type(entry['crc']) is not int
                or (name != REG and entry['crc'] != crc_hqx(data, 0xffff))):
            raise ValueError(f'文件缺失或登记校验失败 {name}，请保留自己的完整备份。')
    if len(rows) != len(registry['files']) or expected != set(rows):
        raise ValueError('表情登记有重复、缺失或不认识的项目，请勿混用资源版本。')
    if any(rows[k]['crc'] != v or rows[k]['type'] != 0 for k, v in REFERENCES.items()):
        raise ValueError('原厂辅助索引不匹配。')


def stock_files(folder, keys):
    data = {k: content(safe(folder, Path('stock') / k)) for k in keys}
    for name, signature in keys.items():
        if digest(data[name]) != signature:
            raise ValueError(f'原厂包校验未通过 {name}')
    validate(data, keys)
    return data


def device(root):
    text = safe(root, 'version.txt').read_text(encoding='utf-8-sig')
    if [x.strip() for x in text.splitlines() if x.strip().startswith('VERSION=')] != ['VERSION=' + VERSION]:
        raise ValueError('此包仅支持唯一标注为 0.0.14 的资源版本。')
    if digest(safe(root, 'local/EmojiMapList.json').read_bytes()) != MAP_SHA:
        raise ValueError('表情映射与该版本不匹配。')
    base = safe(root, BASE)
    for key, crc in REFERENCES.items():
        if crc_hqx(safe(base, key).read_bytes(), 0xffff) != crc:
            raise ValueError(f'辅助索引异常 {key}')
    return base


def read_state(base, keys):
    return {k: content(safe(base, k)) for k in keys}


def snapshot(folder, current):
    if folder.exists():
        raise ValueError('已有还原前备份。请用原目录撤回或在另一新目录重新解压，切勿覆盖备份。')
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        out = Path(tmp) / 'backup'
        out.mkdir()
        for key, data in current.items():
            if data is not None:
                path = out / key
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
        info = {'catalog': CATALOG_SHA, 'files': {k: digest(v) for k, v in current.items()}}
        (out / 'snapshot.json').write_text(json.dumps(info), encoding='utf-8')
        out.rename(folder)


def saved_state(folder, keys):
    meta = json.loads(safe(folder, 'snapshot.json').read_bytes(), object_pairs_hook=unique)
    saved = read_state(folder, keys)
    if meta != {'catalog': CATALOG_SHA, 'files': {k: digest(v) for k, v in saved.items()}}:
        raise ValueError('还原前备份不完整或已被改动。')
    validate(saved, keys)
    return saved


def replace(path, data):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.eva-')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


@contextmanager
def lock(base):
    path = base / '.eva-swap.lock'
    with path.open('x'):
        pass
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def update(base, current, desired, keys):
    changed = []
    try:
        # Always write the index last. Only the nine exact empty slots may disappear.
        for key in [k for k in keys if k != REG] + [REG]:
            if current[key] == desired[key]:
                continue
            dst = safe(base, key)
            if content(dst) != current[key]:
                raise ValueError(f'其他程序改动了 {key}')
            replace(dst, desired[key])
            changed.append(key)
            if content(dst) != desired[key]:
                raise OSError(f'回读不符 {key}')
        result = read_state(base, keys)
        if result != desired:
            raise OSError('整包回读不符。')
        validate(result, keys)
    except BaseException:
        failed = []
        for key in reversed(changed):
            try:
                path = safe(base, key)
                replace(path, current[key])
                if content(path) != current[key]:
                    failed.append(key)
            except (OSError, ValueError):
                failed.append(key)
        if failed:
            raise OSError(f'回滚未完成。保留完整备份，核对 {failed}')
        raise


def run(folder, action='verify', volume=None):
    folder = Path(folder).resolve()
    keys = catalog(folder)
    stock = stock_files(folder, keys)
    if action == 'verify':
        print('本地包核验通过。120 项原厂表情、2 张告警图、1 份表情索引。未访问设备。')
        return
    if action not in ('check', 'apply', 'undo'):
        raise ValueError('未知操作。')
    root = Path(volume).resolve()
    if folder.is_relative_to(root) or root.is_relative_to(folder):
        raise ValueError('请将工具解压到电脑本地独立目录。')
    backup = safe(folder, 'backup')
    base = device(root)
    with (nullcontext() if action == 'check' else lock(base)):
        device(root)
        current = read_state(base, keys)
        validate(current, keys)
        if action == 'undo':
            if current != stock:
                raise ValueError('当前表情已变动，不能直接覆盖。')
            desired = saved_state(backup, keys)
        else:
            desired = stock
        changed = [k for k in keys if current[k] != desired[k]]
        removed = sum(desired[k] is None for k in changed)
        print(f'资源盘匹配 0.0.14。预计更新 {len(changed)-removed} 个文件（含变动的索引），撤下 {removed} 个补位。')
        if current == desired:
            print('已经匹配，无需修改。')
            return
        if shutil.disk_usage(base).free < sum(len(desired[k] or b'') for k in changed) + 1048576:
            raise ValueError('EVA 可用空间不足。')
        if action != 'undo':
            if backup.exists():
                raise ValueError('已有还原前备份，请将下载包解压到新目录。')
            if shutil.disk_usage(folder).free < sum(len(v or b'') for v in current.values()) + 1048576:
                raise ValueError('电脑本地备份空间不足。')
        if action == 'check':
            print('只读预检通过。未写入设备。请先完整备份资源盘。')
            return
        if action == 'apply':
            snapshot(backup, current)
            if saved_state(backup, keys) != current:
                raise ValueError('备份回读异常，未改动表情。')
        device(root)
        update(base, current, desired, keys)
        print('已回读核对全部表情、告警图和索引。请保存此目录和备份，安全弹出后再重连。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='verify', choices=['verify', 'check', 'apply', 'undo'])
    parser.add_argument('volume', type=Path, nargs='?')
    args = parser.parse_args()
    if args.action == 'verify':
        if args.volume is not None:
            parser.error('本地核验不接受盘符。')
    else:
        if os.name != 'nt' or args.volume is None:
            parser.error('操作资源盘请使用 Windows 并指定 EVA 可移动盘根目录。')
        from ctypes import windll
        root = args.volume
        if (not root.is_absolute() or root != Path(root.anchor) or root.resolve() != root
                or not re.fullmatch(r'[A-Za-z]:', root.drive)
                or windll.kernel32.GetDriveTypeW(str(root)) != 2):
            parser.error('请指定 EVA 可移动盘根目录。')
    run(HERE, args.action, args.volume)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise SystemExit(f'已停止。{exc}') from None
