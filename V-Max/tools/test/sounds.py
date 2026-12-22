"""py tools/test/sounds.py   records every race effect, the engine and the muted game, and lists the pitches."""
import subprocess, wave
from boot import BOOT
import numpy as np
N = ['gantry', 'scrape', 'bump', 'boost', 'move', 'beep', 'go', 'lap', 'final', 'finish', 'charge', 'low', 'tow']
sym = {l.split()[1]: int(l.split()[0], 16) for l in open('build/glide.sym') if len(l.split()) == 2}
L = ['sdsave off', 'sd release', 'sym build/glide.sym', 'sdlat 6000 500', 'crash', 'vz release/VMAX.VZ', *BOOT, 'frames 60', 'tap RETURN 6', 'frames 60', 'tap RETURN 6',
     'frames 60', 'tap RETURN 6', 'frames 300', 'down Q', 'frames 100']
for n in N:
    a = sym['fx_' + n]
    L += ['wav build/fx_%s.wav' % n, 'poke sfxp %d' % (a & 255), 'poke sfxp+1 %d' % (a >> 8), 'poke sfxpri 20', 'frames 60', 'wavend', 'frames 10']
L += ['wav build/fx_engine.wav', 'frames 60', 'wavend', 'tap S 4', 'frames 6', 'wav build/fx_muted.wav', 'frames 60', 'wavend']
open('build/s.txt', 'w').write('\n'.join(L) + '\n')
print(subprocess.run(['../../VZonPC/vzemu.exe', 'build/s.txt'], capture_output=True, text=True).stdout.strip().split('\n')[-1])

def load(n):
    w = wave.open('build/fx_%s.wav' % n); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
def pitch(x):
    X = abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)), 1 << 15)); X[:30] = 0; return round(X.argmax() * 44100 / 32768)
for n in N + ['engine', 'muted']:
    a = load(n); print('%-8s loudness %5d   pitch every 80 ms:' % (n, a.std()), [pitch(a[int(k * 3528):int((k + 1) * 3528)]) for k in range(14)])
