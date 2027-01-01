"""Build a deterministic, allowlisted ZIP from an unmodified 0.0.14 backup."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from restore import HERE, catalog, device, digest, read_state, validate


def build(volume, output):
    source = volume.resolve()
    if output.resolve().is_relative_to(source):
        raise ValueError('请勿将输出放到原备份中。')
    keys = catalog(HERE)
    files = read_state(device(source), keys)
    validate(files, keys)
    if {name: digest(data) for name, data in files.items()} != keys:
        raise ValueError('原始素材与已核对的原厂版本不一致。')
    payload = {'stock/' + name: content for name, content in files.items() if content is not None}
    for name in ('restore.py', '表情清单.csv', '先读我.txt'):
        payload[name] = (HERE / name).read_bytes().replace(b'\r\n', b'\n')
    with ZipFile(output, 'x') as z:
        for name, data in payload.items():
            z.writestr(ZipInfo('eva-stock-0.0.14/' + name), data, compress_type=ZIP_DEFLATED, compresslevel=6)
    print(output.name, digest(output.read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('backup', type=Path)
    parser.add_argument('output', type=Path)
    options = parser.parse_args()
    build(options.backup, options.output)
