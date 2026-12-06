"""Integration on temporary directories only; never installs into the supplied game."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.dont_write_bytecode = True
import install_s8 as installer


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game-dir', type=Path, required=True)
    ap.add_argument('--profile-dir', type=Path, required=True)
    ap.add_argument('--report', type=Path, required=True)
    args = ap.parse_args()
    installer.verify_package()
    with tempfile.TemporaryDirectory(prefix='s8-installer-test-') as tmp:
        root = Path(tmp)
        profile = root/'documents/profiles/test'
        profile.mkdir(parents=True)
        for n in ('profile.ini', 'controls.txt', 'calib.txt'):
            (profile/n).write_bytes((args.profile_dir/n).read_bytes())
        before = {n: (profile/n).read_bytes() for n in ('profile.ini', 'controls.txt', 'calib.txt')}
        work = root/'work'
        reports, originals = installer.prepare(args.game_dir, profile, work, 82.0)
        game, mods = root/'game', root/'documents/mods'
        jobs = installer.jobs_for(work, game, profile, mods)
        receipt = installer.transaction(jobs, {profile/n: b for n,b in originals.items()})
        assert all(installer.contents(dst) == installer.contents(src) for src,dst in jobs)
        assert (profile/'calib.txt').read_bytes() == before['calib.txt']
        without_gas = lambda b: [l for l in b.splitlines() if not l.startswith(b'CTRL_THROTTLE ')]
        assert without_gas((profile/'controls.txt').read_bytes()) == without_gas(before['controls.txt'])
        assert all((profile/n).read_bytes() == (work/'profile'/n).read_bytes() for n in originals)
        installer.transaction(jobs)
        assert all(installer.contents(dst) == installer.contents(src) for src,dst in jobs)
        # Arbitrary non-UTF8 nickname and Windows CRLF are preserved byte-for-byte.
        localized = dict(before)
        localized['profile.ini'] = b'; name=\xff\xfe\r\n'+localized['profile.ini']
        prepared, _, _ = installer.profile_tools.prepare(localized)
        assert prepared['profile.ini'].startswith(b'; name=\xff\xfe\r\n')
        prepared2, _, _ = installer.profile_tools.prepare(prepared)
        assert prepared == prepared2
        # A controlled rename failure after replacing an old target and creating another.
        failure = root/'failure'
        failure.mkdir()
        sources = []
        for i in range(3):
            src = failure/f'source{i}'
            src.write_bytes(b'new')
            sources.append((src, failure/f'target{i}'))
        sources[0][1].write_bytes(b'old')
        rename = Path.rename
        def fail_third(self, destination):
            if self.parent.name.startswith('.s8-stage-') and Path(destination) == sources[2][1]:
                raise OSError('injected rename failure')
            return rename(self, destination)
        try:
            with patch.object(Path, 'rename', fail_third):
                installer.transaction(sources)
            raise AssertionError('Expected injected failure')
        except OSError as exc:
            assert str(exc) == 'injected rename failure'
        assert sources[0][1].read_bytes() == b'old'
        assert not sources[1][1].exists() and not sources[2][1].exists()
        assert not list(failure.glob('.s8-stage-*'))
        with patch.object(installer.profile_tools, 'game_running', return_value=True):
            try:
                installer.require_closed()
                raise AssertionError('Running game must be refused')
            except RuntimeError:
                pass
        summary = {'passed': True, 'environment': sys.platform, 'temporary_install_only': True,
                   'built_from_own_game_archives': True, 'both_engine_curves_match_plugins': True,
                   'installed_files_verified': sum(len(r['checksums']) for r in receipt),
                   'repeat_install_verified': True, 'rollback_verified': True,
                   'other_controls_and_calibration_preserved': True,
                   'non_utf8_profile_preserved': True, 'running_game_refused': True,
                   'total_mass_kg': [r['minimum_total_mass_kg'] for r in reports],
                   'native_windows_install_tested': False}
    args.report.write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
