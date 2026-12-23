"""A small solid-polygon renderer that draws straight into the VZ's 128 x 64 picture: 4 colours, no black, pixels 2 wide by 3 high.

Every polygon has a ramp of colours from shadow to light ('BRY'); the light on it picks a place in the ramp, and between two
colours there are quarter, half and three-quarter dithers only (the WYRMHOLD rule: finer ones turn to stripes on tall pixels).
"""
import math
import numpy as np
W, H = 128, 64
ASP = 2 / 3.0
#            colour set 0: green yellow blue red      set 1: buff cyan magenta orange
IDX = dict(G=0, Y=1, B=2, R=3, W=0, C=1, M=2, O=3)
YY, XX = np.mgrid[0:H, 0:W]
XC, YC = XX + .5, YY + .5
DOT = (XX - 2 * YY) % 4 == 0
CHK = (XX + YY) % 2 == 0
INV = ~((XX - 2 * YY) % 4 == 2)
DITH = np.stack([np.zeros((H, W), bool), DOT, CHK, INV, np.ones((H, W), bool)])


def ramp(level, stops):
    """level 0-1 (number or array) -> (colour a, colour b, quarter 0-4)"""
    n = len(stops) - 1
    if n == 0:
        z = np.zeros(np.shape(level), int); return z + IDX[stops], z + IDX[stops], z
    f = np.clip(level, 0, .9999) * n; s = f.astype(int) if isinstance(f, np.ndarray) else int(f)
    q = np.rint((f - s) * 4).astype(int) if isinstance(f, np.ndarray) else int(round((f - s) * 4))
    c = np.array([IDX[x] for x in stops]); return c[s], c[np.minimum(s + 1, n)], q


class Pic:
    def __init__(p, fill='B', css=0):
        p.a = np.full((H, W), IDX[fill], np.uint8); p.z = np.zeros((H, W)); p.css = np.full(H, css, np.uint8); p.y1 = H

    def paint(p, mask, level, stops):
        a, b, q = ramp(level, stops)
        if np.ndim(q): sel = np.take_along_axis(DITH, q[None], 0)[0]; p.a[mask] = np.where(sel, b, a)[mask]
        else: p.a[mask] = np.where(DITH[q], b, a)[mask]

    def dot(p, x, y, c):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < W and 0 <= y < p.y1: p.a[y, x] = IDX[c]

    def line(p, x0, y0, x1, y1, c, w=1.0, w1=None, z=None):
        """a tapering stroke, widths in dots"""
        w1 = w if w1 is None else w1
        dx, dy = x1 - x0, (y1 - y0) / ASP; L = dx * dx + dy * dy + 1e-9
        t = np.clip(((XC - x0) * dx + (YC - y0) / ASP * dy) / L, 0, 1)
        d = np.hypot(XC - x0 - t * dx, (YC - y0) / ASP - t * dy); m = d <= np.maximum(.72, (w + (w1 - w) * t) / 2); m[p.y1:] = False
        if z is not None: m &= p.z < z
        p.a[m] = IDX[c]

    def disc(p, cx, cy, r, c, z=None):
        m = np.hypot(XC - cx, (YC - cy) / ASP) <= r; m[p.y1:] = False
        if z is not None: m &= p.z < z
        p.a[m] = IDX[c]

    def rect(p, x0, y0, x1, y1, c): p.a[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = IDX[c]

    def art(p, rows, x, y, key=None):
        """rows of letters, '.' is clear"""
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in '. ': continue
                c = key.get(c, c) if key else c
                if 0 <= x + i < W and 0 <= y + j < H and c in IDX: p.a[y + j, x + i] = IDX[c]


def rot(yaw=0, pitch=0, roll=0):
    """degrees; +x right, +y up, +z ahead.  yaw turns right, pitch nose up, roll right side down"""
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    P = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
    R = np.array([[math.cos(c), math.sin(c), 0], [-math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ P @ R


class Cam:
    def __init__(c, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, fov=74, cy=26, look=None):
        c.p = np.array(pos, float)
        if look is not None:
            d = np.array(look, float) - c.p; yaw = math.degrees(math.atan2(d[0], d[2])); pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
        c.R = rot(yaw, pitch, roll); c.f = 64 / math.tan(math.radians(fov / 2)); c.cx, c.cy = 64., cy

    def to(c, v): return (np.asarray(v, float) - c.p) @ c.R

    def pt(c, v):
        """-> x, y, distance (None behind)"""
        q = c.to(v)
        if q[2] < .05: return None
        return c.cx + c.f * q[0] / q[2], c.cy - c.f * ASP * q[1] / q[2], q[2]

    def dirpt(c, d):
        q = np.asarray(d, float) @ c.R
        if q[2] < .05: return None
        return c.cx + c.f * q[0] / q[2], c.cy - c.f * ASP * q[1] / q[2]


class Mesh:
    """faces: (corner numbers, ramp, extra light); drawn from both sides unless closed"""
    def __init__(m): m.v = []; m.f = []
    def face(m, pts, mat, lift=0.0, two=True):
        n = len(m.v); m.v += [tuple(map(float, q)) for q in pts]; m.f.append((list(range(n, n + len(pts))), mat, lift, two)); return m
    def box(m, x0, y0, z0, x1, y1, z1, mat, lift=0, top=None, skip=''):
        a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
        q = lambda *p: m.face(p, mat, lift, False)
        if 'n' not in skip: q((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))
        if 'f' not in skip: q((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        if 'l' not in skip: q((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))
        if 'r' not in skip: q((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))
        if 't' not in skip: m.face([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], top or mat, lift, False)
        if 'b' not in skip: q((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
        return m
    def tube(m, z0, r0, z1, r1, n, mat, x=0, y=0, lift=0, cap=None, sq=1.0):
        P = lambda z, r: [(x + r * math.cos(2 * math.pi * (i + .5) / n), y + r * sq * math.sin(2 * math.pi * (i + .5) / n), z) for i in range(n)]
        A, B = P(z0, r0), P(z1, r1)
        for i in range(n): j = (i + 1) % n; m.face([A[i], A[j], B[j], B[i]], mat, lift)
        if cap: m.face(A, cap, .5); m.face(B, cap, .5)
        return m
    def mirror(m):
        k = len(m.f); 
        for f, mat, l, two in m.f[:k]: m.face([(-m.v[i][0], m.v[i][1], m.v[i][2]) for i in f][::-1], mat, l, two)
        return m
    def build(m): m.V = np.array(m.v); return m


SUN = np.array([-.5, .75, -.45]); SUN = SUN / np.linalg.norm(SUN)


def draw(p, cam, mesh, pos=(0, 0, 0), R=None, scale=1.0, sun=SUN, amb=.18, fog=None, key=None, flat=0, swap=None):
    """fog = (near, far): the light falls away between the two.  flat: distance past which shades snap to solid colours"""
    V = mesh.V * scale
    if R is not None: V = V @ R.T
    V = V + np.asarray(pos, float); C = (V - cam.p) @ cam.R
    if C[:, 2].max() < .1: return
    NEAR = .12
    for idx, mat, lift, two in mesh.f:
        c = C[idx]
        zz = c[:, 2]
        if zz.max() < NEAR: continue
        w = V[idx]; n = np.cross(w[1] - w[0], w[2] - w[0]); ln = math.sqrt(n @ n)
        if ln < 1e-9: continue
        n = n / ln; away = n @ (cam.p - w[0])
        if away < 0:
            if not two: continue
            n = -n
        if zz.min() < NEAR:
            out = []
            for i in range(len(c)):
                a, b = c[i - 1], c[i]
                if (a[2] >= NEAR) != (b[2] >= NEAR): t = (NEAR - a[2]) / (b[2] - a[2]); out.append(a + (b - a) * t)
                if b[2] >= NEAR: out.append(b)
            if len(out) < 3: continue
            c = np.array(out); zz = c[:, 2]
        iz = 1 / zz; sx = cam.cx + cam.f * c[:, 0] * iz; sy = cam.cy - cam.f * ASP * c[:, 1] * iz
        x0, x1 = max(0, int(sx.min())), min(W, int(sx.max()) + 2); y0, y1 = max(0, int(sy.min())), min(p.y1, int(sy.max()) + 2)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = XC[y0:y1, x0:x1], YC[y0:y1, x0:x1]; area = 0; k = len(sx)
        for i in range(k): area += sx[i - 1] * sy[i] - sx[i] * sy[i - 1]
        if abs(area) < 1e-6: continue
        s = 1 if area > 0 else -1; ok = np.ones(X.shape, bool)
        for i in range(k):
            ex, ey = sx[i] - sx[i - 1], sy[i] - sy[i - 1]
            ok &= s * (ex * (Y - sy[i - 1]) - ey * (X - sx[i - 1])) >= -1e-9
        if not ok.any(): continue
        # 1/z is a plane on the screen
        nx, ny, nz = np.cross(c[1] - c[0], c[2] - c[0]); d = nx * c[0][0] + ny * c[0][1] + nz * c[0][2]
        if abs(d) < 1e-9: continue
        Z = (nx * (X - cam.cx) / cam.f - ny * (Y - cam.cy) / (cam.f * ASP) + nz) / d
        ok &= Z > p.z[y0:y1, x0:x1]
        if not ok.any(): continue
        l = amb + (1 - amb) * max(0, float(n @ sun)) + lift; dist = float(zz.mean())
        if fog: l *= min(1, max(0, (fog[1] - dist) / (fog[1] - fog[0])))
        if swap: mat = swap.get(mat, mat)
        if flat and dist > flat and len(mat) > 1: m_ = len(mat) - 1; l = round(min(1, l) * m_) / m_
        a, b, q = ramp(min(.9999, max(0, l)), mat)
        sub = p.a[y0:y1, x0:x1]; col = np.where(DITH[q][y0:y1, x0:x1], b, a); sub[ok] = col[ok]; p.z[y0:y1, x0:x1][ok] = Z[ok]


# ---------------------------------------------------------------- skies
def stardirs(n, seed=1):
    r = np.random.default_rng(seed); d = r.normal(0, 1, (n, 3)); return d / np.linalg.norm(d, axis=1)[:, None]


STARS = stardirs(900, 5)


def stars(p, cam, cols='YG', keep=1.0, big=.12):
    q = STARS @ cam.R; ok = q[:, 2] > .2
    x = cam.cx + cam.f * q[:, 0] / np.where(ok, q[:, 2], 1); y = cam.cy - cam.f * ASP * q[:, 1] / np.where(ok, q[:, 2], 1)
    for i in np.nonzero(ok & (x >= 0) & (x < W) & (y >= 0) & (y < p.y1))[0]:
        if (i * 37 % 100) / 100 < keep and p.z[int(y[i]), int(x[i])] == 0: p.a[int(y[i]), int(x[i])] = IDX[cols[i % len(cols)]]


class Dust:
    """specks close by that stream past: they tell the eye how fast we go"""
    def __init__(d, n=70, box=(40, 26, 60), seed=3): r = np.random.default_rng(seed); d.b = np.array(box, float); d.q = r.uniform(0, 1, (n, 3)) * d.b
    def draw(d, p, cam, vel, cols='Y', w=1.0):
        q = (d.q - cam.p) % d.b - d.b / 2 + cam.p; vel = np.asarray(vel, float)
        for i, v in enumerate(q):
            a, b = cam.pt(v), cam.pt(v + vel)
            if a and b and a[2] > 1 and (abs(a[0] - 64) < 90): p.line(a[0], a[1], b[0], b[1], cols[i % len(cols)], .5)


def sphere(p, cam, pos, r, stops, sun=SUN, amb=0.0, tex=None, gain=1.0, put_z=True):
    """a planet: exact outline, lit per dot.  tex(n) -> added light, or an array of ramps' choice"""
    c = cam.to(pos)
    dx = (XC - cam.cx) / cam.f; dy = -(YC - cam.cy) / (cam.f * ASP); L = np.sqrt(dx * dx + dy * dy + 1)
    D = np.stack([dx / L, dy / L, 1 / L], -1); b = D @ c; q = b * b - (c @ c - r * r); m = (q > 0) & (b > 0); m[p.y1:] = False
    if not m.any(): return m
    t = b - np.sqrt(np.maximum(q, 0)); hit = D * t[..., None]; n = (hit - c) / r; nw = n @ cam.R.T
    l = amb + np.maximum(0, nw @ (sun / np.linalg.norm(sun))) * gain
    if tex is not None: l = l + tex(nw, l)
    m &= p.z < 1 / np.maximum(.01, t * D[..., 2]); p.paint(m, np.clip(l, 0, 1), stops)
    if put_z: p.z[m] = (1 / np.maximum(.01, t * D[..., 2]))[m]
    return m


def boom(p, x, y, r, k, seed=0, cols='YYRB', z=None):
    """an explosion: r its full size in dots, k 0-1 its life"""
    if k < 0 or k >= 1: return
    rr = r * (1 - (1 - k) ** 2.4); a = np.arctan2((YC - y) / ASP, XC - x); d = np.hypot(XC - x, (YC - y) / ASP); s = seed * 1.7
    wob = 1 + .22 * np.sin(a * 5 + s) + .16 * np.sin(a * 9 + s * 2.3) + .1 * np.sin(a * 14 - s)
    e = d / np.maximum(.6, rr * wob); hole = d / np.maximum(.01, rr * wob * max(0, (k - .35) / .65) * 1.05)
    m = (e < 1) & (hole > 1); m[p.y1:] = False
    if z is not None: m &= p.z < z
    lv = np.clip(1.15 - e * .55 - k * .75, 0, 1); p.paint(m, lv, cols[::-1])
    g = np.random.default_rng(seed + 9)
    for i in range(int(4 + r / 2)):
        q = g.uniform(0, 6.283); v = g.uniform(.6, 1.5) * r * (1 - (1 - k) ** 1.8); xx, yy = x + math.cos(q) * v, y + math.sin(q) * v * ASP
        if k < .9: p.dot(xx, yy, cols[0] if (i + int(k * 20)) % 3 else cols[2]); 
        if r > 9 and k < .6: p.dot(xx + 1, yy, cols[0])


def pack(a): return ((a[:, 0::4] << 6) | (a[:, 1::4] << 4) | (a[:, 2::4] << 2) | a[:, 3::4]).astype(np.uint8).tobytes()
PAL = np.array([[(0x30, 0xD2, 0x00), (0xC1, 0xE5, 0x00), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)],
                [(0xBF, 0xC8, 0xAD), (0x41, 0xAF, 0x71), (0xC8, 0x4E, 0xF0), (0xD4, 0x7F, 0x00)]], np.uint8)


def rgb(a, css, s=2):
    """-> picture at s x (each dot 2 wide, 3 high)"""
    i = PAL[np.asarray(css)[:, None].repeat(W, 1), a]; return i.repeat(3 * s, 0).repeat(2 * s, 1)
