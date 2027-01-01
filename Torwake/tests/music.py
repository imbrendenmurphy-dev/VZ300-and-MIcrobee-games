"""Every tune, as the game itself plays it: recorded (build/t/m/NAME.wav), and how much of the sound lies on the written notes (a perfect speaker: about 90%).  py tests/music.py [name ...]"""
import subprocess, sys, wave, numpy as np; sys.path.insert(0, 'tools'); import music as M
from concurrent.futures import ThreadPoolExecutor
B = ['sdsave off', 'sdspc 64', 'sd release', 'sym build/main.sym', 'sdlat 6000 500', 'sdspi 13', 'joyif split', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke fret 1']; LAND = ['frames 60', *['tap SPACE 8', 'frames 60'] * 2, 'frames 400', 'tap SPACE 8', 'frames 700', 'tap SPACE 8', 'frames 60', 'tap SPACE 8', 'frames 60']
def length(n): sp, a, b = M.voices(n); return sum(l for _, l in a) * round(sp / 50.18 / M.UNIT) * M.UNIT
def run(n):
    w = 'build/t/m/%s.wav' % n; f = int(length(n) * 50.2)
    if n in M.SONGS: s = B + (['frames 20', 'poke tuneno %d' % (list(M.SONGS).index(n) + 1)])
    else: s = B + LAND + ['until present 100', 'poke fan %d' % (list(M.FANS).index(n) + 1)]
    s += ['until pl_step 3000', 'wav ' + w, 'frames %d' % (f + 3), 'wavend', 'peek css 1']; p = 'build/t/mu_%s.txt' % n; open(p, 'w').write('\n'.join(s) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', p], stdout=-1, stderr=-2, text=True).stdout
    if 'until pl_step: reached' not in o: return n + ' WAS NOT PLAYED ' + o[-200:]
    q = wave.open(w); r = q.getframerate(); d = np.frombuffer(q.readframes(-1), np.int16).reshape(-1, q.getnchannels())[:, 0].astype(float); sp, a, b = M.voices(n); st = round(sp / 50.18 / M.UNIT) * M.UNIT; N = 4096
    def at(v, t):
        for m, l in v:
            if t < l: return m
            t -= l
        return 0
    on = []; hz = np.fft.rfftfreq(4 * N, 1 / r); W = np.hanning(N)
    for i in range(0, len(d) - N, 1024):
        ns = {at(v, x / r / st) for v in (a, b) for x in (i + N // 4, i + N * 3 // 4)} - {0}; x = d[i:i + N]
        if len(ns) and x.std() > 60:
            X = np.abs(np.fft.rfft((x - x.mean()) * W)) ** 2; h = np.fft.rfftfreq(N, 1 / r); g = np.zeros(len(h), bool); u = (h > 50) & (h < 4000)
            for m in ns:
                f0 = 440 * 2 ** ((m - 69) / 12)
                for k in range(1, 40): g |= np.abs(h - k * f0) < 22
            on.append(X[g & u].sum() / X[u].sum())
    return '%-7s %5.1f s, %2.0f%% of the sound on the written notes' % (n, length(n), 100 * np.mean(on))
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as ex: [print(l, flush=True) for l in ex.map(run, sys.argv[1:] or [*M.SONGS, *M.FANS])]
