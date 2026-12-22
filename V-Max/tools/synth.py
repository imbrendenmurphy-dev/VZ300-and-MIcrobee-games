"""The films' music: V-MAX's own tunes (tools/music.py) played by a band, 62.5 kHz."""
import numpy as np
import music
from sfx import SR, T, hz, filt, noise, saw, fade
STEP = 141360 / 3546894.0 / 2           # a field
def pulse(n, dur, w=.32, cut=4200, vib=.004):
    t = T(dur); f = hz(n) * (1 + vib * np.minimum(1, t * 4) * np.sin(2 * np.pi * 5.5 * t)); ph = np.cumsum(f) / SR; x = np.zeros(len(t))
    for d, g in ((1.0, 1), (1.006, .7), (.5, .35)):
        for k in range(1, int(min(24, 6500 / (hz(n) * d))) + 1): x += g * np.sin(np.pi * k * w) / k * np.sin(2 * np.pi * k * ph * d + k) / (1 + (k * hz(n) * d / cut) ** 4)
    return x * np.minimum(1, t / .006) * np.minimum(1, (dur - t) * 60) * (.55 + .45 * np.exp(-t * 3))
KICK = lambda: (lambda t: np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(48 + 170 * np.exp(-t * 42)) / SR)) * np.exp(-t * 11))(T(.3))
def SNARE():
    t = T(.2); return noise(.2, 900, 7000) * np.exp(-t * 20) * .9 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .8
def HAT(): return noise(.045, 3200, 5200) * np.exp(-T(.045) * 95) * .7
def CRASH(): return noise(1.4, 2000, 5000) * np.exp(-T(1.4) * 3)
def play(song, order, sec, lead=1.0):
    """bars of a tune.  order: numbers of bars; or (number, layers) with layers from 'lbpad' (lead, bass, pad, arpeggio, drums) and '!' a crash"""
    tempo, bass, bars = music.SONGS[song]; st = tempo * STEP; x = np.zeros(int(sec * SR) + 3 * SR); bp = bass.split(); K, S, Ht, C = KICK(), SNARE(), HAT(), CRASH(); cache = {}
    ld = np.zeros(len(x))
    def put(o, i, y, g):
        if i < len(o): y = y[:len(o) - i]; o[i:i + len(y)] += y * g
    def note(f, *a):
        if (f.__name__, a) not in cache: cache[f.__name__, a] = f(*a)
        return cache[f.__name__, a]
    for b, q in enumerate(order):
        n, lay = q if isinstance(q, tuple) else (q, 'lbpad'); root, major, l, dr = bars[n % len(bars)]; r = music.midi(root); ch = [r + 24, r + 24 + (4 if major else 3), r + 31]; l = l.split(); dr = dr.split(); at = lambda s: int((b * 16 + s) * st * SR)
        if '!' in lay: put(x, at(0), C, .8)
        for s in range(16):
            if 'l' in lay and l[s] not in '.-':
                m = 1
                while s + m < 16 and l[s + m] == '.': m += 1
                put(ld, at(s), note(pulse, music.midi(l[s]), round(m * st * .97, 4)), .85 * lead)
            if 'b' in lay and bp[s] != '.': put(x, at(s), note(saw, r + {'1': 0, '2': 12, '5': 7}[bp[s]], round(st * 1.7, 4), 1700, 350, .003, .004), 1.0)
            if 'a' in lay: put(x, at(s), note(pulse, ch[(s * 2) % 3] + 12 * (s % 4 == 3), round(st * .8, 4), .2, 3000, 0.), .20)
            if 'd' in lay and dr[s] != '.': put(x, at(s), {'K': K, 'S': S, 'H': Ht}[dr[s]], {'K': 1.5, 'S': .95, 'H': .5}[dr[s]])
        if 'p' in lay:
            for c in ch: put(x, at(0), note(saw, c, round(16 * st, 4), 1300, 900, .008, .2), .16)
    e = int(3 * st * SR); ld[e:] += .34 * ld[:-e]; ld[2 * e:] += .14 * ld[:-2 * e]
    return (x + ld)[:int(sec * SR)]
