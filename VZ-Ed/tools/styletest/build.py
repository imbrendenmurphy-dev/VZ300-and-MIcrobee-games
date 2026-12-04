"""STYLETST: bold and underline on a standard VZ in the 32 x 16 text mode, by switching
the 6847's colour set (green / orange) while each line is being drawn.

    py build.py      -> STYLETST.VZ  (standard VZ300 or VZ200+16K, no expansion; $8000)

bold       = the letter lines (2-9 of 12) of those characters in orange
underline  = the two blank lines under the letters (10-11) in orange (only 11 if bold too)
One character is 4 T wide, so a NOP of delay = one character.  A line is 228 T; the
picture is lines 118-309 and each line of a character starts at T = 58 + 4 * column.

The lock to the beam (IM2 + HALT, then one FSREAD sample at the end of field sync with a
"fine phase" 0-15) is OCTOCHROME's.  Keys: SPACE light / dark green, , and . fine phase.
"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
LINE = 228
W0 = 51                 # start of LD (HL),r so that its write lands on the left edge of column 0

PAGE = [                # *bold*  _underline_  (both can be on at once)
    ' LETTER.TXT   L1     C1    INS  ',
    'Dear VZ friends,',
    '',
    'This is *bold* and this is',
    '_underlined_, in the plain 32x16',
    'text mode of a standard VZ.',
    '',
    '*_Both at once_* works too.',
    '',
    '*Whole lines can be bold.*',
    '_Whole lines can be underlined._',
    'Short _words_ on *one* _line_ are *ok*',
    '',
    'SPACE: light or dark green',
    ', and . : steady the edges',
    ' PHASE 14',
]

def parse(s):
    out = []; b = u = 0
    for c in s:
        if c == '*': b ^= 1
        elif c == '_': u ^= 1
        else: out.append((c, b, u))
    assert len(out) <= 32, (s, len(out))
    return out + [(' ', 0, 0)] * (32 - len(out))

def vz(c, title):
    """VZ-ED's light green, capitals inverse style: code before the light / dark XOR"""
    o = ord(c)
    if 'A' <= c <= 'Z': v = (o - 64) | 0x40
    elif 'a' <= c <= 'z': v = o - 96
    else: v = o & 0x3F
    return (v & 0x3F) | 0x40 if title else v

# ---- exact delays that touch only A and B
STEP = [(4, 'nop'), (7, 'ld a,0'), (9, 'ld a,i'), (10, 'jp $+3'), (12, 'jr $+2')]
def _small():
    best = {0: []}
    for t in range(1, 90):
        for d, ins in sorted(STEP, reverse=True):
            if t - d in best and (t not in best or len(best[t - d]) + 1 < len(best[t])): best[t] = best[t - d] + [ins]
    return best
SMALL = _small()
def delay(t):
    if t in SMALL and t < 60: return list(SMALL[t])
    for n in range(min(255, (t - 2) // 13), 0, -1):        # ld b,n : djnz $  = 7 + 13 (n-1) + 8
        r = t - (7 + 13 * (n - 1) + 8)
        if r in SMALL: return ['ld b,%d' % n, 'djnz $'] + SMALL[r]
    raise ValueError(t)
def long_delay(t):
    out = []
    while t > 3000: out += delay(3000); t -= 3000
    return out + delay(t)

def line_code(flags):
    """one scanline, exactly 228 T: flags = 32 x 0/1 (orange).  HL = LATCH, C = green, D = orange."""
    ev = []; cur = 0
    for c in range(32):
        if flags[c] != cur: cur = flags[c]; ev.append((W0 + 4 * c, cur))
    if cur: ev.append((W0 + 4 * 32, 0))
    out = []; t = 0
    for at, v in ev:
        g = at - t
        while 0 < g < 60 and g not in SMALL: g -= 1              # a 7 T write after 1, 2, 3 or 5 T: up to 1 T early
        out += delay(g) if g else []; t += g
        assert abs(t - at) <= 1, (t, at)
        out.append('ld (hl),d' if v else 'ld (hl),c'); t += 7
    return out + delay(LINE - t), len(ev)

def main():
    rows = [parse(s) for s in PAGE]
    L = []; most = 0
    for r, row in enumerate(rows):
        bold = [b for _, b, _ in row]; und = [u for _, _, u in row]
        for y in range(12):
            code, n = line_code(bold if 2 <= y <= 9 else [u and not b for u, b in zip(und, bold)] if y == 10 else und if y == 11 else [0] * 32)
            most = max(most, n)
            L.append('; row %d line %d' % (r, y)); L += code
    kernel = '\n'.join('        ' + x if x[0] != ';' else x for x in L)
    img = '\n'.join('        db ' + ','.join('$%02X' % vz(c, r == 0) for c, _, _ in row) for r, row in enumerate(rows))
    def dl(p, back):
        instr = {0: ['inc de'], 1: ['ld d,0'], 2: ['nop', 'nop'], 3: ['ld a,i']}
        o = []
        for x in range(16):
            o.append('%s_%d:' % (p, x)); o += ['        ' + s for s in instr[x & 3]] + ['        jp %s_s+%d' % (p, 3 - (x >> 2))]
        return '\n'.join(o + ['%s_s:' % p, '        nop', '        nop', '        nop', '        jp ' + back])
    src = open(os.path.join(HERE, 'styletst.asm')).read()
    src = src.replace('@PRE@', dl('pre', 'preb')).replace('@POST@', dl('post', 'postb'))
    src = src.replace('@PRETAB@', '        dw ' + ','.join('pre_%d' % i for i in range(16))).replace('@POSTTAB@', '        dw ' + ','.join('post_%d' % i for i in range(16)))
    ind = lambda x: '\n'.join('        ' + i for i in x)
    src = src.replace('@LEAD@', ind(long_delay(27 * 456 - 10))).replace('@P1@', ind(delay(254))).replace('@P2@', ind(delay(332)))
    src = src.replace('@BORDER@', ind(long_delay(30 * 456 - 3))).replace('@KERNEL@', kernel).replace('@IMG@', img)
    g = os.path.join(HERE, 'gen.asm'); open(g, 'w').write(src)
    b = os.path.join(HERE, 'styletst.bin')
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'zasm.py'), g, '-o', b, '--sym', os.path.join(HERE, 'styletst.sym'), '--start', '0x8000'], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    if r.returncode or 'ERROR' in r.stdout: sys.exit(1)
    d = open(b, 'rb').read()
    open(os.path.join(HERE, 'STYLETST.VZ'), 'wb').write(b'VZF0' + b'STYLETST'.ljust(17, b'\0') + b'\xf1\x00\x80' + d)
    print('STYLETST.VZ %d bytes, at most %d colour changes on a line' % (len(d) + 24, most))

if __name__ == '__main__': main()
