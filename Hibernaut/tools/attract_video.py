"""video/HIBERNAUT-attract.mp4: from switching on, untouched: intro, title, story, title, how to play, title; then fire, and the waking.   py tools/attract_video.py      With the word sound: video/HIBERNAUT-sound-test.mp4, the three test screens, each as its own output gives it (the cassette's through the emulator's model of the VZ300's socket).      (after FOX FORCE FIVE's; tools/video.cs uses Windows' own encoder)"""
import os, subprocess, sys, wave, zlib
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SND = 'sound' in sys.argv; D = 'build/video%s/' % ('_s' if SND else ''); OUT = 'video/HIBERNAUT-%s.mp4' % ('sound-test' if SND else 'attract'); os.makedirs(D, exist_ok=True); os.makedirs('video', exist_ok=True)
sy = lambda f: {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % f) if len(l.split()) == 2}
a = ['joyif split', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sdsave off', 'sdstrict on', 'sd release', 'sym build/main.sym', 'vz release/HIBERNAU.VZ', 'until films_go 3000', 'wav %srec.wav' % D, 'video %srec.vid border' % D, 'frames 11050', 'tap S 6', 'frames 900', 'tap S 6', 'frames 90', 'videoend', 'wavend', 'sdhits']
if SND: i = a.index('until films_go 3000') + 1; a = a[:i] + ['frames 60', 'tap S 6', 'frames 150', *a[i:i + 2], 'frames 150', 'tap T 6', 'frames 1010', 'listen cassette', 'tap COMMA 6', 'frames 1010', 'listen speaker', 'tap COMMA 6', 'frames 1010', 'tap S 6', 'frames 200', 'videoend', 'wavend', 'sdhits']
open(D + 'rec.txt', 'w').write('\n'.join(a) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', D + 'rec.txt'], capture_output=True, text=True); print(r.stdout[-300:])
b = zlib.decompress(open(D + 'rec.vid', 'rb').read(), -15); p, n = 10, 0; w, h = int.from_bytes(b[6:8], 'little'), int.from_bytes(b[8:10], 'little')
while b[p] != 255: k = b[p]; p += {0: 1, 1: 1 + w * h, 2: 5}[k]; n += k != 2
r = wave.open(D + 'rec.wav'); x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(float); m = n * 960; y = np.interp(np.arange(m) * len(x) / m, np.arange(len(x)), x); y -= y.mean(); y *= 26000 / abs(y).max()
o = wave.open(D + 'rec48.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(y.astype(np.int16), 2).tobytes()); o.close()
Image.new('RGB', (w * 4, h * 4)).save(D + 'plate.png'); open(D + 'plan.txt', 'w').write('%srec.vid|0|%d|%splate.png|0|0\n' % (D, n, D)); s = open('tools/video.cs').read(); open(D + 'video.cs', 'w').write(s.replace('2200000', '5000000'))
subprocess.run([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:' + D.replace('/', '\\') + 'video.exe', '-r:System.Drawing.dll', D.replace('/', '\\') + 'video.cs'], check=True); subprocess.run([os.path.abspath(D + 'video.exe'), D + 'plan.txt', D + 'rec48.wav', OUT], check=True); print(n, '%.1f MB' % (os.path.getsize(OUT) / 1e6))
