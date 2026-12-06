"""Rebuild Win64 plugins from the checked-in curves with Clang/LLD (Linux host)."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'sodi/boost'


def main():
    imports = {
        'kernel32': ['GetTickCount64', 'GetModuleHandleA', 'LoadLibraryA', 'GetProcAddress',
                     'GetModuleFileNameW', 'GetPrivateProfileIntW', 'GetPrivateProfileStringW',
                     'GetCurrentProcessId', 'AcquireSRWLockExclusive', 'ReleaseSRWLockExclusive',
                     'WriteFile', 'CreateFileW', 'CloseHandle'],
        'user32': ['GetAsyncKeyState', 'GetForegroundWindow', 'GetWindowThreadProcessId'],
    }
    with tempfile.TemporaryDirectory(prefix='s8-clang-') as tmp:
        out = Path(tmp)
        for dll, names in imports.items():
            definition = out/(dll+'.def')
            definition.write_text('LIBRARY '+dll+'.dll\nEXPORTS\n'+'\n'.join(names)+'\n')
            subprocess.run(['llvm-dlltool', '-m', 'i386:x86-64', '-d', str(definition),
                            '-l', str(out/(dll+'.lib'))], check=True)
        for name in ('core', 'output', 'input', 'wheel'):
            subprocess.run(['clang', '--target=x86_64-pc-windows-msvc', '-O2', '-Wall', '-Wextra',
                            '-Werror', '-Wno-unused-function', '-ffreestanding', '-fno-builtin',
                            '-fno-stack-protector', '-c', str(SRC/(name+'.c')),
                            '-o', str(out/(name+'.obj'))], check=True)
        for extension, objects in [('dlo', ('output', 'core')), ('dli', ('input', 'wheel'))]:
            subprocess.run(['lld-link', '/nodefaultlib', '/dll', '/entry:DllMain',
                            str(out/'kernel32.lib'), str(out/'user32.lib'),
                            *(str(out/(n+'.obj')) for n in objects),
                            '/out:'+str(out/('s8_boost64.'+extension))], check=True)
            (SRC/'bin'/('s8_boost64.'+extension)).write_bytes((out/('s8_boost64.'+extension)).read_bytes())
    manifest = json.loads((SRC/'plugin-manifest.json').read_text())
    for extension in ('dlo', 'dli'):
        name = 'bin/s8_boost64.'+extension
        manifest['files'][name] = hashlib.sha256((SRC/name).read_bytes()).hexdigest()
    (SRC/'plugin-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print('Rebuilt Win64 DLO/DLI; power curves and timer unchanged.')


if __name__ == '__main__':
    main()
