"""Synthetic format fixtures, NOT playable game assets or a redistribution of KRP."""
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def create(game, profile):
    game.mkdir(parents=True, exist_ok=True)
    profile.mkdir(parents=True, exist_ok=True)
    header = (ROOT/'sodi/boost/curves.h').read_text(encoding='utf-8')
    lift = re.search(r's8_lift\[.*?=\{(.*?)\};', header, re.S)[1]
    points = re.findall(r'\{([\d.-]+)f, ([\d.-]+)f\}', lift)
    brake = 'brake\n{\n'+''.join(f'point{i} = {x}, {y}\n' for i,(x,y) in enumerate(points))+'}\n'
    families = {
        'karts.pkz': {'karts/r_ekart/'+k: v for k,v in {
            'r_ekart.cfg': 'ID = r_ekart\nminimummass = 204.0\nengine\n{\nid = r_edrive\n}\n',
            'r_ekart.ini': '[INFO]\nname=Test fixture\n[data]\n[ui]\n[race]\n',
            'gfx.cfg': 'engine = r_edrive\nrpmmax = 5000\n',
            'sfx.cfg': 'engine = r_edrive\n', 'hud.cfg': 'max = 5000\n',
        }.items()},
        'engines.pkz': {'engines/r_edrive/'+k: v for k,v in {
            'r_edrive.cfg': ('id = r_edrive\ncurves = r_edrive.engn\nelectric = 1\n'
                'Limiter0 = 5000\nMaxRPM = 5000\nshiftRPM = 5000\n'
                'FSprocket\n{\ngear0 = 18\n}\nRSprocket\n{\ngear0 = 64\n}\nRSprocketSetting = 0\n'),
            'r_edrive.engn': brake,
            'gfx.cfg': 'rpmmax = 5000\nfile = fixture.edf\n',
            'sfx.cfg': 'max_rpm = 5000\nfile = fixture.wav\n',
            'fixture.edf': 'NOT A GAME MODEL; FORMAT TEST ONLY',
            'fixture.wav': 'NOT AUDIO; FORMAT TEST ONLY',
        }.items()},
        'chassis.pkz': {'chassis/s_kf-c/s_kf-c.cfg': '; synthetic presence marker'},
        'tyres.pkz': {'tyres/fs250/fs250.cfg': '; synthetic presence marker'},
        'bodyworks.pkz': {'bodyworks/kits/sk_e/sk_e.cfg': '; synthetic presence marker'},
        'driver.pkz': {'driver/senior.cfg': '; synthetic presence marker'},
    }
    for archive, members in families.items():
        with zipfile.ZipFile(game/archive, 'w') as z:
            for name, text in members.items():
                z.writestr(name, text.replace('\n', '\r\n').encode('ascii'))
    guid = '11111111-2222-3333-4444-555555555555'
    (profile/'controls.txt').write_bytes((
        f'CTRL_THROTTLE AXIS {guid} 2 0 0.000000 0.000000 0.000000 0 0.000000 0.000000 0 0.000000 0.000000 0.000000\r\n'
        f'CTRL_STEER AXIS {guid} 0 0 preserved\r\n'
        f'CTRL_BRAKE AXIS {guid} 5 0 preserved\r\n').encode('ascii'))
    (profile/'profile.ini').write_bytes((
        '[info]\nname=Łukasz Żółć\nkartid=r_ekart\n[input]\nwheelrotation_enable=0\n'
        'wheelrotation_angle=900\nffb_strength=37\n[ui]\ntesting_track=essay\n'
        '[category]\nS8 Senior=s8_sodi_rsx2\n').replace('\n','\r\n').encode('cp1250'))
    (profile/'calib.txt').write_bytes(b'SYNTHETIC CALIBRATION MUST REMAIN UNCHANGED\r\n')
