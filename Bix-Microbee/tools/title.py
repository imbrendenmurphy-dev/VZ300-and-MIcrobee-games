"""BIX THE BILBY for the Microbee Premium Plus: the title picture.

A whole-screen picture (40 x 25 cells of 8 x 10) in the VZ title's vein:
the BIX logo in big blocks with a red shadow, the night sky with the moon
and stars that twinkle, a big Bix (the VZ title's pose art, smoothed) who
blinks and twitches his ears in time with the tune, on Gumleaf Gully's turf.

Every cell has one ink and one paper colour (the Premium's colour RAM), so
the picture is drawn in full colour here and then each cell is cut down to
its two commonest colours (`clash` reports where that lost anything).

Writes build/title.inc: the glyphs (to PCG banks 0.., codes 80h up), the
screen as runs of (count, code, bank, colour), Bix's poses (the cells that
differ between them) and the twinkling stars. `python tools/title.py` also
writes build/title_preview.png.
"""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'vz'))
import font
import night
import art as vz
from gfx import (BLACK, RED, GREEN, BROWN, BLUE, MAGENTA, CYAN, GREY, DGREY, BRED, BGREEN, YELLOW, BBLUE,
                 BMAGENTA, BCYAN, WHITE, PALETTE, MONO_LUM)

BUILD = HERE.parent / 'build'
CW, CH = 8, 10
COLS, ROWS = 40, 25
W, H = COLS * CW, ROWS * CH

# ------------------------------------------------------------------ layout
LOGO_X, LOGO_Y = 1, 1                   # cell of the logo's top left
BIX_X, BIX_Y = 30, 11                   # cell of big Bix's top left (8 x 10 cells)
GROUND_Y = 21                           # the turf's row
MOON_X, MOON_Y = 36, 0
TEXT = [  # row, column, ink, text
    (3, 22, WHITE, "THE BILBY"),
    (6, 22, BGREEN, "STAR DIGGER"),
    (10, 1, BCYAN, "O P OR ARROWS   RUN"),
    (11, 1, BCYAN, "SPACE           JUMP"),
    (12, 1, BCYAN, "A OR DOWN       DIG IN"),
    (13, 1, BCYAN, "HOLD SPACE      BURST OUT"),
    (19, 1, BRED, "VIBED BY BPM 2026"),
]
# the lines the program writes itself (font bank): row, column
MON_ROW, MON_COL = 15, 1                # "COLOUR MONITOR  (M = MONO)"
PRESS_ROW, PRESS_COL = 17, 7            # "PRESS SPACE", blinking
STARS = [(3, 0), (9, 1), (14, 0), (19, 1), (24, 0), (30, 1), (33, 3), (39, 4), (21, 8), (27, 7),
         (34, 7), (38, 9), (20, 9), (25, 10), (28, 9), (37, 12), (39, 16), (27, 14), (28, 18), (8, 8),
         (15, 9), (4, 9), (29, 0), (12, 0), (38, 5)]
DOTS = [(6, 0), (17, 0), (26, 1), (32, 5), (35, 10), (23, 13), (26, 16), (2, 8), (11, 9), (36, 8),
        (18, 7), (31, 9)]


def blank():
    return np.zeros((H, W), np.uint8)


def put_bits(img, x, y, bits, ink, paper=None):
    h, w = bits.shape
    sub = img[y:y + h, x:x + w]
    sub[bits] = ink
    if paper is not None:
        sub[~bits] = paper


# ------------------------------------------------------------------ the logo
LOGO_BANDS = [WHITE, YELLOW, YELLOW, YELLOW, YELLOW, BROWN, BROWN, BROWN]   # ink by cell row: gold, lit from above
SPEED = (52, 60, 67, 73)                                    # black lines across the lower part


def disc(m, cx, cy, r):
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    return ((xx - cx) ** 2 + (yy - cy) ** 2) <= r * r


def rrect(m, x0, y0, x1, y1, r, val=True):
    """a rounded rectangle, corners of radius r, [x0, x1) x [y0, y1)"""
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    inside = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - 1 - r, y0 + r), (x0 + r, y1 - 1 - r), (x1 - 1 - r, y1 - 1 - r)):
        corner = inside & (np.abs(xx - cx) > 0) & (((xx < x0 + r) | (xx > x1 - 1 - r)) & ((yy < y0 + r) | (yy > y1 - 1 - r)))
        far = ((xx - cx) ** 2 + (yy - cy) ** 2) > r * r
        near_corner = (np.abs(xx - cx) <= r) & (np.abs(yy - cy) <= r) & (((xx - cx) * (cx - (x0 + x1) / 2) > 0) & ((yy - cy) * (cy - (y0 + y1) / 2) > 0))
        inside &= ~(near_corner & far)
    m[inside] = val


def logo_mask():
    """B, an i whose dot is a star, X: 120 x 60 pixels"""
    m = np.zeros((60, 120), bool)
    # B: a stem and two bowls, the lower one wider
    rrect(m, 0, 0, 34, 30, 9)
    rrect(m, 0, 27, 38, 60, 10)
    m[:, 0:12] = True
    rrect(m, 12, 8, 24, 20, 3, False)
    rrect(m, 12, 37, 27, 51, 3, False)
    # i: a stem, the star for its dot
    rrect(m, 44, 22, 60, 60, 4)
    star = np.array([[c == '#' for c in r] for r in [
        "........##........",
        ".......####.......",
        ".......####.......",
        "......######......",
        "##################",
        ".################.",
        "...############...",
        "....##########....",
        "....####..####....",
        "...###......###...",
        "..##..........##..",
        "..................",
    ]])
    m[3:15, 43:61] |= star
    # X: two thick strokes, cut square at the top and bottom
    yy, xx = np.mgrid[0:60, 0:120]
    x0, x1 = 68, 120
    t = yy / 59.0
    a = x0 + 7 + (x1 - x0 - 14) * t            # the stroke's middle, falling right
    b = x1 - 7 - (x1 - x0 - 14) * t
    m |= (np.abs(xx - a) <= 8) & (xx >= x0) & (xx < x1)
    m |= (np.abs(xx - b) <= 8) & (xx >= x0) & (xx < x1)
    return m


def logo(img):
    m0 = logo_mask()
    # 120 x 60 -> 152 x 80
    ys = [y * 60 // 80 for y in range(80)]
    xs = [x * 120 // 152 for x in range(152)]
    m = m0[ys][:, xs]
    for y in SPEED:
        m[y] = False
    x0, y0 = LOGO_X * CW, LOGO_Y * CH
    for y in range(m.shape[0]):
        ink = LOGO_BANDS[y // CH]
        row = img[y0 + y, x0:x0 + m.shape[1]]
        row[m[y]] = ink
    # the star in the i: always bright yellow
    sy, sx = y0, x0 + 43 * 152 // 120
    sub = img[sy:sy + 20, sx:sx + 24]
    sub[sub != BLACK] = YELLOW


# ------------------------------------------------------------------ big Bix
BIXCOL = {'.': BLACK, 'y': YELLOW, 'r': BRED, 'b': BLACK}


def scale2x(a):
    h, w = a.shape
    out = np.empty((h * 2, w * 2), a.dtype)
    p = np.pad(a, 1, mode='edge')
    for y in range(h):
        for x in range(w):
            e = p[y + 1, x + 1]
            b, d, f, hh = p[y, x + 1], p[y + 1, x], p[y + 1, x + 2], p[y + 2, x + 1]
            if b != hh and d != f:
                e0 = d if d == b else e
                e1 = f if b == f else e
                e2 = d if d == hh else e
                e3 = f if hh == f else e
            else:
                e0 = e1 = e2 = e3 = e
            out[2 * y, 2 * x], out[2 * y, 2 * x + 1] = e0, e1
            out[2 * y + 1, 2 * x], out[2 * y + 1, 2 * x + 1] = e2, e3
    return out


def bix_pose(name):
    rows = vz.BIX[name]
    a = np.array([[BIXCOL[c] for c in r] for r in rows], np.uint8)
    for y, r in enumerate(rows):                # the tail: grey, the eye: black
        for x, c in enumerate(r):
            if c == 'b':
                a[y, x] = GREY if x == 0 else BLACK
    # the eye, a little shine on it
    big = scale2x(scale2x(scale2x(a)))          # 64 x 80
    idx = [r * 80 // 100 for r in range(100)]
    big = big[idx]                              # 64 x 100: a VZ pixel = a cell
    return big


POSES = ['idle', 'blink', 'twitch', 'cheer']


# ------------------------------------------------------------------ the ground, the moon, stars
def ground(img):
    T = night.tiles(1)

    def tile(name, cx, cy):
        bits, ink, _ = T[name]
        for j in range(2):
            for i in range(2):
                b = bits[j * CH:(j + 1) * CH, i * CW:(i + 1) * CW]
                if name == 'bstar':             # (as in the game: earth behind it, no black)
                    img[(cy + j) * CH:(cy + j + 1) * CH, (cx + i) * CW:(cx + i + 1) * CW] = RED
                put_bits(img, (cx + i) * CW, (cy + j) * CH, b, int(ink[j, i]))
    for cx in range(0, COLS, 2):
        tile('grass', cx, GROUND_Y)
        tile('bstar' if cx in (6, 16, 26) else 'soil', cx, GROUND_Y + 2)
    for name, cx in (('flower', 20), ('bush', 24), ('tuft', 18), ('tuft', 38), ('flower', 27)):
        tile(name, cx, GROUND_Y - 2)


def moon(img):
    for k, b in enumerate(night.moon_cells(1)):
        cx, cy = MOON_X + k % 3, MOON_Y + k // 3
        if MOON_X + k % 3 < COLS:
            put_bits(img, cx * CW, cy * CH, b, YELLOW)


def star_bits():
    b = np.zeros((CH, CW), bool)
    b[3, 3] = b[5, 3] = b[4, 2] = b[4, 4] = b[4, 3] = True
    return b


def dot_bits():
    b = np.zeros((CH, CW), bool)
    b[4, 3] = True
    return b


def text(img, row, col, ink, s):
    for i, ch in enumerate(s):
        put_bits(img, (col + i) * CW, row * CH, font.bold(ch), ink)


# ------------------------------------------------------------------ cells
def to_cells(img, report=None):
    """-> [(bits 10 x 8, ink, paper)] for each cell; losses reported"""
    cells = []
    lost = 0
    for cy in range(ROWS):
        for cx in range(COLS):
            q = img[cy * CH:(cy + 1) * CH, cx * CW:(cx + 1) * CW]
            cols, cnt = np.unique(q, return_counts=True)
            order = sorted(zip(cnt, cols), reverse=True)
            if len(order) == 1:
                c = int(order[0][1])
                cells.append((np.ones((CH, CW), bool), c, 0) if c else (np.zeros((CH, CW), bool), 0, 0))
                continue
            keep = [int(order[0][1]), int(order[1][1])]
            if len(order) > 2:
                lost += 1
                if report is not None:
                    report.append((cx, cy, [int(c) for _, c in order]))
                # the rest: whichever of the two is nearer in colour
                def near(c):
                    p = np.array(PALETTE[c])
                    return min(keep, key=lambda k: np.sum((np.array(PALETTE[k]) - p) ** 2))
                q = q.copy()
                for _, c in order[2:]:
                    q[q == c] = near(int(c))
            # paper: black if there is black, else the commoner
            if BLACK in keep:
                paper = BLACK
            else:
                paper = keep[1]             # the commoner is the ink (bright in mono)
                if set(keep) == {YELLOW, RED}:
                    paper = RED             # a buried star: the star is the bright one
            ink = keep[1] if keep[0] == paper else keep[0]
            cells.append((q == ink, ink, paper))
    return cells


def picture(pose='idle'):
    img = blank()
    moon(img)
    ground(img)
    logo(img)
    for row, col, ink, s in TEXT:
        text(img, row, col, ink, s)
    b = bix_pose(pose)
    sub = img[BIX_Y * CH:BIX_Y * CH + 100, BIX_X * CW:BIX_X * CW + 64]
    sub[b != BLACK] = b[b != BLACK]
    reserved = {(MON_COL + i, MON_ROW) for i in range(27)} | {(PRESS_COL + i, PRESS_ROW) for i in range(11)}
    for (x, y) in DOTS:
        if not img[y * CH:(y + 1) * CH, x * CW:(x + 1) * CW].any() and (x, y) not in reserved:
            put_bits(img, x * CW, y * CH, dot_bits(), DGREY)
    for (x, y) in stars_ok():
        put_bits(img, x * CW, y * CH, star_bits(), GREY)
    return img


_STARS_OK = None


def stars_ok():
    """the stars that fall in cells empty in every pose"""
    global _STARS_OK
    if _STARS_OK is None:
        _STARS_OK = []
        empties = []
        for p in POSES:
            img = picture_bare(p)
            empties.append({(x, y) for (x, y) in STARS if not img[y * CH:(y + 1) * CH, x * CW:(x + 1) * CW].any()})
        reserved = {(MON_COL + i, MON_ROW) for i in range(27)} | {(PRESS_COL + i, PRESS_ROW) for i in range(11)}
        _STARS_OK = [s for s in STARS if all(s in e for e in empties) and s not in reserved]
    return _STARS_OK


def picture_bare(pose):
    img = blank()
    moon(img)
    ground(img)
    logo(img)
    for row, col, ink, s in TEXT:
        text(img, row, col, ink, s)
    b = bix_pose(pose)
    sub = img[BIX_Y * CH:BIX_Y * CH + 100, BIX_X * CW:BIX_X * CW + 64]
    sub[b != BLACK] = b[b != BLACK]
    return img


class Glyphs:
    def __init__(self):
        self.ids = {bytes(CH): 0}
        self.list = [bytes(CH)]

    def add(self, bits):
        pat = bytes(np.packbits(bits, axis=1)[:, 0].tolist())
        if pat not in self.ids:
            self.ids[pat] = len(self.list)
            self.list.append(pat)
        return self.ids[pat]


def cell_bytes(G, cell):
    bits, ink, paper = cell
    i = G.add(bits)
    return (0x80 | (i & 127), i >> 7, (paper << 4) | ink)


def render(cells, mono=False):
    out = np.zeros((H, W, 3), np.uint8)
    for k, (bits, ink, paper) in enumerate(cells):
        cy, cx = divmod(k, COLS)
        if mono:
            f = MONO_LUM[15] if ink & 8 else MONO_LUM[15] // 2
            b = 0 if not paper & 8 else 60
            col = lambda v: (v, int(v * 0.7), 0)
            fc, bc = col(f if ink else 0), col(b)
        else:
            fc, bc = PALETTE[ink], PALETTE[paper]
        blk = out[cy * CH:(cy + 1) * CH, cx * CW:(cx + 1) * CW]
        blk[:] = bc
        blk[bits] = fc
    return out


def build():
    G = Glyphs()
    rep = []
    base = to_cells(picture('idle'), rep)
    screen = [cell_bytes(G, c) for c in base]
    poses = []
    for p in POSES:
        cells = to_cells(picture(p), rep)
        poses.append([cell_bytes(G, c) for c in cells])
    changing = [k for k in range(COLS * ROWS) if len({pz[k] for pz in poses}) > 1]
    stars = [y * COLS + x for (x, y) in stars_ok()]
    # the screen as runs
    runs = []
    k = 0
    while k < len(screen):
        n = 1
        while k + n < len(screen) and screen[k + n] == screen[k] and n < 255:
            n += 1
        runs.append((n,) + screen[k])
        k += n
    assert len(G.list) <= 255, len(G.list)
    L = ['; generated by tools/title.py: the title picture']
    L.append('TG_N equ %d' % len(G.list))
    L.append('TP_N equ %d                 ; cells that change with the pose' % len(changing))
    L.append('TS_N equ %d                 ; twinkling stars' % len(stars))
    L.append('TMON_AT equ %d' % (MON_ROW * COLS + MON_COL))
    L.append('TPRESS_AT equ %d' % (PRESS_ROW * COLS + PRESS_COL))
    L.append('t_glyphs:')
    for g in G.list:
        L.append('  db ' + ','.join(str(b) for b in g))
    L.append('t_screen:                ; runs: count, code, bank, colour; 0 ends')
    for r in runs:
        L.append('  db %d,%d,%d,%d' % r)
    L.append('  db 0')
    L.append('t_pcells:                ; the cells that change with the pose')
    for k in changing:
        L.append('  dw %d' % k)
    L.append('t_poses:                 ; for each pose: code, bank, colour of those cells')
    for pz in poses:
        L.append('  db ' + ','.join('%d,%d,%d' % pz[k] for k in changing))
    L.append('tt_stars:')
    for s in stars:
        L.append('  dw %d' % s)
    (BUILD / 'title.inc').write_text('\n'.join(L) + '\n')
    size = len(G.list) * 10 + len(runs) * 4 + len(changing) * (2 + 3 * len(poses)) + len(stars) * 2
    print('title: %d glyphs, %d runs, %d pose cells, %d bytes, %d cells over two colours' % (
        len(G.list), len(runs), len(changing), size, len(rep)))
    return base, rep


if __name__ == '__main__':
    from PIL import Image
    BUILD.mkdir(exist_ok=True)
    base, rep = build()
    for r in rep[:20]:
        print('  clash at', r)
    a = render(base)
    m = render(base, mono=True)
    both = np.concatenate([a, np.zeros((H, 8, 3), np.uint8), m], axis=1)
    im = Image.fromarray(both).resize((both.shape[1] * 2, both.shape[0] * 2), Image.NEAREST)
    im.save(BUILD / 'title_preview.png')
    poses = [render(to_cells(picture(p)))[BIX_Y * CH - 10:BIX_Y * CH + 110, BIX_X * CW - 8:BIX_X * CW + 72] for p in POSES]
    Image.fromarray(np.concatenate(poses, axis=1)).resize((80 * 4 * 3, 120 * 3), Image.NEAREST).save(BUILD / 'title_poses.png')
