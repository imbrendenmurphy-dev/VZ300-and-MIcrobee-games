"""What the miles are painted with, beyond paint.py: worlds painted once, tubes, balls, turning solids, wheels."""
import numpy as np
from paint import *
LOOP = 200; NONE = (255, 0, 0, 0)
def dark(): return np.full((H, W), 2, np.uint8)
def nosol(): return np.zeros((H, W), bool)
def boxed(x0, y0, x1, y1): return tuple(int(np.clip(v, 0, m)) for v, m in ((x0, 127), (y0, 55), (x1, 127), (y1, 55)))
def lay(a, mask, tone, ox=0, oy=0, order=(2, 0, 1)): v = ramp(np.broadcast_to(tone, a.shape), X + int(ox), Y + int(oy), order); a[mask] = v[mask]
def rimmed(a, mask, tone, ox=0, oy=0, order=(2, 0, 1)): a[grow(mask) & ~mask] = 2; lay(a, mask, tone, ox, oy, order)
def grid(w, h): y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x, y
def rect(x, y, cx, cy, w, h, ang=0.):
    c, s = np.cos(ang), np.sin(ang); u, v = (x - cx) * c + (y - cy) * 1.5 * s, -(x - cx) * s + (y - cy) * 1.5 * c; return (np.abs(u) < w / 2) & (np.abs(v) < h * .75)
def disc(x, y, cx, cy, r): return np.hypot(x - cx, (y - cy) * 1.5) < r
def relief(s, x, y, metal=None, rough=1.):
    """a world's solid places -> tones: rock lit from above and the left; plates and rivets where metal"""
    d = depth(s, 12); n = fbm(x / 6, y / 5) * 4.2 * rough + fbm(x / 2.4, y / 2.4) * 1.1 * rough; hg = np.sqrt(d) * 2.4 + n; gx, gy = np.zeros_like(hg), np.zeros_like(hg); gx[:, 1:-1] = hg[:, 2:] - hg[:, :-2]; gy[1:-1] = hg[2:] - hg[:-2]
    t = .5 + .17 * gx + .2 * gy - .02 * d; t = np.where(d < 3, np.maximum(t, .5), np.maximum(t, .22))
    if metal is not None:
        hm = np.sqrt(np.minimum(d, 4)) * 2.2; mx, my = np.zeros_like(hm), np.zeros_like(hm); mx[:, 1:-1] = hm[:, 2:] - hm[:, :-2]; my[1:-1] = hm[2:] - hm[:-2]; m = .4 + .14 * mx + .2 * my + .14 * (noise(x / 16 + 50, y / 9) - .5); m -= .32 * ((x % 18 < 1) | ((y + 6 * (x // 18 % 2)) % 11 < 1)); m += .5 * ((x % 18 == 3) & (y % 4 == 1)); m -= .45 * (fbm(x / 9, y / 6, 2) > .63); t = np.where(metal, np.clip(m, .1, 1), t)
    up = s & ~np.roll(s, 1, 0); up[0] = False; t[up] = 1; t[np.roll(up, 1, 0) & s] += .2; un = s & ~np.roll(s, -1, 0); un[-1] = False; t[un] = np.where((x[un] // 3) % 3 < 2, .95, .6); return np.where(s, np.clip(t, .12, 1), 0)
def world(s, metal=None, x=None, y=None, order=(2, 0, 1), rough=1., dim=1.):
    """painted once: dots, 255 where there is nothing"""
    if x is None: x, y = grid(s.shape[1], s.shape[0])
    return np.where(s, ramp(relief(s, x, y, metal, rough) * dim, x, y, order), 255).astype(np.uint8)
def put(a, w, ox, oy=0):
    b = w[int(oy):int(oy) + H][:, np.clip(np.arange(W) + int(ox), 0, w.shape[1] - 1)]; s = b != 255; a[grow(s) & ~s] = 2; a[s] = b[s]; return s
def motes(a, t, n=44, c=0, vx=1, seed=5):
    """what floats in the water; comes round every LOOP pictures"""
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s, f = r.integers(0, 200), r.random() * 58, int(r.integers(1, 4)), r.random() * 6.3; xx = int((x - t * s * vx) % 200) - 36; yy = int(y + 2 * np.sin(t * 2 * np.pi / LOOP * s + f))
        if 0 <= xx < W and 0 <= yy < H and a[yy, xx] == 2: a[yy, xx] = c
def wave(x, *k): return sum(m * np.sin(x * 2 * np.pi * n / LOOP + f) for m, n, f in k)       # closes over a loop
def ball(a, cx, cy, rx, ry, k=1., lx=-.55, ly=-.6, own=.12, order=(2, 0, 1), tex=0., cut=None):
    u, v = (X - cx) / rx, (Y - cy) / ry; r2 = u * u + v * v; m = r2 < 1
    if cut is not None: m &= cut
    nz = np.sqrt(np.clip(1 - r2, 0, 1)); t = np.clip((lx * u + ly * v + .58 * nz) * k + own + (tex * (fbm(u * 5 + 40, v * 5 + 40) - .5) if tex else 0), .03, 1); rimmed(a, m, t, -round(cx), -round(cy), order); return m
def tube(a, pts, r, k=1., own=.14, bands=0., order=(2, 0, 1), phase=0., draw=True):
    """a thing along a line of points, r its thickness (one, or one a point) in dots.  -> where"""
    pts = np.asarray(pts, np.float32); n = len(pts); r = np.broadcast_to(np.asarray(r, np.float32), (n,)); bd = np.full((H, W), 1e9, np.float32); q = np.zeros((H, W), np.float32); side = np.zeros((H, W), np.float32); al = np.zeros((H, W), np.float32); run = 0.
    for i in range(n - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; dx, dy = x1 - x0, (y1 - y0) * 1.5; l2 = dx * dx + dy * dy + 1e-6; px, py = X - x0, (Y - y0) * 1.5; u = np.clip((px * dx + py * dy) / l2, 0, 1); ex, ey = px - u * dx, py - u * dy; rr = r[i] * (1 - u) + r[i + 1] * u + 1e-3; e = np.hypot(ex, ey) / rr; m = e < bd; bd[m] = e[m]; side[m] = ((-.5 * ex - .75 * ey) / rr)[m]; al[m] = (run + u * np.sqrt(l2))[m]; run += np.sqrt(l2)
    m = bd < 1
    if draw: t = (side * .62 + .5 * np.sqrt(np.clip(1 - bd * bd, 0, 1))) * k + own + (bands * (np.sin(al * .55 + phase) > .55) if bands else 0); rimmed(a, m, np.clip(t, .03, 1), 0, 0, order)
    return m
def limb(x0, y0, x1, y1, bend, n=12):
    """a bent limb's points: bend = how far its knee is out"""
    u = np.linspace(0, 1, n); mx, my = (x0 + x1) / 2 + bend * .3, (y0 + y1) / 2 - bend; return np.stack([x0 * (1 - u) ** 2 + 2 * u * (1 - u) * mx + u * u * x1, y0 * (1 - u) ** 2 + 2 * u * (1 - u) * my + u * u * y1], -1)
# ---------------------------------------------------------------- solids that turn
def rot(ax, ay, az):
    c, s = np.cos, np.sin; return np.array([[c(ay), 0, s(ay)], [0, 1, 0], [-s(ay), 0, c(ay)]]) @ np.array([[1, 0, 0], [0, c(ax), -s(ax)], [0, s(ax), c(ax)]]) @ np.array([[c(az), -s(az), 0], [s(az), c(az), 0], [0, 0, 1]])
def prism(n=6, r=1., h=2., tip=.8):
    v = [(r * np.cos(2 * np.pi * i / n), y, r * np.sin(2 * np.pi * i / n)) for y in (-h / 2, h / 2) for i in range(n)] + [(0, -h / 2 - tip, 0), (0, h / 2 + tip, 0)]; f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [((i + 1) % n, i, 2 * n) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + 1) for i in range(n)]; return np.array(v, float), f
def ico():
    g = (1 + 5 ** .5) / 2; v = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / np.hypot(1, g)
    return v, [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def turned(a, shape, R, cx, cy, size, order=(2, 1, 0), k=1., own=.1, edge=True, paint=None, rim=True):
    """a convex solid, flat faces.  paint: {face: colour}.  -> where; [(face, how much it looks at us, middle x, y)]"""
    v, fs = shape; p = v @ R.T * size; sx, sy = p[:, 0] + cx, p[:, 1] / 1.5 + cy; full = np.zeros((H, W), bool); out = []; L = np.array([-.5, -.65, .57]); todo = []
    for i, f in enumerate(fs):
        q = p[list(f)]; nn = np.cross(q[1] - q[0], q[2] - q[0]); nn /= np.linalg.norm(nn) + 1e-9
        if nn @ q.mean(0) < 0: nn = -nn
        if nn[2] <= .02: continue
        xs, ys = sx[list(f)], sy[list(f)]; ar = np.sum(xs * np.roll(ys, -1) - np.roll(xs, -1) * ys); sg = 1 if ar > 0 else -1; m = np.ones((H, W), bool); e = np.full((H, W), 99., np.float32)
        for j in range(len(f)): x0, y0, x1, y1 = xs[j], ys[j], xs[(j + 1) % len(f)], ys[(j + 1) % len(f)]; dd = sg * ((x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)) / (np.hypot(x1 - x0, y1 - y0) + 1e-6); m &= dd >= -.3; e = np.minimum(e, dd)
        t = np.clip((nn @ L) * .85 * k + own, .04, 1); todo.append((i, m, e, t)); full |= m; out.append((i, nn[2], xs.mean(), ys.mean()))
    if rim: a[grow(full) & ~full] = 2
    for i, m, e, t in todo:
        if paint and i in paint: a[m] = paint[i]; a[m & (e < .8)] = order[-1]; continue
        lay(a, m, t, -round(cx), -round(cy), order)
        if edge: a[m & (e < .55)] = order[-1] if t > .3 else order[1]
    return full, out
def wheel(a, cx, cy, r, ang, teeth=12, th=4., hub=.25, spokes=5, k=1., order=(2, 0, 1), solid=True):
    dx, dy = X - cx, (Y - cy) * 1.5; d = np.hypot(dx, dy); q = np.arctan2(dy, dx) - ang; m = d < r + th * np.clip(np.cos(q * teeth) * 2.2, -.0, 1); web = (d > r * hub * 1.5) & (d < r * .74) & (np.abs(np.sin(q * spokes / 2)) * d > 2.6)
    if r > 11: m = m & ~web
    t = .42 + .3 * np.clip((-.55 * dx - .7 * dy) / (r + 1), -1, 1) + .32 * (np.abs(d - r * .9) < 1.3) - .3 * (np.abs(d - r * .78) < 1); t = np.where(d < r * hub * 1.5, .75 - .5 * d / (r * hub * 1.5 + 1), t); t = np.where(d > r - 1, t + .22, t); m2 = d < 1.8; rimmed(a, m, np.clip(t * k, .06, 1), -round(cx), -round(cy), order); a[m2 & m] = 2; return m
def burst(a, x, y, t, r):
    if t < 0 or t > 22: return
    e = np.hypot((X - x) / 1.5, Y - y) + 2.4 * noise(X / 3 + x, Y / 2.4 + t * .3); q = r * smooth(0, 9, t); a[(e < q) & (e > q * smooth(5, 22, t))] = 3; a[(e < q * .72) & (e > q * smooth(3, 17, t))] = 1; a[(e < q * .4) & (t < 7)] = 0
def bursts(a, cx, cy, t, n, wide, seed=1, last=22):
    r = np.random.default_rng(seed)
    for i in range(n): burst(a, cx + (r.random() - .5) * 2 * wide, cy + (r.random() - .5) * wide * .9, t - i * 7, 8 + r.random() * 6)
    burst(a, cx, cy, t - 7 * n, last)
def fade(a, k, seed=0):
    """into the dark, k 0..1"""
    if k > 0: a[np.random.default_rng(int(seed)).random((H, W)) < k] = 2
CAP = None                                                                                 # reel.py gathers the words, and writes them over the finished picture
def say(a, p, at, n, *lines, cold=False):
    """words for n pictures; the first line light"""
    if at < p < at + n and CAP is not None: CAP.append((p, n, lines, cold))
    elif at < p < at + n:
        for i, s in enumerate(lines): text(a, s, None, 16 + 9 * i, 0 if i or cold else 1)
def joint(a, i, n, first=True, last=True):
    """clips that do not follow on: out of the dark, and into it"""
    if CAP is not None: return
    if first and i < 9: fade(a, 1 - (i + 1) / 10, i)
    if last and i >= n - 9: fade(a, (i - n + 10) / 10, i)
def follow(xs, c, k=.12):
    out = [c[0]]
    for v in c[1:]: out.append(out[-1] + (v - out[-1]) * k)
    return np.array(out)
def more_one(fn, clips, c, i, css): a, s = fn[c](i); a = a.astype(np.uint8); joint(a, i, clips[c]); return a, s, css, NONE
