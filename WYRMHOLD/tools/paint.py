"""New painters for the adventure: close-ups, the gate, the crusher hall, the Sunstone, the dawn.
Same house style as ../mockup (painted grounds, flat cels with blue ink, tall pixels)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', 'mockup'), os.path.join(HERE, '..', '..', 'mockup')) if os.path.isdir(p)))
from core import Canvas, W, H, ASPECT, XX, YY, NAMES, text, quad_mask
from hero import Hero
import scenes
from scenes import dist, glow, edge, top_edge, stones, flame, ALL


def fade(cv, lvl, colour='B'):
    if lvl > 0:
        cv.px[quad_mask(np.full((H, W), min(16, lvl * 16)))] = NAMES[colour]
    return cv


def almond(cx, cy, rx, up, down):
    """an eye shape: upper lid `up` rows above the centre line, lower lid `down` below"""
    u = np.clip(1 - ((XX + 0.5 - cx) / rx) ** 2, 0, 1)
    return (YY + 0.5 > cy - up * u) & (YY + 0.5 < cy + down * u) & (np.abs(XX + 0.5 - cx) < rx)


# ====================================================================== the wyrm's eye, very close
def eye_ecu(t=0, open_=1.0, slit=3.0, look=0.0):
    cv = Canvas('G')
    # scaled hide: rows of overlapping scales, lit from the hoard below
    cv.ramp(ALL, np.clip(YY / 64.0, 0, 1) * 0.85, 'BBGG')
    row = YY // 5
    cx_ = (XX + (row % 2) * 4) // 8 * 8 + 4 - (row % 2) * 4
    d = np.sqrt((XX + 0.5 - cx_) ** 2 + ((YY + 0.5 - (row * 5 + 1)) / ASPECT) ** 2)
    rim_ = (d > 3.4) & (d < 4.6) & ((YY - row * 5) >= 1)
    lit = np.clip(YY / 64.0, 0, 1)
    cv.px[rim_] = NAMES['B']
    cv.px[~rim_ & (d < 1.6) & ((YY - row * 5) <= 2) & (YY > 34)] = NAMES['Y']
    # the brow: a heavy ridge in shadow over the eye
    brow = Canvas.poly([(0, 0), (128, 0), (128, 14), (104, 12), (80, 16), (56, 17), (30, 14), (0, 18)])
    cv.ramp(brow, np.clip(YY / 18.0, 0, 1) * 0.6, 'BBG')
    cx, cy, rx = 64, 33, 46
    socket = almond(cx, cy, rx + 4, 15, 13)
    cv.px[socket] = NAMES['B']
    eye = almond(cx, cy, rx, 13 * open_, 11 * min(1, open_ * 2 + 0.2))
    if open_ > 0.04:
        # iris: molten gold, darker to the rim, streaked
        ix = cx + look * 10
        d = dist(ix, cy)
        r = 30
        iris = eye & (d < r)
        cv.px[eye] = NAMES['R']                     # the "white" of a wyrm's eye is red
        cv.ramp(iris, np.clip(1.1 - d / r, 0, 1), 'RRYYY')
        ang = np.arctan2((YY + 0.5 - cy) / ASPECT, XX + 0.5 - ix)
        cv.px[iris & (np.abs(np.sin(ang * 7)) < 0.10) & (d > 14) & (d < r - 4)] = NAMES['R']
        cv.px[iris & (d > r - 2)] = NAMES['B']
        # the slit pupil
        pw = slit * (1 - 0.5 * np.clip(np.abs(YY + 0.5 - cy) / 14.0, 0, 1))
        pup = eye & (np.abs(XX + 0.5 - ix) < pw)
        cv.px[pup] = NAMES['B']
        # a glint
        for gx, gy in [(ix - 12, cy - 6), (ix - 11, cy - 6), (ix - 12, cy - 5)]:
            if eye[int(gy), int(gx)]:
                cv.plot(gx, gy, 'G')
        # lids: a thick ink line and a fold of red skin above
        lid = eye & ~np.roll(eye, 1, 0)
        cv.px[np.roll(lid, -1, 0) | lid] = NAMES['B']
        cv.px[eye & ~np.roll(eye, -1, 0)] = NAMES['B']
    else:
        cv.px[Canvas.rect(cx - rx, cy, cx + rx, cy + 1) & socket] = NAMES['R']
    return cv


# ====================================================================== the hero's face, close
def face_cu(t=0, fear=1.0, mouth=1.0, look=1.0, glowc=1.0, sweat=0):
    """Three-quarter face looking right, lit from the right by the fire in the wyrm's throat."""
    cv = Canvas('B')
    cv.ramp(ALL, np.clip(glow(140, 30, 110) * glowc, 0, 1), 'BBRRY')
    hx, hy = 56, 36
    # neck, collar, cape
    neck = Canvas.poly([(44, 64), (48, 48), (64, 48), (70, 64)])
    cape = Canvas.poly([(14, 64), (30, 50), (46, 52), (52, 64)]) | Canvas.poly([(66, 64), (72, 54), (92, 58), (100, 64)])
    tunic = Canvas.poly([(30, 64), (40, 56), (74, 56), (88, 64)])
    head = Canvas.ellipse(hx, hy - 6, 22, 21 * ASPECT * 1.12)
    jaw = Canvas.poly([(40, 34), (76, 30), (78, 42), (70, 50), (56, 53), (44, 46)])
    nose = Canvas.poly([(74, 26), (82, 36), (78, 38), (74, 37)])
    ear = Canvas.ellipse(42, 33, 4, 5)
    skin = head | jaw | nose | neck
    hair = (Canvas.ellipse(hx - 3, hy - 14, 24, 13) | Canvas.poly([(30, 30), (36, 12), (54, 6), (78, 10), (86, 20), (70, 16), (60, 22),
                                                                    (52, 16), (46, 26), (38, 30), (34, 40), (28, 38)])) & ~(nose)
    hair &= (YY < 22 + 0 * XX) | (XX < 46)
    sil = skin | hair | ear | cape | tunic
    cv.outline(sil, 'B')
    cv.px[cape] = NAMES['R']
    cv.px[tunic] = NAMES['G']
    cv.apply(tunic & (XX < 50), 'GB8')
    cv.px[skin | ear] = NAMES['Y']
    # shade: the side away from the fire, and under the jaw
    shade = (skin | ear) & ((XX < 50 + 0.15 * (YY - 30)) | (YY > 46))
    cv.apply(shade, 'YR8')
    cv.apply((skin | ear) & (XX < 44), 'YR12')
    cv.px[edge(ear) & ear] = NAMES['R']
    cv.px[hair] = NAMES['R']
    cv.apply(hair & (XX < 44), 'RB8')
    cv.px[hair & ~np.roll(hair, -1, 1) & (XX > 50)] = NAMES['Y']          # fire catches the fringe
    cv.px[edge(skin) & ~np.roll(skin, -1, 1) & (XX > 60)] = NAMES['Y']
    # brows: lifted and knotted with fear
    by = 22 - fear * 2
    cv.px[Canvas.capsule(58, by + 2 - fear * 2, 72, by, 1.1, 0.8)] = NAMES['R']
    cv.px[Canvas.capsule(58, by + 2 - fear * 2, 72, by, 0.5, 0.3)] = NAMES['B']
    # the eye: big, white (pale skin-yellow inside a heavy ink line), pupil shrinking with fear
    ex, ey = 66, 28
    em = almond(ex, ey, 6.5 + fear, 3 + fear * 1.5, 2.5 + fear)
    cv.px[em | np.roll(em, 1, 0) | np.roll(em, -1, 0) | np.roll(em, 1, 1) | np.roll(em, -1, 1)] = NAMES['B']
    cv.px[em] = NAMES['Y']
    pr = 2.6 - fear * 1.1
    pupil = em & (dist(ex + look * 2.5, ey) < pr)
    cv.px[pupil] = NAMES['B']
    cv.px[em & (dist(ex + look * 2.5 + 1, ey - 1) < 0.8)] = NAMES['Y']
    # mouth: from a set line to a yell
    mx, my = 70, 44
    if mouth < 0.2:
        cv.px[Canvas.capsule(64, my, 74, my - 1, 0.5)] = NAMES['B']
    else:
        m = Canvas.ellipse(mx, my, 4 + mouth * 2, (1 + mouth * 4) * ASPECT * 1.2)
        cv.px[m] = NAMES['B']
        cv.px[m & (YY > my + mouth * 1.5)] = NAMES['R']
        cv.px[m & (YY < my - (1 + mouth * 4) * ASPECT * 0.8)] = NAMES['Y']    # teeth
    # nostril, cheek line
    cv.plot(77, 35, 'B')
    cv.px[Canvas.capsule(62, 36, 60, 41, 0.4)] = NAMES['R']
    if sweat:
        sx, sy = 48, 26 + (t % 8)
        d = Canvas.ellipse(sx, sy, 1.5)
        cv.px[d] = NAMES['G']
    return cv


gate = scenes.gate


# ====================================================================== the crusher hall
CRUSH_X = (52, 80)


def hall(t=0, crush=0.0, hx=20, hy=30, pose=None, hero=True, hscale=1.1, shake=0, dust=0.0, squash=0.0):
    """A long corridor, side-on.  A spiked stone block hangs on chains and slams to the floor."""
    cv = Canvas('B')
    floor_y = 50
    # torchlight from two sconces, and the slot of daylight above the block
    L = np.clip(np.maximum(glow(14, 18, 46), glow(112, 18, 46)) ** 1.4 + 0.35 * glow(66, -6, 34) + 0.12, 0, 1)
    wall = YY < floor_y
    mortar, tone = stones(6, 14, seed=9)
    cv.ramp(wall, np.clip(L * 0.95 + tone * (0.04 + 0.14 * (L < 0.4)), 0, 1), 'BBRRRY')
    cv.px[wall & np.roll(mortar, 1, 0) & ~mortar & (L > 0.62)] = NAMES['Y']
    cv.px[wall & mortar] = NAMES['B']
    # stains of old blood under the block, a warning
    cv.apply(wall & (XX > CRUSH_X[0]) & (XX < CRUSH_X[1]) & (YY > 40) & (((XX * 5 + YY * 3) % 7) < 2), 'RB8')
    # floor
    floor = YY >= floor_y
    cv.ramp(floor, np.clip(L * 0.8 + (YY - floor_y) / 30.0, 0, 1), 'BRRY')
    cv.px[floor & (YY == floor_y)] = NAMES['Y']
    cv.px[floor & (YY == floor_y + 1)] = NAMES['B']
    cv.px[floor & ((XX + (YY - floor_y) * 2) % 16 == 0)] = NAMES['B']
    # sconces
    for x, y in ((14, 18), (112, 18)):
        cv.px[Canvas.capsule(x, y + 1, x, y + 6, 0.9, 0.5)] = NAMES['B']
        flame(cv, x + 0.5, y, t * 0.7 + x, 1.1)
    # the hero, drawn before the block so it comes down in front of him
    if hero:
        Hero(hscale).draw(cv, hx, hy, pose, rim=('R', 'lr'))
        if squash > 0:
            cv.px[(XX > CRUSH_X[0]) & (XX < CRUSH_X[1]) & (YY > floor_y - 4) & (YY < floor_y)] = NAMES['B']
    # the crusher: chains, the block, iron spikes
    x0, x1 = CRUSH_X
    by = 2 + crush * (floor_y - 2 - 16)
    for cx in (x0 + 5, x1 - 5):
        ch = (np.abs(XX - cx) < 1) & (YY < by) & (YY % 2 == 0)
        cv.px[ch] = NAMES['R']
        cv.px[(XX == cx) & (YY < by) & (YY % 2 == 1)] = NAMES['B']
    block = Canvas.rect(x0, by, x1, by + 12)
    cv.outline(block, 'B')
    cv.px[block] = NAMES['R']
    cv.apply(block & (YY > by + 6), 'RB8')
    cv.px[block & ((YY - int(by)) % 6 == 0)] = NAMES['B']
    cv.px[block & ((XX - x0) % 9 == 4) & ((YY - int(by)) % 12 < 6)] = NAMES['B']
    cv.px[block & ((XX - x0) % 9 == 0) & ((YY - int(by)) % 12 >= 6)] = NAMES['B']
    cv.px[top_edge(block)] = NAMES['Y']
    for x in range(x0 + 1, x1 - 1, 4):
        sp = Canvas.poly([(x, by + 12), (x + 3, by + 12), (x + 1.5, by + 16)])
        cv.px[sp] = NAMES['Y']
        cv.px[sp & ~np.roll(sp, 1, 1)] = NAMES['B']
    if dust > 0:
        for i in range(int(24 * dust)):
            px = x0 - 10 + (i * 29 % (x1 - x0 + 20))
            py = floor_y - 1 - (i * 7 % 5) * dust
            cv.plot(px, py, 'R' if i % 3 else 'Y')
    if shake:
        cv.px[:] = np.roll(cv.px, shake, 0)
    return cv


# ====================================================================== the Sunstone
def sunstone(cv, x, y, t, r=3.0, held=False):
    """A small sun: gold core, red rim, light that pulses."""
    pulse = 0.5 + 0.5 * math.sin(t * 0.5)
    halo = dist(x, y) < r * (2.4 + pulse * 0.6)
    cv.apply(halo & ~(dist(x, y) < r * 1.6), 'BY4' if not held else 'RY8')
    core = dist(x, y) < r
    cv.outline(core, 'R')
    cv.px[core] = NAMES['Y']
    for k in range(8):
        a = k * math.pi / 4 + t * 0.07
        L = r * (1.8 + 0.8 * ((k + t // 3) % 2))
        cv.plot(x + math.cos(a) * L, y + math.sin(a) * L * ASPECT, 'Y')
    return cv


def light_burst(cv, x, y, k):
    """The Sunstone held high: rays of gold swallow the cave.  k 0..1"""
    if k <= 0:
        return cv
    ang = np.arctan2((YY + 0.5 - y) / ASPECT, XX + 0.5 - x)
    d = dist(x, y)
    rays = (np.abs(np.sin(ang * 9)) < 0.35 + k * 0.4) & (d < 20 + k * 140)
    cv.px[rays] = NAMES['Y']
    cv.apply(~rays & (d < 10 + k * 120), 'RY8' if k > 0.4 else 'BY4')
    cv.px[d < 4 + k * 30] = NAMES['Y']
    return cv


# ====================================================================== the dawn
def dawn(t=0, sun_y=36.0, hero=True, hx=18, hy=34, pose=None, stone=True, light=1.0):
    """The title's castle, but the sun is coming up and the sky turning from blue to gold and green."""
    cv = Canvas('B')
    f = np.clip((YY + 30 * light - 8) / 40.0, 0, 1)
    cv.ramp(ALL, f, 'BRRYYG' if light > 0.6 else 'BBRRYY')
    cv.ramp(ALL & (YY < 6 + 10 * light), np.clip(YY / (6 + 10 * light), 0, 1) * light, 'BG' if light > 0.5 else 'BB')
    d = dist(64, sun_y)
    cv.ramp(d < 34, np.clip(1 - d / 34, 0, 1) * light, 'GYY' if light > 0.6 else 'BRY')
    sun = d < 12
    cv.outline(sun, 'R')
    cv.px[sun] = NAMES['Y']
    ang = np.arctan2((YY + 0.5 - sun_y) / ASPECT, XX + 0.5 - 64)
    cv.px[(d > 15) & (d < 15 + 30 * light) & (np.abs(np.sin(ang * 8 + t * 0.02)) < 0.08) & (YY < 44)] = NAMES['Y']
    for cy, x0, x1 in [(20, 10, 50), (24, 80, 120), (14, 60, 98)]:
        band = Canvas.poly([(x0, cy), (x0 + 5, cy - 1), (x1 - 5, cy - 1), (x1, cy), (x1 - 3, cy + 0.9), (x0 + 3, cy + 0.9)])
        cv.px[band] = NAMES['Y']
        cv.px[band & ~np.roll(band, -1, 0)] = NAMES['R']
    ridge = 40 + 2.5 * np.sin(XX / 9.0) + 1.5 * np.sin(XX / 3.7 + 1)
    cv.apply(YY > ridge, 'GB8')
    sil = Canvas.poly([(22, 64), (34, 52), (44, 46), (50, 41), (55, 38), (74, 38), (79, 42), (88, 48), (98, 55), (110, 64)])
    sil |= Canvas.rect(54, 27, 75, 39) | Canvas.rect(51, 22, 56, 39) | Canvas.poly([(50, 22), (53.5, 14), (57, 22)])
    sil |= Canvas.rect(73, 24, 78, 39) | Canvas.poly([(72, 24), (75.5, 17), (79, 24)])
    sil |= Canvas.rect(61, 12, 67, 28) | Canvas.poly([(60, 12), (64, 1), (68, 12)])
    sil |= Canvas.rect(67, 17, 70, 28) | Canvas.poly([(66.5, 17), (68.5, 11), (70.5, 17)])
    for x in range(55, 75, 3):
        sil &= ~Canvas.rect(x, 27, x + 1, 28)
    cv.px[sil] = NAMES['B']
    cv.px[top_edge(sil) & (YY > 1) & (YY < 40)] = NAMES['Y']
    # the hill in front turns green in the new light
    hill = YY > 50 - 9 * np.exp(-((XX - 14) / 18.0) ** 2) - 3 * np.exp(-((XX - 122) / 10.0) ** 2)
    cv.px[hill] = NAMES['G']
    cv.apply(hill & (YY > 56), 'GB8')
    cv.px[top_edge(hill)] = NAMES['Y']
    for x in range(30, 128, 6):
        y = 58 + (x * 7) % 5
        cv.plot(x, y, 'B'); cv.plot(x + 1, y - 1, 'B')
    if hero:
        p = pose or dict(lean=-6, head=-15, sh_f=175, el_f=-5, sh_b=-30, el_b=40, hip_f=20, kn_f=-6, hip_b=-18, kn_b=-6,
                         cape=60 + 8 * math.sin(t * 0.3), sword=None, mouth='open', brow='brave')
        Hero(1.15).draw(cv, hx, hy, p, rim=('Y', 'tr'))
        if stone:
            # the Sunstone in his raised hand: find the topmost hand pixel by drawing on a blank
            probe = Canvas('G')
            m = Hero(1.15).draw(probe, hx, hy, p, outline=False)
            ys, xs = np.where(m)
            i = ys.argmin()
            sunstone(cv, xs[i] + 1, ys[i] - 2, t, 2.2, held=True)
    return cv
