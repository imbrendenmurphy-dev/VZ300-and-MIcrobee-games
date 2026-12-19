"""The hero as a 3D cel puppet, and a camera to see him (and the rooms) from anywhere.

The poses are the same joint angles as hero.py (lean, sh_f, el_f, hip_f, kn_f, ..., cape, sword, head),
measured in the plane he faces.  He stands at a point in the world, facing `yaw` degrees:
0 = towards +x (screen right, the old side view), 90 = towards the camera, 180 = left, 270 = away.

World: x right, y up, z away into the picture.  Units are the rig's (he is about 27 tall).
The camera sits at `pos`, turned `yaw` degrees about y (positive looks to the right) and `pitch` degrees
(positive looks down), with `f` pixels per unit at a distance of 1.
"""
import math
import numpy as np
from core import Canvas, ASPECT, W, H, NAMES, XX, YY, quad_mask

V = lambda *a: np.array(a, float)
UP = V(0, 1, 0)


class Cam:
    def __init__(self, pos=(0, 14, -60), yaw=0.0, pitch=0.0, f=90.0, cx=W / 2, cy=H / 2):
        self.pos, self.yaw, self.pitch, self.f, self.cx, self.cy = V(*pos), yaw, pitch, f, cx, cy
        a, b = math.radians(yaw), math.radians(pitch)
        ry = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        rx = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
        self.R = rx @ ry

    def look_at(self, target):
        """aim the camera at a world point (keeps pos and f)"""
        d = V(*target) - self.pos
        yaw = math.degrees(math.atan2(d[0], d[2]))
        pitch = math.degrees(math.atan2(-d[1], math.hypot(d[0], d[2])))
        return Cam(self.pos, yaw, pitch, self.f, self.cx, self.cy)

    def cam(self, p):
        return self.R @ (V(*p) - self.pos)

    def proj(self, p):
        """world point -> (screen x, screen y, depth)"""
        x, y, z = self.cam(p)
        z = max(z, 0.05)
        return self.cx + self.f * x / z, self.cy - self.f * y / z * ASPECT, z

    def scale(self, p):
        return self.f / max(self.cam(p)[2], 0.05)

    # ---- drawing in the world
    def poly(self, pts, near=0.5):
        """a flat polygon in the world, clipped at the near plane -> mask"""
        cs = [self.cam(p) for p in pts]
        out = []
        for i in range(len(cs)):
            a, b = cs[i], cs[(i + 1) % len(cs)]
            if a[2] >= near:
                out.append(a)
            if (a[2] >= near) != (b[2] >= near):
                t = (near - a[2]) / (b[2] - a[2])
                out.append(a + t * (b - a))
        if len(out) < 3:
            return np.zeros((H, W), bool)
        return Canvas.poly([(self.cx + self.f * x / z, self.cy - self.f * y / z * ASPECT) for x, y, z in out])

    def many(self, P):
        """(N,3) world points -> screen x, y, depth arrays"""
        c = (np.asarray(P, float) - self.pos) @ self.R.T
        z = np.maximum(c[:, 2], 0.05)
        return self.cx + self.f * c[:, 0] / z, self.cy - self.f * c[:, 1] / z * ASPECT, c[:, 2]

    def line_xy(self, a, b, n=None):
        a, b = V(*a), V(*b)
        if n is None:
            pa, pb = self.proj(a), self.proj(b)
            n = int(min(400, max(abs(pa[0] - pb[0]), abs(pa[1] - pb[1]), 2))) + 1
            if self.cam(a)[2] < 0.5 or self.cam(b)[2] < 0.5:
                n = 400
        t = np.linspace(0, 1, n)[:, None]
        x, y, z = self.many(a + t * (b - a))
        ok = z > 0.5
        return x[ok], y[ok]

    def line(self, a, b, n=None):
        """a 3D line as a list of screen points"""
        x, y = self.line_xy(a, b, n)
        return list(zip(x, y))

    def draw_line(self, cv, a, b, colour, mask=None, every=1):
        x, y = self.line_xy(a, b)
        xi, yi = x.astype(int), y.astype(int)
        ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        xi, yi = xi[ok][::every], yi[ok][::every]
        if mask is not None:
            keep = mask[yi, xi]
            xi, yi = xi[keep], yi[keep]
        cv.px[yi, xi] = NAMES[colour]

    def capsule(self, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1
        xa, ya, za = self.proj(a)
        xb, yb, zb = self.proj(b)
        if za < 0.5 or zb < 0.5:
            return np.zeros((H, W), bool)
        return Canvas.capsule(xa, ya, xb, yb, self.f * r0 / za, self.f * r1 / zb)

    def ball(self, c, r):
        x, y, z = self.proj(c)
        if z < 0.5:
            return np.zeros((H, W), bool)
        return Canvas.ellipse(x, y, self.f * r / z)

    def depth_field(self, plane_pt, plane_n):
        """per-pixel distance along the view ray to a plane (for fog and light falloff on floors and walls)"""
        rx = (XX + 0.5 - self.cx) / self.f
        ry = -(YY + 0.5 - self.cy) / (self.f * ASPECT)
        d = np.stack([rx, ry, np.ones_like(rx)], -1) @ self.R          # ray directions in the world
        n = V(*plane_n)
        den = d @ n
        t = ((V(*plane_pt) - self.pos) @ n) / np.where(np.abs(den) < 1e-6, 1e-6, den)
        return np.where(t > 0, t, 1e9), d * t[..., None] + self.pos


DEFAULT = dict(lean=0, head=0, sh_f=10, el_f=20, sh_b=-10, el_b=20, hip_f=10, kn_f=-10, hip_b=-10, kn_b=-10,
               cape=30, sword=None, mouth='shut', brow='brave', spread=0)

LAST = {}          # where the last hero's hands and head were (world), for what he holds

COL = dict(skin='Y', tunic='G', legs='R', boots='B', hair='R', cape='R', ink='B', blade='Y', hilt='R')


def hero(cv, cam, pos, pose=None, yaw=0.0, s=1.0, rim=None, outline=True, extra=None, col=None):
    """Draw the hero with his hips at world point `pos`, facing `yaw`.  Returns his silhouette.
    `spread` (degrees) swings both arms out sideways (a flail, arms wide).  `extra(add)` may add parts:
    add(mask, colour, depth)."""
    p = dict(DEFAULT)
    if pose:
        p.update(pose)
    c = dict(COL)
    if col:
        c.update(col)
    pos = V(*pos)
    t = math.radians(yaw)
    fw = V(math.cos(t), 0, -math.sin(t))         # forward
    lat = V(math.sin(t), 0, math.cos(t))         # his left at yaw 0 is away from the camera: the far side

    def d(a):                                    # a sagittal angle -> a direction
        r = math.radians(a)
        return math.sin(r) * fw - math.cos(r) * UP

    P = lambda u: pos + u * s
    lean = p['lean']
    S = d(180 - lean) * 9
    N = d(180 - lean) * 10.5
    parts = []

    def add(mask, colour, depth):
        parts.append((depth, mask, colour))

    def cap(a, b, r0, r1, colour):
        a, b = P(a), P(b)
        add(cam.capsule(a, b, r0 * s, r1 * s), colour, cam.cam((a + b) / 2)[2])

    def ball(cn, r, colour, bias=0.0):
        cn = P(cn)
        add(cam.ball(cn, r * s), colour, cam.cam(cn)[2] + bias)

    sp = math.radians(p['spread'])

    def arm(sh, el, side):
        a0 = S + lat * 2.6 * side + UP * (-0.5)
        def dd(a):
            v = d(a)
            return v * math.cos(sp) + lat * side * math.sin(sp) * abs(math.sin(math.radians(a)) + 0.6)
        e = a0 + dd(sh) * 6.0
        h = e + dd(sh + el) * 5.5
        return a0, e, h

    def leg(hip, kn, side):
        a0 = lat * 1.6 * side
        k = a0 + d(hip) * 8
        f = k + d(hip + kn) * 8
        return a0, k, f

    near, far = -1, 1
    for side, (sh, el), (hp, kn) in ((far, (p['sh_b'], p['el_b']), (p['hip_b'], p['kn_b'])),
                                     (near, (p['sh_f'], p['el_f']), (p['hip_f'], p['kn_f']))):
        a0, e, h = arm(sh, el, side)
        cap(a0, e, 1.9, 1.6, 'tunic')
        cap(e, h, 1.4, 1.2, 'skin')
        ball(h, 1.6, 'skin')
        l0, k, f = leg(hp, kn, side)
        cap(l0, k, 2.3, 1.8, 'legs')
        cap(k, f, 1.8, 1.4, 'legs')
        cap(k * 0.4 + f * 0.6, f, 1.9, 1.7, 'boots')
        cap(f, f + fw * 2.8 + UP * -0.4, 1.7, 1.3, 'boots')
        LAST['hand' if side == near else 'hand_b'] = P(h)
        LAST['head'] = P(N + d(180 - lean) * 3.5)
        if side == near and p['sword'] is not None:
            tip = h + d(p['sword']) * 13
            base = h + d(p['sword']) * 1.4
            cap(base, tip, 0.9, 0.35, 'blade')
            cap(base + lat * 2.4, base - lat * 2.4, 0.6, 0.6, 'hilt')
    # torso: a chest of two halves (wide from the front, narrower from the side), a waist, a short skirt
    for side in (-1, 1):
        cap(UP * 1.0 + lat * 1.0 * side, S + lat * 1.3 * side + UP * -0.6, 2.2, 2.6, 'tunic')
    cap(V(0, 0, 0), UP * 0.8, 3.6, 3.2, 'tunic')
    # the cape: from the shoulders, streaming back
    ca = math.radians(p['cape'])
    back = -fw * math.sin(ca) - UP * math.cos(ca)
    bil = 2.5 + 3.5 * math.sin(ca)                         # the cloth billows: its middle is pushed back
    sh0, sh1 = P(S + lat * 2.4 + UP * 0.3 - fw * 0.8), P(S - lat * 2.4 + UP * 0.3 - fw * 0.8)
    m0 = P(S + back * 8 - fw * bil + lat * 2.8)
    m1 = P(S + back * 8 - fw * bil - lat * 2.8)
    mc = P(S + back * 8 - fw * (bil + 1.5))
    tip0, tip1 = P(S + lat * 3.0 + back * 15 - fw * 1.0), P(S - lat * 3.0 + back * 15 - fw * 1.0)
    for quad in ([sh0, sh1, m1, m0], [m0, m1, tip1, tip0], [sh0, m0, mc], [sh1, m1, mc], [m0, mc, tip0], [m1, mc, tip1]):
        mid = sum(quad) / len(quad)
        add(cam.poly(quad), 'cape', cam.cam(mid)[2] + 0.6 * s)
    # head: skull, face, jaw, hair mass behind and over the top, a forelock
    hd = d(180 - lean - p['head'] * 0.4)
    Hc = N + hd * 4.2 + fw * 0.8
    cap(N, Hc, 1.3, 1.3, 'skin')
    ball(Hc, 3.8, 'skin')
    ball(Hc + fw * 1.1 - UP * 0.5, 3.1, 'skin', -0.01)
    ball(Hc + fw * 1.6 - UP * 1.9, 1.9, 'skin')
    ball(Hc + UP * 0.9 - fw * 0.8, 3.9, 'hair', 0.3 * s)
    ball(Hc + UP * 2.9 + fw * 1.4, 1.7, 'hair')
    if extra:
        extra(add)

    parts.sort(key=lambda q: -q[0])                        # far first
    sil = np.zeros((H, W), bool)
    for _, m, _ in parts:
        sil |= m
    if outline:
        cv.outline(sil, c['ink'])
    if rim:
        colr, sides = rim
        ring = np.zeros((H, W), bool)
        if 't' in sides: ring |= ~sil & np.roll(sil, -1, 0)
        if 'l' in sides: ring |= ~sil & np.roll(sil, -1, 1)
        if 'r' in sides: ring |= ~sil & np.roll(sil, 1, 1)
        if 'b' in sides: ring |= ~sil & np.roll(sil, 1, 0)
        cv.px[ring] = NAMES[colr]
    drawn = np.zeros((H, W), bool)
    under = np.full((H, W), 255, np.uint8)
    inkc = NAMES[c['ink']]
    for dep, m, colour in parts:
        ci = NAMES[c.get(colour, colour)]
        e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        cv.px[m] = ci
        line = e & drawn & (under != ci) & (under != 254) if colour not in ('skin', 'hair') else e & drawn & (under == ci)
        if colour in ('tunic', 'legs', 'boots') or colour == 'skin':
            line = e & drawn & (under != 255)
            line &= ~((under == ci) & (colour == 'tunic'))
        cv.px[line & (m.sum() > 6)] = inkc
        under[m] = ci
        drawn |= m

    # the face: features on the front of the head, drawn if they face the camera
    def feat(pt, normal):
        w = P(pt)
        to_cam = cam.pos - w
        return (to_cam @ normal) > 0.25 * np.linalg.norm(to_cam), cam.proj(w)
    scl = cam.scale(P(Hc)) * s
    for side in (-1, 1):
        en = fw * 0.85 + lat * side * 0.5
        en /= np.linalg.norm(en)
        vis, (ex, ey, _) = feat(Hc + fw * 3.2 + lat * side * 1.6 + UP * 0.3, en)
        if vis:
            cv.plot(ex, ey, c['ink'])
            if scl > 3.2:
                cv.plot(ex, ey + 1, c['ink'])
            by = -1 if p['brow'] == 'brave' else -2
            cv.plot(ex - side * (1 if p['brow'] == 'brave' else 0), ey + by, c['hair'])
    vis, (mx, my, _) = feat(Hc + fw * 3.0 - UP * 2.0, fw)
    if vis:
        if p['mouth'] == 'shut':
            if scl > 2.5:
                cv.plot(mx, my, 'R')
        else:
            cv.plot(mx, my, 'R')
            if p['mouth'] == 'yell':
                cv.plot(mx, my + 1, 'R')
                cv.plot(mx + 1, my, 'R')
                if scl > 3:
                    cv.px[Canvas.ellipse(mx, my + 0.5, 0.4 * scl, 0.6 * scl)] = NAMES['R']
    # the belt: gold studs round the waist where they face the camera
    for k in range(16):
        a = k * math.pi / 8
        n = fw * math.cos(a) + lat * math.sin(a)
        vis, (bx, by_, _) = feat(UP * 1.2 + n * 3.4, n)
        if vis and sil[int(np.clip(by_, 0, H - 1)), int(np.clip(bx, 0, W - 1))]:
            cv.plot(bx, by_, 'Y')
    return sil


def ground_y(pose, s=1.0):
    """how high his hips are above the floor in this pose (the lower foot touches y = 0)"""
    p = dict(DEFAULT)
    p.update(pose or {})
    lo = 0.0
    for hp, kn in ((p['hip_f'], p['kn_f']), (p['hip_b'], p['kn_b'])):
        a, b = math.radians(hp), math.radians(hp + kn)
        lo = max(lo, math.cos(a) * 8 + math.cos(b) * 8 + 1.7)
    return lo * s


# ====================================================================== rooms in depth
def stone_floor(cv, cam, x0, x1, z0, z1, y=0.0, size=6.0, colours=('R', 'B'), lit=None):
    """a flagstone floor: a filled quad with its joints drawn in perspective; `lit(dist)` -> 0..1 shades it"""
    m = cam.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
    dist, _ = cam.depth_field((0, y, 0), (0, 1, 0))
    _, hit = cam.depth_field((0, y, 0), (0, 1, 0))
    k = np.clip(lit(dist, hit), 0, 1) if lit else np.ones((H, W))
    cv.ramp(m, k, 'B' * 2 + 'R' * 2 + 'Y', steps=4) if colours == ('R', 'B') else cv.ramp(m, k, colours, steps=4)
    for x in np.arange(x0, x1 + 0.01, size):
        cam.draw_line(cv, (x, y, z0), (x, y, z1), 'B', m)
    zz = z0
    row = 0
    while zz <= z1:
        cam.draw_line(cv, (x0, y, zz), (x1, y, zz), 'B', m)
        zz += size * (0.8 + 0.2 * (row % 2))
        row += 1
    return m


def stone_wall(cv, cam, a, b, y0, y1, course=3.0, block=7.0, lit=None, seed=0):
    """a wall from world (x, z) a to b, floor y0 to top y1, with stone courses in perspective"""
    (ax, az), (bx, bz) = a, b
    m = cam.poly([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)])
    n = V(bz - az, 0, -(bx - ax))
    n /= np.linalg.norm(n) + 1e-9
    dist, hit = cam.depth_field((ax, y0, az), n)
    k = np.clip(lit(dist, hit), 0, 1) if lit else np.full((H, W), 0.6)
    cv.ramp(m, k, 'BBRRY', steps=4)
    L = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / L, (bz - az) / L
    yy = y0
    row = 0
    while yy <= y1:
        cam.draw_line(cv, (ax, yy, az), (bx, yy, bz), 'B', m)
        off = (row % 2) * block / 2 + (seed * 3.1) % block
        u = off
        while u < L:
            x, z = ax + ux * u, az + uz * u
            cam.draw_line(cv, (x, yy, z), (x, min(yy + course, y1), z), 'B', m)
            u += block * (0.8 + 0.4 * ((row * 7 + int(u)) % 3) / 2)
        yy += course
        row += 1
    return m
