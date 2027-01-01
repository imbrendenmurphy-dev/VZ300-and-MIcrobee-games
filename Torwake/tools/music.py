"""The tunes: two voices, one on each of the speaker's two lines, played by a loop that does nothing else (src/play.asm), so the picture stands still meanwhile.  A note: letter, # if sharp, octave, then its length in steps (default 1); - is a rest, which lets the last note ring; | is only for reading.
SONGS lie on the card, FANS (the short ones) in memory: (fields to a step, semitones to move it, melody, bass).  The lullaby is the game's own; the others are old and free: Grieg (Morning Mood, In the Hall of the Mountain King), Beethoven (the Moonlight sonata), Greensleeves, Satie (the first Gymnopedie)."""
import re
CH = dict(C='C3 G3 C4 ', F='F2 C3 A3 ', G='G2 D3 B3 ', Am='A2 E3 C4 ', Em='E2 B2 G3 ')
arp = lambda s: ''.join(CH[c] for c in s.split())
LULL = 'E4 2 G4 A4 3 | G4 2 E4 D4 3 | C4 2 D4 E4 2 G4 | D4 5 - | E4 2 G4 A4 3 | C5 2 A4 G4 3 | E4 2 D4 D4 2 E4 | C4 5 - '; LULB = arp('C F C G Am C G G C F F C C G C C')
LMID = '| A4 2 B4 C5 3 | B4 2 G4 E4 3 | A4 2 G4 E4 2 D4 | G4 5 - |'; LMIB = arp('Am F Em C F G G G')
def morning(m, b, t):
    """one round of it, T semitones up"""
    return ' '.join(up(x, t) for x in ('G4 2 E4 2 D4 2 C4 2 D4 2 E4 2 G4 2 E4 2 D4 2 C4 2 D4 E4 D4 E4 G4 2 E4 2 G4 2 A4 2 E4 2 A4 2 G4 2 E4 2 D4 2 C4 6' if m else 'C3 4 G3 2 E3 4 G3 2 ' * 2 + 'C3 4 G3 2 A2 4 E3 2 C3 4 G3 2 C3 6',))
def up(s, t):
    N = 'C C# D D# E F F# G G# A A# B'.split(); f = lambda m: (lambda v: N[v % 12] + str(v // 12))(N.index(m[1]) + 12 * int(m[2]) + t); return re.sub(r'([A-G]#?)(\d)', f, s)
def green(m): return morning(m, 0, 0) + ' | ' + morning(m, 0, 4) + ' | ' + ('G4 2 E4 2 D4 2 C4 2 D4 2 E4 2 | G4 2 E4 2 G4 2 A4 2 E4 2 A4 2 | C5 2 A4 2 C5 2 D5 2 A4 2 D5 2 | G4 2 E4 2 D4 2 C4 2 D4 2 E4 2 | C4 12 ' if m else 'C3 4 G3 2 E3 4 G3 2 | C3 4 G3 2 A2 4 E3 2 | F2 4 C3 2 D3 4 A3 2 | G2 4 D3 2 B2 4 G3 2 | C3 4 G3 2 C3 6 ')
MOON = 'G#3 C#4 E4 ' * 8 + 'A3 C#4 E4 ' * 2 + 'A3 D4 F#4 ' * 2 + 'G#3 C4 F#4 G#3 C#4 E4 G#3 C#4 D#4 F#3 C4 D#4 ' + 'E3 G#3 C#4 G#3 C#4 E4 G#3 C#4 E4 G#4 C#4 E4 ' + 'G#4 G#3 D#4 F#4 G#3 D#4 F#4 G#3 D#4 G#4 G#3 D#4 ' + 'G#4 G#3 C#4 E4 G#3 C#4 E4 G#3 C#4 G#4 G#3 C#4 ' + 'A4 A3 C#4 G#4 B3 E4 F#4 A3 D#4 B4 A3 D#4 ' + 'E4 G#3 B3 ' * 3 + 'E4 3 '
MOOB = 'C#3 12 B2 12 A2 6 F#2 6 G#2 6 G#2 6 C#3 12 C3 12 C#3 12 F#2 3 B2 9 E2 12 '
GR1 = 'C5 4 D5 2 E5 3 F5 E5 2 D5 4 B4 2 G4 3 A4 B4 2 '; GR2 = 'G5 6 G5 3 F#5 E5 2 D5 4 B4 2 G4 3 A4 B4 2 '; GRH = 'C5 4 A4 2 A4 3 G#4 A4 2 B4 4 G#4 2 '; GRE = 'C5 3 B4 A4 2 G#4 3 F#4 G#4 2 A4 6 '
GREEN = 'A4 2 ' + GR1 + GRH + 'E4 4 A4 2 ' + GR1 + GRE + 'A4 6 ' + GR2 + GRH + 'E4 6 ' + GR2 + GRE + 'A4 4 '
_g = dict(A='A2 2 E3 2 A3 2 ', G='G2 2 D3 2 G3 2 ', E='E3 2 B3 2 G#3 2 ', C='C3 2 G3 2 E3 2 '); GREB = '- 2 ' + ''.join(_g[c] for c in 'AAGGAAEE' + 'AAGGAEAA' + 'CCGGAAEE' + 'CCGGAEA') + 'A2 4 '
SATB = ('C2 2 E3 2 G3 2 G2 2 D3 2 F#3 2 ' * 12); SAT = 'B4 2 D5 2 | C5 2 B4 2 F#4 2 | E4 2 F#4 2 G4 2 | D4 6 '; SATM = '- 16 - 8 | - 2 ' + SAT + '| B3 12 | - 12 | - 2 ' + SAT + '| F#4 6 | B4 6 | A3 12 | - 12 | - 12'
MIN = 'D5 2 G4 A4 B4 C5 | D5 2 G4 2 G4 2 | E5 2 C5 D5 E5 F#5 | G5 2 G4 2 G4 2 | C5 2 D5 C5 B4 A4 | B4 2 C5 B4 A4 G4 | '
MINM = MIN + 'F#4 2 G4 A4 B4 G4 | A4 6 | ' + MIN + 'A4 2 B4 A4 G4 F#4 | G4 6 '
MINB = 'G3 4 A3 2 | B3 6 | C4 6 | B3 6 | A3 6 | G3 6 | D4 2 B3 2 G3 2 | D4 2 D3 C4 B3 A3 | B3 4 A3 2 | G3 2 B3 2 G3 2 | C4 6 | B3 2 C4 B3 A3 G3 | A3 4 F#3 2 | G3 4 B3 2 | C4 2 D4 2 D3 2 | G3 4 G2 2 '
KA = 'B3 C#4 D4 E4 F#4 D4 F#4 2 | F4 C#4 F4 2 E4 C4 E4 2 | B3 C#4 D4 E4 F#4 D4 F#4 B4 | A4 F#4 D4 F#4 A4 4 | '; _k = 'F#4 G#4 A#4 B4 C#5 A#4 C#5 2 | D5 A#4 D5 2 C#5 A#4 C#5 '; KB = _k + '2 | ' + _k + '2 | '
_b = dict(B='B2 F#3 B2 F#3 B2 F#3 B2 F#3', X='F2 C#3 F2 C#3 E2 C3 E2 C3', D='D3 A3 D3 A3 D3 A3 D3 A3', F='F#2 C#3 F#2 C#3 F#2 C#3 F#2 C#3', Y='F#2 D3 F#2 D3 F#2 C#3 F#2 C#3')   # a bar each
def king(q, bars): return ''.join((_b[c] if q else ' '.join(n + ' 2' for n in _b[c].split()[::2])) + ' ' for c in bars)   # q: twice as many notes
first = lambda s, n: ' '.join(s.split()[:n])
RING = ' - 3'
SONGS = dict(
    title=(11, 0, LULL + LMID + LULL + '- 12', LULB + LMIB + LULB + 'C3 6 - 6'),
    green=(8, 0, green(1) + ' - 6', green(0) + ' - 6'),
    grey=(15, 0, MOON + ' - 6', MOOB + ' - 6'))
FANS = dict(
    found=(4, 0, 'G4 C5 E5 G5 4' + RING, 'E3 G3 C4 C3 4' + RING),
    chime0=(5, 0, 'C4 3 -', ''), chime1=(5, 0, 'E4 3 -', ''), chime2=(5, 0, 'G4 3 -', ''), chime3=(5, 0, 'A4 3 -', ''),
    boss=(5, 0, KA[:KA.index('|', KA.index('|') + 1)], _b['B'] + ' ' + _b['X']),
    won=(5, 0, 'G4 C5 E5 2 D5 E5 G5 6 - 3', 'C3 2 G3 2 G2 2 C3 6 - 3'),
    deep=(8, 0, 'B3 D4 F#4 2 F4 3 - 2', 'B2 2 B2 2 F2 3 - 2'),
    green1=(8, 0, 'G4 2 E4 2 D4 2 C4 2 D4 2 E4 2 G4 2 E4 2 D4 2 C4 6 - 2', 'C3 4 G3 2 E3 4 G3 2 C3 4 G3 2 C3 6 - 2'))
OWN = dict(fell=(7, 0, 'G4 E4 D4 C4 - B3 G3 4 - 3', 'C3 4 F2 2 G2 4 - 3'))                         # (it lies in the overlay that needs it)
SKIP = {'green1'}
NAMES = list(SONGS); LENS = (1, 2, 3, 4, 6, 8, 12, 16); LOWA, LOWB, HIGH = 52, 36, 82     # note 1 of the melody is E3, of the bass C2 (as MIDI numbers)
def notes(s, t=0):
    """-> [(MIDI number or 0, steps)]"""
    out = []; q = s.replace('|', ' ').split(); i = 0
    while i < len(q):
        m = re.match(r'([A-G])(#?)(\d)$', q[i]); assert m or q[i] == '-', q[i]; n = 12 * int(m[3]) + 12 + 'C D EF G A B'.index(m[1]) + bool(m[2]) + t if m else 0; i += 1; l = 1
        if i < len(q) and q[i].isdigit(): l = int(q[i]); i += 1
        out.append((n, l))
    return out
def pack(ns, low):
    o = []
    for n, l in ns:
        n = n - low + 1 if n else 0; assert 0 <= n <= 31, (n, low); first = True
        while l:
            q = max(v for v in LENS if v <= l); b = LENS.index(q) << 5 | (n if first else 0); o.append(b or 255); l -= q; first = False
    return bytes(o + [0])
def voices(name):
    sp, t, a, b = {**SONGS, **FANS, **OWN}[name]; a, b = notes(a, t), notes(b, t); return sp, a, b
UNIT = (127 * 256 + 370) / 3546900                                                          # seconds: the smallest time of the player, 256 samples of 127 T and what comes between
def tune(n):
    sp, a, b = voices(n); u = round(sp / 50.18 / UNIT); la, lb = sum(l for _, l in a), sum(l for _, l in b); assert not lb or la == lb, (n, la, lb); assert 0 < u < 128
    a, b = pack(a, LOWA), pack(b, LOWB); print('tune %-7s %3d bytes, %5.1f s' % (n, len(a) + len(b) + 3, la * u * UNIT)); return bytes((u | 128 * (n in SONGS or n in SKIP), *divmod(len(a), 256)[::-1])) + a + b
def sectors():
    """a sector for each tune on the card"""
    o = [tune(n) for n in SONGS]; assert max(map(len, o)) <= 512; return b''.join(s.ljust(512, b'\0') for s in o)
def include():
    F = list(FANS); d = lambda s: ','.join(map(str, s))
    return 'MUSTEP: dw %s\nMUSLEN: db %s\nFANS: dw %s\n' % (d(round(440 * 2 ** ((k - 69) / 12) * 65536 * 127 / 3546900) for k in range(LOWB, HIGH + 1)), d(LENS), ','.join('fan_' + n for n in F)) + ''.join('fan_%s: db %s\n' % (n, d(tune(n))) for n in F) + ''.join('F_%s equ %d\n' % (k, F.index(n) + 1) for k, n in (('FOUND', 'found'), ('CHIMES', 'chime0'), ('BOSS', 'boss'), ('WON', 'won'), ('DEEP', 'deep'), ('TUNE', 'green1')))
if __name__ == '__main__': sectors(); include()
