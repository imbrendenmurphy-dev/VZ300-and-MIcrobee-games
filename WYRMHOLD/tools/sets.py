"""Painted backgrounds for the new scenes.  Side-on rooms share FLOOR, so the cast can stand on it."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', 'mockup'), os.path.join(HERE, '..', '..', 'mockup')) if os.path.isdir(p)))
from core import Canvas, W, H, ASPECT, XX, YY, NAMES, quad_mask
from scenes import dist, glow, edge, top_edge, stones, flame, ALL
import cast

FLOOR = 50


# ====================================================================== the journey: a moonlit forest road
def forest(t=0, drift=0.0, castle=True, rustle=0.0):
    """Night.  A great moon, the castle on its crag between the mountains, black pines, a pale road.
    drift scrolls the near trees (the camera tracking the walk)."""
    cv = Canvas('B')
    # sky: deep blue, warming to a red haze over the mountains, stars
    cv.ramp(ALL, np.clip(0.42 + YY / 70.0, 0, 1), 'BBRR')
    for i in range(26):
        sx, sy = (i * 47 + 13) % 128, (i * 29 + 5) % 22
        if (i + t // 6) % 7:
            cv.plot(sx, sy, 'Y' if i % 4 else 'G')
    mx, my = 96, 11
    d = dist(mx, my)
    cv.apply((d < 16) & (d >= 9), 'BR4')
    cv.apply((d < 12) & (d >= 9), 'BR8')
    moon = d < 9
    cv.px[moon] = NAMES['Y']
    cv.apply(moon & (dist(mx + 2, my + 1) < 3.2), 'YR4')
    cv.apply(moon & (dist(mx - 3, my - 2) < 2.0), 'YR4')
    # mountains: two ranges, the far one in red dither, the near one solid
    far = YY > 30 - 10 * np.abs(np.sin((XX + 12) / 19.0)) - 4 * np.abs(np.sin(XX / 7.0))
    cv.apply(far, 'BR4')
    cv.px[top_edge(far) & (XX > 70)] = NAMES['Y']
    if castle:
        cx, cy = 62, 20
        c = Canvas.rect(cx - 6, cy, cx + 6, cy + 10) | Canvas.rect(cx - 9, cy - 4, cx - 5, cy + 10) | Canvas.rect(cx + 5, cy - 6, cx + 9, cy + 10)
        c |= Canvas.poly([(cx - 9.5, cy - 4), (cx - 7, cy - 10), (cx - 4.5, cy - 4)]) | Canvas.poly([(cx + 4.5, cy - 6), (cx + 7, cy - 13), (cx + 9.5, cy - 6)])
        c |= Canvas.poly([(cx - 14, cy + 14), (cx - 7, cy + 8), (cx + 9, cy + 8), (cx + 16, cy + 14)])
        cv.px[c] = NAMES['B']
        for wx, wy in ((cx - 7, cy - 1), (cx + 7, cy - 2), (cx, cy + 4)):
            if (t // 9 + wx) % 5:
                cv.plot(wx, wy, 'Y')
        cv.px[top_edge(c) & (XX > cx)] = NAMES['R']
    near = YY > 38 - 6 * np.abs(np.sin((XX - 5) / 23.0)) - 3 * np.sin(XX / 5.3)
    cv.px[near] = NAMES['B']
    cv.px[top_edge(near)] = NAMES['R']
    # pines: black spires with a red moon-rim on the right, a far rank and a near rank scrolling
    def pine(px, base, hgt, wdt, col='B', rim='R'):
        m = np.zeros((H, W), bool)
        for k in range(5):
            y0 = base - hgt * k / 5.0
            ww = wdt * (1 - k / 6.0)
            m |= Canvas.poly([(px - ww, y0), (px, y0 - hgt / 3.2), (px + ww, y0)])
        m |= Canvas.rect(px - 0.7, base - 2, px + 0.7, base + 6)
        cv.px[m] = NAMES[col]
        cv.px[m & ~np.roll(m, -1, 1) & (YY < base)] = NAMES[rim]
        return m
    for i, px in enumerate([6, 18, 32, 96, 112]):
        pine(px, 44, 18 + (i * 7) % 6, 5)
    sh = int(drift) % 160
    for i, px in enumerate([-10, 24, 58, 100, 134]):
        x = (px - sh) % 160 - 16
        sway = math.sin(t * 0.3 + i) * rustle
        pine(x + sway, 52, 34 + (i * 5) % 8, 8, 'B', 'Y' if i % 2 else 'R')
    # the road: pale, rutted, the moon on it
    road = YY >= FLOOR
    cv.ramp(road, np.clip(0.55 - (YY - FLOOR) / 30.0, 0, 1), 'BRRY')
    cv.px[road & (YY == FLOOR)] = NAMES['Y']
    for i in range(14):
        x = (i * 37 - sh * 1.3) % 140 - 6
        y = FLOOR + 3 + (i * 5) % 9
        cv.px[Canvas.capsule(x, y, x + 3 + i % 3, y, 0.5)] = NAMES['B']
    # bracken in the foreground
    fx_ = XX + sh * 1.6
    fern = (YY > 59 - 3 * np.abs(np.sin(fx_ / 3.1)) - 2 * np.sin(fx_ / 11.0)) & ((np.sin(fx_ / 7.3) + np.sin(fx_ / 2.9)) > -0.6)
    cv.px[fern] = NAMES['G']
    cv.apply(fern & (YY > 60), 'GB8')
    return cv


# ====================================================================== rooms: a lit wall, a floor
def room(t=0, lights=((14, 18), (112, 18)), base=0.1, stone=(6, 14), seed=9, floor_col='BRRY', tint=None):
    cv = Canvas('B')
    L = np.zeros((H, W))
    for (x, y) in lights:
        L = np.maximum(L, glow(x, y, 46) ** 1.4)
    flick = 0.04 * math.sin(t * 1.7) + 0.03 * math.sin(t * 4.3)
    L = np.clip(L + base + flick, 0, 1)
    wall = YY < FLOOR
    mortar, tone = stones(*stone, seed=seed)
    cv.ramp(wall, np.clip(L * 0.95 + tone * (0.04 + 0.14 * (L < 0.4)), 0, 1), tint or 'BBRRRY')
    cv.px[wall & mortar] = NAMES['B']
    cv.px[wall & np.roll(mortar, 1, 0) & ~mortar & (L > 0.62)] = NAMES['Y']
    floor = YY >= FLOOR
    cv.ramp(floor, np.clip(L * 0.8 + (YY - FLOOR) / 30.0, 0, 1), floor_col)
    cv.px[floor & (YY == FLOOR)] = NAMES['Y']
    cv.px[floor & (YY == FLOOR + 1)] = NAMES['B']
    cv.px[floor & ((XX + (YY - FLOOR) * 2) % 16 == 0)] = NAMES['B']
    for (x, y) in lights:
        cv.px[Canvas.capsule(x, y + 1, x, y + 6, 0.9, 0.5)] = NAMES['B']
        flame(cv, x + 0.5, y, t * 0.7 + x, 1.1)
    return cv, L


def armoury(t=0):
    cv, L = room(t, lights=((64, 16),), base=0.12, stone=(5, 12), seed=4)
    # racks of spears and halberds, shields hung between, cobwebs in the corners
    for x in (8, 12, 16, 112, 116, 120):
        cv.px[Canvas.rect(x, 12, x + 1, FLOOR - 1)] = NAMES['R']
        cv.px[Canvas.poly([(x - 1, 12), (x + 0.5, 7), (x + 2, 12)])] = NAMES['Y']
    cv.px[Canvas.rect(5, 30, 21, 31) | Canvas.rect(109, 30, 125, 31)] = NAMES['B']
    for x, y in ((34, 22), (94, 22)):
        cast.shield(cv, x, y, 1.0)
    for (cx, cy, sx) in ((0, 0, 1), (127, 0, -1)):
        for k in range(4):
            cv.px[Canvas.capsule(cx, cy + k * 3, cx + sx * (12 - k * 3), cy, 0.3)] = NAMES['Y'] if k % 2 else NAMES['R']
    return cv


def passage(t=0, trap=0.0, ruby_glint=False):
    """A low passage; a trapdoor in the floor (trap 0..1 swings it down into a pit)."""
    cv, L = room(t, lights=((24, 18), (104, 18)), base=0.1, stone=(5, 10), seed=21)
    tx0, tx1 = 70, 90
    if trap > 0:
        pit = Canvas.rect(tx0, FLOOR, tx1, 64)
        cv.px[pit] = NAMES['B']
        cv.apply(pit & (YY > 58), 'BR4')
        # the door hangs down from its hinge, swinging
        a = trap * 80
        dx = math.cos(math.radians(a)) * (tx1 - tx0)
        dy = math.sin(math.radians(a)) * 10
        door = Canvas.poly([(tx0, FLOOR), (tx0 + dx, FLOOR + dy), (tx0 + dx, FLOOR + dy + 1.5), (tx0, FLOOR + 1.5)])
        cv.px[door] = NAMES['R']
        cv.px[edge(door) & door] = NAMES['Y']
        for k in range(5):
            sx = tx0 + 2 + k * 4
            cv.plot(sx, 60 + (k * 3 + t) % 4, 'R')            # spikes far down
            cv.plot(sx, 61 + (k * 3 + t) % 4, 'Y')
    else:
        cv.px[Canvas.rect(tx0, FLOOR, tx1, FLOOR + 1)] = NAMES['R']
        cv.px[Canvas.rect(tx0, FLOOR, tx0 + 1, FLOOR + 3) | Canvas.rect(tx1 - 1, FLOOR, tx1, FLOOR + 3)] = NAMES['B']
    return cv


def treasury(t=0, glint=True):
    cv, L = room(t, lights=((20, 14), (108, 14)), base=0.2, stone=(6, 16), seed=13)
    # gold heaped along the back wall and in drifts on the floor
    heap = YY > FLOOR - 6 * np.exp(-((XX - 18) / 14.0) ** 2) - 7 * np.exp(-((XX - 112) / 13.0) ** 2) - 2 * np.exp(-((XX - 64) / 30.0) ** 2)
    heap &= YY < 64
    gl = np.clip(1.0 - (YY - 38) / 30.0, 0, 1)
    cv.ramp(heap, gl, 'RRYY')
    cv.px[top_edge(heap)] = NAMES['Y']
    if glint:
        for i in range(10):
            gx, gy = (i * 41 + 7) % 128, FLOOR - 1 + (i * 3) % 10
            if heap[min(63, gy), gx] and (i + t // 2) % 4 == 0:
                cv.plot(gx, gy, 'Y'); cv.plot(gx - 1, gy, 'Y'); cv.plot(gx + 1, gy, 'Y'); cv.plot(gx, gy - 1, 'Y')
    # goblets and a crown
    for x, y in ((10, 41), (118, 40)):
        g = Canvas.poly([(x - 2, y - 3), (x + 2, y - 3), (x + 0.5, y), (x + 1.5, y + 2), (x - 1.5, y + 2), (x - 0.5, y)])
        cv.outline(g, 'B'); cv.px[g] = NAMES['Y']
    return cv


def chapel(t=0, light=1.0):
    """A ruined chapel: pillars, a tall window of pale green light, the shield on an altar."""
    cv, L = room(t, lights=(), base=0.05, stone=(7, 12), seed=31, tint='BBRR')
    # the window: a pointed lancet of cold light, rays down to the altar
    win = Canvas.poly([(56, 30), (56, 12), (58, 7), (64, 3), (70, 7), (72, 12), (72, 30)])
    cv.ramp(win, np.clip(1 - (YY - 3) / 30.0, 0, 1) * light, 'BGGY')
    cv.px[win & ((XX == 64) | (YY == 16))] = NAMES['B']
    ray = (YY > 30) & (YY < FLOOR + 6) & (np.abs(XX - 64) < 8 + (YY - 30) * 0.4)
    cv.apply(ray & ~(YY >= FLOOR), 'BG4' if light < 0.8 else 'BG4')
    for x in (20, 100):
        pil = Canvas.rect(x, 0, x + 9, FLOOR)
        cv.px[pil] = NAMES['B']
        cv.px[pil & (XX == x + 8)] = NAMES['R']
        cv.px[pil & ((YY % 8) == 0)] = NAMES['R']
    alt = Canvas.rect(54, FLOOR - 8, 74, FLOOR)
    cv.outline(alt, 'B'); cv.px[alt] = NAMES['R']
    cv.px[alt & (YY == FLOOR - 8)] = NAMES['Y']
    cv.apply(alt & (YY > FLOOR - 5), 'RB8')
    return cv


def garden(t=0, poison=0.0, glow_=1.0):
    """An underground garden: a shaft of light from a crack above, ferns and pale flowers,
    a fountain basin whose water glows (green; poison turns it to a sickly red-yellow)."""
    cv = Canvas('B')
    shaft = (np.abs(XX - 64 - (YY - 0) * 0.15) < 6 + YY * 0.22) & (YY < FLOOR)
    cv.ramp(ALL, np.clip(glow(64, 46, 60) * 0.8, 0, 1), 'BBGG')
    cv.apply(shaft, 'BY4' if glow_ > 0.3 else 'BG4')
    # cave walls, hanging roots
    rock = (XX < 14 + 6 * np.sin(YY / 5.0)) | (XX > 113 - 6 * np.sin(YY / 4.0 + 1)) | (YY < 3 + 3 * np.abs(np.sin(XX / 4.0)))
    cv.px[rock] = NAMES['B']
    cv.px[edge(rock) & ~rock] = NAMES['R']
    for x in (30, 36, 92, 98, 104):
        cv.px[Canvas.capsule(x, 2, x + math.sin(t * 0.2 + x) * 1.5, 12 + x % 7, 0.4)] = NAMES['G']
    # ground: moss
    gnd = YY >= FLOOR
    cv.ramp(gnd, np.clip(0.7 - (YY - FLOOR) / 20.0, 0, 1), 'BGG')
    cv.px[top_edge(gnd)] = NAMES['Y']
    # the fountain: a basin, a column, water falling in a green glow
    bx, by = 64, FLOOR
    basin = Canvas.ellipse(bx, by - 3, 15, 3.5) | Canvas.rect(bx - 15, by - 4, bx + 15, by)
    col = Canvas.rect(bx - 2, by - 18, bx + 2, by - 4) | Canvas.ellipse(bx, by - 18, 6, 2)
    wc = 'G' if poison < 0.5 else 'Y'
    water_glow = glow(bx, by - 10, 22) * glow_
    cv.apply(water_glow > 0.3, 'BG4' if poison < 0.5 else 'BR4')
    for k, side in enumerate((-1, 1)):
        for j in range(8):
            fy = by - 17 + j * 1.6
            fx = bx + side * (3 + j * 1.3 - 0.06 * j * j)
            if (j + t) % 3:
                cv.plot(fx, fy, wc)
    cv.outline(basin | col, 'B')
    cv.px[basin | col] = NAMES['R']
    cv.apply((basin | col) & (XX < bx - 4), 'RB8')
    cv.px[top_edge(basin | col)] = NAMES['Y']
    surf = Canvas.ellipse(bx, by - 4, 13, 1.6)
    cv.px[surf] = NAMES[wc]
    if poison > 0.5:
        cv.px[surf & (((XX + t) % 4) == 0)] = NAMES['R']
    # ferns and pale flowers
    for i, x in enumerate((20, 28, 40, 88, 98, 108)):
        for k in range(-2, 3):
            a = k * 0.45 + math.sin(t * 0.15 + i) * 0.1
            cv.px[Canvas.capsule(x, FLOOR, x + math.sin(a) * 6, FLOOR - math.cos(a) * 9, 0.6, 0.3)] = NAMES['G']
        cv.plot(x + 2, FLOOR - 4, 'Y')
    return cv


def cell(t=0, barrier=1.0, flicker=0.0):
    """The princess's prison: a round chamber, moonlight from a high slit, the enchanted barrier,
    a lattice of green light (barrier 0..1 fades it; flicker makes it stutter)."""
    cv, L = room(t, lights=((16, 20),), base=0.12, stone=(5, 11), seed=17)
    slit = Canvas.rect(88, 6, 92, 20)
    cv.px[slit] = NAMES['Y']
    beam = (np.abs((XX - 90) - (YY - 20) * 0.5) < 2 + (YY - 20) * 0.12) & (YY > 20) & (YY < FLOOR)
    cv.apply(beam, 'BY4')
    cv.px[Canvas.rect(70, 34, 116, 36) | Canvas.rect(70, 36, 72, FLOOR)] = NAMES['B']     # a cot
    return cv


def barrier(cv, x0, x1, t=0, level=1.0, flicker=0.0):
    """The enchanted barrier over x0..x1: shimmering green bars and runes."""
    if level <= 0:
        return
    on = not (flicker and (t % 3 == 0 or (t * 7) % 5 == 0))
    lvl = level * (0.45 if not on else 1.0)
    reg = (XX >= x0) & (XX < x1) & (YY < FLOOR)
    bars = reg & (((XX - x0 + (YY + t) // 3) % 5) == 0)
    cv.px[reg & ~bars & quad_mask(np.full((H, W), 2 if lvl > 0.6 else 1)) & (((XX + YY + t) % 2) == 0)] = NAMES['G']
    if lvl > 0.3:
        cv.px[bars & (((YY + t) % 4) < 3)] = NAMES['G']
        cv.px[bars & (((YY + t * 2) % 9) == 0)] = NAMES['Y']
    cv.px[reg & ((XX == x0) | (XX == x1 - 1))] = NAMES['G' if on else 'B']


def lair_door(t=0, glow_=0.6):
    """The vault's door: a vast black arch, red heat breathing from within, two plinths."""
    cv, L = room(t, lights=((10, 14), (118, 14)), base=0.08, stone=(6, 13), seed=41)
    ax, aw = 64, 26
    arch = Canvas.poly([(ax - aw, FLOOR), (ax - aw, 22), (ax - aw + 6, 10), (ax - 12, 4), (ax, 1), (ax + 12, 4), (ax + aw - 6, 10),
                        (ax + aw, 22), (ax + aw, FLOOR)])
    ring = Canvas.poly([(ax - aw - 4, FLOOR), (ax - aw - 4, 21), (ax - aw + 3, 7), (ax - 13, 0), (ax + 13, 0), (ax + aw - 3, 7),
                        (ax + aw + 4, 21), (ax + aw + 4, FLOOR)]) & ~arch
    cv.ramp(ring, np.clip(L * 1.1 + 0.15, 0, 1), 'BRRY')
    cv.px[ring & ((XX % 6) == 0) & (YY > 20)] = NAMES['B']
    cv.px[edge(ring | arch) & ~arch] = NAMES['B']
    cv.px[arch] = NAMES['B']
    pulse = glow_ * (0.8 + 0.2 * math.sin(t * 0.25))
    cv.ramp(arch, np.clip(glow(ax, FLOOR + 6, 40) * pulse, 0, 1), 'BBRRY')
    # bones scattered at the threshold
    for x, y in ((50, FLOOR + 2), (78, FLOOR + 3), (60, FLOOR + 5)):
        cv.px[Canvas.capsule(x, y, x + 4, y - 1, 0.5) | Canvas.ellipse(x, y, 1, 1) | Canvas.ellipse(x + 4, y - 1, 1, 1)] = NAMES['Y']
    for x in (18, 110):
        pl = Canvas.rect(x - 9, FLOOR - 8, x + 9, FLOOR)
        cv.outline(pl, 'B'); cv.px[pl] = NAMES['R']; cv.px[pl & (YY == FLOOR - 8)] = NAMES['Y']
        cv.apply(pl & (YY > FLOOR - 5), 'RB8')
    return cv
