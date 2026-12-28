"""Is the sound of the programs clean?  Recorded unfiltered at sea by day (with 0 and 3 curls caught), by night, after the whale, on Callow, and the four tunes over a still picture: how far the
A-weighted power over 4 kHz (to 16) lies under the rest; 10 dB at least.   py tests/sound.py      (the films' sound: the build measures it)"""
import sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tests'); import voyage as V
S = V.S
def start(name):
    r = V.Run.__new__(V.Run); r.kind = 'good'; r.start(); r.log = []; r.down = set(); r.t = 0; r.ev = []; r.shot = 0; r.joy = False; r.do('sdsave off', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'crash $7800', 'vz release/HALCYON.VZ')
    for i in range(400):
        if r.where() == 'land' and r.g('rest')[0] == 9: break
        r.run(5)
    return r
def rec(r, name, n):
    f = 'build/t/s_%s.wav' % name; r.do('wav ' + f, 'frames %d' % n, 'wavend'); w = wave.open(f); a = np.frombuffer(w.readframes(-1), np.int16).astype(float)[::w.getnchannels()]; q = w.getframerate(); a -= a.mean(); X = np.abs(np.fft.rfft(a * np.hanning(len(a)))) ** 2; f = np.fft.rfftfreq(len(a), 1 / q); k = f * f
    X *= (12194 ** 2 * k * k / ((k + 20.6 ** 2) * np.sqrt((k + 107.7 ** 2) * (k + 737.9 ** 2)) * (k + 12194 ** 2))) ** 2; return 10 * np.log10(X[f <= 4000].sum() / X[(f > 4000) & (f < 16000)].sum())
def run(c):
    r = start(c)
    if 1:
        r.totitle(); r.tap('FIRE', 20); r.run(60); r.tap('FIRE', 20); r.waitfor('land'); r.talk()
        if c == 'callow': r.run(20); d = rec(r, c, 500)
        elif c == 'post': import soak; soak.goto(r, 4); r.run(40); d = rec(r, c, 500)
        elif c in ('water', 'fight'): r.do('poke $%04X 1' % (S + 16)); r.go('FISH'); r.tap('FIRE'); r.waitfor('extra'); r.run(30); y = V.SY['extra']; c == 'fight' and r.do('poke $%04X 0' % y['fish'], 'poke $%04X %d' % (y['who'], y['fish'] & 255), 'poke $%04X %d' % (y['who'] + 1, y['fish'] >> 8), 'poke $%04X 46' % y['lurd'], 'poke $%04X 2' % (y['fish'] + 4), 'poke $%04X 60' % y['slack'], 'poke $%04X 9' % y['mtime'], 'poke $%04X 3' % y['doing']); r.hold(['FIRE'] if c == 'fight' else ()); d = rec(r, c, 100 if c == 'fight' else 500)
        elif c in ('ebb', 'flow'): r.do('poke $%04X 1' % (S + 11)); (c == 'flow') and (r.conch(), r.run(60)); r.hold(['CONCH']); r.run(3); r.hold(()); d = rec(r, c, 130)
        else:
            r.do('poke $%04X 1' % (S + 11)); r.go('BOAT'); r.do('poke $%04X %d' % (S + 10, c in ('night', 'lull'))); r.tap('FIRE'); r.waitfor('sea'); y = V.SY['sea']; po = lambda n, v, k=0: r.do('poke $%04X %d' % (y[n] + k, v))
            if c == 'lull': po('mood', 3)
            po('hush', 0); po('swt', 9, 1); po('GUST', 0, 8)
            if c == 'day3': po('chain', 3); po('ctime', 9, 1)
            r.hold(['FIRE']); r.run(30); po('hush', 0); d = rec(r, c, 400)
    r.p.kill(); return c, d
bad = 0
with ThreadPoolExecutor(6) as ex:
    for c, d in ex.map(run, sys.argv[1:] or ['callow', 'ebb', 'flow', 'day0', 'day3', 'night', 'lull', 'post', 'water', 'fight']): print('%-7s %.1f dB' % (c, d), '' if d >= 10 else '  TOO SHRILL'); bad |= d < 10
sys.exit(bool(bad))
