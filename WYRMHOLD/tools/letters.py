"""WYRMHOLD's lettering, drawn at the VZ's own 128x64 (no scaled-up 5x7 letters).

  display(cv, 'PRESS FIRE', y=..)   chiselled capitals 11 pixels tall: gilt (yellow into red), ink outline, shadow
  book(cv, 'Text', x, y)            the storybook face: capitals 7 tall, small letters 5, serifs
  logo(cv, y, t)                    the title's own logotype, 17 pixels tall, the O is the Sunstone

Every glyph is drawn pixel by pixel: '#' ink, '.' none.  Letters sit on their last row (the baseline);
book-face descenders hang two rows below it.
"""
import math
import numpy as np
from core import Canvas, W, H, NAMES, XX, YY


def _g(rows):
    rs = rows.split()
    w = max(len(r) for r in rs)
    return np.array([[c == '#' for c in r.ljust(w, '.')] for r in rs], bool)


# ---------------------------------------------------------------- display capitals (11 rows)
_D = """
A
....##....
....##....
...#.##...
...#.##...
..#...##..
..#...##..
.#######..
.#.....##.
#......##.
#......##.
###...####
B
######..
.##..##.
.##...##
.##...##
.##..##.
.#####..
.##..##.
.##...##
.##...##
.##..##.
######..
C
...####.
.##...##
.##....#
##......
##......
##......
##......
##......
.##....#
.##...##
...####.
D
######...
.##..##..
.##...##.
.##....##
.##....##
.##....##
.##....##
.##....##
.##...##.
.##..##..
######...
E
########
.##....#
.##.....
.##..#..
.#####..
.##..#..
.##.....
.##.....
.##.....
.##....#
########
F
########
.##....#
.##.....
.##..#..
.#####..
.##..#..
.##.....
.##.....
.##.....
.##.....
####....
G
...####..
.##...##.
.##....#.
##.......
##.......
##...####
##....##.
##....##.
.##...##.
.##..###.
...###.#.
H
####..####
.##....##.
.##....##.
.##....##.
.##....##.
.########.
.##....##.
.##....##.
.##....##.
.##....##.
####..####
I
####
.##.
.##.
.##.
.##.
.##.
.##.
.##.
.##.
.##.
####
J
..####
...##.
...##.
...##.
...##.
...##.
...##.
...##.
#..##.
##.##.
.###..
K
####.###
.##...#.
.##..#..
.##.#...
.####...
.#####..
.##.##..
.##..##.
.##..##.
.##...##
####.###
L
####....
.##.....
.##.....
.##.....
.##.....
.##.....
.##.....
.##.....
.##.....
.##....#
########
M
##.......##
###.....###
###.....###
##.#...#.##
##.##.##.##
##..###..##
##...#...##
##.......##
##.......##
##.......##
###.....###
N
###....###
.##.....#.
.###....#.
.#.##...#.
.#.##...#.
.#..##..#.
.#...##.#.
.#...##.#.
.#....###.
.#.....##.
###.....#.
O
...###...
.##...##.
.##...##.
##.....##
##.....##
##.....##
##.....##
##.....##
.##...##.
.##...##.
...###...
P
######..
.##..##.
.##...##
.##...##
.##..##.
.#####..
.##.....
.##.....
.##.....
.##.....
####....
Q
...###....
.##...##..
.##...##..
##.....##.
##.....##.
##.....##.
##.....##.
##..#..##.
.##..###..
.##...##..
...###.###
R
######...
.##..##..
.##...##.
.##...##.
.##..##..
.#####...
.##.##...
.##..##..
.##..##..
.##...##.
####..###
S
..####.
.##..##
##....#
##.....
.###...
..####.
....###
.....##
#....##
##..##.
.####..
T
##########
#...##...#
....##....
....##....
....##....
....##....
....##....
....##....
....##....
....##....
...####...
U
####...###
.##.....#.
.##.....#.
.##.....#.
.##.....#.
.##.....#.
.##.....#.
.##.....#.
.##.....#.
..##...#..
...####...
V
###....###
.##.....#.
.##.....#.
..##...#..
..##...#..
..##...#..
...##.#...
...##.#...
...###....
....##....
....#.....
W
###...###...##
.##....##...#.
.##....##...#.
..##..#.##.#..
..##..#.##.#..
..##..#.##.#..
...##.#..###..
...##.#..##...
...###...##...
....##...#....
....#....#....
X
###...###
.##...#..
..##.#...
..##.#...
...###...
...##....
..#.##...
..#.##...
.#...##..
.#...##..
###..####
Y
###....###
.##.....#.
..##...#..
..##...#..
...##.#...
....###...
....##....
....##....
....##....
....##....
...####...
Z
########
#....##.
....##..
....##..
...##...
...##...
..##....
..##....
.##.....
.##....#
########
!
##
##
##
##
##
##
##
..
..
##
##
.
..
..
..
..
..
..
..
..
..
##
##
,
..
..
..
..
..
..
..
..
##
##
.#
'
##
##
.#
..
..
..
..
..
..
..
..
-
.....
.....
.....
.....
.....
#####
.....
.....
.....
.....
.....
&
..##....
.#..#...
.#..#...
.#.#....
..#.....
.#.#..##
#...#.#.
#....#..
#....##.
.#..#..#
..##..##
"""


def _parse(src):
    out, key, rows = {}, None, []
    for ln in src.strip().split('\n'):
        ln = ln.strip()
        if len(ln) == 1 and ln not in '#.' or (len(ln) == 1 and key is None):
            if key is not None:
                out[key] = _g(' '.join(rows))
            key, rows = ln, []
        elif len(ln) == 1 and ln in '.' and rows and len(rows[-1]) != 1:
            # a lone '.' row only follows rows one wide ... treat as a new key otherwise
            if key is not None:
                out[key] = _g(' '.join(rows))
            key, rows = ln, []
        else:
            rows.append(ln)
    out[key] = _g(' '.join(rows))
    return out


def _parse2(src, height):
    """KEY line, then exactly `height` rows"""
    lines = [l.strip() for l in src.strip().split('\n')]
    out, i = {}, 0
    while i < len(lines):
        key = lines[i]
        out[key] = _g(' '.join(lines[i + 1:i + 1 + height]))
        i += 1 + height
    return out


DISPLAY = _parse2(_D, 11)
DISPLAY[' '] = np.zeros((11, 4), bool)
DH = 11


# ---------------------------------------------------------------- the book face (9 rows: 7 cap height + 2 descender)
_B = """
A
..#..
..#..
.#.#.
.#.#.
.###.
#...#
##.##
.
.
B
####.
.#..#
.#..#
.###.
.#..#
.#..#
####.
.
.
C
.###.
#...#
#....
#....
#....
#...#
.###.
.
.
D
####.
.#..#
.#..#
.#..#
.#..#
.#..#
####.
.
.
E
#####
.#..#
.#...
.###.
.#...
.#..#
#####
.
.
F
#####
.#..#
.#...
.###.
.#...
.#...
##...
.
.
G
.###.
#...#
#....
#..##
#...#
#...#
.###.
.
.
H
##.##
.#.#.
.#.#.
.###.
.#.#.
.#.#.
##.##
.
.
I
###
.#.
.#.
.#.
.#.
.#.
###
.
.
J
..###
...#.
...#.
...#.
...#.
#..#.
.##..
.
.
K
##.##
.#.#.
.##..
.##..
.#.#.
.#.#.
##.##
.
.
L
##...
.#...
.#...
.#...
.#...
.#..#
#####
.
.
M
#...#
##.##
#.#.#
#.#.#
#...#
#...#
##.##
.
.
N
##.##
.##.#
.##.#
.#.##
.#.##
.#..#
##..#
.
.
O
.###.
#...#
#...#
#...#
#...#
#...#
.###.
.
.
P
####.
.#..#
.#..#
.###.
.#...
.#...
##...
.
.
Q
.###.
#...#
#...#
#...#
#...#
#..#.
.##.#
.
.
R
####.
.#..#
.#..#
.###.
.#.#.
.#..#
##..#
.
.
S
.####
#....
#....
.###.
....#
....#
####.
.
.
T
#####
#.#.#
..#..
..#..
..#..
..#..
.###.
.
.
U
##.##
#...#
#...#
#...#
#...#
#...#
.###.
.
.
V
##.##
#...#
#...#
.#.#.
.#.#.
.#.#.
..#..
.
.
W
##...##
#.....#
#..#..#
#..#..#
.#.#.#.
.#.#.#.
..#.#..
.
.
X
##.##
.#.#.
.#.#.
..#..
.#.#.
.#.#.
##.##
.
.
Y
##.##
.#.#.
.#.#.
..#..
..#..
..#..
.###.
.
.
Z
#####
#..#.
...#.
..#..
.#...
.#..#
#####
.
.
a
....
....
.##.
...#
.###
#..#
.###
....
....
b
#...
#...
###.
#..#
#..#
#..#
###.
....
....
c
...
...
.##
#..
#..
#..
.##
...
...
d
...#
...#
.###
#..#
#..#
#..#
.###
....
....
e
....
....
.##.
#..#
####
#...
.###
....
....
f
.##
#..
#..
##.
#..
#..
#..
...
...
g
....
....
.###
#..#
#..#
.###
...#
...#
.##.
h
#...
#...
###.
#..#
#..#
#..#
#..#
....
....
i
#
.
#
#
#
#
#
.
.
j
.#
..
.#
.#
.#
.#
.#
.#
#.
k
#...
#...
#..#
#.#.
##..
#.#.
#..#
....
....
l
#.
#.
#.
#.
#.
#.
.#
..
..
m
.......
.......
###.##.
#..#..#
#..#..#
#..#..#
#..#..#
.......
.......
n
....
....
###.
#..#
#..#
#..#
#..#
....
....
o
....
....
.##.
#..#
#..#
#..#
.##.
....
....
p
....
....
###.
#..#
#..#
#..#
###.
#...
#...
q
....
....
.###
#..#
#..#
#..#
.###
...#
...#
r
...
...
#.#
##.
#..
#..
#..
...
...
s
...
...
.##
#..
.#.
..#
##.
...
...
t
.#.
.#.
###
.#.
.#.
.#.
..#
...
...
u
....
....
#..#
#..#
#..#
#..#
.###
....
....
v
.....
.....
#...#
#...#
.#.#.
.#.#.
..#..
.....
.....
w
.......
.......
#..#..#
#..#..#
#..#..#
.#.#.#.
.#.#.#.
.......
.......
x
....
....
#..#
#..#
.##.
#..#
#..#
....
....
y
....
....
#..#
#..#
#..#
.###
...#
...#
.##.
z
....
....
####
..#.
.#..
#...
####
....
....
0
.##.
#..#
#..#
#..#
#..#
#..#
.##.
....
....
1
.#.
##.
.#.
.#.
.#.
.#.
###
...
...
2
.##.
#..#
...#
..#.
.#..
#...
####
....
....
3
###.
...#
...#
.##.
...#
...#
###.
....
....
4
..#.
.##.
#.#.
#.#.
####
..#.
..#.
....
....
5
####
#...
###.
...#
...#
...#
###.
....
....
6
.##.
#...
###.
#..#
#..#
#..#
.##.
....
....
7
####
...#
..#.
..#.
.#..
.#..
.#..
....
....
8
.##.
#..#
#..#
.##.
#..#
#..#
.##.
....
....
9
.##.
#..#
#..#
.###
...#
...#
.##.
....
....
.
.
.
.
.
.
.
#
.
.
,
.
.
.
.
.
.
#
#
.
'
#
#
.
.
.
.
.
.
.
!
#
#
#
#
#
.
#
.
.
?
.##.
#..#
...#
..#.
.#..
....
.#..
....
....
-
...
...
...
###
...
...
...
...
...
:
.
.
#
.
.
.
#
.
.
&
.#..
#.#.
#.#.
.#..
#.#.
#..#
.##.
....
....
/
...#
...#
..#.
..#.
.#..
.#..
#...
....
....
(
.#
#.
#.
#.
#.
#.
.#
..
..
)
#.
.#
.#
.#
.#
.#
#.
..
..
"""
BOOK = _parse2(_B, 9)
BOOK[' '] = np.zeros((9, 2), bool)
BH = 7          # cap height


# ---------------------------------------------------------------- drawing
def _width(s, font, gap):
    return sum(font[c].shape[1] + gap for c in s) - gap if s else 0


def display_width(s, gap=1):
    return _width(s, DISPLAY, gap)


def book_width(s, gap=1):
    return _width(s, BOOK, gap)


def _mask(s, font, x, y, gap):
    m = np.zeros((H, W), bool)
    cx = int(round(x))
    for c in s:
        g = font[c]
        h, w = g.shape
        for j in range(h):
            yy = y + j
            if 0 <= yy < H:
                for i in np.nonzero(g[j])[0]:
                    xx = cx + i
                    if 0 <= xx < W:
                        m[yy, xx] = True
        cx += w + gap
    return m


def _grow(m):
    o = m.copy()
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    return o


def gilt(cv, m, y0, h, top='Y', bottom='R', ink='B', shadow=True, outline=True, sparkle=None):
    """a letter mask painted as gilt: yellow, warming to red below the middle; ink outline; a drop shadow"""
    if shadow:
        sh = np.zeros_like(m); sh[1:, 1:] = m[:-1, :-1]
        cv.px[_grow(sh) & ~_grow(m)] = NAMES[ink]
    if outline:
        cv.px[_grow(m) & ~m] = NAMES[ink]
    k = np.clip((YY - y0) / max(1.0, h - 1.0), 0, 1)
    # rows: top half yellow, then a dithered band, the base red
    lvl = np.clip((k - 0.45) / 0.4, 0, 1) * 16
    from core import quad_mask
    lo = quad_mask(lvl)
    cv.px[m] = NAMES[top]
    cv.px[m & lo] = NAMES[bottom]
    if sparkle is not None:                     # a glint running along the top edge
        sx = sparkle
        edge = m & ~np.roll(m, 1, 0)
        glint = edge & (np.abs(XX - sx) < 1.5)
        cv.px[glint] = NAMES['G']
    return cv


def display(cv, s, x=None, y=0, gap=1, sparkle=None, **kw):
    """chiselled gilt capitals; x None: centred"""
    s = s.upper()
    if x is None:
        x = (W - display_width(s, gap)) // 2
    m = _mask(s, DISPLAY, x, y, gap)
    return gilt(cv, m, y, DH, sparkle=sparkle, **kw)


def book(cv, s, x=None, y=0, colour='Y', shadow='B', gap=1, outline=None):
    """the storybook face; x None: centred.  y is the top of the capitals"""
    if x is None:
        x = (W - book_width(s, gap)) // 2
    m = _mask(s, BOOK, x, y, gap)
    if outline:
        cv.px[_grow(m) & ~m] = NAMES[outline]
    if shadow:
        sh = np.zeros_like(m); sh[1:, 1:] = m[:-1, :-1]
        cv.px[sh & ~m] = NAMES[shadow]
    cv.px[m] = NAMES[colour]
    return cv


def book_lines(cv, lines, y, pitch=9, x=None, **kw):
    for k, ln in enumerate(lines):
        book(cv, ln, x, y + k * pitch, **kw)
    return cv


# ---------------------------------------------------------------- the logotype (15 rows, 3-pixel stems)
LH = 15


def _G(w):
    return np.zeros((LH, w), bool)


def _vs(g, x, w=3, r0=0, r1=LH - 1):
    g[r0:r1 + 1, x:x + w] = True


def _hb(g, r, x0, x1):
    g[r, max(0, x0):x1 + 1] = True


def _dg(g, xa, xb, w, r0=0, r1=LH - 1):
    for r in range(r0, r1 + 1):
        x = int(math.floor(xa + (xb - xa) * (r - r0) / float(r1 - r0) + 0.5))
        g[r, max(0, x):x + w] = True


def _bowl(g, x0, r0, r1, depth):
    """the right side of a bowl: from x0 out to x0+depth and back, thick in the middle"""
    for r in range(r0, r1 + 1):
        k = (r - r0) / float(r1 - r0)
        s = math.sin(math.pi * k)
        x = x0 + depth * s ** 0.6
        w = 1 + 2 * s
        g[r, int(round(x - w + 1)):int(round(x)) + 1] = True


def _logo_glyphs():
    L = {}
    g = _G(18)                                       # W: thick down-strokes, thin up-strokes, a low middle peak
    _dg(g, 1, 5, 3); _dg(g, 9, 7, 1, 3, 14); _dg(g, 8, 12, 3, 3, 14); _dg(g, 16, 14, 1)
    _hb(g, 0, 0, 4); _hb(g, 0, 15, 17); _hb(g, 3, 8, 10)
    L['W'] = g
    g = _G(14)                                       # Y
    _dg(g, 1, 5, 3, 0, 7); _dg(g, 12, 8, 1, 0, 7); _vs(g, 5, 3, 7, 14)
    _hb(g, 0, 0, 4); _hb(g, 0, 11, 13); _hb(g, 14, 3, 9)
    L['Y'] = g
    g = _G(13)                                       # R
    _vs(g, 1); _hb(g, 0, 0, 7); _hb(g, 7, 1, 7); _bowl(g, 7, 0, 7, 3); _dg(g, 5, 9, 3, 8, 14)
    _hb(g, 14, 0, 4); _hb(g, 14, 9, 12)
    L['R'] = g
    g = _G(16)                                       # M
    _vs(g, 1, 2); _dg(g, 2, 6, 3, 0, 13); _dg(g, 11, 8, 1, 0, 13); _vs(g, 11, 3)
    _hb(g, 0, 0, 3); _hb(g, 0, 11, 14); _hb(g, 14, 0, 3); _hb(g, 14, 10, 15)
    L['M'] = g
    g = _G(14)                                       # H
    _vs(g, 1); _vs(g, 10); _hb(g, 7, 1, 12); _hb(g, 6, 4, 9)
    for r in (0, 14):
        _hb(g, r, 0, 4); _hb(g, r, 9, 13)
    L['H'] = g
    g = _G(12)                                       # L
    _vs(g, 1); _hb(g, 0, 0, 4); _hb(g, 14, 0, 11); _hb(g, 13, 1, 11); _vs(g, 11, 1, 10, 14); _vs(g, 10, 1, 12, 14)
    L['L'] = g
    g = _G(14)                                       # D
    _vs(g, 1); _hb(g, 0, 0, 7); _hb(g, 14, 0, 7); _bowl(g, 7, 0, 14, 5.5)
    L['D'] = g
    return L


LOGO = _logo_glyphs()
SUN_RX = 7.5        # the O is the Sunstone in a gilt ring


def logo(cv, y=2, t=0, glow=1.0, ink='B'):
    """W Y R M H O L D, gilt, centred; the O is a gilt ring round the burning Sunstone"""
    parts = ['W', 'Y', 'R', 'M', 'H', 'O', 'L', 'D']
    gap = 1
    ow = int(2 * SUN_RX + 1)
    widths = [ow if p == 'O' else LOGO[p].shape[1] for p in parts]
    total = sum(widths) + gap * (len(parts) - 1)
    x = (W - total) // 2
    m = np.zeros((H, W), bool)
    for p, w in zip(parts, widths):
        if p == 'O':
            cx, cy = x + w / 2.0 - 0.5, y + (LH - 1) / 2.0
            d = np.hypot((XX - cx) / SUN_RX, (YY - cy) / ((LH - 1) / 2.0 + 0.4))
            ring = (d < 1.0) & (d > 0.62)
            m |= ring
            sun = (cx, cy)
        else:
            g = LOGO[p]
            for j in range(g.shape[0]):
                for i in np.nonzero(g[j])[0]:
                    if 0 <= y + j < H and 0 <= x + i < W:
                        m[y + j, x + i] = True
        x += w + gap
    gilt(cv, m, y, LH, ink=ink, sparkle=(t * 3) % 160 - 16)
    # the Sunstone inside the ring: a red gem with a yellow heart that pulses, a gleam
    cx, cy = sun
    d = np.hypot(XX - cx, (YY - cy) * 1.5)
    r = 3.6 + 0.5 * glow * math.sin(t * 0.4)
    cv.px[d < r + 0.8] = NAMES['B']
    cv.px[d < r] = NAMES['R']
    cv.px[d < r - 1.5] = NAMES['Y']
    cv.px[np.hypot(XX - cx + 1.2, (YY - cy + 1.2) * 1.5) < 0.9] = NAMES['G']
    return sun


# ---------------------------------------------------------------- move cues
CUE_LEAD = 12          # pictures before a window opens that its sign appears (about half a second)

_ARROW = _g("""
....#....
...###...
..#####..
.#######.
#########
...###...
...###...
...###...
""")


_HARROW = _g("""
.....#.....
.....##....
##########.
###########
##########.
.....##....
.....#.....
""")


_STAR = _g("""
....#....
.#..#..#.
..#####..
#########
..#####..
.#..#..#.
....#....
""")


def _badge_mask(cx, cy, r):
    return np.hypot(XX - cx, (YY - cy) * 1.5) < r


CUE_POS = dict(L=(9, 31), R=(118, 31), U=(64, 7), D=(64, 56), F=(64, 56))


def cue(cv, move, k, t, open_, drain=None, pos=None):
    """the sign for one move.  move: 'U' 'D' 'L' 'R' 'F'.  k 0..1: grows in over the lead.
    open_: the window is open (the sign throbs); drain 1..0: time left (a bar under it)."""
    if k <= 0:
        return cv
    pos = pos or CUE_POS[move]
    cx, cy = pos
    r = 3.0 + 5.0 * min(1.0, k)
    beat = open_ and (t // 2) % 2 == 0
    cv.px[_badge_mask(cx, cy, r + 2.0)] = NAMES['B']              # a dark collar: reads on any ground
    cv.px[_badge_mask(cx, cy, r + 1.0)] = NAMES[('G' if beat else 'Y') if open_ else 'R']
    face = _badge_mask(cx, cy, r)
    cv.px[face] = NAMES['R' if beat else 'B']
    if k >= 0.6:
        a = _STAR if move == 'F' else dict(U=_ARROW, D=_ARROW[::-1], L=_HARROW[:, ::-1], R=_HARROW)[move]
        if True:
            h, w = a.shape
            x0, y0 = int(round(cx - (w - 1) / 2.0)), int(round(cy - (h - 1) / 2.0))
            sub = np.zeros((H, W), bool)
            for j in range(h):
                for i in range(w):
                    if a[j, i] and 0 <= y0 + j < H and 0 <= x0 + i < W:
                        sub[y0 + j, x0 + i] = True
            cv.px[sub & face] = NAMES['Y']
    if drain is not None and open_:
        n = int(round(12 * max(0.0, min(1.0, drain))))
        by = cy + int(r * 0.67) + 2 if move != 'U' else cy + int(r * 0.67) + 2
        if move in 'DF':
            by = cy - int(r * 0.67) - 3
        bx = cx - 6
        if move in 'DF':
            by -= 1
        if 0 <= by < H - 1:
            cv.px[by - 1:by + 3, max(0, bx - 1):min(W, bx + 13)] = NAMES['B']
            if n:
                cv.px[by:by + 2, bx:bx + n] = NAMES['G' if (t // 2) % 2 == 0 else 'Y']
    return cv
