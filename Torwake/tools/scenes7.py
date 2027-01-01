"""The sound test's film: what the film player can do.  Each of its six channels plays the same four bars alone, and then all of them the whole lullaby.  The sound is `voices` in score.py, which keeps to the times here.
The bars are not a guess at the sound: they follow the very notes, each dying away as its pulses do."""
from brush import *
import music as M
ST = 4.; FIRST = 10; SLOT = 52; ALL = FIRST + 6 * SLOT; END = ALL + 48 * 4 + 28          # pictures a step; when the first plays; how long each has; when all do
PHRASE = '|'.join(M.LULL.split('|')[:2]); CHORDS = 'C F C G'; DRUMS = 'KHSH'
NAMES = ('TUNE', 'SECOND VOICE', 'SPARKLE', 'CHORD', 'BASS', 'DRUMS'); BOTH = (0, 3, 4, 5)       # (those the cassette output has too: one_line in score.py)
def hits(tune, bass, p, bars):
    """-> for each channel its notes: when, how long, how loud, how soon it dies away (pictures)"""
    o = [[] for _ in NAMES]; q = p
    for n, l in M.notes(tune):
        if n:
            o[0].append((q, l * ST, 1., 9.)); o[1].append((q, l * ST, .75, 9.))
            if l >= 2: o[2] += [(q + ST + i, 1, .8 - .35 * i / ((l - 1) * ST), 9.) for i in range(int((l - 1) * ST))]
        q += l * ST
    q = p
    for n, l in M.notes(bass): n and o[4].append((q, l * ST, .95, 7.)); q += l * ST
    for b in range(bars): o[3] += [(p + (b * 3 + 1) * ST, ST, .55, 9.), (p + (b * 3 + 2) * ST, ST, .7, 9.)]
    for i in range(bars * 3): c = DRUMS[i % 4]; o[5].append((p + i * ST, 3, dict(K=1., S=.85, H=.45)[c], 1.6))
    return o
_h = None
def level(k, f):
    global _h
    if _h is None:
        _h = [[] for _ in NAMES]; solo = lambda p: hits(PHRASE, M.arp(CHORDS), p, 4)
        for i in range(6): _h[i] += solo(FIRST + i * SLOT)[i]
        for i, e in enumerate(hits(M.LULL, M.LULB, ALL, 16)): _h[i] += e
    return max([g * math.exp(-(f - p) / t) for p, d, g, t in _h[k] if p <= f < p + d] or [0])
def put(I, s, x, y, c):
    for i, ch in enumerate(s):
        for j, d in enumerate(F[ch]):
            for k in range(3):
                if int(d) >> (2 - k) & 1: dot(I, x + 4 * i + k, y + j, c)
def voices(f, n):
    I = new(B); solo = (f - FIRST) // SLOT if FIRST <= f < ALL else -1; al = f >= ALL
    put(I, 'ALL SIX CHANNELS TOGETHER' if al else 'THE FILM PLAYER: SIX CHANNELS', 14 if al else 6, 1, Y); I[7] = G
    for k, s in enumerate(NAMES):
        y = 10 + 8 * k; on = al or k == solo; v = level(k, f) if on else 0; put(I, '%d' % (k + 1), 2, y, Y if on else G); put(I, s, 10, y, Y if on else G); w = int(round(v * 16))
        for b in range(16):
            x = 62 + b * 4; I[y:y + 5, x:x + 3] = (R if b > 11 else Y) if b < w else B
            if b >= w: I[y + 4, x:x + 3] = G
    I[57] = G; t = 'SPEAKER: ALL 6   CASSETTE: 4' if al else '' if solo < 0 else 'SPEAKER AND CASSETTE' if solo in BOTH else 'THE SPEAKER ONLY'
    put(I, t, (W - len(t) * 4 + 1) // 2, 59, Y); return I, 0
VOICES = [(voices, END)]
