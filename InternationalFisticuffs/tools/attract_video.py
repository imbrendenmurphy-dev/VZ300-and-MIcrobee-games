#!/usr/bin/env python3
"""video/FISTICUFFS-attract.mp4: the attract sequence from switching the machine on, untouched, 4:3 with the VZ's own borders.

  py tools/attract_video.py          record in ../VZonPC/vzemu.exe, then encode with Windows' own encoder (tools/video.cs)
  py tools/attract_video.py --keep   encode the recording already in build/video

The first demonstration fight depends on the exact moment the game is started: 270 fields gives Flick v Dusty.
Power-on, LOAD"FISTICUF", film, title, controls, a whole demonstration fight, the film again, the title again.
Needs VZonPC's own ROM and VZDOS.  The picture is 320 x 240 times 4; it runs at exactly 50 fields a second (a VZ: 50.2).
"""
import os, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tests'))
from run import *
D = 'build/video'; os.makedirs(D + '/sd', exist_ok=True); os.makedirs('video', exist_ok=True)


def record():
    for f in ('../VZonPC/roms/VZDOS.VZ', 'build/sd/FISTICUF.VZ', 'build/sd/FISTDATA.DAT'): shutil.copy(f, D + '/sd')
    a = ['wav %s/rec.wav' % D, 'video %s/rec.vid border' % D, 'frames 270'] + sum([['type %s' % c, 'frames 8'] for c in 'LOAD"FISTICUF"'], []) + ['frames 25', 'type \\r', 'frames 100']
    a += wait('film_all', 0xFF, 3000) + wait('demo_on', 1, 2500) + wait('demo_on', 0, 12000) + wait('film_all', 0xFF, 3000) + pk('end', SYM['film_all'])
    a += ['frames 560', 'videoend', 'wavend']
    rc, v, o = run('attract_video', a, ['joyif split', 'sd %s/sd' % D, 'rom auto', 'sym build/FISTICUF.sym', 'quiet'])
    if rc or v['end'] != [255]: sys.exit('the recording did not get to the second title\n' + o[-800:])


def encode():
    import zlib
    b = zlib.decompress(open(D + '/rec.vid', 'rb').read(), -15); p, n = 10, 0; w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little')
    while b[p] != 255:
        k = b[p]; p += {0: 1, 1: 1 + w * h, 2: 5}[k]; n += k != 2
    r = wave.open(D + '/rec.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float); x -= x.mean()
    m = n * 960; y = np.interp(np.arange(m) * len(x) / m, np.arange(len(x)), x); y *= 26000 / np.abs(y).max()
    o = wave.open(D + '/rec48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); o.close()
    Image.new('RGB', (w * 4, h * 4)).save(D + '/plate.png'); open(D + '/plan.txt', 'w').write('%s/rec.vid|0|%d|%s/plate.png|0|0\n' % (D, n, D))
    subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', r'-out:build\video\video.exe', '-r:System.Drawing.dll', r'tools\video.cs'], check=True)
    subprocess.run([r'build\video\video.exe', D + '/plan.txt', D + '/rec48.wav', 'video/FISTICUFFS-attract.mp4'], check=True)
    print('%d fields, %.1f s, %d x %d, sound %.2f s, %.1f MB' % (n, n / 50, w * 4, h * 4, len(x) / 44100, os.path.getsize('video/FISTICUFFS-attract.mp4') / 1e6))


if __name__ == '__main__':
    if '--keep' not in sys.argv: record()
    encode()
