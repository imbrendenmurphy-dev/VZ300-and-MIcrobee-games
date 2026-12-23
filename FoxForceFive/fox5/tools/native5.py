"""tools/native.py for cuts.py.  The film's sound, made for a speaker that can only play -1, 0 and +1.

Rounding a smooth mix to three levels leaves a constant shrill fizz.  So nothing here is rounded: two voices of +-1/2 add up to
exactly what the speaker plays.  Loudness is a pulse's width; bangs are slow random steps (a rumble, not a hiss); drums and
effects take a voice over for a moment.  Only the spoken lines go through the quantiser (build.py), with the ear's own
weighting.  tools/fizz.py measures the result: run it after any change to a film's sound.

  render(t) -> levels at the times t (s), any spacing        speech() -> [(first s, last s, pcm at SR)]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuts
import tune, music, cuts, sound
PIC = sound.PIC; FIELD = PIC / 2; FS = 3546894 / 114.0
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def snap(f): n = FS / f; return FS / (round(n * 2) / 2 if n < 80 else round(n))        # whole steps of the speaker: no inharmonic whine
def rnd(k): k = (k.astype(np.int64) * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; return (k >> 13 & 1) - .5
class Mix:
    def __init__(s, t): s.t = t; s.a = np.zeros(len(t)); s.b = np.zeros(len(t))
    def cut(s, t0, d): i, j = np.searchsorted(s.t, (t0, t0 + d)); return slice(i, j), s.t[i:j] - t0
    def tone(s, v, t0, d, f, duty):
        """f, duty: numbers or functions of the time since the start"""
        c, q = s.cut(t0, d)
        if not len(q): return
        if callable(f): g = np.linspace(0, d, 400); ph = np.interp(q, g, np.concatenate([[0], np.cumsum((f(g)[1:] + f(g)[:-1]) / 2 * np.diff(g))]))
        else: ph = q * f
        w = duty(q) if callable(duty) else duty; v[c] = np.where(ph % 1 < w, .5, -.5)
    def noise(s, v, t0, d, c0, c1, thin=None):
        """random steps, c0 a second falling to c1"""
        c, q = s.cut(t0, d); k = c0 * d / np.log(c0 / c1) * (1 - (c1 / c0) ** (q / d)); y = rnd(np.floor(k) + int(t0 * 1000) * 977)
        if thin: y = np.where((k % 1) < np.clip(1 - thin * q / d, .12, 1), y, -.5)
        v[c] = y
KS = {'K': 1, 'S': 2, 'H': 3}
def at():
    o, n = {}, 0
    for m, c in cuts.LIST: o[m] = n; n += c
    return o, n
def render(t):
    m = Mix(t); A, B = m.a, m.b; tempo, bass, bars = tune.SONG; st = tempo * FIELD; bp = bass.split(); drums = []
    for b, (n, lay) in enumerate(cuts.ORDER):
        root, major, l, dr = bars[n]; r = music.midi(root); l = l.split(); dr = dr.split(); T0 = b * 16 * st; ch = [r + 36, r + 36 + (4 if major else 3), r + 43, r + 48]
        if 'p' in lay and 'b' not in lay: m.tone(B, T0, 16 * st, snap(hz(r + 12)), lambda q: .10 + .12 * np.clip(q / 1.0, 0, 1))
        if 'p' in lay or 'l' not in lay:                                    # chords: one note after another, thin
            for s in range(32): m.tone(A, T0 + s * st / 2, st / 2, snap(hz(ch[(0, 1, 2, 3, 2, 1)[s % 6]])), lambda q: .16 - .10 * q / (st / 2))
        for s in range(16):
            if 'l' in lay and l[s] not in '.-':
                k = 1
                while s + k < 16 and l[s + k] == '.': k += 1
                d = k * st; f = snap(hz(music.midi(l[s]))); m.tone(A, T0 + s * st, d * .97, f, lambda q, d=d: .14 + .36 * np.exp(-q / .16))
                if k >= 4 and 'p' in lay:                                    # long notes: the chord sparkles through their second half
                    for e in range(k, 2 * k): m.tone(A, T0 + s * st + e * st / 2, st / 2, snap(f / 2 if e % 2 else f), .13)
            if 'b' in lay and bp[s] != '.': m.tone(B, T0 + s * st, st * (2 if s < 15 and bp[s + 1] == '.' else 1), snap(hz(r + 12 + {'1': 0, '2': 12, '5': 7}[bp[s]])), lambda q: .5 - .3 * np.clip(q / (st * 1.6), 0, 1))
            if 'd' in lay and dr[s] != '.': drums.append((T0 + s * st, dr[s]))
        if '!' in lay: drums.append((T0, 'C'))
    for t0, k in drums:
        if k == 'C': m.noise(A, t0 + .05, .34, 7000, 900, .8)
        elif k == 'S': m.noise(A, t0, .085, 7600, 2600, .5)
        elif k == 'H': m.noise(A, t0, .010, 9000, 8000)
        else:
            for v in (A, B): m.tone(v, t0, .065, lambda q: 46 + 170 * np.exp(-q / .018), .5)
    # ---- effects
    P, n = at(); cue = lambda p: p * PIC
    def bang(p, s):
        d = .22 + .42 * s; m.noise(A, cue(p), d, 5200, 260, .75); m.noise(B, cue(p), d * .55, 3000, 200)
    def laser(p): m.tone(A, cue(p), .085, lambda q: 420 + 2100 * np.exp(-q * 30), lambda q: .5 - .4 * q / .085)
    def zoom(p, d, f0, f1): m.tone(A, cue(p), d, lambda q: f1 + (f0 - f1) / (1 + np.exp((q / d - .5) * 12)), lambda q: .06 + .42 * np.exp(-((q / d - .5) * 4) ** 2))
    def riser(p, k): d = k * PIC; m.tone(A, cue(p), d, lambda q: 90 * 11 ** (q / d), lambda q: .08 + .4 * q / d)
    def beep(p, f, d=.12): m.tone(A, cue(p), d, snap(f), .5)
    q = P['title']
    for i in range(5): zoom(q + 12 + 7 * abs(i - 2), .7, 520 + 60 * i, 130)
    riser(q + 84, 12); bang(q + 96, 1.3); bang(q + 104, .5); riser(P['end'] - 12, 12)
    for i in range(5): bang(P['pilots'] + 48 * i, .2); bang(P['home'] + 48 * i, .15)
    q = P['alarm']
    for k in range(0, 84, 24): beep(q + k, 660, .2); beep(q + k + 6, 495, .2)
    for i in range(5): zoom(q + 82 + 7 * i, .3, 300 + 80 * i, 900)
    bang(P['s1'], .8)
    for nm, L in cuts.KILLS.items():
        for k, s in L:
            if nm not in cuts.SILENT:
                for d in ((6,) if nm in ('s5', 's2') else (12, 6)): laser(P[nm] + k - d)
            bang(P[nm] + k, s)
    for nm, k, d, f0, f1 in (('s5', 56, .9, 700, 150), ('s1', 78, .6, 800, 240), ('core', 43, .8, 450, 1300), ('abreast', 8, 1.2, 420, 120), ('condor', 30, 2.2, 110, 60), ('shadow', 30, 2.2, 120, 55), ('down', 16, 3.6, 900, 160), ('lost', 4, 2.0, 500, 60), ('oneway', 32, .8, 300, 900)): zoom(P[nm] + k, d, f0, f1)
    riser(P['core'] + 82, 14); q = P['escape']
    for i in range(8): bang(q + i * 3, .4)
    bang(q + 26, 3.6)
    for nm, k in cuts.RADIO: beep(P[nm] + k, 990, .06); beep(P[nm] + k + 2, 1320, .06)        # the radio opens: the words are on the screen
    # ---- the pages: every number has its sound (front.asm writes them at these pictures)
    q = P['tally']; bang(q, .7); bang(q + 144, .5); bang(q + 168, 1.6)
    for k in range(36, 52, 2): beep(q + k, 660 + 12 * (k - 36), .03)
    for k in range(84, 132, 3): beep(q + k, 700 + 9 * (k - 84), .03)
    for k in range(5): beep(q + 146 + 2 * k, 990 + 110 * k, .04)
    beep(q + 192, 784, .08); beep(q + 195, 988, .08); beep(q + 198, 1319, .16)
    q = P['tales']
    for i in range(8): beep(q + 14 + 8 * i, 520 + 60 * i, .04)
    for i in range(5): zoom(q + 48 * i, .3, 300, 900)
    o = 0
    for c in cuts.CLIPS:                                         # quiet where the film is cut
        e = o + 48 * len(c[4]); A[(t > e * PIC - .05) & (t < e * PIC + .02)] = 0; B[(t > e * PIC - .05) & (t < e * PIC + .02)] = 0; o = e
    a = np.where((A == 0) & (B != 0), .5, A); b = np.where((B == 0) & (A != 0), .5, B); y = a + b; y[(t < .04) | (t > n * PIC - .06)] = 0; return y.astype(np.int8)
def speech():
    """the radio lines, alone and loud: the band stops for them, as for a radio break"""
    import sfx
    P, n = at(); o = []
    for m, p, tx, vo, r, pi in cuts.SAY:
        y = sound.clear(sfx.say(tx, vo, r, pi)); e = np.abs(y) > .02; i, j = np.argmax(e), len(y) - np.argmax(e[::-1]); y = y[max(0, i - 300):j + 600]; y = sfx.fade(y, .004, .02); t0 = (P[m] + p) * PIC; o.append((t0, t0 + len(y) / sound.SR, y))
    return o
