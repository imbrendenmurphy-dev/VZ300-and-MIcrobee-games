"""Tunes in letters: a note, # if sharp, its octave, then its length in steps (default 1); - is a rest.  FANS are played over a still picture, two voices (src/play.asm):
(fields to a step, semitones to move it, melody, bass, may fire end it)"""
import re
SH = {1: 'G4 2 C5 D5 2 E5 G5 2 E5 D5 2 C5', 2: 'A4 2 C5 D5 2 C5 A4 3 G4 3', 3: 'G4 2 C5 D5 2 E5 G5 2 A5 G5 2 E5', 4: 'D5 3 E5 2 C5 D5 6', 5: 'F5 2 E5 D5 2 C5 A4 2 C5 G4 2 A4', 6: 'C5 2 E5 D5 2 B4 C5 6', 7: 'A5 3 G5 2 E5 A5 2 B5 C6 3', 8: 'B5 2 G5 A5 2 F5 G5 3 E5 3'}
CH = dict(C='C3 3 G3 3 ', F='F2 3 C3 3 ', G='G2 3 D3 3 ', A='A2 3 E3 3 '); HARM = {1: 'CC', 2: 'FC', 3: 'CC', 4: 'GG', 5: 'FF', 6: 'GC', 7: 'FF', 8: 'GC'}
def tune(*bars): return ' '.join(SH[b] for b in bars), ''.join(CH[c] for b in bars for c in HARM[b])
SHANTY1, SHANTB1 = tune(1, 2); SHANTY2, SHANTB2 = tune(1, 2, 6); SHANTY4, SHANTB4 = tune(1, 2, 7, 6)
FANS = dict(title=(9, 0, *tune(1, 2, 3, 4, 1, 2, 5, 6, 7, 8, 5, 6), 1), ebb=(9, 0, 'G5 2 E5 2 D5 2 A4 5 - ', 'C3 6 F2 6', 0), flow=(9, 0, 'A4 2 D5 2 E5 2 G5 5 - ', 'F2 6 C3 6', 0), found=(6, 0, 'G4 A4 B4 C5 2 E5 2 G5 5', 'G3 3 C3 4 G3 5', 0),
    home=(8, 0, 'E5 2 D5 C5 2 G4 C5 D5 E5 4 -', 'C3 3 F2 3 G2 3 C3 4', 0), sun=(8, 0, 'C5 D5 E5 G5 2 C6 3 A5 2 G5 3', 'A2 4 F2 4 C3 5', 0), still=(13, 0, 'E5 3 C5 3 A4 4 -', 'A2 6 E2 5', 0),
    bell=(13, 0, 'C4 5 G4 5', 'C2 5 G2 5', 0))
LENS = (1, 2, 3, 4, 6, 8, 12, 16); LOWA, LOWB, HIGH = 54, 36, 84     # note 1 of the melody is F#3, of the bass C2 (as MIDI numbers)
UNIT = (127 * 256 + 370) / 3546900                                    # seconds: the smallest time of the player
def notes(s, t=0):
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
        while l: q = max(v for v in LENS if v <= l); o.append(LENS.index(q) << 5 | (n if first else 0) or 255); l -= q; first = False
    return bytes(o + [0])
def include():
    d = lambda s: ','.join(map(str, s)); o = 'MUSTEP: dw %s\nMUSLEN: db %s\nFANS: dw %s\n' % (d(round(440 * 2 ** ((k - 69) / 12) * 65536 * 127 / 3546900) for k in range(LOWB, HIGH + 1)), d(LENS), ','.join('fan_' + n for n in FANS))
    for n, (sp, t, a, b, end) in FANS.items(): a, b = notes(a, t), notes(b, t); assert sum(l for _, l in a) == sum(l for _, l in b), n; a, b = pack(a, LOWA), pack(b, LOWB); o += 'fan_%s: db %s\n' % (n, d(bytes((round(sp / 50.18 / UNIT) | 128 * end, len(a) & 255, len(a) >> 8)) + a + b))
    return o
