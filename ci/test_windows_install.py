"""Native Windows installer test with synthetic assets; never runs a real game."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install_s8 as installer
from fixture_game import create


def registry_discovery(game, profile, steam, libraries):
    import winreg
    key_root = 'Software\\S8InstallerTest-'+uuid.uuid4().hex
    original_open = winreg.OpenKey
    try:
        for suffix, name, value in [('Steam', 'SteamPath', str(steam)),
                                    ('Folders', 'Personal', str(profile.parents[3]))]:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_root+'\\'+suffix) as key:
                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)
        def redirected(key, path, *args, **kwargs):
            if path == r'Software\Valve\Steam':
                path = key_root+'\\Steam'
            elif path.endswith('Explorer\\User Shell Folders'):
                path = key_root+'\\Folders'
            return original_open(key, path, *args, **kwargs)
        with patch.object(winreg, 'OpenKey', side_effect=redirected):
            roots = installer.steam_libraries()
            assert libraries.resolve() in roots
            docs = installer.document_roots(roots)
            assert profile.parent.parent.resolve() in docs
            args = argparse.Namespace(game_dir=None, profile_dir=None, mods_dir=None)
            assert installer.select_paths(args)[:2] == (game.resolve(), profile.resolve())
    finally:
        for suffix in ('Steam', 'Folders', ''):
            try: winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_root+('\\'+suffix if suffix else ''))
            except FileNotFoundError: pass


def main():
    if sys.platform != 'win32':
        raise SystemExit('Run this test on native Windows.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--report', type=Path, required=True)
    args = ap.parse_args()
    installer.verify_package()
    with tempfile.TemporaryDirectory(prefix='s8-windows-') as tmp:
        root = Path(tmp)/'Łukasz Żółć'
        steam, library = root/'Steam', root/'Steam Library'
        game = library/'steamapps/common/Kart Racing Pro'
        profile = root/'OneDrive - Test/Documents/PiBoSo/Kart Racing Pro/profiles/Test'
        create(game, profile)
        (steam/'steamapps').mkdir(parents=True)
        (steam/'steamapps/libraryfolders.vdf').write_text(
            '"libraryfolders" { "1" { "path" "'+str(library).replace('\\','\\\\')+'" } }', encoding='utf-8')
        registry_discovery(game, profile, steam, library)
        # Reuse the integration/rollback tests on the Windows filesystem.
        integration = root/'integration.json'
        subprocess.run([sys.executable, str(ROOT/'test_installer.py'), '--game-dir', str(game),
                        '--profile-dir', str(profile), '--report', str(integration)], check=True)
        base = [sys.executable, str(ROOT/'install_s8.py'), '--game-dir', str(game), '--profile-dir', str(profile)]
        archive_hashes = {p.name: installer.digest(p) for p in game.glob('*.pkz')}
        before = {p.name: p.read_bytes() for p in profile.iterdir() if p.is_file()}
        # Real CLI with redirected output (as an agent uses it), a native OEM code page and Unicode paths.
        env = dict(os.environ, PYTHONIOENCODING='cp1252')
        dry = subprocess.run(base+['--dry-run'], env=env, capture_output=True, check=True)
        assert b'"dry_run": true' in dry.stdout
        assert before == {p.name:p.read_bytes() for p in profile.iterdir() if p.is_file()}
        assert not (game/'plugins').exists()
        custom = root/'Mody Żółć'
        (game/'core.ini').write_text('[mods]\nfolder='+str(custom)+'\n', encoding='utf-8')
        subprocess.run(base, env=env, capture_output=True, check=True)
        report = json.loads((profile.parent.parent/'s8-installation.json').read_text(encoding='utf-8'))
        assert Path(report['mods']).samefile(custom), (report['mods'], str(custom))
        assert (custom/'tracks/s8_race_v3/s8_race_v3.map').is_file()
        assert (custom/'karts/s8_sodi_rsx2_plus/s8_sodi_rsx2_plus.cfg').is_file()
        assert (game/'plugins/s8_boost64.dlo').is_file()
        assert (profile/'calib.txt').read_bytes() == before['calib.txt']
        assert archive_hashes == {p.name:installer.digest(p) for p in game.glob('*.pkz')}
        # Windows denies renaming a DLL opened without FILE_SHARE_DELETE.
        # Verify that earlier directory replacements are rolled back in that case.
        track_ini = custom/'tracks/s8_race_v3/s8_race_v3.ini'
        track_ini.write_bytes(track_ini.read_bytes()+b'; rollback sentinel\r\n')
        targets = {entry['target']: installer.contents(Path(entry['target'])) for entry in report['installed']}
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        open_file = kernel.CreateFileW
        open_file.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p,
                              ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
        open_file.restype = ctypes.c_void_p
        close = kernel.CloseHandle; close.argtypes = [ctypes.c_void_p]; close.restype = ctypes.c_int
        handle = open_file(str(game/'plugins/s8_boost64.dlo'), 0x80000000, 1, None, 3, 0x80, None)
        assert handle not in (None, ctypes.c_void_p(-1).value)
        try:
            locked = subprocess.run(base, capture_output=True)
            assert locked.returncode != 0, 'Installer overwrote a locked DLL'
            assert targets == {name: installer.contents(Path(name)) for name in targets}
        finally:
            close(handle)
        # A real process named kart.exe must block writes. It is our copied Python, not the game.
        executable = root/'kart.exe'; shutil.copy2(sys.executable, executable)
        process_env = dict(os.environ, PYTHONHOME=sys.base_prefix,
                           PATH=str(Path(sys.executable).parent)+os.pathsep+os.environ.get('PATH',''))
        proc = subprocess.Popen([str(executable), '-c', 'import time; time.sleep(20)'], env=process_env)
        try:
            deadline = time.monotonic()+5
            while time.monotonic()<deadline and not installer.profile_tools.game_running():
                assert proc.poll() is None
                time.sleep(.1)
            assert installer.profile_tools.game_running()
            blocked = subprocess.run(base, capture_output=True)
            assert blocked.returncode != 0 and b'Zamknij KRP' in blocked.stderr
        finally:
            proc.terminate(); proc.wait(timeout=5)
        summary = json.loads(integration.read_text(encoding='utf-8'))
        summary.update(native_windows_install_tested=True, built_from_own_game_archives=False,
                       synthetic_format_fixtures=True, actual_krp_gameplay=False,
                       registry_steam_library_onedrive=True, unicode_cli_paths=True,
                       custom_mods_folder=True, real_process_guard=True, dry_run_unchanged=True,
                       rollback_on_locked_dll=True,
                       python=sys.version.split()[0])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
