#!/usr/bin/env python3
"""py game/build.py   builds game/release/SPILL.VZ and SPILLWAY.DAT (filming the canyon first if its pictures are out of date)"""
import os, sys, subprocess, zlib, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(ROOT, 'game')); sys.path[:0] = ['tools', '../tools']
import numpy as np
import canyon
from r3d import *
import hud
VZ = '../../VZonPC/tools/'; C = dict(G=0, Y=1, B=2, R=3); UNIT = 2048

GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
def text(s): return 'db ' + ','.join(str(GL.index(c)) for c in s) + ',$FF'


def art(rows, four=1):
    """rows of letters ('.' clear) -> a sprite for draw.asm"""
    w = len(rows[0]); rows = [r + '.' * (-w % 4) for r in rows]; w = len(rows[0]); n = w // 4 + 1; out = b''
    for sh in range(4) if four else (0, 2):
        for r in rows:
            r = '.' * sh + r + '.' * (n * 4 - w - sh)
            for c in range(n):
                q = r[c * 4:c * 4 + 4]; m = v = 0
                for ch in q: m = m << 2 | (3 if ch == '.' else 0); v = v << 2 | (0 if ch == '.' else C[ch])
                out += bytes((m, v))
    sz = n * len(rows) * 2; return bytes((n, len(rows), four, sz & 255, sz >> 8)) + out
def disc(w, h, cols):
    """a ball: cols from the rim in"""
    o = []
    for y in range(h):
        r = ''
        for x in range(w): d = math.hypot((x + .5 - w / 2) / (w / 2), (y + .5 - h / 2) / (h / 2)); r += '.' if d > 1 else cols[min(len(cols) - 1, int((1 - d) * len(cols)))]
        o.append(r)
    return o
def blast(w, h, k, seed):
    p = Pic('B'); p.a[:] = 9; boom(p, 64, 32, w / 2, k, seed); a = p.a[32 - h // 2:32 - h // 2 + h, 64 - w // 2:64 - w // 2 + w]; return [''.join('.' if v == 9 else 'GYBR'[v] for v in r) for r in a]


SIGHT = ["GGG.......GGG", "G...........G", ".............", ".............", "......G......", ".............", ".............", "G...........G", "GGG.......GGG"]
LOCK = ["YYY.......YYY", "Y...........Y", "Y...........Y", "......Y......", "....YY.YY....", "......Y......", "Y...........Y", "Y...........Y", "YYY.......YYY"]
RIGHT = ["YY...YY.....", ".YYY..YYY...", "...YYY..YYY.", ".....YYY.YYY", "...YYY..YYY.", ".YYY..YYY...", "YY...YY....."]
MSG = [(0, ('KIT, THIS IS VIXEN.', 'GET US TO THE CORE.')), (3, ('PYLONS AHEAD.', 'FOLLOW THE ARROWS.')), (1, ('BOMBER IN THE CANYON!', 'IT TAKES FIVE HITS.')), (0, ("THAT'S THE TALON.", 'DO NOT LET GO.'))]


def panel(talk=None):
    p = Pic('B'); hud.hud(p, 0, 0, 1.0, (), talk); a = p.a[52:].copy()
    if talk is None: a[2:7, 103:] = C['B']; a[8:11, :28] = a[8:11, 80:] = C['B']
    return np.packbits(np.stack([a >> 1, a & 1], -1).reshape(12, 256).astype(np.uint8), axis=1).tobytes()


def data():
    """-> the 10K for $C000, symbols"""
    out = bytearray(2); sy = {}
    def put(name, b): sy[name] = 0xC000 + len(out); out.extend(b)
    def table(name, items):
        at = []
        for b in items: at.append(0xC000 + len(out)); out.extend(b)
        put(name, b''.join(bytes((a & 255, a >> 8)) for a in at))
    edge = lambda rows: rows
    table('A_BURST', [art(blast(w, h, k, w), 0) for w, h in ((12, 8), (20, 14), (32, 22)) for k in (.12, .42, .72)])
    table('A_BALL', [art(disc(w, h, c)) for w, h, c in ((4, 3, 'R'), (4, 3, 'RY'), (6, 5, 'RY'), (8, 6, 'RYY'), (12, 8, 'RYG'), (16, 11, 'RYYG'), (16, 11, 'RYYG'))])
    put('A_SIGHT', art(SIGHT)); put('A_LOCK', art(LOCK)); put('A_RIGHT', art(RIGHT, 0)); put('A_LEFT', art([r[::-1] for r in RIGHT], 0)); put('A_PANEL', panel())
    table('A_RADIO', [panel(m) for m in MSG])
    put('ENEMIES', b''.join(bytes((t.hp, t.pts)) for t in canyon.TARGETS))
    put('BALLT', bytes(min(64, round(64 * (i / 24) ** 1.7)) for i in range(1, 26)))
    put('recip', bytes([0] + [min(255, round(256 / n)) for n in range(1, 60)]))
    ident = zlib.crc32(bytes(out) + open('tools/canyon.py', 'rb').read() + b''.join(open('src/' + f, 'rb').read() for f in sorted(os.listdir('src')))) & 0xFFFF; out[:2] = bytes((ident & 255, ident >> 8)); sy['BUILD_ID'] = ident
    print('drawings and tables: %d of %d bytes' % (len(out), 5 * UNIT)); assert len(out) <= 5 * UNIT; return bytes(out).ljust(5 * UNIT, b'\0'), sy


def pattern():
    b = bytearray(b'FOXFLY01'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    return bytes(b)


def main():
    for d in ('build', 'release'): os.makedirs(d, exist_ok=True)
    film = canyon.film(); assert len(film) == canyon.NP * canyon.NV * UNIT; d, sy = data(); pat = pattern(); a = b = 0
    for x in pat: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
    T = dict(s_title='FOX FORCE FIVE', s_wait='FINDING THE WAY IN', s_press='PRESS FIRE TO FLY', s_name='THE SPILLWAY', s_lost='SHOT DOWN', s_done='YOU REACHED THE CORE!', s_score='SCORE  ', s_hits='HITS   ', s_of=' OF ', s_rank='RANK   ', s_cub='CUB', s_fox='FOX',
             s_ace='ACE', s_again='FIRE TO FLY AGAIN', s_efile='CANT OPEN SPILLWAY.DAT', s_ecard='CARD READ FAILED', s_efrag='SPILLWAY.DAT IS IN TOO MANY BITS', s_eold='SPILLWAY.DAT IS ANOTHER VERSION')
    T['s_efrag'] = 'SPILLWAY.DAT: COPY IT AGAIN'
    with open('build/data.inc', 'w') as f:
        for k, v in dict(sy, PATSUM=b << 8 | a, NUNITS=6 + canyon.NP * canyon.NV, NV=canyon.NV, NENEMY=len(canyon.TARGETS)).items(): f.write('%s equ %d\n' % (k, v))
        f.write('font: db %s\n' % ','.join(str(x) for ch in GL for x in glyph(ch)))      # in the program: messages must work before the film is found
        for k, v in T.items(): f.write('%s: %s\n' % (k, text(v)))
    subprocess.check_call([sys.executable, VZ + 'zasm.py', 'src/main.asm', '-o', 'build/main.bin', '--sym', 'build/main.sym'])
    subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/main.bin', 'release/SPILL.VZ', '0x8000', 'SPILLWAY'])
    with open('release/SPILLWAY.DAT', 'wb') as f: f.write(pat + d + film + bytes(4096))
    print('SPILLWAY.DAT %.1f MB, %d enemies' % (os.path.getsize('release/SPILLWAY.DAT') / 1e6, len(canyon.TARGETS)))


if __name__ == '__main__': main()
