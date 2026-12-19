"""Shots that leave the side-on stage: head-on charges, close-ups, inserts, a view straight down a pit."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', 'mockup'), os.path.join(HERE, '..', '..', 'mockup')) if os.path.isdir(p)))
from core import Canvas, W, H, ASPECT, XX, YY, NAMES, quad_mask
from scenes import dist, glow, edge, top_edge, stones, flame, ALL
import paint, cast, sets
from paint import almond


# ====================================================================== the wolf, head-on, filling the frame
def wolf_front(t=0, k=0.0, jaw=0.5, bg=None):
    """The wolf charging straight at the camera; k 0..1 its size (1 fills the frame).  Night forest behind."""
    cv = bg if bg is not None else sets.forest(t, castle=False)
    s = 0.25 + k * 1.9
    cx, cy = 64 + math.sin(t * 1.3) * 2 * (1 - k), 30 + math.sin(t * 2.6) * 1.5 * s
    def P(u, v):
        return cx + u * s, cy + v * s * ASPECT
    # body behind the head: shoulders and forelegs pumping
    for side in (-1, 1):
        ph = t * 1.4 + (0 if side < 0 else math.pi)
        lift = max(0, math.sin(ph)) * 6
        leg = Canvas.capsule(*P(side * 9, 8), *P(side * 10, 22 - lift), 3.4 * s, 2.4 * s)
        cv.outline(leg, 'R'); cv.px[leg] = NAMES['B']
        cv.px[edge(leg) & leg & (XX * side > cx * side)] = NAMES['R']
    chest = Canvas.ellipse(*P(0, 8), 13 * s, 10 * s * ASPECT)
    mane = Canvas.poly([P(-16, 0), P(-12, -8), P(-6, -4), P(0, -10), P(6, -4), P(12, -8), P(16, 0), P(12, 14), P(-12, 14)])
    head = Canvas.ellipse(*P(0, -2), 10 * s, 9 * s * ASPECT)
    ears = Canvas.poly([P(-9, -6), P(-12, -19), P(-3, -9)]) | Canvas.poly([P(9, -6), P(12, -19), P(3, -9)])
    muzzle = Canvas.ellipse(*P(0, 4), 5.5 * s, 5 * s * ASPECT)
    sil = chest | mane | head | ears | muzzle
    cv.outline(sil, 'R')
    cv.px[chest | mane] = NAMES['R']
    cv.apply(mane & ~np.roll(mane, 2, 0), 'RY4')
    cv.px[head | ears] = NAMES['B']
    cv.px[ears & ~edge(ears) & (np.abs(XX - cx) > 7 * s)] = NAMES['R']
    cv.px[muzzle] = NAMES['B']
    cv.px[edge(head) & ~np.roll(head, 1, 0)] = NAMES['Y']
    # eyes: yellow slits, slanting in
    for side in (-1, 1):
        e = almond(*P(side * 4.5, -4), 2.6 * s, 1.0 * s, 0.8 * s) & ~(np.abs(XX + 0.5 - P(side * 4.5, 0)[0]) < 0.5 * s)
        cv.px[e] = NAMES['Y']
        cv.px[Canvas.capsule(*P(side * 2, -6.5), *P(side * 7.5, -5), 0.5 * s)] = NAMES['R']
    # the open mouth: red maw, yellow fangs
    mo = Canvas.ellipse(*P(0, 6 + jaw * 1.5), 4 * s, (1 + jaw * 3.5) * s * ASPECT)
    cv.px[mo] = NAMES['R']
    cv.apply(mo & (YY > P(0, 6 + jaw * 2.5)[1]), 'RB8')
    for side in (-1, 1):
        for f in (1.5, 3.2):
            fx, fy = P(side * f, 6 + jaw * 1.5 - (1 + jaw * 3.5) * 0.8)
            cv.px[Canvas.poly([(fx - 0.7 * s, fy), (fx + 0.7 * s, fy), (fx, fy + 2.2 * s * ASPECT)])] = NAMES['Y']
    cv.px[Canvas.ellipse(*P(0, 1.5), 1.8 * s, 1.0 * s * ASPECT)] = NAMES['B']           # nose
    cv.plot(*P(-0.6, 1.0), 'Y')
    return cv


# ====================================================================== the princess, close
def princess_cu(t=0, speak=0.0, look=0.0, glow_=0.0, tear=0, mouth=None, shape='a', blink=0.0, brow=0.0,
                down=0.0, breathe=None, sway=None, hand=0.0, dx=0, dy=0):
    """Her face, three-quarter to the left, lit green by the barrier's light from the left.
    mouth 0..1 (or speak, the old way), shape 'a' 'o' 'e' 'm'; blink 0..1; brow -1 sad .. 1 raised;
    look -2..2 sideways, down 0..1 a downcast glance; breathe/sway default to slow cycles of t;
    hand 0..1 raises her hand into frame holding a spark; dx, dy move the whole bust."""
    if mouth is None:
        mouth = speak if speak > 0.3 else 0.0
    if breathe is None:
        breathe = math.sin(t * 0.16)
    if sway is None:
        sway = math.sin(t * 0.11) + 0.4 * math.sin(t * 0.27)
    bg = Canvas('B')
    bg.ramp(ALL, np.clip(glow(-10, 30, 90) * (0.62 + 0.08 * math.sin(t * 0.5)), 0, 1), 'BBG')
    for k in range(5):                                       # motes of the barrier's light drifting past
        x = (k * 37 + t * (0.6 + 0.15 * k)) % 140 - 6
        y = 8 + (k * 19 + t * 0.2 * (k % 3)) % 50
        bg.plot(x, y, 'G' if k % 2 else 'Y')
    cv = Canvas('B')
    hx, hy = 70, 34
    by = 1 if breathe > 0.35 else 0                          # the shoulders rise with her breath
    hair_back = Canvas.ellipse(hx + 4, hy - 4, 24, 26 * ASPECT) | Canvas.poly([(78, 30), (100, 40), (96, 64), (70, 64)])
    neck = Canvas.poly([(60, 64), (62, 48), (76, 48), (80, 64)])
    gown = Canvas.poly([(36, 64), (50, 54 - by), (90, 54 - by), (104, 64)])
    mantle = Canvas.poly([(20, 64), (40, 52 - by), (52, 56 - by), (44, 64)]) | Canvas.poly([(94, 64), (90, 54 - by), (110, 56 - by), (124, 64)])
    face = Canvas.ellipse(hx - 2, hy - 2, 17, 19 * ASPECT) | Canvas.poly([(54, 30), (60, 46), (68, 50), (76, 46), (82, 34)])
    nose = Canvas.poly([(53, 28), (49, 36), (53, 37)])
    fringe = (Canvas.ellipse(hx + 2, hy - 15, 20, 9) & (YY < hy - 10)) | Canvas.poly([(78, 14), (90, 26), (88, 46), (82, 36)])
    braid = np.zeros((H, W), bool)
    for k in range(6):
        braid |= Canvas.ellipse(86 - k * 1.5 + sway * 0.25 * k, 40 + k * 4, 3.2, 2.6)
    strands = np.zeros((H, W), bool)                         # loose strands by her cheek, stirring
    for k, (x0, y0, ln) in enumerate(((80, 22, 18), (84, 24, 14), (76, 20, 10))):
        pts = [(x0 + math.sin(j * 0.5 + k) * 1.2 + sway * j / 6.0 * (1.2 - 0.3 * k), y0 + j * ln / 6.0) for j in range(7)]
        for (ax, ay), (bx, by_) in zip(pts, pts[1:]):
            strands |= Canvas.capsule(ax, ay, bx, by_, 0.45)
    sil = hair_back | neck | gown | mantle | face | nose | fringe | braid
    cv.outline(sil, 'B')
    cv.px[hair_back | fringe] = NAMES['B']
    hm = hair_back | fringe
    cv.px[edge(hm) & hm & (~np.roll(hm, 1, 1) | ~np.roll(hm, 1, 0))] = NAMES['G']
    cv.px[hm & (((XX * 2 + YY) % 7) == 0) & (YY < 30)] = NAMES['R']
    cv.px[mantle] = NAMES['R']
    cv.px[gown] = NAMES['Y']
    cv.px[gown & (np.abs(XX - 70) < 1)] = NAMES['R']
    cv.px[face | nose | neck] = NAMES['Y']
    cv.apply((face | neck) & (XX > 74 - 0.2 * (YY - 30)), 'YR8')
    cv.px[braid] = NAMES['B']
    cv.px[braid & (((XX + YY) % 3) == 0)] = NAMES['R']
    cv.px[strands & ~face] = NAMES['B']
    cv.px[strands & face] = NAMES['R']
    circ = Canvas.capsule(52, 18, 84, 16, 0.6)
    cv.px[circ & ~fringe | circ & (XX < 60)] = NAMES['Y']
    gem = Canvas.ellipse(58, 18, 1.8, 1.6)
    cv.px[gem] = NAMES['G']
    if (t // 5) % 9 == 0:
        cv.plot(57, 17, 'Y')                                  # the gem catches the light
    # eye: lids close for a blink, lower for a downcast glance; the iris follows the look
    ex, ey = 59, 29
    lx, ly_ = look, 1.4 * down
    up = 4.0 * (1 - blink) * (1 - 0.45 * down)
    dn = 3.0 * (1 - blink)
    if up + dn < 1.2:
        cv.px[Canvas.capsule(ex - 7, ey + 1, ex + 7, ey + 0.5, 0.55)] = NAMES['B']        # shut: a lash line
        cv.px[Canvas.capsule(ex - 8, ey + 1.5, ex - 6, ey + 2.5, 0.5)] = NAMES['B']
    else:
        em = almond(ex + lx * 0.4, ey + (1 - up / 4.0) * 1.5, 7.5, up, dn)
        cv.px[em | np.roll(em, -1, 0)] = NAMES['B']
        cv.px[em] = NAMES['Y']
        ix, iy = ex - 1 + lx, ey + ly_
        cv.px[em & (dist(ix, iy) < 3.2)] = NAMES['G']
        cv.px[em & (dist(ix, iy) < 1.4)] = NAMES['B']
        if up > 2.5:
            cv.plot(ix - 1, iy - 1, 'Y')
    # brow: raised in surprise, drawn up at the inner end in sorrow
    b_in, b_out = 23 - 2.0 * max(brow, 0) - 1.6 * max(-brow, 0), 22 - 2.0 * max(brow, 0) + 0.8 * max(-brow, 0)
    cv.px[Canvas.capsule(53, b_in, 64, b_out, 0.5)] = NAMES['B']
    # mouth shapes (on the face, inside the profile)
    lyy, lmx = 41, 60.5
    if mouth < 0.15 or shape == 'm':
        cv.px[Canvas.capsule(lmx - 3.5, lyy, lmx + 3, lyy - 0.5 - 0.6 * (brow > 0.5), 0.7) & face] = NAMES['R']
    else:
        rx, ry = dict(a=(3.0, 0.8 + 2.0 * mouth), o=(1.8, 1.2 + 1.6 * mouth), e=(3.8, 0.6 + 1.0 * mouth))[shape]
        m = Canvas.ellipse(lmx, lyy, rx, ry) & face
        lip = edge(m) & face & ~m
        cv.px[lip] = NAMES['R']
        cv.px[m] = NAMES['B']
        cv.px[m & (YY > lyy + ry * 0.35)] = NAMES['R']                                   # tongue
        if shape != 'o' and mouth > 0.4:
            cv.px[m & (YY < lyy - ry * 0.45)] = NAMES['Y']                                # teeth
    if tear:
        k = tear % 10
        cv.plot(55, 33 + k, 'G')
        if k > 2:
            cv.plot(55, 32 + k, 'G')
    # her hand rises into frame, the last spark of the Sunstone's magic in it
    if hand > 0:
        hy2 = 70 - 24 * hand                                     # the palm's centre
        sleeve = Canvas.poly([(22, 70), (24, hy2 + 8), (36, hy2 + 7), (40, 70)])
        palm = Canvas.ellipse(30, hy2, 4.5, 4.5)
        fingers = np.zeros((H, W), bool)
        for k in range(4):
            fingers |= Canvas.capsule(27 + k * 2.2, hy2 - 2, 24.5 + k * 3.0, hy2 - 8 + abs(k - 1.5) * 1.2, 0.8)
        fingers |= Canvas.capsule(34, hy2 + 1, 37, hy2 - 3, 0.8)                         # thumb
        hd = palm | fingers
        sil = sil | hd | sleeve
        cv.outline(hd | sleeve, 'B')
        cv.px[sleeve] = NAMES['R']
        cv.px[sleeve & (YY < hy2 + 10)] = NAMES['Y']                                      # the gold cuff
        cv.px[hd] = NAMES['Y']
        cv.apply(hd & (XX > 33), 'YR8')
        cv.px[edge(fingers) & fingers & (XX < 32)] = NAMES['B']
        glow_ = max(glow_, hand)
    if glow_ > 0:
        gx, gy = (29, 70 - 24 * hand - 13) if hand > 0 else (30, 50)
        r = 1.5 + 2.5 * glow_ + 0.7 * math.sin(t * 0.9)
        cv.px[Canvas.ellipse(gx, gy, r + 3, (r + 3) * 0.8) & quad_mask(np.full((H, W), 2))] = NAMES['G']
        cv.px[Canvas.ellipse(gx, gy, r, r * 0.8)] = NAMES['Y']
        for k in range(int(14 * glow_)):
            a = k * 0.9 + t * 0.15
            cv.plot(gx + math.cos(a) * (r + 2 + k), gy + math.sin(a) * (r * 0.6 + 1 + k * 0.5), 'G' if k % 2 else 'Y')
        sil = sil | Canvas.ellipse(gx, gy, r + 16, r + 10)
    # composite the bust (moved by dx, dy) over the background
    keep = cast.shift(sil | edge(sil) | strands, dy, dx)
    fig = np.roll(np.roll(cv.px, int(dy), 0), int(dx), 1)
    bg.px[keep] = fig[keep]
    return bg


STAND_P = dict(lean=-4, head=-8, hip_f=12, kn_f=-4, hip_b=-12, kn_b=-4, sh_f=20, el_f=60, sh_b=-20, el_b=40, cape=35,
               sword=None, mouth='shut', brow='brave')


def princess_ots(t=0, mouth=0.0, shape='a', blink=0.0, look=0.0, nod=0.0, glow_=0.0):
    """Over the hero's shoulder: his dark head and cape fill the left of the frame; through the barrier's
    shimmer she stands waist-up, speaking to him."""
    cv = sets.cell(t)
    PX, PY = 86, 34
    pose = dict(STAND_P, sh_f=60 + 20 * math.sin(t * 0.3), el_f=-50, sh_b=-20, el_b=-60,
                mouth='open' if mouth > 0.3 else 'shut')
    cast.princess(cv, PX, PY, pose, 1.9, -1, rim=('Y', 't'), glow=glow_)
    sets.barrier(cv, 60, 114, t, 0.45, 0.0)
    # the hero from behind: hair, ear, shoulder and cape, dark against the light, rim-lit green
    hdy = 2 * nod
    head = Canvas.ellipse(20, 34 + hdy, 12, 14 * ASPECT)
    tufts = [(4, 30), (6, 18), (12, 22), (16, 10), (22, 18), (28, 12), (30, 22), (36, 20), (34, 30)]
    hair = Canvas.poly([(x, y + hdy) for x, y in tufts] + [(36, 36 + hdy), (30, 34 + hdy), (8, 40 + hdy)])
    hair |= Canvas.poly([(6, 34 + hdy), (12, 48 + hdy), (2, 50 + hdy)])
    ear = Canvas.ellipse(33, 38 + hdy, 1.8, 3)
    body = Canvas.poly([(-4, 64), (0, 50), (14, 47), (30, 48), (44, 56), (50, 64)])
    sil = head | hair | body | ear
    cv.outline(sil, 'B')
    cv.px[body] = NAMES['R']
    cv.apply(body & (XX < 26), 'RB8')
    cv.px[Canvas.poly([(26, 49), (38, 53), (36, 64), (26, 64)])] = NAMES['G']      # tunic at the collar
    cv.px[head | ear] = NAMES['R']
    cv.apply(head & (XX > 26), 'RY8')
    cv.px[hair] = NAMES['R']
    cv.px[hair & (((XX * 3 + YY) % 5) == 0)] = NAMES['B']
    rim = edge(sil) & sil & (XX > 20) & ~cast.shift(sil, 0, -2)
    cv.px[rim] = NAMES['G']
    cv.px[edge(ear) & ear] = NAMES['Y']
    return cv


# ====================================================================== the goblin, close
def goblin_cu(t=0, grin=1.0, ruby=1.0, wink=0):
    """Leering into the camera, holding the ruby up beside its face."""
    cv = Canvas('B')
    cv.ramp(ALL, np.clip(glow(100, 20, 80) * 0.7, 0, 1), 'BBRR')
    cx, cy = 56, 34
    head = Canvas.ellipse(cx, cy, 24, 22 * ASPECT)
    ears = Canvas.poly([(36, 26), (2, 8), (12, 24), (34, 36)]) | Canvas.poly([(76, 26), (110, 6), (102, 24), (78, 36)])
    nose = Canvas.poly([(52, 30), (66, 46), (60, 50), (50, 46)])
    hood = Canvas.ellipse(cx, cy - 10, 26, 14) & (YY < cy - 8)
    sil = head | ears | nose | hood
    cv.outline(sil, 'B')
    cv.px[ears | head | nose] = NAMES['G']
    cv.apply(head & (XX < cx - 10), 'GB8')
    cv.px[edge(ears) & ears] = NAMES['B']
    cv.apply(ears & (np.abs(YY - 22) < 4), 'GR8')
    cv.px[hood] = NAMES['R']
    cv.px[edge(nose) & nose & (XX > 58)] = NAMES['Y']
    # eyes: one wide, one squinting (or winking)
    for ex, sq in ((44, 0), (70, 1)):
        if sq and wink:
            cv.px[Canvas.capsule(ex - 5, 32, ex + 5, 31, 0.6)] = NAMES['B']
            continue
        e = Canvas.ellipse(ex, 31, 5, 3.4 - sq * 1.2)
        cv.outline(e, 'B'); cv.px[e] = NAMES['Y']
        cv.px[Canvas.ellipse(ex + 1, 31, 1.6, 1.6)] = NAMES['B']
    # the grin: a wide crescent full of crooked teeth
    gm = Canvas.ellipse(cx + 2, 48, 18, 2 + grin * 4) & (YY > 48 - grin * 1.5)
    cv.px[gm] = NAMES['B']
    for x in range(int(cx - 14), int(cx + 18), 4):
        cv.px[Canvas.poly([(x, 48), (x + 2.6, 48), (x + 1.2 + (x % 3) * 0.3, 48 + 2 + grin * 2)]) & gm] = NAMES['Y']
    if ruby:
        rx, ry = 104, 44
        cv.px[Canvas.capsule(92, 64, 100, 50, 4)] = NAMES['G']                                  # its hand
        cv.outline(Canvas.capsule(92, 64, 100, 50, 4), 'B')
        gem = Canvas.poly([(rx - 7, ry - 2), (rx, ry - 14), (rx + 7, ry - 2), (rx, ry + 6)])
        cv.apply(Canvas.ellipse(rx, ry - 4, 15 + 3 * math.sin(t * 0.4), 15 * ASPECT) & ~gem, 'BR4')
        cv.outline(gem, 'B')
        cv.px[gem] = NAMES['R']
        cv.px[gem & (XX < rx) & (YY < ry - 2)] = NAMES['Y'] if (t // 4) % 2 else NAMES['R']
        cv.px[Canvas.capsule(rx - 4, ry - 3, rx, ry - 11, 0.6)] = NAMES['Y']
    return cv


# ====================================================================== the enchanted sword on its rack, close
def sword_insert(t=0, glow_=1.0, hand=0.0):
    """The blade on its pegs on the armoury wall, green fire licking it; a hand reaching in from below."""
    cv = Canvas('B')
    mortar, tone = stones(10, 26, seed=4)
    L = np.clip(glow(64, 30, 60) * (0.5 + 0.5 * glow_), 0, 1)
    cv.ramp(ALL, np.clip(L * 0.9 + tone * 0.06, 0, 1), 'BBRR')
    cv.px[mortar] = NAMES['B']
    y = 28
    blade = Canvas.poly([(14, y - 2), (100, y - 2.5), (112, y), (100, y + 2.5), (14, y + 2)])
    guard = Canvas.rect(8, y - 9, 13, y + 9)
    grip = Canvas.rect(-2, y - 2, 8, y + 2)
    pommel = Canvas.ellipse(-2, y, 3, 3)
    for px in (30, 86):
        cv.px[Canvas.rect(px - 1, y + 3, px + 2, y + 9)] = NAMES['B']
    sil = blade | guard | grip | pommel
    if glow_ > 0:
        flame_ = np.zeros((H, W), bool)
        for x in range(14, 110, 3):
            h = 3 + 3 * abs(math.sin(x * 0.7 + t * 0.9)) * glow_
            flame_ |= Canvas.poly([(x - 2, y - 2), (x + 2, y - 2), (x + 0.5 + math.sin(t + x) * 1.5, y - 2 - h * ASPECT)])
        cv.px[flame_ & ~sil] = NAMES['G']
        cv.apply(Canvas.ellipse(60, y, 64, 14) & ~sil & ~flame_, 'BG4')
    cv.outline(sil, 'B')
    cv.px[blade] = NAMES['Y']
    cv.px[blade & (YY == y)] = NAMES['G'] if glow_ > 0.5 else NAMES['R']
    cv.px[guard] = NAMES['R']; cv.px[edge(guard) & guard & ~np.roll(guard, 1, 0)] = NAMES['Y']
    cv.px[grip] = NAMES['R']; cv.px[grip & (XX % 2 == 0)] = NAMES['B']
    cv.px[pommel] = NAMES['G']
    if hand > 0:
        hy = 64 - hand * 30
        arm = Canvas.capsule(4, 70, 4, hy + 6, 7, 6)
        fist = Canvas.ellipse(4, hy, 7, 6)
        cv.outline(arm | fist, 'B')
        cv.px[arm] = NAMES['G']; cv.px[fist] = NAMES['Y']
        cv.px[fist & (YY > hy) & ((XX % 3) == 0)] = NAMES['R']
    return cv


# ====================================================================== straight down the pit
def pit_down(t=0, k=0.0, goblin_peek=True):
    """Looking straight down the shaft: walls rushing in to a vanishing point of spikes, the hero
    tumbling away (k 0..1: 0 near the camera, 1 a speck), the goblin leering over the lip."""
    cv = Canvas('B')
    cx, cy = 64, 34
    # concentric courses of stone: the shaft in perspective, scrolling as he falls
    u = (XX + 0.5 - cx) / 64.0
    v = (YY + 0.5 - cy) / (32.0 * 1.0)
    r = np.maximum(np.abs(u), np.abs(v)) + 1e-3
    depth = 1.0 / r
    ring = ((depth * 3 + t * 0.6) % 1.0)
    shade = np.clip(1.2 - depth * 0.18, 0, 1)
    cv.ramp(ALL, shade * 0.9, 'BBRRY')
    cv.px[(ring < 0.12) & (depth < 7)] = NAMES['B']
    diag = (np.abs(np.abs(u) - np.abs(v)) < 0.012 * r * 3)
    cv.px[diag] = NAMES['B']
    # the spikes far below: a little ring of yellow points
    for a in range(0, 360, 30):
        sx, sy = cx + math.cos(math.radians(a)) * 5, cy + math.sin(math.radians(a)) * 3
        cv.plot(sx, sy, 'Y'); cv.plot(cx + math.cos(math.radians(a)) * 3, cy + math.sin(math.radians(a)) * 2, 'R')
    cv.px[(r < 0.045)] = NAMES['B']
    # the hero, seen from above, spread-eagled and spinning, shrinking
    s = 2.4 * (1 - k) ** 1.6 + 0.15
    ang = t * 0.5
    hx, hy = cx + (1 - k) * 10 * math.sin(t * 0.2), cy + (1 - k) * 6
    def P(a, l):
        return hx + math.cos(ang + a) * l * s, hy + math.sin(ang + a) * l * s * ASPECT
    body = Canvas.capsule(*P(0, 0), *P(math.pi, 8), 3 * s, 2.5 * s)
    limbs = np.zeros((H, W), bool)
    for a in (0.6, -0.6, 2.6, -2.6):
        limbs |= Canvas.capsule(*P(math.pi if abs(a) > 2 else 0, 8 if abs(a) > 2 else 0), *P(a, 9 + (abs(a) > 2) * 6), 1.3 * s, 1.0 * s)
    cape = Canvas.poly([P(0.4, 2), P(-0.4, 2), P(math.pi - 0.5, 13), P(math.pi + 0.5, 13)])
    headm = Canvas.ellipse(*P(0, -3), 3.2 * s, 3.2 * s * ASPECT)
    sil = body | limbs | cape | headm
    if s > 0.25:
        cv.outline(sil, 'B')
    cv.px[cape] = NAMES['R']; cv.px[limbs] = NAMES['Y']; cv.px[body] = NAMES['G']; cv.px[headm] = NAMES['R']
    # the lip of the trapdoor, close, and the goblin's head over it
    lip = (YY < 5) | (YY > 60) | (XX < 6) | (XX > 121)
    cv.px[lip] = NAMES['R']
    cv.px[edge(lip) & lip] = NAMES['Y']
    if goblin_peek:
        g = Canvas.ellipse(100, 2, 12, 9) | Canvas.poly([(88, 0), (72, -4), (86, 6)]) | Canvas.poly([(112, 0), (126, -4), (114, 6)])
        cv.outline(g, 'B'); cv.px[g] = NAMES['G']
        cv.px[Canvas.ellipse(100, 0, 12, 4) & g & (YY < 1)] = NAMES['R']
        for ex in (95, 105):
            cv.px[Canvas.ellipse(ex, 4, 2.2, 1.6)] = NAMES['Y']; cv.plot(ex, 5, 'B')
        cv.px[Canvas.capsule(94, 9, 106, 9, 0.6)] = NAMES['B']
    return cv


# ====================================================================== stone eyes kindle
def gargoyle_eyes(t=0, wake=0.0, crack=0.0):
    """Extreme close-up of a gargoyle's brow: grey-red stone, then two eyes kindling yellow."""
    cv = Canvas('R')
    rng = np.random.default_rng(5)
    n = np.sin(XX * 0.31 + np.sin(YY * 0.4) * 2) + np.sin(YY * 0.53 + XX * 0.07)
    cv.ramp(ALL, np.clip(0.5 + n * 0.18 - np.abs(YY - 32) / 80.0, 0, 1), 'BRR')
    brow = Canvas.poly([(0, 14), (40, 22), (64, 30), (88, 22), (128, 14), (128, 0), (0, 0)])
    cv.apply(brow, 'RB8')
    cv.px[edge(brow) & ~brow] = NAMES['Y']
    snout = Canvas.poly([(50, 64), (56, 44), (64, 40), (72, 44), (78, 64)])
    cv.outline(snout, 'B'); cv.px[snout] = NAMES['R']; cv.apply(snout & (XX < 62), 'RB8')
    for ex in (34, 94):
        sock = almond(ex, 30, 16, 5, 6)
        cv.px[sock] = NAMES['B']
        if wake > 0:
            e = almond(ex, 30, 13 * min(1, wake * 1.5), 3.5 * wake, 4 * wake)
            cv.px[e] = NAMES['R' if wake < 0.5 else 'Y']
            cv.px[e & (np.abs(XX + 0.5 - ex) < 1.2)] = NAMES['B'] if wake > 0.5 else NAMES['R']
            if wake > 0.6:
                cv.apply(Canvas.ellipse(ex, 30, 22, 10) & ~sock, 'RY4')
    if crack > 0:
        for k in range(int(crack * 14)):
            x0, y0 = rng.uniform(0, 128), rng.uniform(0, 64)
            pts = [(x0, y0)]
            for j in range(4):
                pts.append((pts[-1][0] + rng.uniform(-6, 6), pts[-1][1] + rng.uniform(2, 6)))
            for a, b in zip(pts, pts[1:]):
                cv.px[Canvas.capsule(*a, *b, 0.5)] = NAMES['B']
            if k % 3 == 0:
                cv.plot(x0 + (t % 5), y0 + (t % 7) * 2, 'Y')
    return cv


# ====================================================================== the guardian's hand breaks the earth
def bone_hand(t=0, k=0.0):
    """Close on the ground before the gate: a skeletal hand claws up out of the flagstones."""
    cv = Canvas('B')
    cv.ramp(ALL, np.clip(glow(110, -5, 90) * 0.9, 0, 1), 'BBRRY')
    gnd = YY > 40
    mortar, tone = stones(8, 30, seed=7, oy=2)
    cv.ramp(gnd, np.clip(0.55 + tone * 0.1 - (YY - 40) / 50.0, 0, 1), 'BRRY')
    cv.px[gnd & mortar] = NAMES['B']
    cv.px[top_edge(gnd)] = NAMES['Y']
    # cracks spread, earth heaves
    if k > 0:
        for a in range(-60, 61, 30):
            l = 8 + 22 * min(1, k * 2)
            cv.px[Canvas.capsule(64, 44, 64 + math.sin(math.radians(a)) * l, 44 + abs(math.cos(math.radians(a))) * l * 0.4, 0.6) & gnd] = NAMES['B']
        for j in range(int(10 * k)):
            cv.plot(54 + (j * 7) % 20, 40 - (j * 5 + t) % (4 + int(k * 8)), 'R')
    if k > 0.25:
        rise = min(1, (k - 0.25) / 0.6)
        base_y = 44
        wy = base_y - rise * 26
        wrist = Canvas.capsule(64, base_y + 2, 64 + math.sin(t * 0.4) * 2, wy + 6, 2.4, 1.8)
        palm = Canvas.ellipse(64, wy + 3, 6.5, 4.5)
        fingers = np.zeros((H, W), bool)
        curl = 0.5 + 0.5 * math.sin(t * 0.6)
        for i, a in enumerate((-50, -22, 0, 22, 50)):
            r = math.radians(a)
            x1, y1 = 64 + math.sin(r) * 9, wy + 2 - math.cos(r) * 10 * ASPECT
            x2, y2 = x1 + math.sin(r + curl) * 7, y1 - math.cos(r + curl) * 7 * ASPECT
            fingers |= Canvas.capsule(64 + math.sin(r) * 4, wy + 2, x1, y1, 1.3) | Canvas.capsule(x1, y1, x2, y2, 1.1, 0.6)
            fingers |= Canvas.ellipse(x1, y1, 1.8, 1.6)
        hand = (wrist | palm | fingers) & (YY < base_y + 1)
        cv.outline(hand, 'B')
        cv.px[hand] = NAMES['Y']
        cv.px[edge(hand) & hand & (XX < 62)] = NAMES['R']
    return cv
