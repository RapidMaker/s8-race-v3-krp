"""Load shipped DLLs on Windows; exercise real callbacks, without KRP or hardware."""
import argparse
import csv
import ctypes as C
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def api_types():
    source = re.sub(r'/\*.*?\*/', '', (ROOT/'sodi/boost/krp_api.h').read_text(), flags=re.S)
    types = {'char': C.c_char, 'short': C.c_short, 'unsigned short': C.c_ushort,
             'int': C.c_int, 'float': C.c_float, 'unsigned long': C.c_uint32}
    result = {}
    for body, name in re.findall(r'typedef struct\s*\{(.*?)\}\s*(\w+);', source, re.S):
        fields = []
        for declaration in body.split(';'):
            if not declaration.strip():
                continue
            m = re.fullmatch(r'\s*(unsigned long|unsigned short|char|short|int|float)\s+(.+?)\s*', declaration, re.S)
            assert m, declaration
            for variable in m[2].split(','):
                field = re.fullmatch(r'\s*(\w+)((?:\[\d+\])*)\s*', variable)
                assert field, variable
                kind = types[m[1]]
                for size in reversed(re.findall(r'\[(\d+)\]', field[2])):
                    kind = kind*int(size)
                fields.append((field[1], kind))
        result[name] = type(name, (C.Structure,), {'_fields_': fields})
    return result


def main():
    if sys.platform != 'win32':
        raise SystemExit('This test must run under a Windows Python interpreter.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--work', type=Path, required=True)
    ap.add_argument('--report', type=Path, required=True)
    args = ap.parse_args()
    folder = args.work/'Łukasz Żółć 日本'/ 'Kart Racing Pro/plugins'
    folder.mkdir(parents=True)
    for name in ('s8_boost64.dlo', 's8_boost64.dli'):
        shutil.copy2(ROOT/'sodi/boost/bin'/name, folder/name)
    ini = folder/'s8_boost.ini'
    ini.write_bytes((ROOT/'sodi/boost/s8_boost.ini').read_bytes())
    out, inp = [C.WinDLL(str(folder/name)) for name in ('s8_boost64.dlo', 's8_boost64.dli')]
    types = api_types()
    def function(dll, name, args=(), result=None):
        fn = getattr(dll, name); fn.argtypes = list(args); fn.restype = result
        return fn
    ptr, integer, floating = C.c_void_p, C.c_int, C.c_float
    start = function(out, 'Startup', (C.c_char_p,), integer)
    event = function(out, 'EventInit', (ptr, integer))
    init = function(out, 'RunInit', (ptr, integer))
    run = function(out, 'RunStart'); stop = function(out, 'RunStop')
    tick = function(out, 'RunTelemetry', (ptr, integer, floating, floating))
    lap = function(out, 'RunLap', (ptr, integer))
    throttle = function(out, 'S8Throttle', (floating, integer, integer), floating)
    snapshot = function(out, 'S8Snapshot', (C.POINTER(floating), C.POINTER(integer), C.POINTER(integer)))
    def state():
        remaining, active, binding = floating(), integer(), integer()
        snapshot(C.byref(remaining), C.byref(active), C.byref(binding))
        return remaining.value, active.value, binding.value
    assert start(None) == 0
    assert (folder/'s8_boost_status.csv').is_file(), 'Unicode diagnostics path failed'
    input_start = function(inp, 'Startup', result=integer)
    config = function(inp, 'S8InputConfig', (C.POINTER(integer),)*3)
    for source, expected in [('dinput', 2), ('xinput', 1), ('keyboard', 0)]:
        ini.write_text(f'[input]\nsource={source}\nwheel_axis=2\nwheel_button=0\n', encoding='ascii')
        assert input_start() == 0
        mode, axis, button = integer(), integer(), integer()
        config(C.byref(mode), C.byref(axis), C.byref(button))
        assert (mode.value, axis.value, button.value) == (expected, 2, 0), 'Unicode INI read failed'
    info = types['SControllerInfo_t']()
    assert function(inp, 'Version', result=integer)() == 3
    assert function(inp, 'GetControllerInfo', (integer, ptr), integer)(0, C.byref(info)) == 0
    assert info.m_szUUID == b'5294c971-464d-4c94-9582-225461836d83'
    assert list(info.m_aaiAxisRange[0]) == [0, 32767, 0]
    e, d, l = [types[n]() for n in ('SPluginsKartEvent_t', 'SPluginsKartData_t', 'SPluginsKartLap_t')]
    e.m_szKartID = b's8_sodi_rsx2_plus'; d.m_iRPM = 2500
    event(C.byref(e), C.sizeof(e)); init(None, 0); run()
    tick(C.byref(d), C.sizeof(d), 0, 0)
    normal = throttle(1, 0, 1)
    assert .75 < normal < .9
    for i in range(1, 61):
        d.m_fInputThrottle = throttle(1, 0, 1)
        tick(C.byref(d), C.sizeof(d), i*.01, 0)
    assert state()[2] == 1
    for i in range(61, 121):
        throttle(1, 0, 1); d.m_fInputThrottle = 1
        tick(C.byref(d), C.sizeof(d), i*.01, 0)
    assert state()[2] == -1, 'Bypassed throttle was not detected'
    init(None, 0); run(); tick(C.byref(d), C.sizeof(d), 0, 0)
    for i in range(1, 201):
        assert throttle(1, 1, 1) == 1
        tick(C.byref(d), C.sizeof(d), i*.01, 0)
    assert abs(state()[0]-3) < .02
    stop(); run(); tick(C.byref(d), C.sizeof(d), 100, 0)
    assert abs(state()[0]-3) < .02, 'Pause changed budget'
    for lap_number in range(1, 6):
        l.m_iLapNum = lap_number; l.m_iInvalid = int(lap_number == 3)
        lap(C.byref(l), C.sizeof(l)); assert state()[0] == 5
        begin = 110+lap_number*10
        stop(); run(); tick(C.byref(d), C.sizeof(d), begin, 0)
        for i in range(1, 502):
            throttle(1, 1, 1)
            tick(C.byref(d), C.sizeof(d), begin+i*.01, 0)
        assert state()[0] == 0 and throttle(1, 1, 1) < .9
        lap(C.byref(l), C.sizeof(l)); assert state()[0] == 0
    assert throttle(1, 1, 0) == 0
    e.m_szKartID = b'r_ekart'; event(C.byref(e), C.sizeof(e)); run()
    assert throttle(1, 0, 1) == 1
    stop()
    with (folder/'s8_boost_status.csv').open() as f:
        assert len(next(csv.DictReader(f))) == 14
    function(inp, 'Shutdown')(); function(out, 'Shutdown')()
    report = {'passed': True, 'native_windows': True, 'python': sys.version.split()[0],
              'unicode_ini_and_csv': True, 'dinput_xinput_keyboard_configuration': True,
              'shipped_dlls_loaded': True, 'throttle_and_bypass_detection': True,
              'five_lap_resets_pause_depletion_duplicates': True,
              'physical_wheel_tested': False, 'krp_gameplay_tested': False}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
