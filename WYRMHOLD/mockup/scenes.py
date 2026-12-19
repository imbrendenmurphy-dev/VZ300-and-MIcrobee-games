"""Key frames for the mockup.  Each scene is painted directly at 128x64.

Rules of the house style
  * Backgrounds are painted: tonal ramps in clean dither steps (0, 1/4, 1/2, 3/4).
  * Characters are cels: flat colour, ink (blue) outline, no dither on them.
  * Blue is the darkness, red is the warm shadow, yellow is the light,
    green is the living world (grass, the wyrm, the hero's tunic).
"""
import math
import numpy as np
from core import Canvas, W, H, ASPECT, XX, YY, NAMES, text, text_width
from hero import Hero


def dist(cx, cy):
    """Aspect-corrected distance in horizontal pixels."""
    return np.sqrt((XX + 0.5 - cx) ** 2 + ((YY + 0.5 - cy) / ASPECT) ** 2)


ALL = np.ones((H, W), bool)


def edge(m):
    return m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))


def top_edge(m):
    return m & ~np.roll(m, 1, 0)


def flame(cv, x, y, t=0, size=1.0):
    """A torch flame: a teardrop that licks sideways with t."""
    k = math.sin(t * 2.1) * 0.6 + math.sin(t * 5.3) * 0.4
    tip = (x + k * 1.5 * size, y - 7 * size)
    outer = Canvas.poly([(x - 2.2 * size, y), (x - 1.5 * size, y - 3 * size), tip,
                         (x + 1.5 * size, y - 3 * size), (x + 2.2 * size, y), (x + 1.2, y + 1.5), (x - 1.2, y + 1.5)])
    inner = Canvas.poly([(x - 1.0 * size, y + 0.5), (x + k * 0.8, y - 4.2 * size), (x + 1.0 * size, y + 0.5)])
    cv.outline(outer, 'B')
    cv.px[outer] = NAMES['Y']
    cv.px[inner] = NAMES['R']


def stones(h, w, seed=1, oy=0):
    """Coursed stone: mortar mask and a per-stone tone offset (-1..1)."""
    row = (YY + oy) // h
    xs = XX + (row % 2) * (w // 2) + (row * 3) % 5
    col = xs // w
    rnd = np.sin(row * 12.9898 + col * 78.233 + seed) * 43758.5453
    tone = (rnd - np.floor(rnd)) * 2 - 1
    mortar = ((YY + oy) % h == 0) | (xs % w == 0)
    return mortar, tone


def glow(cx, cy, r):
    return np.clip(1 - dist(cx, cy) / r, 0, 1)


# ====================================================================== TITLE
def title(t=0, dragon_x=None, word=True):
    cv = Canvas('B')
    f = np.clip((YY - 2) / 40.0, 0, 1)
    cv.ramp(ALL, f, 'BBRRYY')
    d = dist(64, 27)
    sun = d < 25
    cv.ramp(sun, np.clip(1.3 - d / 25, 0, 1), 'RRYYY')
    for cy, x0, x1 in [(24, 36, 96), (29, 20, 64), (30, 74, 116), (19, 50, 82), (34, 6, 44), (35, 88, 126)]:
        band = Canvas.poly([(x0, cy), (x0 + 5, cy - 1), (x1 - 5, cy - 1), (x1, cy), (x1 - 3, cy + 0.9), (x0 + 3, cy + 0.9)])
        cv.px[band] = NAMES['R']
    for sx, sy in [(6, 2), (19, 6), (33, 1), (101, 3), (115, 8), (122, 1), (88, 5), (40, 5), (110, 12), (12, 11), (27, 9)]:
        cv.plot(sx, sy, 'Y')

    ridge = 40 + 2.5 * np.sin(XX / 9.0) + 1.5 * np.sin(XX / 3.7 + 1)
    cv.apply(YY > ridge, 'RB8')

    sil = Canvas.poly([(22, 64), (34, 52), (44, 46), (50, 41), (55, 38), (74, 38), (79, 42),
                       (88, 48), (98, 55), (110, 64)])
    sil |= Canvas.rect(54, 27, 75, 39)                    # curtain wall
    sil |= Canvas.rect(51, 22, 56, 39)                    # drum towers
    sil |= Canvas.poly([(50, 22), (53.5, 14), (57, 22)])
    sil |= Canvas.rect(73, 24, 78, 39)
    sil |= Canvas.poly([(72, 24), (75.5, 17), (79, 24)])
    sil |= Canvas.rect(61, 12, 67, 28)                    # great tower
    sil |= Canvas.poly([(60, 12), (64, 1), (68, 12)])
    sil |= Canvas.capsule(64, 1.5, 64, -2, 0.3)
    sil |= Canvas.poly([(64, -1), (70, 0.5), (64, 1)])
    sil |= Canvas.rect(67, 17, 70, 28)
    sil |= Canvas.poly([(66.5, 17), (68.5, 11), (70.5, 17)])
    for x in range(55, 75, 3):
        sil &= ~Canvas.rect(x, 27, x + 1, 28)
    cv.px[sil] = NAMES['B']
    cv.px[top_edge(sil) & (YY > 2) & (YY < 40)] = NAMES['R']
    for wx, wy in [(63, 16), (65, 20), (53, 28), (58, 31), (69, 31), (75, 29), (63, 24)]:
        cv.plot(wx, wy, 'Y')

    hill = YY > 50 - 5 * np.exp(-((XX - 6) / 18.0) ** 2) - 3 * np.exp(-((XX - 122) / 10.0) ** 2)
    cv.px[hill] = NAMES['B']
    tree = Canvas.capsule(12, 50, 14, 36, 1.8, 1.0) | Canvas.capsule(14, 38, 24, 28, 1.0, 0.4) | \
        Canvas.capsule(13, 43, 4, 31, 0.9, 0.3) | Canvas.capsule(20, 33, 22, 24, 0.6, 0.3) | \
        Canvas.capsule(7, 35, 0, 33, 0.5, 0.3) | Canvas.capsule(23, 29, 29, 27, 0.4, 0.2)
    cv.px[tree] = NAMES['B']
    dragon_sil(cv, 100 + t * 0.4 if dragon_x is None else dragon_x, 13, 0.9, wing=math.sin(t * 0.45))

    if word:
        text(cv, "WYRMHOLD", 0, 53, 'Y', shadow='R', sx=2, sy=1, centre=True)
    return cv


def dragon_sil(cv, x, y, s, wing=0.0, colour='B'):
    body = Canvas.capsule(x - 6 * s, y + 1, x + 5 * s, y, 1.4 * s, 1.0 * s)
    neck = Canvas.capsule(x + 5 * s, y, x + 9 * s, y - 2, 1.0 * s, 0.7 * s)
    head = Canvas.capsule(x + 9 * s, y - 2, x + 12 * s, y - 1.5, 1.0 * s, 0.5 * s)
    tail = Canvas.capsule(x - 6 * s, y + 1, x - 13 * s, y + 3, 1.0 * s, 0.3 * s)
    wy = -5 * wing
    wing_m = Canvas.poly([(x - 2 * s, y), (x - 4 * s, y - 5 * s + wy), (x - 11 * s, y - 6 * s + wy * 1.3),
                          (x - 8 * s, y - 3.5 * s + wy * 0.6), (x - 8 * s, y - 1), (x + 2 * s, y)])
    cv.px[body | neck | head | tail | wing_m] = NAMES[colour]


# ======================================================================= ROAD
def road(t=0, hx=58, hy=51, pose=None, hero=True, hscale=0.75, drift=0.0):
    """Storybook landscape: golden afternoon, the castle far off on its crag."""
    cv = Canvas('Y')
    # luminous sky: a breath of green overhead, pure gold towards the horizon
    cv.ramp(ALL, np.clip(1 - YY / 14.0, 0, 1) * 0.5, 'YG')
    # cumulus: gold with red bellies, piled high on the left
    for cx, cy, r in [(16, 10, 7), (25, 8, 6), (34, 11, 5), (8, 12, 5), (104, 6, 5), (112, 7, 6), (120, 9, 4)]:
        c = Canvas.ellipse(cx + drift, cy, r)
        cv.px[c] = NAMES['Y']
        cv.apply(c & (YY > cy + r * ASPECT * 0.2), 'YR4')
        cv.apply(c & (YY > cy + r * ASPECT * 0.6), 'YR8')
    # far mountains in a violet haze
    m1 = YY > 27 - 8 * np.exp(-((XX - 30) / 14.0) ** 2) - 6 * np.exp(-((XX - 100) / 16.0) ** 2) + 0.7 * np.sin(XX / 2.3)
    cv.apply(m1, 'YB8')
    cv.apply(m1 & ~np.roll(m1, 1, 1) & (XX < 30), 'YB4')
    # the castle on its crag, solid blue against the haze, a gold rim of sun
    crag = Canvas.poly([(48, 32), (56, 22), (60, 18), (68, 17), (73, 21), (80, 32)])
    c = crag | Canvas.rect(58, 11, 71, 19) | Canvas.rect(62, 5, 66, 12) | Canvas.poly([(61.5, 5), (64, -1), (66.5, 5)]) \
        | Canvas.rect(56, 9, 59, 19) | Canvas.poly([(55.5, 9), (57.5, 4), (59.5, 9)]) \
        | Canvas.rect(70, 10, 73, 19) | Canvas.poly([(69.5, 10), (71.5, 5), (73.5, 10)])
    for x in range(59, 71, 2):
        c &= ~Canvas.rect(x, 11, x + 1, 12)
    cv.px[c] = NAMES['B']
    cv.px[c & ~np.roll(c, -1, 1)] = NAMES['R']
    for wx, wy in [(64, 8), (60, 14), (68, 14)]:
        cv.plot(wx, wy, 'Y')
    # rolling hills, green, with blue in the folds and a gold crest
    for base, amp, per, ph in [(31, 2.5, 11, 0), (37, 3, 15, 2), (45, 4, 19, 4.5)]:
        ridge = base - amp * np.sin(XX / per + ph)
        hill = YY > ridge
        cv.px[hill] = NAMES['G']
        fold = hill & (YY < ridge + 2.5)
        cv.apply(fold & (np.cos(XX / per + ph) > 0.2), 'GB4')
        cv.px[top_edge(hill) & (np.cos(XX / per + ph) < 0)] = NAMES['Y']
    # far copses: blue blobs with green crowns
    for x, y, r in [(22, 31, 3), (27, 32, 2.5), (96, 34, 3), (102, 35, 2.5), (108, 32, 2), (40, 39, 2.5)]:
        tb = Canvas.ellipse(x, y, r)
        cv.px[tb] = NAMES['B']
        cv.px[tb & (YY < y - r * ASPECT * 0.2)] = NAMES['G']
    # the road: up from our feet, sweeping left, then right to the castle gate
    for y in range(31, 64):
        k = (y - 31) / 33.0
        cx = 66 - 24 * math.sin(k * 3.0) * k + 8 * k
        hw = 0.7 + 16 * k ** 1.7
        rowm = (XX[y] >= cx - hw) & (XX[y] < cx + hw)
        cv.px[y][rowm] = NAMES['Y']
        v = max(1, int(1 + 2 * k))
        cv.px[y][rowm & (XX[y] < cx - hw + v)] = NAMES['R']
        cv.px[y][rowm & (XX[y] >= cx + hw - v)] = NAMES['R']
        if k > 0.4:          # cart ruts
            for off in (-0.35, 0.35):
                rx = int(cx + off * hw)
                if (y % 3) != 0:
                    cv.plot(rx, y, 'R')
    # foreground: a twisted oak on the right edge, framing the shot
    trunk = Canvas.poly([(110, 64), (116, 40), (114, 26), (119, 26), (122, 40), (128, 46), (128, 64)])
    branches = Canvas.capsule(116, 30, 100, 16, 1.3, 0.5) | Canvas.capsule(118, 28, 128, 12, 1.2, 0.6) | \
        Canvas.capsule(106, 22, 96, 24, 0.6, 0.3)
    cv.px[trunk | branches] = NAMES['B']
    cv.px[(trunk | branches) & ~np.roll(trunk | branches, 1, 1)] = NAMES['R']
    canopy = np.zeros((H, W), bool)
    for cx, cy, r in [(124, 2, 12), (110, 4, 9), (98, 12, 6), (100, 2, 7), (128, 16, 8)]:
        canopy |= Canvas.ellipse(cx, cy, r)
    cv.px[canopy] = NAMES['B']
    lit = np.zeros((H, W), bool)
    for cx, cy, r in [(120, 0, 8), (107, 2, 6), (96, 10, 4), (97, 0, 5)]:
        lit |= Canvas.ellipse(cx - 1.5, cy - 1, r)
    cv.apply(canopy & lit, 'BG8')
    lit2 = np.zeros((H, W), bool)
    for cx, cy, r in [(117, -1, 5), (105, 1, 4), (95, 9, 2.5), (95, -1, 3)]:
        lit2 |= Canvas.ellipse(cx - 2, cy - 1, r)
    cv.px[canopy & lit2] = NAMES['G']
    # the oak's shadow across the grass
    shade = (YY > 52) & (XX > 84) & (YY > 64 - (XX - 84) * 0.5)
    cv.apply(shade & ~trunk, 'GB8')
    # grass tufts and wild flowers
    for x in range(4, 110, 9):
        y = 58 + (x * 7) % 5
        cv.plot(x, y, 'B'); cv.plot(x + 1, y - 1, 'B'); cv.plot(x + 2, y, 'B')
    for x, y in [(12, 54), (20, 60), (34, 57), (90, 61), (98, 56), (8, 62)]:
        cv.plot(x, y, 'R')
        cv.plot(x, y - 1, 'Y')
    # the hero, small on the road, striding off towards adventure
    sw = math.sin(t * 0.5) * 25
    if hero:
        Hero(hscale).draw(cv, hx, hy, pose or dict(lean=6, sh_f=-sw, el_f=20, sh_b=sw, el_b=20,
                                                   hip_f=sw, kn_f=-15, hip_b=-sw, kn_b=-15, cape=35, sword=None))
    return cv


# ======================================================================= GATE
def gate(t=0, pose=None, drop=None, hero=True, hx=63, hy=43, hscale=1.25, crushed=False, dust=0.0):
    cv = Canvas('B')
    tl, tr = (26, 25), (102, 25)
    flick = 0.04 * math.sin(t * 1.7) + 0.03 * math.sin(t * 4.1)
    L = np.clip(np.maximum(glow(*tl, 40), glow(*tr, 40)) ** 1.6 + flick, 0, 1)
    wall = YY < 50
    mortar, tone = stones(5, 11, seed=3)
    cv.ramp(wall, np.clip(L * 0.95 + tone * (0.04 + 0.14 * (L > 0.02) * (L < 0.35)), 0, 1), 'BBRRRY')
    cv.px[wall & mortar & (L > 0.55)] = NAMES['B']
    cv.px[wall & mortar & (L <= 0.55)] = NAMES['B']
    # stone tops catch the light
    cv.px[wall & np.roll(mortar, 1, 0) & ~mortar & (L > 0.62)] = NAMES['Y']
    # moss creeping up from the floor
    moss = wall & (YY > 44 + 2 * np.sin(XX / 4.0) + 2 * np.sin(XX / 1.7)) & ~mortar
    cv.apply(moss & (L < 0.3), 'BG4')

    ax, aw, base = 64, 20, 52
    arch = Canvas.poly([(ax - aw, base), (ax - aw, 26), (ax - aw + 3, 16), (ax - 9, 9), (ax, 6),
                        (ax + 9, 9), (ax + aw - 3, 16), (ax + aw, 26), (ax + aw, base)])
    ring = Canvas.poly([(ax - aw - 4, base), (ax - aw - 4, 25), (ax - aw, 13), (ax - 10, 5), (ax, 1),
                        (ax + 10, 5), (ax + aw, 13), (ax + aw + 4, 25), (ax + aw + 4, base)]) & ~arch
    cv.ramp(ring, np.clip(L * 1.2 + 0.15, 0, 1), 'BRRY')
    angle = np.degrees(np.arctan2((YY + 0.5 - 30) / ASPECT, XX + 0.5 - ax))
    cv.px[ring & ((angle % 12) < 1.3) & (YY < 28)] = NAMES['B']
    cv.px[ring & ((YY - 1) % 6 == 0) & (YY >= 28)] = NAMES['B']
    cv.px[edge(ring | arch) & ~arch] = NAMES['B']
    # darkness within, a faint red breath from far inside
    cv.ramp(arch, glow(64, 46, 26) * 0.5, 'BR')
    if drop is None:
        bars = arch & (YY < 20) & (((XX - ax) % 5 == 0) | (YY % 4 == 1))
        cv.px[bars] = NAMES['R']
        for x in range(ax - aw + 2, ax + aw, 5):
            cv.px[Canvas.poly([(x - 0.5, 19.5), (x + 1.5, 19.5), (x + 0.5, 23)]) & arch] = NAMES['R']
    # floor: flagstones in perspective
    floor = YY >= 50
    FL = np.clip(L * 0.8 + (YY - 50) / 30.0, 0, 1)
    cv.ramp(floor, FL, 'BRRY')
    k = (XX + 0.5 - 64) / (YY - 36.5)
    seam = np.abs(k * 2.5 - np.round(k * 2.5)) * (YY - 36.5) < 0.6
    cv.px[floor & seam] = NAMES['B']
    for yy in (52, 56, 61):
        cv.px[floor & (YY == yy)] = NAMES['B']
    # torches
    for (x, y) in (tl, tr):
        cv.px[Canvas.capsule(x, y + 1, x, y + 6, 0.9, 0.5)] = NAMES['B']
        cv.px[Canvas.rect(x - 2, y, x + 3, y + 1)] = NAMES['B']
        flame(cv, x + 0.5, y, t * 0.7 + x, 1.3)
    # the hero's shadow, then the hero
    if hero and not crushed:
        sh = Canvas.ellipse(hx + 1, 56, 10 * hscale / 1.25, 1.2)
        cv.apply(sh, 'BR4')
        pose = pose or dict(lean=-6, head=-10, sh_f=168, el_f=-8, sword=176, sh_b=-40, el_b=50,
                            hip_f=24, kn_f=-8, hip_b=-20, kn_b=-4, cape=55, mouth='shut')
        Hero(hscale).draw(cv, hx, hy, pose, rim=('R', 'lr') if drop is not None else None)
    if drop is not None:
        # the portcullis falls: iron grid, lit from the torches on its face, teeth leading
        bot = 20 + drop * 34
        grid = arch & (YY < bot) & ((((XX - ax) % 5) == 0) | (((YY - int(bot)) % 4) == 3))
        cv.px[grid] = NAMES['B']
        cv.px[grid & ~np.roll(grid, 1, 1) & ((XX - ax) % 5 == 0)] = NAMES['R']
        cv.px[grid & ((YY - int(bot)) % 4 == 3) & ((XX + YY) % 3 == 0)] = NAMES['R']
        for x in range(ax - aw + 2, ax + aw, 5):
            tooth = Canvas.poly([(x - 0.5, bot - 0.5), (x + 1.5, bot - 0.5), (x + 0.5, bot + 3)]) & arch
            cv.px[tooth] = NAMES['R']
            cv.px[tooth & ~np.roll(tooth, -1, 1)] = NAMES['Y']
        if crushed:
            cv.px[Canvas.ellipse(hx + 7, 55, 3, 1.3)] = NAMES['B']       # one boot, no more
            cv.apply(Canvas.ellipse(hx, 56, 9, 1.6) & (YY > 54), 'BR8')
        if dust > 0:
            for i in range(int(26 * dust)):
                px = ax - aw - 3 + (i * 37 % (2 * aw + 6))
                py = 53 - (i * 7 % 7) * dust
                cv.plot(px, py, 'Y' if i % 3 == 0 else 'R')
    return cv


# ==================================================================== BRIDGE
BRIDGE_Y = 42          # walking surface of the bridge
GAP = (52, 76)         # the broken span


def bridge(t=0, hx=64, hy=30, pose=None, crumble=0.0, hero=True, flash=0, lip=0.0, hscale=1.1, behind=False,
           debris=None, lip2=0.0):
    """A broken stone bridge over a bottomless, glowing abyss.  Side-on."""
    cv = Canvas('B')
    # the abyss breathes light up from below: blue above, red, gold far down
    f = np.clip((YY - 30) / 34.0, 0, 1) ** 0.8
    cv.ramp(ALL, f, 'BBRRYY')
    # far piers: silhouettes half as bright as the haze around them
    for x0, w0 in [(6, 6), (44, 5), (100, 6), (120, 5), (70, 4)]:
        pier = Canvas.rect(x0, 0, x0 + w0, 64) | Canvas.poly([(x0 - 1.5, 12), (x0 + w0 + 1.5, 12), (x0 + w0, 15), (x0, 15)])
        cv.ramp(pier, f * 0.55, 'BBRRYY')
    # near piers: hard blue, rimmed by the glow on the side facing it
    for x0, w0 in [(24, 9), (86, 10)]:
        pier = Canvas.rect(x0, 0, x0 + w0, 64) | Canvas.poly([(x0 - 2, 10), (x0 + w0 + 2, 10), (x0 + w0, 14), (x0, 14)])
        cv.px[pier] = NAMES['B']
        cv.px[pier & ~np.roll(pier, 1, 1) & (YY > 24)] = NAMES['R']
        cv.px[pier & ~np.roll(pier, -1, 1) & (YY > 24)] = NAMES['R']
    # a gothic arch spanning the near piers, high up in the dark
    arc = (dist(60, 16) < 30) & (dist(60, 16) > 26) & (YY < 16) & (XX > 30) & (XX < 90)
    cv.px[arc] = NAMES['B']
    # hanging chains
    for x, l in [(60, 20), (66, 14), (110, 24)]:
        cv.px[(XX == x) & (YY < l) & (YY % 2 == 0)] = NAMES['B']
        cv.px[(XX == x + 1) & (YY < l) & (YY % 2 == 1)] = NAMES['B']
    # embers rising
    for i in range(18):
        ex = (i * 29 + int(t * 0.6) * (i % 3 + 1)) % 128
        ey = 63 - ((i * 13 + int(t * (1 + i % 3))) % 40)
        cv.plot(ex, ey, 'Y' if i % 3 else 'R')
    pose = pose or dict(lean=30, head=10, sh_f=115, el_f=-25, sh_b=-110, el_b=25, hip_f=100, kn_f=-75,
                        hip_b=-40, kn_b=-55, cape=100, sword=None, mouth='yell', brow='brave')
    if hero and behind:
        Hero(hscale).draw(cv, hx, hy, pose, rim=('R', 'lrb'))
    # the bridge: a deck of dressed stone on arches, broken mid-span
    by = BRIDGE_Y
    g0 = GAP[0] - lip
    g1 = GAP[1] + lip2
    deck = Canvas.rect(0, by, 128, by + 5)
    piers = np.zeros((H, W), bool)
    for x0, x1 in [(-30, 40), (88, 158)]:
        cx = (x0 + x1) / 2
        piers |= Canvas.rect(x0, by + 5, x1, 64) & ~(dist(cx, 64) < (x1 - x0) / 2 - 6)
    piers |= Canvas.rect(36, by + 5, 46, 64) | Canvas.rect(82, by + 5, 92, 64)
    bridge_m = deck | piers
    gap = Canvas.poly([(g0, by - 4), (g0 + 3, by + 1), (g0 + 1, by + 3), (g0 + 4, by + 5),
                       (g0 + 2, by + 6), (g1 - 1, by + 6), (g1 + 2, by + 4), (g1 - 1, by + 2),
                       (g1 + 1, by + 1), (g1, by - 4)])
    bridge_m &= ~gap
    cv.px[bridge_m] = NAMES['B']
    # the deck's face: dressed blocks, dark red, a gold lip where the glow catches
    face = bridge_m & (YY >= by) & (YY < by + 5)
    cv.px[face] = NAMES['R']
    cv.px[face & (((XX + ((YY - by - 1) // 2) * 5) % 10) == 0)] = NAMES['B']
    cv.px[face & (YY == by + 4)] = NAMES['B']
    cv.apply(face & (YY == by + 3), 'RB8')
    cv.px[top_edge(bridge_m)] = NAMES['Y']
    # piers lit on their inner faces by the glow
    cv.px[piers & ~gap & ~np.roll(piers, 1, 1) & (YY > by + 6)] = NAMES['R']
    cv.px[piers & ~gap & ~np.roll(piers, -1, 1) & (YY > by + 6)] = NAMES['R']
    arch_edge = piers & ~np.roll(piers, -1, 0) & (YY > by + 5)
    cv.px[arch_edge] = NAMES['Y']
    # parapet
    for x in range(2, 128, 10):
        post = Canvas.rect(x, by - 3, x + 2, by) & ~gap
        cv.px[post] = NAMES['B']
        cv.px[top_edge(post)] = NAMES['R']
    # broken edges, jagged and lit
    cv.px[edge(gap) & bridge_m] = NAMES['Y']
    # tumbling masonry
    for i, (x0, y0, sz) in enumerate([(56, 49, 3), (68, 53, 2.5), (62, 58, 2)]):
        fy = y0 + crumble * (8 + i * 5)
        fx = x0 + math.sin(crumble * 3 + i) * 2
        st = Canvas.poly([(fx, fy), (fx + sz * 1.6, fy - 0.6), (fx + sz * 2, fy + sz * 0.6), (fx + 0.4, fy + sz * 0.8)])
        cv.px[st] = NAMES['B']
        cv.px[top_edge(st)] = NAMES['R']
    # extra stones breaking away (x, y, size)
    for (x0, y0, sz) in (debris or []):
        st = Canvas.poly([(x0, y0), (x0 + sz * 1.6, y0 - 0.6), (x0 + sz * 2, y0 + sz * 0.6), (x0 + 0.4, y0 + sz * 0.8)])
        cv.px[st] = NAMES['B']
        cv.px[top_edge(st)] = NAMES['R']
    # the hint: the way to go glimmers green
    if flash:
        lipm = bridge_m & (XX >= GAP[1] - 1) & (XX < GAP[1] + 10) & (YY >= by) & (YY < by + 2)
        cv.px[lipm] = NAMES['G' if flash == 1 else 'Y']
        for i in range(5):
            cv.plot(GAP[1] + 2 + (i * 5 + t) % 9, by - 2 - (i * 3 + t) % 5, 'G')
    if hero and not behind:
        Hero(hscale).draw(cv, hx, hy, pose, rim=('R', 'lrb'))
    return cv


# ======================================================================= WYRM
def wyrm_head(cv, x, y, s=1.0, jaw=0.0, eye='open', face=-1, neck=None, lit='below', throat=0.0):
    """The wyrm's head, facing left by default.  (x, y) is the jaw hinge.
    Square units (u forward, v down), converted to tall pixels."""
    def Q(u, v):
        return x + face * u * s, y + v * s * ASPECT * 1.35

    ja = math.radians(jaw * 30)

    def J(u, v):                        # lower jaw space, hinged at (0, 0)
        return Q(u * math.cos(ja) - v * math.sin(ja), u * math.sin(ja) + v * math.cos(ja))

    def capsQ(a, b, r0, r1):
        return Canvas.capsule(*Q(*a), *Q(*b), r0 * s, r1 * s)

    sil = np.zeros((H, W), bool)
    nm = np.zeros((H, W), bool)
    if neck:
        for (u0, v0, r0), (u1, v1, r1) in zip(neck, neck[1:]):
            nm |= capsQ((u0, v0), (u1, v1), r0, r1)
    horn = Canvas.poly([Q(2, -9), Q(-4, -14), Q(-12, -17), Q(-19, -16.5), Q(-11, -14), Q(-4, -10.5), Q(-1, -6)])
    horn2 = Canvas.poly([Q(-1, -5), Q(-8, -7), Q(-15, -5.5), Q(-8, -4), Q(-2, -2)])
    frill = Canvas.poly([Q(-2, -2), Q(-9, 0), Q(-3, 1), Q(-10, 4), Q(-2, 4), Q(-7, 8), Q(1, 5)])
    skull = Canvas.poly([Q(-3, -6), Q(2, -10), Q(8, -11.5), Q(12, -11.8), Q(16, -10.5), Q(18, -8.4), Q(25, -6.8), Q(30, -6.4),
                         Q(33, -4.5), Q(34, -2), Q(33, 0.3), Q(20, 0.4), Q(6, 0.6), Q(2, 3), Q(-3, 2)])
    lower = Canvas.poly([J(-2, 0), J(10, -0.2), J(31, -0.2), J(32, 1.6), J(26, 3.4), J(14, 5), J(4, 5.6), J(-2, 4)])
    mouth = Canvas.poly([Q(4, 0.5), Q(33, 0.2), J(31, -0.2), J(4, 0.4)]) & ~skull
    sil = nm | horn | horn2 | frill | skull | lower | mouth
    cv.outline(sil, 'B')
    # neck: green scales, warm belly plates on the side facing the light
    if neck:
        cv.px[nm] = NAMES['G']
        cv.apply(nm & ((XX * 2 + YY * 3) % 7 < 2), 'B')
        under = nm & ~np.roll(nm, -3, 0)
        cv.apply(under, 'GY8')
        cv.px[nm & ~np.roll(nm, -1, 0)] = NAMES['Y']
        cv.apply(nm & ~np.roll(nm, 4, 0), 'GB8')
    cv.px[frill] = NAMES['R']
    cv.px[frill & ~np.roll(frill, -1, 0)] = NAMES['Y']
    cv.px[horn | horn2] = NAMES['Y']
    cv.px[(horn | horn2) & ~np.roll(horn | horn2, -1, 0)] = NAMES['R']
    cv.apply((horn | horn2) & np.roll(horn | horn2, 1, 0) & np.roll(horn | horn2, -1, 0), 'YR4')
    # skull: green, rim-lit gold along the top, the back sinking into shadow
    cv.px[skull] = NAMES['G']
    cv.apply(skull & (face * (XX + 0.5 - Q(0, 0)[0]) < 5 * s), 'GB8')
    cv.apply(skull & (face * (XX + 0.5 - Q(0, 0)[0]) < 1 * s), 'GB12')
    cv.apply(skull & (YY + 0.5 > Q(0, -1.5)[1]), 'GB4')
    cv.px[top_edge(skull)] = NAMES['Y']
    cv.px[skull & np.roll(top_edge(skull), 1, 0) & (face * (XX + 0.5 - Q(14, 0)[0]) > 0)] = NAMES['Y']
    # ridges of scale along the snout
    for u in range(18, 31, 4):
        cv.plot(*Q(u, -5.0 + (u - 18) * 0.05), 'B')
    # nostril, flaring
    nx, ny = Q(30.5, -4.2)
    cv.plot(nx, ny, 'B')
    cv.plot(nx + face, ny, 'B')
    # lower jaw: red, lit gold along its lower edge
    cv.px[lower] = NAMES['R']
    cv.px[lower & ~np.roll(lower, -1, 0)] = NAMES['Y']
    cv.apply(lower & ~np.roll(lower, -2, 0) & np.roll(lower, -1, 0), 'RY8')
    cv.px[edge(lower) & skull] = NAMES['B']
    # the maw
    if mouth.any():
        cv.px[mouth] = NAMES['B']
        cv.apply(mouth & (YY + 0.5 > Q(0, 1.5)[1]), 'BR8')
        if throat > 0:
            depth = np.clip(1 - np.abs(XX + 0.5 - Q(4, 0)[0]) / (30 * s), 0, 1)
            cv.ramp(mouth, np.clip(depth * throat * 1.4, 0, 1), 'BRRYY')
    # teeth
    for u in (8, 12, 16, 20, 24, 28, 31):
        tx, ty = Q(u, 0.4)
        cv.plot(tx, ty + 1, 'Y')
        if jaw > 0.25:
            cv.plot(tx, ty + 2, 'Y')
            bx, by = J(u - 1, 0)
            cv.plot(bx, by - 1, 'Y')
    # the eye: a burning almond with a slit, under a heavy brow
    ex, ey = Q(13, -6.6)
    if eye in ('open', 'half'):
        em = Canvas.ellipse(ex, ey, 3.0 * s, (2.0 if eye == 'open' else 1.0) * s)
        cv.px[np.roll(em, -1, 0) | np.roll(em, 1, 1) | np.roll(em, -1, 1)] = NAMES['B']
        cv.px[em] = NAMES['Y']
        cv.px[em & (np.abs(XX + 0.5 - ex) < 0.7)] = NAMES['R']
        cv.px[np.roll(top_edge(em), -1, 0)] = NAMES['B']
        cv.px[np.roll(top_edge(em), -2, 0) & (face * (XX + 0.5 - ex) < 1)] = NAMES['B']
    else:
        cv.px[Canvas.capsule(ex - 2.5 * s, ey, ex + 2.5 * s, ey, 0.5)] = NAMES['B']
    return sil


def wyrm(t=0, jaw=0.25, eye='open', rise=0.0, hx=32, hy=40, hpose=None, hero=True, behind_chest=False,
         chest_flash=0, throat=0.0, dragon=True, hscale=0.95, flames=None, reach=0.0, extra=None):
    cv = Canvas('B')
    # cavern: blue dark, warmed from below by the hoard
    L = np.clip(glow(44, 64, 70) * 1.0, 0, 1)
    cv.ramp(ALL, L, 'BBRR')
    # rock masses: back walls, a hanging ceiling of stalactites
    ceil = YY < 4 + 3 * np.abs(np.sin(XX / 3.3)) + 5 * np.maximum(0, np.sin(XX / 7.1 + 1)) ** 4
    cv.px[ceil] = NAMES['B']
    for x0, w0, ln in [(14, 3, 12), (30, 2, 8), (47, 3, 15), (61, 2, 9), (76, 3, 10)]:
        st = Canvas.poly([(x0, 0), (x0 + w0, 0), (x0 + w0 * 0.5, ln)])
        cv.px[st] = NAMES['B']
        cv.px[st & ~np.roll(st, 1, 1) & ~ceil] = NAMES['R']
    pillar = Canvas.poly([(0, 0), (9, 0), (7, 20), (10, 45), (8, 64), (0, 64)])
    cv.px[pillar] = NAMES['B']
    cv.apply(pillar & ~np.roll(pillar, -2, 1) & (YY > 20), 'BR8')
    # the wing, a ragged membrane spread across the dark behind
    wing = Canvas.poly([(120, 2), (96, 6), (70, 4), (56, 10), (66, 12), (60, 20), (74, 18), (72, 27), (86, 22), (96, 26), (128, 14), (128, 2)])
    cv.apply(wing, 'BR4')
    for (x1, y1) in [(56, 10), (60, 20), (72, 27)]:
        cv.px[Canvas.capsule(118, 4, x1, y1, 0.7, 0.3)] = NAMES['R']
    # gold hoard: mounds of coin, brighter towards the light
    hoard = YY > 49 - 6 * np.exp(-((XX - 34) / 20.0) ** 2) - 4 * np.exp(-((XX - 96) / 16.0) ** 2) + np.sin(XX / 2.1) * 0.6
    gl = np.clip(1.15 - (YY - 42) / 26.0, 0, 1) * 0.6 + glow(34, 46, 46) * 0.5
    cv.ramp(hoard, np.clip(gl, 0, 1), 'RRYY')
    cv.px[hoard & (((XX * 3 + YY * 5) % 13) == 0) & (YY > 52)] = NAMES['R']
    cv.px[top_edge(hoard)] = NAMES['Y']
    cv.px[hoard & (((XX * 13 + YY * 7 + int(t)) % 37) == 0)] = NAMES['Y']
    HP = dict(lean=-4, head=-12, sh_f=150, el_f=-20, sword=160, sh_b=-30, el_b=40,
              hip_f=28, kn_f=-6, hip_b=-22, kn_b=-8, cape=45, mouth='shut')
    if hero and behind_chest:
        Hero(hscale).draw(cv, hx, hy, hpose or HP, rim=('Y', 'tr'))
    chest = Canvas.rect(12, 46, 22, 52)
    cv.outline(chest, 'B')
    cv.px[chest] = NAMES['R']
    cv.px[Canvas.rect(12, 46, 22, 47) | Canvas.rect(16, 46, 18, 52)] = NAMES['G' if chest_flash == 1 else 'Y']
    if chest_flash:
        cv.px[edge(chest) & (YY < 48)] = NAMES['G' if chest_flash == 1 else 'Y']
        for i in range(4):
            cv.plot(10 + (i * 7 + t) % 14, 44 - (i * 2 + t) % 4, 'G')
    cv.px[Canvas.poly([(100, 50), (102, 47), (103, 49), (104, 46), (105, 49), (106, 47), (108, 50)])] = NAMES['Y']
    cv.px[Canvas.rect(101, 50, 108, 51)] = NAMES['R']
    # the wyrm: neck rising out of the dark at the right, head lowered
    breathe = math.sin(t * 0.25) * 0.5
    neck = [(-40, -30, 9), (-30, -20, 8.5), (-20, -10, 8), (-10, -3, 7), (-2, -2, 6)]
    if reach:
        neck = [(-40 - 36 * reach, -24 - 10 * reach, 9.5)] + neck
    if extra is not None and hero and not behind_chest:
        pass
    if dragon:
        wyrm_head(cv, 100 - 50 * reach, 31 + breathe - rise + 8 * reach, 1.35, jaw=jaw, eye=eye, face=-1, neck=neck, throat=throat)
    if flames is not None:
        flame_blast(cv, 64, 24, t, *flames)
    # the hero, small and defiant on the gold
    if hero and not behind_chest:
        Hero(hscale).draw(cv, hx, hy, hpose or HP, rim=('Y', 'tr'))
    if extra is not None:
        extra(cv)
    return cv


# ======================================================================= FIRE
def flame_blast(cv, mx, my, t, reach=1.0, dx=-92, dy=12, size=1.0):
    """Billows of dragonfire from (mx, my) along (dx, dy), as far as reach (0..1)."""
    puffs = []
    n = 12
    for i in range(n):
        k = i / (n - 1.0)
        if k > reach:
            break
        px = mx - 6 * np.sign(-dx) + k * dx
        py = my + k * dy + math.sin(i * 1.7 + t * 0.6) * 3 * k
        r = (5 + k * 22 + math.sin(i * 2.3 + t) * 2) * size
        puffs.append((px, py, r))
    if not puffs:
        return np.zeros((H, W), bool)
    outer = np.zeros((H, W), bool)
    mid = np.zeros((H, W), bool)
    core = np.zeros((H, W), bool)
    for px, py, r in puffs:
        outer |= dist(px, py) < r
        mid |= dist(px + 1, py - 0.5) < r * 0.85
        core |= dist(px + 2, py - 1) < r * 0.6
    cv.px[outer] = NAMES['R']
    cv.apply(outer & ~np.roll(outer, -2, 0) | outer & ~np.roll(outer, 2, 0), 'RB8')
    cv.px[mid] = NAMES['R']
    cv.apply(mid & ~core, 'RY8')
    cv.px[core] = NAMES['Y']
    return outer


def fire(t=0, reach=1.0, hero='recoil', char=0.0, jaw=1.0, fade_out=0.0):
    """The wrong move: dragonfire fills the frame, the hero a blue cutout."""
    cv = Canvas('B')
    mx, my = 104, 24
    outer = flame_blast(cv, mx, my, t, reach)
    # flying sparks
    for i in range(20):
        sx = (i * 41 + int(t * 4)) % 110
        sy = (i * 17 + int(t)) % 64
        if not outer[sy, sx] and reach > 0.3:
            cv.plot(sx, sy, 'Y' if i % 2 else 'R')
    # the jaws at the right edge
    wyrm_head(cv, 134, 27, 1.05, jaw=jaw, eye='open', face=-1, neck=[(-18, -10, 9), (-4, -2, 6)], throat=1.0)
    BLUE = dict(skin='B', tunic='B', legs='B', boots='B', helm='B', cape='B', blade='B')
    if hero == 'recoil':
        m = Hero(1.3, **BLUE).draw(
            cv, 30, 40, dict(lean=-25, head=-30, sh_f=175, el_f=50, sh_b=-150, el_b=-30, hip_f=35, kn_f=-35,
                             hip_b=-30, kn_b=-10, cape=110, sword=None, mouth='yell'), outline=False)
        cv.px[m & ~np.roll(m, -1, 1)] = NAMES['Y']
        cv.px[m & ~np.roll(m, 1, 0) & ~np.roll(m, -1, 1)] = NAMES['Y']
    elif hero == 'char':
        # what is left: a smoking blue statue that slumps and crumbles
        cv2 = Canvas('G')
        m = Hero(1.3, **BLUE).draw(
            cv2, 30, 40, dict(lean=-25 + char * 40, head=-30 + char * 60, sh_f=175 - char * 120, el_f=50, sh_b=-150 + char * 100,
                              el_b=-30, hip_f=35, kn_f=-35 - char * 60, hip_b=-30, kn_b=-10 - char * 60, cape=110 - char * 80,
                              sword=None, mouth='shut'), outline=False)
        sink = int(char * 8)
        m = np.roll(m, sink, 0)
        m[:sink] = False
        crumble = m & (((XX * 7 + YY * 13) % 17) < char * 10)
        cv.px[m & ~crumble] = NAMES['B']
        cv.px[m & ~crumble & ~np.roll(m, 1, 0)] = NAMES['R']
        # ash heap
        heap = Canvas.ellipse(30, 55, 6 + char * 6, (1 + char * 3) * ASPECT * 1.5) & (YY < 56)
        cv.px[heap] = NAMES['B']
        cv.px[top_edge(heap)] = NAMES['R']
        for i in range(6):     # smoke curls
            sx = 26 + i * 2 + int(math.sin(t * 0.3 + i) * 2)
            sy = 30 - (i * 5 + t) % 26
            cv.plot(sx, sy, 'R' if i % 2 else 'B')
    if fade_out > 0:
        from core import quad_mask
        cv.px[quad_mask(np.full((H, W), fade_out * 16))] = NAMES['B']
    return cv


SCENES = {
    'title': title,
    'road': road,
    'gate': gate,
    'bridge': bridge,
    'wyrm': wyrm,
    'fire': fire,
}
