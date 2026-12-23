#!/usr/bin/env python3
"""INTERNATIONAL FISTICUFFS! build.  Needs Python 3 with Pillow and numpy.

  py build.py            build/sd/FISTICUF.VZ and build/sd/FISTDATA.DAT
  py build.py --media    also remake the voices, the themes and the title film
                         (about a minute; needed after changing tools/voice.py, speaker.py or film*.py.
                         A first build does it by itself.  The voices need Windows)
  py build.py --code     only the program changed: skip the art
  py build.py --release  build, copy into release/ and make the SD card zip
"""
import os, re, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = '1.4'
SD = os.path.join(HERE, 'build', 'sd')


def run(args, cwd=HERE, out=None):
    r = subprocess.run([sys.executable] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if out:
        open(os.path.join(HERE, 'build', out), 'w').write(r.stdout)
    if r.returncode:
        sys.exit('FAILED: %s\n%s' % (' '.join(args), r.stdout[-6000:]))
    return r.stdout


def main():
    os.makedirs(SD, exist_ok=True)
    os.makedirs(os.path.join(HERE, 'src', 'gen'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'build', 'media'), exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(['tools/art.py', 'src/gen'], 'art.txt'), (['tools/mktables.py', 'src/gen'], None),
            (['tools/pack.py', 'src/gen', 'build/parts'], 'pack.txt')]
    if '--code' not in sys.argv:               # (--code: only the program changed)
        with ThreadPoolExecutor() as ex:       # they do not depend on each other
            outs = list(ex.map(lambda j: run(j[0], out=j[1]), jobs))
        print(outs[2], end='')
    sys.path.insert(0, os.path.join(HERE, 'tools'))
    import datafile
    missing = [f for f in ('film.bin', 'voices.txt', 'VPLAY.BIN') if not os.path.exists(os.path.join(HERE, 'build', 'media', f))]
    if missing or '--media' in sys.argv:       # (about a minute)
        for t in ('voice.py', 'film.py'):
            print(run(['tools/' + t]), end='')
    datafile.write_dir()                       # where everything will sit: src/gen/dir.asm
    run(['../tools/z80asm.py', 'main.asm', '../build/main.bin', '../build/FISTICUF.sym'], cwd=os.path.join(HERE, 'src'), out='asm.txt')
    datafile.write_data(os.path.join(SD, 'FISTDATA.DAT'))
    run(['../tools/z80asm.py', 'stub.asm', '../build/stub.bin', '../build/stub.sym'], cwd=os.path.join(HERE, 'src'))
    print(run(['tools/mkvz.py', 'build/stub.bin', 'build/sd/FISTICUF.VZ', '7B00', 'FISTICUF']), end='')
    assert os.path.getsize(os.path.join(SD, 'FISTICUF.VZ')) <= 512
    room()
    if '--release' in sys.argv:
        release()


def room():
    sym = {p[1]: int(p[0], 16) for p in (l.split() for l in open(os.path.join(HERE, 'build', 'FISTICUF.sym'))) if len(p) > 1}
    print('room left: always-visible %d, variables %d, front overlay %d, fight overlay %d' %
          (0xAE00 - sym['L_END'], 0xB000 - sym['VARSEND'], 0x10000 - sym['OV0_END'], 0x10000 - sym['OV1_END']))


def release():
    rel = os.path.join(HERE, 'release')
    os.makedirs(rel, exist_ok=True)
    files = ['FISTICUF.VZ', 'FISTDATA.DAT', 'MOVES.txt']
    for f in files:
        shutil.copyfile(os.path.join(HERE, 'build', 'parts', f) if f == 'MOVES.txt' else os.path.join(SD, f), os.path.join(rel, f))
    z = os.path.join(rel, 'FISTICUFFS-sd.zip')
    # every entry carries the MS-DOS archive flag: VZDOS 2.32 finds only files whose attribute byte is $20
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in files:
            zi = zipfile.ZipInfo.from_file(os.path.join(rel, f), 'FISTICUF/' + f)
            zi.create_system = 0
            zi.external_attr = 0x20
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, open(os.path.join(rel, f), 'rb').read())
    print('release/ updated; SD card zip: release/FISTICUFFS-sd.zip (%.1f MB)' % (os.path.getsize(z) / 1e6))


if __name__ == '__main__':
    main()
