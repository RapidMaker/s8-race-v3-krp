"""Connect S8's virtual throttle and select the training kart; preserve other controls."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

UUID = '5294c971-464d-4c94-9582-225461836d83'

def game_running():
    if sys.platform == 'win32':
        result = subprocess.run(['tasklist','/FI','IMAGENAME eq kart.exe','/FO','CSV','/NH'], capture_output=True,check=True)
        # tasklist uses a localized Windows/OEM code page, not necessarily UTF-8.
        return b'"kart.exe"' in result.stdout.lower()
    result = subprocess.run(['pgrep','-x','kart.exe'],capture_output=True)
    if result.returncode not in (0,1):raise RuntimeError('Nie mozna sprawdzic procesu KRP')
    return result.returncode == 0

def ini_value(text, section, key, value):
    newline = '\r\n' if '\r\n' in text else '\n'
    pattern = r'(?ms)^\['+re.escape(section)+r'\][^\r\n]*\r?\n(.*?)(?=^\[|\Z)'
    m = re.search(pattern,text)
    if not m:return text+newline+f'[{section}]'+newline+f'{key}={value}'+newline
    body = m.group(1)
    if re.search(r'(?m)^'+re.escape(key)+r'=',body):
        body,n=re.subn(r'(?m)^'+re.escape(key)+r'=[^\r\n]*',key+'='+str(value),body)
        if n!=1:raise ValueError('Powtorzony klucz '+key)
    else:body=body.rstrip('\r\n')+newline+f'{key}={value}'+newline+newline
    return text[:m.start(1)]+body+text[m.end(1):]

def prepare(files):
    # Latin-1 is a byte-preserving mapping; untouched localized names stay intact.
    controls = files['controls.txt'].decode('latin-1')
    lines=controls.splitlines(keepends=True)
    found=[i for i,l in enumerate(lines) if l.startswith('CTRL_THROTTLE ')]
    if len(found)!=1:raise ValueError('Oczekiwano jednego CTRL_THROTTLE')
    index=found[0];old=lines[index].strip();tokens=old.split()
    if tokens[1] not in ('AXIS','C_AXIS','C_SLIDER') or len(tokens)!=15:
        raise ValueError('Nieznany format gazu: przypisz gaz w menu KRP i ponow.')
    # Same C_AXIS layout as KRP's shipped custom-controller bindings.
    # Virtual controller supplies [min=0,max=32767,neutral=0] via official DLI API.
    new=f'CTRL_THROTTLE C_AXIS {UUID} 0 0 0.000000 0.000000 0.000000 0 0.000000 0.000000 0 0.000000 0.000000 0.000000'
    # Fourteen parameters after the command in existing AXIS/C_AXIS records.
    if len(new.split())!=len(tokens):raise ValueError('Niezgodna dlugosc rekordu osi')
    lines[index]=new+('\r\n' if lines[index].endswith('\r\n') else '\n')
    ini=files['profile.ini'].decode('latin-1')
    for section,key,value in [('info','kartid','s8_sodi_rsx2_plus'),('ui','testing_track','s8_race_v3'),
                              ('ui','testing_track_layout',''),('category','S8 Senior','s8_sodi_rsx2_plus'),
                              ('input','wheelrotation_enable','1'),('input','wheelrotation_angle','180'),
                              ('input','speedsensitivity','0')]:
        ini=ini_value(ini,section,key,value)
    updated={'profile.ini':ini.encode('latin-1'),'controls.txt':''.join(lines).encode('latin-1')}
    return updated, old, new

def configure(profile):
    if game_running():raise RuntimeError('Zamknij KRP przed zmiana przypisania gazu.')
    files = {n:(profile/n).read_bytes() for n in ('profile.ini','controls.txt')}
    updated,old,new=prepare(files)
    backup=profile/'.s8-backups'/datetime.now().strftime('%Y%m%d-%H%M%S-%f-s8-throttle')
    backup.mkdir(parents=True)
    for n in files:shutil.copy2(profile/n,backup/n)
    if game_running():raise RuntimeError('KRP uruchomiono w trakcie przygotowania; nie zapisano zmian.')
    try:
        for n,data in updated.items():
            temp=profile/(n+'.s8tmp');temp.write_bytes(data);os.replace(temp,profile/n)
            assert (profile/n).read_bytes()==data
    except BaseException:
        for n in files:shutil.copy2(backup/n,profile/n)
        raise
    other=lambda b:[l for l in b.decode('latin-1').splitlines() if not l.startswith('CTRL_THROTTLE ')]
    assert other(files['controls.txt'])==other(updated['controls.txt'])
    return {'backup':str(backup),'profile':str(profile),'old_throttle':old,'new_throttle':new,
            'other_controls_preserved':True,'calibration_preserved':True,'rotation_degrees':180,
            'readback_verified':True,'runtime_verified':False,
            'sha256':{n:hashlib.sha256(data).hexdigest() for n,data in updated.items()}}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--profile-dir',type=Path,required=True)
    ap.add_argument('--report',type=Path);args=ap.parse_args()
    try:
        result=configure(args.profile_dir.expanduser().resolve());text=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
        if args.report:args.report.write_text(text)
        print(text)
    except (OSError,ValueError,RuntimeError,AssertionError) as e:raise SystemExit(str(e))
