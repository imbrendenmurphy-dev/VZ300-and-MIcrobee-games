"""The hill gets up: three films of 128 x 56 dots seen from the side.  0 the night before, 1 it is woken gently and walks into the sea, 2 it is woken badly.   py tools/giant.py -> build/giant.npz, build/giant.png
It is a figure of rounded limbs with joints, moved from pose to pose; distances are in units of half a dot across, a third of a dot down."""
import numpy as np, math, random, sys
from multiprocessing import Pool
W, H = 128, 56; X, V = np.meshgrid(np.arange(W) * 2 + 1., np.arange(H) * 3 + 1.5); BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32; T = np.tile(BAY, (H // 4, W // 4))
ease = lambda t: t * t * (3 - 2 * t); clamp = lambda t: min(1., max(0., t)); r0 = np.random.RandomState(4); NO = r0.rand(H, W)
# angles, 0 straight down, 90 forward (right), of: trunk (from the hip up, so 180 is upright), head, two upper arms, forearms, thighs, shins; then how high the hip is
LIE = dict(b=268, h=264, a1=88, f1=92, a2=88, f2=92, t1=92, s1=86, t2=96, s2=88, y=15)
SIT = dict(b=190, h=176, a1=20, f1=60, a2=-20, f2=-10, t1=88, s1=70, t2=96, s2=40, y=15)
CROUCH = dict(b=150, h=170, a1=30, f1=50, a2=10, f2=20, t1=70, s1=-40, t2=60, s2=-60, y=36)
STAND = dict(b=179, h=178, a1=4, f1=12, a2=-6, f2=4, t1=4, s1=-3, t2=-5, s2=-8, y=62)
mix = lambda p, q, t: {k: p[k] + (q[k] - p[k]) * t for k in p}
def walk(ph, lean=0):
    s, c = math.sin(ph), math.cos(ph); return dict(b=177 - lean, h=176 - lean, a1=-22 * s, f1=-22 * s + 16, a2=22 * s, f2=22 * s + 16, t1=24 * s, s1=24 * s - 26 * max(0, c), t2=-24 * s, s2=-24 * s - 26 * max(0, -c), y=61 - 3 * abs(s))
def giant(I, hx, ground, p, cols, eye=None, breath=0., clip=None):
    """draws it into I; hx: its hip, ground: the height of what it stands on.  cols: light, middle, dark"""
    d = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a))); go = lambda q, a, l: (q[0] + d(a)[0] * l, q[1] + d(a)[1] * l); hip = (hx, ground - p['y']); neck = go(hip, p['b'], 46); mid = go(hip, p['b'], 24); head = go(neck, p['h'], 17); parts = []
    def limb(at, a, b, l1, l2, r1, r2, z):
        k = go(at, a, l1); e = go(k, b, l2); parts.append((z, at, k, r1, r1 * .85)); parts.append((z, k, e, r1 * .85, r2)); return e
    sh = go(neck, p['b'] + 180, 6); f2 = limb(hip, p['t2'], p['s2'], 29, 30, 11, 7, -9); parts.append((-9, f2, (f2[0] + 9, f2[1] + 1), 6, 5)); limb(sh, p['a2'], p['f2'], 24, 24, 7.5, 6, -9)
    parts += [(0, hip, mid, 15 + breath, 17 + breath), (0, mid, sh, 17 + breath, 17), (0, neck, head, 8, 8), (1, head, go(head, p['h'], 4), 13, 12)]; nose = go(go(head, p['h'] - 90, 12), p['h'], -1); parts.append((1, head, nose, 5, 3))
    f1 = limb(hip, p['t1'], p['s1'], 29, 30, 12, 7.5, 7); parts.append((7, f1, (f1[0] + 9, f1[1] + 1), 6.5, 5)); limb(sh, p['a1'], p['f1'], 24, 25, 8, 6.5, 11)
    Z = np.full((H, W), -99.); L = np.zeros((H, W))
    for z, a, b, ra, rb in parts:
        qx, qy = b[0] - a[0], b[1] - a[1]; px, py = X - a[0], V - a[1]; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); r = ra + (rb - ra) * t; u, v = px - t * qx, py - t * qy; h = 1 - (u * u + v * v) / (r * r); k = h > 0; zz = z + np.sqrt(np.clip(h, 0, 1)) * r; m = k & (zz > Z); Z[m] = zz[m]; L[m] = (-(u + v * 1.1) / r * .62 + np.sqrt(np.clip(h, 0, 1)) * .35)[m]
    on = Z > -90
    for i in range(9):                                                                  # the wood on its head, and on its shoulders
        a = p['h'] + 100 - i * 15 + (20 if i > 6 else 0); q = go(go(head, p['h'], 3), a, 12); e = go(q, a, 8 + i % 3 * 2); qx, qy = e[0] - q[0], e[1] - q[1]; t = np.clip(((X - q[0]) * qx + (V - q[1]) * qy) / (qx * qx + qy * qy), 0, 1); m = np.hypot(X - q[0] - t * qx, V - q[1] - t * qy) < 3.6 * (1 - t) + .9; on |= m; L[m] = -.6 + .5 * (i % 2)
    if clip is not None: on &= clip
    L = L + (NO - .5) * .22; c = np.where(L > .42 + .22 * T, cols[0], np.where(L > -.12 + .5 * (T - .5), cols[1], cols[2])); e = on & ~(np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)); I[on] = c[on]; I[e] = cols[2]
    if eye is not None:
        q = go(go(head, p['h'] - 90, 6), p['h'], 3); m = np.hypot(X - q[0], (V - q[1]) * 1.2) < 3.3
        if clip is None or clip[m].all(): I[m] = eye
    return f1, f2, head
def bones(hx, ground, p, breath=0.):
    """the same figure as limbs in space, for tools/easel/Titan.cs: from, to (x right, y up from the foot of the picture's land, z away from us), how thick at either end"""
    d = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a))); go = lambda q, a, l: (q[0] + d(a)[0] * l, q[1] + d(a)[1] * l); hip = (hx, ground - p['y']); neck = go(hip, p['b'], 46); mid = go(hip, p['b'], 24); head = go(neck, p['h'], 17); o = []; add = lambda a, b, ra, rb, za, zb: o.append((a[0], 138 - a[1], za, b[0], 138 - b[1], zb, ra, rb)); sh = go(neck, p['b'] + 180, 6)
    add(hip, mid, 15 + breath, 17 + breath, 0, 0); add(mid, sh, 17 + breath, 15, 0, 0); add(neck, head, 8, 8, 0, 0); add(head, go(head, p['h'], 5), 13, 12.5, 0, 0); add(head, go(go(head, p['h'] - 90, 14), p['h'], -1), 5, 3, 0, 0); add(go(go(head, p['h'] - 90, 6), p['h'], -8), go(go(head, p['h'] - 90, 7), p['h'], -20), 6, 2.5, 0, 0)
    for z, t, s, a, f in ((-8, 't1', 's1', 'a1', 'f1'), (8, 't2', 's2', 'a2', 'f2')):
        k = go(hip, p[t], 29); e = go(k, p[s], 30); add(hip, k, 12, 9.5, z, z * 1.15); add(k, e, 9.5, 7, z * 1.15, z * 1.2); add(e, (e[0] + 10, e[1] + 1.5), 6.5, 5, z * 1.2, z * 1.3); z *= 2.; k = go(sh, p[a], 24); e = go(k, p[f], 22); add(sh, k, 8, 6.5, z * .9, z * 1.1); add(k, e, 6.5, 5, z * 1.1, z * 1.05); add(e, go(e, p[f], 6), 6, 4, z * 1.05, z)
    add(go(go(head, p['h'] - 90, 10.5), p['h'], 3), go(go(head, p['h'] - 90, 10.5), p['h'], 3.1), 2.4, 2.4, -5, -5); add(go(head, p['h'], 3), go(head, p['h'] + 60, 4), 12, 12, 0, 0); add(go(head, p['h'] + 30, 14), go(head, p['h'] + 30, 24), 0, 0, 0, 0); return o                                       # the last three: an eye, where its hair is, and which way that grows
def poses(film):
    """-> for each picture the bones, as src the scenes' own times have them (tools/scenes5.py: rise, sea, wrath)"""
    o = []
    for i in range(dict(rise=140, sea=175, wrath=200)[film]):
        if film == 'wrath':
            f = int(30 + i); keys = [(0, LIE), (10, LIE), (34, SIT), (40, SIT), (58, CROUCH), (76, STAND), (96, dict(STAND, a1=150, f1=170, a2=140, f2=165, h=190)), (118, dict(STAND, a1=150, f1=170, a2=140, f2=165, h=190)), (130, STAND)]
            w = clamp((f - 130) / 110.); hx = 70 + w * 190; up = clamp((f - 150) / 14) * clamp((176 - f) / 6); p = poseat(keys, f) if f < 130 else walk((f - 130) * .19, 6); hx = hx if f < 150 else 70 + 190 * (20 + max(0, f - 178)) / 110.
            if 150 <= f < 178: p = mix(walk(3.8, 6), dict(STAND, t1=84, s1=20, a1=-30, f1=-10, a2=60, f2=90, b=184), up)
            o.append(bones(hx, 141, p))
        else:
            f = int(28 + i * 1.05) if film == 'rise' else min(178 + i, 399); w = clamp((f - 176) / 205.); hx = 74 + w * 146; keys = [(0, LIE), (34, LIE), (92, SIT), (112, SIT), (146, CROUCH), (176, STAND)]; p = poseat(keys, f) if f < 176 else mix(STAND, walk((f - 176) * .155), clamp((f - 176) / 14)); gr = 140 + max(0, hx - 136) * 1.62 if f >= 176 else 140
            if f >= 176 and w > .28: p = mix(p, dict(p, a1=62, f1=74, a2=50, f2=66), clamp((w - .28) * 5) * clamp((.62 - w) * 6))
            o.append(bones(hx, gr, p, 1.5 * math.sin(f * .1) if f < 34 else 0.))
    return np.array(o, '<f4')
def write(out='build/ink/bones_%s.bin'):
    import os; os.makedirs('build/ink', exist_ok=True); [poses(n).tofile(out % n) for n in ('rise', 'sea', 'wrath')]
def dith(I, m, a, b, t): I[m] = np.where(T < t, a, b)[m]
def hills(x, k): return 6 * np.sin(x * .021 + k) + 4 * np.sin(x * .053 + k * 2.3) + 2 * np.sin(x * .13 + k * 5)
def trees(I, base, k, col, dark):
    r = random.Random(k)
    for _ in range(26):
        x = r.randint(0, W - 1); y = int(base[x] / 3); h = r.randint(3, 6)
        for j in range(h):
            for i in range(-(j // 2), j // 2 + 1):
                if 0 <= x + i < W and 0 <= y - h + j < H: I[y - h + j, x + i] = dark if i > 0 or j == h - 1 else col
def house(I, x, y, lit, col=3):
    for j in range(7):
        for i in range(-5, 6):
            if j < 3 and abs(i) > j + 2: continue
            I[y - 7 + j, x + i] = col if j < 3 else (1 if lit and abs(i) < 2 and j in (4, 5) else 2 if abs(i) == 5 or j == 6 else 0 if col == 3 else 1)
def castle(I, x, y, left):
    """left: how much of it, 1 all"""
    for i in range(-14, 15):
        h = 13 if abs(i) > 10 else 17 if abs(i) < 4 else 8; h = int(h * left + (0 if left == 1 else abs(math.sin(i * 1.7)) * 4 * (left < 1)))
        for j in range(h): I[y - 1 - j, x + i] = 2 if (j == h - 1 and i % 2) or abs(i) in (14, 10, 4) or (j < 5 and abs(i) < 2) else 1 if (i + j * 3) % 5 else 3
def poseat(keys, f):
    for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
        if f0 <= f < f1: return mix(p0, p1, ease((f - f0) / (f1 - f0)))
    return keys[-1][1]
N = (110, 400, 270)
def night(f):
    I = np.full((H, W), 2, np.uint8); r = random.Random(3); base = 132 - hills(X[0], 1.); land = V > base[None]
    for i in range(46):
        x, y = r.randint(0, W - 1), r.randint(0, 34)
        if (f + i * 7) % 40 > 2: I[y, x] = 1 if i % 3 else 0
    m = np.hypot(X - 214, V - 26); I[m < 13] = 1; I[(m < 13) & (np.hypot(X - 220, V - 22) < 11)] = 2
    tw = f in range(62, 84); giant(I, 118 + (f % 4 // 2 if tw else 0), 138, dict(LIE, a1=88 + (16 * math.sin((f - 62) / 22 * math.pi) if tw else 0)), (0, 0, 2), None, 1.6 * math.sin(f * .11), None); I[land] = 0; dith(I, land & (V > base[None] + 12), 0, 2, .7); trees(I, base, 5, 0, 2)
    house(I, 24, 50, f > 74); house(I, 40, 52, f > 82, 3); house(I, 103, 51, f > 88)
    return np.roll(I, f % 2, 0) if tw else I
def sea(f):
    """buff, cyan, magenta, orange: it is morning"""
    I = np.zeros((H, W), np.uint8); m = np.hypot(X - 226, V - 92); dith(I, V > 60, 0, 3, .86); I[m < 17] = 3; I[(m < 17) & (V > 88) & (V % 6 < 3)] = 0; lev = 128.; bed = 136 + np.clip(X - 136, 0, 200) * .92; w = clamp((f - 176) / 205.); hx = 74 + w * 146
    keys = [(0, LIE), (34, LIE), (92, SIT), (112, SIT), (146, CROUCH), (176, STAND)]; p = poseat(keys, f) if f < 176 else mix(STAND, walk((f - 176) * .155), clamp((f - 176) / 14)); gr = 140 + max(0, hx - 136) * 1.62 if f >= 176 else 140
    if f >= 176 and w > .28: p = mix(p, dict(p, a1=62, f1=74, a2=50, f2=66), clamp((w - .28) * 5) * clamp((.62 - w) * 6))
    wave = lev + 1.6 * np.sin(X * .09 + f * .22) + np.sin(X * .031 - f * .13); wet = (V > wave) & (X > 128 + (V - lev) * -.3); giant(I, hx, gr, p, (0, 3, 2), 1 if f > 60 else None, 1.5 * math.sin(f * .1) if f < 34 else 0., None); I[wet] = 1; I[wet & (np.sin(V * 1.7 + X * .12 + f * .3) > .86)] = 0; near = wet & (abs(X - hx) < 26 + 8 * math.sin(f * .3)) & (V < lev + 9) & (hx > 140); I[near & (T < .55)] = 0
    base = 137 - hills(X[0], 2.) * .5 + np.clip(X[0] - 120, 0, 40) * .5; land = (V > base[None]) & ~wet; I[land] = 0; dith(I, land, 3, 0, .35); I[land & (V < base[None] + 3)] = 2
    if f < 176: q = random.Random(f // 3); [I.__setitem__((min(H - 1, 43 + q.randint(0, 5)), q.randint(4, 84)), 2) for _ in range(24 if f > 34 else 0)]          # what falls off it
    for i in range(3):                                                                  # gulls
        x = int((f * 1.1 + i * 47) % 150) - 10; y = int(9 + i * 5 + 3 * math.sin(f * .05 + i)); g = (f // 5 + i) % 2
        for dx, dy in ((-3, -g), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -g)):
            if 0 <= x + dx < W: I[y + dy, x + dx] = 2
    return I
def bad(f):
    """green, yellow, blue, red"""
    I = np.full((H, W), 3, np.uint8); dith(I, V < 40, 2, 3, .6); dith(I, V < 18, 2, 3, .9); base = 138 - hills(X[0], 4.) * .4; keys = [(0, LIE), (10, LIE), (34, SIT), (40, SIT), (58, CROUCH), (76, STAND), (96, dict(STAND, a1=150, f1=170, a2=140, f2=165, h=190)), (118, dict(STAND, a1=150, f1=170, a2=140, f2=165, h=190)), (130, STAND)]
    w = clamp((f - 130) / 110.); hx = 70 + w * 190; up = clamp((f - 150) / 14) * clamp((176 - f) / 6); p = poseat(keys, f) if f < 130 else walk((f - 130) * .19, 6); hx = hx if f < 150 else 70 + 190 * (20 + max(0, f - 178)) / 110.; hit = f >= 176
    if 150 <= f < 178: p = mix(walk(3.8, 6), dict(STAND, t1=84, s1=20, a1=-30, f1=-10, a2=60, f2=90, b=184), up)
    f1, f2, head = giant(I, hx, 141, p, (1, 0, 2), 1 if f > 14 else None); land = V > base[None]; castle(I, 82, 47, 1 if not hit else .3); I[land] = 0; dith(I, land & (V > base[None] + 7), 0, 2, .75); I[land & (V < base[None] + 3)] = 2
    if 76 < f < 130:                                                                    # it roars
        for k in range(3): q = (f * 3 + k * 26) % 78; m = abs(np.hypot(X - head[0] - 12, (V - head[1]) * 1.3) - 16 - q) < 1.7; I[m & (X > head[0] + 14) & (abs(V - head[1]) < (X - head[0]) * .7)] = 1
    if 176 <= f < 200:                                                                  # dust and stones
        q = random.Random(9); a = f - 175
        for _ in range(70):
            vx, vy = q.uniform(-2.4, 2.4), q.uniform(-3.4, -.6); x, y = int(82 + vx * a * .8), int(46 + vy * a * .5 + a * a * .05)
            if 0 <= x < W and 0 <= y < H: I[y, x] = q.choice((1, 1, 2, 3))
    if f > 236: I[T < (f - 236) / 30] = 2
    k = 2 if f in range(10, 34) or 176 <= f < 190 or 76 < f < 118 else 0
    return np.roll(I, (f % 2) * k // 2, 0) if k else I
def one(k): return (night, sea, bad)[k[0]](k[1])
def films():
    with Pool(4) as p: a = p.map(one, [(i, f) for i, n in enumerate(N) for f in range(n)], 20)
    out = []; o = 0
    for n in N: v = np.zeros((n, 64, 128), np.uint8); v[:, :56] = np.array(a[o:o + n]); v[:, 56:] = 2; out.append(v); o += n
    return out


if __name__ == '__main__':
    from PIL import Image; import paint as P; F = films(); np.savez_compressed('build/giant.npz', f0=F[0], f1=F[1], f2=F[2]); sh = Image.new('RGB', (5 * 262, 7 * 174)); pick = [(0, 20), (0, 70), (0, 100)] + [(1, f) for f in (0, 60, 100, 130, 160, 180, 200, 230, 250, 275, 300, 330, 360, 385, 399)] + [(2, f) for f in (0, 22, 38, 56, 70, 100, 128, 140, 160, 172, 178, 188, 200, 220, 240, 262)]
    for i, (k, f) in enumerate(pick): sh.paste(Image.fromarray(P.PAL[int(k == 1)][F[k][f][:56]]).resize((256, 168), 0), (i % 5 * 262, i // 5 * 174))
    sh.save('build/giant.png')
