"""Lit solids for the films of the endings (tools/endings.py): boxes, cylinders, cones, balls, flat ground, and heads that are melted together out of balls.  x to the right, y up, z away from us.
Four looks a dot, then light becomes the screen's few colours: dark, middle, light (and dark, red, light where a thing is hot) with a pattern that stays where it is, so nothing swarms."""
import numpy as np, math
W, H = 128, 55; SS = 2; MD, LT, DK, HOT = 0, 1, 2, 3
B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16; BAY = np.tile(B4, (H // 4 + 1, W // 4))[:H, :W]
px = (np.arange(W * SS) + .5) / SS; py = (np.arange(H * SS) + .5) / SS; PX, PY = [q.ravel() for q in np.meshgrid(px, py)]
def V(*a): return np.array(a, float)
def unit(v): return v / np.linalg.norm(v)
def rot(ax=0, ay=0, az=0):
    """columns: where a thing's own x, y, z point"""
    c, s = math.cos, math.sin; x = np.array([[1, 0, 0], [0, c(ax), -s(ax)], [0, s(ax), c(ax)]]); y = np.array([[c(ay), 0, s(ay)], [0, 1, 0], [-s(ay), 0, c(ay)]]); z = np.array([[c(az), -s(az), 0], [s(az), c(az), 0], [0, 0, 1]]); return y @ x @ z
def about(axis, a):
    k = unit(np.asarray(axis, float)); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def hash3(a, b=0, c=0): q = np.sin(np.asarray(a) * 127.1 + np.asarray(b) * 311.7 + np.asarray(c) * 74.7) * 43758.5453; return q - np.floor(q)
def quant(L, hot, gain=1.):
    """L 0..1 and how hot -> colours"""
    L = np.clip(L * gain, 0, .9999) * 2; b = np.floor(L); f = np.clip((L - b - .14) / .72, 0, 1); k = (b + (f > BAY)).astype(int); return np.where(hot > .42, np.array([DK, HOT, LT])[k], np.array([DK, MD, LT])[k]).astype(np.uint8)
class View:
    def __init__(s, eye, to, f=1.2, roll=0.):
        s.o = np.asarray(eye, float); z = unit(np.asarray(to, float) - s.o); x = unit(np.cross([0, 1, 0], z)); y = np.cross(z, x); c, k = math.cos(roll), math.sin(roll); x, y = c * x + k * y, -k * x + c * y; s.B = np.stack([x, y, z]); s.f = f
        u = (PX - W / 2) / (W / 2); v = -(PY - H / 2) * 1.5 / (W / 2); d = np.outer(u, x) + np.outer(v, y) + f * z; s.d = d / np.linalg.norm(d, axis=1)[:, None]; n = len(u)
        s.t = np.full(n, 1e9); s.n = np.zeros((n, 3)); s.a = np.zeros(n); s.h = np.zeros(n); s.e = np.zeros(n); s.id = np.full(n, -1); s.k = 0
    def dot(s, p):
        """where a point is seen: x, y in dots, how far"""
        q = s.B @ (np.asarray(p, float) - s.o); z = max(q[2], 1e-3); return W / 2 + q[0] * s.f / z * W / 2, H / 2 - q[1] * s.f / z * W / 2 / 1.5, q[2]
    def near(s, c, r):
        """looks that can meet a ball about c"""
        q = s.o - c; b = s.d @ q; k = b * b - (q @ q - r * r); return np.nonzero((k > 0) & (-b + r > 0) & (-b - r < s.t))[0]
    def put(s, i, t, n, skin, p):
        """skin: a number, or a function of the point in the thing's own measure and its face -> how light, how hot, how much it shines by itself"""
        m = t < s.t[i]
        if not m.any(): return
        i, t, n = i[m], t[m], n[m]; s.k += 1; s.t[i] = t; s.n[i] = n; s.id[i] = s.k
        if callable(skin): s.a[i], s.h[i], s.e[i] = skin(p[m], s.o + s.d[i] * t[:, None])
        else: s.a[i] = skin; s.h[i] = 0; s.e[i] = 0
    def box(s, c, half, M=None, skin=.7):
        c = np.asarray(c, float); half = np.asarray(half, float); i = s.near(c, np.linalg.norm(half))
        if not len(i): return
        M = np.eye(3) if M is None else M; o = (s.o - c) @ M; d = s.d[i] @ M; d = np.where(abs(d) < 1e-9, 1e-9, d); a = (-half - o) / d; b = (half - o) / d; lo = np.minimum(a, b); k = lo.argmax(1); t0 = lo[np.arange(len(i)), k]; t1 = np.maximum(a, b).min(1); m = (t0 < t1) & (t0 > 1e-3)
        if not m.any(): return
        i, d, k, t0 = i[m], d[m], k[m], t0[m]; n = np.zeros((len(i), 3)); q = np.arange(len(i)); n[q, k] = -np.sign(d[q, k]); p = o + d * t0[:, None]; s.put(i, t0, n @ M.T, skin, np.concatenate([p, n], 1))
    def cone(s, c, r0, r1, h, M=None, skin=.7, cap=True):
        """round, standing on c: r0 wide below, r1 above"""
        c = np.asarray(c, float); M = np.eye(3) if M is None else M; mid = c + M @ V(0, h / 2, 0); i = s.near(mid, math.hypot(h / 2, max(r0, r1)))
        if not len(i): return
        o = (s.o - c) @ M; d = s.d[i] @ M; k = (r1 - r0) / h; g = r0 + k * o[1]; A = d[:, 0] ** 2 + d[:, 2] ** 2 - (k * d[:, 1]) ** 2; B = o[0] * d[:, 0] + o[2] * d[:, 2] - g * k * d[:, 1]; C = o[0] ** 2 + o[2] ** 2 - g * g; q = B * B - A * C; ok = q > 0; r = np.sqrt(np.where(ok, q, 0)); A = np.where(abs(A) < 1e-9, 1e-9, A); T = np.full(len(i), 1e9); N = np.zeros((len(i), 3))
        for sg in (-1, 1):
            t = (-B + sg * r) / A; y = o[1] + d[:, 1] * t; m = ok & (t > 1e-3) & (y >= 0) & (y <= h) & (t < T) & (r0 + k * y >= -1e-6); T[m] = t[m]; x = o[0] + d[m, 0] * t[m]; z = o[2] + d[m, 2] * t[m]; l = np.hypot(x, z) + 1e-9; N[m] = np.stack([x / l, np.full(len(x), -k), z / l], 1)
        if cap:
            for y, R, ny in ((0, r0, -1), (h, r1, 1)):
                if R <= 0: continue
                dy = np.where(abs(d[:, 1]) < 1e-9, 1e-9, d[:, 1]); t = (y - o[1]) / dy; m = (t > 1e-3) & (t < T) & ((o[0] + d[:, 0] * t) ** 2 + (o[2] + d[:, 2] * t) ** 2 < R * R); T[m] = t[m]; N[m] = (0, ny, 0)
        m = T < 1e8
        if m.any(): p = o + d[m] * T[m][:, None]; n = N[m] / np.linalg.norm(N[m], axis=1)[:, None]; s.put(i[m], T[m], n @ M.T, skin, np.concatenate([p, n], 1))
    def ball(s, c, r, M=None, skin=.7):
        """r: one size, or three"""
        c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), 3); M = np.eye(3) if M is None else M; i = s.near(c, r.max())
        if not len(i): return
        o = (s.o - c) @ M / r; d = s.d[i] @ M / r; A = (d * d).sum(1); B = d @ o; q = B * B - A * (o @ o - 1); m = q > 0; t = (-B - np.sqrt(np.where(m, q, 0))) / A; m &= t > 1e-3
        if m.any(): p = o + d[m] * t[m][:, None]; n = p / r; n /= np.linalg.norm(n, axis=1)[:, None]; s.put(i[m], t[m], n @ M.T, skin, np.concatenate([p, n], 1))
    def plane(s, n, h, skin=.7, far=1e8):
        """all points whose n . p = h, seen from its front"""
        n = np.asarray(n, float); k = s.d @ n; t = (h - s.o @ n) / np.where(abs(k) < 1e-9, 1e-9, k); i = np.nonzero((k < 0) & (t > 1e-3) & (t < s.t) & (t < far))[0]
        if len(i): p = s.o + s.d[i] * t[i][:, None]; s.put(i, t[i], np.tile(n, (len(i), 1)), skin, np.concatenate([p, np.tile(n, (len(i), 1))], 1))
    def solid(s, dist, c, r, skin, steps=48, eps=.004):
        """anything that can say how far a point is from it, inside a ball about c"""
        c = np.asarray(c, float); i = s.near(c, r)
        if not len(i): return
        q = s.o - c; b = s.d[i] @ q; k = np.sqrt(np.maximum(0, b * b - (q @ q - r * r))); t = np.maximum(1e-3, -b - k); end = -b + k; live = np.arange(len(i)); hit = np.zeros(len(i), bool)
        for _ in range(steps):
            x = dist(s.o + s.d[i[live]] * t[live][:, None]); on = x < eps; hit[live[on]] = True; live = live[~on]; t[live] += x[~on] * .92; live = live[t[live] < end[live]]
            if not len(live): break
        j = np.nonzero(hit)[0]; j = j[t[j] < s.t[i[j]]]
        if not len(j): return
        p = s.o + s.d[i[j]] * t[j][:, None]; e = .006; K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float); n = sum(np.outer(dist(p + k * e), k) for k in K); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; s.put(i[j], t[j], n, skin, np.concatenate([p, n], 1))
    def at(s): return s.o + s.d * np.minimum(s.t, 1e5)[:, None]
    def light(s, amb=.1, suns=(), lamps=(), fog=0., rim=0., mist=0.):
        """suns: (from where, how strong); lamps: (where, how strong, how far it carries)"""
        on = s.id >= 0; n = s.n[on]; L = np.full(on.sum(), float(amb)); p = s.o + s.d[on] * s.t[on][:, None]
        for d, g in suns: L += g * np.maximum(0, n @ unit(np.asarray(d, float)))
        for c, g, r in lamps: q = np.asarray(c, float) - p; l = np.sqrt((q * q).sum(1)) + 1e-6; L += g * np.maximum(0, .12 + .88 * (n * q).sum(1) / l) / (1 + (l / r) ** 2)
        L *= s.a[on]
        if rim: L += rim * np.maximum(0, 1 + (n * s.d[on]).sum(1)) ** 3
        if fog: k = np.exp(-fog * s.t[on]); L = L * k + mist * (1 - k)
        o = np.zeros(len(s.t)); o[on] = L; return o + s.e
    def seen(s, L, gain=1., hot=None): return quant(down(L), down(s.h if hot is None else hot), gain)
    def mask(s): return down((s.id >= 0).astype(float))
    def edges(s):
        """dots where one thing ends in front of another"""
        t = np.minimum(s.t, 1e4).reshape(H * SS, W * SS)[::SS, ::SS]; q = np.pad(t, 1, mode='edge'); return (q[1:-1, 2:] - t > .12 * t) | (q[:-2, 1:-1] - t > .12 * t) | (q[1:-1, :-2] - t > .12 * t)
def down(a): return a.reshape(H, SS, W, SS).mean((1, 3))
def ball_(p, c, r):
    """about how far from a ball of three sizes"""
    r = np.asarray(r, float); q = (p - np.asarray(c, float)) / r; k = np.sqrt((q * q).sum(1)); return (k - 1) * r.min() if r.min() == r.max() else (k * (k - 1)) / (np.sqrt(((q / r) ** 2).sum(1)) + 1e-9)
def rod(p, a, b, r0, r1=None):
    a = np.asarray(a, float); b = np.asarray(b, float); r1 = r0 if r1 is None else r1; q = p - a; e = b - a; h = np.clip(q @ e / (e @ e), 0, 1); return np.sqrt(((q - h[:, None] * e) ** 2).sum(1)) - (r0 + (r1 - r0) * h)
def melt(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def cut(a, b, k=.02): return -melt(-a, b, k)
