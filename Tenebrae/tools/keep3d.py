"""The castle as a solid thing, for the films of the endings: on its rock in the sea, lit or dark, falling to pieces or rising.  It is cut into blocks from the beginning, so that it can come apart."""
from ray import *
def _blocks():
    """-> (what, middle or foot, sizes, how it is painted)"""
    o = []; r = np.random.RandomState(4)
    def wall(x0, x1, y0, y1, z, dz, n, m, kind='wall'):
        for i in range(n):
            for j in range(m): o.append(('box', V(x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (j + .5) / m, z), V((x1 - x0) / n / 2, (y1 - y0) / m / 2, dz), kind))
    def tower(x, z, y0, y1, r, cap, parts=2):
        for j in range(parts): a = y0 + (y1 - y0) * j / parts; o.append(('cyl', V(x, a, z), (r, r, (y1 - y0) / parts), 'tower'))
        o.append(('cyl', V(x, y1, z), (r * 1.22, r * 1.22, .35), 'plain')); o.append(('cyl', V(x, y1 + .35, z), (r * 1.25, 0., cap), 'roof'))
    wall(-6.5, 4.5, 2.2, 5.2, 0, 2.4, 5, 2); wall(-5, 2.6, 5.2, 7.2, .4, 1.8, 4, 1)          # the long house, and the one on top of it
    wall(-1.9, 1.1, 7.2, 11.2, .6, 1.4, 1, 2, 'keep'); o.append(('pyr', V(-.4, 11.2, .6), (1.9, 0., 3.2), 'roof'))                                    # the bell's tower, a clock on it
    tower(-6.6, -1.8, 1.6, 7.8, .95, 2.6); tower(-3.8, -1.2, 5, 9.2, .62, 2.1); tower(4.4, -1.9, 1.8, 8.8, 1.05, 3.1); tower(2.7, 1.2, 5, 10.2, .7, 2.6); tower(-5.4, 1.8, 4, 9.6, .8, 2.6); tower(1.9, -2.2, 1.6, 5.8, .6, 1.7, 1); tower(-2.6, -2.5, 1.6, 6.2, .7, 1.9, 1)
    o.append(('box', V(7.2, 2.6, -.2), V(2.4, .5, 1.6), 'plain')); o.append(('cyl', V(7.2, 3.1, -.2), (2., 2., .9), 'glass')); o.append(('dome', V(7.2, 4., -.2), (2., 1.9, 2.), 'glass'))      # the Glasshouse
    o.append(('box', V(-.4, 2.6, -2.7), V(1.0, 1.1, .4), 'gate')); return o
BLOCKS = _blocks(); N = len(BLOCKS); RN = np.random.RandomState(8).rand(N, 6)
ROCK = [(V(-1.5, -.6, .3), V(8.6, 3.0, 4.6)), (V(5.6, -.6, 0), V(5.2, 2.9, 3.4)), (V(-7.5, -1, .5), V(3.6, 2.6, 3.4)), (V(1, -4.5, .3), V(6.8, 5.4, 3.8)), (V(-3, -7, .5), V(3.4, 4.2, 2.4))]
def lit(ids, on, seed): return hash3(ids, seed, 3) < on
def stone(kind, k, on, hot=1.):
    """on: how many of its windows are lit, 0 to 1"""
    def f(q, P):
        p, n = q[:, :3], q[:, 3:]; a = np.full(len(p), .9); h = np.zeros(len(p)); e = np.zeros(len(p)); c = BLOCKS[k][1]; s = BLOCKS[k][2]
        side = abs(n[:, 1]) < .5; y = p[:, 1] + (c[1] if kind in ('wall', 'keep') else c[1]); u = np.where(abs(n[:, 2]) > .5, p[:, 0] + c[0], p[:, 2] + c[2]) if kind in ('wall', 'keep', 'gate', 'plain') else np.arctan2(p[:, 0], p[:, 2]) * (s[0] if np.ndim(s[0]) == 0 else 1)
        if kind == 'wall':
            a[side & (np.mod(y, 1.5) < .13)] = .4; g = np.mod(u, 1.1) - .55; w = side & (abs(g) < .19) & (np.mod(y, 1.5) > .5) & (np.mod(y, 1.5) < 1.12); z = lit(np.floor(u / 1.1), on, np.floor(y / 1.5)); a[w] = .06; h[w & z] = hot; e[w & z] = .52
        elif kind == 'keep':
            f_ = side & (n[:, 2] < -.5); r = np.hypot(p[:, 0], (y - 10.1)); a[side & (np.mod(y, 1.3) < .12)] = .42; m = f_ & (r < 1.02); a[m] = 1.; e[m] = .3 + .25 * (on > .02); m = f_ & (r < .8); a[m] = .1; e[m] = 0; m = f_ & (r < .8) & ((abs(p[:, 0]) < .1) & (y > 10.1) | (abs(y - 10.1) < .1) & (p[:, 0] > 0)); h[m] = 1; e[m] = .5 * (on > .02) + .1
            w = side & (abs(p[:, 0] if False else u + .4) < .34) & (y > 7.7) & (y < 8.7); a[w] = .05; h[w & (on > .05)] = hot; e[w & (on > .05)] = .5
        elif kind == 'tower': a[np.mod(y, 1.4) < .12] = .42; g = np.mod(u, 1.0) - .5; w = (abs(g) < .15) & (np.mod(y, 1.9) > .7) & (np.mod(y, 1.9) < 1.4); z = lit(np.floor(u), on, np.floor(y / 1.9) + 9 * k); a[w] = .06; h[w & z] = hot; e[w & z] = .52
        elif kind == 'roof': a[:] = .6; a[np.mod(y, .8) < .16] = .25
        elif kind == 'glass': g = (abs(np.mod(np.arctan2(p[:, 0], p[:, 2]) * 2.55, 1) - .5) > .36) | (np.mod(y, 1.05) < .16); a[:] = np.where(g, 1., .12); e[g] = .12; m = ~g & (on > .3); e[m] = .2 * on; h[m] = 0
        elif kind == 'gate': m = side & (abs(p[:, 0]) < .55) & (p[:, 1] < .5 - 1.2 * abs(p[:, 0]) ** 2); a[m] = .04; h[m & (on > .05)] = hot; e[m & (on > .05)] = .5
        return a, h, e
    return f
def crag(q, P): a = .5 + .22 * np.sin(P[:, 0] * 2.1 + np.sin(P[:, 1] * 3.1) * 1.4) * np.sin(P[:, 1] * 2.7 + P[:, 2] * 1.7) + .16 * np.sin(P[:, 0] * 5.3 + P[:, 1] * 4.1); return a, np.zeros(len(a)), np.zeros(len(a))
def castle(v, on=1., up=0., move=None, dark=None, M=None, rock=True):
    """on: windows lit, a number or a function of the block's middle; up: how high above its place; move(k, c) -> where block k has gone, how it lies, or None: it is no more"""
    if rock:
        for c, r in ROCK: v.ball(c + V(0, up, 0), r, skin=crag)
    for k, (w, c, s, kind) in enumerate(BLOCKS):
        q = np.zeros(3), None
        if move:
            q = move(k, c)
            if q is None: continue
        o = on(c, k) if callable(on) else on; sk = stone(kind, k, o); C = c + q[0] + V(0, up, 0)
        if w == 'box': v.box(C, s, q[1], sk)
        elif w == 'cyl': v.cone(C, s[0], s[1], s[2], q[1], sk)
        elif w == 'pyr': v.cone(C, s[0], s[1], s[2], q[1], sk)
        else: v.ball(C, s, q[1], sk)
SKYMOON = unit(V(.35, .36, 1))
def heaven(v, t=0, moon=SKYMOON, size=.12, hot=0, stars=.0035, glow=.0):
    """what is behind everything: -> light and heat for the looks that met nothing"""
    d = v.d; L = np.zeros(len(d)); h = np.zeros(len(d)); m = unit(moon); c = d @ m; r = np.arccos(np.clip(c, -1, 1)); a = np.floor(np.arctan2(d[:, 0], d[:, 2]) * 58); b = np.floor(d[:, 1] * 40); s = (hash3(a, b) < stars * 9) & (d[:, 1] > .02); fx = np.mod(np.arctan2(d[:, 0], d[:, 2]) * 58, 1); fy = np.mod(d[:, 1] * 40, 1); L[s & (abs(fx - .5) < .3) & (abs(fy - .5) < .3)] = 1.2
    if glow: L += glow * np.exp(-r / .3)
    x = unit(np.cross([0, 1, 0], m)); y = np.cross(m, x); u, w = d @ x / size, d @ y / size; k = r < size; L[k] = 1.; h[k] = hot
    for a, b, q in ((-.35, .3, .26), (.3, -.1, .32), (-.15, -.45, .2), (.42, .5, .15), (-.6, -.15, .14)): z = k & ((u - a) ** 2 + (w - b) ** 2 < q * q); L[z] = .62 if not hot else .5
    e = v.id < 0; return np.where(e, L, 0), np.where(e, h, 0)
def sea(v, t, h=0., moon=SKYMOON, bright=.0, spark=1., far=400):
    """the water, with the moon in it"""
    v.plane((0, 1, 0), h, skin=lambda q, P: _water(q, P, t, v.o, moon, bright, spark), far=far); v.wet = v.id == v.k
def _water(q, P, t, o, moon, bright, spark):
    """long low waves, drawn as short strokes that thin out towards the horizon; and the moon's road, broken by them"""
    x, z = P[:, 0], P[:, 2]; l = np.hypot(x - o[0], z - o[2]); k = max(.6, abs(o[1])); y = k / l * 64 * 1.2 / 1.5                             # rows under the horizon
    s = np.sin(x / l * 34 + np.floor(y * 1.01) * 2.4 + t * .05 * (1 + np.floor(y) % 3 * .5)) + .6 * np.sin(x / l * 13 - t * .07 + np.floor(y) * 1.3); d = np.arctan2(x - o[0], z - o[2]) - math.atan2(moon[0], moon[2]); g = np.exp(-(d / (.10 + y * .0035)) ** 2)
    e = np.where(y < 1.3, .5, np.where((np.floor(y) % 2 < 1) & (s > .25), .5, np.where(s > 1.1, .5, bright))); r = np.sin(np.floor(y) * 5.1 + t * .23) * .5 + np.sin(np.floor(y) * 2.3 - t * .31) * .5; e = np.where((g + .5 * r > .55) & (g > .2), spark, e); return np.zeros(len(x)), np.zeros(len(x)), e
def dress(v, L, h, front=.5):
    """-> the picture, with a thin light line where solid things end in the dark"""
    p = v.seen(L, 1., h); e = v.edges() & ((v.id >= 0) & ~getattr(v, 'wet', np.zeros(len(v.id), bool))).reshape(H * SS, W * SS)[::SS, ::SS]; p[e & (p == DK)] = MD; return p
def sheet(pics, name, cols=6):
    """pics: (colours, set)"""
    from PIL import Image; from paint import PAL
    s = Image.new('RGB', (cols * 262, -(-len(pics) // cols) * 169))
    for i, (p, c) in enumerate(pics): s.paste(Image.fromarray(PAL[c][p]).resize((256, 165), 0), (i % cols * 262, i // cols * 169))
    s.save(name)
if __name__ == '__main__':
    import time; o = []; t0 = time.time()
    for i, (a, y, d, on) in enumerate(((-.5, 3, 15, 1), (0, 4, 14, .6), (.5, 7, 16, .3), (.9, 2, 14, .9), (-.2, 1.2, 12, .1), (.2, 14, 20, .8))):
        e = V(math.sin(a) * d, y, -math.cos(a) * d); v = View(e, (0, 6.4, 0), 1.05); castle(v, on); sea(v, i * 9); L = v.light(.05, [((-.8, .45, -.35), 1.25)]); q, h = heaven(v, glow=.42); o.append((dress(v, L + q, v.h + h), 0))
    print((time.time() - t0) / 6); sheet(o, 'build/look_castle.png', 3)
