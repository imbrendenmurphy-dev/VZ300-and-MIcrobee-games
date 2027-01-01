"""The sound of the talking films, which comes off the card with the picture: a level every 114 T, 31,000 a second.     py tools/filmscore.py [film ...]  writes and measures build/snd_NAME.wav (speaker) and build/snd_NAME_c.wav (cassette socket)

THE FILMS have three voices and drums, and nothing else (since 1.7): l tune, p running chord, b bass.  Tune and chord push the speaker out, bass and drums pull it in; a drum takes the bass's place for a moment, never the tune's; where somebody speaks the band waits.
So the sum fits nearly always, and next to nothing has to be woven.  No effects, and no blips for the letters: they took notes out of the tune.
The sound screens (out0 to out2) show SIX VOICES: l tune, u the voice under it, p the running chord, c and d the chord's two inner notes, b bass; and beside them drums (n, k) and effects (x, y).
Every voice is pulses, one level high; how loud it is = how wide they are.  Nothing is a smooth mix rounded off: that fizzes, however it is searched for (tried again for 1.6: 3 dB, 10 are needed).  Half the voices push the speaker out and half pull it in.  Where the sum
of all fits into -1, 0, +1 it is played exactly as it is; where it does not (5 to 10% of the time) tools/Weave.cs finds the levels nearby that are heard least.  All notes of a half bar are tuned to its bass in ratios of small numbers and locked to its waves, so what the
weaving adds is a part of the chord and not a rasp; and every note begins at that place in its wave where it gets in the others' way least.
The speaker has three levels, the cassette socket of a VZ300 only two (see README): so there are two tracks, and every latch byte carries both.
After FOX FORCE FIVE's native5.py, WAR IS ARRIVE's filmscore.py and TORWAKE's score.py; the music is HIBERNAUT's own, grown from the hearth's five notes, A C E D G.  Only the spoken lines (SAY) go through the quantiser.
A step is 3 pictures (a 16th at 125 a minute), a half bar 24.  tools/cinema.py's scenes last whole half bars, so every cut falls on the beat."""
import os, sys, subprocess, hashlib, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cinema as C, fizz
CLK = 3546894.0; PIC = 141360 / CLK; FS = CLK / 114; SR = 62500; ST = 3 * PIC
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def snap(f): n = FS / f; return FS / (round(n * 2) / 2 if n < 80 else round(n))                  # whole steps of the speaker: no whine that is out of tune
def midi(n): return {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + n.count('#') + 12 * (int(n[-1]) + 1)
def rnd(k): k = (k.astype(np.int64) * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; return (k >> 13 & 1) - .5
JUST = (1, 16/15, 9/8, 6/5, 5/4, 4/3, 45/32, 3/2, 8/5, 5/3, 9/5, 15/8)
def just(i): return JUST[i % 12] * 2. ** (i // 12)                                                 # so many semitones as a ratio of small numbers
OUTS = ('speaker', 'cassette'); THIN = (290e-6, 270e-6)                                                     # no pulse is shorter than this: thin ones on high notes are shrill
FULL = .8                                                                               # how wide the films' tune is on the socket (the other voices: Mix.wide)
def whole(y, least=8):
    """pulses without the slivers that are left where another one has cut into them: they only hiss"""
    y = y.astype(np.int8).copy(); e = np.diff(np.concatenate(([0], y, [0]))); a, b = np.nonzero(e > 0)[0], np.nonzero(e < 0)[0]
    for i, j in zip(a, b):
        if j - i < least: y[i:j] = 0
    return y
class Mix:
    SIGN = dict(l=1, u=-1, p=1, c=-1, d=1, b=-1, n=1, k=-1, x=1, y=-1)
    def __init__(s, t, out, six=True): s.six = six; s.SIGN = dict(Mix.SIGN, **({} if six else dict(n=-1))); s.t = t; s.out = out; s.v = {k: np.zeros(len(t), np.int8) for k in s.SIGN}; s.sum = np.zeros(len(t), np.int8); s.soft = np.ones(len(t), np.int8); s.only = None; s.wide = (1., .40)[out]; s.grain = (1., .6)[out]
    def sign(s, v): return s.SIGN[v] if s.out == 0 else 1
    def cut(s, t0, d): i, j = np.searchsorted(s.t, (t0, t0 + d)); return slice(i, j), s.t[i:j] - t0
    def lay(s, v, c, y): s.sum[c] += s.sign(v) * (y - s.v[v][c]); s.v[v][c] = y
    def tone(s, v, t0, d, f, duty, org=None):
        """f, duty: numbers, or functions of the time since the start; org: when its waves are counted from (the half bar's start: all are locked to it)"""
        c, q = s.cut(t0, d)
        if not len(q) or s.only and v not in s.only: return
        if callable(f): g = np.linspace(0, d, 400); h = f(g); ph = np.interp(q, g, np.concatenate([[0], np.cumsum((h[1:] + h[:-1]) / 2 * np.diff(g))])); f = np.interp(q, g, h)
        else: ph = (q + (0 if org is None else t0 - org)) * f
        w = duty(q) if callable(duty) else np.full(len(q), float(duty)); w = np.maximum(w * (1 if v in 'xyk' else FULL if v == 'l' and s.out and not s.six else s.wide), np.minimum(f * (THIN[s.out] if not s.six else (240e-6, 200e-6)[s.out]), .5)); base = s.sum[c] - s.sign(v) * s.v[v][c]; best = None
        for o in np.arange(8) / 8:                                                                # where in its wave does it fit in best?
            y = ((ph + o) % 1 < w).astype(np.int8); z = base + s.sign(v) * y
            if v == 'l' and not s.six:                                                   # the tune: where is it strongest, at its weakest moment?  (an octave in the bass can wipe it out)
                e = np.clip(z, s.out - 1, 1) * np.exp(-2j * np.pi * ph); k = max(1, int(d / .07)); g = -min(abs(a.mean()) * (1 + .6 * j) for j, a in enumerate(np.array_split(e, k)))
                if best is None or g < best[0]: best = g, y
                continue
            over = np.maximum(z - 1, 0).sum() + (np.maximum(-1 - z, 0).sum() if s.out == 0 else 0)
            if best is None or over < best[0]: best = over, y
        s.lay(v, c, best[1])
    def noise(s, v, t0, d, c0, c1, thin=None):
        """random steps, c0 a second falling to c1"""
        c0, c1 = c0 * s.grain, c1 * s.grain; c, q = s.cut(t0, d); k = c0 * d / np.log(c0 / c1) * (1 - (c1 / c0) ** (q / d)); y = rnd(np.floor(k) + int(t0 * 1000) * 977) > 0
        if thin: y = y & ((k % 1) < np.clip(1 - thin * q / d, .12, 1))
        s.lay(v, c, y.astype(np.int8))
    def hush(s, t0, d): s.soft[s.cut(t0, d)[0]] = 0                                                  # the inner voices wait while something loud goes by
    def total(s):
        if not s.six:
            drum = s.v['n'] | s.v['k']; busy = np.convolve(drum, np.ones(120), 'same') > 0
            if s.out:                                                                    # the socket: on or off.  The tune goes first: the others fill what it leaves, and the chord what the bass leaves
                l = s.v['l'] > 0; b = whole(np.where(busy, drum, s.v['b']) * ~l); return (l + b + whole(s.v['p'] * ~(l | (b > 0)))).astype(np.int8)
            return (s.sign('l') * s.v['l'].astype(int) + s.sign('p') * s.v['p'] + s.sign('b') * np.where(busy, drum, s.v['b'])).astype(np.int8)
        if s.out: s.soft &= ~(np.convolve(s.v['n'] | s.v['k'], np.ones(120), 'same') > 0)            # (the socket has two levels: while a drum sounds only tune and bass go on)
        return sum(s.sign(k) * (y * s.soft if k in 'updc' else y).astype(int) for k, y in s.v.items()).astype(np.int8)
# ---------------------------------------------------------------- the notes.  A half bar: chord, what plays, lead (8 steps, '.' holds, '-' rests), drums.
# plays: l the lead, b a driving bass, h a held bass, t a ticking one, p the chord as running notes, d drums, ! a crash
G8, R8 = 'K . . . S . . .', '- - - - - - - -'; F8, M8, H8, Z8 = 'K . . . S . S S', 'K . . K S . H .', 'K . . . . . . .', 'K . . K S . . .'; T8 = '. . . . H . . .'
def H(ch, lay, lead=None, dr=None): return ch, lay, (lead or R8).split(), (dr or '. . . . . . . .').split()
D2 = 'K . . H S . K .'; HB = 'K . K . . . . .'                                            # HB: a heart
THEME = [H('Am', 'lbpd!', 'A4 . . C5 . . E5 .', G8), H('Am', 'lbpd', '. . D5 . . . G5 .', M8), H('FM', 'lbpd', 'E5 . . . . . C5 .', G8), H('FM', 'lbpd', 'A4 . . . C5 . E5 .', M8),
 H('CM', 'lbpd', 'G5 . . E5 . . D5 .', G8), H('CM', 'lbpd', '. . C5 . D5 . E5 .', M8), H('GM', 'lbpd', 'D5 . . . . . B4 .', G8), H('GM', 'lbpd', 'G4 . B4 . D5 . G5 .', F8)]
HIGH = [H('Am', 'lbpd!', 'A5 . . E5 . . C5 .', G8), H('Am', 'lbpd', '. . D5 . E5 . . .', M8), H('DM', 'lbpd', 'F#5 . . D5 . . A4 .', G8), H('DM', 'lbpd', '. . D5 . . . F#5 .', M8),
 H('FM', 'lbpd', 'A5 . . G5 . . F5 .', G8), H('GM', 'lbpd', 'G5 . . D5 . . . .', M8), H('EM', 'lbpd', 'E5 . . D5 . . B4 .', G8), H('EM', 'bpd', None, F8)]
TITLE = [H('Am', 'h!'), H('Am', 'ph'), H('FM', 'ph'), H('EM', 'hd', None, F8)] + THEME + HIGH + [H('FM', 'lh!', 'C5 . . . A4 . . .'), H('FM', 'lh', 'F5 . . . E5 . . .'), H('GM', 'lph', 'D5 . . . . . B4 .'), H('GM', 'lphd', 'G4 . . . B4 . D5 .', F8),
 H('Am', 'lbpd!', 'E5 . . . C5 . E5 .', G8), H('Dm', 'lbpd', 'F5 . . E5 . . D5 .', M8), H('EM', 'lbpd', 'E5 . . . G#5 . . .', G8), H('EM', 'lbpd', 'E5 . D5 . C5 . B4 .', F8), H('Am', 'lbpd!', 'A5 . . . . . E5 .', G8), H('FM', 'lbpd', 'C5 . . . A4 . . .', Z8), H('Am', 'lph!', 'A4 . . . . . . .', H8), H('Am', 'h')]
MENU = [H(c, 'pt', None, T8) for c in ('Am', 'Am', 'FM', 'FM', 'CM', 'CM', 'GM', 'EM')] + [H('Am', 'pbd', None, G8), H('Am', 'pbd', None, G8), H('FM', 'pbd', None, G8), H('FM', 'pbd', None, M8), H('DM', 'pbd', None, G8), H('DM', 'pbd', None, G8), H('EM', 'pbd', None, G8), H('EM', 'pbd', None, F8)]
INTRO = [H('Am', 'h'), H('Am', 'lh', 'A3 . . . C4 . . .'), H('Am', 'lh', 'E4 . . . . . . .'), H('FM', 'lph', 'D4 . . . G4 . . .'), H('FM', 'ph'), H('CM', 'lph', 'E4 . . . C5 . . .'), H('CM', 'ph'), H('GM', 'lph', 'D5 . . . . . . .'), H('GM', 'ph'), H('EM', 'lph', 'B4 . . . . . . .'), H('EM', 'phd', None, F8),      # the ark goes over
 H('Am', 'h'), H('Am', 'hd', None, F8),                                                                                                                                                  # the door
 H('Am', 'lph!', 'E5 . . . C5 . . .'), H('Am', 'lph', 'A4 . . . . . . .'), H('FM', 'lph', 'D5 . . . C5 . . .'), H('FM', 'lph', 'A4 . . . . . . .'), H('Dm', 'lph', 'F5 . . . E5 . . .'), H('EM', 'lph', 'B4 . . . . . . .'),      # the hall
 H('Am', 'hd', None, HB), H('Am', 'hd', None, HB), H('Am', 'hd', None, HB), H('FM', 'hd', None, HB), H('FM', 'hd', None, HB), H('Dm', 'td', None, HB), H('Dm', 'ptd', None, HB), H('EM', 'ptd', None, Z8), H('EM', 'pbd', None, F8),      # twelve
 H('AM', 'h!'), H('AM', 'hd', None, F8)] + THEME[:5] + [H('GM', 'lbpd', 'D5 . B4 . D5 . G5 .', F8),                                                                                         # out, and running
 H('Am', 'th', None, T8), H('Am', 'th', None, T8), H('FM', 'pt', None, T8), H('EM', 'pbd', None, F8), H('AM', 'lbpd!', 'C#5 . E5 . A5 . . .', G8), H('AM', 'lbpd', 'E5 . . . C#5 . E5 .', M8), H('DM', 'lbpd', 'F#5 . . . A5 . . .', G8), H('EM', 'lbpd', 'G#5 . . . E5 . . .', F8),   # the fire
 H('Am', 'h!'), H('Am', 'h'), H('A#M', 'hd', None, HB), H('A#M', 'hd', None, F8),                                                                                                          # an eye
 H('Am', 'bpd!', None, G8), H('A#M', 'bpd', None, M8), H('Am', 'bpd', None, G8), H('D#M', 'bpd', None, M8), H('EM', 'bpd', None, F8),                                                       # who lives here
 H('FM', 'lbpd!', 'F5 . . . A5 . . .', G8), H('GM', 'lbpd', 'G5 . . . D5 . . .', M8), H('EM', 'pbd', None, F8),                                                                             # the leap
 H('Am', 'd!', None, 'S . S . S . S .'), H('Am', 'd', None, 'S . S . S . S .'), H('Am', 'pd', None, 'S . . . . . . .'), H('AM', 'h'), H('AM', 'lbpd!', 'A4 . C#5 . E5 . A5 .', G8), H('AM', 'lbpd', 'A5 . . . E5 . C#5 .', M8), H('AM', 'ph!')]      # (the name is said before the tune comes in)
STORY = [H('CM', 'lph!', 'C5 . . E5 . . G5 .'), H('CM', 'lph', '. . . . E5 . . .'), H('FM', 'lph', 'A5 . . . G5 . F5 .'), H('FM', 'lph', 'E5 . . . C5 . . .'), H('GM', 'lph', 'D5 . . E5 . . D5 .'), H('GM', 'lph', 'B4 . . . . . . .'), H('Am', 'ph', None, T8),                 # leaving home
 H('Am', 'lph', 'E5 . . . C5 . . .'), H('Am', 'lph', 'A4 . . . . . . .'), H('FM', 'lph', 'C5 . . . A4 . . .'), H('FM', 'ph'), H('Dm', 'h'), H('EM', 'h'),                                      # frozen
 H('Am', 't!', None, T8), H('Am', 't', None, T8), H('CM', 't', None, T8), H('CM', 't', None, T8), H('GM', 't', None, T8), H('GM', 'pt', None, T8), H('Dm', 'ptd', None, Z8), H('EM', 'ptd', None, F8),      # the wardens
 H('Am', 'lbh!', 'A4 . . C5 . . E5 .'), H('FM', 'lbh', 'D5 . . . . . G5 .'), H('FM', 'th'), H('GM', 'th'), H('EM', 'pbd', None, F8),                                                          # number twelve
 H('Am', 'ph'), H('Am', 'lph', 'E5 . . . C5 . . .')] + THEME[2:6] + [H('DM', 'lbpd', 'F#5 . . . A5 . . .', G8), H('DM', 'lbpd', 'D5 . F#5 . A5 . F#5 .', M8), H('EM', 'lbpd', 'E5 . . . G#5 . . .', G8), H('AM', 'lph!', 'A5 . . . . . . .', H8),   # the thaw
 H('Am', 'h'), H('Am', 'h'), H('A#M', 'th', None, T8), H('A#M', 'th', None, T8), H('Am', 'pt', None, T8), H('EM', 'pt', None, F8),                                                             # in the ice
 H('Am', 'bd!', None, H8), H('A#M', 'bd', None, H8), H('EM', 'bpd', None, F8),                                                                                                             # not people
 H('Am', 'lph!', 'A4 . . . C5 . . .'), H('Am', 'lph', 'E5 . . . . . . .'), H('FM', 'lph', 'D5 . . . G5 . . .'), H('FM', 'ph'), H('Dm', 'h'), H('EM', 'h'), H('Am', 'h')]
HOW = [THEME[0], THEME[1], THEME[2], THEME[3], THEME[4], THEME[5], H('GM', 'bpd', None, G8), H('GM', 'bpd', None, G8), H('EM', 'bpd', None, F8),
 H('Am', 'pbd!', None, G8), H('Am', 'pbd', None, G8), H('FM', 'pbd', None, G8), H('EM', 'pbd', None, F8), H('AM', 'lbpd!', 'C#5 . E5 . A5 . . .', G8), H('AM', 'lbpd', 'E5 . . . A5 . . .', M8),                 # a hearth
 H('FM', 'lbpd', 'C5 . F5 . A5 . . .', G8), H('CM', 'lbpd', 'G5 . . . E5 . . .', M8), H('GM', 'lbpd', 'B4 . D5 . G5 . . .', F8), H('Am', 'bpd', None, G8), H('Dm', 'bpd', None, G8), H('EM', 'bpd', None, F8),      # water, ice, a line
 H('Am', 'bpd!', None, G8), H('A#M', 'bpd', None, M8), H('Am', 'bpd', None, G8), H('EM', 'bpd', None, F8), H('Am', 'bpd', None, G8), H('A#M', 'bpd', None, F8),                                             # guardians
 H('Am', 'lph!', 'E5 . . . C5 . . .'), H('FM', 'lph', 'A4 . . . C5 . . .'), H('CM', 'lph', 'E5 . . . G5 . . .'), H('GM', 'lphd', 'D5 . . . . . . .', F8), H('CM', 'lph', 'G5 . . . E5 . . .'), H('GM', 'lph', 'D5 . . . . . . .'), H('EM', 'pd', None, F8)] + THEME[:7] + [H('EM', 'bpd', None, F8),
 H('AM', 'lph!', 'C#5 . . . E5 . . .'), H('AM', 'ph'), H('DM', 'h'), H('AM', 'h')]
WAKE = [H('Am', 'hd', None, HB), H('Am', 'hd', None, HB), H('FM', 'hd', None, HB), H('FM', 'hd', None, HB), H('Dm', 'phd', None, HB), H('EM', 'phd', None, HB), H('EM', 'pbd', None, F8), THEME[0], THEME[1], H('EM', 'pbd', None, F8),
 H('Am', 'lph!', 'A4 . . . C5 . . .'), H('Am', 'ph'), H('FM', 'h'), H('FM', 'h'), H('Dm', 'h'), H('EM', 'ph')]
TEST = [H('Am', ''), H('Am', 'b'), H('EM', 'b'), H('Am', 'l', 'E5 . A5 . B5 . C6 .'), H('Am', 'l', 'D6 . C6 . A5 . A5 .')] + [H(c, 'lbp', l) for c, l in (('Am', None), ('FM', None), ('CM', None), ('GM', None), ('FM', 'A4 . . . C5 . E5 .'), ('GM', 'D5 . . . G5 . . .'))] + [(c, l, m, d.split()) for (c, l, m, _), d in zip(THEME[:4], ('K . H . S . H .', 'K . H K S . H .', 'K . H . S . H .', 'K . S . S S S S'))] + [H('Am', 'd', None, 'K . H . S . H .'), H('Am', 'd', None, 'K . S . S S S S'), H('Am', ''), H('Am', ''), H('Am', '')]
ORDER = 'bcdpul'; ONLY = {i: ORDER[:k] for i, k in zip(range(1, 11), (1, 1, 6, 6, 1, 2, 3, 4, 5, 6))} | {3: 'l', 4: 'l'}      # the sound screens (cinema.PARTS): in this half bar only these voices
SCORE = dict(title=TITLE, menu=MENU, intro=INTRO, story=STORY, how=HOW, wake=WAKE, out0=TEST, out1=TEST, out2=TEST); SCENES = C.FILMS; LEN = dict(C.SHOWN)
NARR, ARK, SOME = ('James', .85, .85), ('Susan', .85, 1.), ('Sean', .8, .85)                      # who: voice, speed, pitch
SAY = dict(title=[], menu=[], intro=[(456 + 76, 'Twelve. Wake up.', *ARK), (1344 + 66, 'Hibernaut.', *NARR)], story=[(168 + 144 + 192 + 62, 'Number twelve.', *NARR), (1248 - 74, 'Go back to sleep.', *SOME)], how=[(LEN['how'] - 66, 'Go and light it.', *NARR)], wake=[(44, 'Twelve. Wake up.', *ARK), (168 + 72 + 40, 'Find out why.', *SOME)], out0=[(3, 'Speaker.', *NARR)], out1=[(3, 'Cassette.', *NARR)], out2=[(3, 'Both.', *NARR)])          # few and short: speech is rougher than music here
VOICE = {'A': (81, .05), 'N': (69, .045), 'X': (52, .06)}                                             # who writes: about which note, for how long
def effects(f, bang, riser, zoom, beep, m, cue):
    """what goes with the pictures"""
    s = lambda k: C.start(f, k); w = lambda n: C.where(f, n)
    def crack(p, n=5):
        for k in range(n): m.noise('x', cue(p + k * 2 + k * k % 3), .03, 9000, 3500, .6)
    def clang(p, n=45): m.tone('y', cue(p), .5, lambda q: hz(n) * (1 + .02 * np.sin(q * 170)), lambda q: .5 * np.exp(-q / .16) + .02); m.noise('x', cue(p), .09, 5200, 1200, .7)
    if f[:3] == 'out': q = 17 * 24; zoom(q, .22, 1500, 300); zoom(q + 6, .22, 1500, 300); bang(q + 12, .5); beep(q + 26, 76); beep(q + 30, 81, .2); riser(q + 36, 10, 110, 9)
KEY = -5; TOP = midi('E5')                                                              # the films sound a fourth lower than they are written, and never higher than this
def band(m, sc):
    """The films' three voices (since 1.9).  Written for the cassette socket, which knows only on and off: what sounds together there swallows one another.  So: the tune between E4 and E5, and nothing else up there;
    the chord is a few plucked notes, an octave under it, and only where the tune does not begin one itself; the bass strikes three times a half bar and dies away.  There is silence between the notes"""
    for i, (ch, lay, l, _) in enumerate(sc):
        T0 = i * 8 * ST; root = midi(ch[:-1] + '3') + KEY; root -= 12 * (root > 52); third = 4 if ch[-1] == 'M' else 3; f0 = snap(hz(root)); tune = lambda n: f0 * just(n - root)
        hits = [s for s in range(8) if 'l' in lay and l[s] not in '.-']
        if 'h' in lay: m.tone('b', T0, 7.6 * ST, f0, lambda q: .07 + .25 * np.exp(-q / .30), T0)
        if 'b' in lay:
            for s, n, k in ((0, 0, 2.4), (3, 0, 2.4), (6, 7, 1.6)): m.tone('b', T0 + s * ST, k * ST, tune(root + n), lambda q: .05 + .33 * np.exp(-q / .11), T0)
        if 't' in lay:
            for s, n in ((0, 0), (4, 7), (6, 0)): m.tone('b', T0 + s * ST, ST, tune(root + n), lambda q: .04 + .30 * np.exp(-q / .07), T0)
        for j, s in enumerate(hits):
            e = hits[j + 1] if j + 1 < len(hits) else 8; n = midi(l[s]) + KEY; d = (e - s) * ST; assert n <= TOP, (ch, l)
            sing = lambda q, n=n: tune(n) * (1 + .004 * np.clip(q / .25 - 1, 0, 1) * np.sin(2 * np.pi * 5.2 * q)); m.tone('l', T0 + s * ST, d * .95, sing if e - s > 4 else tune(n), lambda q: .15 + .22 * np.exp(-q / .16), T0)
        if 'p' in lay:
            tri = sorted((root + k - 48 - 7) % 12 + 55 for k in (0, third, 7))                          # G3 to F#4
            for s, k in ((2, 0), (4, 2), (5, 1), (7, 2)) if 'l' in lay else ((0, 0), (2, 1), (3, 2), (5, 1), (6, 2)):
                on = max([h for h in hits if h <= s], default=None)
                if on is not None and (midi(l[on]) + KEY - tri[k]) % 12 == 0: k = (k + 1) % 3      # (not the tune's own note: it would take from it)
                if s not in hits: m.tone('p', T0 + s * ST, ST * 1.1 if s < 7 else ST * .95, tune(tri[k]), lambda q: .025 + .17 * np.exp(-q / .075), T0)
def render(f, t, out):
    """the sum of all pulses at the times t"""
    six = f[:3] == 'out'; m = Mix(t, out, six); drums = []; sc = SCORE[f]; assert len(sc) * 24 == LEN[f], (f, len(sc) * 24, LEN[f])
    said = [(p * PIC - .05, p * PIC + len(y) / SR + .05) for (p, *_), y in zip(SAY[f], voices(f))]
    if not six:                                                                           # nothing begins, or goes on, while somebody speaks
        whole = m.tone; wait = lambda t0, d: min([d] + [max(0., a - t0) for a, e in said if t0 < e and t0 + d > a])
        def tone(v, t0, d, f_, duty, org=None): e = wait(t0, d); assert v != 'l' or e == d, (f, 'the tune is cut at', t0); return whole(v, t0, e, f_, duty, org) if e > .03 else None
        m.tone = tone
    if not six: band(m, sc); drums = [(i * 8 * ST + s * ST, k) for i, (_, lay, _, dr) in enumerate(sc) for s, k in enumerate(dr) if k != '.' and not any(a - .1 < i * 8 * ST + s * ST < e for a, e in said)] + [(i * 8 * ST, 'C') for i, h in enumerate(sc) if '!' in h[1]]
    for i, (ch, lay, l, dr) in enumerate(sc if six else ()):
        m.only = ONLY.get(i) if f[:3] == 'out' else None; T0 = i * 8 * ST; r = midi(ch[:-1] + '2'); r -= 12 * (r > 45); major = ch[-1] == 'M'; third = 4 if major else 3; tri = [r + 24, r + 24 + third, r + 31, r + 36]; tri = [n - 12 * (n > 76) for n in tri]
        root = r + 12; f0 = snap(hz(root)); tune = lambda n: f0 * just(n - root)                      # everything in this half bar hangs on its bass
        if 'h' in lay: m.tone('b', T0, 8 * ST, f0, lambda q: .34 - .20 * np.clip(q / (8 * ST), 0, 1), T0)
        if 'b' in lay:
            for s, n in enumerate((0, None, 12, 0, 7, None, 12, 7)):
                if n is not None: m.tone('b', T0 + s * ST, ST * (2 if s in (0, 4) else 1) * .94, tune(root + n), lambda q: .46 - .30 * np.clip(q / (ST * 1.6), 0, 1), T0)
        if 't' in lay:
            for s, n in ((0, 0), (3, 0), (4, 7), (6, 12)): m.tone('b', T0 + s * ST, ST * .7, tune(root + n), lambda q: .42 * np.exp(-q / .07) + .05, T0)
        if 'l' in lay:
            s = 0; own = [(n + root % 12) % 12 for n in (0, third, 7)]
            while s < 8:
                k = 1
                while s + k < 8 and l[s + k] == '.': k += 1
                if l[s] not in '.-':
                    n = midi(l[s]); d = k * ST; sing = lambda q, n=n: tune(n) * (1 + .005 * np.clip(q / .2 - 1, 0, 1) * np.sin(2 * np.pi * 5.5 * q))
                    m.tone('l', T0 + s * ST, d * .96, sing if k > 4 else tune(n), lambda q: .12 + .30 * np.exp(-q / .17), T0)
                    if six: u = next(n - j for j in range(3, 12) if (n - j) % 12 in own); m.tone('u', T0 + s * ST, d * .94, tune(u), lambda q: .08 + .14 * np.exp(-q / .2), T0)
                s += k
        if 'p' in lay:                                                                                # the chord, one note after another
            for s in range(16): n = tri[(0, 1, 2, 3, 2, 1, 2, 1)[s % 8]]; m.tone('p', T0 + s * ST / 2, ST / 2 * .97, tune(n), lambda q: ((.15 if six else .12) if 'l' in lay else .22) - (.09 if six or 'l' not in lay else .06) * q / (ST / 2), T0)
        if six and set(lay) & set('lpbh'):                                                                    # its inner notes: struck off the beat when it runs, held when it stands
            lo = [n - 12 * (n > 66) for n in tri[1:3]]
            for v, n in zip('cd', lo):
                if 'b' in lay:
                    for s, k in ((2, 1), (3, 2), (6, 2)): m.tone(v, T0 + s * ST, k * ST * .9, tune(n), lambda q: .05 + .12 * np.exp(-q / .13), T0)
                elif set(lay) & set('lp'): m.tone(v, T0, 7.9 * ST, tune(n), lambda q: .05 + .08 * np.exp(-q / .6), T0)
        for s in range(8):
            if dr[s] != '.' and not any(a - .1 < T0 + s * ST < e for a, e in said): drums.append((T0 + s * ST, dr[s]))
        if '!' in lay: drums.append((T0, 'C'))
    m.only = None; render.mix = m
    slim = out and not six                                                                # (at the socket a drum that holds the line up shuts out the tune: thinner there, and shorter)
    for t0, k in drums:
        if slim:
            if k == 'C': m.noise('n', t0 + .055, .14, 3000, 900, 1.1); m.v['n'][m.cut(t0 + .055, .14)[0]] &= (rnd(np.floor(m.cut(t0 + .055, .14)[1] * 1700) + 5) > 0)
            elif k == 'S': m.noise('n', t0, .050, 4200, 1700, .9)
            elif k == 'H': m.noise('n', t0, .006, 8000, 7000)
            else: m.tone('k', t0, .050, lambda q: 55 + 175 * np.exp(-q / .017), lambda q: .30 - 3 * q)
            continue
        if k == 'C': m.noise('n', t0 + .055, .30, 4600, 700, .8)
        elif k == 'S': m.noise('n', t0, .080, 4800, 1700, .5); m.hush(t0, .05)
        elif k == 'H': m.noise('n', t0, .008, 8000, 7000)
        else: m.tone('k', t0, .075, lambda q: 48 + 175 * np.exp(-q / .017), .5); m.tone('n', t0, .030, lambda q: 48 + 175 * np.exp(-q / .017), .5); m.hush(t0, .06)
    # ---- effects
    cue = lambda p: p * PIC
    def bang(p, s): d = .22 + .42 * s; m.noise('x', cue(p), d, 4200, 260, .75); m.noise('y', cue(p), d * .55, 3000, 200); m.hush(cue(p), d * .7)
    def riser(p, k, f0=90, x=10): d = k * PIC; m.tone('x', cue(p), d, lambda q: f0 * x ** (q / d), lambda q: .08 + .36 * q / d); m.hush(cue(p) + d * .5, d * .5)
    def zoom(p, d, f0, f1): m.tone('x', cue(p), d, lambda q: f1 + (f0 - f1) / (1 + np.exp((q / d - .5) * 12)), lambda q: .06 + .40 * np.exp(-((q / d - .5) * 4) ** 2))
    def beep(p, n, d=.12): m.tone('x', cue(p), d, snap(hz(n)), .4)
    if six: effects(f, bang, riser, zoom, beep, m, cue)
    # ---- every letter has its blip: a little voice that goes up and down with the words
    if six and f in SCENES:
        for i in range(LEN[f]):
            c, who = C.letter(f, i)
            if not c or c in ' .,' or any(a <= i * PIC <= e for a, e in said): continue
            n, d = VOICE[who]; h = ord(c) * 7 % 11 - 5
            w = .40 if c in 'AEIOUY' else .26; f1 = hz(n + h); m.tone('x', i * PIC, d, lambda q: f1 * (1 + (.16 if h > 0 else -.12) * q / d), lambda q: w * np.clip((d - q) / .015, .3, 1))
    y = m.total(); y[(t < .03) | (t > LEN[f] * PIC - .05)] = 0; return y
def played_notes(f):
    """every note of a film, without playing it: voice, start, length, pitch"""
    o = []; whole = Mix.tone
    def tone(s, v, t0, d, f_, duty, org=None): o.append((v, t0, d, f_(0.) if callable(f_) else f_))
    Mix.tone = tone
    try: render(f, np.arange(0, LEN[f] * PIC, .01), 0)
    finally: Mix.tone = whole
    return o
# ---------------------------------------------------------------- speech
def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = np.ones(len(f))
    if lo: g *= 1 / (1 + (lo / f) ** 4) ** .5
    if hi: g *= 1 / (1 + (f / hi) ** 8) ** .5
    return np.fft.irfft(X * g, len(x))
def box(x, n): c = np.cumsum(np.concatenate((np.zeros(n // 2 + 1), x, np.zeros(n - n // 2)))); return (c[n:n + len(x)] - c[:len(x)]) / n
def say(text, voice, rate, pitch):
    """one of Windows' own voices (rate 1 = as it speaks), kept in build/say.  No such voice: the build stops"""
    d = os.path.abspath('build/say'); os.makedirs(d, exist_ok=True); fn = os.path.join(d, ''.join(c for c in '%s%d%s' % (voice, rate * 100, text) if c.isalnum()) + '.wav')
    if not os.path.exists(fn):
        ps = """$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]; $null = [Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime]
$as = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Wait-Op($op, $type) { $t = $as.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(); $t.Result }
$s = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer; $v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -eq 'Microsoft %s' } | Select-Object -First 1
if (-not $v) { throw 'no voice %s' }
$s.Voice = $v; $s.Options.SpeakingRate = %.2f; $st = Wait-Op ($s.SynthesizeTextToStreamAsync('%s')) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
$r = New-Object Windows.Storage.Streams.DataReader($st.GetInputStreamAt(0)); $null = Wait-Op ($r.LoadAsync([uint32]$st.Size)) ([uint32]); $b = New-Object byte[] $st.Size; $r.ReadBytes($b); [IO.File]::WriteAllBytes('%s', $b)
""" % (voice, voice, rate, text, fn); f = fn[:-4] + '.ps1'; open(f, 'w').write(ps); subprocess.check_call(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', f]); os.remove(f)
    w = wave.open(fn); rate0 = w.getframerate(); assert w.getsampwidth() == 2 and w.getnchannels() == 1; x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0; x = x / abs(x).max(); k = np.nonzero(np.abs(x) > .01)[0]; x = x[max(0, k[0] - 200):k[-1] + 1500]; x = np.interp(np.arange(0, len(x), rate0 * pitch / SR), np.arange(len(x)), x)
    v = filt(x, 260, 4500); v = v + 1.3 * filt(v, 1500, 4000)
    for n, p in ((2600, .55), (700, .25)): e = np.sqrt(box(v ** 2, n).clip(0)); v = v * (e > .004) / (e + .05 * e.max()) ** p
    return np.tanh(v / np.sort(abs(v))[-len(v) // 400] * 1.5) * .92
def voices(f): return [say(tx, vo, r, pi) for p, tx, vo, r, pi in SAY[f]]
def levels(f):
    """how loud each voice is in each picture (b c d p u l, drums, effects), and all together: for the pictures"""
    n = LEN[f]; t = np.arange(n * 1240) * PIC / 1240; y = render(f, t, 0); v = render.mix.v; w = lambda z: z.reshape(n, 1240).mean(1); o = [w(v[k]) / .36 for k in ORDER] + [w(v['n'] | v['k']) / .36, w(v['x'] | v['y']) / .36]; a = w(abs(y).astype(float))
    for (p, *_), q in zip(SAY[f], voices(f)):
        for i in range(p, min(n, p + int(len(q) / SR / PIC))): j = int((i - p) * PIC * SR); a[i] = max(a[i], 2 * np.abs(q[j:j + int(PIC * SR)]).mean())
    return np.array(o).T, a
def tool(n, *ref):
    """tools/N.cs, compiled if need be"""
    exe, src = os.path.abspath('build/%s.exe' % n.lower()), os.path.abspath('tools/%s.cs' % n)
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-platform:x64', '-out:' + exe, '-r:System.Numerics.dll', src])
    return exe
def once(key, exe, ins, *args):
    """an exe's answer, kept under what went into it"""
    os.makedirs('build/q', exist_ok=True); fn = 'build/q/' + hashlib.md5(b''.join(i.tobytes() for i in ins) + repr((key, args)).encode()).hexdigest()[:16]
    if not os.path.exists(fn):
        w = os.path.abspath('%s_%d' % (fn, os.getpid())); [i.tofile(w + '_%d' % k) for k, i in enumerate(ins)]; subprocess.check_call([exe, w + '_0', w + '_1', w + '_o', *map(str, args)], stdout=subprocess.DEVNULL); [os.remove(w + '_%d' % k) for k in range(len(ins))]; os.replace(w + '_o', fn)
    return np.fromfile(fn, np.int8)
def power(y, hide=()):
    """what the ear gets below 4 kHz and above it (to 16), A-weighted; hide: seconds left out"""
    N = 65536; k = len(y) // N; keep = [i for i in range(k) if not any(a < (i + 1) * N / fizz.R and b > i * N / fizz.R for a, b in hide)]; x = y[:k * N].reshape(k, N)[keep]; f = np.fft.rfftfreq(N, 1 / fizz.R)
    p = (np.abs(np.fft.rfft((x - x.mean(1, keepdims=True)) * np.hanning(N), axis=1)) ** 2).sum(0) * fizz.aw(f) ** 2; return p[f < 4000].sum() + 1e-9, p[f >= 4000].sum() + 1e-9
def track(f, lat):
    """for every time (T, within a picture) at which the kernel writes the latch: the speaker's level, -1 0 or +1, and the cassette socket's, 0 or 1 -> 2 x pictures x writes.  Stops if either would sound scratchy"""
    n = LEN[f]; T = (np.array(lat, np.int64)[None] + np.arange(n)[:, None] * 141360).ravel(); end = n * 141360; t = T / CLK; TT = np.append(T, end).astype(np.int32); gap = np.diff(TT) / CLK; res = []; sp = [(p * PIC, p * PIC + len(y) / SR) for (p, *_), y in zip(SAY[f], voices(f))]; db = lambda a, b: 10 * np.log10(a / b)
    for out in (0, 1):
        want = render(f, t + gap / 2, out); q = once('w', tool('Weave'), (want, TT), 16, 8, -1 if out == 0 else 0, (20, 45)[out]).copy()
        near = np.convolve((want > 1) | (want < out - 1), np.ones(193), 'same') > .5; q = np.where(near, q, np.clip(want, out - 1, 1)).astype(np.int8); moved = 100 * (q != want).mean()      # (the weaver loses its way now and then, and rewrites a twentieth of a second that fitted: only near what does not fit is it heard)
        for (p, *_), y in zip(SAY[f], voices(f)):
            a = p * PIC; i, j = np.searchsorted(t, (a, a + len(y) / SR)); tt = (T[i:j + 1] - T[i]).astype(np.int32); x = np.append(y, np.zeros(400))
            if out == 0: e = box(np.abs(np.append(y, np.zeros(1400))), 1400); q[i:j] = np.where(e[np.clip(((t[i:j] - t[i]) * SR).astype(int), 0, len(e) - 1)] < .03, 0, once('s', tool('Quant'), (x.astype(np.float32), tt), 64, 2500, 1, 8, 1)[:j - i])
            else: g = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (.04 * SR)); q[i:j] = once('s', tool('Quant'), ((x * g + g - 1).astype(np.float32), tt), 64, 2500, 1, 6, 1, 2)[:j - i] > 0        # (two levels: it comes up from the lower one, and goes back to it)
        e = end / CLK; got, meant = fizz.played(q, t, e), fizz.played(want, t, e); lo, hi = power(got, sp); el, eh = power(got - meant, sp); edge = db(lo, hi)
        print('  %-5s %-8s %5.1f s, shrill part %.1f dB under the rest; %.0f%% of the levels moved, that is %.0f dB under the music (%d spoken lines left out)' % (f, OUTS[out], e, edge, moved, db(lo + hi, el + eh), len(sp))); assert edge > 10 or os.environ.get('LOOK'), 'it would sound shrill'; res.append(q.reshape(n, len(lat)))
    return np.array(res)
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); lat = [22 + 114 * k for k in range(1240)]
    for f in sys.argv[1:] or SCORE:
        for z, tag in zip(track(f, lat), ('', '_c')):
            q = z.ravel(); T = (np.array(lat)[None] + np.arange(LEN[f])[:, None] * 141360).ravel() / CLK; y = fizz.played(q, T, LEN[f] * PIC); y = np.convolve(y - np.median(y), np.ones(3) / 3, 'same')[::3]
            w = wave.open('build/snd_%s%s.wav' % (f, tag), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(fizz.R // 3); w.writeframes((y * 16000).astype(np.int16).tobytes()); w.close()
