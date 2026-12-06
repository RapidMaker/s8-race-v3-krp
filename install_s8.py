#!/usr/bin/env python3
"""Install the S8 track, SODI training kart and MOZA boost from your own KRP assets."""
import argparse
import configparser
from datetime import datetime
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load('s8_builder', ROOT/'sodi/source/build.py')
profile_tools = load('s8_profile', ROOT/'sodi/boost/configure_profile.py')


def digest(path):
    with Path(path).open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
        return h.hexdigest()


def contents(path):
    if path.is_file():
        return {'.': digest(path)}
    return {f.relative_to(path).as_posix(): digest(f)
            for f in sorted(path.rglob('*')) if f.is_file()}


def verify_package():
    manifest = json.loads((ROOT/'SHA256.json').read_text(encoding='utf-8'))
    for relative, expected in manifest.items():
        path = (ROOT/relative).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError('Niezgodna suma pliku paczki: '+relative)
    return len(manifest)


def steam_libraries():
    roots = [Path.home()/'.local/share/Steam', Path.home()/'.steam/steam',
             Path.home()/'.var/app/com.valvesoftware.Steam/.local/share/Steam']
    if sys.platform == 'win32':
        import winreg
        roots.append(Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)'))/'Steam')
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as key:
                roots.append(Path(winreg.QueryValueEx(key, 'SteamPath')[0]))
        except OSError:
            pass
    for root in list(roots):
        vdf = root/'steamapps/libraryfolders.vdf'
        if vdf.is_file():
            roots += [Path(p.replace('\\\\', '\\')) for p in
                      re.findall(r'"path"\s*"([^"]+)"', vdf.read_text(encoding='utf-8'))]
    return sorted(set(p.resolve() for p in roots if p.is_dir()))


def document_roots(libraries):
    docs = [Path.home()/'Documents', Path.home()/'Dokumenty']
    if sys.platform == 'win32':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as key:
                docs.append(Path(os.path.expandvars(winreg.QueryValueEx(key, 'Personal')[0])))
        except OSError:
            pass
    docs += [p/'steamapps/compatdata/415600/pfx/drive_c/users/steamuser/Documents' for p in libraries]
    return sorted(set((p/'PiBoSo/Kart Racing Pro').resolve() for p in docs
                      if (p/'PiBoSo/Kart Racing Pro').is_dir()))


def choose(explicit, candidates, flag):
    if explicit:
        return explicit.expanduser().resolve()
    if len(candidates) != 1:
        raise ValueError(f'Podaj {flag}. Wykryte foldery: '+', '.join(map(str, candidates)))
    return candidates[0]


def select_paths(args):
    libraries = steam_libraries()
    games = [p/'steamapps/common/Kart Racing Pro' for p in libraries
             if (p/'steamapps/common/Kart Racing Pro/karts.pkz').is_file()]
    game = choose(args.game_dir, games, '--game-dir')
    if args.profile_dir:
        profile = args.profile_dir.expanduser().resolve()
    else:
        profiles = [p for root in document_roots(libraries) for p in (root/'profiles').glob('*')
                    if (p/'controls.txt').is_file() and (p/'profile.ini').is_file()]
        profile = choose(None, profiles, '--profile-dir')
    if profile.parent.name.lower() != 'profiles':
        raise ValueError('--profile-dir musi wskazywac profil wewnatrz folderu profiles.')
    configured = configparser.ConfigParser(interpolation=None)
    core = game/'core.ini'
    if core.is_file():
        try:
            text = core.read_bytes().decode('utf-8-sig')
        except UnicodeDecodeError:
            text = core.read_bytes().decode('mbcs' if sys.platform == 'win32' else 'latin-1')
        configured.read_string(text)
    external = configured.get('mods', 'folder', fallback='').strip().strip('"')
    if args.mods_dir:
        mods = args.mods_dir.expanduser().resolve()
    elif external:
        if sys.platform != 'win32' and re.match(r'^[A-Za-z]:[\\/]', external):
            raise ValueError('core.ini uzywa sciezki Windows; pod Protonem podaj --mods-dir w formacie Linux.')
        mods = Path(os.path.expandvars(external)).expanduser()
        # Relative paths in KRP configuration are relative to the game directory.
        mods = (mods if mods.is_absolute() else game/mods).resolve()
    else:
        mods = profile.parent.parent/'mods'
    for name in ('karts.pkz', 'engines.pkz', 'chassis.pkz', 'tyres.pkz', 'bodyworks.pkz', 'driver.pkz'):
        if not (game/name).is_file():
            raise ValueError('Brak wymaganych zasobow wlasnej gry: '+str(game/name))
    for name in ('profile.ini', 'controls.txt'):
        if not (profile/name).is_file():
            raise ValueError('Uruchom KRP, utworz profil i skalibruj kierownice: brak '+name)
    return game, profile, mods


def prepare(game, profile, work, mass):
    if not math.isfinite(mass) or not 75 <= mass <= 200:
        raise ValueError('Ten model kierowcy obsluguje mase 75..200 kg. Nizsza wymaga innego modelu.')
    base = json.loads((ROOT/'sodi/parameters.json').read_text(encoding='utf-8'))
    settings = json.loads((ROOT/'sodi/boost/settings.json').read_text(encoding='utf-8'))
    manifest = json.loads((ROOT/'sodi/boost/plugin-manifest.json').read_text(encoding='utf-8'))
    base['driver_mass_kg'] = mass
    plus = dict(base)
    plus.update({k: settings[k] for k in ('kart_id', 'engine_id', 'name')})
    plus['power_w'] *= 1 + settings['gain']
    plus['torque_ceiling_nm'] *= 1 + settings['gain']
    reports = []
    for params, curve_key in ((base, 'base_curve_sha256'), (plus, 'boost_curve_sha256')):
        report = builder.build(game, work/'mods', params)
        curve = work/'mods/engines'/params['engine_id']/(params['engine_id']+'.engn')
        if digest(curve) != manifest[curve_key] or report['rpm_limiter'] != manifest['rpm_limiter']:
            raise ValueError('Krzywe gry nie odpowiadaja pluginowi. Niczego nie zainstalowano.')
        reports.append(report)
    files = {n: (profile/n).read_bytes() for n in ('profile.ini', 'controls.txt')}
    updated, _, _ = profile_tools.prepare(files)
    (work/'profile').mkdir()
    for name, data in updated.items():
        (work/'profile'/name).write_bytes(data)
    return reports, files


def jobs_for(work, game, profile, mods):
    jobs = [(ROOT/'track/s8_race_v3', mods/'tracks/s8_race_v3')]
    for family in ('karts', 'engines'):
        jobs += [(p, mods/family/p.name) for p in sorted((work/'mods'/family).iterdir())]
    boost = ROOT/'sodi/boost'
    jobs += [(boost/'bin'/name, game/'plugins'/name) for name in ('s8_boost64.dlo', 's8_boost64.dli')]
    jobs += [(boost/'assets/s8_boost', game/'plugins/s8_boost'),
             (boost/'s8_boost.ini', game/'plugins/s8_boost.ini')]
    jobs += [(work/'profile'/name, profile/name) for name in ('profile.ini', 'controls.txt')]
    return jobs


def remove(path):
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def transaction(jobs, unchanged=None, guard=None):
    """Stage and hash everything first; rollback every changed target on failure."""
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    staged, applied, receipts = [], [], []
    try:
        for source, target in jobs:
            if target.is_symlink():
                raise ValueError('Docelowy plik/folder jest symlinkiem: '+str(target))
            target.parent.mkdir(parents=True, exist_ok=True)
            temp_root = Path(tempfile.mkdtemp(prefix='.s8-stage-', dir=target.parent))
            temporary = temp_root/target.name
            backup = target.parent/'.s8-backups'/stamp/target.name
            expected = contents(source)
            staged.append((temporary, target, backup, temp_root, expected))
            if source.is_dir():
                shutil.copytree(source, temporary)
            else:
                shutil.copy2(source, temporary)
            if contents(temporary) != expected:
                raise ValueError('Niezgodna kopia robocza: '+str(target))
        if guard:
            guard()
        for path, data in (unchanged or {}).items():
            if path.read_bytes() != data:
                raise RuntimeError('Profil zmienil sie podczas przygotowania. Ponow instalacje.')
        for temporary, target, backup, _, expected in staged:
            had_old = target.exists()
            if had_old:
                backup.parent.mkdir(parents=True, exist_ok=True)
                target.rename(backup)
            applied.append((target, backup, had_old))
            temporary.rename(target)
            if contents(target) != expected:
                raise ValueError('Niezgodna instalacja: '+str(target))
            receipts.append({'target': str(target), 'backup': str(backup) if had_old else None,
                             'checksums': expected})
    except BaseException:
        for target, backup, had_old in reversed(applied):
            remove(target)
            if had_old:
                backup.rename(target)
        raise
    finally:
        for _, _, _, temp_root, _ in staged:
            remove(temp_root)
    return receipts


def require_closed():
    if profile_tools.game_running():
        raise RuntimeError('Zamknij KRP przed instalacja. Instalator sam nie zamyka gry.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('game-dir', 'profile-dir', 'mods-dir'):
        parser.add_argument('--'+name, type=Path)
    parser.add_argument('--driver-mass', type=float, default=82.0)
    parser.add_argument('--dry-run', action='store_true', help='Sprawdzenie i budowa bez zmiany gry/profilu')
    parser.add_argument('--launch', action='store_true')
    args = parser.parse_args()
    if args.dry_run and args.launch:
        parser.error('--dry-run nie laczy sie z --launch')
    count = verify_package()
    game, profile, mods = select_paths(args)
    if not args.dry_run:
        require_closed()
    with tempfile.TemporaryDirectory(prefix='s8-package-check-') as tmp:
        work = Path(tmp)
        reports, original = prepare(game, profile, work, args.driver_mass)
        jobs = jobs_for(work, game, profile, mods)
        result = {'package_files_verified': count, 'game': str(game), 'profile': str(profile),
                  'mods': str(mods), 'driver_mass_kg': args.driver_mass, 'dry_run': args.dry_run,
                  'track_revision': 'descent-smooth-r2', 'rotation_degrees_krp': 180,
                  'hardware_rotation_changed': False, 'runtime_verified': False,
                  'normal_power_km': 10, 'boost_power_km_assumed': 13, 'boost_seconds_per_lap': 5}
        if args.dry_run:
            print(json.dumps(result, indent=2, ensure_ascii=False))
            print('Budowa, krzywe i profil: OK. Gra i ustawienia pozostaly bez zmian.')
            return
        result['installed'] = transaction(jobs, {profile/n: b for n,b in original.items()}, require_closed)
        report_path = profile.parent.parent/'s8-installation.json'
        report_path.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        print('Zainstalowano S8 V3 + SODI RSX+ + boost A. Raport i sciezki kopii: '+str(report_path))
        print('Gaz przypisany przez regulator. Skręt/hamulec/FFB/kalibracja zachowane; KRP: 180 stopni.')
        print('Sprawdz takze 180 stopni w Boxflat/Pit House. Potrzebny test gazu/A u nowego uzytkownika.')
    if args.launch:
        if sys.platform == 'win32':
            os.startfile('steam://rungameid/415600')
        else:
            subprocess.Popen(['steam', '-applaunch', '415600'], start_new_session=True)


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    try:
        main()
    except (OSError, ValueError, RuntimeError, AssertionError) as exc:
        raise SystemExit('Blad: '+str(exc))
