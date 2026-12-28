"""The sound of the films.  The speaker can only play -1, 0 and +1, and rounding a smooth mix to that leaves a shrill fizz: so nothing here is rounded (FOX FORCE FIVE's way, by way of
TORWAKE).  Two voices of +-1/2 add up to exactly what the speaker plays; loudness is a pulse's width; bangs are slow random steps.  Times are in pictures (25 a second).   py tools/cine.py measures it"""
import functools, numpy as np, songs as M, kernel as K
CPU = 3546900.; PIC = K.PACKET / CPU; FS = CPU / 114.
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def snap(f): n = FS / f; return FS / (round(n * 2) / 2 if n < 80 else round(n))        # whole steps of the speaker: no inharmonic whine
def rnd(k): k = (k.astype(np.int64) * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; return (k >> 13 & 1) - .5
class Mix:
    def __init__(s, t): s.t = t; s.a, s.b, s.c, s.d = (np.zeros(len(t)) for _ in range(4))       # c, d: the harmony, see soft
    def cut(s, p, d): i, j = np.searchsorted(s.t, (p * PIC, (p + d) * PIC)); return slice(i, j), s.t[i:j] - p * PIC
    def tone(s, v, p, d, f, duty):
        """from picture p, d pictures long.  f, duty: numbers, or functions of the seconds since the start"""
        c, q = s.cut(p, d)
        if not len(q): return
        if callable(f): g = np.linspace(0, d * PIC, 400); h = f(g); ph = np.interp(q, g, np.concatenate([[0], np.cumsum((h[1:] + h[:-1]) / 2 * np.diff(g))]))
        else: ph = q * f
        v[c] = np.where(ph % 1 < (duty(q) if callable(duty) else duty), .5, -.5)
    def noise(s, v, p, d, c0, c1, thin=None):
        """random steps, c0 a second falling to c1"""
        c, q = s.cut(p, d); D = d * PIC; c1 = min(c1, c0 * .999); k = c0 * D / np.log(c0 / c1) * (1 - (c1 / c0) ** (q / D)); y = rnd(np.floor(k) + int(p * 40) * 977); v[c] = np.where((k % 1) < np.clip(1 - thin * q / D, .12, 1), y, -.5) if thin else y
    # ---- two more voices.  Most of the time the first two stand at -1 or 0 (their pulses are narrow), and there a pulse of 0 or +1 still fits exactly: so these are pulses of at most an
    # eighth of a wave, and only where all are up at once something is left out (render measures how much: it must lie 12 dB and more under the whole)
    def soft(s, v, p, d, n, w0=.11, w1=.03, dec=.2, swell=False):
        c, q = s.cut(p, d)
        if len(q): D = d * PIC; w = w1 + (w0 - w1) * (np.sin(np.clip(q / D, 0, 1) * np.pi) ** .8 if swell else np.exp(-q / dec)); v[c] = np.where((q * snap(hz(n)) + (.37 if v is s.d else 0)) % 1 < w, 1., 0.)
    def pad(s, p, d, a, b=None, w=.1):
        """two held notes that come and go"""
        s.soft(s.c, p, d, a, w, .015, swell=True); b and s.soft(s.d, p, d, b, w, .015, swell=True)
    # ---- instruments
    def pluck(s, v, p, d, n, w0=.32, w1=.05, dec=.16, gap=.96): s.tone(v, p, d * gap, snap(hz(n)), lambda q: w1 + (w0 - w1) * np.exp(-q / dec))
    def kick(s, p, g=1.): [s.tone(v, p, 1.7 * g, lambda q: 44 + 170 * np.exp(-q / .018), .5) for v in (s.a, s.b)]
    def snare(s, p): s.noise(s.a, p, 2.1, 7600, 2600, .5)
    def hat(s, p): s.noise(s.a, p, .25, 9000, 8000)
    def crash(s, p, d=10): s.noise(s.a, p + 1.2, d, 7000, 900, .8)
    def boom(s, p, g=1.): s.noise(s.a, p, 5.5 + 10 * g, 5200, 260, .75); s.noise(s.b, p, 3 + 6 * g, 3000, 200)
    def rumble(s, p, d, c0=150, c1=90): s.noise(s.b, p, d, c0, c1)
    def slide(s, v, p, d, f0, f1, w=.3): D = d * PIC; s.tone(v, p, d, lambda q: f0 * (f1 / f0) ** (q / D), w)
    def lines(s, a, b, p, st, tr=0, lead=(.34, .06, .22), bass=(.3, .05, .2), echo=0, sparkle=None, ttr=None):
        """a tune in the letters of tools/music.py; st pictures a step"""
        for v, tx, (w0, w1, dec), top in ((s.b, b, bass, 0), (s.a, a, lead, 1)):
            q = p
            for n, l in M.notes(tx, tr) if tx else ():
                if n:
                    s.pluck(v, q, l * st, n, w0, w1, dec)
                    if top and echo and l >= 2: s.pluck(v, q + st * 1.5, l * st - st * 1.5, n + 12, echo, .02, .10)                    # the held note rings an octave up
                    if top and sparkle and l >= 2:                                                                                       # or its chord runs through its second half
                        for i in range(int((l - 1) * st)): s.tone(v, q + st + i, 1, snap(hz(n + sparkle[i % len(sparkle)])), .15 - .08 * i / ((l - 1) * st))
                q += l * st
        return q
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

def surf(m, p, d, g=1.):
    """a wave comes in and draws back"""
    m.noise(m.b, p, d * .45, 300, 1500 * g, None); m.noise(m.b, p + d * .45, d * .55, 1500 * g, 260, .85)
def call(m, p, d, pts, w=.34, two=7.):
    """a whale: a slow glide through pts (Hz), swelling and dying away, two voices a little apart"""
    D = d * PIC; x = np.linspace(0, D, len(pts)); f = lambda t: np.interp(t, x, pts) * (1 + .012 * np.sin(t * 26) * np.clip(t / .5, 0, 1)); e = lambda t: .05 + w * np.sin(np.clip(t / D, 0, 1) * np.pi) ** .7
    m.tone(m.a, p, d, f, e); m.tone(m.b, p, d, lambda t: f(t) - two, e)
def open_(m):
    crickets(m, 0, 40); m.lines(M.SHANTY1, M.SHANTB1, 3, 3.6, 0, (.24, .04, .26), (.16, .03, .2))
    for i, q in enumerate((44, 60, 76)): m.slide(m.a, q, 2.2, 1500, 900, .3); m.slide(m.a, q + 2.6, 2.6, 1400, 800, .3)
    for i in range(2): m.noise(m.b, 93 + i * 5, 1.4, 1800, 700, .7)                                                              # it lands
    m.lines('C4 - C4 - D#4 - D4 -', 'C3 - G2 - C3 - G2 -', 104, 2.4, 0, (.3, .06, .1)); m.slide(m.a, 118, 3, 500, 760, .4); m.slide(m.a, 128, 3, 760, 480, .4); m.slide(m.b, 141, 8, 90, 220, .4); m.noise(m.a, 150, 3, 4000, 900, .8)
    m.tone(m.a, 150, 9, lambda t: 900 * np.exp(-t * 7) + 60, .4)
    for i in range(6): m.noise(m.b, 158 + i * 3.6, 1.2, 1200, 500, .8)
    m.slide(m.a, 172, 2.6, 1500, 900, .3); m.lines('E4 3 D4 3 C4 3 A3 3 G3 9', 'C3 6 F2 6 G2 9', 182, 3., 0, (.26, .05, .4), (.26, .05, .5))
def landfall(m):
    st = 3.; m.lines(M.SHANTY2, M.SHANTB2, 0, st, 0, (.42, .10, .22), (.36, .08, .2)); drums(m, 0, st, 3, 'K..H..K..H..'); surf(m, 109, 34)
    m.lines('C5 E5 G5 C6 8', '', 109, 2., 0, (.34, .05, .4))
def whale(m):
    surf(m, 4, 30, .5); surf(m, 40, 26, .45)
    call(m, 76, 44, (98, 110, 147, 131, 98)); call(m, 126, 5, (400, 300), .2) ; m.noise(m.a, 130, 24, 3600, 700, .85); call(m, 160, 52, (131, 196, 220, 165, 110), .36, 5.); call(m, 218, 14, (110, 82), .3)
    surf(m, 236, 22, .7); m.lines('E4 3 D4 3 C4 3 G3 9', 'C3 9 G2 3 C3 6', 268, 4.2, 0, (.2, .03, .5), (.18, .03, .6))
def lamp(m):
    """tools/lamp.py: up the stairs (0), the lamp room (78), a match (216), the wick (300), light (384, white at 380), Nan (444), the sea (500 to 632)"""
    m.lines('A3 C4 D4 E4 D4 E4 G4 A4 G4 A4 C5 D5', '', 3, 5.6, 0, (.2, .04, .22))                                                     # round and round, a step at a time
    for i in range(12): m.noise(m.b, 5 + i * 5.6, .7, 900 + 120 * (i % 2), 400, .8)
    for i in range(5): m.noise(m.b, 99 + i * 6.8, .9, 800, 350, .8)                                                                  # across the boards
    m.lines('C4 2 E4 2 G4 3', '', 80, 5., 0, (.2, .04, .3)); m.slide(m.a, 140, 18, 190, 420, .22)                                    # heave
    m.noise(m.b, 162, 2, 1500, 300, .8); m.tone(m.a, 162, 2, 98, .4); m.lines('E5 3', '', 165, 3., 0, (.3, .03, .3))                  # it sits
    for i in range(6): m.slide(m.b, 176 + i * 4.2, 2.6, *((700, 1050) if i % 2 else (1050, 700)), .14)                                # a sleeve on glass
    m.lines('G5 C6 E6 4', '', 202, 2., 0, (.24, .03, .3))
    m.noise(m.a, 228, 4, 3800, 1800, .5); m.noise(m.a, 252, 4, 3800, 1800, .5); m.noise(m.a, 256, 9, 3600, 500, .7); m.tone(m.b, 256, 6, lambda t: 90 + 60 * t, .3)       # no; yes
    m.lines('E4 2 G4 2 C5 5', '', 270, 3.4, 0, (.22, .04, .4))
    m.lines('G4 2 A4 2 - 4', 'C3 7', 303, 4., 0, (.2, .03, .3), (.2, .03, .4))                                                       # it takes; it goes down: and nothing at all is heard
    m.lines('C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5', '', 354, 2.1, 0, (.32, .12, .2)); m.tone(m.b, 352, 27, lambda t: 62 + 50 * t * t, lambda t: .08 + .3 * t)
    st = 3.7; q = 381; m.lines(M.SHANTY4, M.SHANTB4, q, st, 0, (.5, .14, .24), (.42, .10, .22)); drums(m, q, st, 4, 'K.HS.HK.HS.H'); m.boom(q, .7)
    m.lines('G5 2 E5 2 C6 9', 'C3 4 C3 9', q + 48 * st, 5., 0, (.45, .08, .5), (.42, .08, .6))
def tom(m):
    surf(m, 0, 9, .4); m.lines('G5 2 E5 2 D5 2 A4 5', 'C3 6 F2 5', 10, 5., 0, (.3, .05, .5), (.26, .04, .5))
    surf(m, 68, 40, 1.); call(m, 74, 62, (49, 55, 62, 73), .36, 1.5); surf(m, 136, 26, .5)
    for i, n in enumerate((60, 64, 67, 72)): m.tone(m.a, 144 + i * 4, 3.6, hz(n), .2)
    m.boom(190, .8); m.lines('C4 3 E4 3 G4 4 A4 2 G4 6 E4 3 D4 3 C4 9', 'C3 6 F2 6 C3 6 G2 6 C3 9', 196, 3.7, 0, (.3, .06, .45), (.26, .05, .5))
TAG = [('E4 G4 C5 E5 D5 2 G4 2 C5 6', 'C3 2 E3 2 G2 4 C3 6'), ('C5 2 B4 A4 G4 2 A4 B4 C5 6', 'C3 4 F2 2 G2 2 C3 6'), ('G4 C5 D5 2 E5 2 D5 2 C5 6', 'C3 4 G2 2 G2 2 C3 6'), ('A4 2 C5 E5 D5 2 B4 2 C5 6', 'F2 4 G2 4 C3 6'), ('E5 2 D5 C5 D5 G4 C5 2 E5 6', 'C3 2 G2 2 F2 2 G2 2 C3 6')]
def arrive(night, k, m):
    """coming in: a line of a tune, the keel in the shallows, the sail let down.  By night a few notes only"""
    a, b = TAG[k % 5]; tr = (0, 2, -3)[k // 5 % 3]
    if night: surf(m, 0, 26, .4); m.lines(('G4 2 E4 2 C4 6', 'E4 2 D4 2 G4 6', 'C5 2 A4 2 E4 6')[k % 3], 'C3 4 G2 6', 8, 4.4, tr, (.22, .04, .5), (.18, .03, .5)); surf(m, 56, 22, .6)
    else: m.lines(a, b, 2, 3.6, tr, (.4, .09, .22), (.34, .07, .2)); drums(m, 2, 3.6, 1, 'K..H..K..H..'); surf(m, 58, 20, .8)
FILM = dict(tom=tom, open=open_, landfall=landfall, whale=whale, lamp=lamp)
def aw(x):
    S = np.abs(np.fft.rfft(x - x.mean())) ** 2; f = np.fft.rfftfreq(len(x), 1 / FS); q = f * f; return (S * (12194 ** 2 * q * q / ((q + 20.6 ** 2) * np.sqrt((q + 107.7 ** 2) * (q + 737.9 ** 2)) * (q + 12194 ** 2) + 1e-9)) ** 2)[f < 16000].sum() + 1e-9
def render(name, t):
    m = Mix(t); (FILM.get(name) or functools.partial(arrive, name[0] == 'n', sum(map(ord, name[2:]))))(m); A, B = m.a, m.b; a = np.where((A == 0) & (B != 0), .5, A); b = np.where((B == 0) & (A != 0), .5, B); z = a + b + m.c + m.d; y = np.clip(z, -1, 1)
    if m.c.any(): e = 10 * np.log10(aw(z) / aw(z - y)); render.left = e
    y[(t < .04) | (t > t.max() - .06)] = 0; return y
render.left = 0
