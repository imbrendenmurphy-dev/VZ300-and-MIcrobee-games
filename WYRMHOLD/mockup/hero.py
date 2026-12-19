"""The hero as a cel puppet: tapered limbs posed by joint angles, flat colour,
blue ink line.  Angles in degrees, 0 = straight down, positive = forwards
(towards the way he faces).  Drawn in square units, converted to tall pixels.
"""
import math
import numpy as np
from core import Canvas, ASPECT, W, H, NAMES, XX, YY

DEFAULT = dict(
    lean=0,          # torso, from vertical
    head=0,          # head tilt
    sh_f=10, el_f=20,     # front shoulder, elbow
    sh_b=-10, el_b=20,    # back
    hip_f=10, kn_f=-10,   # front leg: thigh, knee bend (negative = shin back)
    hip_b=-10, kn_b=-10,
    cape=30,         # cape streams back this far
    sword=None,      # angle of sword in front hand (None = sheathed)
    mouth='shut',    # 'shut', 'open', 'yell'
    brow='brave',
)


class Hero:
    def __init__(self, scale=1.0, skin='Y', tunic='G', legs='R', boots='B',
                 helm='R', cape='R', ink='B', blade='Y'):
        self.s = scale
        self.col = dict(skin=skin, tunic=tunic, legs=legs, boots=boots,
                        helm=helm, cape=cape, ink=ink, blade=blade)

    def draw(self, cv, hx, hy, pose=None, face=1, outline=True, rim=None):
        """hx, hy: hip position in pixels. face = 1 right, -1 left."""
        p = dict(DEFAULT)
        if pose:
            p.update(pose)
        s = self.s

        def P(u, v):                       # square units -> pixels
            return hx + face * u * s, hy + v * s * ASPECT

        def ang(a, length, ox, oy):
            r = math.radians(a)
            return ox + math.sin(r) * length, oy + math.cos(r) * length

        parts = []           # (mask, colour) in back-to-front order

        def limb(u0, v0, u1, v1, r0, r1):
            x0, y0 = P(u0, v0)
            x1, y1 = P(u1, v1)
            return Canvas.capsule(x0, y0, x1, y1, r0 * s, r1 * s)

        # skeleton in square units relative to hip (y down)
        lean = p['lean']
        su, sv = ang(180 - lean, 9, 0, 0)          # shoulders
        nu, nv = ang(180 - lean, 10.5, 0, 0)       # base of the neck

        def arm(sh, el, side_off):
            a0u, a0v = su + side_off, sv + 0.5
            e = ang(sh, 6.0, a0u, a0v)
            h = ang(sh + el, 5.5, e[0], e[1])
            return (a0u, a0v), e, h

        def leg(hip, kn, side_off):
            k = ang(hip, 8, side_off, 0)
            f = ang(hip + kn, 8, k[0], k[1])
            return (side_off, 0), k, f

        ab = arm(p['sh_b'], p['el_b'], -0.8)
        lb = leg(p['hip_b'], p['kn_b'], -1.0)
        af = arm(p['sh_f'], p['el_f'], 0.8)
        lf = leg(p['hip_f'], p['kn_f'], 1.0)

        def arm_parts(a, tag):
            sleeve = limb(*a[0], *a[1], 1.9, 1.6)
            fore = limb(*a[1], *a[2], 1.4, 1.2) | limb(*a[2], *a[2], 1.6, 1.6)
            return [(sleeve, 'tunic'), (fore, 'skin')]

        def leg_parts(l):
            thigh = limb(*l[0], *l[1], 2.3, 1.8) | limb(*l[1], *l[2], 1.8, 1.4)
            foot_dir = 1.0
            boot = limb(l[1][0] * 0.4 + l[2][0] * 0.6, l[1][1] * 0.4 + l[2][1] * 0.6, *l[2], 1.9, 1.7) | \
                limb(*l[2], l[2][0] + 2.8 * foot_dir, l[2][1] + 0.4, 1.7, 1.3)
            return [(thigh, 'legs'), (boot, 'boots')]

        # cape: streams back from the shoulders
        ca = math.radians(p['cape'])
        cape_tip = (su - math.sin(ca) * 17 - 1, sv + math.cos(ca) * 17)
        cape_mid = (su - math.sin(ca) * 10 - 4, sv + math.cos(ca) * 10 + 1.5)
        cape = Canvas.poly([P(su + 1.5, sv - 0.5), P(su - 2.5, sv - 1), P(*cape_mid),
                            P(*cape_tip), P(cape_tip[0] + 5, cape_tip[1] - 1),
                            P(su, sv + 7)])
        parts.append((cape, 'cape'))
        parts += arm_parts(ab, 'b')
        parts += leg_parts(lb)

        # torso: broad chest, narrow belted waist, short flared skirt
        tu, tv = ang(180 - lean, 4.5, 0, 0)
        tor = Canvas.poly([P(su - 3.4, sv - 0.6), P(su + 3.2, sv - 0.6), P(tu + 2.6, tv),
                           P(2.4, -1.2), P(4.2, 3.2), P(-4.4, 3.2), P(-2.4, -1.2), P(tu - 2.8, tv)])
        parts.append((tor, 'tunic'))
        parts += leg_parts(lf)

        # head: large, set forward on a short neck
        hu, hv = ang(180 - lean - p['head'] * 0.4, 4.2, nu, nv)
        hu += 0.8
        hcx, hcy = P(hu, hv)
        head = Canvas.ellipse(hcx, hcy, 3.8 * s, 4.3 * s * ASPECT)
        jaw = Canvas.ellipse(*P(hu + 1.6, hv + 1.8), 2.0 * s, 1.8 * s * ASPECT)
        neckm = limb(nu, nv, hu, hv, 1.3, 1.3)
        parts.append((head | jaw | neckm, 'skin'))
        # hair: a red mop over the crown and the back, a forelock, a tuft behind
        hairy = (YY + 0.5 < hcy - 0.6 * s * ASPECT) | (face * (XX + 0.5 - hcx) < -0.6 * s)
        hair = (Canvas.ellipse(hcx - face * 0.5 * s, hcy - 0.5 * s * ASPECT, 3.8 * s, 4.0 * s * ASPECT) & hairy &
                (YY + 0.5 < hcy + 2.2 * s * ASPECT))
        sweep = p['cape'] * 0.06
        hair |= Canvas.poly([P(hu - 1, hv - 3.5), P(hu - 5.5 - sweep, hv - 3.5 - sweep * 0.5),
                             P(hu - 4.5 - sweep * 0.6, hv - 1.5), P(hu - 2.5, hv)])
        hair |= Canvas.poly([P(hu + 0.5, hv - 3.8), P(hu + 4.2, hv - 2.6), P(hu + 1.6, hv - 1.8)])
        parts.append((hair, 'helm'))

        # front arm and the sword
        if p['sword'] is not None:
            hu2, hv2 = af[2]
            tip = ang(p['sword'], 13, hu2, hv2)
            pommel = ang(p['sword'] + 180, 1.8, hu2, hv2)
            ga = ang(p['sword'] + 90, 2.4, *ang(p['sword'], 1.4, hu2, hv2))
            gb = ang(p['sword'] - 90, 2.4, *ang(p['sword'], 1.4, hu2, hv2))
            base = ang(p['sword'], 1.4, hu2, hv2)
            parts.append((limb(*base, *tip, 0.9, 0.35), 'blade'))
            parts.append((limb(*pommel, *base, 0.7, 0.7) | limb(*ga, *gb, 0.6, 0.6), 'cape'))
        parts += arm_parts(af, 'f')

        # ---- silhouette + ink
        sil = np.zeros((H, W), bool)
        for m, _ in parts:
            sil |= m
        if outline:
            cv.outline(sil, self.col['ink'])
        if rim:
            # backlight: the ink line on the sides towards the light becomes light
            col, sides = rim
            ring = np.zeros((H, W), bool)
            if 't' in sides:
                ring |= ~sil & np.roll(sil, -1, 0)
            if 'l' in sides:
                ring |= ~sil & np.roll(sil, -1, 1)
            if 'r' in sides:
                ring |= ~sil & np.roll(sil, 1, 1)
            if 'b' in sides:
                ring |= ~sil & np.roll(sil, 1, 0)
            cv.px[ring] = NAMES[col]

        drawn = np.zeros((H, W), bool)
        under = np.full((H, W), 255, np.uint8)
        for m, c in parts:
            ci = NAMES[self.col[c]]
            e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
            cv.cel_fill(m, self.col[c])
            same = e & drawn & (under == ci)
            cv.px[same] = NAMES[self.col['ink']]
            under[m] = ci
            under[same] = 254
            drawn |= m

        # ---- inner lines: separate overlapping near limbs from the body
        def edge(mask):
            return mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) &
                            np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
        inkc = NAMES[self.col['ink']]
        near_leg = parts[-1 - 0][0]
        for m, c in parts:
            pass
        lf_thigh = limb(*lf[0], *lf[1], 2.3, 1.8) | limb(*lf[1], *lf[2], 1.8, 1.4)
        cv.px[edge(lf_thigh) & tor & (YY > P(0, 1.5)[1])] = inkc
        af_all = limb(*af[0], *af[1], 1.9, 1.6) | limb(*af[1], *af[2], 1.4, 1.2)
        cv.px[edge(af_all) & (tor | cape | head)] = inkc

        # belt
        bu = np.arange(-2.4, 2.5, 0.4)
        for u in bu:
            x, y = P(u, -1.2)
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H and tor[yi, xi]:
                cv.px[yi, xi] = NAMES['Y']

        # face: eye with a brow, nose, mouth
        ex, ey = P(hu + 1.7, hv - 0.2)
        cv.plot(ex, ey, self.col['ink'])
        if p['brow'] == 'brave':
            cv.plot(ex - face, ey - 1, self.col['helm'])
        elif p['brow'] == 'scared':
            cv.plot(ex, ey - 1, self.col['helm'])
        mx, my = P(hu + 2.3, hv + 2.0)
        if p['mouth'] == 'open':
            cv.plot(mx, my, 'R')
        elif p['mouth'] == 'yell':
            cv.plot(mx, my, 'R')
            cv.plot(mx, my + 1, 'R')
            cv.plot(mx + face, my, 'R')
        return sil
