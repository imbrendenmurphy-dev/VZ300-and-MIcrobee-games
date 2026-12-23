#!/usr/bin/env python3
"""The speech player: 27 levels from a three-level speaker  -> src/gen/voiceplay.asm -> build/media/VPLAY.BIN

A sample is one byte (0-26, 13 = silence) and lasts 160 T (22.2 kHz, above hearing).  In that time the latch is written
three times: the first level lasts 13 T, the second 35, the third 112, so level = (13a + 35b + 112c) / 160 with a, b, c
each -1, 0 or +1.  Between writes the next sector comes off the card.  SP reads the samples, so nothing may be called.

It lives in normal high memory at $C800-$CFFF (the film player overwrites it; src/voice.asm loads it again).
Every slot is generated to the exact T-state here; pad() fills what is left over.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = (13, 35, 112); SLOT = sum(W); ORG = 0xC800; TAB = 0xCD00; BUF = (0xC400, 0xC600)
BODY = W[2] - 4 - 4 - 33            # what a slot has left for the card and the keys: 71 T
SPI = 0x39


def pad(t):
    """T-states of nothing (A is lost, the flags are not); up to 3 short where no mix fits"""
    best = {0: []}
    for v in range(1, t + 1):
        for a, n in (('nop', 4), ('ld a,0', 7), ('jp $+3', 10), ('ld (vp_pad),a', 13), ('ld r,a', 9)):
            if v - n in best and (v not in best or len(best[v - n]) + 1 < len(best[v])): best[v] = best[v - n] + [(a, n)]
    v = max(best); assert t - v <= 3 or t < 4, 'cannot fill %d T' % t
    return best[v]


def slot(reg, gap, body, tail=()):
    """one sample (from D or E), then the body in the main registers, then what follows the exx"""
    s = [('ld c,%s' % reg, 4), ('ld a,(bc)', 7), ('ld e,a', 4), ('inc b', 4), ('ld a,(bc)', 7), ('ld (hl),e', 7),
         ('inc de', 6), ('ld (hl),a', 7), ('inc b', 4), ('ld a,(bc)', 7), ('ld b,%d' % (TAB >> 8), 7), gap, ('ld (hl),a', 7), ('exx', 4)]
    assert sum(t for a, t in s[6:8]) == W[0] and sum(t for a, t in s[8:13]) == W[1], sum(t for a, t in s[8:13])
    left = BODY - sum(t for a, t in list(body) + list(tail))
    assert left >= 0, (body, left)
    return s + list(body) + pad(left) + [('exx', 4)] + list(tail)


NOGAP = ('jp $+3', 10); POP = ('pop de', 10)
READ = [('ld a,$FF', 7)] + [('out (SPI),a', 11), ('ini', 16)] * 2


def source():
    A = []
    lab = lambda s: A.append(s + ':')
    def raw(s): A.append('            ' + s)
    def put(c): [raw(a) for a, t in c]
    A.append('            org $%04X\nLATCH       equ $6800\nSPI         equ $%02X' % (ORG, SPI))
    # ---- in: A = the latch (colour set), IXH = $10 a fire button may cut it short, 1 a stick or a key may; IYL = sectors; IXL = bit 0 joystick 1 is there, bit 1 joystick 2.
    #      The card has just sent the first token.
    INIT = []; A_, A = A, INIT                           # (the start goes between the tables: room)
    A.append("""vp_go:      ld (vp_sp),sp
            and $10
            ld c,a
            ld hl,$%04X
            ld d,3
.t:         ld b,27
.u:         ld a,(hl)               ; the colour set goes into the tables
            and $EF
            or c
            ld (hl),a
            inc l
            djnz .u
            ld l,b
            inc h
            dec d
            jr nz,.t
            ld hl,0                 ; what may cut it short: only what is not held already
            ld de,0
            ld a,ixh
            or a
            jr z,.k
            dec a
            jr z,.st
            in a,($2E)
            and $10
            ld l,a
            jr .k
.st:        in a,($2C)
            and $0F
            ld h,a
            in a,($29)
            and $0F
            ld e,a
            ld a,(LATCH)
            and $3F
            ld d,a
.k:         ld a,ixl                ; a joystick that is not there cannot
            rrca
            jr c,.j1
            ld hl,0
.j1:        rrca
            jr c,.j2
            ld e,0
.j2:""" % TAB)
    for n in (0, 1):
        for r, m in (('l', '2E'), ('h', '2C'), ('e', '29'), ('d', 'K')): raw('ld a,%s\n            ld (k%s_%d+1),a' % (r, m, n))
    raw('ld hl,LATCH\n            ld b,%d\n            ld sp,$%04X\n            pop de\n            exx' % (TAB >> 8, BUF[1]))
    raw('ld hl,$%04X\n            ld bc,SPI\n            exx\n            jp sec_0' % BUF[0])
    A = A_; A.append('            jp vp_go\nvp_magic:   db "VP27"               ; at $C803: voice.asm looks for it')
    for n in (0, 1):                                    # sector n goes into BUF[n] while the other plays
        L = lambda s: '%s_%d' % (s, n)
        lab(L('sec'))
        for h in (0, 1):                                # 256 bytes, 128 samples each time (B counts: 0 -> 0)
            lab(L('rd%d' % h)); put(slot('e', NOGAP, READ)); put(slot('d', POP, READ, [('jp nz,' + L('rd%d' % h), 10)]))
        # the checksum, the keys
        put(slot('e', NOGAP, [('ld a,$FF', 7), ('out (SPI),a', 11), ('in b,(c)', 12), ('out (SPI),a', 11), ('in b,(c)', 12)]))
        def key(port, m):
            rd = ('ld a,(LATCH)', 13) if m == 'K' else ('in a,($%s)' % port, 11)
            s = slot('d' if m in ('2E', '29') else 'e', POP if m in ('2E', '29') else NOGAP, [rd, ('cpl', 4), ('and 0;%s' % L('k' + m), 7), ('jp nz,vp_end', 10)])
            for a, t in s:
                if a.startswith('and 0;'): lab(a[6:]); a = 'and 0'
                raw(a)
        key('2E', '2E'); key('2C', '2C'); key('29', '29'); key('', 'K')
        put(slot('d', POP, [('ld b,124', 7)]))
        # look for the next sector's token
        look = [('ld a,$FF', 7), ('out (SPI),a', 11), ('nop', 4), ('in a,(SPI)', 11), ('cp $FE', 7)]
        lab(L('look')); put(slot('e', NOGAP, look + [('jp z,' + L('f1'), 10)]))
        s = slot('d', POP, look + [('jp z,' + L('f2'), 10), ('dec b', 4)], [('jp nz,' + L('look'), 10)])
        i = s.index(('dec b', 4)); s.append(s.pop(i)); j = len(s) - 3                       # (dec b goes last, before the exx: the flags)
        s = s[:j] + [s[-1]] + s[j:-1]; put(s)
        raw('exx                     ; not yet: the level holds until it comes')
        raw('ld de,0'); lab(L('late'))
        raw('ld a,$FF\n            out (SPI),a\n            nop\n            in a,(SPI)\n            cp $FE\n            jr z,%s' % L('lt'))
        raw('dec de\n            ld a,d\n            or e\n            jr nz,%s\n            jp vp_end' % L('late'))
        lab(L('lt')); raw('exx\n            jp ' + L('fin'))
        lab(L('f1')); put(pad(BODY - 50 - 10)); raw('jp ' + L('r1'))   # (the OUT, a NOP, then the IN: no closer than VZDOS has them)
        lab(L('f2')); put(pad(BODY - 50 - 14)); raw('dec b\n            exx\n            jp nz,%s\n            jp %s' % (L('rest'), L('fin')))
        lab(L('rest')); s = slot('e', NOGAP, []); put(s[:-1]); lab(L('r1')); put(s[-1:])
        s = slot('d', POP, [('dec b', 4)], [('jp nz,' + L('rest'), 10)]); i = s.index(('dec b', 4)); d = s.pop(i); s.insert(len(s) - 2, d); put(s)
        # the last two samples: is that all?  Then change buffers
        lab(L('fin')); put(slot('e', NOGAP, [('dec iyl', 8), ('jp z,vp_end', 10), ('ld hl,$%04X' % BUF[1 - n], 10), ('ld b,0', 7)]))
        s = slot('d', ('ld sp,$%04X' % BUF[n], 10), [], [('jp sec_%d' % (1 - n), 10)])
        k = s.index(('exx', 4)); s = s[:k] + [('pop de', 10)] + pad(BODY + 8 - 20) + [('jp sec_%d' % (1 - n), 10)]; put(s)
    A.append("""vp_end:     ld a,($%04X)
            ld (LATCH),a
            ld sp,(vp_sp)
            ret
vp_sp:      dw 0
vp_pad:     db 0
vp_len:     assert $ <= $%04X""" % (TAB + 13, TAB))
    for k in range(3):
        A.append('            org $%04X' % (TAB + 256 * k))
        A.append('            db ' + ','.join('$%02X' % (8 | (0x20, 0, 1)[s // 3 ** k % 3]) for s in range(27)))
        if k == 0: A += INIT; A.append('            assert $ <= $%04X' % (TAB + 256))
    return '\n'.join(A) + '\n'


def build(out):
    g = os.path.join(HERE, 'build', 'voiceplay.asm'); open(g, 'w').write(source())
    r = subprocess.run([sys.executable, os.path.join(HERE, 'tools', 'z80asm.py'), g, out, os.path.join(HERE, 'build', 'voiceplay.sym')], capture_output=True, text=True)
    if r.returncode: sys.exit('voiceplay: ' + r.stdout + r.stderr)
    b = open(out, 'rb').read(); assert len(b) <= 2048; open(out, 'wb').write(b.ljust(2048, b'\0'))


if __name__ == '__main__':
    p = os.path.join(HERE, 'build', 'media'); os.makedirs(p, exist_ok=True); build(os.path.join(p, 'VPLAY.BIN')); print(open(os.path.join(HERE, 'build', 'voiceplay.sym')).read()[-400:])
