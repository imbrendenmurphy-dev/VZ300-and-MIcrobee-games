"""Particles, and the marks on the map.  A pattern: how many pictures, where each picture's list is; a list: how many dots, then for each dx * 4 + colour, dy.  Worked out here once; src/extra.asm only puts the dots down.
py tools/fx.py   -> build/fx.png"""
import numpy as np
G, Y, B, R = 0, 1, 2, 3
def lst(d):
    d = [(x, y, c) for x, y, c in d if -32 <= x <= 31 and -100 < y < 100]; return bytes([len(d)]) + b''.join(bytes(((x * 4 | c) & 255, y & 255)) for x, y, c in d)
def dedupe(d):
    o = {}
    for x, y, c in d: o.setdefault((x, y), c)
    return [(x, y, c) for (x, y), c in o.items()]
def big(L=20):
    """an explosion: sparks thrown up and out that cool from yellow to red to dark, and lumps that fall, bounce once and lie"""
    r = np.random.default_rng(11); P = []; out = []
    for i in range(15):
        a = i * 2.4 + r.random() * .6; lump = i % 3 == 0; v = (.55 + .6 * r.random()) * (.8 if lump else 1.25); P.append([0., 0., 3., np.cos(a) * v * 1.7, np.sin(a) * v * .75, 1.1 + 1.2 * r.random(), lump, int(r.integers(12, 18)) if not lump else int(r.integers(17, L + 1))])
    for t in range(L):
        d = []
        for p in P:
            x, y, z, vx, vy, vz, lump, life = p; p[0] += vx; p[1] += vy; p[2] += vz; p[5] -= .19; p[3] *= .97; p[4] *= .97
            if p[2] < 0: p[2] = 0; p[5] = -p[5] * .4 if lump and p[5] < -.6 else 0; p[3] *= .4; p[4] *= .4
            if t >= life: continue
            u, w = int(round(p[0])), int(round(p[1] - p[2])); c = (R if t < 9 else B) if lump else Y if t < 5 else R if t < life - 4 else B; d.append((u, w, c))
            if lump and t < 15: d.append((u + 1, w, B))
            elif not lump and 1 < t < 5: d.append((int(round(p[0] - p[3])), int(round(p[1] - p[2] - p[4] + p[5] + .19)), R))         # a short tail
        out.append(dedupe(d))
    return out
def spurt(seed, n, L, v, up, g, cols, spread=6.28, a0=0.):
    r = np.random.default_rng(seed); P = [(a0 + spread * (i + r.random() * .7) / n, v * (.6 + .6 * r.random()), up * (.5 + .7 * r.random()), L - int(r.integers(0, L // 3 + 1))) for i in range(n)]; out = []
    for t in range(1, L + 1): out.append(dedupe([(int(round(np.cos(a) * s * t * 1.2)), int(round(np.sin(a) * s * t * .55 - u * t + g * t * t / 2)), cols[min(len(cols) - 1, (t - 1) * len(cols) // L)]) for a, s, u, l in P if t <= l]))
    return out
def smoke(L=18):
    """a wisp: goes up, leans to the right as the burning wells' smoke does, comes apart"""
    out = []
    for t in range(L):
        u, w = int(round(.05 * t ** 1.5 + np.sin(t * .8) * .6)), -int(round(t * .75)); d = [(u, w, R if t < 3 else Y if t < 11 else B), (u + 1, w, Y if t < 3 else B)]
        if 1 < t < 13: d.append((u, w - 1, B))
        if 2 < t < 12: d.append((u - 1, w, B))
        if 4 < t < 11: d.append((u + 1, w + 1, B))
        out.append(d if t < L - 4 or t % 2 else [])
    return out
def trail(L=8): return [[(0, 0, Y), (1, 0, Y), (0, 1, R)], [(0, 0, R), (1, 0, Y)], [(0, 0, R), (1, 0, B)], [(0, 0, B), (1, -1, B)], [(0, -1, B), (1, -1, B)], [(0, -1, B)], [(1, -2, B)], [(1, -2, B)]][:L]
def ring(L=9):
    """dust that the rotor blows out over the ground"""
    return [[(int(round(np.cos(a) * (4 + 1.5 * t))), int(round(np.sin(a) * (2 + .7 * t))) + (t < 4 and i % 2), (Y, B)[i % 2]) for i, a in enumerate(np.arange(8) * np.pi / 4 + .3) if (i + t) % 3 or t < 4] for t in range(L)]
def art(rows, edge=False):
    h, w = len(rows), len(rows[0]); K = dict(Y=Y, B=B, R=R, G=G); return [(x - w // 2, y - h // 2, K[c]) for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.']
def corners(a, b, n, m): return [(sx * (a - i), sy * b, R) for sx in (-1, 1) for sy in (-1, 1) for i in range(n)] + [(sx * a, sy * (b - j), R) for sx in (-1, 1) for sy in (-1, 1) for j in range(1, m)]
BIG = big()
SMALL = dict(SPARK=spurt(3, 7, 7, 1.5, 1.1, .28, (Y, R, R, B)), SMOKE=smoke(), DUST=spurt(5, 4, 6, .7, .9, .3, (Y, B, B)), TRAIL=trail(), RING=ring())
MARKS = dict(MK_TGT=art(('.BBB.', 'BRRRB', 'BRRRB', 'BRRRB', '.BBB.')), MK_MAN=art(('.BBB.', 'BYYYB', 'BBYBB', 'BYBYB', '.BBB.')), MK_PAD=art(('BBBBB', 'BYBYB', 'BYYYB', 'BYBYB', 'BBBBB')), MK_US=art(('..BBBBB..', '.BYYRYYB.', 'BBBRRRBBB', 'BRRRRRRRB', 'BBBRRRBBB', '..BYYYB..', '...BBB...')),
             MK_BOX0=corners(5, 4, 3, 2), MK_BOX1=corners(7, 5, 3, 2), MK_BIG0=corners(12, 8, 4, 3), MK_BIG1=corners(14, 9, 4, 3))
def pattern(p, at):
    """-> bytes: pictures, dw a list for each, the lists (equal ones once)"""
    seen = {}; body = b''; ptr = b''
    for d in p:
        q = lst(d)
        if q not in seen: seen[q] = at + 1 + 2 * len(p) + len(body); body += q
        ptr += seen[q].to_bytes(2, 'little')
    return bytes([len(p)]) + ptr + body
def tumble(L=22, z=12.):
    """the tail, broken off: turns over as it falls, and lies there"""
    out = []; x = y = 0.; vz = .7
    for t in range(L):
        a = t * .62 if z > 0 else 6.0; d = []
        for i in range(-3, 4):
            u, w = x + np.cos(a) * i, y - z + np.sin(a) * i * .6; d.append((int(round(u)), int(round(w + 12)), R if i < 1 else B))
        if t < 9: d.append((int(round(x - 1)), int(round(y - z + 11)), Y))
        out.append(dedupe(d)); x -= .55 if z > 0 else 0; z = max(0, z + vz); vz -= .17
    return out
def blade(L=18):
    """one of its blades, thrown off at the impact"""
    out = []; x = z = 0.; vz = 2.1
    for t in range(L):
        a = t * 1.05 if z > 0 or t == 0 else .5; out.append(dedupe([(int(round(x + np.cos(a) * i)), int(round(-z + .35 * t + np.sin(a) * i * .5)), B if abs(i) < 3 else Y) for i in range(-3, 4)])); x += 1.25 if z > 0 or t == 0 else 0; z = max(0, z + vz); vz -= .25
    last = [d for d in out]; return last
def splash(L=10):
    """water thrown up in a crown"""
    out = []
    for t in range(L):
        d = []
        for i, a in enumerate(np.arange(8) * np.pi / 4 + .2):
            r = 2 + .55 * t; h = (1.5 + .5 * (i % 3)) * t - .13 * t * t
            if h > 0 and t < 15: d += [(int(round(np.cos(a) * r)), int(round(np.sin(a) * r * .4 - h)), Y)] + ([(int(round(np.cos(a) * r * .8)), int(round(np.sin(a) * r * .3 - h * .6)), G)] if t < 9 and i % 2 else [])
        out.append(dedupe(d))
    out[-1] = []; return out
CRASH = dict(p_tail=tumble(), p_blade=blade(), p_splash=splash())
def spray(L=8):
    """water that the rotor beats up: a ring of drops that runs out, some of them in the air"""
    out = []
    for t in range(L):
        d = []
        for i, a in enumerate(np.arange(8) * np.pi / 4 + .15):
            if t > 4 and (i + t) % 2: continue
            r = 5.5 + 1.25 * t + .8 * (i % 2); h = (1 + i % 3) * .9 * (t + .4) - .32 * (t + .4) ** 2; d.append((int(round(np.cos(a) * r)), int(round(np.sin(a) * r * .45 - max(0, h))), G if t > 5 else Y))
        out.append(dedupe(d))
    return out
def shade(w=5.8, h=2.6): return [(x, y, B) for y in range(-3, 4) for x in range(-7, 8) if (x / w) ** 2 + (y / h) ** 2 <= 1 and (x + y) % 2 == 0]
SMALL['SPRAY'] = spray()
def calm(art, w, h):
    """small, without the dots of a mixed colour: what there is most of, a little of its neighbours counted in"""
    H, W = art.shape; ys = np.arange(H) * h // H; xs = np.arange(W) * w // W; o = np.bincount(((ys[:, None] * w + xs[None]) * 4 + art).ravel(), minlength=h * w * 4).reshape(h, w, 4).astype(float); o /= o.sum(-1, keepdims=True); p = np.pad(o, ((1, 1), (1, 1), (0, 0)), mode='edge')
    o = o + .28 * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]); return (o * np.array([1.15, 1.35, 1, 1])).argmax(-1)
def maps(wl):
    """each world whole on one picture, then the same dark, for what is to be done to stand out.  Stages lie on their side, north to the right"""
    import films; a = []
    for n in wl:
        im = np.full((56, 128), B)
        if n == 'w1': im[:] = films.thumb(wl[n][0], 128, 56)
        elif n == 'w2': im[:] = calm(wl[n][0], 128, 56)
        else: im[13:43] = films.thumb(wl[n][0].T[:, ::-1], 128, 30); im[12] = im[43] = Y
        a.append(im)
    yy, xx = np.mgrid[:56, :128]; dark = [np.where((im == Y) & ((xx + yy) % 2 == 0), G, np.where((im == G) & (yy % 2 == 0) & ((xx + yy // 2) % 2 == 0), G, B)) for im in a]
    return [films.unit(im) for im in a + dark]
if __name__ == '__main__':
    import os; from PIL import Image; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); RGB = np.array([(7, 220, 20), (240, 240, 40), (40, 30, 220), (200, 30, 30)], np.uint8); rows = []
    for n, p in [('BIG', BIG), *SMALL.items(), *CRASH.items(), ('MARKS', list(MARKS.values()))]:
        row = []
        for d in (p + [[]] * 24)[:24]:
            a = np.full((40, 44), Y if n != 'DUST' else G)
            for x, y, c in d:
                if 0 <= x + 22 < 44 and 0 <= y + 30 < 40: a[y + 30, x + 22] = c
            row.append(a)
        rows.append(np.hstack(row)); print(n, len(pattern(p, 0)), 'bytes, at most', max(map(len, p)), 'dots')
    a = np.vstack(rows); Image.fromarray(RGB[a]).resize((a.shape[1] * 2, a.shape[0] * 3), 0).save('build/fx.png')
