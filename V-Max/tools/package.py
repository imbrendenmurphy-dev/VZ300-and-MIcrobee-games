"""py tools/package.py   release/VMAX-sd.zip, and screenshots/sound-preview.wav recorded from the emulator."""
import subprocess, wave, zipfile
import numpy as np
with zipfile.ZipFile('release/VMAX-sd.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in ('VMAX.VZ', 'VMAX1.DAT', 'VMAX2.DAT', 'VMAX3.DAT', 'VMAX4.DAT', 'VMAX5.DAT'): z.write('release/' + f, 'VMAX/' + f)
    z.write('build/VMAXSAVE.DAT', 'VMAX/VMAXSAVE.DAT')     # always an empty one, never the one played with here
L = ['sdsave off', 'sd release', 'sym build/glide.sym', 'sdlat 6000 500', 'vz release/VMAX.VZ', 'until title 1500', 'frames 8', 'wav build/p1.wav', 'frames 1440', 'wavend',
     'tap , 6', 'frames 20', 'tap RETURN 6', 'frames 60', 'tap RETURN 6', 'wav build/p2.wav', 'frames 220', 'down Q', 'frames 30']
L += ['down M', 'frames 14', 'up M', 'frames 60', 'down ,', 'frames 22', 'up ,', 'frames 70', 'down M', 'frames 16', 'up M', 'frames 60'] * 3
L += ['poke pdist $D0', 'poke pdist+1 $1F', 'poke lap 3', 'frames 200', 'wavend', 'poke newrec 0', 'up Q', 'frames 60', 'tap RETURN 6', 'frames 12', 'wav build/p3.wav', 'frames 1000', 'wavend']
open('build/s.txt', 'w').write('\n'.join(L) + '\n')
subprocess.run(['../../VZonPC/vzemu.exe', 'build/s.txt'], stdout=subprocess.DEVNULL)
a = []
for k in (1, 2, 3):
    w = wave.open('build/p%d.wav' % k); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
    a += [(x - x.mean()) * .5, np.zeros(22050)]; print('part %d: %.1f s, loudness %d' % (k, len(x) / 44100, x.std()))
w = wave.open('screenshots/sound-preview.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(np.concatenate(a).astype(np.int16).tobytes()); w.close()
