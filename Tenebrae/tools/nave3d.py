"""The great nave of the castle as a room one can fly through: pillars, vault, windows, candles, a carpet, a throne; standing, or coming down.  z is the way in."""
from keep3d import *; from ilse3d import fire
GAP, SIDE, WALL, HIGH_ = 5., 3., 5.2, 6.
def cold(q): return np.zeros(len(q))
def _floor(q, P):
    x, z = P[:, 0], P[:, 2]; c = abs(x) < 1.15; a = np.where((np.mod(np.floor(x / 1.25) + np.floor(z / 1.25), 2) < 1), .62, .12); a = np.where(c, .52, a); a = np.where(c & (abs(abs(x) - .98) < .07), 1.5, a); return a, c & (abs(abs(x) - .98) >= .07), cold(P)
def _wall(q, P):
    y, z = P[:, 1], P[:, 2]; u = np.mod(z, GAP) - GAP / 2; a = np.full(len(P), .42); w = (abs(u) < .95) & (y > 1.6) & (y < 5. - .9 * u * u); f = w & ((abs(u) < .07) | (np.mod(y, 1.1) < .1)); e = np.where(w & ~f, .16, 0.); return np.where(w, .1, a), np.zeros(len(P)), e
def _end(q, P):
    """the far wall: a rose of coloured glass"""
    x, y = P[:, 0], P[:, 1] - 6.; r = np.hypot(x, y); a = np.arctan2(y, x) * 6 / math.pi; g = (r < 2.7) & (abs(np.mod(a, 1) - .5) < .38) & (abs(r - 1.5) > .14) | (r < .5); h = g & (np.mod(np.floor(a) + (r > 1.5), 2) < 1); return np.where((r > 2.7) & (r < 3.1), 1.2, .3), h, np.where(g, np.where(h, .5, .95), 0)
def _roof(q, P): z = np.mod(P[:, 2], GAP); r = (abs(z - GAP / 2) > GAP / 2 - .3); x = abs(np.mod(P[:, 2] + abs(P[:, 0]) * .9, GAP) - GAP / 2) < .16; return np.where(r, 1., np.where(x, .6, .10)), np.zeros(len(P)), cold(P)
def _shaft(q, P): a = np.arctan2(q[:, 0], q[:, 2]) * 8 / math.pi; return np.where(abs(np.mod(a, 1) - .5) < .16, .5, 1.15), np.zeros(len(P)), cold(P)
def nave(v, z1=60, tilt=None, gone=None, first=None):
    """z1: how long; tilt(side, i) -> how far pillar i has leaned over; gone(side, i, part)"""
    v.plane((0, 1, 0), 0, _floor); v.plane((1, 0, 0), -WALL, _wall); v.plane((-1, 0, 0), -WALL, _wall)
    o, d = v.o, v.d; A = d[:, 0] ** 2 + d[:, 1] ** 2; oy = o[1] - 4.6; B = o[0] * d[:, 0] + oy * d[:, 1]; C = o[0] ** 2 + oy ** 2 - WALL * WALL; q = B * B - A * C; t = np.where(q > 0, (-B + np.sqrt(np.maximum(q, 0))) / np.maximum(A, 1e-9), 1e9); y = oy + d[:, 1] * t; i = np.nonzero((q > 0) & (y > 0) & (t < v.t))[0]
    p = o + d[i] * t[i][:, None]; n = np.stack([-p[:, 0], -(p[:, 1] - 4.6), np.zeros(len(i))], 1) / WALL; v.put(i, t[i], n, _roof, np.concatenate([p, n], 1))
    v.plane((0, 0, -1), -z1 - 1.5, _end)
    for i in range(max(0, int(o[2] // GAP) - 1), int(z1 / GAP) + 1):
        for s in (-1, 1):
            c = V(s * SIDE, 0, i * GAP); M = None; a = tilt(s, i) if tilt else 0
            if a: M = about((.35 * s, 0, s * 1.), a)
            R = np.eye(3) if M is None else M; v.box(c + R @ V(0, .22, 0), (.62, .22, .62), M, .9); v.cone(c + R @ V(0, .44, 0), .42, .38, 4.6, M, _shaft); v.box(c + R @ V(0, 5.2, 0), (.66, .2, .66), M, .95)
def candle3(v, c, lit, t, k=1.):
    """a candle on a tall stand"""
    c = np.asarray(c, float); v.cone(c, .3 * k, .08 * k, .14 * k, None, .6); v.cone(c, .06 * k, .06 * k, 1.3 * k, None, .6); v.cone(c + V(0, 1.3 * k, 0), .2 * k, .2 * k, .06 * k, None, .8); v.cone(c + V(0, 1.36 * k, 0), .1 * k, .1 * k, .5 * k, None, 1.3); lit > 0 and fire(v, c + V(0, 1.98 * k, 0), .30 * k * lit, t)
if __name__ == '__main__':
    import time; t0 = time.time(); o = []
    for i in range(6):
        z = i * 5 + 1.7; v = View((.5 * math.sin(i), 2.2, z), (0, 2.5, z + 9), 1.05, .05 * math.sin(i)); nave(v, tilt=(lambda s, k: max(0, .5 - .2 * (k * GAP - z) / GAP) * (hash3(k, s) > .3) + .001) if i > 3 else None); lamps = []
        for k in range(int(z // GAP), 12):
            for s in (-1, 1): g = 1. if k * GAP - z < 18 else 0; candle3(v, (s * 2., 0, k * GAP + 2.5), g, i * 5 + k); g and lamps.append((V(s * 2., 2.1, k * GAP + 2.5), 1.0, 2.6))
        L = v.light(.05, [], lamps, fog=.02); o.append((dress(v, L, v.h), 0))
    print((time.time() - t0) / 6); sheet(o, 'build/look_nave.png', 3)
