"""The jingles: two voices, one on each of the speaker's two lines, played by a loop that does nothing else (src/play.asm, from TORWAKE 1.5: the player the user approved by ear), so the picture stands still meanwhile.
What is heard while we play is in tools/tunes.py.  A note: letter, # if sharp, octave, then its length in steps (default 1); - is a rest, which lets the last note ring; | is only for reading.
(fields to a step, semitones to move it, melody, bass).  All of it is grown from the hearth's five notes: A C E D G."""
import re
FANS = dict(
    found=(4, 0, 'A4 C5 E5 A5 4 - 2', 'A2 E3 C4 A2 4 - 2'),
    power=(6, 0, 'A4 C5 E5 2 D5 G5 A5 4 - 2', 'A2 E3 A3 2 G3 G2 A2 4 - 2'),
    cradle=(5, 0, 'G4 E4 C4 2 - 1', 'C3 G3 C3 2 - 1'),
    thawed=(9, 0, 'A3 C4 E4 2 D4 2 G4 2 | E4 C4 D4 2 E4 4 - 2', 'A2 E3 A3 2 G2 2 E3 2 | F2 C3 G2 2 A2 4 - 2'),
    frozen=(9, 0, 'G4 D4 E4 2 C4 A3 4 - 2', 'G2 2 E2 2 F2 A2 4 - 2'),
    calm=(9, 0, 'A4 G4 E4 2 C4 D4 E4 4 - 2', 'F3 C4 A3 2 F3 G3 C3 4 - 2'),
    won=(5, 0, 'A4 E4 A4 C5 2 B4 D5 E5 4 - 2', 'A2 2 A2 F2 2 G2 2 A2 4 - 2'),
    fell=(7, 0, 'E4 D4 C4 A3 - G#3 E3 4 - 2', 'A2 4 F2 2 E2 4 - 2'))
LENS = (1, 2, 3, 4, 6, 8, 12, 16); LOWA, LOWB, HIGH = 52, 36, 82     # note 1 of the melody is E3, of the bass C2 (as MIDI numbers)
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
    sp, t, a, b = FANS[name]; a, b = notes(a, t), notes(b, t); return sp, a, b
UNIT = (127 * 256 + 370) / 3546900                                                          # seconds: the smallest time of the player, 256 samples of 127 T and what comes between
def tune(n):
    sp, a, b = voices(n); u = round(sp / 50.18 / UNIT); la, lb = sum(l for _, l in a), sum(l for _, l in b); assert not lb or la == lb, (n, la, lb); assert 0 < u < 128
    a, b = pack(a, LOWA), pack(b, LOWB); return bytes((u, *divmod(len(a), 256)[::-1])) + a + b
def include():
    F = list(FANS); d = lambda s: ','.join(map(str, s))
    return 'MUSTEP: dw %s\nMUSLEN: db %s\nFANS: dw %s\n' % (d(round(440 * 2 ** ((k - 69) / 12) * 65536 * 127 / 3546900) for k in range(LOWB, HIGH + 1)), d(LENS), ','.join('fan_' + n for n in F)) + ''.join('fan_%s: db %s\n' % (n, d(tune(n))) for n in F)
def const(): return {'LOWA': LOWA, 'LOWB': LOWB} | {'J_' + n.upper(): i + 1 for i, n in enumerate(FANS)}
if __name__ == '__main__':
    for n in FANS: sp, a, b = voices(n); u = round(sp / 50.18 / UNIT); print('%-7s %3d bytes %5.1f s' % (n, len(tune(n)), sum(l for _, l in a) * u * UNIT))
