"""The films' music (0.17): a funk tune for three voices, with hi-hats, drips and bubbles.  A hook that is easy to remember, a bass that pops the octave, and a third voice
that harmonises the hook, answers it, or drips.  The loudness of the speaker has four even steps (0 is rest: the speaker does not move at all).  The bass pushes one up.  The hook pushes two up, by way of one,
which makes it round like a whistle; while the third voice sounds it takes one and leaves the other to it.  So the three always fit, none is cut short, and nothing is rounded.
Kick and snare take the bass's place for a few hundredths of a second, hats, drips and bubbles the third voice's; what begins there waits for them.
Everything is written between A2 and A5, and nothing is ever folded into another octave (0.13 to 0.15 did that, and it broke the tunes).
Times are in pictures of 40 ms, as in the films' scripts.   py tools/song.py [FILM ...] -> build/song_*.wav, and a list of what clashes"""
import numpy as np
WPER = 1024; FS = WPER * 3546900 / (3 * 70680); P = 2 * 70680 / 3546900                      # looks at the speaker: a picture of three fields, a second; a picture of 40 ms in seconds
hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
def whole(p): return min(((max(1, round(p * q)), q) for q in (1, 2, 3)), key=lambda c: abs(c[0] / c[1] / p - 1) + .0012 * c[1])      # a pitch lasts a whole number of looks, a half or a third
def rnd(k): k = (k * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; k ^= k >> 13; return k / 4294967296.
N_ = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}; LO, HI, THIN, CORE, DOWN = 45, 81, .2, .8, 4; ROUND = (1.3, 1, 1.4)      # CORE: how much of a wave of the tune is at the top, the rest is its shoulders.  DOWN: all of it is played so many semitones lower than it is written here: warmer, and less shrill
def midi(n): return N_[n[0]] + n.count('#') - n[1:].count('b') + 12 * (int(n[-1]) + 1)
def triad(c):
    """a chord's name -> its notes as pitch classes, root first"""
    k = 2 if c[1:2] in ('#', 'b') else 1; r = N_[c[0]] + (c[1:2] == '#') - (c[1:2] == 'b'); return [(r + q) % 12 for q in {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 10), 'o': (0, 3, 6)}[c[k:]]]
def near(pc, m): return min((q for q in range(LO, HI + 1) if q % 12 == pc), key=lambda q: (abs(q - m), q))
def notes(s, up=0): return [(None if n == 'r' else midi(n) + up, float(d)) for n, d in (w.split(':') for w in s.split())]
class Song:
    def __init__(s, n): s.n = n; s.ch = [[], [], []]; s.hit = []                          # the three voices: (when, how long, note, widths, how fast it fades); drums and effects
    def play(s, v, t, d, m, a=.34, b=.2, tau=.16):
        assert m is None or LO <= m <= HI, ('out of reach', m, t); m is None or s.ch[v].append((t, d, m, min(.5, a * ROUND[v]), min(.5, b * ROUND[v]), tau))
    def tune(s, t, u, mel, up=0, a=.36, b=.22, tau=.2, gate=.86, v=0):
        """t when, u how long a unit is, mel 'A4:2 r:1 ...' """
        for m, d in notes(mel, up): m is None or s.play(v, t, d * u * gate, m, a, b, tau); t += d * u
        return t
    # drums and effects: (when, how long, what, loud)
    def kick(s, t, loud=2): s.hit.append((t, 1.1, 'k', loud))
    def snare(s, t): s.hit.append((t, 1.4, 's', 1))
    def hat(s, t, d=.45): s.hit.append((t, d, 'h', 1))
    def drip(s, t, m=76, d=2.2): s.hit.append((t, d, ('d', m), 1))                          # a drop falls: its pitch jumps up, and is gone
    def bubble(s, t, m=64, k=4, gap=1.5): [s.hit.append((t + gap * q, gap * .8, ('o', m + 3 * q), 1)) for q in range(k)]      # they rise, one after the other
    def clink(s, t, m=76): s.hit.append((t, 1.6, ('c', m), 1))
    def boom(s, t, d=14): s.hit.append((t, 3.5, 'k', 2)); s.hit.append((t + 3.5, d, 'b', 1))
    def splash(s, t, d=22): s.hit.append((t, d, 'w', 1))
    def whoosh(s, t, d=20): s.hit.append((t, d, 'u', 1))
    def ping(s, t, m=76): s.hit.append((t, 9, ('p', m), 1))
    def zap(s, t): s.hit.append((t, 2, 'z', 1))
    def tone(s, t, d, f0, f1=None): s.hit.append((t, d, ('t', f0, f1 or f0), 2))
    def line(s, v):
        """voice 1 (the bass) or 2 (the third).  A note that begins under a drum or a hat waits until it is out of the way, and is not lost under it"""
        ch = sorted(s.ch[v]); H = sorted((t, t + d) for t, d, w, _ in s.hit if d < 2.5 and (w in ('k', 's', 'z')) == (v == 1)); out = []
        for i, (t, d, m, *w) in enumerate(ch):
            nx = ch[i + 1][0] if i + 1 < len(ch) else s.n; assert nx - t > .5, ('two at once', s.n, t, m); t1 = t
            for a, b in H: t1 = b if a - .3 <= t1 < b else t1
            e = min(max(t + d, t1 + min(d, 1.6)), nx); out.append((t1, e - t1, m, *w) if e - t1 > .7 else (t, d, m, *w))
        return out
    def render(s, N=None):
        """-> 0 to 3, look by look; 0 is rest, and has to be: 1 and 2 are pulses in every look, and as silence they buzz"""
        N = N or int(round(s.n * P * FS)); V = [np.zeros(N, np.int8) for _ in range(3)]; on = np.zeros(N, bool); at = lambda t: int(round(t * P * FS))
        for v, ch in enumerate((sorted(s.ch[0]), s.line(1), s.line(2))):
            for i, (t, d, m, a, b, tau) in enumerate(ch):
                e = min(at(t + d), at(ch[i + 1][0]) - 60 if i + 1 < len(ch) else N, N); k = np.arange(max(0, e - at(t))); u, w = whole(FS / hz(m - DOWN)); du = np.maximum(b + (a - b) * np.exp(-k / FS / tau), THIN)
                h = (k * w % u) / u; y = (h < du).astype(np.int8); g = slice(at(t), at(t) + len(k)); V[v][g] = y + (np.abs(h - du / 2) < du * CORE / 2) if v == 0 else y
                if v == 2: on[g] = True
        for t, d, what, loud in sorted(s.hit, key=lambda q: (q[3], q[2] != 'h')):
            i0, i1 = at(t), min(N, at(t + d)); k = np.arange(max(0, i1 - i0)); x = k / FS; z = x / (d * P); nz = lambda c0, c1: rnd(np.floor(np.cumsum(c0 * (c1 / c0) ** z) / FS).astype(np.int64) + i0 % 977); ph = lambda f: np.cumsum(f) / FS % 1
            if what == 'k': y = ph(48 + 190 * np.exp(-x / .018)) < .5
            elif what == 's': y = nz(3000, 1500) < .5 * np.exp(-x / .035) + .05
            elif what == 'h': y = nz(5200, 5200) < .36 * np.exp(-z * 1.6)
            elif what == 'b': y = nz(900, 160) < .42 * np.exp(-z * 2.2)
            elif what == 'w': y = nz(2600, 400) < .5 * np.exp(-z * 2.6)
            elif what == 'u': y = nz(350, 2200) < .45 * z ** 2
            elif what == 'z': y = ph(190 + 700 * np.exp(-x / .022)) < .4
            elif what[0] == 't': y = ph(what[1] * (what[2] / what[1]) ** z) < .5
            elif what[0] == 'd': y = ph(hz(what[1] - DOWN) * np.where(x < .022, .62, 1. + .25 * np.clip((x - .022) / .05, 0, 1))) < np.maximum(.14, .46 * np.exp(-x / .05))
            elif what[0] == 'o': y = ph(hz(what[1] - DOWN) * (.75 + .6 * z)) < .36
            else: u, w = whole(FS / hz(what[1] - DOWN)); y = (k * w % u) / u < np.maximum(.16, .42 * np.exp(-x / (.03 if what[0] == 'c' else .11)))
            low = what in ('k', 's', 'b', 'w', 'u', 'z') or what[0] == 't'; quiet = loud > 1 and not V[0][i0:i1].any() and not V[2][i0:i1].any()
            if low: V[1][i0:i1] = y * (2 if quiet and what[0] in 'kt' else 1)       # (the bass is taken away: a blow is twice as loud where nothing else sounds)
            else: V[2][i0:i1] = y; on[i0:i1] = True
        y = np.where(on, np.minimum(V[0], 1), V[0]) + V[1] + V[2]; assert y.min() >= 0 and y.max() <= 3, 'they do not fit'; return y.astype(np.uint8)
# ------------------------------------------------------------------------------------------------ the groove
CH = {'Am': (9, (0, 3, 7, 10), 10), 'D9': (2, (0, 4, 10, 7), 10), 'F': (5, (0, 4, 7, 9), 9), 'G': (7, (0, 4, 7, 2), 9), 'Em': (4, (0, 3, 7, 10), 10), 'E7': (4, (0, 4, 7, 10), 10), 'C': (0, (0, 4, 7, 9), 9)}
# the bass, sixteen steps: (step, semitones over the root, steps long); x is the chord's seventh or sixth
SLAP = ([(0, 0, 2), (3, 0, 1), (6, 12, 1), (8, 0, 1), (10, 'x', 1), (11, 12, 1), (14, 7, 1)], [(0, 0, 2), (3, 0, 1), (5, 7, 1), (6, 12, 1), (9, 0, 1), (11, 'x', 1), (13, 7, 1), (14, 12, 1)])
EASY = ([(0, 0, 3), (6, 12, 1), (10, 'x', 1), (11, 7, 2)], [(0, 0, 3), (6, 7, 1), (11, 'x', 1), (14, 12, 1)])
MEAN = ([(0, 0, 1), (2, 0, 1), (3, 0, 1), (6, 3, 2), (8, 0, 1), (10, 0, 1), (12, 5, 1), (14, 3, 1)], [(0, 0, 1), (2, 0, 1), (3, 0, 1), (6, 3, 2), (8, 0, 1), (11, 7, 1), (12, 5, 1), (14, 3, 1)])
def band(s, t0, bar, bars, up=0, bass=SLAP, lead=True, third='stab', drums=2, soft=False, fill=True, first=0):
    """bars: (chord, hook).  third: 'stab' short chord notes off the beat, 'duet' sings along under the hook, 'drip' only drops.  drums: 0 none, 1 hats, 2 all.  fill: drops and bubbles where the hook rests"""
    u = bar / 16; T = lambda b, q: t0 + b * bar + (q + (.14 if q % 2 == 1 else 0)) * u                       # the off steps come a little late: it swings
    for b, (c, mel) in enumerate(bars):
        low = []; root, tones, x = CH[c]; r = LO + (root + up - LO) % 12; pcs = [(root + up + q) % 12 for q in tones]; N = notes(mel, up); assert sum(d for _, d in N) == 16, mel; q = 0; busy = set(); rest = []; pair = []
        for m, d in N:
            if m is None: rest.append((q, d))
            else:
                if lead: s.play(0, T(b, q), d * u * (.8 if d < 3 else .86), m, *((.3, .15, .16) if soft else (.38, .24, .2)))
                h = max((v for v in range(57, m - 2) if v % 12 in pcs), default=None); pair.append((q, d, h))
            q += d
        for q, k, d in bass[(b + first) % 2] if bass else (): s.play(1, T(b, q), d * u * .8, r + (x if k == 'x' else k), .48, .36, .1); low.append((q, d, r + (x if k == 'x' else k)))
        free = lambda k, q: next(v for v in (near(pcs[(k + j) % 4], 62) for j in range(4)) if all(abs(v - m) % 12 or not p - 1 <= q <= p + d for p, d, m in low))      # (never the note the bass has)
        for q, d in rest:
            if fill and (d >= 4 or d >= 2 and third == 'drip'):
                hi = [near(pcs[k], 72 - 5 * (k % 2)) for k in (0, 2, 1)]; d = int(d); busy |= set(range(int(q), int(q) + d))
                if (b + first) % 4 == 1 and d >= 4: s.bubble(T(b, q + 1), near(pcs[0], 60), 4, min(1.6, u * .55))
                else: [s.drip(T(b, q + 1 + 2 * k if d >= 4 else q), hi[k % 3], min(2.2, u * .75)) for k in range(min(3, d // 2) if d >= 4 else 1)]
        if third == 'duet': [s.play(2, T(b, q), min(d * .45, 1.1) * u, h, .42, .38, .14) for q, d, h in pair if h and d > 1 and int(q) not in busy and all(h != m or not p - 1 <= q <= p + e for p, e, m in low)]
        if third == 'stab': [s.play(2, T(b, q), .62 * u, free(k, q), .34, .28, .06) for q, k in ((2, 1), (5, 3), (7, 1), (10, 2), (13, 3)) if q not in busy]
        if drums:
            for q in range(0, 16, 2):
                if q not in busy or q % 4 == 0: s.hat(T(b, q), (.6 if drums > 1 and bass is not MEAN else .4) if q % 4 == 2 else .3)
            (b + first) % 2 and 15 not in busy and s.hat(T(b, 15), .35)
        if drums > 1: [s.kick(T(b, q)) for q in ((0, 7, 10) if b % 2 else (0, 10))]; [s.snare(T(b, q)) for q in (4, 12)]
    return t0 + len(bars) * bar
# the hook: two bars ask, two answer, the same rhythm each time; then the lift, and the same hook on a sunny day
HOOK = [('Am', 'A4:2 C5:1 A4:1 r:2 D5:2 r:1 C5:1 D5:2 E5:2 r:2'), ('D9', 'r:2 G5:1 E5:1 r:2 D5:2 C5:1 D5:1 C5:1 A4:1 r:4'), ('Am', 'A4:2 C5:1 A4:1 r:2 D5:2 r:1 C5:1 D5:2 E5:2 r:2'), ('D9', 'r:2 C5:1 D5:1 r:1 C5:1 A4:2 G4:1 A4:3 r:4')]
LIFT = [('F', 'C5:3 C5:3 A4:2 C5:3 D5:3 C5:2'), ('G', 'D5:3 D5:3 B4:2 D5:3 E5:3 D5:2'), ('Em', 'E5:3 G5:3 E5:2 D5:2 B4:2 r:4'), ('Am', 'r:2 A4:1 C5:1 r:1 D5:1 C5:2 A4:4 r:4')]
TURN = [('E7', 'G#4:2 B4:2 D5:2 E5:2 r:2 D5:1 B4:1 G#4:2 r:2'), ('Am', 'A4:2 C5:1 A4:1 r:12')]
SUN = [('C', 'E5:2 G5:1 E5:1 r:2 D5:2 r:1 C5:1 D5:2 E5:2 r:2'), ('F', 'r:2 C5:1 D5:1 r:1 C5:1 A4:2 C5:3 r:5'), ('G', 'D5:3 D5:3 B4:2 D5:3 E5:3 D5:2'), ('C', 'E5:3 D5:1 C5:4 r:8')]
def rolling(s, t, step, chords, v=2, a=.24):
    """one voice by itself, chord after chord, each note let ring until the next"""
    for c in chords: [s.play(v, t + k * step, step * .95, midi(n), a, .12, .16) for k, n in enumerate(c.split()) if n != 'r']; t += step * len(c.split())
    return t
# ------------------------------------------------------------------------------------------------ film by film
def intro(s, n):
    band(s, 14, 48, HOOK[:1], lead=False, third='drip', drums=0, bass=EASY); band(s, 62, 48, HOOK[1:2], lead=False, third='stab', drums=1, bass=EASY); band(s, 110, 48, HOOK[2:], third='drip', drums=1, soft=True, first=2); s.splash(207, 34)        # over the sea; into it
    [s.bubble(244 + 13 * k, (69, 64, 67, 62)[k], 5, 2) for k in range(4)]; [s.play(1, 244 + 13 * k, 9, m, .42, .2, .15) for k, m in enumerate((45, 57, 55, 52))]
    band(s, 296, 42, HOOK + LIFT[:2], third='stab')                                          # the fall, mile after mile
    s.boom(548, 20); s.drip(574, 72); s.drip(617, 76); s.tune(582, 3.6, 'A4:2 C5:1 A4:1 r:2 D5:4', a=.3, b=.14); s.play(1, 586, 22, 45, .36, .18, .3); s.play(1, 625, 12, 52, .36, .18, .3); s.whoosh(638, 28); s.boom(666, 10)
    t = 682; [s.play(1, t + q, 3, 45 + k % 2, .46, .3, .1) for k, q in enumerate((0, 11, 21, 30, 36, 40))]                       # what it finds: two notes, nearer and nearer
    s.boom(726, 12); s.tune(727, 4, 'D#5:5', a=.4, b=.26); s.tune(752, 4, 'A4:1 D#5:1 A4:1 D#5:1 A4:1 D#5:1 A4:1 D#5:1 E5:1', a=.34, gate=.6); [s.play(1, 752 + 4 * k, 2.6, 45, .46, .3, .1) for k in range(9)]; s.boom(799, 8)
    for k, m in enumerate(('A4', 'C5', 'D5', 'E5', 'G5')): s.kick(818 + 9 * k); s.hat(822.5 + 9 * k, .7); s.tune(818 + 9 * k, 6, m + ':1', a=.45, b=.3); s.play(1, 820.5 + 9 * k, 4, (45, 48, 50, 52, 55)[k], .48, .3, .1)
    s.kick(870); s.tune(870, 14, 'A4:1', a=.45, b=.16, tau=.4, gate=1); s.play(1, 872.5, 20, 45, .48, .2, .4); s.bubble(885, 69, 5, 2.2)
def title(s, n, which=0): band(s, 0, 50, HOOK + (LIFT if which % 2 == 0 else LIFT[:2] + TURN), third='stab' if which % 2 == 0 else 'duet')
def harbour(s, n):
    band(s, 8, 45, HOOK, bass=EASY, third='drip', drums=1, soft=True); band(s, 188, 45, LIFT[:3], bass=EASY, third=None, drums=0, soft=True); s.tune(323, 5, 'A4:2 C5:1 A4:1', a=.3, b=.12)     # fewer and fewer of them play
    for q, m in ((368, 72), (380, 69), (392, 67), (404, 64)): s.drip(q, m); s.drip(q + 6, m - 12)
    for k in range(4): s.bubble(436 + 20 * k, (72, 69, 65, 64)[k], 4, 2.4); s.play(1, 436 + 20 * k, 11, (57, 55, 53, 52)[k], .42, .2, .2); s.tune(447 + 20 * k, 4, ('E5:1 C5:1', 'D5:1 B4:1', 'C5:1 A4:1', 'B4:1 G#4:1')[k], a=.3, b=.15)
    s.boom(530, 16); [s.play(1, q, 7, 45, .48, .2, .12) for q in (545, 551, 570, 576, 595, 601)]; s.tune(552, 5, 'A4:2 C5:1 A4:1 r:2 D#5:5', a=.3, b=.13)
def demo(up):
    def f(s, n): band(s, 0, n / 12, HOOK + LIFT, up); band(s, n * 2 / 3, n / 12, HOOK, up, third='duet')
    return f
def howto(s, n): u = n / 16; band(s, 0, u, HOOK, bass=EASY, third='stab', drums=1); band(s, 4 * u, u, HOOK + LIFT); band(s, 12 * u, u, HOOK[:2] + TURN, third='duet')
def kit(s, n): band(s, 0, 60, SUN, third='stab'); band(s, 240, 60, [HOOK[0], HOOK[3], HOOK[0], HOOK[3]], bass=MEAN, third='drip', drums=1, soft=True)
def log(s, n): band(s, 0, 50, LIFT + HOOK, bass=EASY, third='drip', drums=1, soft=True)
def name(s, n): band(s, 0, 50, SUN + LIFT[:2] + [LIFT[2], SUN[3]], third='duet')
def hum(s, n):
    for k, q in enumerate(range(34, 186, 24)): s.tune(q, 20, ('E5', 'B4')[k % 2] + ':1', a=.4, b=.12, tau=.22); s.drip(q + 13, (76, 71)[k % 2])                # a bell, and drops
    [s.play(1, q + k, 3, m, .44, .22, .1) for q in range(34, 186, 24) for k, m in ((0, 45), (9, 45), (15, 57), (18, 55))]
    band(s, 194, 52, HOOK[:2], drums=1); s.tune(302, 7, 'E5:1 D5:1 C5:1 A4:1 G4:1 E4:1 D4:1 C4:1', a=.34, b=.16); [s.bubble(305 + 14 * k, (67, 64, 62, 60)[k], 4, 1.6) for k in range(4)]; [s.boom(q, 12) for q in (298, 318)]; s.play(1, 336, 30, 45, .4, .18, .4)
    band(s, 388, 48, [HOOK[0], HOOK[3]], bass=MEAN, third='drip', drums=1, soft=True)
    s.boom(488, 16); s.play(1, 504, 40, 45, .48, .24, .5); s.tune(508, 5, 'A4:2 C5:1 A4:1 r:2 D#5:4', a=.3, b=.13)
def wardens(s, n):
    for k in range(6): t = 108 * k; up = (0, 1, 2, 2, 3, 4)[k]; s.boom(t, 5); band(s, t, 54, HOOK[:1], up, bass=MEAN, lead=False, third=None, drums=2, fill=False); band(s, t + 54, 54, [HOOK[0] if k % 2 else HOOK[3]], up, bass=MEAN, third='duet', first=1)
def boat(s, n):
    band(s, 0, 48, HOOK + TURN[1:], bass=EASY, third=None, drums=1); [s.clink(48 * k + q * 3, 76 - 4 * (q > 4)) for k in range(5) for q in (4, 12) if k < 4]; s.splash(262, 16); band(s, 240, 48, LIFT + TURN[1:], third='duet')
def chart(s, n): u = 62.5; band(s, 0, u, HOOK, bass=EASY, third='drip', drums=1); band(s, 4 * u, u, LIFT, third='stab'); band(s, 8 * u, u, HOOK, third='duet'); [s.boom(125 * k, 7) for k in range(6)]; s.tune(752, 20, 'A4:1', a=.3, b=.12); s.play(1, 752, 20, 45, .4, .18, .4)
def opening(s, n): band(s, 2, 44, HOOK, bass=EASY, third='drip', drums=1, soft=True); s.splash(179, 26); band(s, 210, 46, [HOOK[0], HOOK[3], HOOK[0], TURN[1]], bass=MEAN, third='drip', drums=1, soft=True)
def ending(s, n):
    band(s, 0, 54, LIFT, bass=EASY, third='drip', drums=1, soft=True); band(s, 216, 54, SUN, third='duet'); s.kick(432); rolling(s, 435, 3, ['C4 E4 G4 C5 E5'], 0, .36); s.tune(450, 52, 'G5:1', a=.36, b=.14, tau=.5); s.play(1, 435, 70, 48, .46, .18, .6); [s.drip(456 + 7 * k, m) for k, m in enumerate((72, 76, 67, 72, 76))]
def gone(m):
    def f(s, n):
        u = (0, 2, 1, 3, 1, 0)[m]; s.boom(0, 9)
        for k, q in enumerate((16, 30, 45, 59, 73, 86)): s.kick(q); s.tune(q + 1, 8, ('A4', 'B4', 'C5', 'D5', 'D#5', 'E5')[k] + ':1', u, a=.42, b=.26); s.play(1, q + 3, 7, 45 + (0, 2, 3, 5, 6, 7)[k] + u, .48, .26, .12); s.hat(q + 7, .7); s.hat(q + 10.5, .4)      # the blows it dies of
        u = min(u, 2); s.boom(104, 7); s.tune(112, 3.6, 'E5:2 G5:1 E5:1 r:2 D5:2 r:1 C5:1 D5:2 E5:4', u, a=.45, b=.26); r = 48 + u; [s.play(1, 112 + 3.6 * q, 4, r + d, .46, .24, .15) for q, d in ((0, 0), (3, 0), (6, 12), (8, 0), (10, 9), (11, 7), (14, 12))]; s.bubble(119, 64 + u, 3, 1.5); s.drip(140, 72 + u)
        band(s, 172, 60, [SUN[0]], u, third='duet', drums=2)
    return f
def cont(s, n):
    for k, (m, r) in enumerate(zip('A4 C5 D5 C5 A4 C5 G#4 B4 G#4 E4'.split(), (45, 45, 50, 50, 53, 53, 52, 52, 52, 52))): t = 25 * k; s.kick(t); s.tune(t, 12, m + ':1', a=.4, b=.16, tau=.25); [s.play(1, t + q, 2.4, r + d, .46, .24, .1) for q, d in ((3, 0), (9, 12), (12.5, 0), (19, 7))]; [s.hat(t + q, .5) for q in (6.25, 18.75)]; s.drip(t + 13, 72 - k % 2 * 5)
def over(s, n): s.boom(0, 8); s.tune(8, 5, 'E5:2 D5:1 C5:1 r:1 A4:2 G#4:2 A4:6', a=.36, b=.14, tau=.3); [s.play(1, t, d, m, .44, .2, .2) for t, d, m in ((10, 5, 45), (23, 4, 57), (33, 12, 52), (53, 36, 45))]; [s.drip(t, m) for t, m in ((28, 72), (66, 76), (76, 69))]
def home(s, n):
    for k, m in enumerate(('C4', 'E4', 'G4', 'C5', 'E5', 'G5')): s.tune(26 + 20 * k, 17, m + ':1', a=.4, b=.14, tau=.25); [s.play(1, 26 + 20 * k + q, 3, 48 + d, .44, .2, .1) for q, d in ((0, 0), (7.5, 0), (12.5, 12))]; [s.hat(26 + 20 * k + q, .5) for q in (5, 15)]; s.drip(37 + 20 * k, 72)
    s.tune(150, 6, 'E5:2 D5:1 C5:2 D5:1 E5:3', a=.36, b=.16); s.play(1, 150, 50, 55, .36, .16, .5); band(s, 210, 50, SUN, third='duet')
# the sound outputs' test screens (outs.py): low, middle, high, all the way up, the gun, nothing, music; and from 300 on the parts one after the other
PARTS, BEAT = ('BASS', 'HOOK', 'HARMONY AND DRIPS', 'DRUMS'), 48
def test(s, n):
    s.tone(2, 25, 110); s.tone(32, 25, 440); s.tone(62, 25, 1760); s.tone(92, 41, 80, 2000); [s.zap(136 + 5 * q) for q in range(4)]; s.boom(155, 6); band(s, 196, 50, HOOK[:2])
    band(s, 300, 48, HOOK[:1], lead=False, third=None, drums=0, fill=False); band(s, 348, 48, HOOK[1:2], third=None, drums=0, fill=False); band(s, 396, 48, HOOK[2:3], third='duet', drums=0); band(s, 444, 48, HOOK[3:]); band(s, 492, 48, HOOK[:1], third='duet')
def level(v, t):
    """how high a part's meter stands, 0 to 1, t pictures after the first has begun"""
    global _S
    if _S is None: _S = Song(552); test(_S, 552)
    drum = lambda w: w in ('k', 's', 'h', 'b'); L = [(q[0], q[1]) for q in (_S.ch[1] if v == 0 else _S.ch[0] if v == 1 else _S.ch[2] + [h for h in _S.hit if not drum(h[2])] if v == 2 else [h for h in _S.hit if drum(h[2])])]; L = [1 - .8 * (t + 300 - a) / max(d, 5) for a, d in L if a <= t + 300 < a + max(d, 5)]; return max([0.] + L)
_S = None
PLAY = dict(intro=intro, title=title, harbour=harbour, demo1=demo(0), demo2=demo(2), demo3=demo(-2), howto=howto, kit=kit, log=log, name=name, hum=hum, wardens=wardens, boat=boat, chart=chart, open=opening, end=ending, cont=cont, over=over, all=home, test=test, **{'gone%d' % (m + 1): gone(m) for m in range(6)})
def piece(c, n, which, cues, N):
    """a film's music -> N looks.  cues: what happens in the pieces of the game; only what matters, and never two in a hurry"""
    s = Song(n); PLAY[c](s, n, which) if c == 'title' else PLAY[c](s, n); last = -99
    for q, fx in cues:
        if q - last < 14: continue
        g = dict(GONE=lambda: s.boom(q, 5), BOOM=lambda: s.boom(q, 12), HURT=lambda: s.boom(q, 8), POD=lambda: s.bubble(q, 67, 4, 1.5), PING=lambda: s.drip(q, 76, 2.4), WARN=lambda: s.drip(q, 69, 2.4), SHOT=lambda: c == 'howto' and s.zap(q)).get(fx)
        if g: g(); last = q
    return s.render(N)
def clashes(c, n):
    """what sounds together and should not: a semitone, or a seventh's, held for more than a tenth of a second"""
    s = Song(n); PLAY[c](s, n); bad = []
    for t, d, m, *_ in s.ch[0]:
        for t2, d2, m2, *_ in s.ch[1] + s.ch[2]:
            o = min(t + d, t2 + d2) - max(t, t2)
            if o > 2.6 and (m - m2) % 12 in (1, 11): bad.append((round(max(t, t2)), m, m2, round(o, 1)))
    return bad
if __name__ == '__main__':
    import sys, wave; import cine; L = dict(cine.CLIPS); L['name'] = 400; L['test'] = 552
    for c in sys.argv[1:] or PLAY:
        y = piece(c, L[c], 0, [], int(round(L[c] * P * FS))); w = wave.open('build/song_%s.wav' % c, 'w'); w.setparams((1, 2, 17129, 0, 'NONE', '')); w.writeframes((y * 10000.).astype(np.int16).tobytes()); w.close(); print('%-8s %5.1f s, most at once %d, clashes' % (c, L[c] * P, y.max()), clashes(c, L[c]))
