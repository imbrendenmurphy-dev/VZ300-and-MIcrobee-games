"""vzart.py - the look of SKINK on the VZ300: 8 x 5 pixel tiles in the
MC6847's 128 x 64 four-colour mode (colour set 0), a 3 x 5 font, the
title logo and the Sun Mosaic picture.

A VDG pixel is shown 2 wide and 3 tall, so an 8 x 5 tile is 16 x 15 on
the TV: nearly square.  Four pixels make one video byte (bits 7-6 are the
leftmost pixel).

Pixel letters in the pictures below:
    .  blue (the background: open space)     g  green
    y  yellow                                 r  red
In a themed look, A and B are the theme's two colours.
"""
from tiles import ELEMS, E

GREEN, YELLOW, BLUE, RED = 0, 1, 2, 3
PIX = {'.': BLUE, 'g': GREEN, 'y': YELLOW, 'r': RED, 'b': BLUE}
RGB = [(0x30, 0xD2, 0x00), (0xC1, 0xE5, 0x00), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)]
TW, TH = 8, 5


def grid(s, A=None, B=None, C=None):
    rows = [r for r in s.split('/')]
    assert len(rows) == TH and all(len(r) == TW for r in rows), s
    sub = {'A': A, 'B': B, 'C': C}
    out = []
    for r in rows:
        for ch in r:
            out.append(PIX[sub[ch]] if ch in sub else PIX[ch])
    return tuple(out)


def recol(lk, m):
    """swap colours: m = {from: to}"""
    return tuple(m.get(p, p) for p in lk)


def mirror(lk):
    out = []
    for y in range(TH):
        out += list(lk[y * TW:(y + 1) * TW])[::-1]
    return tuple(out)


def same(lk):
    return [lk] * 8


SPACE_L = grid('......../......../......../......../........')

# ---------------------------------------------------------------- objects
ROCK_L = grid('..yyyy../.yyyyyy./yyyyyyyr/.yyyyrr./..rrrr..')
EGG_L = grid('...gg.../..gygg../.ggggyg./.gyggggg/..gggg..')
GEM_N = grid('...yg.../..yggg../.ygggggr/..ggrr../...rr...')
GEM_B = grid('...yy.../..yyyy../.yyyyyyg/..yygg../...gg...')
GEM_S = grid('y..yg.../..yggg../.ygggggr/..ggrr../...rr...')
GEM_S2 = grid('...yg..y/..yggg../.ygggggr/..ggrr../...rr...')
GEM_A = [GEM_N, GEM_N, GEM_B, GEM_S, GEM_N, GEM_N, GEM_S2, GEM_N]

HATCH = [grid('...gg.../..gygg../.gg.gyg./.gyg.ggg/..gggg..'),
         grid('...gg.../..g.gg../.gg.gyg./.gyg.ggg/..gggg..'),
         grid('..g..g../.gg.rg../ggr..ggg/.ggg.rg./..gggg..')]
HATCH3B = grid('.g....g./gg..rg../gr..ggg./.ggg.rg./..gggg..')

# Skink, the lizard: a green face with yellow eyes
PL_IDLE = grid('.g....g./.gggggg./gyrggyrg/gggggggg/.grrrrg.')
PL_BLINK = grid('.g....g./.gggggg./gggggggg/gggggggg/.grrrrg.')
PL_L1 = grid('.g....../gggggg../yrggyrgg/gggggggg/rrrrgg..')
PL_L2 = grid('.g....../gggggg../yrggyrgg/gggggggg/.rrrrgg.')
PL_U1 = grid('..gggg../.gygggg./gggggggg/.gggygg./..g..g..')
PL_U2 = grid('..gggg../.ggggyg./gggggggg/.gygggg./.g....g.')
PL_DEAD = [recol(PL_IDLE, {GREEN: c, RED: d}) for c, d in
           ((YELLOW, RED), (RED, YELLOW), (YELLOW, GREEN), (RED, YELLOW),
            (YELLOW, RED), (RED, GREEN), (YELLOW, RED), (RED, YELLOW))]
PL = {
    'LK_PLIDLE': [PL_IDLE] * 6 + [PL_BLINK, PL_IDLE],
    'LK_PLLEFT': [PL_L1, PL_L2] * 4,
    'LK_PLRIGHT': [mirror(PL_L1), mirror(PL_L2)] * 4,
    'LK_PLUP': [PL_U1, PL_U2] * 4,
    'LK_PLDEAD': PL_DEAD,
}

# gloom beast: red, horned, yellow eyes
MON_1 = grid('r......r/.rrrrrr./ryyrryyr/rrrrrrrr/r.r..r.r')
MON_2 = grid('.r....r./.rrrrrr./ryyrryyr/rrrrrrrr/.r.rr.r.')
MON_3 = grid('r......r/.rrrrrr./rrrrrrrr/rrrrrrrr/r.r..r.r')
MON_4 = grid('r......r/.rrrrrr./rgyrrgyr/rrrrrrrr/.r.rr.r.')
MONSTER = [MON_1, MON_2, MON_1, MON_2, MON_3, MON_2, MON_4, MON_2]

# spirit: a flickering hooded wisp
SP_1 = grid('..yyyy../.yryyry./.yyyyyy./.yyyyyy./.y.yy.y.')
SP_2 = grid('..yyyy../.yryyry./.yyyyyy./.yyyyyy./y.y..y.y')
SP_3 = grid('..gggg../.grggrg./.gggggg./.gggggg./.g.gg.g.')
SP_4 = grid('..gggg../.grggrg./.gggggg./.gggggg./g.g..g.g')
SPIRIT = [SP_1, SP_2, SP_1, SP_4, SP_3, SP_4, SP_1, SP_2]

SKULL_L = grid('.yyyyyy./yrryyrry/yyyyyyyy/.yyrryy./.y.y.y..')
KEY_L = grid('......../.yy...../yryyyyyy/.yy...yy/........')
KEY_W = grid('......../.gg...../gyggggg./.gg...gg/........')
KEY_A = [KEY_L] * 6 + [KEY_W, KEY_L]
SAFE_L = grid('rrrrrrrr/ryyyyyyr/ryrrryyr/ryyyyyyr/rrrrrrrr')
CAGE_L = grid('gggggggg/g.g..g.g/g.g..g.g/g.g..g.g/gggggggg')
BARRIER_L = grid('yyrryyrr/yrryyrry/rryyrryy/ryyrryyr/yyrryyrr')
CROWN_N = grid('y..y..y./yy.yy.yy/yyyyyyyy/yryyryyr/yyyyyyyy')
CROWN_A = [recol(CROWN_N, m) for m in ({}, {}, {}, {YELLOW: GREEN}, {}, {}, {RED: GREEN}, {})]


def piece(k):
    cols = [YELLOW, RED, GREEN, YELLOW]
    a, b, c, d = (cols[(k + i) % 4] for i in range(4))
    s = 'AAAA.BBB/AAAA.BBB/......../CCC.DDDD/CCC.DDDD'
    out = []
    for ch in s.replace('/', ''):
        out.append(BLUE if ch == '.' else {'A': a, 'B': b, 'C': c, 'D': d}[ch])
    return tuple(out)


PIECE_A = [piece(k // 2) for k in range(8)]


def ring(a, b, c):
    return grid('.AAAAAA./ABBBBBBA/ABCCCCBA/ABBBBBBA/.AAAAAA.', a, b, c)


TRANS_A = [ring('g', 'y', 'r'), ring('y', 'r', 'g'), ring('r', 'g', 'y'), ring('g', 'y', 'r'),
           ring('y', 'r', '.'), ring('r', '.', 'y'), ring('.', 'y', 'r'), ring('y', 'r', 'g')]
SWITCH_L = grid('.y....../..y...../...y..../.rrrrrr./rrrrrrrr')
SWITCHON_L = grid('......y./.....y../....y.../.gggggg./gggggggg')
FUNGUS_A = [grid('g.gg.g.g/.gggggg./gg.gg.gg/.gggggg./g.g.gg.g'),
            grid('.gg.g.g./gggggggg/.gg.gg.g/gggggggg/.g.gg.g.')] * 4
GATE_SHUT = grid('.rrrrrr./rr....rr/r.yyyy.r/r.y..y.r/r.y..y.r')
GATE_OPEN = [recol(grid('.AAAAAA./AABBBBAA/ABBBBBBA/ABByyBBA/ABByyBBA', 'y', 'r'), m) for m in
             ({}, {YELLOW: GREEN}, {}, {RED: GREEN}, {}, {YELLOW: RED, RED: YELLOW}, {}, {RED: GREEN})]
COVER_L = grid('r.r.r.r./.r.r.r.r/r.r.r.r./.r.r.r.r/r.r.r.r.')

# ---------------------------------------------------------------- themes
EARTH_P = 'A.A.A.A./.A.B.A.A/A.A.A.A./.A.A.A.A/B.A.A.A.'


def earth(a, b):
    return grid(EARTH_P, a, b)


# dug earth falling apart (shown for a few frames each)
CRUMBS = [grid(g, 'r') for g in (
    'A...A.A./.A...A.A/..A...A./.A.A...A/A.A.A.A.',
    'A.....A./.....A../..A...../.A....A./A.A.A.A.',
    '......../..A...../......A./.A...A../..A.A.A.',
    '......../......../......../....A.../.A....A.')]


def brick(a, b):
    return grid('AAABAAAA/AAABAAAA/BBBBBBBB/AAAAAAAB/BBBBBBBB', a, b)


def block(a, b):
    return grid('AAAAAAAB/AAAAAAAB/AAAAAAAB/AAAAAAAB/BBBBBBBB', a, b)


def steel(a, b):
    return grid('BAAAAAA./AAAAAAA./AAAAAAA./AAAAAAA./........', a, b)


def theme(name, earth_l, wall_l, steel_l, decor_l):
    cl = list(wall_l)
    cr = list(wall_l)
    for x, y in ((0, 0), (1, 0), (0, 1)):
        cl[y * TW + x] = BLUE
    for x, y in ((7, 0), (6, 0), (7, 1)):
        cr[y * TW + x] = BLUE
    return dict(name=name, EARTH=earth_l, WALL=wall_l, CURVL=tuple(cl), CURVR=tuple(cr),
                SECRET=wall_l, STEEL=steel_l, DECOR=decor_l)


GRASS = grid('......../.g....g./.g.g..g./gg.g.gg./.g.g.g..')
MUSH = grid('......../.rrr..../rryrr.../..y..rr./..y..y..')
TUFT = grid('......../......../.g...g../g.g.g.g./.g.g.g.g')
SPARK = grid('......../...y..../..yyy.../...y..../........')
CRYST = grid('......../...g..../..ggg..g/..gyg.gg/.gggggg.')
FLAME = grid('......../...y..../..yry.../..rrr..y/...r..rr')
DROP = grid('......../..g...../..g...../......g./......g.')
COIN = grid('......../..yy..../.yyyy.yy/..yy.yyy/......y.')

THEMES = [
    theme('SUNLIT', earth('r', 'y'), brick('y', 'r'), steel('r', 'y'), GRASS),
    theme('LOAM', earth('r', 'r'), brick('r', 'y'), steel('r', 'r'), MUSH),
    theme('MOSS', earth('r', 'g'), brick('g', 'r'), steel('r', 'g'), TUFT),
    theme('ICE', earth('r', 'g'), block('g', 'y'), steel('r', 'g'), SPARK),
    theme('CRYSTAL', earth('r', 'y'), block('y', 'g'), steel('r', 'y'), CRYST),
    theme('EMBER', earth('r', 'y'), brick('r', 'y'), steel('r', 'y'), FLAME),
    theme('DEEP', earth('r', 'r'), brick('g', 'y'), steel('r', 'r'), DROP),
    theme('GOLD', earth('r', 'y'), block('y', 'r'), steel('r', 'y'), COIN),
]
THEMED = ('EARTH', 'WALL', 'CURVL', 'CURVR', 'SECRET', 'STEEL', 'DECOR')

LOOK = {
    'SPACE': same(SPACE_L), 'BARRIER': same(BARRIER_L), 'CAGE': same(CAGE_L), 'SAFE': same(SAFE_L),
    'SKULL': same(SKULL_L), 'SWITCH': same(SWITCH_L), 'SWITCHON': same(SWITCHON_L),
    'GATE': same(GATE_SHUT), 'TRANS': TRANS_A, 'PLAYER': PL['LK_PLIDLE'],
    'GEM': GEM_A, 'PIECE': PIECE_A, 'CROWN': CROWN_A, 'KEY': KEY_A,
    'ROCK': same(ROCK_L), 'ROCKF': same(ROCK_L), 'EGG': same(EGG_L), 'EGGF': same(EGG_L),
    'HATCH1': same(HATCH[0]), 'HATCH2': same(HATCH[1]), 'HATCH3': [HATCH[2], HATCH3B] * 4,
    'MONSTER': MONSTER, 'FUNGUS': FUNGUS_A, 'COVER': same(COVER_L),
}
for d in range(4):
    LOOK['SPIRIT%d' % d] = SPIRIT
for k in THEMED:
    LOOK[k] = same(THEMES[0][k])
assert set(LOOK) == set(ELEMS), set(ELEMS) ^ set(LOOK)

EXTRA = dict(PL)
EXTRA['LK_GATEOPEN'] = GATE_OPEN
EXTRA['LK_GATESHUT'] = same(GATE_SHUT)


def pack(pixels):
    """pixels (row-major, width a multiple of 4) -> video bytes"""
    return [sum(pixels[i + j] << (6 - 2 * j) for j in range(4)) for i in range(0, len(pixels), 4)]


# ---------------------------------------------------------------- the font (3 x 5)
# each glyph: 5 rows of 3 bits ('#' = ink); the fourth column is the gap
FONT_SRC = r"""
  :...|...|...|...|...
 !:.#.|.#.|.#.|...|.#.
 ":#.#|#.#|...|...|...
 #:#.#|###|#.#|###|#.#
 %:#.#|..#|.#.|#..|#.#
 &:.#.|#.#|.#.|#.#|.##
 ':.#.|.#.|...|...|...
 (:..#|.#.|.#.|.#.|..#
 ):#..|.#.|.#.|.#.|#..
 *:...|#.#|.#.|#.#|...
 +:...|.#.|###|.#.|...
 ,:...|...|...|.#.|#..
 -:...|...|###|...|...
 .:...|...|...|...|.#.
 /:..#|..#|.#.|#..|#..
 0:###|#.#|#.#|#.#|###
 1:.#.|##.|.#.|.#.|###
 2:##.|..#|.#.|#..|###
 3:##.|..#|.#.|..#|##.
 4:#.#|#.#|###|..#|..#
 5:###|#..|##.|..#|##.
 6:.##|#..|###|#.#|###
 7:###|..#|.#.|.#.|.#.
 8:###|#.#|###|#.#|###
 9:###|#.#|###|..#|##.
 ::...|.#.|...|.#.|...
 ;:...|.#.|...|.#.|#..
 <:..#|.#.|#..|.#.|..#
 =:...|###|...|###|...
 >:#..|.#.|..#|.#.|#..
 ?:##.|..#|.#.|...|.#.
 @:.#.|#.#|###|#..|.##
 A:.#.|#.#|###|#.#|#.#
 B:##.|#.#|##.|#.#|##.
 C:.##|#..|#..|#..|.##
 D:##.|#.#|#.#|#.#|##.
 E:###|#..|##.|#..|###
 F:###|#..|##.|#..|#..
 G:.##|#..|#.#|#.#|.##
 H:#.#|#.#|###|#.#|#.#
 I:###|.#.|.#.|.#.|###
 J:..#|..#|..#|#.#|.#.
 K:#.#|#.#|##.|#.#|#.#
 L:#..|#..|#..|#..|###
 M:#.#|###|###|#.#|#.#
 N:##.|#.#|#.#|#.#|#.#
 O:.#.|#.#|#.#|#.#|.#.
 P:##.|#.#|##.|#..|#..
 Q:.#.|#.#|#.#|##.|.##
 R:##.|#.#|##.|#.#|#.#
 S:.##|#..|.#.|..#|##.
 T:###|.#.|.#.|.#.|.#.
 U:#.#|#.#|#.#|#.#|###
 V:#.#|#.#|#.#|#.#|.#.
 W:#.#|#.#|###|###|#.#
 X:#.#|#.#|.#.|#.#|#.#
 Y:#.#|#.#|.#.|.#.|.#.
 Z:###|..#|.#.|#..|###
 [:.##|.#.|.#.|.#.|.##
 \:#..|#..|.#.|..#|..#
 ]:##.|.#.|.#.|.#.|##.
 ^:.#.|#.#|...|...|...
 _:...|...|...|...|###
 a:...|.##|#.#|#.#|.##
 b:#..|##.|#.#|#.#|##.
 c:...|.##|#..|#..|.##
 d:..#|.##|#.#|#.#|.##
 e:...|.#.|###|#..|.##
 f:..#|.#.|###|.#.|.#.
 g:...|.##|#.#|.##|##.
 h:#..|##.|#.#|#.#|#.#
 i:.#.|...|##.|.#.|###
 j:..#|...|..#|#.#|.#.
 k:#..|#.#|##.|#.#|#.#
 l:##.|.#.|.#.|.#.|###
 m:...|###|###|#.#|#.#
 n:...|##.|#.#|#.#|#.#
 o:...|.#.|#.#|#.#|.#.
 p:...|##.|#.#|##.|#..
 q:...|.##|#.#|.##|..#
 r:...|.##|#..|#..|#..
 s:...|.##|##.|..#|##.
 t:.#.|###|.#.|.#.|..#
 u:...|#.#|#.#|#.#|.##
 v:...|#.#|#.#|#.#|.#.
 w:...|#.#|#.#|###|#.#
 x:...|#.#|.#.|.#.|#.#
 y:...|#.#|#.#|.##|##.
 z:...|###|.##|#..|###
"""
FONT = {}
for line in FONT_SRC.strip('\n').split('\n'):
    ch = line[1]
    rows = line[3:].split('|')
    assert len(rows) == 5 and all(len(r) == 3 for r in rows), line
    FONT[ch] = [sum((1 << (2 - i)) for i, c in enumerate(r) if c == '#') for r in rows]

# icons for the status line (codes 1-3): gem, mosaic piece, beast
ICONS = {
    1: ['.#.', '###', '###', '###', '.#.'],
    2: ['...', '#..', '##.', '###', '...'],
    3: ['#.#', '###', '#.#', '###', '#.#'],
}


def font_table():
    """glyphs for codes 0-127: 5 bytes each, every ink pixel = 11 (so
    byte = (mask & ink) | (~mask & paper))"""
    tab = []
    for code in range(128):
        if code in ICONS:
            rows = [sum((1 << (2 - i)) for i, c in enumerate(r) if c == '#') for r in ICONS[code]]
        else:
            rows = FONT.get(chr(code), FONT.get(chr(code).upper(), [0] * 5)) if code >= 32 else [0] * 5
        for bits in rows:
            v = 0
            for i in range(3):
                if bits & (4 >> i):         # pixels 1-3: the gap is on the left,
                    v |= 3 << (4 - 2 * i)   # so nothing touches the left border
            tab.append(v)
    return tab


# ---------------------------------------------------------------- the logo
# 128 x 23 pixels, all four colours.  The S is Skink himself: head, eye and
# forked tongue at the top right, a dotted stripe down his back, the tail
# curling up at the bottom left.  K I N K are bold italics with a yellow
# top-left highlight and a red drop shadow.  The tongue is drawn in, the
# title flicks it out (TONGUE).
LOGO_ART = """
......................yyyyyy....................................................................................................
..............yyyyyyyygggggggy...........yyyy........yyyy......yyyyyyyyyyyyyyy.......yyyy........yyyy......yyyy........yyyy.....
............yygggggggggggggr.gy.........yggggyr.....yggggyr...ygggggggggggggggyr....yggggyr.....yggggyr...yggggyr.....yggggyr...
...........ygggggyggyggyggggggggrr.....ygggggrrr..yyggggggrr..yggggggggggggggggrr..yggggggrr...ygggggrrr.ygggggrrr..yyggggggrr..
..........ygggyggggggggggggggggrr......ygggggrr..ygggggggrrr..ggggggggggggggggrrr..yggggggyr...ygggggrr..ygggggrr..ygggggggrrr..
..........ygggggggrrrrrrrrrrggggrr.....ygggggrryyggggggrrrr....rrrrygggggrrrrrrr...ygggggggrr..ygggggrr..ygggggrryyggggggrrrr...
.........yggygggrrr.........rrrr......yggggggrygggggggrrr.........yggggggrr.......yggggggggrr.yggggggrr.yggggggrygggggggrrr.....
.........ygggggyr.....................yggggggyggggggrrrr..........ygggggrrr.......yggggggggyr.ygggggrrr.yggggggyggggggrrrr......
.........ygggygggyyy..................yggggggggggggrrr............ygggggrr........ygggggggggrrygggggrr..yggggggggggggrrr........
..........ggggggyggggyy...............ygggggggggggrrr.............ygggggrr........ygggggggggyrygggggrr..ygggggggggggrrr.........
...........rgggggggygggyy............yggggggggggggrr.............yggggggrr.......ygggggggggggyggggggrr.yggggggggggggrr..........
.............rrggggggggggy...........yggggggggggggyr.............ygggggrrr.......ygggggggggggggggggrrr.yggggggggggggyr..........
..y............rrggggyggggr..........ygggggggggggggrr............ygggggrr........ygggggggggggggggggrr..ygggggggggggggrr.........
.yg..............rgggggggrr..........ygggggrrygggggrr............ygggggrr........ygggggryggggggggggrr..ygggggrrygggggrr.........
.ggr..............yggyggrr..........yggggggrrygggggyr...........yggggggrr.......yggggggrgggggggggggrr.yggggggrrygggggyr.........
.ggr..............ygggggrr..........ygggggrrrgggggggrr..........ygggggrrr.......ygggggrrryggggggggrrr.ygggggrrrgggggggrr........
.gygy............yggyggrr...........ygggggrr..ygggggyr..........ygggggrr........ygggggrr.yggggggggrr..ygggggrr..ygggggyr........
.ggggyyyyyyyyyyyyggggggrr..........yggggggrr..yggggggrr........yggggggrr.......yggggggrr.gggggggggrr.yggggggrr..yggggggrr.......
..gggygggggggggggggggggrr..........ygggggrrr..gggggggrr...yyyyygggggggyyyy.....ygggggrrr..yggggggrrr.ygggggrrr..gggggggrr.......
...gggggyggyggyggygggrrr...........ygggggrr....ygggggyr..yggggggggggggggggyr...ygggggrr...gggggggrr..ygggggrr....ygggggyr.......
....ggggggggggggggggrrr............ggggggrr....ggggggrrr.gggggggggggggggggrrr..ggggggrr....ggggggrr..ggggggrr....ggggggrrr......
.....rrrrrrrrrrrrrrrr...............gggrrrr.....ggggrrr...gggggggggggggggrrr....gggrrrr.....gggrrrr...gggrrrr.....ggggrrr.......
.....................................rrrr........rrrrr.....rrrrrrrrrrrrrrrr......rrrr........rrrr......rrrr........rrrrr........
"""
LOGO_H = 23
TONGUE = [(35, 2), (34, 3), (35, 4)]     # (x, y) of the tongue, red
TONGUE_BYTE = 8                          # all in byte column 8 ...
TONGUE_ROWS = (2, 3, 4)                  # ... of these rows


def logo_pixels(tongue=False):
    rows = [[PIX[c] for c in line] for line in LOGO_ART.strip('\n').split('\n')]
    assert len(rows) == LOGO_H and all(len(r) == 128 for r in rows)
    if tongue:
        for x, y in TONGUE:
            rows[y][x] = RED
    return rows


def logo_bytes():
    """LOGO_H rows of 32 bytes"""
    return [pack(r) for r in logo_pixels()]


def tongue_bytes():
    """the bytes of TONGUE_ROWS at TONGUE_BYTE: tongue in, then tongue out"""
    rin, rout = logo_pixels(), logo_pixels(True)
    assert all(x // 4 == TONGUE_BYTE and y in TONGUE_ROWS for x, y in TONGUE)
    return ([pack(rin[y])[TONGUE_BYTE] for y in TONGUE_ROWS] +
            [pack(rout[y])[TONGUE_BYTE] for y in TONGUE_ROWS])


# ---------------------------------------------------------------- the Sun Mosaic
# 6 x 4 pieces of 8 x 6 pixels: 48 x 24
MOSAIC = [
    '.r......r..........yy..........r......r.........',
    '..r......r.........yy.........r......r..........',
    '...r......r........yy........r......r...........',
    '....r.............yyyy..............r...........',
    '.................yyyyyy.........................',
    '..............yyyyyyyyyyyy......................',
    '............yyyyyyyyyyyyyyyy....................',
    '...........yyyyyyyyyyyyyyyyyy...................',
    'rrrr......yyyyyrryyyyrryyyyyy......rrrr.........',
    '..........yyyyyrryyyyrryyyyyy...................',
    'yyyyy....yyyyyyyyyyyyyyyyyyyyy....yyyyy.........',
    '..........yyyyyyyyyyyyyyyyyyy...................',
    'rrrr......yyyyyryyyyyyyryyyyy......rrrr.........',
    '...........yyyyyrrrrrrrryyyy....................',
    '............yyyyyyyyyyyyyyy.....................',
    '..............yyyyyyyyyyyy......................',
    '.................yyyyyy.........................',
    '....r.............yyyy..............r...........',
    '...r......r........yy........r......r...........',
    '..r......r.........yy.........r......r..........',
    '.r......r..........yy..........r......r.........',
    'r......r...........yy...........r......r........',
    '................................................',
    '................................................',
]


def mosaic_pixels():
    """the picture centred in 48 x 24, background blue, rays red / green"""
    w, h = 48, 24
    import math
    px = [[BLUE] * w for _ in range(h)]
    cx, cy = 23.5, 11.5
    for y in range(h):
        for x in range(w):
            dx, dy = (x - cx), (y - cy) * 1.5          # 2:3 pixels
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            if r < 10.5:
                px[y][x] = YELLOW
            elif r < 22 and (math.cos(a * 12) > 0.55):
                px[y][x] = RED if r < 16 else GREEN
    # the face: eyes, cheeks and a smile
    for x, y in ((19, 8), (20, 8), (27, 8), (28, 8), (19, 9), (20, 9), (27, 9), (28, 9)):
        px[y][x] = RED
    for x in range(20, 28):
        px[15][x] = RED
    px[14][19] = RED
    px[14][28] = RED
    for x, y in ((17, 12), (30, 12)):
        px[y][x] = GREEN
    return px


def mosaic_tables():
    """per piece (in the order they are found) 6 rows x 2 bytes, and its
    screen offset (row * 32 + byte) from the picture's top-left"""
    px = mosaic_pixels()
    pieces = [(qx, qy) for qy in range(4) for qx in range(6)]
    order = sorted(range(24), key=lambda i: ((i * 7) % 24))
    pieces = [pieces[i] for i in order]
    data, pos = [], []
    for (qx, qy) in pieces:
        for y in range(6):
            data += pack(px[qy * 6 + y][qx * 8:qx * 8 + 8])
        pos.append(qy * 6 * 32 + qx * 2)
    return data, pos


# ---------------------------------------------------------------- preview
def render_png(path, pixels, w, h, scale=2):
    from PIL import Image
    img = Image.new('RGB', (w * 2 * scale, h * 3 * scale))
    p = img.load()
    for y in range(h):
        for x in range(w):
            c = RGB[pixels[y][x]]
            for dy in range(3 * scale):
                for dx in range(2 * scale):
                    p[x * 2 * scale + dx, y * 3 * scale + dy] = c
    img.save(path)


def sheet(path):
    """every element's 8 phases, then the themes, then a sample scene"""
    cols = 8
    rows_px = []
    lines = []
    names = list(ELEMS) + list(EXTRA)
    for n in names:
        seq = LOOK.get(n) or EXTRA[n]
        lines.append(seq)
    for th in THEMES:
        lines.append([th[k] for k in THEMED] + [SPACE_L])
    W = cols * 9 + 1
    H = len(lines) * 6 + 1
    px = [[BLUE] * W for _ in range(H)]
    for li, seq in enumerate(lines):
        for i, lk in enumerate(seq[:8]):
            for y in range(TH):
                for x in range(TW):
                    px[1 + li * 6 + y][1 + i * 9 + x] = lk[y * TW + x]
    render_png(path, px, W, H)


SCENE = [
    '$$$$$$$$$$$$$$$$',
    '$...O..*....O..$',
    '$..   ...###...$',
    '$.* P*    "O*..$',
    '$..####(  ...M.$',
    '$...+..#  .e...$',
    '$X..W..#  K..<.$',
    '$..ffff# S==/..$',
    '$..T...# C..G..$',
    '$..|||.#  .....$',
    '$$$$$$$$$$$$$$$$',
]
SC = {'$': 'STEEL', '.': 'EARTH', ' ': 'SPACE', 'O': 'ROCK', '*': 'GEM', '#': 'WALL', '(': 'CURVL',
      ')': 'CURVR', 'P': 'PLAYER', '"': 'DECOR', 'M': 'MONSTER', '+': 'PIECE', 'e': 'EGG', 'X': 'SKULL',
      'W': 'CROWN', 'K': 'KEY', '<': 'SPIRIT0', 'f': 'FUNGUS', 'S': 'SAFE', '=': 'SWITCH', '/': 'SWITCHON',
      'T': 'TRANS', 'C': 'CAGE', 'G': 'GATE', '|': 'BARRIER'}


def scene(path, th=0, phase=0):
    px = [[BLUE] * 128 for _ in range(64)]
    for ty, row in enumerate(SCENE):
        for tx, ch in enumerate(row):
            n = SC[ch]
            lk = THEMES[th][n] if n in THEMED else LOOK[n][phase]
            for y in range(TH):
                for x in range(TW):
                    px[9 + ty * 5 + y][tx * 8 + x] = lk[y * TW + x]
    # a line of text in the HUD
    tab = font_table()
    s = '\x01280 \x0200/24 \x0313  SUNLIT HOLLOW'
    for i, ch in enumerate(s):
        g = tab[ord(ch) * 5:ord(ch) * 5 + 5]
        col = {1: GREEN, 2: YELLOW, 3: RED}.get(ord(ch), YELLOW if i < 16 else GREEN)
        for y in range(5):
            for x in range(4):
                if (g[y] >> (6 - 2 * x)) & 3:
                    px[2 + y][i * 4 + x] = col
    for x in range(128):
        px[8][x] = RED
    render_png(path, px, 128, 64)


if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    sheet(out + '/tiles_sheet.png')
    for th in range(8):
        scene(out + '/scene_%d.png' % th, th)
    print('ok')
