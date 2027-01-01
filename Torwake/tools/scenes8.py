"""The bird's flights: from the part of the land we are in to any of the four lookouts, in each of the four ages (64 in all, six seconds each).  Up with a turn about the place we leave, low over all that lies between, once about the lookout, and down
until the picture is the game's own, dot for dot.  The land, the lookouts and the bird are painted by tools/easel/Ride.cs; here is where the camera goes, and the bird before it."""
from brush import *
import sprites as S, paint as P, scenes6 as S6, functools, os
N = 150; AGES = ('green', 'grey', 'crown', 'gone'); T_ = P.TOWERS
def view0(j):
    """the corner of the game's view when we stand at lookout j (src/game.asm: camera)"""
    x, y = T_[j][0], T_[j][1] + 8; return int(min(max(x - 64, 0), P.W - 128)) & ~1, int(min(max(y - 32, 0), P.H - 56))
def keys(i, j):
    a, b = T_[i], T_[j]; vx, vy = view0(j); end = (vx + 64, vy + 30)
    if i == j:                                                                           # only round about: away over the land, and back
        m = (min(max(a[0] + (260 if a[0] < 1500 else -260), 100), P.W - 100), min(max(a[1] + (150 if a[1] < 500 else -150), 80), P.H - 80)); h = math.degrees(math.atan2((m[0] - a[0]) * 2, -(m[1] - a[1]) * 3))
        return [(0, a[0], a[1], 1.0, h - 110, 82), (22, a[0], a[1] - 6, 2.0, h - 55, 48), (48, lerp(a[0], m[0], .45), lerp(a[1], m[1], .45), 1.9, h, 19), (74, m[0], m[1], 2.1, h + 100, 17), (100, lerp(b[0], m[0], .3), lerp(b[1], m[1], .3), 2.0, h + 200, 21), (124, b[0], b[1] - 8, 1.5, h + 275 + (360 - (h + 275)) * .3, 42), (142, *end, 1.25, 360, 88), (149, *end, 1., 360, 90)]
    dx, dy = (b[0] - a[0]) * 2, (b[1] - a[1]) * 3; h = math.degrees(math.atan2(dx, -dy)); far = math.hypot(dx, dy); w = 1 if h > 0 else -1; s = min(3.4, 1.7 + far / 1900.); e = 360 * round((h + w * 150) / 360.)
    q = lambda t, o=0: (a[0] + (b[0] - a[0]) * t - o * dy / far * 30, a[1] + (b[1] - a[1]) * t + o * dx / far * 20)        # (not quite straight: it swings out a little)
    return [(0, a[0], a[1], 1.0, h - w * 120, 82), (22, a[0], a[1] - 6, 2.1, h - w * 50, 46), (44, *q(.17, w), s, h - w * 8, 20), (68, *q(.50, w * 1.6), s, h + w * 7, 15), (92, *q(.84, w), s * .85, h + w * 14, 18), (112, b[0], b[1] - 10, 1.55, h + (e - h) * .45, 26), (128, b[0], b[1] - 6, 1.5, h + (e - h) * .8, 52), (142, *end, 1.22, e, 88), (149, *end, 1., e, 90)]
def upright(p): return ease((84 - p) / 24.)
def relief(p): return .02 + .78 * ease((90 - p) / 12.) * .28 + .78 * ease((84 - p) / 34.)
@functools.lru_cache(None)
def way(a, i, j):
    import relief as RL; K = keys(i, j); V_ = [S6.curve(K, f) for f in range(N)]; C = [S6.Cam(*v) for v in V_]; need = []
    for v, c in zip(V_, C):
        q = [c.o[:2] + d * (c.f[:2] * math.cos(t) + c.r[:2] * math.sin(t)) for d in (0, 110, 220, 330) for t in ((-.5, 0, .5) if d else (0,))]; need.append(max(0, max(RL.at(a, x / 2, -y / 3) for x, y in q) * relief(v[4]) + 46 - c.o[2]) * ease((89.9 - v[4]) / 8.))
    n = np.pad(np.array(need), 30, 'edge'); n = np.array([n[k:k + 21].max() for k in range(len(n) - 20)]); k = np.exp(-(np.arange(-20, 21) / 8.) ** 2); n = np.convolve(n, k / k.sum(), 'valid')[:N]; n = n * np.array([ease((N - 1 - f) / 16.) for f in range(N)])
    o = []; ph = 0
    for f in range(N):
        x, y, s, h, p = V_[f]; c = S6.Cam(x, y, s, h, p - 9 * ease((34 - p) / 14.)); c.o = C[f].o + np.array([0, 0, n[f]]); turn = (V_[min(N - 1, f + 3)][3] - V_[max(0, f - 3)][3]) / 6.
        # the bird: it comes up from below, leads, leans into every turn, and goes down at the lookout's door
        up, dn = ease(f / 20.), ease((f - 126) / 20.); d = lerp(lerp(430, 255, up), 760, dn); glide = ease((f - 46) / 12.) * (1 - ease((f - 84) / 12.)); ph += .62 - .42 * glide - .2 * dn
        bx = 13 * math.sin(f * .052 + i) * (1 - dn) + 4.2 * turn * (1 - dn); by = lerp(lerp(-50, -16, up), -3, dn) + 5 * math.sin(f * .11) * (1 - dn); fl = math.sin(ph) * (1 - .8 * glide) + .22 * glide
        o.append([*c.o, *c.f, *c.r, *c.u, relief(p), upright(p), h, p, bx, by, d, math.radians(float(np.clip(turn * 7, -50, 50))), math.radians(p - 9 * ease((34 - p) / 14.) - 4), math.radians(float(np.clip(turn * 11, -48, 48))), fl, 0])
    return np.array(o, '<f4')
def ways():
    """for tools/easel/Ride.cs: the sixteen of an age one after the other"""
    import relief as RL; RL.make(); os.makedirs('build/ink', exist_ok=True)
    for a, n in enumerate(AGES):
        w = np.concatenate([way(a, i, j) for i in range(4) for j in range(4)]); w[:, :16].tofile('build/ink/way_ride_%s.bin' % n); w[:, 16:].tofile('build/ink/bird_ride_%s.bin' % n)
@functools.lru_cache(4)
def land(a): return np.load('build/land.npz')['img'][a]
def last(a, j):
    """what the game shows when we have landed"""
    x, y = view0(j); I = np.full((64, 128), B, np.uint8); I[:56] = land(a)[y:y + 56, x:x + 128]; I[56] = Y; h = S.HERO[0]; art(I, h, T_[j][0] - x - len(h[0]) // 2, T_[j][1] + 9 - y - len(h), dict(G=G, Y=Y, B=B, R=R)); return I
def ride(a, i, j, f, n):
    import easel; I, c, _ = easel.get('Ride' + AGES[a].capitalize(), (i * 4 + j) * N + f); S6.fade_in(I, f)
    t = ease((f - (n - 12)) / 10.)
    if t > 0: c = np.full(64, a & 1, np.uint8); I = np.where(TX < t * 1.02, last(a, j), I)
    return I, c
def shot(a, i, j):
    def s(f, n): return ride(a, i, j, f, n)
    return s
RIDES = [('ride_%d%d%d' % (a, i, j), [(shot(a, i, j), N)]) for a in range(4) for i in range(4) for j in range(4)]          # in the order of src/ov_away.asm: age, from, to
