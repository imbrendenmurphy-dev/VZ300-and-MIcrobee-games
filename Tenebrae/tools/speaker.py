"""How the films sound: SIX VOICES, and nothing is ever rounded.  Every voice is a train of short pulses; some push the speaker out, some pull it in, and what the speaker plays (-1, 0, +1)
is their sum.  A sum of 2 cannot be played, so pulses must not meet: the notes of a chord are tuned in whole ratios (4:5:6 ...), so that their pulses make a pattern that stays, and each note begins
at the moment, and with the direction, that lets it miss the others (finish).  What is left over is 20 to 30 dB under the music: tests/weigh.py.  The weightiest notes choose first.
Never make a smooth mix and round it to three levels: that leaves a shrill chatter as loud as the music.  Loudness is a pulse's width.
768 looks at the speaker a picture, 19,270 a second, one move each: what the player can do beside a full picture 25 times a second.  The tape socket of a VZ300 knows high and low only: it gets a
stream of its own, all six pushing one way, with narrower pulses.  What is played: tools/score.py"""
import numpy as np, os, wave
PER = 768; FS = PER * 3546900 / (2 * 70680); TAU = 2 * np.pi; LEAD = 6                     # LEAD: the sound is so many pictures ahead of its picture on the card
N_ = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(n): return N_[n[0]] + n.count('#') - n.count('b') + 12 * (int(n[-1]) + 1)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = {'m9': (0, 3, 7, 10, 14), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7, 12), 'M7': (0, 4, 7, 11), 'M9': (0, 4, 7, 11, 14), 'M': (0, 4, 7, 12), '7': (0, 4, 7, 10), 's': (0, 5, 7, 10), '9': (0, 4, 10, 14), 'l': (0, 4, 6, 11)}
def chord(c):
    k = 2 if c[1:2] in ('#', 'b') else 1; r = midi(c[:k] + '2'); r = r + 12 if r < 41 else r; t = r + 12; t = t - 12 if t > 59 else t; return r, [t + q for q in CH[c[k:]]]
class Tape:
    """what sounds is noted down first; finish() gives each thing a voice, the weightiest first"""
    def __init__(s, pics): s.n = pics * PER; s.ev = []; s.root = 38
    def hz(s, m):
        """tuned to the chord's root, in whole ratios"""
        q = low(m) - (s.root - 12); return hz(s.root - 12) * 2 ** (q // 12) * JUST[q % 12] if q == int(q) else hz(low(m))
    def tone(s, w, v, at, d, f, duty, both=False): s.ev.append((w, len(s.ev), v, at, d, f, duty, both))
    def noise(s, w, v, at, d, c0, c1, duty, both=False): s.ev.append((w, len(s.ev), v, at, d, (c0, c1), duty, both))
    # ---- the instruments: weight, voice (0 A, 1 B)
    def pad(s, at, d, notes, g):
        """held, soft, a voice for each"""
        for i, m in enumerate(notes): s.tone(2 - .1 * i, i, at, d * .985, s.hz(m), lambda q: g * np.minimum(1, .45 + q / .25) * np.minimum(1, (d * .985 - q) / .05))
    def bass(s, at, d, m, g): s.tone(5, 1, at, d, s.hz(m), fall(g, .55 * g, .25))
    def drop(s, at, m, g, w=.5): m = low(m); s.tone(3, 0, at, .19, hz(m), fall(min(.45, .14 + 1.5 * g), .015, .06))
    def bell(s, at, m, g, w=.7): s.tone(4, 0, at, .62, s.hz(m), fall(min(.45, .14 + 1.1 * g), .012, .17))
    def lead(s, at, d, m, g, soft=0, w=6.): s.tone(w, 0, at, d * .97, s.hz(m), fall(1.25 * g, .7 * g, .2 if not soft else .3, .012 if not soft else .05))
    def bubble(s, at, m, g):
        for q in range(3): f = hz(low(m) - 5 + 4 * q); s.tone(4.5, 1, at + .072 * q, .062, lambda t, f=f: f * (1 + 5.6 * t), lambda t: (.14 + 1.6 * g) * np.sin(np.pi * np.clip(t / .062, 0, 1)))
    def hat(s, at, g, d=.035): g > .065 and s.noise(7, 0, at, .008, 7000, 6000, lambda q: np.full_like(q, .5))
    def kick(s, at, g): s.tone(9, 0, at, .075, lambda q: 46 + 170 * np.exp(-q / .018), fall(.5, .3, .05), True)
    def snare(s, at, g): s.noise(8, 0, at, .035 + .22 * g, 4600, 1500, fall(.3 + 1.2 * g, .1, .03))
    def ping(s, at, g, f=1318.5): f = f if f < 1100 else f / 2; s.tone(5.5, 1, at, .55, f, fall(.05 + 1.1 * g, .008, .14)); s.tone(3.5, 1, at + .62, .4, f, fall(.1 + .5 * g, .008, .1))
    def whale(s, at, d, a, b, g): s.tone(4.2, 1, at, d, lambda q: hz(a + (b - a) * (q / d) ** 2 * (3 - 2 * q / d) + 1.2 * np.sin(TAU * q / d * 1.5)), lambda q: (.1 + .9 * g) * np.sin(np.pi * np.clip(q / d, 0, 1)) ** .8)
    def boom(s, at, g, d=.5): k = .1 + .7 * d; s.tone(9, 0, at, .1 + .06 * d, lambda q: 40 + 150 * np.exp(-q / .025), fall(.5, .3, .1), True); s.noise(8, 0, at + .07, k, 1900, 160, fall(min(.5, .15 + .7 * g), .03, k * .45))
    def shot(s, at, g): s.tone(7.5, 0, at, .07, lambda q: 330 * np.exp(-q * 22) + 80, fall(.45, .1, .03))
    # ---- TENEBRAE's own
    def organ(s, at, d, m, g=.34, w=6.2, v=0): s.tone(w, v, at, d * .98, s.hz(m), lambda q: g * np.minimum(1, q / .012) * np.minimum(1, (d * .98 - q) / .03))
    def chorus(s, at, d, a, b, g=.34): s.organ(at, d, a, g, 6.2, 0); s.organ(at, d, b, g, 6.1, 1)
    def toll(s, at, m=38, g=1., d=2.6):
        """the great bell: a stroke on both voices, then its hum, and a third above it that beats"""
        s.tone(9, 0, at, .09, lambda q: hz(m) * 2.4 * np.exp(-q / .05) + hz(m) * 2, fall(.5, .35, .04), True)
        s.tone(7.6, 0, at + .09, d * .55, hz(m + 15), fall(.42 * g, .08, d * .28)); s.tone(7.5, 1, at + .09, d, hz(m), fall(.48 * g, .1, d * .4)); s.tone(3.4, 0, at + .09 + d * .55, d * .45, hz(m + 12) * 1.004, fall(.16 * g, .08, d * .3))
    def thunder(s, at, g=.6, d=1.6): s.noise(8.2, 0, at, .06, 5200, 2600, fall(.5 * g, .3 * g, .03), True); s.noise(6.6, 1, at + .06, d, 900, 110, fall(.48 * g, .04, d * .4))
    def wind(s, at, d, g=.14): k = max(1, round(d / 2.2)); [s.noise(1.2, 0, at + i * d / k, d / k, 380, 760 if i % 2 else 480, lambda q: 1.5 * g * np.sin(np.pi * np.clip(q * k / d, 0, 1)) ** 2) for i in range(k)]
    def pluck(s, at, m, g=.2, w=3., d=.16): s.tone(w, 0, at, d, s.hz(m), fall(g, .02, .3 * d))
    def pulses(s, e):
        """-> where its pulses begin, how wide they are, how far apart (0: they cannot be moved)"""
        w, no, v, at, d, f, duty, both = e; n = int(round(d * FS))
        if n < 3: return np.zeros(0), np.zeros(0, int), 0
        if isinstance(f, tuple):                                                           # random steps, f[0] a second going to f[1]; how wide: how loud
            q = np.arange(n) / FS; r = np.log(f[1] / f[0]) / d + 1e-9; c = np.floor(f[0] * (np.exp(r * q) - 1) / r).astype(np.int64); on = (rnd(c + no * 7919) < np.clip(duty(q), 0, .5)).astype(int); g = np.diff(np.concatenate([[0], on, [0]])); a = np.nonzero(g > 0)[0]; return a + at * FS, np.nonzero(g < 0)[0] - a, 0
        if callable(f): q = np.arange(n) / FS; g = np.broadcast_to(f(q), q.shape); ph = np.cumsum(g) / FS; k = np.searchsorted(ph, np.arange(int(ph[-1]) + 1)); k = k[k < n]; per = FS / g[k]; move = float(per.min())
        else: per = FS / f; k = np.arange(0, n - .3 * per, per); move = per
        du = np.clip(duty(k / FS), 0, .5); m = du > .012; return (k + at * FS)[m], np.maximum(np.round(du * per), 4).astype(int)[m], move
    def finish(s, one=False):
        """-> what the speaker plays, -1, 0, 1, and the share of the time in which two pulses meet; one: 0 and 1, for the tape socket"""
        N = s.n + 4000; S = np.zeros(N, int); busy = np.zeros((VOICES, N), bool); D = np.zeros(N, np.int8); s.used = busy; s.lost = []
        for e in sorted(s.ev, key=lambda e: (-e[0], e[1])):
            k, wd, per = s.pulses(e); i, j = max(0, int(round(e[3] * FS))), min(s.n, int(round((e[3] + e[4]) * FS))); both = e[7]
            if one and not both: wd = np.maximum(2, np.round(wd * NARROW)).astype(int)
            if both:                                                                       # a drum: the whole speaker for a moment
                y = np.full(j - i, -1, np.int8)
                for a, b in zip(np.round(k).astype(int) - i, wd): y[max(0, a):max(0, a + b)] = 1
                m = D[i:j] == 0; D[i:j][m] = y[m]; continue
            if j - i < 3 or not len(k): continue
            free = 1 - busy[:, i:j].mean(1); v = int(free.argmax())
            if free[v] < .3: s.lost.append(e); continue
            a = np.round(k).astype(int); m = (a >= 0) & (a < s.n); m[m] = ~busy[v, a[m]]; a, wd = a[m], wd[m]
            if not len(a): continue
            busy[v, i:j] = True; ph = np.arange(0, max(1, min(int(per), 400))); lo = a[0]; hi = min(int(a[-1]) + int(ph[-1]) + int(wd.max()) + 2 + ASIDE, N); best = None; q = a[:, None] - lo + ph[None]
            for sg in (1,) if one else (1, -1):
                C = np.concatenate([[0], np.cumsum(S[lo:hi] * sg >= 1)]); c = (C[np.minimum(q + wd[:, None], len(C) - 1)] - C[np.minimum(q, len(C) - 1)]).sum(0); z = int(c.argmin())
                if best is None or c[z] < best[0]: best = c[z], sg, int(ph[z])
            _, sg, p = best; a = a + p
            if best[0] and per:                                                            # those that still meet another step aside, a little
                C = np.concatenate([[0], np.cumsum(S[lo:hi] * sg >= 1)]); z = np.array(sorted(range(-ASIDE, ASIDE + 1), key=abs)); z = z[abs(z) <= per / 12]; q = np.clip(a[:, None] - lo + z[None], 0, len(C) - 1); a = np.maximum(lo, a + z[(C[np.minimum(q + wd[:, None], len(C) - 1)] - C[q] + abs(z) * .15).argmin(1)])
            g = np.zeros(hi - lo + int(wd.max()) + 2, int); np.add.at(g, a - lo, 1); np.add.at(g, a - lo + wd, -1); S[lo:hi] += sg * np.cumsum(g)[:hi - lo]
        S, D = S[:s.n], D[:s.n]; s.sum = S; y = np.clip(S, 0 if one else -1, 1); y = np.where(D != 0, np.maximum(D, 0) if one else D, y); s.over = (abs(S) > 1).mean(); return y.astype(np.int8)
VOICES, NARROW, ASIDE = 6, .6, 4
JUST = (1, 16 / 15, 9 / 8, 6 / 5, 5 / 4, 4 / 3, 45 / 32, 3 / 2, 8 / 5, 5 / 3, 9 / 5, 15 / 8)
TOP = 76                                                                                   # the highest note
def low(m):
    """no note higher than this: a pulse up there is thin and sharp"""
    while m > TOP: m -= 12
    return m
def fall(a, b, t, up=.002): return lambda q: (b + (a - b) * np.exp(-q / t)) * np.minimum(1, (q + 1 / FS) / up)
def rnd(k): k = (k * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; k ^= k >> 13; return k / 4294967296.
P = PER / FS                                                                               # a picture, in seconds
def aw(f): f2 = np.maximum(f, 1) ** 2; return 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)) * 1.259 * (f < 16000)
def edge(y, fs=None, sec=2., at=4000):
    """for every 2 s: what is above 4 kHz (to 16 kHz) against what is below, A-weighted, dB.  Never measure below 5 kHz only"""
    if fs is None: y = np.repeat(np.asarray(y, float), 4); fs = FS * 4                      # the speaker stays where it is between looks
    n = int(sec * fs); f = np.fft.rfftfreq(n, 1 / fs); w = aw(f) ** 2; r = []
    for i in range(0, len(y) - n + 1, n):
        x = y[i:i + n]; e = abs(np.fft.rfft((x - x.mean()) * np.hanning(n))) ** 2 * w
        if x.std() > .03 * np.std(y): r.append(10 * np.log10(e[f >= at].sum() / e[f < at].sum()))
    return np.array(r)
def save(f, y): w = wave.open(f, 'w'); w.setparams((1, 2, 44100, 0, 'NONE', '')); t = (np.arange(int(len(y) / FS * 44100)) / 44100 * FS); w.writeframes((np.clip(y[np.minimum(t.astype(int), len(y) - 1)], -1, 1) * 26000).astype(np.int16).tobytes()); w.close()
def encode(y, tape, name, check=True):
    """-> for every look 0 to 5: the speaker 0 down, 1 rest, 2 up, and three more if the tape socket is high"""
    e = edge(y); u = edge(tape); print('sound %-6s %4.0f s; sharp (over 4 kHz) against the rest, as the ear weighs it: %.1f dB, worst 2 s %.1f; out of the tape socket %.1f' % (name, len(y) / FS, np.median(e), e.max(), np.median(u)), flush=True)
    assert not check or np.median(e) < -10 and e.max() < -7, 'the films would sound shrill: see the top of tools/speaker.py'
    save('build/show_%s.wav' % name, y.astype(float)); return ((y + 1) + 3 * tape).astype(np.uint8)
def tables(out=0):
    """a page for each third of the time a page of sound is gone through: byte (three looks, each 0 to 5) -> latch.  out: 0 the speaker, 1 the tape socket, 2 both.
    A VZ300's tape socket is latch bit 2 alone (bit 1 is not connected), a VZ200's is both bits: so only 0 and 6 are written there"""
    b = np.arange(256); r = b''
    for k in (1, 6, 36): v = b // k % 6; sp = np.array([0x28, 0x08, 0x09])[v % 3]; tp = 6 * (v // 3); r += [sp, 8 | tp, sp | tp][out].astype(np.uint8).tobytes()
    return r.ljust(2048, b'\0')
