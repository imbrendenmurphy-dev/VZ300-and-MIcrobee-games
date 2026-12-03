#!/usr/bin/env python3
"""TWINMODE build:  py twinmode/build.py  ->  twinmode/out/TWINMODE.VZ
A MODE(1) picture on the left and MODE(0) lettering on the right of the same scanlines.
Uses OCTOCHROME's kernel generator (octo/build.py) and tune."""
import os, sys, subprocess, importlib.util, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'octo'))
_s = importlib.util.spec_from_file_location('octo_build', os.path.join(ROOT, 'octo', 'build.py'))
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
import song

GEN, OUT = os.path.join(HERE, 'gen'), os.path.join(HERE, 'out')
os.makedirs(GEN, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

T0, G0, G1 = 0x01, 0x09, 0x19           # latch: text; graphics, colour set 0 / 1 (bit 0 = speaker)
N_TOP, N_BORDER = 27, 30                # fixed by the fine sync
N_TEXT = 11                             # 22 lines of text; w_in makes it 24 = VRAM rows 0 and 1
ROW = 2                                 # the one VRAM row both windows are made of
N_PIC = 26                              # bands in the windows, plus a solid one above and below


# ------------------------------------------------------------ the band: 4 scanlines
def band():
    """912 T. Starts at T 184 of a line (the right border). For each line: 8 new bytes go into the row in
    the blanking, W1 = left mode, W2 = right mode at the middle of the line. SP runs through the data.
    A = this line's latch value; A' = voice masks; BC, DE, HL = the bytes for the next line."""
    c = K.Code()
    c.label('w_band')

    def before(q):
        """51 T between W1 and W2"""
        t = c.t
        if q == 0:                          # voice 3 moves
            c.i('exx', 4)
            c.i('ld bc,0', 10, 'w_s3')
            c.i('add hl,bc', 11)
            c.i('exx', 4)
        elif q == 1:                        # voice 1 on?
            c.i("ex af,af'", 4)
            c.i('ld a,ixh', 8)
            c.i('cp 0', 7, 'w_d1')
            c.i('sbc a,a', 4)
            c.i("ex af,af'", 4)
        elif q == 2:                        # voice 2 on?
            c.i("ex af,af'", 4)
            c.i('ld e,a', 4)
            c.i('ld a,iyh', 8)
            c.i('cp 0', 7, 'w_d2')
            c.i('sbc a,a', 4)
            c.i('or e', 4)
            c.i("ex af,af'", 4)
        else:                               # voice 3 on?
            c.i("ex af,af'", 4)
            c.i('ld e,a', 4)
            c.i('exx', 4)
            c.i('ld a,h', 4)
            c.i('exx', 4)
            c.i('cp 0', 7, 'w_d3')
            c.i('sbc a,a', 4)
            c.i('or e', 4)
            c.i("ex af,af'", 4)
        c.pad(51 - (c.t - t), 'd')

    for q in range(4):
        a = 'VRAM+%d' % (ROW * 32 + q * 8)
        c.i('ld (%s+4),hl' % a, 16)
        c.i('ld (%s+2),de' % a, 20)
        c.i('ld (%s),bc' % a, 20)
        c.i('ld (LATCH),a', 13)             # W1
        c.i('pop hl', 10)
        c.i('ld (%s+6),hl' % a, 16)
        c.i('xor 8', 7)
        before(q)
        c.i('ld (LATCH),a', 13)             # W2: effective at T 120 + 2 or 3 = byte 16
        t = c.t
        if q == 0:
            c.i('ld de,0', 10, 'w_s1')
            c.i('add ix,de', 15)
        elif q == 1:
            c.i('ld de,0', 10, 'w_s2')
            c.i('add iy,de', 15)
        elif q == 2:
            c.pad(25, 'd')
        if q < 3:
            c.i('xor 8', 7)
        else:
            c.i("ex af,af'", 4)
            c.i('pop de', 10)               # E = next band's left latch value, D = $20
            c.i('and d', 4)
            c.i('or e', 4)
        c.i('pop bc', 10)
        c.i('pop de', 10)
        c.i('pop hl', 10)
        if q == 3:
            c.i('ret', 10)
        assert c.t - t == 62, (q, c.t - t)
        assert c.t == 228 * (q + 1), (q, c.t)
    return c.lines


def w_in():
    """From an ordinary unit (T 0) to the first band (T 184 of the second line)."""
    c = K.Code()
    c.label('w_in')
    c.i('ld (hl),b', 7)
    c.i('ld a,b', 4)
    c.i('pop de', 10)
    c.i('and d', 4)
    c.i('or e', 4)
    K.pad_loop(c, 228 + 184 - c.t - 40)
    c.i('pop bc', 10)
    c.i('pop de', 10)
    c.i('pop hl', 10)
    c.i('ret', 10)
    assert c.t == 228 + 184, c.t
    return c.lines


def w_out():
    """From the last band (T 184) to an ordinary unit (T 0 of the next line)."""
    c = K.Code()
    c.label('w_out')
    c.i('inc de', 6)
    c.i('ld hl,LATCH', 10)
    c.i('pop de', 10)
    c.i('ld b,e', 4)
    c.i('ld c,d', 4)
    c.i('ret', 10)
    assert c.t == 44
    return c.lines


# ------------------------------------------------------------ the picture: 64 x 26, 4 colours a band
HORIZON = 15


def picture():
    """A sunset. Sky bands use colour set 1 (0 buff 1 cyan 2 magenta 3 orange), the sea
    set 0 (0 green 1 yellow 2 blue 3 red). Returns (latch value, 16 bytes) for each band."""
    W = 64
    px = [[0] * W for _ in range(N_PIC)]
    for y in range(N_PIC):
        for x in range(W):
            if y < HORIZON:
                k = y / (HORIZON - 1.0) * 4                                 # magenta to orange
                th = ((x & 1) * 2 + (y & 1) * (1 - 2 * (x & 1)) + 1) / 4.0   # 2x2 dither: 1 2 / 3 0
                p = 3 if k - 1.2 > th * 1.6 else 2
                if math.hypot(x - 25, (y - 11) * 2.0) < 13.5:                # pixels are 2 dots x 4 lines
                    p = 0
            else:
                p = 2
                d = y - HORIZON
                if abs(x - 25) < 12 - d * 0.7 and (x + y * 5) % 7 > d // 3:  # the sun on the water
                    p = 1
                elif (x * 3 + y * 11) % 23 == 0:
                    p = 1
            px[y][x] = p
    for y in range(N_PIC):                                                   # the island
        for x in range(W):
            if y >= 18 and math.hypot((x - 52) / 17.0, (y - 26) / 8.0) < 1:
                px[y][x] = 0
    for y in range(5, 20):                                                   # the palm
        x = int(52 - (19 - y) ** 1.6 * 0.09)
        for dx in (0, 1):
            px[y][x + dx] = 1 if y < HORIZON else 3
    tx = int(52 - 14 ** 1.6 * 0.09)
    for s in (-1, 1):
        for L, drop in ((11, 0.055), (9, 0.13), (7, -0.02)):
            for i in range(L):
                y = int(5 - 1.6 * math.sin(i / L * 2.2) + i * i * drop)
                for dy in (0, 1) if i < L - 3 else (0,):
                    x = tx + s * i
                    if 0 <= y + dy < HORIZON and 0 <= x < W:
                        px[y + dy][x] = 1
    out = []
    for y in range(N_PIC):
        b = bytes(sum(px[y][x + k] << (6 - 2 * k) for k in range(4)) for x in range(0, W, 4))
        out.append((G1 if y < HORIZON else G0, b))
    return out


# ------------------------------------------------------------ the lettering: 3x5 blocks, 7 letters a line
F35 = {
    'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110',
    'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101',
    'I': '111010010010111', 'L': '100100100100111', 'M': '101111111101101', 'N': '110101101101101',
    'O': '111101101101111', 'P': '110101110100100', 'R': '110101110101101', 'S': '011100010001110',
    'T': '111010010010010', 'U': '101101101101111', 'V': '101101101101010', 'W': '101101111111101',
    'X': '101101010101101', 'Y': '101101010010010', 'Z': '111001010100111', 'K': '101101110101101',
    '0': '010101101101010', '1': '010110010010111', '2': '110001010100111', '3': '110001010001110',
    '6': '011100111101111', '8': '111101111101111', ' ': '0' * 15, '!': '010010010000010',
}
GREEN, YELLOW, BLUE, RED, BUFF, CYAN, MAGENTA, ORANGE = range(8)
LINES = [('MODE 0', YELLOW), ('ON THE', GREEN), ('RIGHT', GREEN), ('', 0),
         ('MODE 1', CYAN), ('ON THE', BUFF), ('LEFT', BUFF), ('', 0),
         ('SAME', ORANGE), ('SCAN', RED), ('LINES!', MAGENTA), ('', 0),
         ('MODE 1', BUFF), ('HAS NO', BUFF), ('BLACK', YELLOW), ('', 0),
         ('HI DAVE', CYAN), ('AND ALL', GREEN), ('VZ200', YELLOW), ('VZ300', ORANGE), ('LASER', RED),
         ('210 310', MAGENTA), ('', 0), ('VIBED', BUFF), ('BY BPM', CYAN), ('2026', CYAN), ('', 0)]


def lettering():
    """16 bytes a band: semigraphics with the left / right half lit."""
    rows = []
    for s, col in LINES:
        assert len(s) <= 7, s
        for y in range(6):
            bits = [0] * 32
            x0 = (32 - (len(s) * 4 - 1)) // 2 if s else 0
            for i, ch in enumerate(s):
                for x in range(3):
                    if y < 5 and F35[ch][y * 3 + x] == '1':
                        bits[x0 + i * 4 + x] = 1
            rows.append(bytes(0x80 | col << 4 | bits[x] * 10 | bits[x + 1] * 5 for x in range(0, 32, 2)))
    return rows


# ------------------------------------------------------------ the stack table and the screen
def gen_data():
    L = []
    u = [('u_plain', T0, T0)] * N_TOP + [('fsu', T0, T0)] + [('u_plain', T0, T0)] * (N_BORDER + N_TEXT)
    L.append('ktab:       dw %s' % u[0][0])
    for name, left, mid in u[1:]:
        L.append('            dw $%02X%02X,%s' % (mid, left, name))
    L.append('            dw 0,w_in')
    txt = lettering()
    bar = (G1, b'\xFF' * 16, b'\xFF' * 16)                  # $FF is solid orange in both modes
    # The first 4 dots right of the join look the same in both modes, so the 1 T jitter doesn't show:
    # $F8 = orange block / pixel 3 in set 1, $A8 = blue block / pixel 2 in set 0. Never scrolled.
    edge = {G1: bytes([0xF8]), G0: bytes([0xA8])}
    bands = [bar] + [(l, p, edge[l] + txt[i][1:]) for i, (l, p) in enumerate(picture())] + [bar]
    # each band: [q0 last 2] [q1 q2 q3: 24] [next left value, $20] [next q0 first 6] [next address]
    L.append('            db $%02X,$20' % bands[0][0])
    L.append(K.db(bands[0][1][:6]))
    L.append('            dw w_band')
    L.append('bands:')
    for i, (l, p, t) in enumerate(bands):
        nl, np_ = (bands[i + 1][0], bands[i + 1][1]) if i + 1 < len(bands) else (G1, bytes(16))
        row = p + t
        L.append(K.db(row[6:32], 26))
        L.append('            db $%02X,$20,' % nl + ','.join('$%02X' % b for b in np_[:6]))
        L.append('            dw ' + ('w_band' if i + 1 < len(bands) else 'w_out'))
    L.append('            dw $%02X%02X,u_plain,$%02X%02X,u_plain,0,kend' % (G1, G1, G1, G1))
    L.append('N_PIC       equ %d' % N_PIC)
    L.append('N_TXT       equ %d' % len(txt))
    L.append('lettering:')
    L.append(K.db(b''.join(txt + txt[:N_PIC])))
    v = bytearray(b'\x80' * 2048)

    def text(row, s):
        s = s.center(32)
        for i, ch in enumerate(s):
            v[row * 32 + i] = 0x80 if ch == ' ' else ord(ch) & 0x3F
    text(0, 'ONE SCANLINE, TWO MODES')
    text(1, 'MODE 1')
    v[32:64] = b'\x80' * 32
    for i, ch in enumerate('MODE(1)'):
        v[32 + 4 + i] = ord(ch) & 0x3F
    for i, ch in enumerate('MODE(0)'):
        v[32 + 21 + i] = ord(ch) & 0x3F
    v[ROW * 32:ROW * 32 + 32] = b'\xFF' * 32
    text(ROW + 1, 'HOLD SPACE TO SWAP THE MODES')
    text(ROW + 3, 'VIBED BY BPM 2026')
    L.append('screen_img:')
    L.append(K.db(v[:512]))
    print('%d lines in the kernel' % (2 * N_TEXT + 2 + 4 * len(bands) + 4))
    return '\n'.join(L) + '\n'


def main():
    open(os.path.join(GEN, 'kernel.inc'), 'w').write(
        K.gen_kernel([('u_plain', False)]) + '\n'.join(band() + w_in() + w_out()) + '\n')
    open(os.path.join(GEN, 'data.inc'), 'w').write(gen_data())
    open(os.path.join(GEN, 'song.inc'), 'w').write(song.asm())
    binf = os.path.join(OUT, 'twinmode.bin')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'zasm.py'), os.path.join(HERE, 'twinmode.asm'),
                        '-o', binf, '--sym', os.path.join(OUT, 'twinmode.sym')], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    if r.returncode:
        sys.exit(1)
    syms = {n: int(a, 16) for a, n in (l.split() for l in open(os.path.join(OUT, 'twinmode.sym')))}
    assert syms['vars_end'] <= 0xB400, 'variables run into the stack'
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'mkvz.py'), binf, os.path.join(OUT, 'TWINMODE.VZ'),
                    '0x8000', 'TWINMODE'], check=True)


if __name__ == '__main__':
    main()
