#!/usr/bin/env python3
"""XIBALBA scenery round the loop -> build/gen/scenes.asm
The trail is 16 stretches of 16 screens; scene_map gives each one its scene.
Shapes are 1 bit per pixel: bytes across, rows, then the rows."""
import os, math, random
from bg import rows_of, pack_masked, db

PALM = """
..GG.GG.
GGGGGGGG
GG.YRGGG
G.GYRG.G
...YR..G
...RR...
...YR...
...YR...
..RR....
..YR....
..YR....
..RR....
..YR....
..YR....
..RR....
..YR....
..YR....
...RR...
...YR...
...YR...
...RR...
...YR...
...YR...
..YRRR..
..YRRR..
.YRRRRR.
"""
COLUMN = """
........
........
........
........
........
.Y......
.YY..Y..
.YRY.YY.
.YRYRYR.
.YRYRYR.
.YRYRYR.
.YRYRYR.
.RRRRRR.
.YRYRYR.
.YRYRYR.
.YRYRYR.
.YRYRYR.
.RRRRRR.
.YRYRYR.
.YRYRYR.
.YRYRYR.
.YRYRYR.
.YRYRYR.
YYYYYYYY
RRRRRRRR
YYYYYYYY
"""
DEAD = """
R....R..
RR...R.R
.R..RR.R
.RR.R.RR
..RRR.R.
R..RRRR.
RR..RR..
.RR.RR..
..RRRR..
...RRR..
...RR.R.
...RRRR.
...RRR..
...RR...
...RR...
..RRR...
..RRR...
..RR....
..RR....
..RRR...
..RRR...
...RR...
...RRR..
..RRRR..
..RRRRR.
.RR.RR.R
"""
TRUNKS = {'palm': PALM, 'column': COLUMN, 'dead': DEAD}

def shape_txt(t):
    r = rows_of(t)
    return [[c == '#' for c in x] for x in r]
def prof(W, H, f):
    top = [max(0, min(H - 1, int(round(f(x))))) for x in range(W)]
    return top, [[y >= top[x] for x in range(W)] for y in range(H)]

w = 2 * math.pi / 128
_, HILLS = prof(128, 13, lambda x: 6 - 3.2 * math.sin(w * x * 2) - 2.4 * math.sin(w * x * 3 + 1))
def tri(x, c, half, h):
    d = min(abs(x - c), 128 - abs(x - c))
    return 20 if d > half else 20 - h * (1 - d / half)
rn = random.Random(4); jag = [rn.choice([0, 0, 1]) for _ in range(128)]
pk = [(14, 18, 14), (40, 22, 19), (66, 16, 12), (88, 20, 17), (112, 18, 13)]
ptop, PEAKS = prof(128, 18, lambda x: min([17] + [tri(x, *p) for p in pk]) + jag[x])
SNOW = [[y >= ptop[x] and y <= min(6, ptop[x] + 2 + (x * 5 % 3)) for x in range(128)] for y in range(8)]
def pyramid():
    W, H = 64, 20
    g = [[False] * W for _ in range(H)]
    def box(x0, x1, y0, y1, v=True):
        for y in range(y0, y1):
            for x in range(x0, x1): g[y][x] = v
    box(26, 38, 0, 1); box(27, 37, 1, 4); box(31, 33, 2, 4, False)
    for i in range(4):
        box(22 - i * 6, 42 + i * 6, 4 + i * 4, 8 + i * 4)
        box(22 - i * 6, 42 + i * 6, 7 + i * 4, 8 + i * 4, False)
    box(30, 34, 4, 20)
    return g
PYRAMID = pyramid()
_, VOLCANO = prof(72, 18, lambda x: 0 + (abs(x - 35.5) - 5) ** 0.82 * 1.15 if abs(x - 35.5) > 5 else 1)
LAVA = shape_txt("""
.######.
########
#.####.#
#..##..#
...##...
...#....
..##....
..#.....
""")
SMOKE = shape_txt("""
....###.........
..#######..##...
.##############.
..####.########.
......#####.##..
....#####.......
...####.........
..###...........
""")
SUN = [[(x - 11.5) ** 2 + (y - 11.5) ** 2 <= 138 for x in range(24)] for y in range(16)]
MOON = [[(x - 6) ** 2 + (y - 5) ** 2 <= 26 and (x - 9.5) ** 2 + (y - 3.5) ** 2 > 20 for x in range(16)] for y in range(11)]
CLOUD = shape_txt("""
........#####...........
...####.#######..##.....
..####################..
########################
""")
CANOE = shape_txt("""
.......##.......
.......##.......
#.....###......#
##############.#
.##############.
..############..
""")
_, SHORE = prof(128, 4, lambda x: 1.4 - 1.5 * math.sin(w * x * 3) - math.sin(w * x * 5 + 2))
SHAPES = dict(hills=HILLS, peaks=PEAKS, snow=SNOW, pyramid=PYRAMID, volcano=VOLCANO, lava=LAVA,
              smoke=SMOKE, sun=SUN, moon=MOON, cloud=CLOUD, canoe=CANOE, shore=SHORE)
NAMES = list(SHAPES)

# ---- the scenes: a little drawing list each
R_, Y_, G_, B_ = 0xFF, 0x55, 0x00, 0xAA
def band(row, n, a, b=None): return [1, row, n, a, a if b is None else b]
def shape(n, col, row, colour, dither=0, step=0):
    """col: cells, step: cells it slides left for each screen to the right (wraps at 64)"""
    return [2, NAMES.index(n), col & 63, row, colour, dither, step]
def dots(*l):
    o = [3, len(l)]
    for x, y, c in l:                       # pixel x, row 14-21, on blue
        s = 6 - 2 * (x & 3)
        o += [(y - 14) * 32 + x // 4, (0xAA & ~(3 << s)) | c << s]
    return o
BR = (0xBB, 0xEE)       # blue and red checks
BR1 = (0xBA, 0xAB)      # a touch of red
STARS = [(5,15,1),(13,19,1),(22,16,1),(31,21,1),(38,14,1),(47,18,1),(58,15,1),(66,20,1),(75,16,1),(83,19,1),(91,14,1),(101,18,1),(109,21,1),(118,16,1),(125,19,1)]
# flags: 1 the leaves hang high (open sky), 2 low undergrowth
# leaf highlights: 0 yellow, 1 none, 2 red
SCENES = [
 ('jungle',   0, 0, ('tree', 'tree'), []),
 ('lake',     3, 0, ('palm', 'palm'),
    shape('cloud', 4, 14, Y_, 0, 3) + shape('cloud', 30, 18, Y_, 0, 5) +
    shape('shore', 0, 24, G_, 0, 1) + shape('shore', 32, 24, G_, 0, 1) + band(28, 1, Y_) +
    band(30, 1, 0xA6, 0xA6) + band(32, 1, 0x9A, 0x9A) + shape('canoe', 20, 26, R_, 0, 3)),
 ('ruins',    0, 0, ('column', 'tree'), shape('pyramid', 10, 15, Y_, 1, 2) + shape('pyramid', 40, 17, R_, 1, 3)),
 ('sunset',   0, 2, ('tree', 'palm'),
    band(17, 3, *BR1) + band(20, 18, *BR) + shape('sun', 24, 18, Y_, 0, 0) +
    shape('hills', 0, 25, R_, 0, 2) + shape('hills', 32, 25, R_, 0, 2)),
 ('night',    0, 1, ('column', 'tree'),
    dots(*STARS) + shape('moon', 23, 14, Y_, 0, 0) + shape('pyramid', 6, 16, G_, 0, 2) + shape('pyramid', 36, 18, G_, 1, 2)),
 ('volcano',  1, 2, ('dead', 'dead'),
    band(14, 5, *BR1) + shape('volcano', 10, 17, R_, 0, 2) + shape('lava', 18, 17, Y_, 0, 2) +
    shape('smoke', 19, 10, R_, 1, 2) + shape('hills', 0, 27, R_, 1, 3) + shape('hills', 32, 27, R_, 1, 3)),
 ('highland', 1, 0, ('tree', 'dead'),
    shape('peaks', 0, 16, R_, 1, 1) + shape('peaks', 32, 16, R_, 1, 1) +
    shape('snow', 0, 16, Y_, 0, 1) + shape('snow', 32, 16, Y_, 0, 1)),
]
IDX = {s[0]: i for i, s in enumerate(SCENES)}
MAP = ['jungle', 'jungle', 'lake', 'lake', 'ruins', 'ruins', 'sunset', 'sunset',
       'night', 'night', 'night', 'volcano', 'volcano', 'highland', 'highland', 'jungle']

def main():
    o = ['; generated by tools/scenes.py - do not edit']
    for n, t in TRUNKS.items():
        r = rows_of(t); assert len(r) == 26 and all(len(x) == 8 for x in r), n
        o += ['trunk_%s:' % n, db(sum((pack_masked(x) for x in r), []))]
    o += ['trunk_tree equ bg_trunk']
    o, main_ = ['; generated by tools/scenes.py - do not edit'], o      # main memory, data bank
    o += ['shape_ptrs: dw ' + ','.join('shp_' + n for n in NAMES)]
    for n, g in SHAPES.items():
        W = len(g[0]); assert W % 8 == 0 and all(len(r) == W for r in g), n
        bs = [W // 8, len(g)]
        for r in g:
            bs += [sum(0x80 >> k for k in range(8) if r[i + k]) for i in range(0, W, 8)]
        o += ['shp_%s:' % n, db(bs)]
    bank, o = o, main_
    o += ['scene_map: db ' + ','.join(str(IDX[m]) for m in MAP),
          'scene_ptrs: dw ' + ','.join('scn_' + s[0] for s in SCENES)]
    for n, fl, hi, tr, l in SCENES:
        o += ['scn_%s: db %d,%d' % (n, fl, hi), '        dw trunk_%s,trunk_%s' % tr, db(l + [0])]
    gen = os.path.join(os.path.dirname(__file__), '..', 'build', 'gen')
    open(os.path.join(gen, 'scenes.asm'), 'w').write('\n'.join(o) + '\n')
    open(os.path.join(gen, 'shapes.asm'), 'w').write('\n'.join(bank) + '\n')
if __name__ == '__main__':
    main()
