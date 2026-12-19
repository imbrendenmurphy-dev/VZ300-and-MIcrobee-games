"""Rooms built in 3D, seen through rig3d's camera from anywhere.

The crusher hall: a stone corridor along +z, 28 wide, 44 high.  The block hangs in the ceiling over
z 30..60 and drops as `crush` goes 0..1.  An archway in the right wall at z 44..56 is the way out.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', 'mockup'), os.path.join(HERE, '..', '..', 'mockup')) if os.path.isdir(p)))
from core import Canvas, W, H, NAMES, XX, YY, ASPECT, quad_mask
import rig3d as R
import cast

lerp = lambda a, b, k: a + (b - a) * k

HALL_W, HALL_H = 14.0, 44.0
BLOCK = (30.0, 60.0)            # its z extent
ARCH = (44.0, 56.0, 24.0)       # z0, z1, height of the side arch (right wall)
TORCHES = [(-13.0, 26.0, 8.0), (13.0, 26.0, 24.0), (-13.0, 26.0, 74.0), (13.0, 26.0, 96.0)]


def torch_light(d, hit, falloff=38.0, fog=150.0, ambient=0.3):
    k = np.zeros(d.shape)
    for tx, ty, tz in TORCHES:
        r = np.sqrt((hit[..., 0] - tx) ** 2 + (hit[..., 1] - ty) ** 2 * 1.4 + (hit[..., 2] - tz) ** 2)
        k = np.maximum(k, 1.05 - r / falloff)
    return np.clip(np.maximum(k, ambient), 0, 1) * np.clip(1.2 - d / fog, 0, 1)


def _plot_in(cv, pts, mask, colour):
    if not len(pts):
        return
    a = np.array(pts)
    ok = (a[:, 0] >= 0) & (a[:, 0] < W) & (a[:, 1] >= 0) & (a[:, 1] < H)
    xi, yi = a[ok, 0].astype(int), a[ok, 1].astype(int)
    keep = mask[yi, xi]
    cv.px[yi[keep], xi[keep]] = NAMES[colour]


def block_y(crush):
    """the bottom of the block"""
    return HALL_H - 1 - (HALL_H - 1) * crush


def hall(cam, t=0, crush=0.0, flash=0, dust=0.0, chains=True, shadow=True, right_wall=True):
    cv = Canvas('B')
    z0, z1 = -30.0, 140.0
    lit = lambda d, h: torch_light(d, h)
    # floor, ceiling, walls (the right wall in three pieces round the arch)
    R.stone_floor(cv, cam, -HALL_W, HALL_W, z0, z1, lit=lit)
    ceil = cam.poly([(-HALL_W, HALL_H, z0), (HALL_W, HALL_H, z0), (HALL_W, HALL_H, z1), (-HALL_W, HALL_H, z1)])
    dist, hit = cam.depth_field((0, HALL_H, 0), (0, -1, 0))
    cv.ramp(ceil, torch_light(dist, hit) * 0.6, 'BBR', steps=4)
    for z in np.arange(z0, z1, 12.0):                                        # beams
        _plot_in(cv, cam.line((-HALL_W, HALL_H, z), (HALL_W, HALL_H, z)), ceil, 'B')
    R.stone_wall(cv, cam, (-HALL_W, z1), (-HALL_W, z0), 0, HALL_H, lit=lit)
    a0, a1, ah = ARCH
    if not right_wall:
        return cv
    R.stone_wall(cv, cam, (HALL_W, z0), (HALL_W, a0), 0, HALL_H, lit=lit, seed=2)
    R.stone_wall(cv, cam, (HALL_W, a1), (HALL_W, z1), 0, HALL_H, lit=lit, seed=3)
    R.stone_wall(cv, cam, (HALL_W, a0), (HALL_W, a1), ah, HALL_H, lit=lit, seed=4)
    # the arch: a dark way through, its curved top, a green glimmer when it is the way to go
    am = cam.poly([(HALL_W, 0, a0), (HALL_W, 0, a1), (HALL_W, ah - 4, a1), (HALL_W, ah, (a0 + a1) / 2), (HALL_W, ah - 4, a0)])
    cv.px[am] = NAMES['B']
    for x, y in cam.line((HALL_W, ah - 4, a0), (HALL_W, ah, (a0 + a1) / 2)) + cam.line((HALL_W, ah, (a0 + a1) / 2), (HALL_W, ah - 4, a1)):
        cv.plot(x, y, 'R')
    if flash:
        edge = am & ~(np.roll(am, 1, 0) & np.roll(am, -1, 0) & np.roll(am, 1, 1) & np.roll(am, -1, 1))
        cv.px[edge] = NAMES['G' if flash == 1 else 'Y']
        cv.px[am & quad_mask(np.full((H, W), 1), t % 2, 0)] = NAMES['G']
    # torches
    for tx, ty, tz in TORCHES:
        x, y, z = cam.proj((tx, ty, tz))
        if z > 1:
            r = max(0.8, cam.f * 1.2 / z)
            cv.px[Canvas.ellipse(x, y - r * 0.6 + (t % 3 == 0) * 0.5, r, r * 1.2)] = NAMES['Y']
            cv.px[Canvas.ellipse(x, y + r * 0.8, r * 0.6, r * 0.8)] = NAMES['R']
    # the block's shadow on the floor grows as it falls
    if shadow and crush > 0.05:
        sh = cam.poly([(-HALL_W, 0.01, BLOCK[0]), (HALL_W, 0.01, BLOCK[0]), (HALL_W, 0.01, BLOCK[1]), (-HALL_W, 0.01, BLOCK[1])])
        cv.px[sh & quad_mask(np.full((H, W), min(4, int(1 + crush * 4))))] = NAMES['B']
    return cv


def block(cv, cam, crush, t=0, chains=True, dust=0.0):
    """the crusher: a stone box, drawn face by face where the faces look at the camera"""
    by = block_y(crush)
    top = by + 20
    xs, (za, zb) = (-HALL_W + 0.3, HALL_W - 0.3), BLOCK
    C = cam.pos
    faces = []
    if C[1] < by:                                                     # the underside, seen from below
        faces.append(([(xs[0], by, za), (xs[1], by, za), (xs[1], by, zb), (xs[0], by, zb)], 'under'))
    if C[2] < za:
        faces.append(([(xs[0], by, za), (xs[1], by, za), (xs[1], top, za), (xs[0], top, za)], 'front'))
    if C[2] > zb:
        faces.append(([(xs[0], by, zb), (xs[1], by, zb), (xs[1], top, zb), (xs[0], top, zb)], 'front'))
    allm = np.zeros((H, W), bool)
    for pts, kind in faces:
        m = cam.poly(pts)
        allm |= m
        if kind == 'under':
            cv.px[m] = NAMES['R']
            cv.px[m & quad_mask(np.full((H, W), 2))] = NAMES['B']
            for i in range(5):
                for j in range(4):
                    x, y, z = cam.proj((xs[0] + 3 + i * 5.5, by, za + 4 + j * 7.5))
                    if z > 1 and 0 <= x < W and 0 <= y < H and m[int(y), int(x)]:
                        cv.plot(x, y, 'Y')                            # iron studs
        else:
            cv.px[m] = NAMES['R']
            yy = by
            while yy < top:
                _plot_in(cv, cam.line((xs[0], yy, pts[0][2]), (xs[1], yy, pts[0][2])), m, 'B')
                yy += 4
            _plot_in(cv, cam.line((xs[0], by + 0.4, pts[0][2]), (xs[1], by + 0.4, pts[0][2])), m, 'Y')   # its lit edge
    cv.outline(allm, 'B')
    if chains:
        for cx_ in (-8.0, 8.0):
            for cz in (za + 4, zb - 4):
                for k, (x, y) in enumerate(cam.line((cx_, top, cz), (cx_, HALL_H + 10, cz))):
                    if k % 2 == 0:
                        cv.plot(x, y, 'Y')
    if dust > 0:
        rng = np.random.default_rng(int(round(t * 100)))
        for _ in range(int(40 * dust)):
            x, y, z = cam.proj((rng.uniform(-HALL_W, HALL_W), by - rng.uniform(0, 1) * (by + 1) * dust, rng.uniform(za - 4, zb + 4)))
            if z > 1:
                cv.plot(x, y, 'Y' if rng.random() < 0.3 else 'R')
    return allm


def passage(cv, cam, t=0, length=90.0):
    """the side way out of the hall, through the arch, along +x; drawn over a hall picture so that only
    the arch's opening still shows the hall behind"""
    a0, a1, ah = ARCH
    x0, x1 = HALL_W, HALL_W + length
    lamp = (x0 + 40, ah - 3, (a0 + a1) / 2)
    lit = lambda d, h: np.clip(1.1 - np.sqrt((h[..., 0] - lamp[0]) ** 2 + (h[..., 2] - lamp[2]) ** 2 * 2) / 40, 0, 1) * 0.9
    R.stone_floor(cv, cam, x0, x1, a0, a1, lit=lit, size=4.0)
    R.stone_wall(cv, cam, (x0, a0), (x1, a0), 0, ah, lit=lit, course=2.5, block=5, seed=5)
    R.stone_wall(cv, cam, (x1, a1), (x0, a1), 0, ah, lit=lit, course=2.5, block=5, seed=6)
    c = cam.poly([(x0, ah, a0), (x1, ah, a0), (x1, ah, a1), (x0, ah, a1)])
    cv.px[c] = NAMES['B']
    # the arch's frame, from this side
    for x, y in cam.line((x0, 0, a0), (x0, ah - 4, a0)) + cam.line((x0, ah - 4, a0), (x0, ah, (a0 + a1) / 2)) + \
            cam.line((x0, ah, (a0 + a1) / 2), (x0, ah - 4, a1)) + cam.line((x0, ah - 4, a1), (x0, 0, a1)):
        cv.plot(x, y, 'Y')
    x, y, z = cam.proj(lamp)
    if z > 1:
        r = max(0.8, cam.f * 1.0 / z)
        cv.px[Canvas.ellipse(x, y, r, r * 1.2)] = NAMES['Y']
    return cv


# ====================================================================== the cast and props, placed in depth
def place(cam, pt, heading=None):
    """a world point -> (screen x, screen y, pixels per world unit, which way a side-on drawing should face).
    `heading` is the world (dx, dz) the creature faces; its drawing faces +1 if that runs right on screen."""
    x, y, z = cam.proj(pt)
    k = cam.f / max(z, 0.05)
    face = 1
    if heading is not None:
        a = cam.proj((pt[0] + heading[0] * 4, pt[1], pt[2] + heading[1] * 4))
        face = 1 if a[0] >= x else -1
    return x, y, k, face, z


def billboard(cv, cam, pt, fn, size=1.0, heading=None, **kw):
    """draw a side-on cast painter (cast.wolf, cast.armour ...) at world point `pt` (its anchor), scaled by
    distance; returns its silhouette, or None when behind the camera"""
    x, y, k, face, z = place(cam, pt, heading)
    if z < 1.0 or k * size < 0.12:
        return None
    if heading is not None:
        kw['face'] = face
    return fn(cv, x, y, s=k * size, **kw)


def depth_of(cam, pt):
    return cam.cam(pt)[2]


def draw_sorted(cam, items):
    """items: (world point, callable) -> call them far to near"""
    for pt, f in sorted(items, key=lambda it: -depth_of(cam, it[0])):
        f()


def box(cv, cam, x0, x1, y0, y1, z0, z1, top='R', side='R', front='R', ink='B', lit_top='Y', outline=True, pattern=None):
    """a solid box: the faces that look at the camera, filled; returns its mask"""
    C = cam.pos
    faces = []
    if C[1] > y1: faces.append(([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], top))
    if C[1] < y0: faces.append(([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side))
    if C[2] < z0: faces.append(([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], front))
    if C[2] > z1: faces.append(([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], front))
    if C[0] < x0: faces.append(([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], side))
    if C[0] > x1: faces.append(([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side))
    allm = np.zeros((H, W), bool)
    for pts, col in faces:
        m = cam.poly(pts)
        if len(col) == 1:
            cv.px[m] = NAMES[col]
        else:
            cv.apply(m, col)
        allm |= m
        if outline:
            cv.outline(m, ink)
    if lit_top and C[1] > y1:
        for a, b in (((x0, y1, z0), (x1, y1, z0)), ((x0, y1, z1), (x1, y1, z1))):
            if (C[2] < z0) == (a[2] == z0):
                cam.draw_line(cv, a, b, lit_top, allm)
    return allm


def prism(cv, cam, cx, cz, r, y0, y1, n=10, side='RB4', top='B', ink='B', rim='Y', lightdir=(-1, 0.5)):
    """an upright n-sided column or basin: the facing sides shaded by a light from `lightdir`, then the top"""
    C = cam.pos
    allm = np.zeros((H, W), bool)
    angs = [2 * math.pi * i / n for i in range(n)]
    ld = np.array(lightdir, float); ld /= np.linalg.norm(ld)
    for i in range(n):
        a, b = angs[i], angs[(i + 1) % n]
        p0 = (cx + r * math.cos(a), cz + r * math.sin(a))
        p1 = (cx + r * math.cos(b), cz + r * math.sin(b))
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        nrm = (mid[0] - cx, mid[1] - cz)
        if (C[0] - mid[0]) * nrm[0] + (C[2] - mid[1]) * nrm[1] <= 0:
            continue
        m = cam.poly([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])])
        lam = (nrm[0] * ld[0] + nrm[1] * ld[1]) / r
        cv.apply(m, side if lam < 0.3 else ('RY4' if lam < 0.8 else 'RY8'))
        allm |= m
    if C[1] > y1:
        tm = cam.poly([(cx + r * math.cos(a), y1, cz + r * math.sin(a)) for a in angs])
        cv.px[tm] = NAMES[top[0]]
        if len(top) > 1:
            cv.apply(tm, top)
        allm |= tm
    cv.outline(allm, ink)
    return allm


# ====================================================================== outdoors
def sky(cv, cam, stops='BBRR', lo=-0.05, hi=0.35, stars=True, t=0):
    """the sky by elevation of each pixel's ray: `stops` from high to the horizon"""
    rx = (XX + 0.5 - cam.cx) / cam.f
    ry = -(YY + 0.5 - cam.cy) / (cam.f * ASPECT)
    d = np.stack([rx, ry, np.ones_like(rx)], -1) @ cam.R
    el = d[..., 1] / np.linalg.norm(d, axis=-1)
    k = np.clip((el - lo) / (hi - lo), 0, 1)
    cv.ramp(np.ones((H, W), bool), 1 - k, stops)
    if stars:
        rng = np.random.default_rng(5)
        for i in range(90):
            az, e = rng.uniform(-math.pi, math.pi), rng.uniform(0.12, 1.2)
            dd = np.array([math.sin(az) * math.cos(e), math.sin(e), math.cos(az) * math.cos(e)])
            x, y, z = cam.proj(cam.pos + dd * 1000)
            if z > 1 and 0 <= x < W and 0 <= y < H and (i + t // 6) % 9:
                cv.plot(x, y, 'Y' if i % 4 else 'G')
    return el


def moon(cv, cam, direction=(0.5, 0.42, 1.0), r=0.1):
    d = np.array(direction, float); d /= np.linalg.norm(d)
    x, y, z = cam.proj(cam.pos + d * 1000)
    if z <= 1:
        return
    rr = cam.f * r
    from scenes import dist as _dist
    dd = _dist(x, y)
    cv.apply((dd < rr * 1.8) & (dd >= rr), 'BR4')
    cv.px[dd < rr] = NAMES['Y']
    cv.apply((_dist(x + rr * 0.3, y + rr * 0.1) < rr * 0.35) & (dd < rr), 'YR4')


def ground(cv, cam, y=0.0, stops='BRG', near=8.0, far=160.0, tex='grass', t=0, mist=False):
    """an endless ground plane, darker with distance"""
    dist, hit = cam.depth_field((0, y, 0), (0, 1, 0))
    m = dist < 1e8
    k = np.clip(1 - (dist - near) / (far - near), 0, 1)
    cv.ramp(m, (1 - k) * 0.9 + 0.1 if mist else k * 0.85, stops)
    if tex == 'grass':
        g = m & (dist < far * 0.5) & ((np.floor(hit[..., 0] * 0.7) * 5 + np.floor(hit[..., 2] * 0.5) * 3) % 11 == 0) & (((XX + YY) % 2) == 0)
        cv.px[g & (k > 0.45)] = NAMES['G']
    return dist, hit


def road(cv, cam, pts, width=6.0, y=0.02, stops='BRY', near=8.0, far=160.0):
    """a pale road along a polyline of (x, z)"""
    dist, hit = cam.depth_field((0, y, 0), (0, 1, 0))
    m = np.zeros((H, W), bool)
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        dx, dz = bx - ax, bz - az
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * width / 2, dx / L * width / 2
        m |= cam.poly([(ax + nx, y, az + nz), (bx + nx, y, bz + nz), (bx - nx, y, bz - nz), (ax - nx, y, az - nz)])
    k = np.clip(1 - (dist - near) / (far - near), 0, 1)
    cv.ramp(m, k, stops)
    ruts = m & (np.abs(((hit[..., 0] * 1.0) % 3) - 1.5) < 0.18) & (dist < 60)
    cv.px[ruts] = NAMES['R']
    return m


def pine(cv, cam, x, z, h=30.0, w=7.0, y=0.0, col='B', rim='R', light=1):
    """a pine as a stack of cones seen side on (they look the same from anywhere): drawn by projection"""
    bx, by, k, _, zz = place(cam, (x, y, z))
    if zz < 1.5:
        return None
    hh, ww = h * k * ASPECT, w * k
    m = np.zeros((H, W), bool)
    for i in range(5):
        y0 = by - hh * 0.12 - hh * 0.8 * i / 5.0
        wi = ww * (1 - i / 6.0)
        m |= Canvas.poly([(bx - wi, y0), (bx, y0 - hh * 0.32), (bx + wi, y0)])
    m |= Canvas.rect(bx - max(0.6, ww * 0.1), by - hh * 0.15, bx + max(0.6, ww * 0.1), by)
    if col == 'B':
        cv.px[m] = NAMES['B']
        lit = m & (((XX - bx) * light) > -ww * 0.15)                 # the moonlit half of the tree
        cv.apply(lit, 'BR4' if zz < 90 else 'BR8')
        cv.outline(m, 'B')
    else:
        cv.px[m] = NAMES[col]
    if rim:
        cv.px[m & ~np.roll(m, -light, 1) & (YY < by - hh * 0.12)] = NAMES[rim]
    return m


def forest_ring(cv, cam, trees, t=0):
    """many pines, far to near"""
    for x, z, h in sorted(trees, key=lambda tr: -depth_of(cam, (tr[0], 0, tr[1]))):
        pine(cv, cam, x, z, h, h * 0.24)


def far_castle(cv, cam, direction=(0.0, 0.18, 1.0), size=0.11, t=0, crag=True):
    """the castle on its crag, far off: a silhouette at the end of a direction (it does not grow as we walk)"""
    d = np.array(direction, float); d /= np.linalg.norm(d)
    x, y, z = cam.proj(cam.pos + d * 1000)
    if z <= 1:
        return
    s = cam.f * size
    c = Canvas.rect(x - 6 * s / 10, y, x + 6 * s / 10, y + s) | Canvas.rect(x - 9 * s / 10, y - 0.4 * s, x - 5 * s / 10, y + s) | \
        Canvas.rect(x + 5 * s / 10, y - 0.6 * s, x + 9 * s / 10, y + s)
    c |= Canvas.poly([(x - 0.95 * s, y - 0.4 * s), (x - 0.7 * s, y - s), (x - 0.45 * s, y - 0.4 * s)])
    c |= Canvas.poly([(x + 0.45 * s, y - 0.6 * s), (x + 0.7 * s, y - 1.3 * s), (x + 0.95 * s, y - 0.6 * s)])
    if crag:
        c |= Canvas.poly([(x - 2.4 * s, y + 3 * s), (x - 0.8 * s, y + 0.8 * s), (x + 0.9 * s, y + 0.8 * s), (x + 2.6 * s, y + 3 * s)])
    cv.px[c] = NAMES['B']
    cv.px[c & ~np.roll(c, 1, 0) & (XX > x)] = NAMES['R']
    for wx, wy in ((x - 0.7 * s, y - 0.1 * s), (x + 0.7 * s, y - 0.2 * s), (x, y + 0.4 * s)):
        if (t // 9 + int(wx)) % 5:
            cv.plot(wx, wy, 'Y')


def mountains(cv, cam, stops='BR4', seed=0):
    """a ring of far ridges by azimuth"""
    rx = (XX + 0.5 - cam.cx) / cam.f
    ry = -(YY + 0.5 - cam.cy) / (cam.f * ASPECT)
    d = np.stack([rx, ry, np.ones_like(rx)], -1) @ cam.R
    el = d[..., 1] / np.linalg.norm(d, axis=-1)
    az = np.arctan2(d[..., 0], d[..., 2])
    ridge = 0.03 + 0.07 * np.abs(np.sin(az * 3 + seed)) + 0.03 * np.abs(np.sin(az * 11 + seed * 2))
    m = el < ridge
    cv.apply(m, stops)
    cv.px[m & ~np.roll(m, 1, 0)] = NAMES['R']
    return m


# ====================================================================== indoors, in general
def room(cam, x0, x1, z0, z1, h, t=0, torches=(), floor='flag', walls='LRBF', wall_stops='BBRRY', floor_stops='BBRRY',
         ceiling=True, falloff=34.0, fog=150.0, ambient=0.28, seed=0, cv=None, gaps=()):
    """a stone room: floor, back/left/right/front walls as asked, torches (x, y, z) giving the light.
    gaps: (wall letter, u0, u1, top) openings: a doorway in that wall from u0 to u1 along it, up to `top`."""
    cv = cv or Canvas('B')
    def lit(d, hit):
        k = np.zeros(d.shape)
        for tx, ty, tz in torches:
            r = np.sqrt((hit[..., 0] - tx) ** 2 + (hit[..., 1] - ty) ** 2 * 1.4 + (hit[..., 2] - tz) ** 2)
            k = np.maximum(k, 1.05 - r / falloff)
        return np.clip(np.maximum(k, ambient), 0, 1) * np.clip(1.2 - d / fog, 0, 1)
    R.stone_floor(cv, cam, x0, x1, z0, z1, lit=lit, colours=('R', 'B') if floor == 'flag' else floor_stops)
    if ceiling:
        cm = cam.poly([(x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)])
        dist, hit = cam.depth_field((0, h, 0), (0, -1, 0))
        cv.ramp(cm, lit(dist, hit) * 0.5, 'BBR', steps=4)
    segs = dict(L=((x0, z1), (x0, z0)), R=((x1, z0), (x1, z1)), B=((x1, z1), (x0, z1)), F=((x0, z0), (x1, z0)))
    for wl in walls:
        a, b = segs[wl]
        cuts = sorted([g for g in gaps if g[0] == wl], key=lambda g: g[1])
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        at = lambda u: (a[0] + ux * u, a[1] + uz * u)
        u = 0.0
        for _, g0, g1, top in cuts:
            if g0 > u:
                R.stone_wall(cv, cam, at(u), at(g0), 0, h, lit=lit, seed=seed + int(u))
            R.stone_wall(cv, cam, at(g0), at(g1), top, h, lit=lit, seed=seed + 7)
            dm = cam.poly([(*at(g0)[:1], 0, at(g0)[1]), (at(g1)[0], 0, at(g1)[1]), (at(g1)[0], top, at(g1)[1]), (at(g0)[0], top, at(g0)[1])])
            cv.px[dm] = NAMES['B']
            u = g1
        if u < L:
            R.stone_wall(cv, cam, at(u), b, 0, h, lit=lit, seed=seed + 3 + int(u))
    for tx, ty, tz in torches:
        x, y, z = cam.proj((tx, ty, tz))
        if z > 1:
            r = max(0.8, cam.f * 1.2 / z)
            cv.px[Canvas.ellipse(x, y - r * 0.6 + (t % 3 == 0) * 0.5, r, r * 1.2)] = NAMES['Y']
            cv.px[Canvas.ellipse(x, y + r * 0.8, r * 0.6, r * 0.8)] = NAMES['R']
    return cv, lit


# ====================================================================== the castle gate
GATE_Z, ARCH_W, ARCH_H = 60.0, 10.0, 26.0


def arch_pts(z, w=ARCH_W, h=ARCH_H, n=9):
    """the opening's outline in the plane z: straight sides, a round top"""
    pts = [(-w, 0, z)]
    for k in range(n + 1):
        a = math.pi - math.pi * k / n
        pts.append((w * math.cos(a), h - w * 0.8 + w * 0.8 * math.sin(a), z))
    pts.append((w, 0, z))
    return pts


def gate(cam, t=0, drop=0.0, dust=0.0, torches=True):
    """the castle's outer wall at z = GATE_Z with its arch and portcullis, flagstones before it, the night above.
    drop: 0 the portcullis up, 1 down."""
    cv = Canvas('B')
    sky(cv, cam, 'BBRR', lo=0.0, hi=0.5, t=t)
    TL = [(-20.0, 30.0, GATE_Z - 1.5), (20.0, 30.0, GATE_Z - 1.5)]
    def lit(d, hit):
        k = np.zeros(d.shape)
        for tx, ty, tz in TL:
            r = np.sqrt((hit[..., 0] - tx) ** 2 + (hit[..., 1] - ty) ** 2 * 1.3 + (hit[..., 2] - tz) ** 2)
            k = np.maximum(k, 1.1 - r / 48.0)
        return np.clip(np.maximum(k, 0.38), 0, 1) * np.clip(1.3 - d / 220, 0, 1)
    R.stone_floor(cv, cam, -60, 60, -40, GATE_Z, lit=lit, size=5.0)
    # the passage beyond, then the wall's face with the opening cut out of it
    room(cam, -ARCH_W, ARCH_W, GATE_Z, GATE_Z + 70, ARCH_H, t, torches=[(0, 16, GATE_Z + 50)], walls='LRB',
         falloff=26, ambient=0.05, cv=cv, ceiling=True)
    opening = cam.poly(arch_pts(GATE_Z))
    keep = cv.px.copy()
    R.stone_wall(cv, cam, (-70, GATE_Z), (70, GATE_Z), 0, 52, lit=lit, course=3.5, block=8)
    cv.px[opening] = keep[opening]
    # battlements along the top, towers either side
    for x in range(-68, 70, 8):
        box(cv, cam, x, x + 4, 52, 56, GATE_Z - 1, GATE_Z + 1, top='R', side='B', front='BR4', outline=False, lit_top=None)
    for tx in (-34, 34):
        box(cv, cam, tx - 8, tx + 8, 0, 66, GATE_Z - 6, GATE_Z + 4, top='R', side='BR8', front='BR4', lit_top=None)
    # the arch's ring of voussoirs
    pts = arch_pts(GATE_Z - 0.3, ARCH_W + 1.5, ARCH_H + 1.2)
    for a, b in zip(pts[1:-2], pts[2:-1]):
        cam.draw_line(cv, a, b, 'Y')
    # the portcullis: bars inside the opening, coming down
    bottom = ARCH_H * (1 - drop) - (0 if drop < 1 else 0)
    if bottom < ARCH_H - 0.5:
        bars = np.zeros((H, W), bool)
        z = GATE_Z + 1.0
        for x in np.arange(-ARCH_W + 1.5, ARCH_W, 2.6):
            x0, y0, _ = cam.proj((x, bottom, z)); x1, y1, _ = cam.proj((x, ARCH_H + 2, z))
            r = max(0.5, cam.f * 0.35 / max(cam.cam((x, bottom, z))[2], 1))
            bars |= Canvas.capsule(x0, y0, x1, y1, r)
            spike = cam.proj((x, bottom - 2.2, z))
            bars |= Canvas.poly([(x0 - r * 1.6, y0), (spike[0], spike[1]), (x0 + r * 1.6, y0)])
        for y in np.arange(bottom + 2, ARCH_H + 2, 4.0):
            a, b = cam.proj((-ARCH_W, y, z)), cam.proj((ARCH_W, y, z))
            bars |= Canvas.capsule(a[0], a[1], b[0], b[1], max(0.5, cam.f * 0.3 / max(cam.cam((0, y, z))[2], 1)))
        bars &= opening
        cv.px[bars] = NAMES['R']
        cv.px[bars & ~np.roll(bars, 1, 0)] = NAMES['Y']
        cv.outline(bars, 'B')
    if torches:
        for tx, ty, tz in TL:
            x, y, z = cam.proj((tx, ty, tz))
            if z > 1:
                r = max(0.8, cam.f * 1.4 / z)
                cv.px[Canvas.ellipse(x, y - r * 0.6 + (t % 3 == 0) * 0.5, r, r * 1.3)] = NAMES['Y']
                cv.px[Canvas.ellipse(x, y + r * 0.9, r * 0.6, r * 0.8)] = NAMES['R']
    if dust > 0:
        rng = np.random.default_rng(int(round(t * 100)))
        for _ in range(int(60 * dust)):
            x, y, z = cam.proj((rng.uniform(-ARCH_W - 4, ARCH_W + 4), rng.uniform(0, 8) * dust, GATE_Z + rng.uniform(-6, 4)))
            if z > 1:
                cv.plot(x, y, 'Y' if rng.random() < 0.3 else 'R')
    return cv


# ====================================================================== the armoury
ARM = dict(x0=-22.0, x1=22.0, z0=-10.0, z1=60.0, h=36.0)
RACK = ((-8.0, 22.0, 59.0), (8.0, 22.0, 59.0))       # the enchanted sword's hilt and tip on the back wall


def armoury(cam, t=0, sword=True):
    a = ARM
    cv, lit = room(cam, a['x0'], a['x1'], a['z0'], a['z1'], a['h'], t,
                   torches=[(-21, 24, 30), (21, 24, 30), (0, 30, 59)], walls='LRB', falloff=30, ambient=0.2,
                   gaps=[('L', 52, 62, 22)])
    # spears racked along both side walls, a shelf of helms at their feet
    for x, sx in ((a['x0'] + 0.6, 1), (a['x1'] - 0.6, -1)):
        for z in np.arange(4, 50, 3.0):
            cam.draw_line(cv, (x, 1, z), (x, 26, z), 'R')
            tip = cam.proj((x, 28.5, z)); b0 = cam.proj((x, 26, z - 0.8)); b1 = cam.proj((x, 26, z + 0.8))
            if tip[2] > 1:
                cv.px[Canvas.poly([b0[:2], tip[:2], b1[:2]])] = NAMES['Y']
        box(cv, cam, min(x, x + sx * 3), max(x, x + sx * 3), 10, 11, 2, 50, top='Y', side='R', front='R', lit_top=None)
    # shields hung high on the walls
    for x, z in ((a['x0'] + 0.3, 16), (a['x0'] + 0.3, 40), (a['x1'] - 0.3, 22), (a['x1'] - 0.3, 46)):
        sx, sy, k, _, zz = place(cam, (x, 20, z))
        if zz > 2:
            cast.shield(cv, sx, sy, 0.75 * k)
    # the rack on the back wall, and what it holds
    box(cv, cam, -11, 11, 19, 20.5, 57.5, 60, top='R', side='B', front='R', lit_top='Y')
    for px in (-7.0, 7.0):
        box(cv, cam, px - 0.6, px + 0.6, 20.5, 23, 58, 59.5, top='R', side='R', front='B', lit_top=None)
    if sword:
        h, tp = RACK
        x0, y0, z0 = cam.proj(h); x1, y1, z1 = cam.proj(tp)
        if z0 > 1:
            k = cam.f / z0
            blade = Canvas.capsule(x0 + (x1 - x0) * 0.15, y0 + (y1 - y0) * 0.15, x1, y1, 0.9 * k, 0.35 * k)
            cast.enchant(cv, blade, t)
            cv.outline(blade, 'B'); cv.px[blade] = NAMES['Y']
            hilt = Canvas.capsule(x0, y0, x0 + (x1 - x0) * 0.15, y0 + (y1 - y0) * 0.15, 0.7 * k)
            cv.px[hilt] = NAMES['R']
            gx = cam.proj((h[0] + 2.2, h[1], h[2]))
            cv.px[Canvas.capsule(gx[0], gx[1] - 1.6 * k, gx[0], gx[1] + 1.6 * k, 0.5 * k)] = NAMES['R']
    return cv


# ====================================================================== the low passage with its trapdoor
PAS = dict(x0=-12.0, x1=12.0, z0=-20.0, z1=150.0, h=24.0)
TRAP = (-7.0, 7.0, 64.0, 76.0)        # x0, x1, z0 (the hinge), z1


def passage3(cam, t=0, trap=0.0, depth=30.0):
    """the goblin's passage.  trap 0..1 swings the trapdoor down from its hinge into a spiked pit."""
    a = PAS
    cv, lit = room(cam, a['x0'], a['x1'], a['z0'], a['z1'], a['h'], t,
                   torches=[(-11.5, 17, 20), (11.5, 17, 50), (-11.5, 17, 90), (11.5, 17, 125)], walls='LRB',
                   falloff=34, ambient=0.32, seed=21)
    x0, x1, z0, z1 = TRAP
    hole = cam.poly([(x0, 0.02, z0), (x1, 0.02, z0), (x1, 0.02, z1), (x0, 0.02, z1)])
    if trap <= 0:
        cv.px[hole] = NAMES['R']
        for z in (z0, z1):
            cam.draw_line(cv, (x0, 0.03, z), (x1, 0.03, z), 'B')
        for x in (x0, x1):
            cam.draw_line(cv, (x, 0.03, z0), (x, 0.03, z1), 'B')
        cam.draw_line(cv, (x0 + 1, 0.03, (z0 + z1) / 2), (x1 - 1, 0.03, (z0 + z1) / 2), 'Y')
        return cv
    keep = cv.px.copy()
    cv.px[hole] = NAMES['B']
    # the pit's walls seen through the hole, lit faintly from below, spikes at the bottom
    pit = Canvas('B')
    for wall in (((x0, z0), (x1, z0)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0)), ((x1, z0), (x1, z1))):
        R.stone_wall(pit, cam, wall[0], wall[1], -depth, 0, course=3, block=5,
                     lit=lambda d, h: np.clip(0.15 + (h[..., 1] + depth) / depth * -0.1 + 0.25, 0, 1), seed=8)
    for i in range(6):
        for j in range(3):
            sx, sz = lerp(x0 + 1.5, x1 - 1.5, i / 5.0), lerp(z0 + 2, z1 - 2, j / 2.0)
            b = cam.proj((sx, -depth, sz)); tp = cam.proj((sx, -depth + 4, sz))
            if b[2] > 1:
                pit.px[Canvas.poly([(b[0] - 1, b[1]), (tp[0], tp[1]), (b[0] + 1, b[1])])] = NAMES['Y' if (i + j + t // 4) % 3 else 'R']
    cv.px[hole] = pit.px[hole]
    # the door hangs from its hinge at z0
    ang = math.radians(trap * 85)
    L = z1 - z0
    tip_y, tip_z = -math.sin(ang) * L, z0 + math.cos(ang) * L
    door = cam.poly([(x0, 0, z0), (x1, 0, z0), (x1, tip_y, tip_z), (x0, tip_y, tip_z)])
    cv.px[door] = NAMES['R']
    cv.outline(door, 'B')
    cam.draw_line(cv, (x0, tip_y, tip_z), (x1, tip_y, tip_z), 'Y', door)
    return cv


# ====================================================================== the treasure chamber
def heap(cv, cam, x, z, r, h, t=0, seed=0, stops='RRYY'):
    """a mound of gold coins: a low cone with a rounded top, seen from anywhere"""
    pts = []
    for k in range(18):
        a = 2 * math.pi * k / 18
        pts.append((x + r * math.cos(a), 0.0, z + r * 0.8 * math.sin(a)))
    for k in range(10):
        a = 2 * math.pi * k / 10
        pts.append((x + r * 0.35 * math.cos(a), h * 0.92, z + r * 0.3 * math.sin(a)))
    pts.append((x, h, z))
    P = [cam.proj(p) for p in pts]
    if min(p[2] for p in P) < 0.8:
        return np.zeros((H, W), bool)
    xy = np.array([(p[0], p[1]) for p in P])
    c = xy.mean(0)
    hull = _hull(xy)
    m = Canvas.poly([tuple(v) for v in hull])
    top = cam.proj((x, h, z))[1]
    bot = max(p[1] for p in P)
    k = np.clip((YY - top) / max(1.0, bot - top), 0, 1)
    cv.ramp(m, 1 - k * 0.8, stops)
    cv.px[m & ~np.roll(m, 1, 0)] = NAMES['Y']
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(m)
    if len(ys):
        for i in rng.choice(len(ys), min(len(ys), 6), replace=False):
            if (i + t // 2) % 4 == 0:
                gx, gy = xs[i], ys[i]
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1)):
                    cv.plot(gx + dx, gy + dy, 'Y')
    return m


def _hull(P):
    P = sorted(map(tuple, P))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


TREAS = dict(x0=-26.0, x1=26.0, z0=-10.0, z1=74.0, h=38.0)
HEAPS = [(-18, 66, 11, 9), (16, 68, 13, 11), (-22, 30, 6, 4), (22, 40, 7, 5), (0, 72, 8, 6), (-8, 58, 5, 3)]


def treasury3(cam, t=0, items=()):
    a = TREAS
    cv, lit = room(cam, a['x0'], a['x1'], a['z0'], a['z1'], a['h'], t,
                   torches=[(-25, 26, 24), (25, 26, 24), (-25, 26, 60), (25, 26, 60)], walls='LRB',
                   falloff=36, ambient=0.3, seed=13, floor_stops='BRRY')
    things = [((hx, hh / 2, hz), (lambda hx=hx, hz=hz, hr=hr, hh=hh, j=j: heap(cv, cam, hx, hz, hr, hh, t, j)))
              for j, (hx, hz, hr, hh) in enumerate(HEAPS)]
    draw_sorted(cam, things + [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


def mimic3(cv, cam, x, z, w=24.0, lift=0.0, **kw):
    """the great chest, front on: (x, z) the middle of its base"""
    sx, sy, k, _, zz = place(cam, (x, lift, z))
    if zz < 1:
        return None
    return cast.mimic(cv, sx, sy, w * k, **kw)


# ====================================================================== the ruined chapel
CHAP = dict(x0=-24.0, x1=24.0, z0=-10.0, z1=80.0, h=46.0)
ALTAR = (0.0, 72.0)


def chapel3(cam, t=0, light=1.0, items=(), shield=True, shield_glow=0.5):
    a = CHAP
    wx = (-5.0, 5.0)
    def lit(d, hit):
        # cold light from the lancet window falls in a pool before the altar
        r = np.sqrt(hit[..., 0] ** 2 * 1.6 + (hit[..., 2] - 62) ** 2 + np.maximum(0, hit[..., 1] - 30) ** 2 * 0.2)
        return np.clip(np.maximum(0.95 - r / 40.0, 0.26) * light, 0, 1) * np.clip(1.3 - d / 200, 0, 1)
    cv = Canvas('B')
    R.stone_floor(cv, cam, a['x0'], a['x1'], a['z0'], a['z1'], lit=lit, size=6.0)
    for w in (((a['x0'], a['z1']), (a['x0'], a['z0'])), ((a['x1'], a['z0']), (a['x1'], a['z1'])), ((a['x1'], a['z1']), (a['x0'], a['z1']))):
        R.stone_wall(cv, cam, w[0], w[1], 0, a['h'], lit=lit, course=4, block=9, seed=31)
    # the lancet: a pointed window of pale green light high on the back wall
    pts = [(wx[0], 22, a['z1'] - 0.2), (wx[0], 36, a['z1'] - 0.2), (0, 42, a['z1'] - 0.2), (wx[1], 36, a['z1'] - 0.2), (wx[1], 22, a['z1'] - 0.2)]
    win = cam.poly(pts)
    top = cam.proj((0, 42, a['z1']))[1]; bot = cam.proj((0, 22, a['z1']))[1]
    cv.ramp(win, np.clip(1 - (YY - top) / max(1, bot - top), 0, 1) * light, 'BGGY')
    cam.draw_line(cv, (0, 22, a['z1'] - 0.3), (0, 42, a['z1'] - 0.3), 'B', win)
    cam.draw_line(cv, (wx[0], 32, a['z1'] - 0.3), (wx[1], 32, a['z1'] - 0.3), 'B', win)
    # the shaft of light down to the altar
    shaft = cam.poly([(wx[0], 22, a['z1']), (wx[1], 22, a['z1']), (9, 0.05, 50), (-9, 0.05, 50)])
    shaft |= cam.poly([(wx[0], 36, a['z1']), (wx[0], 22, a['z1']), (-9, 0.05, 50), (-9, 0.05, 56)])
    cv.px[shaft & quad_mask(np.full((H, W), 3 if light > 1.1 else 2), t // 3 % 2, 0) & ~win] = NAMES['G']
    things = []
    for z in (6, 58):
        for x in (-18, 18):
            if cam.cam((x, 20, z))[2] > 6:
                things.append(((x, 20, z), (lambda x=x, z=z: prism(cv, cam, x, z, 2.2, 0, a['h'], n=8, side='RB8', top='B', lightdir=(-x, -1)))))
    def altar():
        box(cv, cam, -9, 9, 0, 8, ALTAR[1] - 4, ALTAR[1] + 4, top='Y', side='RB4', front='R')
        if shield:
            sx, sy, k, _, zz = place(cam, (0, 13, ALTAR[1]))
            if zz > 1:
                cast.shield(cv, sx, sy, 0.9 * k, glow=shield_glow)
    things.append(((0, 4, ALTAR[1]), altar))
    draw_sorted(cam, things + [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


# ====================================================================== the underground garden
BASIN = (0.0, 50.0, 9.0)        # x, z, radius


def grotto(cam, t=0, poison=0.0, items=(), potion=True, glint=False):
    """a cave garden: a shaft of light from a crack above onto a glowing fountain, ferns, a mossy floor"""
    bx, bz, br = BASIN
    cv = Canvas('B')
    wc = 'G' if poison < 0.5 else 'Y'
    def lit(d, hit):
        r = np.sqrt((hit[..., 0] - bx) ** 2 + (hit[..., 2] - bz) ** 2)
        return np.clip(np.maximum(1.0 - r / 46.0, 0.12), 0, 1) * np.clip(1.3 - d / 200, 0, 1)
    dist, hit = cam.depth_field((0, 0, 0), (0, 1, 0))
    floor = dist < 1e8
    cv.ramp(floor, lit(dist, hit) * 0.9, 'BBGG')
    moss = floor & ((np.floor(hit[..., 0] * 0.8) * 3 + np.floor(hit[..., 2] * 0.6) * 5) % 9 == 0) & (lit(dist, hit) > 0.35)
    cv.px[moss] = NAMES['Y']
    # the cave wall: a ring of rough rock round the grotto
    n = 22
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        r0 = 52 + 6 * math.sin(k * 2.3); r1 = 52 + 6 * math.sin((k + 1) * 2.3)
        p0 = (bx + r0 * math.cos(a0), bz + r0 * math.sin(a0)); p1 = (bx + r1 * math.cos(a1), bz + r1 * math.sin(a1))
        mid = ((p0[0] + p1[0]) / 2 - bx, (p0[1] + p1[1]) / 2 - bz)
        if (cam.pos[0] - bx - mid[0]) * -mid[0] + (cam.pos[2] - bz - mid[1]) * -mid[1] <= 0:
            continue
        m = cam.poly([(p0[0], 0, p0[1]), (p1[0], 0, p1[1]), (p1[0], 60, p1[1]), (p0[0], 60, p0[1])])
        dd, hh = cam.depth_field((p0[0], 0, p0[1]), (-mid[0], 0, -mid[1]))
        cv.ramp(m, np.clip(lit(dd, hh) * 0.7 + (hh[..., 1] < 3) * 0.1, 0, 1), 'BBRR')
        cv.px[m & (((XX * 3 + YY * 5 + k * 7) % 23) == 0)] = NAMES['R']
        for j in range(3):                                         # roots hanging
            rx = p0[0] + (p1[0] - p0[0]) * (j + 0.5) / 3; rz = p0[1] + (p1[1] - p0[1]) * (j + 0.5) / 3
            cam.draw_line(cv, (rx, 60, rz), (rx * 0.97, 40 + 8 * math.sin(k + j), rz * 0.97 + 1), 'G')
    # the shaft of light, falling from high above onto the basin
    sh = cam.poly([(bx - 4, 90, bz - 2), (bx + 4, 90, bz + 2), (bx + 14, 0.1, bz + 8), (bx - 14, 0.1, bz - 8)])
    sh |= cam.poly([(bx - 4, 90, bz + 2), (bx + 4, 90, bz - 2), (bx + 14, 0.1, bz - 8), (bx - 14, 0.1, bz + 8)])
    cv.px[sh & quad_mask(np.full((H, W), 2), (t // 4) % 2, 0) & ~((cv.px == NAMES['G']) & False)] = NAMES['Y']
    things = []
    # ferns
    for fx, fz in ((-22, 30), (-28, 58), (24, 34), (26, 64), (-12, 74), (14, 78), (-30, 10), (30, 12)):
        def fern(fx=fx, fz=fz):
            sx, sy, k, _, zz = place(cam, (fx, 0, fz))
            if zz < 2: return
            for j in range(-2, 3):
                a = j * 0.45 + math.sin(t * 0.15 + fx) * 0.1
                cv.px[Canvas.capsule(sx, sy, sx + math.sin(a) * 6 * k, sy - math.cos(a) * 9 * k * ASPECT, 0.6 * k + 0.3, 0.3 * k + 0.2)] = NAMES['G']
            cv.plot(sx + 2 * k, sy - 4 * k * ASPECT, 'Y')
        things.append(((fx, 3, fz), fern))
    def fountain():
        prism(cv, cam, bx, bz, br, 0, 4.5, n=16, side='RB4', top='R')
        surf = cam.poly([(bx + (br - 1) * math.cos(a), 4.0, bz + (br - 1) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)[:-1]])
        cv.px[surf] = NAMES[wc]
        if poison > 0.5:
            cv.px[surf & (((XX + t) % 4) == 0)] = NAMES['R']
        else:
            cv.px[surf & (((XX + YY + t) % 5) == 0)] = NAMES['Y']
        prism(cv, cam, bx, bz, 1.4, 4, 16, n=8, side='RB4', top='R')
        prism(cv, cam, bx, bz, 4.5, 16, 17.5, n=12, side='RB4', top=wc)
        for j in range(10):                                           # water spilling from the top bowl
            for sgn in (-1, 1):
                for dz in (-1, 1):
                    if (j + t) % 3:
                        a = j / 9.0
                        p = (bx + sgn * (4.5 + 3 * a), 17 - 12.5 * a * a, bz + dz * (1 + 2 * a))
                        x, y, z = cam.proj(p)
                        if z > 1: cv.plot(x, y, wc)
        if potion:
            sx, sy, k, _, zz = place(cam, (bx + br - 1, 4.5, bz - 3))
            if zz > 1:
                cast.potion(cv, sx, sy - 2 * k, glint=glint and (t // 3) % 2)
    things.append(((bx, 4, bz), fountain))
    draw_sorted(cam, things + [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


# ====================================================================== the princess's cell
CELL = dict(x0=-24.0, x1=24.0, z0=-20.0, z1=60.0, h=40.0)
BAR_Z = 30.0                      # the barrier runs across the room here


def cell3(cam, t=0, level=1.0, flicker=0.0, items=(), lock=True, burst=0.0):
    a = CELL
    cv, lit = room(cam, a['x0'], a['x1'], a['z0'], a['z1'], a['h'], t, torches=[(-23, 22, 0), (0, 30, 59)],
                   walls='LRB', falloff=34, ambient=0.25, seed=17)
    # the high slit of moonlight in the back wall and its beam
    slit = cam.poly([(10, 26, a['z1'] - 0.2), (12, 26, a['z1'] - 0.2), (12, 36, a['z1'] - 0.2), (10, 36, a['z1'] - 0.2)])
    cv.px[slit] = NAMES['Y']
    beam = cam.poly([(10, 26, a['z1']), (12, 26, a['z1']), (16, 0.1, 40), (8, 0.1, 40)])
    cv.px[beam & ~slit & quad_mask(np.full((H, W), 2))] = NAMES['Y']
    things = [((14, 3, 52), lambda: box(cv, cam, 6, 22, 0, 5, 46, 58, top='R', side='RB8', front='RB4'))]      # her cot
    def barrier():
        if level <= 0 and burst <= 0:
            return
        on = not (flicker and (t % 3 == 0 or (t * 7) % 5 == 0))
        lvl = level * (0.45 if not on else 1.0)
        reg = cam.poly([(a['x0'], 0, BAR_Z), (a['x1'], 0, BAR_Z), (a['x1'], a['h'], BAR_Z), (a['x0'], a['h'], BAR_Z)])
        if level > 0:
            cv.px[reg & quad_mask(np.full((H, W), 2 if lvl > 0.6 else 1)) & (((XX + YY + t) % 2) == 0)] = NAMES['G']
            if lvl > 0.3:
                for x in np.arange(a['x0'] + ((t * 0.4) % 2.5), a['x1'], 2.5):
                    xs, ys = cam.line_xy((x, 0, BAR_Z), (x, a['h'], BAR_Z))
                    xi, yi = xs.astype(int), ys.astype(int)
                    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & (((yi + t) % 4) < 3)
                    cv.px[yi[ok], xi[ok]] = NAMES['G']
                    ok2 = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & (((yi + t * 2) % 9) == 0)
                    cv.px[yi[ok2], xi[ok2]] = NAMES['Y']
            if lock:
                sx, sy, k, _, zz = place(cam, (-6, 14, BAR_Z))
                if zz > 1:
                    lk = Canvas.ellipse(sx, sy, max(1.2, 1.6 * k), max(1.2, 1.6 * k))
                    cv.outline(lk, 'B'); cv.px[lk] = NAMES['Y']; cv.plot(sx, sy, 'B')
        if burst > 0:                                    # it breaks into motes
            rng = np.random.default_rng(int(round(t * 100)))
            for _ in range(int(60 * burst)):
                x, y, z = cam.proj((rng.uniform(a['x0'], a['x1']), rng.uniform(0, 36), BAR_Z + rng.uniform(-6, 6) * (1 - burst)))
                if z > 1: cv.plot(x, y, 'G' if rng.random() < 0.6 else 'Y')
    things.append(((0, 15, BAR_Z), barrier))
    draw_sorted(cam, things + [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


# ====================================================================== the bridge over the abyss
GAP = (40.0, 52.0)              # the gap in the span (z)
SPAN = (-60.0, 140.0)


def abyss(cam, t=0):
    """the void: dark above, glowing up red and gold from far below"""
    cv = Canvas('B')
    rx = (XX + 0.5 - cam.cx) / cam.f
    ry = -(YY + 0.5 - cam.cy) / (cam.f * ASPECT)
    d = np.stack([rx, ry, np.ones_like(rx)], -1) @ cam.R
    el = d[..., 1] / np.linalg.norm(d, axis=-1)
    k = np.clip((-el + 0.05) / 0.9, 0, 1)
    cv.ramp(np.ones((H, W), bool), k ** 0.7, 'BBRRYY')
    # mist drifting across the glow
    az = np.arctan2(d[..., 0], d[..., 2])
    mist = (np.sin(az * 9 + t * 0.07) + np.sin(el * 23 - t * 0.05)) > 1.3
    cv.apply(mist & (k > 0.3), 'BR4')
    # rock spires climbing out of the deep on either side
    for sx, sz, r in ((-40, 30, 6), (46, 60, 8), (-56, 100, 9), (38, -10, 5), (60, 130, 10)):
        prism(cv, cam, sx, sz, r, -70, 10 + (sx % 17), n=7, side='BR8', top='B', ink='B', lightdir=(0, -1))
    return cv


def span(cv, cam, z0, z1, t=0, lip_near=0.0, lip_far=0.0):
    """the bridge: two pieces of stone span either side of the gap, their ends crumbling back"""
    for a, b in ((z0, GAP[0] - lip_near), (GAP[1] + lip_far, z1)):
        if b <= a:
            continue
        box(cv, cam, -4.5, 4.5, -5, 0, a, b, top='RY4', side='RB4', front='RB8', lit_top=None)
        m = cam.poly([(-4.5, 0, a), (4.5, 0, a), (4.5, 0, b), (-4.5, 0, b)])
        z = a
        while z < b:
            cam.draw_line(cv, (-4.5, 0.01, z), (4.5, 0.01, z), 'B', m)
            z += 4
        cam.draw_line(cv, (0, 0.01, a), (0, 0.01, b), 'B', m)
        # the parapet stubs
        for x in (-4.5, 4.0):
            zz = a + 2
            while zz < b - 2:
                box(cv, cam, x, x + 0.5, 0, 1.6, zz, zz + 2.2, top='Y', side='R', front='R', lit_top=None, outline=False)
                zz += 6


def debris(cv, cam, pts):
    for x, y, z, r in pts:
        sx, sy, k, _, zz = place(cam, (x, y, z))
        if zz > 1:
            m = Canvas.ellipse(sx, sy, max(0.8, r * k), max(0.8, r * k * ASPECT))
            cv.px[m] = NAMES['R']; cv.outline(m, 'B')


# ====================================================================== the wyrm's door and its guardians
VAULT = dict(x0=-28.0, x1=28.0, z0=-20.0, z1=72.0, h=44.0)
PLINTHS = ((-17.0, 52.0), (17.0, 52.0))
PLINTH_H = 8.0


def vault3(cam, t=0, items=(), rubble=()):
    a = VAULT
    cv, lit = room(cam, a['x0'], a['x1'], a['z0'], a['z1'], a['h'], t, torches=[(-27, 26, 30), (27, 26, 30), (-27, 26, 64), (27, 26, 64)],
                   walls='LRB', falloff=34, ambient=0.22, seed=41, gaps=[('B', 16, 40, 32)])
    # the vault beyond the door breathes red heat
    door = cam.poly([(-12, 0, a['z1']), (12, 0, a['z1']), (12, 26, a['z1']), (0, 32, a['z1']), (-12, 26, a['z1'])])
    sx, sy, _, _, zz = place(cam, (0, 2, a['z1'] + 20))
    pulse = 0.8 + 0.2 * math.sin(t * 0.25)
    if zz > 1:
        g = np.clip(1 - np.sqrt((XX - sx) ** 2 + ((YY - sy) * 1.6) ** 2) / (cam.f * 30 / max(zz, 1)), 0, 1) * pulse
        cv.ramp(door, g, 'BBRRY')
    pts = [(-13.5, 0, a['z1'] - 0.3), (-13.5, 26.5, a['z1'] - 0.3), (0, 33.5, a['z1'] - 0.3), (13.5, 26.5, a['z1'] - 0.3), (13.5, 0, a['z1'] - 0.3)]
    for p, q in zip(pts, pts[1:]):
        cam.draw_line(cv, p, q, 'Y')
    things = []
    for px, pz in PLINTHS:
        things.append(((px, 4, pz), (lambda px=px, pz=pz: box(cv, cam, px - 5, px + 5, 0, PLINTH_H, pz - 5, pz + 5, top='Y', side='RB8', front='RB4'))))
    for x, z in ((-6, 60), (7, 64), (0, 56)):                    # bones at the threshold
        things.append(((x, 0.5, z), (lambda x=x, z=z: cam.draw_line(cv, (x, 0.3, z), (x + 3, 0.3, z - 1), 'Y'))))
    def rub():
        for rx, rz, k in rubble:
            rng = np.random.default_rng(int(rx * 7 + rz))
            for j in range(int(30 * k)):
                p = cam.proj((rx + rng.uniform(-6, 6), rng.uniform(0, 1.2), rz + rng.uniform(-5, 5)))
                if p[2] > 1:
                    cv.plot(p[0], p[1], 'R' if j % 3 else 'Y')
    things.append(((0, 0, 0), rub))
    draw_sorted(cam, things + [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


# ====================================================================== the wyrm's lair
LAIR = dict(x0=-50.0, x1=70.0, z0=-20.0, z1=150.0, h=72.0)
LHEAPS = [(-30, 100, 16, 12), (50, 132, 22, 16), (10, 140, 14, 10), (-34, 52, 8, 5), (-3, 40, 5, 2.5), (-18, 12, 5, 2), (30, 26, 7, 3),
          (60, 70, 12, 7)]
STONE3 = (-3.0, 3.2, 40.0)      # the Sunstone lies on the little heap, before the wyrm's nostrils
CHEST3 = (-16.0, 0.0, 26.0)     # the chest he can dive behind (middle of its base)
COIL = (38.0, 112.0)            # the wyrm lies coiled on the far hoard
_NECK0 = (24.0, 22.0, 94.0)


def lair3(cam, t=0, items=(), chest_flash=0, deferred=None):
    a = LAIR
    glowpts = [(-3, 6, 40), (40, 10, 110), (-30, 10, 96), (10, 10, 70)]
    cv, lit = room(cam, a['x0'], a['x1'], a['z0'], a['z1'], a['h'], t, torches=glowpts, walls='LRB', falloff=60, ambient=0.18,
                   seed=61, floor_stops='BRRY')
    things = [((hx, hh / 2, hz), (lambda hx=hx, hz=hz, hr=hr, hh=hh, j=j: heap(cv, cam, hx, hz, hr, hh, t, j)))
              for j, (hx, hz, hr, hh) in enumerate(LHEAPS)]
    for px, pz, r in ((-46, -8, 6), (-48, 70, 6), (-46, 120, 9), (68, 110, 6), (-20, 140, 7)):   # rough rock pillars
        things.append(((px, 20, pz), (lambda px=px, pz=pz, r=r: prism(cv, cam, px, pz, r, 0, a['h'], n=7, side='BR8', top='B', ink='B', lightdir=(0, 1)))))
    cx, cy, cz = CHEST3
    def chest():
        box(cv, cam, cx - 5, cx + 5, 0, 6, cz - 3, cz + 3, top='R', side='RB4', front='R', lit_top='Y')
        col = 'G' if chest_flash == 1 else 'Y'
        cam.draw_line(cv, (cx - 5, 6.05, cz - 3), (cx + 5, 6.05, cz - 3), col)
        cam.draw_line(cv, (cx, 0, cz - 3.05), (cx, 6, cz - 3.05), col)
        if chest_flash:
            for k in range(4):
                p = cam.proj((cx - 5 + (k * 3 + t) % 10, 7 + (k + t) % 3, cz - 3))
                if p[2] > 1:
                    cv.plot(p[0], p[1], 'G')
    things.append(((cx, 3, cz), chest))
    if deferred is not None:
        things += deferred(cv)
    draw_sorted(cam, things + [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


def sunstone3(cv, cam, pt, t, r=1.4):
    sx, sy, k, _, z = place(cam, pt)
    if z > 1:
        import paint
        paint.sunstone(cv, sx, sy, t, max(1.0, r * k))


def wyrm_items(cam, cv, head, heading=(-1.0, -0.45), jaw=0.0, eye='shut', throat=0.0, hs=2.2, t=0, show_head=True):
    """the wyrm as draw_sorted items: coils on the far hoard, a neck curving out to the head at `head`
    (its jaw hinge), the snout pointing along `heading` (world dx, dz)"""
    import scenes
    out = []
    # the coils: a fat spiral of scaled body around COIL, the tail trailing off
    def ring(k, n=26):
        pts = []
        for j in range(n):
            u = j / (n - 1)
            ang = u * 2 * math.pi * 1.6
            rad = 34 - 16 * u
            y = 14 + 16 * u
            pts.append((COIL[0] + rad * math.cos(ang), y, COIL[1] + rad * math.sin(ang) * 0.8, 17 - 7 * u))
        return pts
    body = ring(0)
    tail = [(COIL[0] - 30 - j * 7, 7 - j * 0.8, COIL[1] - 10 - j * 6, 8 - j * 1.0) for j in range(7)]
    segs = list(zip(body, body[1:])) + list(zip(tail, tail[1:]))
    hx, hy, hz = head
    b0 = _NECK0
    ctl = (lerp(b0[0], hx, 0.5) + 10, max(b0[1], hy) + 30, lerp(b0[2], hz, 0.5) + 8)
    neck = []
    for j in range(11):
        u = j / 10
        p = tuple((1 - u) ** 2 * b0[i] + 2 * u * (1 - u) * ctl[i] + u * u * head[i] for i in range(3))
        neck.append((*p, lerp(14.0, 7.0, u)))
    segs += list(zip(neck, neck[1:]))

    def seg(a, b):
        def f():
            m = cam.capsule(a[:3], b[:3], a[3], b[3])
            if not m.any():
                return
            cv.outline(m, 'B')
            cv.px[m] = NAMES['G']
            cv.apply(m & ((XX * 2 + YY * 3) % 7 < 2), 'B')
            cv.apply(m & ~np.roll(m, 3, 0), 'GB8')
            cv.px[m & ~np.roll(m, 1, 0)] = NAMES['Y']
        return (((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), f)
    out += [seg(a, b) for a, b in segs]
    # the folded wing: a ragged dark sail over the coils
    def wing():
        top = (COIL[0] + 10, 70, COIL[1] + 14)
        pts = [(COIL[0] - 24, 26, COIL[1] - 4), top, (COIL[0] + 50, 56, COIL[1] + 24), (COIL[0] + 44, 22, COIL[1] + 6)]
        m = cam.poly(pts)
        cv.apply(m, 'BR4')
        for p in pts[2:]:
            cam.draw_line(cv, top, p, 'R')
    out.append(((COIL[0] + 10, 30, COIL[1] + 16), wing))
    if show_head:
        def headf():
            head3d(cv, cam, head, heading, jaw=jaw, eye=eye, throat=throat, S=hs, t=t)
        f_, _, _ = _head_basis(heading)
        out.append((tuple(np.array(head, float) + f_ * 12 * hs), headf))
    return out


def mouth_of(cam, head, heading, hs=2.2):
    """screen point of the wyrm's mouth (for the flames)"""
    x, y, z = snout_tip(cam, head, heading, S=hs)
    return x, y, cam.f / max(z, 1.0)


# ---------------------------------------------------------------- the wyrm's head, modelled
def _head_basis(heading, pitch=0.0):
    f = np.array([heading[0], 0.0, heading[1]], float); f /= np.linalg.norm(f)
    f = f * math.cos(pitch) + np.array([0, 1.0, 0]) * math.sin(pitch)
    up = np.array([0, 1.0, 0]) - f * f[1]; up /= np.linalg.norm(up)
    side = np.cross(up, f)
    return f, up, side


def head3d(cv, cam, hinge, heading=(-1.0, -0.45), jaw=0.0, eye='open', throat=0.0, S=2.2, pitch=0.0, t=0):
    """The wyrm's head as solid parts, z-buffered: `hinge` the jaw hinge (world), the snout along `heading`.
    Head-local units: u forward, v up, w to its left; about 30 long, scaled by S."""
    f, up, side = _head_basis(heading, pitch)
    H0 = np.array(hinge, float)
    ja = jaw * 0.48
    def P(u, v, w=0.0):
        return tuple(H0 + S * (u * f + v * up + w * side))
    def J(u, v, w=0.0):                               # the lower jaw, swung down about the hinge
        return P(u * math.cos(ja) + v * math.sin(ja), -u * math.sin(ja) + v * math.cos(ja), w)
    zbuf = np.full((H, W), 1e9)
    col = np.full((H, W), -1, int)
    part = np.full((H, W), -1, int)
    def put(mask, c, pt, pid, bias=0.0):
        if mask is None or not mask.any():
            return
        z = cam.cam(pt)[2] + bias
        m = mask & (z < zbuf)
        zbuf[m] = z; col[m] = NAMES[c]; part[m] = pid
    pid = [0]
    def cap(a, b, r0, r1, c, bias=0.0):
        pid[0] += 1
        m = cam.capsule(a, b, r0 * S, r1 * S)
        put(m, c, tuple((np.array(a) + np.array(b)) / 2), pid[0], bias)
        return m
    def ball(c_, r, c, bias=0.0):
        pid[0] += 1
        m = cam.ball(c_, r * S)
        put(m, c, c_, pid[0], bias)
        return m
    # horns sweeping back, and a crest of spines
    for w in (-1, 1):
        cap(P(2, 9, 4 * w), P(-8, 14, 7 * w), 2.4, 1.4, 'Y')
        cap(P(-8, 14, 7 * w), P(-17, 14, 8 * w), 1.4, 0.3, 'Y')
        cap(P(-1, 2, 6.5 * w), P(-8, 0, 10 * w), 2.0, 0.3, 'R')           # the cheek frill
    for k in range(3):
        cap(P(-2 - k * 4, 8 - k, 0), P(-4 - k * 4, 11 - k, 0), 1.2, 0.2, 'R')
    # the lower jaw, and the dark of the mouth with the fire in its throat
    jaw_m = cap(J(-2, -1.8), J(25, -1.0), 4.4, 2.0, 'R')
    if jaw > 0.05:
        mouth = cam.poly([P(2, 0.5, -2.5), P(26, 0.5, -1.5), J(26, -0.5, -1.5), J(2, -0.5, -2.5)]) | \
                cam.poly([P(2, 0.5, 2.5), P(26, 0.5, 1.5), J(26, -0.5, 1.5), J(2, -0.5, 2.5)])
        pid[0] += 1
        put(mouth, 'B', P(14, 0, 0), pid[0], bias=1.0)
        mouth_id = pid[0]
    else:
        mouth_id = None
    # skull and snout
    skull = cap(P(-1, 5), P(7, 5.5), 7.6, 6.4, 'G')
    snout = cap(P(10, 4.2), P(27, 2.4), 4.2, 2.4, 'G')
    nose = ball(P(26.5, 3.2), 2.9, 'G', bias=-0.3 * S)
    brow = [cap(P(8, 9.6, 4.6 * w), P(15, 8.0, 3.6 * w), 2.0, 1.2, 'G', bias=-0.8 * S) for w in (-1, 1)]
    # eyes under the brow
    eyes = []
    for w in (-1, 1):
        e = P(11.5, 7.0, 5.2 * w)
        if eye == 'open':
            eyes.append(ball(e, 2.1, 'Y', bias=-1.6 * S))
        elif eye == 'half':
            eyes.append(cap(P(10, 7.0, 5.2 * w), P(13, 7.0, 5.2 * w), 1.0, 1.0, 'Y', bias=-1.6 * S))
    # paint: flat colour, then form
    any_ = part >= 0
    cv.px[any_] = col[any_]
    ys, xs = np.nonzero(any_)
    green = any_ & (col == NAMES['G'])
    cv.apply(green & ~np.roll(green, -3, 0), 'GB4')                       # the underside in shadow
    cv.apply(green & ~np.roll(green, 2, 1) & ~np.roll(green, 3, 0), 'B')         # a shadowed flank
    cv.px[green & ~np.roll(any_, 1, 0)] = NAMES['Y']                    # gold rim along the top
    jawm = any_ & (col == NAMES['R']) & jaw_m
    cv.px[jawm & ~np.roll(any_, -1, 0)] = NAMES['Y']                    # lit from the hoard below
    if mouth_id is not None and throat > 0:
        mm = part == mouth_id
        p0 = cam.proj(P(2, 0, 0)); p1 = cam.proj(P(26, 0, 0))
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L2 = max(1.0, dx * dx + dy * dy)
        k = np.clip(((XX + 0.5 - p0[0]) * dx + (YY + 0.5 - p0[1]) * dy) / L2, 0, 1)
        cv.ramp(mm, np.clip((1 - k) * throat * 1.4, 0, 1), 'BRRYY')
    # teeth along the edge of the upper jaw, and the lower ones
    for u in range(6, 27, 4):
        for w in (-1, 1):
            a = cam.proj(P(u, 0.6, 2.6 * w * (1 - u / 40)))
            if a[2] > 1 and 0 <= int(a[1]) < H and 0 <= int(a[0]) < W and zbuf[int(a[1]), int(a[0])] >= a[2] - 2 * S:
                cv.plot(a[0], a[1] + 1, 'Y')
                if jaw > 0.25:
                    b = cam.proj(J(u - 1, -0.2, 2.4 * w * (1 - u / 40)))
                    cv.plot(b[0], b[1] - 1, 'Y')
    # slit pupils / shut lids
    for w in (-1, 1):
        e = P(11.5, 7.0, 5.2 * w)
        ex, ey, ez = cam.proj(e)
        if ez < 1 or not (0 <= int(ey) < H and 0 <= int(ex) < W) or zbuf[int(ey), int(ex)] < ez - 2.0 * S:
            continue
        r = max(0.6, cam.f * 2.1 * S / ez)
        if eye == 'open':
            cv.px[Canvas.capsule(ex, ey - r * 0.6, ex, ey + r * 0.6, 0.5)] = NAMES['R']
        elif eye == 'shut':
            cv.px[Canvas.capsule(ex - r, ey, ex + r, ey, 0.5)] = NAMES['B']
    # nostrils
    for w in (-1, 1):
        a = cam.proj(P(27.5, 4.2, 1.3 * w))
        if a[2] > 1 and 0 <= int(a[1]) < H and 0 <= int(a[0]) < W and zbuf[int(a[1]), int(a[0])] >= a[2] - 2 * S:
            cv.plot(a[0], a[1], 'B')
    # ink: around the whole head, and where parts of different colour meet
    edge = any_ & (~np.roll(any_, 1, 0) | ~np.roll(any_, -1, 0) | ~np.roll(any_, 1, 1) | ~np.roll(any_, -1, 1))
    seam = any_ & ((np.roll(col, 1, 0) != col) | (np.roll(col, 1, 1) != col)) & np.roll(any_, 1, 0) & np.roll(any_, 1, 1)
    out = np.roll(any_, 1, 0) | np.roll(any_, -1, 0) | np.roll(any_, 1, 1) | np.roll(any_, -1, 1)
    cv.px[out & ~any_] = NAMES['B']
    cv.px[seam & ~edge & (col != NAMES['B'])] = NAMES['B']
    return any_


def snout_tip(cam, hinge, heading, jaw=0.0, S=2.2, pitch=0.0):
    f, up, side = _head_basis(heading, pitch)
    return cam.proj(tuple(np.array(hinge, float) + S * (24 * f + 0.5 * up)))
