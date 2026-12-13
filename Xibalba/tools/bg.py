#!/usr/bin/env python3
"""XIBALBA background art -> build/gen/bgart.asm
Pieces are byte-aligned (4 px wide cells).  Masked pieces store (mask, data) pairs.
Colours: G=0 Y=1 B=2 R=3 ('.' = transparent in masked pieces)."""
import os, random

COL = {'G': 0, 'Y': 1, 'B': 2, 'R': 3}

def pack_row(s):
    """string of 4n pixels -> list of bytes (no mask)"""
    out = []
    for i in range(0, len(s), 4):
        b = 0
        for p in range(4):
            b |= COL[s[i + p]] << (6 - 2 * p)
        out.append(b)
    return out

def pack_masked(s):
    out = []
    for i in range(0, len(s), 4):
        m = 0; d = 0
        for p in range(4):
            c = s[i + p]
            if c == '.':
                m |= 3 << (6 - 2 * p)
            else:
                d |= COL[c] << (6 - 2 * p)
        out += [m, d]
    return out

def rows_of(txt):
    return [r for r in txt.strip('\n').split('\n')]

def db(bs, per=16):
    return '\n'.join('        db ' + ','.join('$%02X' % b for b in bs[i:i + per]) for i in range(0, len(bs), per))

# ------------------------------------------------------------------ surface
def canopy():
    """8 rows x 128 px: leaf mass, light from above, scalloped lower edge into the sky"""
    rnd = random.Random(7)
    W, H = 128, 8
    g = [['G'] * W for _ in range(H)]
    # lower edge: hanging leaf clumps, depth varies
    depth = []
    x = 0
    while x < W:
        w = rnd.choice([5, 6, 7, 8, 9])
        d = rnd.choice([5, 6, 7, 8, 8, 7])
        for i in range(w):
            if x + i < W:
                e = 1 if i in (0, w - 1) else 0
                depth.append(d - e)
        x += w
    for x in range(W):
        for y in range(H):
            if y > depth[x]:
                g[y][x] = 'B'
    # leaf highlights: small yellow arcs, sparse, more near the top
    for _ in range(70):
        x = rnd.randrange(W); y = rnd.randrange(0, 6)
        if g[y][x] == 'G' and (y < 3 or rnd.random() < 0.5):
            g[y][x] = 'Y'
            if x + 1 < W and g[y][x + 1] == 'G' and rnd.random() < 0.6:
                g[y][x + 1] = 'Y'
    return [''.join(r) for r in g]

def bushes():
    """10 rows x 128 px (rows 28-37), masked: '.' where the sky/trunks show"""
    rnd = random.Random(11)
    W, H = 128, 10
    top = [H] * W
    x = 0
    while x < W:
        w = rnd.choice([6, 8, 10, 12])
        h = rnd.choice([4, 5, 6, 7, 8])
        for i in range(w):
            if x + i < W:
                # rounded top
                t = abs(i - (w - 1) / 2) / ((w + 1) / 2)
                hh = int(h - (t * t) * 3)
                top[x + i] = min(top[x + i], H - max(hh, 2))
        x += w - 2
    g = [['.'] * W for _ in range(H)]
    for x in range(W):
        for y in range(top[x], H):
            g[y][x] = 'G'
    for x in range(W):
        t = top[x]
        if t < H and (x % 3 != 0) and rnd.random() < 0.55:
            g[t][x] = 'Y'
    for _ in range(26):
        x = rnd.randrange(W); y = rnd.randrange(H - 3)
        if g[y][x] == 'G' and y >= top[x] + 2:
            g[y][x] = 'Y'
    # bottom row: dark leaf litter edge (green)
    return [''.join(r) for r in g]

TRUNK = """
.RRRRRR.
RRRRRRRR
.RRRYRRR
.RRRYRR.
.RYRYRR.
.RYRRRR.
.RRRRRR.
.RRRRYRR
RR.RRYRR
R..RRRR.
...RYRR.
..RRYRR.
..RRYRR.
..RYRRR.
..RYRRR.
..RRRRR.
..RRRYR.
..RRRYR.
..RYRYR.
..RYRRR.
..RRRRR.
..RRRYR.
.RRRRYRR
.RRYRRRR
RRRYRRRR
RR.RR.RR
"""   # rows 12-37

def ground():
    """rows 38-44: path (38-41) and dirt (42-44), 128 px repeating"""
    rnd = random.Random(3)
    rows = []
    for y in range(7):
        r = []
        for x in range(128):
            if y < 4:
                c = 'Y'
                if y >= 1 and rnd.random() < 0.06:
                    c = 'R'
            else:
                c = 'R'
                if rnd.random() < (0.10 if y == 4 else 0.05):
                    c = 'Y'
            r.append(c)
        rows.append(''.join(r))
    return rows

# pits: cut into the path, rows 38-43 (6 rows).  Left bank, middle, right bank (4 px each)
def pit(kind):
    fill = {'water': 'B', 'tar': 'R', 'swamp': 'G'}[kind]
    if kind == 'swamp':
        return swamp_pit()
    hi = {'water': 'Y', 'tar': 'Y', 'swamp': 'Y'}[kind]
    F = fill
    L = ['YYYY', 'Y' + F * 3, 'Y' + F * 3, 'R' + F * 3, 'RR' + F * 2, 'RRRR' if kind != 'water' else 'RRR' + F]
    R = ['YYYY', F * 3 + 'Y', F * 3 + 'Y', F * 3 + 'R', F * 2 + 'RR', 'RRRR' if kind != 'water' else F + 'RRR']
    # top row of the pit: the surface line, a little lower than the path
    L[0] = 'YY' + F * 2
    R[0] = F * 2 + 'YY'
    mids = []
    for v in range(2):
        m = [F * 4 for _ in range(6)]
        if kind == 'water':
            m[1] = (hi + F * 3) if v == 0 else (F * 2 + hi + F)
            m[3] = (F * 2 + hi + F) if v == 0 else (hi + F * 3)
        elif kind == 'tar':
            m[2] = (F + hi + F * 2) if v == 0 else F * 4
            m[4] = F * 4 if v == 0 else (F * 3 + hi)
        else:
            m[1] = (hi + F * 3) if v == 0 else (F * 3 + hi)
            m[3] = (F * 2 + hi + F) if v == 0 else (F + hi + F * 2)
        m[5] = F * 4
        mids.append(m)
    return L, mids, R

def swamp_pit():
    A, B_ = 'GBGB', 'BGBG'
    L = ['YYGB', 'YGBG', 'YBGB', 'RGBG', 'RRGB', 'RRRR']
    R = ['GBYY', 'BGBY', 'GBGY', 'BGBR', 'GBRR', 'RRRR']
    m0 = ['GBGB', 'BGBG', 'GYGB', 'BGBG', 'GBGB', 'BGBG']
    m1 = ['GBGB', 'BGYG', 'GBGB', 'BGBG', 'GBYB', 'BGBG']
    return L, [m0, m1], R

HOLE = """
YBBBBBBY
RYBBBBYR
RYYYYYYR
RYBBBBYR
RYBBBBYR
RYYYYYYR
RYBBBBYR
"""   # rows 38-44: the shaft opening with the ladder

LADDER = """
.Y....Y.
.YYYYYY.
.Y....Y.
"""   # repeats every 3 rows, masked
LADDER_ROPE = """
..R..R..
.RYYYYR.
..R..R..
"""
LADDER_PEGS = """
.RYY....
........
....YYR.
"""

WALL = """
YRRRYRRR
YRRRYRRR
YYYYYYYY
RRYRRRYR
RRYRRRYR
YYYYYYYY
"""   # repeats every 6 rows (bricks)

# slab for the tunnel and caves: 2 rows; left end, middle(2 variants), right end
SLAB_L = ['.YYY', 'YRRR']
SLAB_M = [['YYYY', 'RRYR'], ['YYYY', 'RRRR'], ['YYYY', 'RYRR'], ['YYYY', 'RRRR']]
SLAB_R = ['YYY.', 'RRRY']
DRIPS = ['RRR.', '.RR.', 'R..R', 'RR..', '..RR', '.R..', 'R.RR', '....']
POOL_M = [['GYGG', 'GGGG'], ['GGGY', 'GGGG']]   # cave pool (green)
BRIDGE_M = [['YYYR', 'BRBB'], ['YRYY', 'BBRB']]  # rope bridge planks
CRACK_M = [['YBYY', 'RRBR'], ['YYYB', 'RBRR']]   # cracked ledge (it crumbles)

# murals: faint dithered carvings on the cave walls ('#' = carved; drawn every other pixel)
MURALS = {
'sun': """
......#..#......
..#...#..#...#..
...#.######.#...
....##....##....
###.#.#..#.#.###
....#......#....
###.#..##..#.###
....##....##....
...#.######.#...
..#...#..#...#..
......#..#......
""",
'serpent': """
..####..................
.#....#.......####......
#.##...#.....#....#.....
#.#.#..#....#..##..#..##
.#..#...#..#..#..#..##.#
....#....##..#....#....#
...#.#......#......####.
..#...#.....#...........
""",
'pyramid': """
..........####..........
..........#..#..........
........########........
........#......#........
......############......
......#..#.##.#..#......
....################....
....#..............#....
..####################..
..#.#.#.#.#.#.#.#.#.#...
########################
""",
'glyphs': """
#######.#######.#######.
#.....#.#.#.#.#.#..#..#.
#.##..#.#.....#.#.###.#.
#.##.##.#.###.#.#.....#.
#..#..#.#.#.#.#.#.#.#.#.
#.....#.#.....#.#.###.#.
#######.#######.#######.
""",
'mask': """
..############..
.#............#.
#..####..####..#
#..#..#..#..#..#
#..####..####..#
#......##......#
#.....####.....#
.#............#.
.#..########..#.
..#..#.##.#..#..
...#........#...
....########....
""",
'spiral': """
..##########....
.#..........#...
#..########..#..
#.#........#..#.
#.#..####...#.#.
#.#.#...#...#.#.
#.#.#.#.#..#..#.
#.#.#..#..#..#..
#..#..#..##..#..
.#..##......#...
..##########....
""",
'column': """
########
#..##..#
#.#..#.#
########
#.####.#
#.#..#.#
########
#..#...#
#.###..#
########
#.#.#..#
#..#.#.#
""",
}

def mural_bytes(txt):
    rows = rows_of(txt)
    w = len(rows[0])
    assert w % 8 == 0 and all(len(r) == w for r in rows), txt
    out = [w // 8, len(rows)]
    for r in rows:
        for i in range(0, w, 8):
            v = 0
            for k in range(8):
                if r[i + k] == '#':
                    v |= 0x80 >> k
            out.append(v)
    return out

def ceil_rows():
    rnd = random.Random(5)
    r0 = ''.join('Y' if rnd.random() < 0.08 else 'R' for _ in range(128))
    r1 = ''
    while len(r1) < 128:
        r1 += 'R' * rnd.randint(3, 7) + '.' * rnd.randint(1, 3)
    return [r0, r1[:128]]

BEDROCK_ROW = 'R'

# decorations (masked), drawn on blue backgrounds
DECOR = {
'stalactite': """
RRRR
.RR.
.RR.
..R.
""",
'stalagmite': """
..R.
.RR.
.RRY
RRRR
""",
'crystal': """
.G..
GYG.
GGG.
GGYG
""",
'skull': """
.YY.
YRYR
YYYY
.Y.Y
""",
'mushroom': """
.RR.
RYRR
..Y.
.YY.
""",
'bones': """
....
Y..Y
.YY.
Y..Y
""",
'torch': """
.Y..
YRY.
.R..
.R..
""",
'roots': """
.R..
R.R.
..R.
.R..
""",
}

BIG = {
'glyph': """
RRRRRRRR
RYYYYYYR
RYRYYRYR
RYYYYYYR
RYRRRRYR
RYYRRYYR
RYYYYYYR
RRRRRRRR
""",
'urn': """
..YYYY..
...RR...
..RRRR..
.RRYYRR.
.RYRRYR.
.RRYYRR.
..RRRR..
..YRRY..
""",
'spire': """
...R....
...RR...
..RRR...
..RRYR..
.RRRRR..
.RRYRRR.
RRRRRRR.
RRRRRRRR
""",
'crystals': """
...G....
..GYG.G.
..GGG.YG
.G.GGGGG
GYG.GYG.
GGGGGGG.
.GGGGG..
YRRRRRRY
""",
'skeleton': """
........
........
........
.YY.....
YRYY.Y.Y
.YY.YYYY
...Y.Y.Y
........
""",
'face': """
.RRRRRR.
RYYYYYYR
RYRYYRYR
RYYRRYYR
RRYYYYRR
RYRYYRYR
RYYRRYYR
.RRRRRR.
""",
# signposts by the ladders: which way the tunnel leads somewhere
'sign_l': """
..RR....
.RRR....
RRRRRRRR
RRRRRRRR
.RRR....
..RR....
....YY..
....YY..
""",
'sign_r': """
....RR..
....RRR.
RRRRRRRR
RRRRRRRR
....RRR.
....RR..
..YY....
..YY....
""",
'sign_lr': """
..R..R..
.RR..RR.
RRR..RRR
.RR..RR.
..R..R..
...YY...
...YY...
...YY...
""",
}

def main():
    out = ['; generated by tools/bg.py - do not edit']
    can = canopy()
    out.append('bg_canopy: ; 8 rows x 32')
    out.append(db(sum((pack_row(r) for r in can), [])))
    bu = bushes()
    out.append('bg_bushes: ; 10 rows x 32 (mask,data)')
    out.append(db(sum((pack_masked(r) for r in bu), [])))
    tr = rows_of(TRUNK)
    out.append('bg_trunk: ; %d rows x 2 (mask,data)' % len(tr))
    out.append(db(sum((pack_masked(r) for r in tr), [])))
    out.append('TRUNK_H equ %d' % len(tr))
    gr = ground()
    out.append('bg_ground: ; 7 rows x 32')
    out.append(db(sum((pack_row(r) for r in gr), [])))
    for kind in ('water', 'tar', 'swamp'):
        L, mids, R = pit(kind)
        out.append('pit_%s: ; L(6), M0(6), M1(6), R(6)' % kind)
        bs = [pack_row(r)[0] for r in L]
        for m in mids:
            bs += [pack_row(r)[0] for r in m]
        bs += [pack_row(r)[0] for r in R]
        out.append(db(bs))
    out.append('bg_hole: ; 7 rows x 2')
    out.append(db(sum((pack_row(r) for r in rows_of(HOLE)), [])))
    out.append('bg_ladder: ; 3 rows x 2 (mask,data)')
    for lad in (LADDER, LADDER_ROPE, LADDER_PEGS):   # 3 styles, 12 bytes each
        out.append(db(sum((pack_masked(r) for r in rows_of(lad)), [])))
    out.append('slab_bridge: ; 2 variants x 2 rows')
    out.append(db(sum((pack_row(r) for v in BRIDGE_M for r in v), [])))
    out.append('slab_crack: ; 2 variants x 2 rows')
    out.append(db(sum((pack_row(r) for v in CRACK_M for r in v), [])))
    out.append('mural_tab:')
    out.append('        dw ' + ','.join('mural_%s' % n for n in MURALS))
    for n, t in MURALS.items():
        out.append('mural_%s: ; bytes per row, rows, 1 bit per pixel' % n)
        out.append(db(mural_bytes(t)))
    out.append('bg_wall: ; 6 rows x 2')
    out.append(db(sum((pack_row(r) for r in rows_of(WALL)), [])))
    out.append('slab_l: ; mask,data x 2 rows')
    out.append(db(sum((pack_masked(r) for r in SLAB_L), [])))
    out.append('slab_r:')
    out.append(db(sum((pack_masked(r) for r in SLAB_R), [])))
    out.append('slab_m: ; 4 variants x 2 rows')
    out.append(db(sum((pack_row(r) for v in SLAB_M for r in v), [])))
    out.append('slab_drip: ; 8 variants (mask,data)')
    out.append(db(sum((pack_masked(r) for r in DRIPS), [])))
    out.append('pool_m: ; 2 variants x 2 rows')
    out.append(db(sum((pack_row(r) for v in POOL_M for r in v), [])))
    ce = ceil_rows()
    out.append('bg_ceil: ; 2 rows x 32 (mask,data)')
    out.append(db(sum((pack_masked(r) for r in ce), [])))
    out.append('decor_tab:')
    names = list(DECOR) + list(BIG)
    out.append('        dw ' + ','.join('decor_' + n for n in names))
    for i, n in enumerate(names):
        out.append('DEC_%s equ %d' % (n.upper(), i))
    for n in DECOR:
        out.append('decor_%s: ; 4 rows x 1 (mask,data)' % n)
        out.append(db(sum((pack_masked(r) for r in rows_of(DECOR[n])), [])))
    for n in BIG:
        out.append('decor_%s: ; 8 rows x 2 (mask,data)' % n)
        out.append(db(sum((pack_masked(r) for r in rows_of(BIG[n])), [])))
    out.append('DEC_BIG equ %d' % len(DECOR))
    gen = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
    os.makedirs(gen, exist_ok=True)
    open(os.path.join(gen, 'bgart.asm'), 'w').write('\n'.join(out) + '\n')
    print('bg art written')

if __name__ == '__main__':
    main()
