"""painter.py - paints each room at 320 x 224 for the Microbee's 40 x 28 cells of 8 x 8.

Every cell has one ink and one paper, so a picture is kept as two planes: INK (a colour or
nothing, per pixel) and PAPER (per cell, always one of the eight dark colours: sprites are
drawn over plain paper, and a monochrome monitor shows paper as black).  When two inks meet
in a cell the stronger one takes it and the other pixels are redrawn in it.

Map legend (from the VZ original):
  . air   # solid   = one-way ledge   H ladder / vine   4 ladder top   | climbable wall
  ~ water   ^ spikes   % quicksand   L lava   C crumbling floor   T trunk / pillar (scenery)
  F foliage (scenery)   W waterfall (scenery)   D gate   o window (scenery)
Map cells are 10 x 16 pixels.  Walls are drawn to the nearest 8-pixel column, so no wall
edge ever shares a cell with the air beside it.

The terrain and the other things on the map are in terrain.py."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from gfx import *

W, H = 320, 224
NONE = 255
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
YY, XX = np.mgrid[0:H, 0:W]
BAY = BAYER[YY % 4, XX % 4]
COLL = {'.': 0, '#': 1, '=': 2, 'H': 3, '4': 4, '|': 3, '~': 5, '^': 6, '%': 7, 'L': 8,
        'C': 9, 'T': 0, 'F': 0x80, 'W': 0, 'D': 1, 'o': 0, 'S': 0}
FLAT, KEEP = 0, 1
# animated characters: first code and size (columns x rows) of each family
FAM = dict(surf=(0, 4, 1), water=(4, 4, 2), fall=(12, 4, 2), mud=(20, 4, 1))
NANIM = 24


def worley(period, n, seed, sx=1.0, sy=1.0):
    """distance to the nearest and second nearest of n points, tiling every `period` pixels"""
    r = random.Random(seed)
    g = int(math.sqrt(n)); c = period / g
    pts = [((i + .15 + .7 * r.random()) * c, (j + .15 + .7 * r.random()) * c) for i in range(g) for j in range(g)]
    y, x = np.mgrid[0:period, 0:period]
    d = []
    for px, py in pts:
        dx = np.abs(x - px); dx = np.minimum(dx, period - dx); dy = np.abs(y - py); dy = np.minimum(dy, period - dy)
        d.append(np.hypot(dx * sx, dy * sy))
    d = np.array(d); ids = d.argmin(0); s = np.sort(d, 0)
    ox = np.zeros((period, period)); oy = ox.copy()         # light from the top left
    for k, (px, py) in enumerate(pts):
        m = ids == k
        dx = (x - px + period / 2) % period - period / 2; dy = (y - py + period / 2) % period - period / 2
        ox[m] = dx[m]; oy[m] = dy[m]
    return s[0], s[1], (-ox - oy), ids


class Room:
    def __init__(self, r, style):
        self.r, self.style = r, style
        self.ink = np.full((H, W), NONE, np.uint8)
        self.pri = np.ones((H, W), np.float32)
        self.paper = np.zeros((28, 40), np.uint8)
        self.mode = np.zeros((28, 40), np.uint8)
        self.anim = {}
        self.g = r.map

    # ---- drawing
    def put(self, mask, c, pri=1.0):
        self.ink[mask] = c
        self.pri[mask] = pri

    def put_anim(self, cx, cy, fam, c):
        f, w, h = FAM[fam]
        self.anim[cy, cx] = f + (cx % w) + (cy % h) * w
        self.ink[cy * 8, cx * 8] = c; self.pri[cy * 8, cx * 8] = 999        # (just its ink)

    def shape(self):
        im = Image.new('1', (W, H)); return im, ImageDraw.Draw(im)

    def stamp(self, im, c, pri=1.0, level=1.0):
        m = np.array(im, bool)
        if level < 1: m &= BAY < level
        self.put(m, c, pri)

    def cell(self, cx, cy):
        """the map character under screen cell cx, cy"""
        if cy < 0: cy = 0
        if cy > 27: return '#'
        return self.g[cy // 2][max(0, min(31, (max(0, min(39, cx)) * 8 + 4) // 10))]

    def solid(self, cx, cy): return self.cell(cx, cy) == '#'

    def wipe(self, cx, cy, paper=BLACK):
        self.ink[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = NONE
        self.paper[cy, cx] = paper
        self.anim.pop((cy, cx), None)

    # ---- encoding
    def encode(self):
        bits = np.zeros((28, 40, 8), np.uint8); col = np.zeros((28, 40), np.uint8)
        for cy in range(28):
            for cx in range(40):
                sl = np.s_[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
                k, p = self.ink[sl], self.pri[sl]
                pap = int(self.paper[cy, cx]); m = (k != NONE) & (k != pap)
                if not m.any():
                    col[cy, cx] = pap * 16 + WHITE; continue
                w = {int(c): float(p[m & (k == c)].sum()) for c in np.unique(k[m])}
                c = max(w, key=w.get)
                m &= (k == c) | (p >= p[m & (k == c)].mean() / 1.9)     # faint background doesn't turn into it
                if m.all() and c < 8 and (k == c).all():
                    pap, c = c, WHITE; m = np.zeros((8, 8), bool); self.paper[cy, cx] = pap
                bits[cy, cx] = np.packbits(m, axis=1)[:, 0]
                col[cy, cx] = pap * 16 + c
        self.bits, self.col = bits, col
        return bits, col

    def image(self, fam=None):
        self.encode()
        out = np.zeros((H, W, 3), np.uint8); pal = np.array(PAL, np.uint8)
        for cy in range(28):
            for cx in range(40):
                b = self.bits[cy, cx]
                if (cy, cx) in self.anim and fam is not None: b = fam[self.anim[cy, cx]]
                m = np.unpackbits(np.array(b, np.uint8)[:, None], axis=1).astype(bool)
                c = self.col[cy, cx]
                out[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = np.where(m[..., None], pal[c & 15], pal[c >> 4])
        return Image.fromarray(out)


# ---------------------------------------------------------------- pieces of scenery
def frond(d, x, y, ang, ln, droop=1.0, w=1, leaf=7):
    """a palm or fern frond: a drooping spine with leaflets"""
    px, py, a = x, y, math.radians(ang)
    n = max(3, int(ln / 2.5))
    for k in range(n):
        nx, ny = px + 2.5 * math.cos(a), py + 2.5 * math.sin(a)
        d.line([px, py, nx, ny], 1, width=w)
        l = leaf * math.sin(math.pi * min(1, (k + 2) / n) ** .7) + 1
        for s in (-1, 1):
            b = a + s * 1.0
            d.line([nx, ny, nx + l * math.cos(b), ny + l * math.sin(b) + l * .25], 1)
        px, py = nx, ny
        a += droop * .05


def broadleaf(d, x, y, ang, ln, wd):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    def side(s):
        return [(x + ux * ln * t - s * uy * wd * math.sin(math.pi * t ** .75), y + uy * ln * t + s * ux * wd * math.sin(math.pi * t ** .75))
                for t in [i / 10 for i in range(11)]]
    d.polygon(side(1) + side(-1)[::-1], fill=1)
    d.line([x, y, x + ux * ln * .9, y + uy * ln * .9], 0)
    for t in (.3, .5, .7):
        mx, my = x + ux * ln * t, y + uy * ln * t
        for s in (-1, 1): d.line([mx, my, mx + ux * wd * .5 - s * uy * wd * .6, my + uy * wd * .5 + s * ux * wd * .6], 0)


def clump(d, x, y, r, rnd, n=26, ln=6):
    """a mass of small leaves"""
    for k in range(n):
        a = rnd.random() * 6.28; q = r * math.sqrt(rnd.random())
        px, py = x + q * math.cos(a) * 1.3, y + q * math.sin(a) * .8
        b = .3 + rnd.random() * 2.4
        d.polygon([(px, py), (px + ln * .5 * math.cos(b - .5), py + ln * .5 * math.sin(b - .5)), (px + ln * math.cos(b), py + ln * math.sin(b)),
                   (px + ln * .5 * math.cos(b + .5), py + ln * .5 * math.sin(b + .5))], fill=1)


def crystal(d, x, y, ang, ln, w):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    p = [(x + nx * w, y + ny * w), (x + ux * ln * .75 + nx * w, y + uy * ln * .75 + ny * w), (x + ux * ln, y + uy * ln),
         (x + ux * ln * .75 - nx * w, y + uy * ln * .75 - ny * w), (x - nx * w, y - ny * w)]
    d.polygon(p, fill=1)
    q = (x + ux * ln * .7 - nx * w * .2, y + uy * ln * .7 - ny * w * .2)
    d.line([p[1], q, p[3]], 0); d.line([q, (x - nx * w * .2, y - ny * w * .2)], 0)


def relief_sun(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], outline=1); d.ellipse([x - r * .62, y - r * .62, x + r * .62, y + r * .62], outline=1)
    for k in range(16):
        a = k * math.pi / 8
        d.polygon([(x + r * 1.45 * math.cos(a), y + r * 1.45 * math.sin(a)), (x + r * 1.08 * math.cos(a + .14), y + r * 1.08 * math.sin(a + .14)),
                   (x + r * 1.08 * math.cos(a - .14), y + r * 1.08 * math.sin(a - .14))], outline=1)
    for s in (-1, 1): d.ellipse([x + s * r * .28 - 3, y - r * .2 - 2, x + s * r * .28 + 3, y - r * .2 + 3], fill=1)
    d.arc([x - r * .3, y - r * .1, x + r * .3, y + r * .4], 20, 160, fill=1)
    d.line([(x, y - 2), (x - 2, y + r * .16), (x + 2, y + r * .16)], 1)


def guardian(d, x, y, s=1.0):
    """a seated stone figure, feet at y"""
    def q(*p): return [(x + a * s, y + b * s) for a, b in p]
    d.polygon(q((-26, 0), (26, 0), (26, -8), (-26, -8)), outline=1)
    d.polygon(q((-20, -8), (-20, -30), (-9, -32), (-9, -8)), outline=1); d.polygon(q((20, -8), (20, -30), (9, -32), (9, -8)), outline=1)
    d.polygon(q((-20, -30), (-24, -58), (-12, -66), (12, -66), (24, -58), (20, -30)), outline=1)
    d.polygon(q((-11, -66), (-13, -88), (-18, -98), (18, -98), (13, -88), (11, -66)), outline=1)
    for k in range(5): d.line(q((-16 + k * 8, -98), (-20 + k * 10, -110)), 1)
    for k in (-1, 1): d.rectangle([x + (k * 6 - 3) * s, y - 86 * s, x + (k * 6 + 2) * s, y - 83 * s], fill=1)
    d.line(q((-6, -74), (6, -74)), 1); d.line(q((0, -84), (-2, -78), (2, -78)), 1)
    d.line(q((-14, -56), (0, -46), (14, -56)), 1); d.line(q((-16, -50), (0, -40), (16, -50)), 1)


# ---------------------------------------------------------------- skies
DAY = [(BLUE, None, 0), (BLUE, TEAL, .2), (BLUE, TEAL, .45), (BLUE, TEAL, .7), (TEAL, None, 0), (TEAL, CYAN, .2), (TEAL, CYAN, .42)]
DAWN = [(BLUE, None, 0), (BLUE, MAGENTA, .25), (BLUE, MAGENTA, .6), (MAGENTA, None, 0), (MAGENTA, SALMON, .25), (MAGENTA, SALMON, .55), (RED, YELLOW, .4), (BROWN, YELLOW, .6)]


def sky(R, rows, sun=None, steps=DAY):
    """rows = cell rows of sky.  Blue at the top to a bright horizon."""
    for cy in range(rows):
        t = cy / max(1, rows - 1)
        p, i, l = steps[min(len(steps) - 1, int(t * len(steps)))]
        R.paper[cy] = p
        y = slice(cy * 8, cy * 8 + 8); R.ink[y] = NONE
        if i is not None:
            m = np.zeros((H, W), bool); m[y] = BAY[y] < l; R.put(m, i, .3)
    if sun:
        x, y, r = sun
        R.put((XX - x) ** 2 + (YY - y) ** 2 <= r * r, YELLOW, 3)
        for k in range(16):
            a = k * math.pi / 8; im, d = R.shape(); q = r + (9 if k & 1 else 14)
            d.line([x + (r + 4) * math.cos(a), y + (r + 4) * math.sin(a), x + q * math.cos(a), y + q * math.sin(a)], 1)
            R.stamp(im, YELLOW, 1.2)


def cloud(R, x, y, w, c=WHITE):
    rnd = random.Random(int(x * 7 + y)); n = max(4, int(w / 7))
    im, d = R.shape()
    for k in range(n):
        px = x + w * (k + .5) / n; h = 5 + 5 * math.sin(math.pi * (k + .5) / n) * (.6 + .5 * rnd.random())
        d.ellipse([px - 8, y - h, px + 8, y + 5], fill=1)
    d.rectangle([x - 10, y + 3, x + w + 10, y + 9], fill=0)
    m = np.array(im, bool)
    R.put(m & ~((YY > y - 2) & (BAY > .62)), c, 1.2)
    R.ink[m & (YY > y - 2) & (BAY > .62)] = NONE


def ridge(R, base, amp, seed, line, fill, rim):
    """a range of hills in a flat dark colour with a lit rim"""
    r = random.Random(seed); ph = [r.random() * 6.28 for _ in range(4)]
    prof = base - amp * (.5 + .3 * np.sin(XX[0] * .021 + ph[0]) + .22 * np.sin(XX[0] * .052 + ph[1]) + .1 * np.sin(XX[0] * .13 + ph[2]))
    below = YY >= prof[None, :]
    for cy in range(28):
        for cx in range(40):
            q = prof[cx * 8:cx * 8 + 8]; sl = np.s_[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
            if cy * 8 >= q.max(): R.paper[cy, cx] = fill; R.ink[sl] = NONE
            elif cy * 8 + 8 > q.min():      # the skyline: hill-coloured paper, the sky above drawn in ink
                old = int(R.paper[cy, cx]); R.paper[cy, cx] = fill
                R.ink[sl] = np.where(below[sl], NONE, old); R.pri[sl] = 1
    if rim is not None: R.put(below & (YY < prof[None, :] + line), rim, 1.6)
    return prof


# ---------------------------------------------------------------- region backdrops
SUNS = {1: (216, 26, 15), 10: (54, 30, 14), 11: (268, 34, 14), 12: (100, 24, 12), 40: (196, 52, 22)}


def jungle_back(R):
    r = R.r; rnd = random.Random(r.id * 13 + r.bdoff * 101)
    top = max(r.sky * 4 // 8, 4) if r.sky else 0
    valley = r.id == 40
    y0 = 0
    if top:
        sky(R, top + 2, sun=SUNS.get(r.id), steps=DAWN if valley else DAY)
        hy = top * 8
        done = []; sun = SUNS.get(r.id, (999, 0, 0))
        while len(done) < 3:
            x, y, w = rnd.randrange(6, 260), rnd.randrange(12, max(20, hy - 14)), rnd.randrange(26, 58)
            if x - 10 < sun[0] + sun[2] + 15 and x + w + 10 > sun[0] - sun[2] - 15 or any(abs(y - b) < 16 and x < a + c + 24 and a < x + w + 24 for a, b, c in done):
                rnd.random()
                if rnd.random() < .99: continue
                break
            done.append((x, y, w)); cloud(R, x, y, w, PINK if valley else WHITE)
        ridge(R, hy + 8, 26, r.id, 1.5, MAGENTA if valley else BLUE, SALMON if valley else SKY)
        prof = ridge(R, hy + 24, 22, r.id + 50, 0, BLACK, None)
        im, d = R.shape()
        for x in range(-6, 330, 9): clump(d, x, prof[max(0, min(319, x))] + 9, 9, rnd, 14, 7)
        m = np.array(im, bool) & (YY >= prof[None, :] + 1); R.put(m, GREEN, 1.4)
        y0 = hy + 16
    for k in range(7):                                  # far trunks, in blue haze
        x = int(20 + k * 46 + rnd.randrange(-14, 14)); w = rnd.randrange(8, 16); ln = rnd.randrange(-12, 12)
        im, d = R.shape()
        d.polygon([(x + ln, y0), (x + w + ln, y0), (x + w + 3, 224), (x - 3, 224)], fill=1)
        lit = np.array(im, bool) & (((XX - x) % 5 < 2) | (BAY < .18))
        R.put(lit & (YY >= y0 + 10), BLUE, .6)
    if not valley:                                      # light shafts
        for k in range(2):
            x = rnd.randrange(60, 280); im, d = R.shape()
            d.polygon([(x, y0), (x + 14, y0), (x - 40, 190), (x - 76, 190)], fill=1)
            R.put(np.array(im, bool) & ((XX + YY) % 4 == 0) & (YY % 2 == 0) & (YY > y0 + 12), GREEN, .5)
    if not top:                                         # the canopy overhead
        im, d = R.shape()
        for x in range(-4, 330, 8): clump(d, x, 2 + 7 * math.sin(x * .045 + r.id) + rnd.random() * 8, 14, rnd, 22, 9)
        R.stamp(im, GREEN, 1.2)
        im, d = R.shape()
        for k in range(7): frond(d, rnd.randrange(0, 320), -2, 60 + rnd.randrange(0, 60), 34 + rnd.randrange(20), .6, 1, 7)
        R.stamp(im, GREEN, 1.3)
    im, d = R.shape()                                   # undergrowth behind the path
    for k in range(15):
        x = k * 23 + rnd.randrange(-8, 8); gy = 228 if r.id in (4, 10, 11, 12) else 204
        if rnd.random() < .5:
            for a in (-150, -120, -90, -60, -30): frond(d, x, gy, a + rnd.randrange(-8, 8), 26 + rnd.randrange(18), .9 if a > -90 else -.9, 1, 5)
        else:
            for a in (-140, -105, -75, -40): broadleaf(d, x, gy, a + rnd.randrange(-10, 10), 26 + rnd.randrange(12), 6)
    R.stamp(im, GREEN, 1.0)
    im, d = R.shape()                                   # lianas
    for k in range(0 if valley else 3):
        x = rnd.randrange(20, 250); x2 = x + rnd.randrange(40, 90); dip = rnd.randrange(30, 80)
        pts = [(x + (x2 - x) * t / 20, y0 + 4 + dip * 4 * (t / 20) * (1 - t / 20)) for t in range(21)]
        d.line(pts, 1)
        for p in pts[::3]: d.polygon([p, (p[0] + 3, p[1] + 5), (p[0] - 1, p[1] + 4)], fill=1)
    R.stamp(im, GREEN, .9)


def cave_back(R):
    r = R.r; rnd = random.Random(r.id * 31)
    a, b, l, ids = worley(160, 25, 11 + r.id % 3, 1, .7)
    a, b, l = (np.tile(q, (2, 2))[:H, :W] for q in (a, b, l))
    R.put((b - a > 2.2) & (l > 14) & (BAY < .5), BLUE, .6)
    R.put((b - a > 1) & (b - a < 3) & (l > 2), BLUE, .7)
    for k in range(3):                                  # flowstone columns
        x = rnd.randrange(20, 300); w = rnd.randrange(12, 22)
        q = w * (.55 + .45 * np.abs((YY - 112) / 112) ** 1.6) * (1 + .06 * np.sin(YY * .3 + k))
        u = (XX - x + q) / (2 * q); m = (u >= 0) & (u < 1)
        v = (np.sin(u * 11 + .7 * np.sin(YY * .06 + k)) * .5 + .5) * (1.1 - u)
        R.ink[m] = NONE; R.put(m & (v > BAY * .9), MAGENTA, .8)
    for k in range(16):                                 # glow-worms
        x, y = rnd.randrange(4, 316), rnd.randrange(8, 120)
        R.put((abs(XX - x) + abs(YY - y)) <= (k % 4 == 0), CYAN, 30)


def temple_back(R):
    r = R.r; rnd = random.Random(r.id * 3)
    if r.id == 34:
        n = r.sky * 4 // 8 + 2
        sky(R, n, sun=(160, 30, 17))
        for k in range(3): cloud(R, (14, 68, 236)[k], (18, 38, 26)[k], 40)
        ridge(R, n * 8 - 4, 24, 9, 1.5, BLUE, SKY)
        prof = ridge(R, n * 8 + 18, 18, 19, 0, BLACK, None)
        im, d = R.shape()
        for x in range(-6, 330, 8): clump(d, x, prof[max(0, min(319, x))] + 8, 8, rnd, 14, 7)
        R.put(np.array(im, bool) & (YY >= prof[None, :] + 1), GREEN, 2); return
    row = YY // 24; xo = (XX + (row % 2) * 20) % 40; yo = YY % 24       # big dressed stones, hardly lit
    hsh = (((XX + (row % 2) * 20) // 40) * 7 + row * 13 + r.id) % 5
    m = ((yo == 1) | (xo == 1)) & (BAY < .55) | (hsh == 0) & (BAY < .12)
    R.put(m & ~((yo == 0) | (xo == 0)), DARK, .5)
    im, d = R.shape()
    if r.id == 31:
        for x in (110, 222): relief_sun(d, x, 92, 24)
    elif r.id == 36:
        relief_sun(d, 160, 84, 27)
        for x in (84, 236): guardian(d, x, 144, .8)
    else:
        for x in {30: (110, 210), 33: (90, 180), 35: (150,)}[r.id]: guardian(d, x, {30: 176, 33: 160, 35: 120}[r.id])
    a = np.array(im, bool); g = a.copy()
    for s in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1)): g |= np.roll(a, s, (0, 1))
    R.ink[g] = NONE
    R.put(a, LIME if r.id == 36 else GREEN, 1.4)


def mine_back(R):
    r = R.r; rnd = random.Random(r.id * 5)
    a, b, l, ids = worley(128, 36, 77, 1, 1.0)
    a, b, l = (np.tile(q, (2, 3))[:H, :W] for q in (a, b, l))
    R.put((b - a > 1.6) & (l > 10) & (BAY < .35), DARK, .5)
    R.put((b - a > 1) & (b - a < 2.4) & (l > 4), DARK, .6)
    for k in range(3):                                  # veins of jade
        im, d = R.shape(); p = [(rnd.randrange(20, 290), rnd.randrange(30, 150))]
        for q in range(6): p.append((p[-1][0] + rnd.randrange(4, 11), p[-1][1] + rnd.randrange(-9, 10)))
        d.line(p, 1, width=2); R.stamp(im, GREEN, 2)
    if r.id == 54:
        im, d = R.shape(); relief_sun(d, 160, 136, 20); R.stamp(im, LIME, 2)


def paint(r, style):
    import terrain
    R = Room(r, style)
    dict(jungle=jungle_back, cave=cave_back, temple=temple_back, mine=mine_back)[style](R)
    terrain.ground(R)
    terrain.features(R)
    terrain.specials(R)
    return R


if __name__ == '__main__':
    import rooms, terrain
    from pathlib import Path
    fam = terrain.anim_frames()[2]
    root = Path(__file__).resolve().parents[1]
    ims = []
    for p in sorted((root / 'data/world').glob('*.txt')):
        reg = rooms.parse(p)
        for r in reg['rooms']:
            R = paint(r, reg['style']); im = R.image(fam); ims.append((r, im))
            u = len({bytes(R.bits[a, b]) for a in range(28) for b in range(40) if (a, b) not in R.anim})
            print(r.id, r.name, 'tiles', u)
            im.save(root / ('build/preview/room%02d.png' % r.id))
    for s in range(0, len(ims), 9):
        sh = Image.new('RGB', (3 * 324, 3 * 228), (60, 60, 60))
        for k, (r, im) in enumerate(ims[s:s + 9]): sh.paste(im, (k % 3 * 324 + 2, k // 3 * 228 + 2))
        sh.resize((sh.width * 3 // 2, sh.height * 3 // 2), Image.NEAREST).save(root / ('build/preview/sheet%d.png' % (s // 9)))
