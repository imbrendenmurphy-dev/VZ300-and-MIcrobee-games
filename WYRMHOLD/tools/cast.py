"""The rest of the cast, as cel puppets in the house style (flat colour, blue ink, tall pixels).

Bipeds share the hero's rig (joints(): the same angles as hero.Hero), each drawn its own way.
Every painter takes (cv, x, y, ...) and returns its silhouette mask.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', 'mockup'), os.path.join(HERE, '..', '..', 'mockup')) if os.path.isdir(p)))
from core import Canvas, W, H, ASPECT, XX, YY, NAMES
from hero import Hero, DEFAULT


def edge(m):
    return m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))


def rimlight(cv, sil, col, sides):
    ring = np.zeros((H, W), bool)
    if 't' in sides: ring |= ~sil & np.roll(sil, -1, 0)
    if 'l' in sides: ring |= ~sil & np.roll(sil, -1, 1)
    if 'r' in sides: ring |= ~sil & np.roll(sil, 1, 1)
    if 'b' in sides: ring |= ~sil & np.roll(sil, 1, 0)
    cv.px[ring] = NAMES[col]


class Rig:
    """The hero's skeleton: joint positions in pixels for a pose."""
    def __init__(self, x, y, pose, s=1.0, face=1):
        p = dict(DEFAULT); p.update(pose or {})
        self.p, self.s, self.face, self.x, self.y = p, s, face, x, y
        A = lambda a, l, ox, oy: (ox + math.sin(math.radians(a)) * l, oy + math.cos(math.radians(a)) * l)
        lean = p['lean']
        self.u = {}
        su, sv = A(180 - lean, 9, 0, 0)
        nu, nv = A(180 - lean, 10.5, 0, 0)
        hu, hv = A(180 - lean - p['head'] * 0.4, 4.2, nu, nv)
        self.u['hip'] = (0, 0)
        self.u['sh'] = (su, sv)
        self.u['neck'] = (nu, nv)
        self.u['head'] = (hu + 0.8, hv)
        for tag, off in (('b', -0.8), ('f', 0.8)):
            a0 = (su + off, sv + 0.5)
            e = A(p['sh_' + tag], 6.0, *a0)
            h = A(p['sh_' + tag] + p['el_' + tag], 5.5, *e)
            self.u['sh_' + tag], self.u['el_' + tag], self.u['hand_' + tag] = a0, e, h
        for tag, off in (('b', -1.0), ('f', 1.0)):
            k = A(p['hip_' + tag], 8, off, 0)
            f = A(p['hip_' + tag] + p['kn_' + tag], 8, *k)
            self.u['hip_' + tag], self.u['kn_' + tag], self.u['foot_' + tag] = (off, 0), k, f
        self.A = A

    def P(self, u, v):
        return self.x + self.face * u * self.s, self.y + v * self.s * ASPECT

    def __getitem__(self, k):
        return self.P(*self.u[k])

    def limb(self, a, b, r0, r1=None):
        (x0, y0), (x1, y1) = self[a] if isinstance(a, str) else self.P(*a), self[b] if isinstance(b, str) else self.P(*b)
        return Canvas.capsule(x0, y0, x1, y1, r0 * self.s, (r0 if r1 is None else r1) * self.s)

    def along(self, a, ang, length):
        """a point `length` units from joint a at angle ang"""
        return self.A(ang, length, *self.u[a])


def shift(m, dy, dx=0):
    """move a mask by (dx, dy) without wrapping round the edges"""
    out = np.zeros_like(m)
    dy, dx = int(max(-H, min(H, dy))), int(max(-W, min(W, dx)))
    ys = slice(max(0, dy), H + min(0, dy)); yd = slice(max(0, -dy), H - max(0, dy))
    xs = slice(max(0, dx), W + min(0, dx)); xd = slice(max(0, -dx), W - max(0, dx))
    out[ys, xs] = m[yd, xd]
    return out


def quad_keep(k):
    from core import quad_mask
    return quad_mask(np.full((H, W), int(round(max(0, min(1, k)) * 16))))


def paint_parts(cv, parts, ink='B', outline=True, rim=None):
    sil = np.zeros((H, W), bool)
    for m, _ in parts:
        sil |= m
    if outline:
        cv.outline(sil, ink)
    if rim:
        rimlight(cv, sil, *rim)
    drawn = np.zeros((H, W), bool)
    under = np.full((H, W), 255, np.uint8)
    for m, c in parts:
        if c is None:
            continue
        ci = NAMES[c]
        e = edge(m)
        cv.px[m] = ci
        same = e & drawn & (under == ci)
        cv.px[same] = NAMES[ink]
        under[m] = ci
        drawn |= m
    return sil


# ====================================================================== the princess
def princess(cv, x, y, pose=None, s=1.0, face=1, rim=None, sway=0.0, glow=0.0):
    """Gold gown and red mantle, blue-black hair in a long braid, a green-gemmed circlet.
    Her legs are hidden: the gown's hem swings with `sway` (-1..1) when she runs."""
    p = dict(DEFAULT); p.update(dict(hip_f=4, kn_f=-2, hip_b=-4, kn_b=-2, cape=20)); p.update(pose or {})
    r = Rig(x, y, p, s, face)
    hu, hv = r.u['head']
    nu, nv = r.u['neck']
    # the braid, behind everything
    bl = r.A(160 - p.get('cape', 20) * 0.6, 14, hu - 2.5, hv)
    braid = r.limb((hu - 1.5, hv - 0.5), bl, 2.0, 0.9) | Canvas.ellipse(*r.P(*bl), 1.2 * s, 1.4 * s * ASPECT)
    # a short mantle from the shoulders
    su, sv = r.u['sh']
    ca = math.radians(p.get('cape', 20))
    tip = (su - math.sin(ca) * 13 - 1, sv + math.cos(ca) * 13)
    mantle = Canvas.poly([r.P(su + 1.5, sv - 0.5), r.P(su - 2.5, sv - 1), r.P(tip[0] - 2, tip[1] - 3), r.P(*tip),
                          r.P(tip[0] + 4, tip[1] - 1), r.P(su, sv + 6)])
    # bodice, arms, head
    tu, tv = r.A(180 - p['lean'], 4.5, 0, 0)
    bod = Canvas.poly([r.P(su - 3.0, sv - 0.4), r.P(su + 2.8, sv - 0.4), r.P(tu + 2.2, tv), r.P(2.0, -1.2), r.P(-2.0, -1.2), r.P(tu - 2.4, tv)])
    # the gown: a bell from the waist to the floor, the hem swinging
    hem = 16.5
    sw = sway * 3.0
    gown = Canvas.poly([r.P(-2.2, -1.4), r.P(2.2, -1.4), r.P(5.0 + sw, 8), r.P(7.0 + sw * 1.4, hem), r.P(4 + sw, hem + 0.6),
                        r.P(0 + sw, hem + 0.2), r.P(-4 + sw, hem + 0.6), r.P(-7.0 + sw * 1.4, hem), r.P(-5.0 + sw, 8)])
    def arm(tag):
        return r.limb('sh_' + tag, 'el_' + tag, 1.5, 1.2), r.limb('el_' + tag, 'hand_' + tag, 1.1, 0.9) | r.limb('hand_' + tag, 'hand_' + tag, 1.2)
    sb, fb = arm('b')
    sf, ff = arm('f')
    hcx, hcy = r.P(hu, hv)
    head = Canvas.ellipse(hcx, hcy, 3.5 * s, 4.0 * s * ASPECT) | r.limb((nu, nv), (hu, hv), 1.1)
    hairy = (YY + 0.5 < hcy - 0.4 * s * ASPECT) | (face * (XX + 0.5 - hcx) < -0.3 * s)
    hair = Canvas.ellipse(hcx - face * 0.6 * s, hcy - 0.4 * s * ASPECT, 3.8 * s, 4.2 * s * ASPECT) & hairy & (YY + 0.5 < hcy + 3.0 * s * ASPECT)
    parts = [(braid, 'B'), (mantle, 'R'), (sb, 'Y'), (fb, 'Y'), (gown, 'Y'), (bod, 'R'), (head, 'Y'), (hair, 'B'), (sf, 'Y'), (ff, 'Y')]
    sil = paint_parts(cv, parts, rim=rim)
    # gown folds and hem, a red sash, the braid's highlight
    cv.px[gown & (np.abs((XX - x) * face - 0.5) < 0.6) & (YY > y + 4 * s * ASPECT)] = NAMES['R']
    cv.apply(gown & ~np.roll(gown, -1 * face, 1) & (YY > y), 'YR8')
    cv.px[Canvas.capsule(*r.P(-2.4, -1.2), *r.P(2.4, -1.2), 0.6 * s)] = NAMES['R']
    cv.px[edge(hair) & ~np.roll(hair, 1, 0) & (YY < hcy)] = NAMES['Y'] if rim is None else NAMES[rim[0]]
    cv.px[edge(braid) & braid & (((XX + YY) % 3) == 0)] = NAMES['R']
    # circlet and gem
    cx0, cy0 = r.P(hu - 2.5, hv - 2.2); cx1, cy1 = r.P(hu + 2.6, hv - 2.6)
    cv.px[Canvas.capsule(cx0, cy0, cx1, cy1, 0.35 * s) & ~edge(head)] = NAMES['Y']
    gx, gy = r.P(hu + 2.2, hv - 2.7)
    cv.plot(gx, gy, 'G')
    # face: eye, lips
    ex, ey = r.P(hu + 1.6, hv - 0.2)
    cv.plot(ex, ey, 'B'); cv.plot(ex, ey - 1, 'B')
    mx, my = r.P(hu + 2.2, hv + 1.9)
    cv.plot(mx, my, 'R')
    if p.get('mouth') == 'open':
        cv.plot(mx, my + 1, 'R')
    if glow > 0:            # her magic: green sparks round her raised hand
        hx_, hy_ = r['hand_f']
        for k in range(int(6 * glow)):
            a = k * 1.05 + glow * 3
            cv.plot(hx_ + math.cos(a) * 3 * glow, hy_ + math.sin(a) * 2.2 * glow, 'G')
    return sil


# ====================================================================== the wolf
def wolf(cv, x, y, ph=0.0, s=1.0, face=-1, leap=0.0, jaw=0.3, snarl=True, rim=None):
    """A lean grey-blue wolf with a red mane, side on.  (x, y): shoulder.  ph: gallop phase.
    leap 0..1 stretches it out into a pounce."""
    def P(u, v):
        return x + face * u * s, y + v * s * ASPECT
    sp = math.sin(ph)
    tilt = -leap * 12 + sp * 3
    def R(u, v):     # body tilt about the shoulder
        a = math.radians(tilt)
        return P(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))
    body = Canvas.ellipse(*R(-7, 1), 9 * s, 4.2 * s * ASPECT) | Canvas.ellipse(*R(-1, 0), 5.2 * s, 5.2 * s * ASPECT)
    hip = R(-14, 0)
    # legs: gallop, or stretched for the pounce
    legs = []
    for k, (base, off) in enumerate([(R(0, 2), 0.0), (R(1.5, 2), 1.2), (R(-13, 1), 3.1), (R(-14.5, 1), 2.0)]):
        front = k < 2
        a = (math.sin(ph + off) * 45 if not leap else (70 if front else -60) * leap) + (10 if front else -10)
        a2 = a + (-30 if front else 40) * (1 - leap * 0.5)
        knee = (base[0] + face * math.sin(math.radians(a)) * 5 * s, base[1] + math.cos(math.radians(a)) * 5 * s * ASPECT)
        paw = (knee[0] + face * math.sin(math.radians(a2)) * 5 * s, knee[1] + math.cos(math.radians(a2)) * 5 * s * ASPECT)
        legs.append((Canvas.capsule(*base, *knee, 1.7 * s, 1.1 * s) | Canvas.capsule(*knee, *paw, 1.0 * s, 0.9 * s), k % 2 == 0))
    # head: long snout, jaw dropping open
    hx, hy = R(5, -4)
    skull = Canvas.ellipse(hx, hy, 3.6 * s, 3.2 * s * ASPECT)
    ja = math.radians(8 + jaw * 30)
    snout_top = Canvas.poly([R(5, -6.2), R(12, -4.4), R(12.4, -3.0), R(6, -2.0)])
    jw = [R(6, -1.6), (P(0, 0)[0] + 0, 0)]
    jx0, jy0 = R(6, -1.8)
    jtip = (jx0 + face * math.cos(ja) * 6 * s, jy0 + math.sin(ja) * 6 * s * ASPECT)
    lower = Canvas.capsule(jx0, jy0, *jtip, 1.4 * s, 0.7 * s)
    ear = Canvas.poly([R(2.5, -6), R(3.5, -10.5), R(5.5, -6.5)])
    tail = Canvas.capsule(*R(-15, -1), *R(-22, -4 + sp * 2 - leap * 3), 1.6 * s, 0.6 * s)
    mane = Canvas.poly([R(-6, -4.5), R(2, -7.5), R(5, -5.5), R(3, 3), R(-3, 4)])
    parts = [(legs[2][0], 'R'), (legs[0][0], 'R'), (tail, 'R'), (body, 'R'), (mane, 'R'), (lower, 'R'), (skull, 'R'),
             (snout_top, 'R'), (ear, 'R'), (legs[3][0], 'R'), (legs[1][0], 'R')]
    sil = paint_parts(cv, parts, ink='B')
    if rim: rimlight(cv, sil, *rim)
    cv.apply(legs[2][0] | legs[0][0], 'RB8')                      # the far legs in shadow
    cv.apply(body & (YY > R(-7, 2)[1]), 'RB4')                     # pale belly shadow
    cv.apply(mane & ~edge(mane), 'RB4')
    cv.px[edge(body | mane) & (body | mane) & ~np.roll(body | mane, 1, 0)] = NAMES['Y']
    cv.px[snout_top & (YY == int(R(8, -6)[1]))] = NAMES['B']
    # eye and teeth
    ex, ey = R(6, -4.5)
    cv.plot(ex, ey, 'Y'); cv.plot(ex + face, ey, 'Y')
    if snarl:
        for k in range(3):
            tx, ty = R(8 + k * 1.4, -2.6)
            cv.plot(tx, ty, 'Y')
        cv.plot(*jtip, 'Y')
    return sil


# ====================================================================== the skeleton guardian
def skeleton(cv, x, y, pose=None, s=1.0, face=-1, rise=1.0, crumble=0.0, eyes=True):
    """Bones on the hero's rig.  rise 0..1 pulls it up out of the ground (masked below y_ground);
    crumble 0..1 tumbles the bones down."""
    p = dict(DEFAULT); p.update(dict(sword=150, sh_f=150, el_f=-20)); p.update(pose or {})
    r = Rig(x, y, p, s, face)
    bones = []
    def bone(a, b, w=0.55):
        bones.append(r.limb(a, b, w, w * 0.8) | r.limb(a, a, w * 1.4) | r.limb(b, b, w * 1.3))
    for t in ('b', 'f'):
        bone('sh_' + t, 'el_' + t); bone('el_' + t, 'hand_' + t)
        bone('hip_' + t, 'kn_' + t, 0.7); bone('kn_' + t, 'foot_' + t, 0.6)
        fx, fy = r['foot_' + t]
        bones.append(Canvas.capsule(fx, fy, fx + face * 2.2 * s, fy + 0.3, 0.6 * s))
    spine = r.limb('hip', 'neck', 0.5)
    pelvis = Canvas.ellipse(*r.P(0, -0.3), 3.0 * s, 1.5 * s * ASPECT)
    su, sv = r.u['sh']
    ribs = np.zeros((H, W), bool)
    for k in range(4):
        cu, cv_ = r.A(180 - p['lean'], 3.0 + k * 1.4, 0, 0)
        ribs |= Canvas.ellipse(*r.P(cu + 0.3, cv_), (2.8 - k * 0.15) * s, 0.55 * s * ASPECT)
    clav = r.limb((su - 3, sv), (su + 3, sv), 0.5)
    hu, hv = r.u['head']
    skull = Canvas.ellipse(*r.P(hu, hv - 0.4), 3.3 * s, 3.5 * s * ASPECT) | Canvas.ellipse(*r.P(hu + 1.2, hv + 2.2), 1.8 * s, 1.5 * s * ASPECT)
    parts = [(m, 'Y') for m in bones[:2]] + [(spine, 'Y'), (pelvis, 'Y'), (ribs, 'Y'), (clav, 'Y')]
    sword = None
    if p['sword'] is not None:
        h = r.u['hand_f']
        tip = r.A(p['sword'], 12, *h)
        sword = r.limb(h, tip, 0.7, 0.3)
    parts += [(m, 'Y') for m in bones[2:]] + [(skull, 'Y')]
    if sword is not None:
        parts.append((sword, 'R'))
    if crumble > 0:
        # every bone drops and spins out, the skull last
        out = []
        for i, (m, c) in enumerate(parts):
            ys, xs = np.nonzero(m)
            if not len(ys): continue
            cy = ys.mean()
            dy = int(min(max(0, (y + 16 * s * ASPECT) - cy), crumble * (30 + i * 3)))
            dx = int(math.sin(i * 2.3) * crumble * 6)
            out.append((shift(m, dy, dx), c))
        parts = out
    if rise < 1:
        floor = y + 16.5 * s * ASPECT
        lift = (1 - rise) * 40 * s
        parts = [(shift(m, lift) & (YY < floor), c) for m, c in parts]
    sil = paint_parts(cv, parts, ink='B')
    # sockets and teeth
    if crumble < 0.3:
        ex, ey = r.P(hu + 1.4, hv - 0.6)
        if rise < 1: ey += int((1 - rise) * 40 * s)
        cv.plot(ex, ey, 'R' if eyes else 'B'); cv.plot(ex - face, ey, 'B'); cv.plot(ex, ey + 1, 'B')
        tx, ty = r.P(hu + 1.8, hv + 2.0)
        if rise < 1: ty += int((1 - rise) * 40 * s)
        cv.plot(tx, ty, 'B'); cv.plot(tx - face * 1, ty, 'B')
    return sil


# ====================================================================== haunted armour, and the spectral knight
def armour(cv, x, y, pose=None, s=1.0, face=-1, weapon='axe', ghost=False, eyes=True, rim=None, bg=None, crumble=0.0, fade=0.0):
    """Plate armour on the hero's rig, empty inside.  ghost=True: the spectral knight, a translucent
    green apparition (half-dithered over what is behind), its outline a pale glow."""
    p = dict(DEFAULT); p.update(pose or {})
    r = Rig(x, y, p, s, face)
    su, sv = r.u['sh']
    hu, hv = r.u['head']
    tu, tv = r.A(180 - p['lean'], 4.5, 0, 0)
    parts = []
    body_c, trim_c = ('R', 'Y') if not ghost else ('G', 'Y')
    def limbs(t):
        up = r.limb('sh_' + t, 'el_' + t, 2.0, 1.7) | r.limb('sh_' + t, 'sh_' + t, 2.8)
        lo = r.limb('el_' + t, 'hand_' + t, 1.6, 1.5) | r.limb('hand_' + t, 'hand_' + t, 1.8)
        th = r.limb('hip_' + t, 'kn_' + t, 2.4, 2.0)
        sh = r.limb('kn_' + t, 'foot_' + t, 2.0, 1.7) | r.limb('kn_' + t, 'kn_' + t, 2.3)
        fx, fy = r['foot_' + t]
        boot = Canvas.capsule(fx, fy, fx + face * 3 * s, fy + 0.4, 1.7 * s, 1.2 * s)
        return up, lo, th, sh, boot
    ub, lb, tb, shb, bb = limbs('b')
    uf, lf, tf, shf, bf = limbs('f')
    tor = Canvas.poly([r.P(su - 4, sv - 0.8), r.P(su + 3.8, sv - 0.8), r.P(tu + 3, tv), r.P(2.8, -1.4), r.P(4.6, 3.6),
                       r.P(-4.8, 3.6), r.P(-2.8, -1.4), r.P(tu - 3.2, tv)])
    helm = Canvas.ellipse(*r.P(hu, hv - 0.3), 3.9 * s, 4.6 * s * ASPECT) | Canvas.rect(*r.P(hu - 3.6 * face, hv - 0.4), *r.P(hu + 3.4 * face, hv + 3.6)) \
        if face == 1 else Canvas.ellipse(*r.P(hu, hv - 0.3), 3.9 * s, 4.6 * s * ASPECT)
    plume = Canvas.poly([r.P(hu - 1, hv - 4), r.P(hu - 7, hv - 6), r.P(hu - 9, hv - 2), r.P(hu - 3, hv - 2.5)])
    wpn = []
    if weapon:
        h = r.u['hand_f']
        ang = p.get('sword') if p.get('sword') is not None else 160
        tip = r.A(ang, 15 if weapon == 'axe' else 14, *h)
        butt = r.A(ang + 180, 3, *h)
        haft = r.limb(butt, tip, 0.6)
        if weapon == 'axe':
            bx, by = r.A(ang, 12.5, *h)
            ax1 = r.A(ang + 90, 4.5, bx, by)
            ax2 = r.A(ang + 90, 4.5, *r.A(ang, 15.5, *h))
            blade = Canvas.poly([r.P(bx, by), r.P(*ax1), r.P(*ax2), r.P(*tip)])
            wpn = [(haft, 'R'), (blade, 'Y')]
        else:
            wpn = [(r.limb(h, tip, 0.9, 0.35), 'Y'), (r.limb(r.A(ang + 90, 2.4, *r.A(ang, 1.4, *h)), r.A(ang - 90, 2.4, *r.A(ang, 1.4, *h)), 0.6), 'R')]
    parts = [(plume, 'R'), (ub, body_c), (lb, body_c), (tb, body_c), (shb, body_c), (bb, body_c), (tor, body_c),
             (tf, body_c), (shf, body_c), (bf, body_c), (helm, body_c)] + wpn + [(uf, body_c), (lf, body_c)]
    if crumble > 0:
        out = []
        floor = y + 17 * s * ASPECT
        for i, (m, c) in enumerate(parts):
            ys, xs = np.nonzero(m)
            if not len(ys): continue
            dy = int(min(max(0, floor - ys.max()), crumble * (24 + i * 3)))
            dx = int(math.sin(i * 2.3) * crumble * 8)
            out.append((shift(m, dy, dx), c))
        parts = out
        eyes = False
    if ghost and fade > 0:
        keep = quad_keep(1 - fade)
        parts = [(m & keep, c) for m, c in parts]
    if not ghost:
        sil = paint_parts(cv, parts, ink='B', outline=True)
        # rusted iron: the far limbs in shadow, a bright edge on every plate's top, rivets
        for m in (ub, lb, tb, shb, bb):
            cv.apply(m & ~edge(m), 'RB8')
        for m, c in parts:
            if c == 'R':
                cv.px[m & ~np.roll(m, 1, 0)] = NAMES['Y']
        cv.px[tor & ((XX + YY) % 5 == 0) & ~edge(tor)] = NAMES['B']
        if rim: rimlight(cv, sil, *rim)
    else:
        sil = np.zeros((H, W), bool)
        for m, _ in parts: sil |= m
        cv.apply(sil, 'BG8' if bg is None else bg)          # see-through
        for m, c in parts:
            cv.px[edge(m) & m] = NAMES['G']
        cv.px[edge(sil) & sil] = NAMES['Y']
        for m, c in wpn:
            cv.px[m] = NAMES['Y']
    # the visor slit: eyes burning inside
    vx, vy = r.P(hu + 1.2, hv - 0.3)
    if crumble <= 0 and fade < 0.7:
        for k in range(-1, 3):
            cv.plot(vx + face * k, vy, 'B')
    if eyes and crumble <= 0:
        cv.plot(vx + face * 1, vy, 'R' if not ghost else 'Y')
    return sil


# ====================================================================== the goblin
def goblin(cv, x, y, pose=None, s=0.65, face=-1, grin=1.0, ruby=True, ruby_glow=0.0):
    """A wiry green thief with a big head, bat ears and a long nose, a red hood, a ruby held up."""
    p = dict(DEFAULT); p.update(pose or {})
    r = Rig(x, y, p, s, face)
    hu, hv = r.u['head']
    parts = []
    for t in ('b', 'f'):
        parts.append((r.limb('hip_' + t, 'kn_' + t, 1.6, 1.3) | r.limb('kn_' + t, 'foot_' + t, 1.3, 1.0), 'G'))
        fx, fy = r['foot_' + t]
        parts.append((Canvas.capsule(fx, fy, fx + face * 4 * s, fy - 0.5, 1.2 * s, 0.6 * s), 'R'))
    su, sv = r.u['sh']
    tu, tv = r.A(180 - p['lean'], 4.5, 0, 0)
    tor = Canvas.poly([r.P(su - 3, sv - 0.6), r.P(su + 2.6, sv - 0.6), r.P(2.6, 0), r.P(3.6, 3), r.P(-3.8, 3), r.P(-2.6, 0)])
    big = 1.55
    hcx, hcy = r.P(hu + 0.5, hv - 1.5)
    head = Canvas.ellipse(hcx, hcy, 4.2 * s * big, 4.0 * s * big * ASPECT)
    nose = Canvas.poly([r.P(hu + 3.5, hv - 2.5), r.P(hu + 10, hv + 1.5), r.P(hu + 4, hv + 1.5)])
    ear = Canvas.poly([r.P(hu - 3, hv - 3), r.P(hu - 11, hv - 9), r.P(hu - 5.5, hv - 0.5)])
    hood = Canvas.ellipse(hcx - face * 1.5 * s, hcy - 1.2 * s * ASPECT, 4.6 * s * big, 3.4 * s * big * ASPECT) & (YY < hcy - 0.5)
    arm_b = r.limb('sh_b', 'el_b', 1.1) | r.limb('el_b', 'hand_b', 1.0)
    arm_f = r.limb('sh_f', 'el_f', 1.1) | r.limb('el_f', 'hand_f', 1.0) | r.limb('hand_f', 'hand_f', 1.4)
    parts = [(arm_b, 'G')] + parts + [(tor, 'R'), (ear, 'G'), (head, 'G'), (hood, 'R'), (nose, 'G'), (arm_f, 'G')]
    sil = paint_parts(cv, parts)
    cv.px[edge(ear) & ear & ~np.roll(ear, 1, 0)] = NAMES['Y']
    # big yellow eye, wicked grin
    ex, ey = r.P(hu + 2.5, hv - 1.8)
    cv.px[Canvas.ellipse(ex, ey, 1.6, 1.6)] = NAMES['Y']
    cv.plot(ex + face * 0.5, ey, 'B')
    mx0, my0 = r.P(hu + 1.0, hv + 2.4); mx1, my1 = r.P(hu + 5.5, hv + 1.8 - grin)
    cv.px[Canvas.capsule(mx0, my0, mx1, my1, 0.5)] = NAMES['B']
    for k in range(3):
        cv.plot(mx0 + face * (1 + k * 1.3), my0 - 0.4 * k * grin + 1, 'Y')
    if ruby:
        hx, hy = r['hand_f']
        gem = Canvas.poly([(hx - 2, hy - 1), (hx, hy - 4), (hx + 2, hy - 1), (hx, hy + 1.5)])
        if ruby_glow:
            cv.apply(Canvas.ellipse(hx, hy - 1, 5 + 2 * ruby_glow, (5 + 2 * ruby_glow) * ASPECT) & ~gem & ~sil, 'BR8')
        cv.outline(gem, 'B')
        cv.px[gem] = NAMES['R']
        cv.plot(hx - 0.5, hy - 2.5, 'Y')
    return sil


def ruby_gem(cv, x, y, glow=0.0, t=0):
    gem = Canvas.poly([(x - 2, y - 1), (x, y - 4), (x + 2, y - 1), (x, y + 1.5)])
    if glow:
        halo = Canvas.ellipse(x, y - 1, 4 + 5 * glow, (4 + 5 * glow) * ASPECT) & ~gem
        cv.apply(halo, 'BR8' if glow < 0.6 else 'RY4')
        for k in range(int(8 * glow)):
            a = k * 0.8 + t * 0.2
            cv.plot(x + math.cos(a) * (5 + 4 * glow), y - 1 + math.sin(a) * (4 + 3 * glow), 'R')
    cv.outline(gem, 'B')
    cv.px[gem] = NAMES['R']
    cv.plot(x - 0.5, y - 2.5, 'Y')


# ====================================================================== the mimic
def mimic(cv, x, y, w=28, open_=0.0, t=0, eyes=0.0, tongue=0.0, dead=0.0, tilt=0.0):
    """A great iron-bound chest seen from the front; (x, y) the middle of its base.
    open_ 0..1 lifts the lid off a fanged maw; eyes 0..1 opens two eyes on the lid; tilt leans the lid."""
    hgt = w * 0.34
    lid_h = w * 0.22
    x0, x1 = x - w / 2, x + w / 2
    top = y - hgt
    gap = open_ * hgt * 1.3
    lb = top - gap                                   # the lid's lower edge
    body = Canvas.rect(x0, top, x1, y)
    sk = lambda yy: (XX + 0.5 - x) * tilt * 0.08    # the lid tips as it chomps
    lidm = (XX >= x0 - 1) & (XX < x1 + 1) & (YY + sk(0) < lb) & (YY + sk(0) >= lb - lid_h)
    lidm &= Canvas.ellipse(x, lb, w / 2 + 1.5, lid_h * 1.25) | (YY + sk(0) >= lb - lid_h * 0.6)
    maw = (XX >= x0 + 0.5) & (XX < x1 - 0.5) & (YY >= lb - sk(0)) & (YY < top + 1) if open_ > 0.03 else np.zeros((H, W), bool)
    sil = body | lidm | maw
    cv.outline(sil, 'B')
    cv.px[maw] = NAMES['B']
    cv.apply(maw & (YY > top - gap * 0.4), 'BR4')
    if tongue > 0:
        tg = Canvas.ellipse(x - w * 0.12 + tongue * 3, top - 1, w * 0.2, (1 + tongue * 3) * ASPECT) & maw
        cv.px[tg] = NAMES['R']
        cv.px[edge(tg) & tg & ~np.roll(tg, 1, 0)] = NAMES['Y']
    cv.px[body] = NAMES['R']
    cv.apply(body & (YY > y - hgt * 0.45), 'RB8')
    cv.px[lidm] = NAMES['R']
    cv.apply(lidm & (YY < lb - lid_h * 0.7), 'RY4')
    cv.px[lidm & ~np.roll(lidm, 1, 0)] = NAMES['Y']
    # iron bands, studs, the lock
    for bx in (x0 + 3, x1 - 5):
        band = (XX >= bx) & (XX < bx + 2)
        cv.px[(body | lidm) & band] = NAMES['B']
        cv.px[(body | lidm) & (XX == bx) & ((YY % 3) == 0)] = NAMES['Y']
    cv.px[body & (YY == int(top))] = NAMES['Y']
    cv.px[lidm & (YY == int(lb - 1))] = NAMES['B']
    if open_ < 0.1:
        lock = Canvas.rect(x - 1.5, top - 1, x + 1.5, top + 3)
        cv.px[lock] = NAMES['Y']; cv.plot(x, top + 1, 'B')
    if open_ > 0.12:
        n = int(w // 3)
        for i in range(n):
            fx = x0 + (i + 0.5) / n * w
            l = (2.0 + (i % 2) * 1.6) * min(1, open_ * 1.5)
            cv.px[Canvas.poly([(fx - 1.2, lb), (fx + 1.2, lb), (fx, lb + l * ASPECT)]) & maw] = NAMES['Y']
            l2 = (1.6 + ((i + 1) % 2) * 1.2) * min(1, open_ * 1.5)
            cv.px[Canvas.poly([(fx - 1.2, top + 1), (fx + 1.2, top + 1), (fx + 0.2, top + 1 - l2 * ASPECT)]) & maw] = NAMES['Y']
    if eyes > 0:
        for ex in (x - w * 0.22, x + w * 0.22):
            ey = lb - lid_h * 0.5
            e = Canvas.ellipse(ex, ey, 2.6, 1.6 * eyes + 0.3)
            cv.outline(e, 'B')
            cv.px[e] = NAMES['Y']
            cv.plot(ex + (1 if ex < x else -1), ey, 'B' if dead < 0.5 else 'R')
            cv.px[Canvas.capsule(ex - 3, ey - 2.5 - (1 if ex < x else -1) * 0.8, ex + 3, ey - 2.5 + (1 if ex < x else -1) * 0.8, 0.5)] = NAMES['B']
    return sil


# ====================================================================== the gargoyle
def gargoyle(cv, x, y, s=1.0, face=1, wake=0.0, wings=0.0, lunge=0.0, crack=0.0, t=0):
    """A crouching stone gargoyle on its plinth; (x, y) the top of the plinth.
    wake 0..1: eyes kindle and stone turns to warm skin; wings 0..1 spread; lunge 0..1 springs at face."""
    def P(u, v):
        return x + face * (u + lunge * 18) * s, y + (v - lunge * 4 * math.sin(lunge * math.pi)) * s * ASPECT
    stone = 'R' if wake < 0.5 else 'R'
    sp = wings
    wing = Canvas.poly([P(-2, -13), P(-8 - sp * 6, -24 - sp * 8), P(-11 - sp * 9, -16 - sp * 6), P(-13 - sp * 10, -8 - sp * 2),
                        P(-9, -9), P(-7 - sp * 4, -3), P(-3, -6)])
    body = Canvas.ellipse(*P(-1, -8), 5.5 * s, 7 * s * ASPECT)
    haunch = Canvas.ellipse(*P(-3, -3), 5 * s, 4 * s * ASPECT)
    arm = Canvas.capsule(*P(2, -11), *P(5 + lunge * 4, -2 - lunge * 6), 1.6 * s, 1.2 * s)
    claws = Canvas.poly([P(4 + lunge * 4, -2 - lunge * 6), P(8 + lunge * 6, -1 - lunge * 6), P(5 + lunge * 4, 0 - lunge * 5)])
    head = Canvas.ellipse(*P(4, -15), 3.6 * s, 3.4 * s * ASPECT)
    snout = Canvas.poly([P(5, -17), P(10, -14.5), P(9.5, -12), P(5, -12)])
    horn = Canvas.poly([P(2, -17.5), P(-1, -23), P(4, -18)])
    foot = Canvas.poly([P(-6, 0), P(5, 0), P(5, -2), P(-6, -2)])
    parts = [(wing, 'B'), (haunch, stone), (body, stone), (foot, stone), (head, stone), (snout, stone), (horn, 'Y'), (arm, stone), (claws, 'Y')]
    sil = paint_parts(cv, parts)
    # stone: dithered dark, cracks; waking warms it to flat red
    flesh = body | haunch | head | snout | arm | foot
    if wake < 0.5:
        cv.apply(flesh, 'RB8')
        cv.px[flesh & ((XX * 3 + YY * 7) % 11 == 0)] = NAMES['B']
    else:
        cv.apply(flesh & ~np.roll(flesh, -face, 1), 'RB8')
    cv.px[edge(flesh) & flesh & ~np.roll(flesh, 1, 0)] = NAMES['Y']
    if wings > 0:
        cv.apply(wing & ~edge(wing), 'BR4')
        for k in (0, 1, 2):
            a, b = P(-2, -12), P(*[(-8 - sp * 6, -24 - sp * 8), (-11 - sp * 9, -16 - sp * 6), (-13 - sp * 10, -8 - sp * 2)][k])
            cv.px[Canvas.capsule(*a, *b, 0.4 * s)] = NAMES['R']
    if crack > 0:
        rng = np.random.default_rng(3)
        for k in range(int(crack * 10)):
            cx, cy = P(rng.uniform(-6, 6), rng.uniform(-18, 0))
            cv.px[Canvas.capsule(cx, cy, cx + rng.uniform(-3, 3), cy + rng.uniform(1, 4), 0.4) & flesh] = NAMES['B']
    ex, ey = P(6, -16)
    if wake > 0:
        cv.plot(ex, ey, 'Y' if wake > 0.5 else 'R'); cv.plot(ex + face, ey, 'Y' if wake > 0.5 else 'R')
    else:
        cv.plot(ex, ey, 'B')
    if lunge > 0.2 or wake > 0.7:
        cv.plot(*P(9, -13), 'Y'); cv.plot(*P(7.5, -12.5), 'Y')
    return sil


# ====================================================================== the shield, the key, the potion, the enchanted sword
def shield(cv, x, y, s=1.0, glow=0.0):
    sh = Canvas.poly([(x - 4 * s, y - 4 * s), (x + 4 * s, y - 4 * s), (x + 4 * s, y + 1 * s), (x, y + 6 * s), (x - 4 * s, y + 1 * s)])
    if glow:
        cv.apply(Canvas.ellipse(x, y, 8 * s, 8 * s * ASPECT) & ~sh, 'BG4' if glow < 0.6 else 'BG8')
    cv.outline(sh, 'B')
    cv.px[sh] = NAMES['Y']
    cv.px[sh & (np.abs(XX + 0.5 - x) < 1.0)] = NAMES['R']
    cv.px[sh & (np.abs(YY + 0.5 - (y - 0.5 * s)) < 0.7)] = NAMES['R']
    cv.px[sh & Canvas.ellipse(x, y - 0.5 * s, 1.6 * s, 1.6 * s * ASPECT)] = NAMES['G']
    return sh


def key(cv, x, y, s=1.0, glint=0):
    k = Canvas.ellipse(x - 3 * s, y, 1.8 * s, 1.8 * s * ASPECT) | Canvas.capsule(x - 2 * s, y, x + 4 * s, y, 0.6 * s)
    k |= Canvas.rect(x + 2.5 * s, y, x + 3.5 * s, y + 2.5) | Canvas.rect(x + 3.5 * s, y, x + 4.5 * s, y + 1.5)
    cv.outline(k, 'B')
    cv.px[k] = NAMES['Y']
    cv.plot(x - 3 * s, y, 'B')
    if glint:
        for d in range(1, 4):
            cv.plot(x - 3 * s + d, y - d, 'Y'); cv.plot(x - 3 * s - d, y - d, 'Y')


def potion(cv, x, y, glint=0):
    b = Canvas.ellipse(x, y, 2.2, 2.2 * ASPECT) | Canvas.rect(x - 0.6, y - 4.5, x + 0.6, y - 1)
    cv.outline(b, 'B')
    cv.px[b] = NAMES['R']
    cv.px[b & (YY < y - 1)] = NAMES['Y']
    cv.plot(x - 0.8, y - 0.5, 'Y')
    if glint:
        cv.plot(x + 3, y - 4, 'Y'); cv.plot(x + 4, y - 5, 'Y'); cv.plot(x + 2, y - 5, 'Y')


def enchant(cv, sil_sword, t=0):
    """green fire along a blade mask"""
    ring = ~sil_sword & (np.roll(sil_sword, 1, 0) | np.roll(sil_sword, -1, 0) | np.roll(sil_sword, 1, 1) | np.roll(sil_sword, -1, 1))
    cv.px[ring & (((XX + YY + t) % 3) != 0)] = NAMES['G']
