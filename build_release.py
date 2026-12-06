#!/usr/bin/env python3
"""Build public release ZIPs from an explicit file inventory, excluding local data."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = 'v1.0.1'
TOP_FILES = (
    'README.md', 'README_PL.md', 'WINDOWS.md', 'TRACK_INSTALL.md', 'START_DLA_AGENTA.md',
    'START_DLA_CODEXA.md', 'AGENTS.md', 'NOTICE.md', 'CHANGELOG.md',
    'install_s8.py', 'check_boost.py', 'test_installer.py', 'build_release.py',
    '.gitignore', '.gitattributes',
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(data):
    return (json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode('utf-8')


def inventory():
    files = {name: (ROOT/name).read_bytes() for name in TOP_FILES}
    # Inventory from the curated publication package; reject runtime/private output.
    forbidden = ('__pycache__', '.s8-backups', 'generated-mods')
    for folder in ('track', 'sodi', 'docs', 'ci'):
        for path in sorted((ROOT/folder).rglob('*')):
            if not path.is_file():
                continue
            relative = path.relative_to(ROOT).as_posix()
            if any(part in path.parts for part in forbidden) or path.suffix in ('.pkz', '.wav', '.exe', '.pyc', '.log'):
                raise ValueError('Niedozwolony plik publikacji: '+relative)
            if path.name in ('profile.ini', 'calib.txt', 'controls.txt', 'installation.json', 'runtime-check.json'):
                raise ValueError('Lokalne dane nie naleza do wydania: '+relative)
            files[relative] = path.read_bytes()
    return files


def archive(path, prefix, files):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(prefix+'/'+name, (2026, 12, 6, 12, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert len(z.infolist()) == len(files)
        for name, data in files.items():
            assert sha(z.read(prefix+'/'+name)) == sha(data), name


def main():
    files = inventory()
    manifest = json_bytes({name: sha(data) for name, data in sorted(files.items())})
    (ROOT/'SHA256.json').write_bytes(manifest)
    files['SHA256.json'] = manifest
    out = ROOT/'dist'
    out.mkdir(exist_ok=True)
    full = out/f'S8_Race_V3_SODI_MOZA_{VERSION}.zip'
    track = out/f'S8_Race_V3_Track_{VERSION}.zip'
    archive(full, f'S8_Race_V3_SODI_MOZA_{VERSION}', files)
    standalone = {name.replace('track/', 'tracks/', 1): data for name, data in files.items()
                  if name.startswith('track/')}
    standalone['README.md'] = files['TRACK_INSTALL.md']
    standalone['TRACK_INSTALL.md'] = files['TRACK_INSTALL.md']
    standalone['NOTICE.md'] = files['NOTICE.md']
    standalone['AGENTS.md'] = (
        '# Install only this track\n\nRead TRACK_INSTALL.md. Verify SHA256_TRACK.json. '
        'Back up and copy only tracks/s8_race_v3 into the user\'s KRP mods/tracks. '
        'Do not change controls, calibration, other mods or profiles. '
        'Do not close the game without instruction. Confirm the track loads in Testing.\n'
    ).encode()
    standalone['SHA256_TRACK.json'] = json_bytes({name: sha(data) for name,data in sorted(standalone.items())})
    archive(track, f'S8_Race_V3_Track_{VERSION}', standalone)
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in (track, full)), encoding='utf-8')
    print(json.dumps({p.name: {'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes())}
                      for p in (track, full)}, indent=2))


if __name__ == '__main__':
    main()
