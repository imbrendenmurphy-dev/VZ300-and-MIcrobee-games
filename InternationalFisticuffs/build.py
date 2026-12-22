#!/usr/bin/env python3
"""INTERNATIONAL FISTICUFFS! build (Windows, Mac or Linux).

Needs Python 3 and Pillow (pip install pillow).

  py build.py            build/FISTICUF.VZ and build/sd/FISTCUF0-9.DAT
  py build.py --check    build, then compare every file with release/
  py build.py --release  build, copy the result into release/ and zip it
"""
import os, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = '0.8'
DATS = ['FISTCUF%d.DAT' % i for i in range(10)]


def run(args, cwd=HERE, out=None):
    r = subprocess.run([sys.executable] + args, cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    if out:
        with open(os.path.join(HERE, 'build', out), 'w') as f:
            f.write(r.stdout)
    if r.returncode:
        sys.exit('FAILED: %s\n%s' % (' '.join(args), r.stdout))
    return r.stdout


def built(name):
    return os.path.join(HERE, 'build', name if name.endswith('.VZ') else os.path.join('sd', name))


def read(path):
    data = open(path, 'rb').read()
    return data.replace(b'\r\n', b'\n') if path.endswith('.txt') else data


def main():
    os.makedirs(os.path.join(HERE, 'build', 'sd'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'src', 'gen'), exist_ok=True)
    run(['tools/art.py', 'src/gen'], out='art.txt')
    run(['tools/mktables.py', 'src/gen'])
    print(run(['tools/pack.py', 'src/gen', 'build/sd'], out='pack.txt'), end='')
    run(['../tools/z80asm.py', 'main.asm', '../build/FISTICUF.bin', '../build/FISTICUF.sym'],
        cwd=os.path.join(HERE, 'src'), out='asm.txt')
    print(run(['tools/mkvz.py', 'build/FISTICUF.bin', 'build/FISTICUF.VZ', '8000', 'FISTICUF']), end='')
    files = ['FISTICUF.VZ'] + DATS + ['MOVES.txt']
    rel = os.path.join(HERE, 'release')
    if '--check' in sys.argv:
        bad = [f for f in files if read(built(f)) != read(os.path.join(rel, f))]
        if bad:
            sys.exit('DIFFERENT from release/: ' + ', '.join(bad))
        print('CHECK OK: all %d files match release/' % len(files))
    if '--release' in sys.argv:
        os.makedirs(rel, exist_ok=True)
        for f in files:
            shutil.copyfile(built(f), os.path.join(rel, f))
        z = os.path.join(HERE, 'build', 'InternationalFisticuffs-v%s.zip' % VERSION)
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
            for f in files:
                zf.write(os.path.join(rel, f), f)
        print('release/ updated; SD card zip: ' + os.path.relpath(z, HERE))


if __name__ == '__main__':
    main()
