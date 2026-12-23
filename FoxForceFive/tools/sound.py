"""The teaser's sound: tune, effects and radio voices -> 62.5 kHz mono.   py tools/sound.py writes build/teaser_pcm.wav"""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx, synth, tune, film
from sfx import SR, T, noise, filt, fade
PIC = 141360 / 3546894.0
def clear(v):
    """V-MAX's voice for a small speaker"""
    if not v.any(): return v
    v = filt(v, 260, 4500); v = v + 1.3 * filt(v, 1500, 4000)
    for n, p in ((2600, .55), (700, .25)): e = np.sqrt(sfx.box(v ** 2, n)); v = v * (e > .004) / (e + .05 * e.max()) ** p
    return np.tanh(v / np.sort(abs(v))[-len(v) // 400] * 1.5) * .92
def hum(n, f0, f1, g=.3):
    d = n * PIC; t = T(d); ph = np.cumsum(f0 + (f1 - f0) * t / d) / SR; return fade(filt(sum(np.sin(2 * np.pi * ph * k * q + k) / k ** .8 for k in range(1, 9) for q in (1, 1.013)), 60, 1500), .1, .1) * g
def zoom(dur=.7, f0=900, f1=260, g=.8):
    t = T(dur); q = t / dur; ph = np.cumsum(f1 + (f0 - f1) / (1 + np.exp((q - .5) * 16))) / SR; return fade((sum(np.sin(2 * np.pi * ph * k) / k for k in range(1, 7)) * .5 + noise(dur, 400, 3500) * .9) * np.exp(-((q - .5) * 4.2) ** 2), .02, .05) * g
def riser(n, g=.5): d = n * PIC; t = T(d); q = t / d; return (noise(d, 600, 5000) * q ** 2 + np.sin(2 * np.pi * np.cumsum(80 * 12 ** q) / SR) * q * .5) * g
def laser(g=.55): t = T(.13); f = 500 + 2600 * np.exp(-t * 24); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 16) * g
def bang(dur=.7, g=1.0): t = T(dur); x = noise(dur, 60, 2600) * np.exp(-t * 6 / dur * .8) * 1.5 + np.sin(2 * np.pi * np.cumsum(50 + 160 * np.exp(-t * 18)) / SR) * np.exp(-t * 7); return np.tanh(x * 1.5) * g
def beep(f, d=.12, g=.5): return fade(np.sin(2 * np.pi * f * T(d)), .003, .03) * g
KILLS = dict(s1=((38, .7), (62, .8), (98, .8), (126, 1.3)), s2=[(34 + 9 * i, .5) for i in range(12)], s3=((34, .8), (54, .8), (78, .8), (98, .8), (126, .9)), s4=((44, 1.2), (72, 1.2), (93, .7), (118, 1.2), (138, 1.2)),
             s5=[(24 + 17 * i, .35) for i in range(7)], s6=((46, 1.1), (72, .8), (96, .8), (130, 1.1)), s7=((38, .8), (66, .8), (90, .7), (112, .8), (138, .7), (172, .8)))
SAY = [('title', 100, 'Fox Force Five.', 'Hazel', 0, .84), ('tunnel', 2, 'Fox Force, launch!', 'Hazel', 2, .9), ('s1', 100, "That one's mine!", 'Zira', 2, 1.06), ('s2', 60, 'Find the leader.', 'David', 1, .9),
       ('s3', 86, 'Guns hot.', 'David', 1, 1.0), ('s4', 88, 'Three is hit! Keep going.', 'David', 2, 1.0), ('s6', 76, 'Five. Take the spillway.', 'Hazel', 1, .9), ('s7', 62, 'Stay low. Stay fast.', 'David', 2, .9),
       ('core', 6, 'Kit. Turn it loose.', 'Hazel', 0, .9), ('escape', 86, 'Fox Force, sound off.', 'Hazel', 1, .9)]
def make():
    at = {}; n = 0
    for m, c in film.LIST: at[m] = n; n += c
    sec = n * PIC; assert n == 48 * len(tune.ORDER), (n / 48, len(tune.ORDER)); x = synth.play(None, tune.ORDER, sec) * .5; v = np.zeros(len(x)); mk = np.zeros(len(x))
    def cue(p, y, g=1.0): i = int(p * PIC * SR); y = y[:max(0, len(x) - i)]; x[i:i + len(y)] += y * g
    for i in range(5): cue(at['title'] + 12 + 7 * abs(i - 2), zoom(1.0, 520 + 60 * i, 130, .6))
    cue(at['title'] + 84, riser(12, .7)); cue(at['title'] + 96, bang(1.2)); cue(at['title'] + 104, bang(.5, .8)); cue(at['end'] - 12, riser(12, .7))
    for i in range(5): cue(at['pilots'] + 48 * i, bang(.35, .6))
    for i, k in enumerate((0, 10, 20)): cue(at['tunnel'] + k, beep(660))
    cue(at['tunnel'] + 30, beep(1320, .3)); cue(at['tunnel'], riser(48, .5)); cue(at['s1'], bang(.8, .7))
    for m, L in KILLS.items():
        for k, s in L:
            if m != 's5':
                for d in (18, 12, 6): cue(at[m] + k - d, laser(.4 if m == 's2' else .55))
            else: cue(at[m] + k - 6, laser())
            cue(at[m] + k, bang(.3 + .5 * s, .55 + .3 * s))
    cue(at['s5'] + 56, zoom(.9, 700, 150, 1.0)); cue(at['s5'] + 118, zoom(.9, 700, 150, 1.0)); cue(at['s1'] + 78, zoom(.8, 800, 240, .7)); cue(at['s7'], hum(192, 90, 150, .28))
    c = at['core']; cue(c, hum(88, 55, 58, .5)); cue(c + 43, zoom(.8, 500, 1500, .9)); cue(c + 82, riser(20, .9)); e = at['escape']
    for i in range(8): cue(e + i * 3, bang(.4, .6))
    cue(e + 26, bang(3.2, 1.7)); end = 0
    for m, p, t, vo, r, pi in SAY:
        y = sfx.say(t, vo, r, pi); i = int((at[m] + p) * PIC * SR); assert i >= end, t; y = y[:len(x) - i]; v[i:i + len(y)] += y; mk[i:i + len(y)] = 1; end = i + len(y)
        nxt = at[m] + dict(film.LIST)[m]; print('  %-28s pictures %d-%d of its shot (%d)' % (t, p, end / SR / PIC - at[m], dict(film.LIST)[m]))
    mk = np.clip(sfx.box(mk, 9000) * 1.6, 0, 1); x = filt(x, 80, 4600); lv = np.sqrt(sfx.box(x ** 2, 9000)); x = x / (lv + .10) ** .55 * .74
    x = x * (1 - .8 * mk) + clear(v); y = np.clip(filt(np.tanh(x * 1.35), 60, 5000) * 1.04, -1, 1); y[:3000] *= np.linspace(0, 1, 3000); k = int(.15 * SR); y[-k:] *= np.linspace(1, 0, k); return y, at
def save(y, fn, sr=SR): w = wave.open(fn, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 30000).astype(np.int16).tobytes()); w.close()
if __name__ == '__main__': y, _ = make(); save(y, 'build/teaser_pcm.wav'); print('%.1f s, rms %.2f' % (len(y) / SR, y.std()))
