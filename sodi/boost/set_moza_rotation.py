"""Set only MOZA rotation using the installed Boxflat protocol; preserve FFB.

Run with the game closed. The Boxflat serial worker is briefly paused to
avoid competing reads; the application window remains open. Always resume it.
"""
from pathlib import Path
import argparse, importlib, json, os, select, signal, subprocess, sys, time
import yaml

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--degrees', type=int, required=True)
    ap.add_argument('--report', type=Path, required=True)
    args = ap.parse_args()
    assert 90 <= args.degrees <= 2700 and args.degrees % 2 == 0
    assert subprocess.run(['pgrep','-x','kart.exe'],capture_output=True).returncode == 1, 'Close KRP first'
    root = Path(subprocess.check_output(['flatpak','info','--show-location','io.github.lawstorant.boxflat'],text=True).strip())/'files/share/boxflat'
    sys.path.insert(0,str(root))
    MozaCommand = importlib.import_module('boxflat.moza_command').MozaCommand
    protocol = yaml.safe_load((root/'data/serial.yml').read_text())
    # Boxflat's slider sends UI degrees / 2 to BOTH limit and max-angle.
    source = (root/'boxflat/panels/base.py').read_text()
    assert 'set_expression("/2")' in source and 'set_reverse_expression("*2")' in source
    paths = list(Path('/dev/serial/by-id').glob('usb-Gudsen_MOZA_R5_Base_*-if00'))
    assert len(paths) == 1, paths
    port = paths[0].resolve()
    workers = []
    for proc in Path('/proc').iterdir():
        if not proc.name.isdigit(): continue
        try:
            if b'/app/share/boxflat/entrypoint.py' not in (proc/'cmdline').read_bytes(): continue
            if any(os.readlink(f) == str(port) for f in (proc/'fd').iterdir()):
                # Do not change the state of a process already stopped by someone else.
                assert '\nState:\tT' not in (proc/'status').read_text()
                workers.append(int(proc.name))
        except (FileNotFoundError,PermissionError): pass
    assert len(workers) == 1, ('Expected one active Boxflat serial worker',workers)
    paused=[]; fd=None; buffer=bytearray(); before={}; changed=False
    def command(name,value,write=False):
        assert not write or name in ('limit','max-angle')
        cmd=MozaCommand();cmd.set_data_from_name(name,protocol['commands'],'base')
        cmd.device_id=protocol['device-ids']['base'];cmd.set_payload(value)
        packet=cmd.prepare_message(protocol['message-start'],int(write),protocol['magic-value'])
        assert os.write(fd,packet)==len(packet)
    def read(name):
        command(name,1)
        deadline=time.monotonic()+1.0
        while time.monotonic()<deadline:
            if select.select([fd],[],[],.05)[0]: buffer.extend(os.read(fd,4096))
            while len(buffer)>=2:
                if buffer[0]!=protocol['message-start']:
                    del buffer[0];continue
                length=buffer[1]+5
                if not 7<=length<=20:
                    del buffer[0];continue
                if len(buffer)<length:break
                frame=bytes(buffer[:length]);del buffer[:length]
                if (sum(frame[:-1])+protocol['magic-value'])%256!=frame[-1]:continue
                key,value=MozaCommand.value_from_response(frame[2:],'base',protocol['commands'],protocol['ids-to-names'])
                if key=='base-'+name:return value
        raise RuntimeError('No valid hardware readback for '+name)
    try:
        for pid in workers:os.kill(pid,signal.SIGSTOP);paused.append(pid)
        time.sleep(.05)
        fd=os.open(port,os.O_RDWR|os.O_NOCTTY|os.O_NONBLOCK)
        for name in ('limit','max-angle','ffb-strength','torque'):before[name]=read(name)
        assert before['limit']>0 and before['max-angle']>0
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps({'before_raw':before,'target_total_degrees':args.degrees,'complete':False},indent=2)+'\n')
        changed=True
        for name in ('limit','max-angle'):command(name,args.degrees//2,True)
        time.sleep(.05)
        after={name:read(name) for name in before}
        assert after['limit']==after['max-angle']==args.degrees//2,after
        assert all(after[k]==before[k] for k in ('ffb-strength','torque'))
        report={'before_raw':before,'after_raw':after,'before_total_degrees':2*before['limit'],
                'after_total_degrees':args.degrees,'ffb_strength_and_torque_unchanged':True,
                'only_written_settings':['base-limit','base-max-angle'],
                'hardware_readback_verified':True,'complete':True,
                'protocol_source':str(root/'data/serial.yml')}
        args.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
    except BaseException:
        if changed and fd is not None:
            for name in ('limit','max-angle'):command(name,before[name],True)
        raise
    finally:
        if fd is not None:os.close(fd)
        for pid in paused:
            try:os.kill(pid,signal.SIGCONT)
            except ProcessLookupError:pass

if __name__=='__main__':main()
