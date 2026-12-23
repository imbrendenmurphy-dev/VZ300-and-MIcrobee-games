#!/usr/bin/env python3
"""../video/FOXFORCE-attract.mp4: the attract sequence from switching the machine on, untouched, 4:3 with the VZ's own borders.

  py tools/attract_video.py          record in ../../VZonPC/vzemu.exe, then encode with Windows' own encoder (../tools/video.cs)
  py tools/attract_video.py --keep   encode the recording already in build/video

Power-on, LOAD"FOX5", the film, a demonstration flight, Fox Tales, the film again as far as the title.
Needs VZonPC's own ROM and VZDOS.  The picture is 320 x 240 times 4; it runs at exactly 50 fields a second (a VZ: 50.2)."""
import os, shutil, subprocess, sys, wave, zlib
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = 'build/video/'; OUT = '../video/FOXFORCE-attract.mp4'; END = 6430       # the second title, before the pilots
os.makedirs(D + 'sd', exist_ok=True); os.makedirs('../video', exist_ok=True)


def record():
    for f in ('../../VZonPC/roms/VZDOS.VZ', 'release/FOX5.VZ', 'release/FOXFORCE.DAT'): shutil.copy(f, D + 'sd')
    a = 'joyif split\nsdspc 64\nsd %ssd\nrom auto\nsym build/main.sym\nsdlat 6000 500\nsdspi 13\nsdsave off\nquiet\nwav %srec.wav\nvideo %srec.vid border\nframes 200\n' % (D, D, D)
    a += ''.join('type %s\nframes 8\n' % c for c in 'LOAD"FOX5"') + 'frames 25\ntype \\r\nuntil go_film 1500\nuntil go_eng 6000\npeek g_mode 1\nuntil fly 900\npeek g_stage 1\nuntil show_tales 6000\nuntil go_film 900\nframes 1330\nvideoend\nwavend\nsnow\nsdhits\n'
    open(D + 'rec.txt', 'w').write(a); r = subprocess.run(['../../VZonPC/vzemu.exe', D + 'rec.txt'], capture_output=True, text=True); print(r.stdout)
    if r.returncode or 'NOT reached' in r.stdout: sys.exit('the recording did not get round')


def encode():
    b = zlib.decompress(open(D + 'rec.vid', 'rb').read(), -15); p, n = 10, 0; w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little')
    while b[p] != 255: k = b[p]; p += {0: 1, 1: 1 + w * h, 2: 5}[k]; n += k != 2
    r = wave.open(D + 'rec.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float); m = n * 960
    y = np.interp(np.arange(m) * len(x) / m, np.arange(len(x)), x)[:END * 960]; print('sound: middle %.0f, peak %.0f' % (y.mean(), abs(y - y.mean()).max())); y -= y[0]; k = np.exp(-2 * np.pi * 6 / 48000); z = np.empty_like(y); a = p0 = 0.          # only what a loudspeaker does anyway: a level that stands still (the silent demonstration flight) is silence
    for i, v in enumerate(y.tolist()): a = k * (a + v - p0); p0 = v; z[i] = a
    y = z; y *= 26000 / abs(y).max()
    o = wave.open(D + 'rec48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); o.close()
    Image.new('RGB', (w * 4, h * 4)).save(D + 'plate.png'); open(D + 'plan.txt', 'w').write('%srec.vid|0|%d|%splate.png|0|0\n' % (D, END, D))
    s = open('../tools/video.cs').read(); assert '2200000' in s; open(D + 'video.cs', 'w').write(s.replace('2200000', '12000000'))      # (more bits than the teaser: every picture is new)
    subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', r'-out:build\video\video.exe', '-r:System.Drawing.dll', r'build\video\video.cs'], check=True)
    subprocess.run([r'build\video\video.exe', D + 'plan.txt', D + 'rec48.wav', OUT], check=True)
    print('%d fields, %.1f s, %d x %d, recorded sound %.2f s for %.2f s of picture, %.1f MB' % (END, END / 50, w * 4, h * 4, len(x) / r.getframerate(), n / 49.86, os.path.getsize(OUT) / 1e6))


if __name__ == '__main__':
    if '--keep' not in sys.argv: record()
    encode()
