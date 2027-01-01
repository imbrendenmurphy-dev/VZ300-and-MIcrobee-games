"""The sound of the films.  The speaker is two lines that are only ever on or off: it plays line A less line B.  The cassette output is one more such line, with a mix of its own (one_line).  tools/reel.py puts all three into every latch value.
Nothing here is a smooth mix rounded off: that leaves a shrill fizz.  Every voice is pulses, loudness is a pulse's width, bangs are slow random steps.  Up to four pulse voices share a line with the drums: where two
pulses would fall together both make room (weave), so each is heard whole and nothing is lost.   tools/fizz.py measures it.
  a the tune, c the voice under it, e what rings on, ka the drums: line A       b the bass, d the chord, kb the drums: line B
Two voices on one line are tuned to each other in ratios of small numbers and their waves are locked (just, tune_pads): then the places where they crowd come round in step, and are heard as a part of the chord and not as a rasp
Times are in pictures (25 a second), counted from the film's start; the shots' lengths come from the scenes, so a tune's beats lie on the cuts.
The tunes: the game's own lullaby; Bach's first prelude (the mapmaker), Grieg, Greensleeves, Beethoven, Satie (the ages, each with its own), the Mountain King (the shaft), Beethoven again (the night)."""
import numpy as np, music as M, kernel as K
CPU = 3546900.; PIC = K.PACKET / CPU; FS = CPU / 114.
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def snap(f): n = FS / f; return FS / (round(n * 2) / 2 if n < 80 else round(n))        # whole steps of the speaker: no inharmonic whine
def rnd(k): k = (k.astype(np.int64) * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; return (k >> 13 & 1) - .5
JUST = (1, 16/15, 9/8, 6/5, 5/4, 4/3, 45/32, 3/2, 8/5, 5/3, 9/5, 15/8)
def just(i): return JUST[i % 12] * 2. ** (i // 12)                                       # so many semitones as a ratio of small numbers
class Mix:
    V = ('a', 'c', 'e', 'ka', 'b', 'd', 'kb')
    def __init__(s, t):
        s.t = t; s.log = []; s.f = []; s.pads = []
        for v in s.V: setattr(s, v, np.zeros(len(t)))
    def cut(s, p, d): i, j = np.searchsorted(s.t, (p * PIC, (p + d) * PIC)); return slice(i, j), s.t[i:j] - p * PIC
    def tone(s, v, p, d, f, duty, org=None, off=0.):
        """from picture p, d pictures long.  f, duty: numbers, or functions of the seconds since the start.  org: the picture its waves are counted from (another note's start: the two are locked)"""
        c, q = s.cut(p, d)
        if not len(q): return
        if callable(f): g = np.linspace(0, d * PIC, 400); h = f(g); ph = np.interp(q, g, np.concatenate([[0], np.cumsum((h[1:] + h[:-1]) / 2 * np.diff(g))]))
        else: ph = (q + (0 if org is None else p - org) * PIC) * f + off; s.f.append((v is s.b, p, d, f, p if org is None else org))
        v[c] = np.where(ph % 1 < (duty(q) if callable(duty) else duty), .5, -.5)
    def noise(s, v, p, d, c0, c1, thin=None):
        """random steps, c0 a second falling to c1"""
        c, q = s.cut(p, d); D = d * PIC; c1 = min(c1, c0 * .999); k = c0 * D / np.log(c0 / c1) * (1 - (c1 / c0) ** (q / D)); y = rnd(np.floor(k) + int(p * 40) * 977); v[c] = np.where((k % 1) < np.clip(1 - thin * q / D, .12, 1), y, -.5) if thin else y
    # ---- instruments
    def pluck(s, v, p, d, n, w0=.32, w1=.05, dec=.16, gap=.96): s.log.append((next(k for k in s.V if getattr(s, k) is v), p, d * gap, n)); s.tone(v, p, d * gap, snap(hz(n)), lambda q: w1 + .035 + (w0 - w1) * np.exp(-q / dec))
    def kick(s, p, g=1.): [s.tone(v, p, 1.7 * g, lambda q: 44 + 170 * np.exp(-q / .018), .5) for v in (s.ka, s.kb)]
    def snare(s, p): s.noise(s.ka, p, 2.1, 7600, 2600, .5)
    def hat(s, p): s.noise(s.ka, p, .25, 7500, 6500)
    def crash(s, p, d=10): s.noise(s.ka, p + 1.2, d, 7000, 900, .8)
    def boom(s, p, g=1.): s.noise(s.ka, p, 5.5 + 10 * g, 5200, 260, .75); s.noise(s.kb, p, 3 + 6 * g, 3000, 200)
    def rumble(s, p, d, c0=150, c1=90): s.noise(s.kb, p, d, c0, c1)
    def slide(s, v, p, d, f0, f1, w=.3): D = d * PIC; s.tone(v, p, d, lambda q: f0 * (f1 / f0) ** (q / D), w)
    def lines(s, a, b, p, st, tr=0, lead=(.34, .06, .22), bass=(.3, .05, .2), echo=0, sparkle=None, ch=None, every=3):
        """a tune in the letters of tools/music.py; st pictures a step.  ch: its chords, one for every so many steps: then a voice goes under the tune and the chord is filled in; without, the tune's own octave"""
        if a: s.under(a, p, st, tr, ch, every, lead)
        for v, tx, (w0, w1, dec), top in ((s.b, b, bass, 0), (s.a, a, lead, 1)):
            q = p
            for n, l in M.notes(tx, tr) if tx else ():
                if n:
                    s.pluck(v, q, l * st, n, w0, w1, dec)
                    if top and echo and l >= 2: s.tone(s.e, q + st * 1.5, (l * st - st * 1.5) * .96, 2 * snap(hz(n)), lambda z: .02 + (echo - .02) * np.exp(-z / .1), q, .5)                    # the held note rings an octave up
                    if top and sparkle and l >= 2:                                                                                       # or its chord runs through its second half
                        for i in range(int((l - 1) * st)): s.tone(s.e, q + st + i, 1, snap(hz(n)) * just(sparkle[i % len(sparkle)]), .13 - .07 * i / ((l - 1) * st), q, .5)
                q += l * st
        return q
    def under(s, a, p, st, tr, ch, every, lead):
        q = 0; ch = [chord(c) for c in ch.split()] if ch else None
        for n, l in M.notes(a, tr):
            if n:
                if ch:
                    c = {(x + tr) % 12 for x in ch[min(len(ch) - 1, int(q / every))]}
                    k = next((n - i for i in ((3, 4, 5, 8, 9) if n % 12 in c else (3, 4, 5, 7, 8, 9)) if (n - i) % 12 in c), None)
                else: k = n - 12 if n >= 60 else None
                if k: w0, w1, dec = lead[0] * (.42 if ch else .28), lead[1] * .6 + .015, lead[2]; s.log.append(('c', p + q * st, l * st * .96, k)); s.tone(s.c, p + q * st, l * st * .96, snap(hz(n)) / just(n - k), lambda z: w1 + (w0 - w1) * np.exp(-z / dec), None, .5)
            q += l
        if ch: s.pad(p, st, tr, ch[:int(np.ceil(q / every))], every)
    def pad(s, p, st, tr, ch, every, w=.12, dec=.28):
        """the chord's other notes, softly, one after the other, between the low E and the E above"""
        for i, c in enumerate(ch):
            for k, x in enumerate((c[1], c[2])):
                o = every * (k + 1) / 3; s.pads.append((p + (i * every + o) * st, (every - o if k else every / 3) * st * .96, 52 + (x + tr - 52) % 12, w, dec))
    def tune_pads(s):
        """the chord's notes, once all is written: each tuned to the bass under it and locked to its waves, and again when the bass moves on"""
        B = sorted((p, d, f, o) for b, p, d, f, o in s.f if b and f < 400)
        for p, d, n, w, dec in s.pads:
            s.log.append(('d', p, d, n)); cut = [p] + [q for q, _, _, _ in B if p < q < p + d] + [p + d]
            for x, y in zip(cut, cut[1:]):
                if y - x < .05: continue
                on = [e for e in B if e[0] <= x + .01 and e[0] + e[1] > x + .3]; g = lambda z, x=x: .02 + (w - .02) * np.exp(-(z + (x - p) * PIC) / dec)
                if on: _, _, f, o = on[-1]; i = round(12 * np.log2(hz(n) / f)); s.tone(s.d, x, y - x, f * just(i), g, o, .5)
                else: s.tone(s.d, x, y - x, snap(hz(n)), g)
def chord(c):
    """C, Am, G#7, Dj (with the great seventh) -> its notes, the root first"""
    k = 2 if c[1:2] == '#' else 1; r = 'C C# D D# E F F# G G# A A# B'.split().index(c[:k]); return [(r + i) % 12 for i in dict(m=(0, 3, 7), j=(0, 4, 7, 11)).get(c[k:], (0, 4, 7, 10) if c[k:] == '7' else (0, 4, 7))]
STD = 'C F C G Am C G G C F F C C G C C '                                               # the lullaby's chords, three steps each
MID = 'Am F Em C F G G G '
def drums(m, p, st, bars, pat):
    for b in range(bars):
        for i, c in enumerate(pat):
            q = p + (b * len(pat) + i) * st
            if c == 'K': m.kick(q)
            elif c == 'S': m.snare(q)
            elif c == 'H': m.hat(q)
def crickets(m, p, d):
    for i in range(int(d // 23)):
        for k in range(3): m.tone(m.a, p + i * 23 + 9 + k * 1.1, .45, snap(4400), .3)
def title(m, S):
    n = S['near']; e = S['eye']; d = S['dawn']; crickets(m, 0, n - 10); m.lines(M.LULL, M.LULB, 6, 5.9, 0, (.27, .05, .3), (.17, .04, .18), .09, ch=STD)
    q = n + 78; m.rumble(q, 30, 130, 60); m.noise(m.a, q + 1, 5, 900, 200, .6)
    for i, f in enumerate((2600, 3100, 2800, 3300)): m.slide(m.a, q + 2.5 + i * 2.2, 1.3, f, f * 1.3, .3)                                 # the bird has noticed
    m.tone(m.b, e, 74, lambda t: 49 + 2.5 * np.sin(t * 5.), lambda t: .12 + .1 * t); m.tone(m.a, e + 13, 11, lambda t: 70 + 420 * (t / .44) ** 2, lambda t: .12 + .3 * t); m.boom(e + 24, .7); m.lines('C#4 1 G4 1 C5 6', '', e + 27, 1.2, 0, (.45, .08, .3))
    m.slide(m.a, e + 36, 2, 700, 180, .4); m.slide(m.a, e + 39.5, 2, 180, 700, .4); m.tone(m.a, e + 52, 23, lambda t: 90 * 13 ** (t / (23 * PIC)), lambda t: .08 + .4 * t); m.noise(m.b, e + 58, 17, 300, 2400)
    # the name: all of the band
    st = 4.; m.lines(M.LULL + 'C5 2 G4 E4 2 G4 C5 6 ', '', d + 2, st, 0, (.36, .10, .26), sparkle=(0, 4, 7, 12, 7, 4), ch=STD + 'C G C C'); r = dict(C=36, F=41, G=43, Am=45); ch = 'C F C G Am C G G C F F C C G C C C G C C'.split()
    for i, c in enumerate(ch):                                                            # three steps a chord
        for k, (o, w) in enumerate(((0, .5), (12, .3), (7, .4))): m.tone(m.b, d + 2 + (i * 3 + k) * st, st * .92, snap(hz(r[c] + o)), lambda t, w=w: w - .25 * np.clip(t / .15, 0, 1))
    drums(m, d + 2, st, 9, 'KHHSHH'); m.boom(d, .9)
    for i in range(7): m.kick(d + 34 + i * 4 + 7, .8)
    for i in range(20): m.tone(m.a, d + 226 + i * 1.5, 1.5, snap(hz(60 + (0, 4, 7, 12, 16, 19, 24, 19, 16, 12)[i % 10])), .24 - .01 * i)
    m.crash(d + 226, 12); m.tone(m.b, d + 226, 34, snap(hz(36)), lambda t: .45 * np.exp(-t / .5) + .02)
PRE = 'C4 E4 G4 C5 E5|C4 D4 A4 D5 F5|B3 D4 G4 D5 F5|C4 E4 G4 C5 E5|C4 E4 A4 E5 A5|C4 D4 F#4 A4 D5|B3 D4 G4 D5 G5'
def mapmaker(m, S):
    st = 350 / 112.; q = 0
    for bar in PRE.split('|'):
        n = [k for k, _ in M.notes(bar)]
        for h in range(2):
            m.pluck(m.b, q, st * 1.02, n[0] - 12, .30, .12, .3); m.pluck(m.b, q + st, st * 7, n[1] - 12, .24, .05, .45)
            for i, k in enumerate((None, None, 2, 3, 4, 2, 3, 4)):
                if k: m.pluck(m.a, q + i * st, st * 1.0, n[k], .30, .06, .14)
            q += st * 8
    i0 = S['inking']; r = np.random.RandomState(2)
    for i in range(int(108 / 5)): m.noise(m.a, i0 + 8 + i * 5 + r.uniform(0, 2), .8, 5200, 3000, .8)                                      # the quill
    for k in (134, 148, 162): m.noise(m.a, i0 + k - 5, 1.6, 6500, 3500, .6); m.noise(m.a, i0 + k - 2.5, 1.6, 6500, 3500, .6); m.kick(i0 + k, 1.2)
    t = S['tear']; wipe(m, t, 74)
    for q, d in ((4, 10), (14, 9), (26, 9)):
        for i in range(int(d * 2)): m.noise(m.a, t + q + i * .5, .34, 2600 + 260 * i, 2000 + 200 * i, .5)
    m.lines('E5 2 C5 2 A4 2 F#4 2 E4 2 C4 2 A3 6', 'A2 6 F#2 6 D#2 6', t + 36, 2., 0, (.3, .05, .2))
    g = S['ridge']; m.lines('E4 2 G4 A4 3 | G4 2 E4 D4 3 | C5 2 A4 G4 3 | E4 D4 E4 C4 3 | C5 6', '', g, 4.45, 5, (.42, .10, .2), sparkle=(0, 4, 7, 4), ch='C F C G F C G C C C')
    for i, c in enumerate((36, 41, 36, 43, 41, 36, 43, 36, 36, 36)): [m.tone(m.b, g + (i * 3 + k) * 4.45, 4.0, snap(hz(c + 5 + o)), lambda t, w=w: w - .2 * np.clip(t / .15, 0, 1)) for k, (o, w) in enumerate(((0, .4), (12, .25), (7, .3)))]
    drums(m, g, 4.45, 4, 'KHHSHH'); m.crash(g + 24 * 4.45, 8)
def ages(m, S):
    for i in range(12): m.tone(m.a, 2 + i * 7.6, .5, snap(2300 if i % 2 else 1800), .5)                                                    # a clock
    m.noise(m.b, 8, 26, 500, 1800, .3); n = [0, 4, 8, 12, 16, 20, 24]
    for i in range(24): m.tone(m.a, 34 + i * 2, 1.9, snap(hz(60 + (0, 2, 4, 6, 8, 10)[i % 6] + 12 * (i // 6 % 3))), .16)
    m.tone(m.b, 34, 60, snap(hz(36)), lambda t: .3 * np.exp(-t / .7) + .03)
    a = [S['age%d' % i] for i in range(4)] + [S['end']]; T = lambda i, k: (a[i + 1] - a[i]) / k
    m.lines('G4 2 E4 2 D4 2 C4 2 D4 2 E4 2 G4 2 E4 2 D4 E4 D4 E4 G4 2 E4 2', 'C3 4 G3 2 E3 4 G3 2 C3 4 G3 2 E3 4 G3 2', a[0], T(0, 24), 5, (.36, .09, .27), (.28, .06, .27), .1, ch='C ' * 4, every=6)
    m.lines('A4 2 C5 4 D5 2 E5 3 F5 E5 2 D5 4 B4 2 G4 3 A4 ', '- 2 A2 2 E3 2 A3 2 A2 2 E3 2 A3 2 G2 2 D3 2 G3 2 G2 2 G3 2', a[1], T(1, 24), -2, (.42, .12, .22), (.34, .08, .2), sparkle=(0, 3, 7, 3), ch='Am ' * 7 + 'G ' * 5, every=2); drums(m, a[1], T(1, 24), 4, 'K.HSHH')
    m.lines('G#3 C#4 E4 ' * 4 + 'A3 C#4 E4 A3 D4 F#4 G#3 C4 F#4 G#3 C#4 E4', 'C#2 6 B1 6 A1 3 F#1 3 G#1 6', a[2], T(2, 24), 0, (.30, .06, .2), (.45, .10, .5)); m.pad(a[2], T(2, 24), 0, [chord(c) for c in 'C#m C#m C#m C#m A D G#7 C#m'.split()], 3); m.boom(a[2] + 21, .6)
    m.lines('- 2 F#5 2 A5 2 G5 2 F#5 2 C#5 2 B4 2 C#5 2 D5 2 A4 6', 'G2 2 B3 2 F#3 2 D2 2 A3 2 F#3 2 G2 2 B3 2 F#3 2 D2 6', a[3], T(3, 24), 0, (.32, .06, .45), (.28, .06, .35), .06, ch='Gj Dj Gj Dj', every=6)
    for i in range(4):
        m.noise(m.a, a[i], 9, 4200, 1500, .75); m.slide(m.b, a[i], 7, 1400, 200, .2)
    for p, f in ((30, 1700), (36, 1900), (78, 1500), (83, 1750)): m.tone(m.a, a[3] + p, 4, lambda t, f=f: f - 900 * t + 260 * np.sin(t * 34), .3)     # gulls
def deep(m, S):
    m.tone(m.b, 0, 38, snap(hz(35)), lambda t: .3 * np.exp(-t / .8) + .03); m.lines('F#4 2 B4 4 F#4 B4 F#4 6', '', 4, 2.4, -12, (.5, .2, .4)); q = 40.; tune = M.notes(M.KA) + M.notes(M.KB) + [(n + 12 if n else 0, l) for n, l in M.notes(M.KA)]; tot = sum(l for _, l in tune); i = 0; at = lambda k: 40 + 316 * (1 - (.5) ** (k / tot)) / .5         # twice as fast at the end
    for n, l in tune:
        p, e = at(i), at(i + l); v = i / tot; m.pluck(m.a, p, e - p, n, .24 + .24 * v, .05 + .08 * v, .10 + .05 * v); i += l
    bars = 'BXBD' + 'FYFY' + 'BXBD'
    for b, c in enumerate(bars):
        for k, x in enumerate(M.notes(M._b[c])):
            p, e = at(b * 8 + k), at(b * 8 + k + 1)
            if b >= 4 or k % 2 == 0: m.pluck(m.b, p, e - p, x[0], .2 + .25 * b / 12, .04, .10)
            if b >= 8 and k % 2 == 0: m.kick(p, .8)
            if b >= 8 and k % 4 == 2: m.snare(p)
    for k in range(14):                                                                   # picks: the picture's third part of 15
        p = 100 + k * 15; m.tone(m.a, p, .6, snap(3100), .4); m.tone(m.a, p + .6, .8, snap(2350), .18)
    m.boom(357, .8)
    for k in range(368 // 26, 480 // 26 + 1):                                             # the heart, with the picture's beat
        for o, w in ((26 * .10 - 1.2, 1.), (26 * .30 - 1.2, .7)):
            p = k * 26 + o
            if p > 366:
                for v in (m.a, m.b): m.tone(v, p, 4.6 * w + 1, lambda t: 36 + 58 * np.exp(-t / .045), lambda t, w=w: .5 * np.exp(-t / (.13 * w)) + .02)
    m.lines('B3 2 D4 2 F#4 8', '', 402, 4.4, -12, (.2, .03, .5))
def night(m, S):
    crickets(m, 0, 90); st = 166 / 42.; m.lines('G#3 C#4 E4 ' * 8 + 'A3 C#4 E4 ' * 2 + 'A3 D4 F#4 ' * 2 + 'G#3 C4 F#4 G#3 C#4 E4', 'C#3 12 B2 12 A2 6 F#2 6 G#2 6', 0, st, 0, (.26, .05, .22), (.30, .06, .6)); m.pad(0, st, 0, [chord(c) for c in 'C#m C#m C#m C#m C#m C#m C#m C#m A A D D G#7 C#m'.split()], 3); b = S['bed']; r = np.random.RandomState(6)
    for i in range(26): m.noise(m.a, b + r.uniform(0, 60), .25, 5000, 3000)                                                                 # the fire
    q = b + 62; wipe(m, q); m.rumble(q, 38, 190, 70); m.noise(m.a, q, 20, 1500, 300, .5); m.slide(m.a, q + 14, 11, 1900, 500, .3); m.noise(m.a, q + 26, 5, 8000, 3500, .6)
    for i, f in enumerate((2900, 2300, 3400, 2600)): m.tone(m.a, q + 27 + i * 2.1, 1.2, snap(f), .25)
    m.lines('C#4 1 G4 1 C#5 3', '', q + 40, 1.6, 0, (.4, .06, .2)); s = S['stir']; m.rumble(s, 34, 80, 150); m.slide(m.a, s + 8, 24, 60, 170, .35)
    for i in range(12): m.noise(m.a, s + 40 + i * 3.45, 2.3, 2600 if i % 2 else 1900, 1200, .5)                                              # scratch, scratch
    m.lines('B2 2 F#2 2 B2 2 D3 2 F#3 1 F3 1 F#3 4', '', s + 40, 2.9, 0, (.4, .1, .2)) if 0 else m.lines('', 'B2 F#2 B2 F#2 D3 A2 D3 A2 F#2 C#3 F#2 C#3 B2 2', s + 40, 2.9, 0, bass=(.42, .1, .12)); m.slide(m.a, s + 84, 21, 170, 55, .35); m.rumble(s + 84, 20, 150, 70); m.boom(s + 105, .7)
    l = S['leaves']; crickets(m, l + 6, 100); m.lines('E4 2 G4 A4 3 | G4 2 E4 D4 3 | C4 2 D4 E4 2 D4 | C4 7', 'C3 G3 C4 F2 C3 A3 C3 G3 C4 G2 D3 B3 A2 E3 C4 G2 D3 B3 C3 G3 C4 C3 4', l + 6, 4.9, 0, (.28, .04, .35), (.15, .03, .2), ch='C F C G Am G C C C', echo=.08)
    for i in range(12): m.noise(m.a, l + 5 + i * 10.47, .5, 1700, 900, .5)                                                                     # his steps
# ---------------------------------------------------------------- the turning points, and the endings
AIR = (.32, .06, .3); SOFT = (.26, .04, .34); BASS = (.34, .06, .22); ORGAN = (.5, .22, .5)
def wipe(m, p, d=1e9):
    i, j = np.searchsorted(m.t, (p * PIC, (p + d) * PIC)); [getattr(m, v).__setitem__(slice(i, j), 0) for v in m.V]
def peal(m, p, n, d=14, g=1.):
    """a bell: its note, and the one that does not quite belong to it"""
    m.tone(m.a, p, d, snap(hz(n + 15)), lambda t: .03 + .47 * g * np.exp(-t / .17)); m.tone(m.b, p, d, snap(hz(n)), lambda t: .03 + .45 * g * np.exp(-t / .34)); m.noise(m.a, p, .5, 6000, 3500)
def wind(m, v, p, d, lo, hi, up): m.noise(v, p, d / 2, lo, hi) if up else m.noise(v, p, d, hi, lo, .7)
def waves(m, p, d, per=62):
    for i in range(int(d // per) + 1): m.noise(m.b, p + i * per, min(per * .8, max(1, d - i * per)), 2600, 260, .85)
def oom(m, p, st, ch, w=.4, up=12):
    """a waltz: a low note and two high ones for each chord"""
    r = dict(C=36, F=41, G=43, A=45, D=38, E=40, B=47)
    for i, c in enumerate(ch.split()):
        q = r[c[0]]; t = 3 if c[1:] == 'm' else 4
        for k, (o, z) in enumerate(((0, w), (up + 7, w * .5), (up + t, w * .5))): m.pluck(m.b, p + (i * 3 + k) * st, st, q + o, z, .03, .12)
def glass(m, S):
    for i in range(3): m.noise(m.a, 5 + i * 15, 2.4, 2600, 700, .7); m.noise(m.b, 5 + i * 15, 1.6, 1100, 400); m.noise(m.a, 10 + i * 15, 4, 5200, 1500, .3)
    peal(m, 41, 60, 6, .6)
    for i in range(29): m.tone(m.a, 45 + i * 2, 1.9, snap(hz(60 + (0, 4, 7, 11, 12, 16)[i % 6] + (0, 2, 5, 7, 12)[min(4, i // 6)])), .18 + .006 * i)
    m.lines('', 'C3 6 D3 6 F3 6 G3 6 C4 6', 45, 2., bass=AIR); l = S['lapse']; p = l + 2.; i = 0; ch = (57, 53, 48, 55, 57, 50, 52, 45); end = l + 108         # the years: quicker and quicker, and then slower
    while p < end:
        q = (p - l - 2) / 106; st = 3.4 - 2.0 * np.sin(np.pi * q); c = ch[min(7, int(q * 8))]; mi = c in (57, 50, 52, 45); k = (0, 3 if mi else 4, 7, 12, 7, 3 if mi else 4)[i % 6]
        m.pluck(m.a, p, st, c + 12 + k, .36, .05, .12); i % 3 == 0 and m.pluck(m.b, p, st * 3, c - 12 + (7 if i % 6 else 0), .4, .06, .16); i % 6 == 3 and m.hat(p); p += st; i += 1
    m.tone(m.b, end, 28, lambda t: 55 + 2 * np.sin(t * 5), lambda t: .12 + .1 * t); m.tone(m.a, l + 104, 10, lambda t: 80 + 300 * t, .3); peal(m, l + 116, 45, 20, .8)
def eyes(m, S):
    for i in range(5): peal(m, 7.5 + i * 15, 57 if i % 2 else 60, 14.4)
    l = S['lids']; q = l + 2.; n = M.notes(M.LULL)[:22]                                 # the lullaby, slower and slower
    for i, (k, d) in enumerate(n):
        st = 4.1 + .16 * i; q + d * st < l + 116 and k and m.pluck(m.a, q, d * st, k - 5, .34 - .008 * i, .05, .3); q += d * st
    for i, c in enumerate((43, 48, 43, 38, 43, 40)): m.pluck(m.b, l + 2 + i * 18, 18, c - (0 if i < 5 else 2), .32, .05, .4)
    m.slide(m.b, l + 104, 12, 98, 60, .3); m.noise(m.a, l + 116, 46, 3000, 240, .85); m.tone(m.b, l + 116, 44, lambda t: 62 - 9 * t, lambda t: .3 * np.exp(-t / .9) + .02)
def ear(m, S):
    m.lines('E4 2 G4 A4 3 | G4 2 E4 D4 3 | E5 2 G5 A5 3 | G5 2 E5 D5 3', 'C3 G3 C4 F2 C3 A3 C3 G3 C4 G2 D3 B3 C3 G3 C4 F2 C3 A3 C3 G3 C4 G2 D3 B3', 2, 3.3, 0, (.38, .08, .18), BASS, .12, ch='C F C G C F C G'); c = S['crown']; st = 3.1
    m.lines('G4 | C5 C5 D5 E5 C5 | G5 3 E5 F5 | G5 F5 E5 D5 E5 F5 | E5 2 D5 2 G4 | C5 C5 D5 E5 C5 | A5 3 G5 F5 | E5 F5 D5 2 D5 2 | C5 8'.replace(' |', ''), '', c + 8, st, 0, (.5, .16, .2), sparkle=(0, 7, 4, 7))
    for i, x in enumerate((36, 43, 36, 43, 41, 43, 36, 43, 36, 36, 36)): [m.tone(m.b, c + 8 + st + (i * 4 + k) * st, st * .9, snap(hz(x + o)), .42 - .12 * k) for k, o in enumerate((0, 12, 7, 12)) if 8 + st + (i * 4 + k + 1) * st < 128]
    drums(m, c + 8 + st, st, 4, 'KHSHKHSS')
    for t0 in (0, .14, .22, .30, .38): m.boom(c + 12 + 84 * (t0 + .42), .35)
def lung(m, S):
    m.lines('', 'C2 4 G2 4 C2 4', 0, 2.2, bass=ORGAN); m.noise(m.a, 26, 34, 420, 2600); m.noise(m.a, 60, 32, 2600, 5200); m.tone(m.b, 28, 64, lambda t: 55 * 2 ** (t / 2.56), lambda t: .2 + .1 * t); wipe(m, 92, 8)
    m.boom(100, .8); m.noise(m.a, 106, 40, 5600, 500, .8)
    for i in range(3): m.tone(m.b, 103 + i * 7, 6.6, lambda t, i=i: 500 + 180 * i + 1500 * t - 3400 * t * t + 60 * np.sin(t * 50), .35)
    m.lines('A3 2 B3 C4 3 | B3 2 G3 E3 3 | A3 2 G3 E3 2 D3 | G3 5', 'F2 C3 A3 E2 B2 G3 F2 C3 A3 G2 D3 B3 G2 4', 130, 4.4, 0, (.42, .10, .35), BASS)
def heart(m, S):
    n = 85.; f = np.arange(0, 85, .05); q = f * (1 - .33 * f / n)
    for k in range(4):
        for o, w in ((2.6, 1.), (7.8, .7)):
            p = f[min(len(f) - 1, np.searchsorted(q, k * 26 + o - 1.2))]
            if p < 80:
                for v in (m.a, m.b): m.tone(v, p, 4.6 * w + 1, lambda t: 36 + 58 * np.exp(-t / .045), lambda t, w=w: .5 * np.exp(-t / (.13 * w)) + .02)
    for k, (p, x) in enumerate(((16, 'E4 2 G4 A4 3'), (44, 'G4 2 E4 D4 3'), (68, 'C4 4'))): m.lines(x, '', p, 3.6, 0, (.24, .03, .35))
    l = S['fall']; m.lines('A#3 4 A#3 3 A#3 A#3 4 C#4 3 C4 C4 3 A#3 A#3 3 A3 A#3 6', 'A#1 4 C#2 4 ' * 4 + 'A#1 6', l + 4, 3.5, 0, (.5, .14, .35), (.5, .10, .3)); r = np.random.RandomState(3)
    for i in range(16): m.noise(m.a, l + 26 + i * 4.4 + r.uniform(0, 2), 2.6, 1500 + 160 * (i % 5), 300, .7)
    m.boom(l + 60, .8); m.boom(l + 92, .9); m.noise(m.a, l + 126, 16, 900, 300, .8)
def hand(m, S):
    waves(m, 0, 186); tune = 'C5 C5 C5 D5 E5 2 D5 2 C5 E5 D5 D5 C5 4 '; m.lines(tune + 'C5 C5 C5 D5 E5 2 D5 2 C5 E5 D5 D5 C5 6', '', 8, 5.1, -2, (.26, .03, .34), echo=.08)
    for i, c in enumerate((46, 53, 46, 53, 46, 53, 46, 41, 46)): m.pluck(m.b, 8 + i * 20.4, 9.6, c, .34, .04, .4)
    for i in range(3): m.slide(m.b, 26 + i * 13, 8, 58 + 8 * i, 70 + 8 * i, .3); m.slide(m.b, 112 + i * 11, 7, 86 - 8 * i, 70 - 8 * i, .3)
def dream(m, S):
    m.lines('G5 E5 G5 2 F#5 2 D#5 2 E5 2 D5 D5 D5 2 C#5 C#5 C#5 2 C5 C5 C5 2 B4 E5 C5 E5 B4 4 | G5 E5 G5 2 F#5 2 D#5 2 E5 2 D5 D5 D5 2'.replace(' |', ''), 'E3 B3 ' * 4 + 'A#3 E4 A3 D#4 G3 E4 F#3 D#4 E3 B3 E3 B3 E3 2 ' + 'E3 B3 ' * 4 + 'E3 B3', 6, 2.45, 0, (.3, .02, .13), (.24, .02, .1), .08)
    for i in range(16): m.tone(m.a, 126 + i * 2, 1.9, snap(hz(64 + (0, 4, 7, 12)[i % 4] + 3 * (i // 4))), .2 + .015 * i)
    m.crash(156, 9); b = S['brow']; m.lines('E4 2 G4 A4 3 | G4 2 E4 D4 3', '', b + 12, 4.7, 0, (.4, .08, .4), echo=.08); m.lines('', 'C3 6 G2 6', b + 12, 4.7, bass=SOFT); crickets(m, b + 66, 24)
def sleep(m, S):
    m.lines(M.LULL, M.LULB, 6, 4.75, 0, (.42, .10, .4), (.26, .04, .25), ch=STD); h = S['years']; wipe(m, h); st = 150 / 48.; crickets(m, 0, 6)
    m.lines(M.LULL.replace('C4 5 -', 'C4 6'), '', h, st, 12, (.36, .06, .16), sparkle=(0, 4, 7, 4), ch=STD); oom(m, h, st, 'C F C G Am C G G C F F C C G C C', .46); drums(m, h, st, 15, 'K.HS.H')
    l = S['last']; m.lines('E4 2 D4 D4 2 E4 | C4 8', 'C3 3 G2 3 C3 8', l + 2, 5.2, 0, SOFT, SOFT, .08)
    for i in range(1): m.tone(m.b, l + 76, 7, lambda t: 50 + 26 * t, lambda t: .14 + .2 * t); m.noise(m.a, l + 84, 9, 1200, 300, .8)
def gently(m, S):
    n = M.notes(M.LULL)[::-1]; q = 6.                                                    # backwards, softly
    for k, d in n:
        if q + d * 5 < 232: k and m.pluck(m.a, q, d * 5., k, .3, .05, .34)
        q += d * 5.
    for i, c in enumerate((48, 48, 43, 48, 48, 41, 41, 48, 43, 43, 48, 45, 43, 48, 41)): m.pluck(m.b, 6 + i * 15, 14.6, c - 12 * (i > 6), .3, .05, .35)
    r = S['rise']; m.rumble(r + 8, 30, 90, 150); m.slide(m.b, r + 70, 40, 60, 98, .35); o = S['over']; wipe(m, o - 3)
    m.lines('C4 - E4 - G4 - E4 - F4 - D4 - B3 - G3 - C4 - E4 - G4 - C5 - B4 G4 D4 G4 C4 2', '', o + 6, 3.9, 0, (.4, .04, .08)); m.lines('', '- C3 - C3 - G2 - G2 - C3 - C3 - G2 - G2 - C3 - C3 - G2 - G2', o + 6, 3.9, bass=(.4, .04, .08))
    for p, g in ((0, .7), (78, 1.)): wipe(m, o + p, 4); m.kick(o + p, 2.2); m.boom(o + p + 3.5, .35 * g)
    m.lines('D4 G4 A4 B4 D5 G5 2', 'G2 2 D3 2 G3 3', o + 130, 4.1, 0, AIR, SOFT)                  # and on
    s = S['sea']; st = 5.4; m.lines('E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4 2 D4 2 E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 D4 2 C4 4', '', s, st, 7, (.36, .10, .26), sparkle=(0, 4, 7, 4), ch='C G ' * 7 + 'G C', every=2)
    for i, c in enumerate((43, 38, 43, 38, 43, 38, 43, 38, 43, 38, 43, 38, 43, 38, 38, 43)): [m.tone(m.b, s + (i * 2 + k) * st, st * .92, snap(hz(c + x)), .44 - .14 * k) for k, x in enumerate((0, 12))]
    drums(m, s, st / 2, 7, 'K.H.S.HH'); i = S['island']; wipe(m, i); wipe(m, i - .5); m.lines('D5 6 B4 2 G4 8', '', i, 4., 0, (.4, .05, .4), echo=.08); waves(m, i, 76, 40)
def badly(m, S):
    for i in range(6): peal(m, i * 7.5, 58 if i % 2 else 64, 7.2)
    g = S['glare']; m.tone(m.a, g, 11, lambda t: 60 + 900 * t * t, .3); m.tone(m.b, g, 11, 41, .3); m.boom(g + 11, 1.)
    for i in range(10): m.tone(m.a, g + 26 + i * 4.6, 2.2, snap(hz((62, 68)[i % 2])), .42); m.tone(m.b, g + 26 + i * 4.6, 4.2, snap(hz(38 - i // 3)), .44)
    w = S['wrath']; m.lines('F4 2 E4 2 F4 2 D4 2 E4 2 C4 2 D4 2 D4 2', 'D2 ' * 4 + 'A1 A1 D2 D2 C2 C2 A1 A1 D2 D2 D2 D2', w, 2.8, 0, (.5, .22, .3), (.5, .16, .12)); drums(m, w, 2.8, 2, 'KHSHKKSH')
    m.tone(m.b, w + 46, 52, lambda t: 74 - 13 * t + 7 * np.sin(t * 61), .5); m.noise(m.a, w + 46, 52, 900, 360, .5)                                             # it roars
    m.lines('F4 F4 E4 D4 C4 E4 F4 E4 D4 4', 'D2 D2 A1 A1 D2 D2 A1 A1 D2 4', w + 100, 3.6, 0, (.5, .22, .3), (.5, .16, .12)); drums(m, w + 100, 3.6, 1, 'K.S.K.SS'); wipe(m, w + 145); m.boom(w + 146, 1.4); m.kick(w + 146, 2)
    for i in range(3): m.kick(w + 166 + i * 11, 2 - .4 * i)
    a = S['after']; r = np.random.RandomState(4); [m.noise(m.a, a + r.uniform(0, 78), .5, 6000, 4000) for i in range(70)]; m.lines('', 'E3 2 G3 G#3 3 G3 2 D#3 D3 3 C3 5', a + 2, 4.6, 0, bass=(.42, .08, .4))
# ---------------------------------------------------------------- the flights over the land: the lullaby in each age.  480 pictures each
LMIN = 'A4 2 C5 D5 3 C5 2 A4 G4 3 F4 2 G4 A4 2 C5 G4 6 A4 2 C5 D5 3 F5 2 D5 C5 3 A4 2 G#4 G#4 2 B4 A4 6 '         # the same tune, its third gone flat
def arps(m, p, st, bars, w=.34, w1=.05, dec=.14, tr=0):
    """a bar of six steps for each chord: low, fifth, third, octave, third, fifth"""
    r = dict(C=36, D=38, E=40, F=41, G=43, A=45, B=47)
    for i, c in enumerate(bars.split()):
        t = 3 if c[1:2] == 'm' else 4
        for k, o in enumerate((0, 7, 12 + t, 12, 12 + t, 7)): m.pluck(m.b, p + (i * 6 + k) * st, st, r[c[0]] + o + tr, w if k == 0 else w * .62, w1, dec)
def green(m, S):
    st = 4.5; q = 28; half = M.LULL.split('|'); first, second = ' '.join(half[:4]), ' '.join(half[4:])
    for i in range(3): [m.tone(m.a, 4 + i * 8 + k * 1.3, 1, snap(f), .5) for k, f in enumerate((2700, 3300, 2900))]                         # a bird; and then a bigger one
    m.lines(first, '', q, st, 5, (.36, .07, .26), echo=.09, ch='C C Am G', every=6); arps(m, q, st, 'C C Am G', .28, .04, .16, 5)
    for i in range(6): m.noise(m.a, 40 + i * 4, 1.6, 1500 + 200 * i, 500, .7)                                                               # its wings
    q += 24 * st; m.lines(M.LMID.replace('|', ' '), '', q, st, 5, (.42, .11, .24), sparkle=(0, 4, 7, 4), ch='Am Em Am G', every=6); arps(m, q, st, 'Am Em Am G', .44, .06, .14, 5); drums(m, q, st, 4, 'K.HSHH')
    q += 24 * st; m.lines(M.LULL.replace('C4 5 -', 'C4 6'), '', q, st, 5, (.46, .15, .28), sparkle=(0, 4, 7, 7, 4, 0), ch='C C Am G C F G C', every=6); arps(m, q, st, 'C C Am G C F G C', .46, .07, .15, 5); drums(m, q, st, 6, 'K.HSHH'); m.crash(q, 7)
    q += 48 * st; [m.tone(m.a, q + i * 2, 1.9, snap(hz(65 + (0, 4, 7, 12, 16, 19)[i % 6])), .22 - .02 * i) for i in range(8)]; m.pluck(m.b, q, 20, 41, .4, .02, .4)
def grey(m, S):
    st = 5.; q = 10; m.lines(LMIN, '', q, st, 0, (.42, .10, .30), echo=.07, ch='Am Am F G Am Dm E Am', every=6); arps(m, q, st, 'Am Am F G Am Dm E Am', .40, .07, .18); drums(m, q + 60, st, 6, 'K..H.H')
    q += 48 * st; m.lines('E5 2 D5 C5 3 D5 2 C5 B4 3', '', q, st, 0, (.44, .12, .28), sparkle=(0, 3, 7, 3), ch='Am E', every=6); arps(m, q, st, 'Am E', .46, .08, .16); drums(m, q, st, 2, 'K.HSHH'); q += 60                      # up the neck
    for i in range(3): peal(m, q + 6 + i * 25, (57, 56, 53)[i], 22, .8)
    k = 392; m.boom(k, .8)                                                                 # it has seen us
    p = k + 7.; g = 13.
    while p < 474:
        for v in (m.a, m.b): m.tone(v, p, 4.4, lambda t: 38 + 64 * np.exp(-t / .045), lambda t: .5 * np.exp(-t / .12) + .02)
        m.tone(m.a, p + 4.6, max(.5, min(g - 5, 478 - p - 4.6)), snap(hz(57 + 6 * ((p - k) // 26))), lambda t: .1 + .3 * t); p += g; g = max(6.5, g * .87)
def crown(m, S):
    st = 3.; tr = 2
    for i in range(4): m.tone(m.a, i * 6 + .5, 1.6, snap(2700), .4); m.tone(m.a, i * 6 + 2.1, 1.4, snap(3400), .16); m.kick(i * 6 + .5, .9); m.hat(i * 6 + 3.5)               # masons
    q = 24.; jig = M.LULL.replace('C4 5 -', 'C4 3 E4 G4 C5').replace('D4 5 -', 'D4 3 G4 A4 B4')
    m.lines(jig, '', q, st, tr, (.44, .14, .16), echo=.12, ch=STD); oomp = lambda q, ch, w: [m.pluck(m.b, q + (i * 3 + k) * st, st * .95, dict(C=36, F=41, G=43, A=45, E=40)[c[0]] + o + tr, z, .04, .10) for i, c in enumerate(ch.split()) for k, (o, z) in enumerate(((0, w), (12, w * .6), (7, w * .7)))]
    oomp(q, 'C F C G Am C G G C F F C C G C C', .46); drums(m, q, st, 8, 'K.HSHH'); q += 48 * st
    m.lines(M.LMID.replace('|', ' ').replace('G4 5 -', 'G4 2 A4 B4 C5 D5'), '', q, st, tr, (.44, .15, .2), sparkle=(0, 7, 4, 7), ch=MID); oomp(q, 'Am F Em C F G G G', .5); drums(m, q, st, 4, 'KHHSHS'); q += 24 * st
    m.lines(jig, '', q, st, tr + 5, (.44, .16, .2), sparkle=(0, 4, 7, 12), ch=STD); r = 'C F C G Am C G G C F F C C G C C'; [m.pluck(m.b, q + (i * 3 + k) * st, st * .95, dict(C=41, F=46, G=48, A=50)[c[0]] - 12 * (c[0] in 'GA') + o + tr, z, .05, .11) for i, c in enumerate(r.split()) for k, (o, z) in enumerate(((0, .5), (12, .3), (7, .36)))]; drums(m, q, st, 8, 'K.HSHH'); m.crash(q, 6); q += 48 * st
    m.lines(' '.join(M.LULL.split('|')[4:]).replace('C4 5 -', 'C5 6'), '', q, st, tr + 5, (.44, .17, .24), sparkle=(0, 4, 7, 4), ch='C F F C C G C C'); [m.pluck(m.b, q + (i * 3 + k) * st, st * .95, b + o + tr, z, .05, .11) for i, b in enumerate((41, 46, 46, 41, 41, 36, 41, 41)) for k, (o, z) in enumerate(((0, .5), (12, .3), (7, .36)))]; drums(m, q, st, 4, 'KHSKHS'); q += 24 * st
    m.boom(q, .3); [m.tone(m.a, q + 2 + i * 1.5, 1.4, snap(hz(67 + (0, 4, 7, 12)[i % 4] + 12 * (i // 8))), .3 - .015 * i) for i in range(14)]; m.pluck(m.b, q + 4, 18, 43, .45, .03, .3)
def gone(m, S):
    st = 5.; q = 14; waves(m, 0, 60, 34)
    for p, f in ((6, 1800), (30, 2000), (66, 1650)): m.tone(m.a, p, 4, lambda t, f=f: f - 900 * t + 260 * np.sin(t * 34), .3)                # gulls
    wipe(m, 74); q = 74.; ch = ((36, 43, 52, 59), (41, 48, 57, 64)); tune = ('E5 2 G5 A5 3', 'G5 2 E5 D5 3', '- 6', 'E5 2 G5 A5 3', 'C6 2 A5 G5 3', '- 6', 'B4 2 D5 C5 3', 'B4 2 G4 E4 3', 'E5 2 D5 D5 2 E5', 'C5 6')
    for i, x in enumerate(tune):                                                          # a waltz, and what is left of the tune
        b = ch[i % 2] if i < 8 else ((43, 50, 53, 59), (36, 43, 52, 55))[i - 8]
        for k, (n, w) in enumerate(((0, .36), (1, .2), (2, .22), (3, .2), (2, .18), (1, .16))): m.pluck(m.b, q + (i * 6 + k) * st, st, b[n], w * 1.15, .05, .22)
        m.lines(x, '', q + i * 6 * st, st, 0, (.38, .07, .34), echo=.1)
    q += 60 * st; crickets(m, q + 8, 70); m.lines('G4 2 E4 D4 3 C4 6', '', q + 18, st * 1.2, 0, (.3, .04, .5), echo=.08); m.lines('', 'C3 2 G3 E3 3 C3 6', q + 18, st * 1.2, bass=(.3, .04, .5))
# ---------------------------------------------------------------- the bird's flights (scenes8): 150 pictures, and all of the lullaby at a gallop
def _ride(m, tune, ch, st, tr, lead, bars, pat, w, fin):
    for i in range(7): m.noise(m.a, 1 + i * 2.9, 1.5, 1300 + 260 * i, 460, .7)                                                              # its wings take hold of the air
    q = 3.; m.lines(tune, '', q, st, tr, lead, echo=.08, ch=ch)
    for i, c in enumerate(ch.split()):
        for k, (o, z) in enumerate(((0, w), (12, w * .55), (7, w * .65))): m.pluck(m.b, q + (i * 3 + k) * st, st * .95, dict(C=36, F=41, G=43, A=45, E=40, D=38)[c[0]] + o + (tr if tr < 6 else tr - 12), z, .05, .11)
    drums(m, q + 12 * st, st, bars, pat); m.crash(q + 12 * st, 5); m.pluck(m.b, 143, 6, fin, .4, .03, .25)
def ride_green(m, S): _ride(m, M.LULL.replace('C4 5 -', 'C5 6'), STD, 2.9, 5, (.44, .13, .18), 5, 'K.HSHH', .46, 41)
def ride_crown(m, S): _ride(m, M.LULL.replace('C4 5 -', 'C4 3 E4 G4 C5').replace('D4 5 -', 'D4 3 G4 A4 B4'), STD, 2.9, 2, (.44, .14, .15), 10, 'KHS', .46, 38)
def ride_grey(m, S): _ride(m, LMIN, 'Am Am Am C F F G G Am Am Dm Dm E E Am Am', 2.9, 0, (.44, .13, .18), 5, 'K..K.H', .46, 33 + 12)
def ride_gone(m, S): _ride(m, M.LULL.replace('C4 5 -', 'C4 6'), 'Am F Am G Am F G G Am F Am F C G C C', 2.9, 0, (.34, .07, .30), 5, 'K.....', .36, 36)
def voices(m, S):
    """the sound test's film (scenes7): each channel alone with the same four bars, the others cut out of them; then everybody"""
    import scenes7 as V; kit = lambda q, bars: drums(m, q, V.ST, bars * 3 // 4, V.DRUMS)
    for i in range(6): q = V.FIRST + i * V.SLOT; m.lines(V.PHRASE, M.arp(V.CHORDS), q, V.ST, 0, (.40, .12, .30), (.38, .08, .26), sparkle=(0, 4, 7, 12, 7, 4), ch=V.CHORDS); kit(q, 4)
    m.pads = [(p, d, n, .24, dec) for p, d, n, _, dec in m.pads]; m.tune_pads(); m.pads = []; at = m.t / PIC
    for i, vs in enumerate(((m.a,), (m.c,), (m.e,), (m.d,), (m.b,), (m.ka, m.kb))):
        for v in vs: v[(at < V.FIRST + i * V.SLOT) | (at >= V.FIRST + (i + 1) * V.SLOT)] = 0
    m.lines(M.LULL, M.LULB, V.ALL, V.ST, 0, (.40, .12, .28), (.34, .06, .24), sparkle=(0, 4, 7, 12, 7, 4), ch=STD); kit(V.ALL, 16)
def weave(vs):
    """on and off for each voice -> on and off for their line.  Every look that a voice is on wants its own look on the line, as near as can be to its own: where they crowd they make room to both sides
    (least squares: a run of them stands about the middle of where they wanted to be, so what is off is far above the notes).  What would end up more than 12 looks away is left out: that is under a bang"""
    n = sum((v > 0).astype(np.int8) for v in vs); o = (n == 1).astype(np.int8); L = len(n); two = np.flatnonzero(n > 1)
    if not len(two): return o
    c = np.concatenate([[0], np.cumsum(n - 1)]); lo = 0; N = n.tolist(); two = two.tolist()          # c: looks wanted less looks there are
    k = 0
    while k < len(two):
        a = two[k]; b = min(L, two[k] + 1)                                               # a stretch wide enough: as many free looks to each side as there are too many
        while True:
            x = int(c[b] - c[a]); far = k + 1 < len(two) and two[k + 1] <= b + x + 2
            if far: k += 1; b = two[k] + 1; continue
            a2 = a
            while a2 > lo and c[b] - c[a2] > -x - 2 and a - a2 < 400: a2 -= 1
            b2 = b
            while b2 < L and c[b2] - c[b] > -x - 2 and b2 - b < 400: b2 += 1
            if k + 1 < len(two) and two[k + 1] < b2: k += 1; b = two[k] + 1; continue
            break
        k += 1; st = []; idx = 0                                                          # pool adjacent violators
        for p in range(a2, b2):
            for _ in range(N[p]):
                m, w = p - idx, 1; idx += 1
                while st and st[-1][0] * w >= m * st[-1][1]: q, u = st.pop(); m += q; w += u
                st.append((m, w))
        P = [p for p in range(a2, b2) for _ in range(N[p])]; o[a2:b2] = 0; idx = 0
        for m, w in st:
            y = int(np.floor(m / w + .5))
            for _ in range(w):
                x = y + idx
                if 0 <= x < L and abs(x - P[idx]) <= 12: o[x] = 1
                idx += 1
        lo = b2
    return o
def thin(v, f=.35):
    """each pulse, only its middle: narrow ones seldom meet"""
    d = np.diff(np.concatenate([[0], (v > 0).view(np.int8), [0]])); a = np.flatnonzero(d == 1); n = np.flatnonzero(d == -1) - a; k = np.maximum(1, np.round(n * f)).astype(int); a = a + (n - k) // 2
    e = np.zeros(len(v) + 1, np.int32); np.add.at(e, a, 1); np.add.at(e, a + k, -1); return np.cumsum(e)[:-1] - .5
def one_line(m, t):
    """the cassette output: a VZ300 has only latch bit 2 there, so all must go on one line that is on or off.  The tune, the bass and the chord, their pulses made thin (five voices as wide as the speaker's rasp as loud as they play:
    measured); a drum has the line to itself for a tenth of a second, and for longer where nothing else plays"""
    y = weave((thin(m.a), thin(m.b), thin(m.d))); on = (m.ka != 0) | (m.kb != 0); s = np.flatnonzero(np.diff(np.concatenate([[0], on.view(np.int8)])) == 1)
    if len(s): at = np.where(on, t - t[s[np.clip(np.searchsorted(s, np.arange(len(t)), 'right') - 1, 0, len(s) - 1)]], 1e9); on &= (at < 2.5 * PIC) | ((m.a == 0) & (m.b == 0) & (m.d == 0)); y = np.where(on, (np.maximum(m.ka, m.kb) > 0).astype(np.int8), y)
    return y
def render(name, shots, t, meant=False):
    """-> line A + 2 x line B + 4 x the one line of the cassette output, which has every voice, at the times t (seconds); meant: instead, each line as the plain sum of its voices, which no line can play"""
    S = {}; n = 0
    for f, c in shots: S[f.__name__] = n; n += c
    S['end'] = n; m = Mix(t); globals()[name](m, S); m.tune_pads()
    if meant: return [sum((v > 0).astype(np.float32) for v in q) * ((t >= .04) & (t <= n * PIC - .06)) for q in ((m.a, m.c, m.e, m.ka), (m.b, m.d, m.kb))]
    y = weave((m.a, m.c, m.e, m.ka)) + 2 * weave((m.b, m.d, m.kb)) + 4 * one_line(m, t); y[(t < .04) | (t > n * PIC - .06)] = 0; render.log = m.log; return y.astype(np.int8)
def speaker(y): return (y & 1).astype(np.int8) - (y >> 1 & 1)
def cassette(y): return (y >> 2).astype(np.int8)
def socket(f): return 1 / np.sqrt(1 + (f / 2950.) ** 2)                                   # what a VZ300's socket leaves of a tone of f: 10K, then 470 ohms and 0.12 uF to ground (a VZ200 has no such thing)
SIGN = dict(speaker=-1, cassette=1)
