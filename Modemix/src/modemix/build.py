#!/usr/bin/env python3
"""MODEMIX build:  py modemix/build.py  ->  modemix/out/MODEMIX.VZ
Text, semigraphics and 128x64 graphics on one screen: stacked, side by side and as a window.
Uses OCTOCHROME's kernel generator (octo/build.py) and tune."""
import os, sys, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'octo'))
_s = importlib.util.spec_from_file_location('octo_build', os.path.join(ROOT, 'octo', 'build.py'))
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
import gfx, song

GEN = os.path.join(HERE, 'gen')
OUT = os.path.join(HERE, 'out')
os.makedirs(GEN, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------ the window unit: two writes in each line
BOX_LEN = 15            # 13 NOPs + LD (HL),C (window starts) + LD (HL),B (window ends) = 66 T


def box_unit(n):
    c = K.Code()

    def region(name):
        c.label(name)
        c.lines.append('            db $71,$70' + ',0' * (BOX_LEN - 2))
        c.t += 14 + 4 * (BOX_LEN - 2)
    c.label(n)
    c.i('ld (hl),c', 7)
    c.i('ld (hl),b', 7)
    c.i('ld de,0', 10, n + '_s1')
    c.i('add ix,de', 15)
    c.i('ld a,ixh', 8)
    c.i('cp 0', 7, n + '_d1')
    c.i('sbc a,a', 4)
    c.i("ex af,af'", 4)
    c.i('ld de,0', 10, n + '_s2')
    c.i('add iy,de', 15)
    c.pad(12)
    ra = c.t
    region(n + '_ra')
    c.i('ld a,iyh', 8)
    c.i('cp 0', 7, n + '_d2')
    c.i('sbc a,a', 4)
    c.i('ld e,a', 4)
    c.i("ex af,af'", 4)
    c.i('or e', 4)
    c.i("ex af,af'", 4)
    c.pad(K.LINE_T - c.t)
    assert c.t == K.LINE_T
    c.i('ld (hl),c', 7)
    c.i('ld (hl),b', 7)
    K.voice3(c, n)
    c.pad(15)
    assert c.t - K.LINE_T == ra
    region(n + '_rb')
    c.i('ld e,a', 4)
    c.i("ex af,af'", 4)
    c.i('or e', 4)
    c.i('and $20', 7)
    K.compose(c)
    assert c.t == K.UNIT_T, c.t
    return c.lines


UNITS = [('u_plain', False), ('u_text', True), ('u_gwin', box_unit), ('u_mix1', True), ('u_mix2', True),
         ('u_mwin', box_unit), ('u_copy', K.copy_unit)]

# ------------------------------------------------------------ the frame, as a list of units
T0, T1, G0, G1 = 0x01, 0x11, 0x09, 0x19     # text / graphics, colour set 0 / 1 (bit 0 = speaker)
N_TOP, N_BORDER = 27, 30                    # fixed by the fine sync
N_TEXT = 18                                 # 36 lines: VRAM rows 0-2 in mode 0
N_GFX = 17                                  # 34 lines: rows 3-13 in mode 1 (the mode change adds a line)
N_MIX = 9                                   # 18 lines for each side-by-side strip, then 4 lines to step on
ROW_MIX = 14


def table():
    """(unit, left value, mid-line value) for every unit, then the stack table the kernel RETs through."""
    u = []
    n_copy = -(-96 // K.COPY_N)
    for i in range(n_copy):
        u.append(('u_copy', T0, T0, ('shadow+%d' % (i * K.COPY_N), 'VRAM+%d' % (ROW_MIX * 32 + i * K.COPY_N))))
    u += [('u_plain', T0, T0, None)] * (N_TOP - n_copy)
    u.append(('fsu', T0, T0, None))
    u += [('u_plain', T0, T0, None)] * N_BORDER
    u += [('u_text', T0, T1, None)] * N_TEXT
    u += [('u_gwin', G0, G1, None)] * N_GFX
    for i in range(N_MIX):                  # graphics | semigraphics
        u.append(('u_mix1', G0 if i < 5 else G1, T0, None))
    u += [('u_plain', G1, G1, None)] * 2    # no flip for 3 lines: the 6847 steps to the next row
    for i in range(N_MIX):                  # semigraphics | graphics
        u.append(('u_mix2', T0, G0 if i < 5 else G1, None))
    u += [('u_plain', G1, G1, None)] * 2
    for i in range(N_MIX):                  # a semigraphics window in graphics
        u.append(('u_mwin', G0 if i < 5 else G1, T0, None))
    u += [('u_plain', G1, G1, None)] * 2
    L = ['ktab:       dw %s' % u[0][0]]
    for k, (name, left, mid, cp) in enumerate(u):
        if k:
            L.append('            dw $%02X%02X,%s' % (mid, left, name))
        if cp:
            L.append('            dw %s,%s' % cp)
    L.append('            dw 0,kend')
    pic = len(u) - N_TOP - 1 - N_BORDER
    print('%d picture units = %d lines, %d lines left for the work' % (pic, 2 * pic, 312 - 118 - 2 * pic))
    return '\n'.join(L) + '\n'


# ------------------------------------------------------------ the screen
def screen():
    v = bytearray(2048)

    def text(row, s):
        assert len(s) <= 32, s
        s = s.center(32)
        for i, ch in enumerate(s):
            v[row * 32 + i] = 0x80 if ch == ' ' else ord(ch) & 0x3F
    text(0, 'MODE 0 TEXT: COLOUR SET SPLIT')
    for x in range(32):
        v[32 + x] = 0x8F | ((x // 4) << 4)
    text(2, 'SEMIGRAPHICS KEEP THEIR COLOURS')
    for x in range(32 * ROW_MIX - 96):
        v[96 + x] = 0xAA                    # rows 3-13, mode 1: blue / magenta
    f1 = gfx.font_mode1()
    s = 'MODE 1 WINDOW'
    for i, ch in enumerate(s):
        g = gfx.font_index(ch) * 16
        for col in range(2):
            for y in range(8):
                b, m = f1[g + col * 8 + y], 0
                for k in range(4):
                    p = (b >> (6 - 2 * k)) & 3
                    m = (m << 2) | (p or 2)
                v[(5 + y) * 32 + 3 + i * 2 + col] = m
    for r in range(ROW_MIX + 3, 64):
        for x in range(32):
            v[r * 32 + x] = 0x80
    text(ROW_MIX + 3, 'MODE 1 AND SEMIGRAPHICS')
    text(ROW_MIX + 4, 'ON THE SAME SCANLINES')
    text(ROW_MIX + 5, 'HELLO DAVE AND THE VZ CREW!')
    text(ROW_MIX + 6, 'VIBED BY BPM 2026')
    return bytes(v)


def gen_data():
    # Bars for the side-by-side strips, 64 bytes each so a moving start never needs a wrap
    g = bytes([0x00, 0x05, 0x55, 0x5F, 0xFF, 0xFA, 0xAA, 0xA0] * 8)             # mode 1: 2-pixel steps
    sg = []
    for c in (0, 5, 2, 6, 3, 7, 1, 4):                                          # 8 colours and black
        sg += [0x8F | c << 4, 0x8F | c << 4, 0x8F | c << 4, 0x80]
    L = ['            ALIGN 256', 'sintab:', K.db(gfx.sin_table()),
         'gbars:', K.db(g), 'sbars:', K.db(bytes(sg * 2)), 'screen_img:', K.db(screen())]
    return '\n'.join(L) + '\n'


def main():
    open(os.path.join(GEN, 'kernel.inc'), 'w').write(K.gen_kernel(UNITS))
    open(os.path.join(GEN, 'data.inc'), 'w').write(gen_data() + table())
    open(os.path.join(GEN, 'song.inc'), 'w').write(song.asm())
    binf = os.path.join(OUT, 'modemix.bin')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'zasm.py'), os.path.join(HERE, 'modemix.asm'),
                        '-o', binf, '--sym', os.path.join(OUT, 'modemix.sym')], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    if r.returncode:
        sys.exit(1)
    syms = {n: int(a, 16) for a, n in (l.split() for l in open(os.path.join(OUT, 'modemix.sym')))}
    assert syms['vars_end'] <= 0xB400, 'variables run into the stack'
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'mkvz.py'), binf, os.path.join(OUT, 'MODEMIX.VZ'),
                    '0x8000', 'MODEMIX'], check=True)


if __name__ == '__main__':
    main()
