#!/usr/bin/env python3
"""Build a separate KRP training kart from the user's installed, licensed assets.

No game assets are shipped in the portable package. ENGN coordinates are RPS/Nm.
See research/FORMAT.md for primary-tool evidence and the approximation boundary.
"""
import bisect
import configparser
import csv
import hashlib
import json
import math
import re
import shutil
import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]


def interpolate(points, x, cubic=True):
    """EngnEd's Hermite interpolant (neighbor secants, endpoint one-sided).

    The linear alternative is also checked; neither substitutes for a game dyno.
    """
    if x <= points[0][0]:
        return points[0][1]
    if x >= points[-1][0]:
        return points[-1][1]
    j = bisect.bisect_left([p[0] for p in points], x)
    i = j - 1
    x0, y0 = points[i]
    x1, y1 = points[j]
    t = (x - x0) / (x1 - x0)
    if not cubic:
        return y0 + t * (y1 - y0)
    left = max(0, i - 1)
    right = min(len(points) - 1, j + 1)
    m0 = (y1 - points[left][1]) / (x1 - points[left][0])
    m1 = (points[right][1] - y0) / (points[right][0] - x0)
    h = x1 - x0
    return ((2*t**3 - 3*t*t + 1)*y0 + (t**3 - 2*t*t + t)*h*m0
            + (-2*t**3 + 3*t*t)*y1 + (t**3 - t*t)*h*m1)


def peak(points, max_rps, cubic=True):
    return max((2*math.pi*x*interpolate(points, x, cubic), x*60)
               for x in (max_rps*i/12000 for i in range(12001)))


def curves(parameters):
    p = parameters
    ratio = p['rear_sprocket'] / p['front_sprocket']
    rpm_limit = round(p['speed_reference_kmh']/3.6 * ratio
                      / (2*math.pi*p['rear_tyre_radius_m']) * 60)
    # Dense sampling avoids an exaggerated peak from spline overshoot at the knee.
    knee = p['power_w'] / (2*math.pi*p['torque_ceiling_nm'])
    xmax = max(170.0, rpm_limit/60 + 10)
    xs = sorted(set([0.0, knee*0.98, knee, knee*1.02, rpm_limit/60]
                    + [i*0.5 for i in range(1, math.ceil(xmax*2)+1)]))
    raw = [(f32(x), f32(min(p['torque_ceiling_nm'],
                            p['power_w']/(2*math.pi*x)) if x else p['torque_ceiling_nm']))
           for x in xs]
    # Cap the entire interpolated envelope, not just the control points.
    max_power = max(peak(raw, rpm_limit/60, cubic)[0] for cubic in (False, True))
    scale = p['power_w'] / max_power
    pts = [(x, f32(y*scale)) for x, y in raw]
    return rpm_limit, pts, scale


def replace_value(text, key, value, count=1):
    out, n = re.subn(r'(?mi)^(\s*' + re.escape(key) + r'\s*=\s*)[^\r\n;]+',
                     lambda m: m[1]+str(value), text, count=count)
    if n != count:
        raise ValueError(f'Nie znaleziono oczekiwanego pola {key}: {n}/{count}')
    return out


def extract_family(game, archive, prefix, target):
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(game / archive) as z:
        members = [x for x in z.infolist() if x.filename.startswith(prefix) and not x.is_dir()]
        if not members:
            raise ValueError(f'Brak bazy {prefix} w {archive}')
        for item in members:
            relative = Path(item.filename[len(prefix):])
            if relative.is_absolute() or '..' in relative.parts:
                raise ValueError('Nieprawidlowa sciezka zasobu')
            out = target / relative
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(z.read(item))


def read_curve(text, section):
    s = re.search(r'\b'+section+r'\s*\{([^}]+)\}', text, re.S)[1]
    return [(float(a), float(b)) for a, b in re.findall(
        r'point\d+\s*=\s*([\d.eE+-]+),\s*([\d.eE+-]+)', s)]


def build(game, out, parameters=None):
    game, out = Path(game), Path(out)
    p = parameters or json.loads((ROOT/'parameters.json').read_text())
    if p['driver_mass_kg'] < 75:
        raise ValueError('Baza senior KRP ma 75 kg; lzejszy kierowca wymaga osobnego modelu kierowcy.')
    if p['boost_enabled']:
        raise ValueError('Czasowy boost RSX+ nie jest zaimplementowany.')
    if not (0 < p['power_w'] <= 20000 and 0 < p['torque_ceiling_nm'] <= 60
            and p['kart_mass_kg'] >= 129 and 10 <= p['speed_reference_kmh'] <= 100):
        raise ValueError('Parametry poza sprawdzonym zakresem generatora.')
    kid, eid = p['kart_id'], p['engine_id']
    for ident in (kid, eid):
        if not re.fullmatch(r's8_[a-z0-9_]+', ident):
            raise ValueError('Identyfikator musi miec osobna przestrzen s8_.')
    kart = out/'karts'/kid
    engine = out/'engines'/eid
    extract_family(game, 'karts.pkz', 'karts/r_ekart/', kart)
    extract_family(game, 'engines.pkz', 'engines/r_edrive/', engine)
    rpm, points, scale = curves(p)
    # KRP includes the 75 kg driver in minimummass, and adds ballast automatically.
    # Official PiBoSo release notes establish this behavior.
    total_mass = p['kart_mass_kg'] + p['driver_mass_kg']
    cfg = (kart/'r_ekart.cfg').read_text()
    cfg = replace_value(cfg, 'ID', kid)
    cfg = replace_value(cfg, 'minimummass', total_mass)
    cfg = cfg.replace('id = r_edrive', f'id = {eid}')
    (kart/f'{kid}.cfg').write_text(cfg)
    (kart/'r_ekart.cfg').unlink()
    info = configparser.ConfigParser(interpolation=None)
    info.optionxform = str
    info.read(kart/'r_ekart.ini')
    power_km = p['power_w']/735.49875
    info['INFO'].update(name=p['name'], short_name='S8 RSX2', engine=f'Electric {power_km:g} KM',
                        rpm_limiter=str(rpm), max_power=f'{power_km:g}', weight=f'{total_mass:g}',
                        author='S8 training profile; base assets PiBoSo')
    info['data']['cat'] = 'S8 Senior'
    info['ui']['manufacturer'] = 'SODI'
    info['race']['rolling_start'] = '1'
    with (kart/f'{kid}.ini').open('w') as f:
        info.write(f, space_around_delimiters=True)
    (kart/'r_ekart.ini').unlink()
    for name in ['gfx.cfg', 'sfx.cfg']:
        s = (kart/name).read_text().replace('engine = r_edrive', f'engine = {eid}')
        if name == 'gfx.cfg':
            s = replace_value(s, 'rpmmax', rpm)
        (kart/name).write_text(s)
    (kart/'hud.cfg').write_text(replace_value((kart/'hud.cfg').read_text(), 'max', rpm))
    ecfg = (engine/'r_edrive.cfg').read_text()
    ecfg = replace_value(ecfg, 'id', eid)
    ecfg = replace_value(ecfg, 'curves', eid+'.engn')
    for key in ['Limiter0', 'MaxRPM', 'shiftRPM']:
        ecfg = replace_value(ecfg, key, rpm)
    ecfg = re.sub(r'(FSprocket\s*\{).*?(\})',
                  lambda m: m[1]+f'\n\t\tgear0 = {p["front_sprocket"]}\n\t'+m[2], ecfg, flags=re.S)
    ecfg = re.sub(r'(RSprocket\s*\{).*?(\})',
                  lambda m: m[1]+f'\n\t\tgear0 = {p["rear_sprocket"]}\n\t'+m[2], ecfg, flags=re.S)
    ecfg = replace_value(ecfg, 'RSprocketSetting', 0)
    (engine/f'{eid}.cfg').write_text(ecfg)
    (engine/'r_edrive.cfg').unlink()
    original_curve = (engine/'r_edrive.engn').read_text()
    brake = read_curve(original_curve, 'brake')
    engn = f'id = {eid}\n'
    for label, pts in [('torque', points), ('brake', brake)]:
        engn += f'{label}\n{{\n\tnumpoints = {len(pts)}\n'
        engn += ''.join(f'\tpoint{i} = {x:.9f}, {y:.9f}\n' for i, (x, y) in enumerate(pts))
        engn += '}\n'
    (engine/f'{eid}.engn').write_text(engn, encoding='utf-8', newline='\n')
    (engine/'r_edrive.engn').unlink()
    (engine/'gfx.cfg').write_text(replace_value((engine/'gfx.cfg').read_text(), 'rpmmax', rpm))
    (engine/'sfx.cfg').write_text(replace_value((engine/'sfx.cfg').read_text(), 'max_rpm', rpm))
    result = validate(game, out, p)
    result['torque_normalization'] = scale
    result['source_archives_sha256'] = {name: sha(game/name) for name in ['karts.pkz', 'engines.pkz']}
    return result


def validate(game, out, p):
    out = Path(out)
    kid, eid = p['kart_id'], p['engine_id']
    kart, engine = out/'karts'/kid, out/'engines'/eid
    engine_text = (engine/f'{eid}.cfg').read_text()
    curve_text = (engine/f'{eid}.engn').read_text()
    pts = read_curve(curve_text, 'torque')
    assert all(pts[i][0] < pts[i+1][0] for i in range(len(pts)-1))
    assert all(math.isfinite(x) and math.isfinite(y) and y >= 0 for x, y in pts)
    rpm = float(re.search(r'Limiter0\s*=\s*([\d.]+)', engine_text)[1])
    peaks = {name: peak(pts, rpm/60, cubic) for name, cubic in [('linear', False), ('hermite', True)]}
    for power, _ in peaks.values():
        assert p['power_w']*0.999 <= power <= p['power_w']+0.1, (power, p['power_w'])
    assert abs(rpm/60*2*math.pi*p['rear_tyre_radius_m']/(p['rear_sprocket']/p['front_sprocket'])*3.6
               -p['speed_reference_kmh']) < 0.02
    assert re.search(r'electric\s*=\s*1', engine_text)
    assert re.search(r'minimummass\s*=\s*'+str(p['kart_mass_kg']+p['driver_mass_kg']),
                     (kart/f'{kid}.cfg').read_text())
    # Referenced global parts must exist in the user's game, not be imagined IDs.
    for archive, member in [('chassis.pkz', 'chassis/s_kf-c/s_kf-c.cfg'),
                            ('tyres.pkz', 'tyres/fs250/fs250.cfg'),
                            ('bodyworks.pkz', 'bodyworks/kits/sk_e/sk_e.cfg'),
                            ('driver.pkz', 'driver/senior.cfg')]:
        with zipfile.ZipFile(Path(game)/archive) as z:
            assert member in z.namelist(), member
    for file in list(kart.glob('*.cfg')) + list(engine.glob('*.cfg')):
        text = re.sub(r';[^\n]*', '', file.read_text())
        assert text.count('{') == text.count('}'), file
    # Visual/sound family copied whole. Check explicit local file references too.
    for file in [engine/'gfx.cfg', engine/'sfx.cfg']:
        for ref in re.findall(r'(?m)^\s*(?:file|scl)\s*=\s*(\S+)', file.read_text()):
            assert (engine/ref).is_file(), (file, ref)
    files = {str(f.relative_to(out)): sha(f) for folder in (kart, engine)
             for f in sorted(folder.rglob('*')) if f.is_file()}
    return {
        'status': 'static_and_numerical_checks_passed',
        'in_game_loaded': False, 'in_game_driven': False,
        'power_w_target': p['power_w'], 'peak_power_by_interpolation': peaks,
        'units': {'engn_x': 'revolutions_per_second', 'engn_y': 'N m'},
        'rpm_limiter': rpm, 'torque_ceiling_nm_actual': max(y for _, y in pts),
        'nominal_speed_at_limiter_kmh': rpm/60*2*math.pi*p['rear_tyre_radius_m']/(p['rear_sprocket']/p['front_sprocket'])*3.6,
        'kart_mass_kg_target': p['kart_mass_kg'], 'driver_mass_kg_equivalent': p['driver_mass_kg'],
        'minimum_total_mass_kg': p['kart_mass_kg']+p['driver_mass_kg'],
        'base_components_mass_kg': {'chassis': 38.5, 'motor': 28, 'battery': 36, 'wheels': 12.5, 'bodywork': 14, 'driver': 75},
        'ballast_kg_expected': p['kart_mass_kg']+p['driver_mass_kg']-204,
        'geometry_and_visuals': 'stock Rx eKart proxy, not an RSX2 CAD replica',
        'boost': 'not_implemented', 'checksums': files,
    }


def export_curve_csv(mods, target, p):
    engine = Path(mods)/'engines'/p['engine_id']
    text = (engine/f'{p["engine_id"]}.engn').read_text()
    pts, brake = read_curve(text, 'torque'), read_curve(text, 'brake')
    with Path(target).open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rpm', 'rps', 'torque_nm', 'shaft_power_w', 'lift_torque_nm', 'nominal_speed_kmh'])
        limit = float(re.search(r'Limiter0\s*=\s*([\d.]+)', (engine/f'{p["engine_id"]}.cfg').read_text())[1])
        for i in range(501):
            rpm = limit*i/500
            n = rpm/60
            torque = interpolate(pts, n)
            w.writerow([rpm, n, torque, 2*math.pi*n*torque, interpolate(brake,n),
                        n*2*math.pi*p['rear_tyre_radius_m']/(p['rear_sprocket']/p['front_sprocket'])*3.6])
