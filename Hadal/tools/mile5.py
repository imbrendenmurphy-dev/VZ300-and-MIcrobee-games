"""Mile five, THE WORKS: something down here still runs.  Wheels, hammers, a tunnel without lamps, or the furnace way; and the engine."""
from scene import *
TITLE = 'THE WORKS'; css = 0
SEGS = [('a', 440), ('dark', 'd', 280), ('fork', 'u', 'l', 320), ('e', 460), ('h', 460), ('i', 460), ('b', 200)]; PHASES, DEATH = 3, 180
WHEELS = [(200, 58, 34, 14, 1), (262, -4, 24, 11, -1), (330, 56, 26, 12, -1), (372, 60, 22, 10, 1), (440, -6, 32, 14, 1), (520, 58, 36, 16, -1), (590, 0, 22, 10, 1), (640, 2, 20, 9, -1), (700, 58, 30, 13, 1), (776, -4, 28, 12, -1), (840, 60, 26, 12, 1)]
def back(p, k=1.):
    a = dark(); t = np.zeros((H, W), np.float32); x = X + p // 2; t = np.where((x % 40 < 3) | ((Y + 5) % 26 < 2), .2, t); t = np.where((x % 40 < 1) & (Y % 4 < 2), .4, t); lay(a, t > 0, t * k, p // 2)
    for i in range(7):
        x = i * 60 + 16 - p * .5; r = 11 + (i * 7) % 12
        if -30 < x < W + 30: b = a.copy(); m = wheel(b, x, 14 + (i * 23) % 34, r, p * .02 * (-1) ** i * 14 / r + i, 8 + r // 2, 3, k=.36 * k); a[grow(m)] = 2; a[m] = b[m]
    for i in range(3):                                                                     # rods going up and down behind
        x = (i * 74 + 40 - p) % 222 - 40; h = 12 + 9 * np.sin(p * .09 + i * 2); m = (np.abs(X - x) < 3) & (Y < h + 14); a[grow(m)] = 2; lay(a, m, .13 * k, -round(x)); m = (np.abs(X - x) < 8) & (np.abs(Y - h - 14) < 3); a[grow(m)] = 2; lay(a, m, .2 * k, -round(x))
    return a
def deck():
    x, y = grid(1040, H); m = (y > 52 - 2 * (x % 60 < 6)) | (y < 3 + 2 * (x % 60 < 6)); return m
DK = deck(); DECK = world(DK, DK)
def wheels(a, p, s):
    for x, y, r, n, d in WHEELS:
        x = x - 2 * p
        if -r - 8 < x < W + r + 8: s = s | wheel(a, x, y, r, d * p * .055 * 20 / r, n, 4.)
    return s
def hammer(a, x, tip, up, w=9):
    """a ram: its rod, its head"""
    if up: rod = (np.abs(X - x) < w * .45) & (Y < tip - 6); hd = (np.abs(X - x) < w) & (Y <= tip) & (Y > tip - 8)
    else: rod = (np.abs(X - x) < w * .45) & (Y > tip + 6); hd = (np.abs(X - x) < w) & (Y >= tip) & (Y < tip + 8)
    rimmed(a, rod, np.clip(.7 - .14 * np.abs(X - x + 1.5), .1, 1), -round(x)); t = np.clip(.62 - (X - x) * .04, .1, 1); t = np.where(np.abs(Y - tip) < 1.2, 1, t); t = np.where(np.abs(np.abs(X - x) - w + 3) < .6, t * .4, t); rimmed(a, hd, t, -round(x)); return rod | hd
def drop(q, per=72):
    """a ram's way: waits up, comes down fast, goes back slowly.  0 up, 1 down"""
    q = q % per / per; return smooth(.42, .5, q) - smooth(.62, .97, q)
RAMS = [(170, 0, 0), (236, 1, 30), (302, 0, 50), (368, 1, 12), (434, 0, 26), (500, 1, 60), (566, 0, 8), (620, 1, 40)]
def rams(p):
    a = back(500 + p); s = put(a, DECK, 2 * p)
    for x, up, ph in RAMS:
        x = x - 2 * p; k = drop(p + ph)
        if -20 < x < W + 20: s = s | (hammer(a, x, 12 + 14 * k, True) if up == 0 else hammer(a, x, 43 - 14 * k, False))
    return a, s
def furnace(p):
    """the way of the fire: ladles that tip, over a river of it"""
    a = dark(); a[:] = ramp(np.clip(.03 + .34 * smooth(14, 56, Y) * (.55 + .5 * noise((X + p) / 13, Y / 7 + p * .03)), 0, .42), X + p, Y); x = X + 2 * p; m = (np.abs(x % 80 - 40) < 3) & (Y < 40); a[grow(m)] = 2; lay(a, m, .3, 2 * p); s = Y < 4 + 2 * ((x % 40) < 5); rimmed(a, s, np.clip(.4 + .6 * (Y > 2), 0, 1), 2 * p)
    r = 49 + 1.6 * np.sin(x[0] / 7 + p * .12) + 1.1 * np.sin(x[0] / 3.7 - p * .2); f = Y > r
    for i, q in enumerate(range(180, 640, 92)):
        c = q - 2 * p
        if -40 < c < W + 40:
            ph = (p + i * 23) % 92 / 92.; tilt = 1.1 * (smooth(.3, .4, ph) - smooth(.52, .62, ph)); u, v = X - c, (Y - 12) * 1.5; cs, sn = np.cos(tilt), np.sin(tilt); uu, vv = u * cs + v * sn, -u * sn + v * cs; pot = (np.abs(uu) < 11 - .2 * vv) & (vv > -8) & (vv < 10); st = (np.abs(u) < 1.4) & (Y < 7); rimmed(a, st, .8); rimmed(a, pot, np.clip(.7 - .035 * uu - .2 * (np.abs(vv + 4) < 1.2), .1, 1)); a[pot & (vv < -5.5)] = 1; s = s | pot
            if tilt > .55: g = (np.abs(X - c - 12 - .8 * np.sin(Y / 3 - p * .6)) < 2.6) & (Y > 11 + 2) & (Y < 48); f = f | g
    a[grow(f) & ~f] = 2; a[f] = 3; d = Y - r; a[f & (d > 0) & (d < 1.2)] = 1; a[f & (d < 0) & ((Y * 1. - p * 3) % 8 < 3) & (noise(X * .9, 3) > .5)] = 1; a[f & (d > 2) & (fbm(x / 11 + p * .03, Y / 2.4 + 30) > .69)] = 1; return a, s | f
def tun():
    x, y = grid(720, H); c = 28 + 7 * np.sin(x / 41) * smooth(80, 180, x) * (1 - smooth(560, 640, x)); s = np.abs(y - c) > 21 - 3 * ((x // 30) % 2)
    for i, bx in enumerate(range(170, 600, 72)): s |= rect(x, y, bx, c[0, bx] + (17 if i % 2 else -17), 20, 13, 0)
    return s
NS = tun(); TUN = world(NS, NS); NE = NS & ~(np.roll(NS, 1, 0) & np.roll(NS, -1, 0) & np.roll(NS, 1, 1) & np.roll(NS, -1, 1))
def tunnel(p, lit):
    a = dark(); o = int(2 * p)
    if lit: s = put(a, TUN, o); q = np.hypot(X - 30, (Y - 28) * 1.5); a[((q - p * 5) % 60 < 1.6) & (a == 2)] = 0; bg = (a == 2) & (((X + p) % 22 < 1) | ((Y + 3) % 14 < 1)) & ((X + Y) % 2 < 1) & ~grow(s); a[bg] = 0; return a, s
    s = NS[:, o:o + W]; a[NE[:, o:o + W] & (noise((X + o) * .9, Y * .9) > .74)] = 0; motes(a, p, 10); return a, s
# ---------------------------------------------------------------- the engine
def pose(t):
    w = 2 * np.pi * t / LOOP; sh = smooth(116, 130, t) - smooth(156, 184, t); return 100 - 14 * sh + 1.2 * np.sin(w * 20) * sh, 29 + 3 * np.sin(w), w
def door(t, ph): return max(smooth(40, 50, t) - smooth(88, 96, t), (smooth(120, 128, t) - smooth(152, 160, t)) if ph > 1 else 0, (smooth(176, 182, t) - smooth(194, 199, t)) if ph > 2 else 0)
def engine(a, t, ph=1, tl=None, dead=0.):
    q = t % LOOP if tl is None else tl; cx, cy, w = pose(q); s = nosol(); box = NONE; op = door(q, ph); an = w * 5
    if ph < 3: s |= wheel(a, cx + 22, cy - 6, 32, an, 16, 4.5, spokes=6)                    # the great wheel behind
    else:
        for i in range(5): m, _ = turned(a, prism(4, 1, 1.4, .1), rot(i + w * 2, w * 3 + i, i), cx + 20 + 22 * np.cos(i * 1.3 + w), cy - 18 + 9 * np.sin(i * 2.1 + w * 2), 5, k=.8); s |= m
    bd = (np.abs(X - cx - 12) < 25) & (np.abs(Y - cy - 6) < 19); x, y = X - cx, Y - cy; t_ = .46 - .008 * x - .3 * ((x % 15 < 1) | ((y + 30) % 10 < 1)) + .5 * ((x % 15 == 3) & (Y.astype(int) % 5 == 1)); lite = (x < -11) | (y < -11.5); t_ = np.where(lite, 1, t_); rimmed(a, bd, np.clip(t_, .1, 1), -round(cx), -round(cy)); s |= bd
    for i in range(3):                                                                     # stacks, and what they give off
        x0 = cx + 2 + i * 13; m = (np.abs(X - x0) < 4) & (Y < cy - 12) & (Y > cy - 22 - 3 * np.sin(w * 10 + i * 2)); rimmed(a, m, np.clip(.8 - .14 * np.abs(X - x0 + 1), .1, 1)); s |= m
    if ph == 1:                                                                            # two arms with hammers
        k = np.sin(w * 4); ex, ey = cx - 26, cy - 16 + 5 * k; m = tube(a, [(cx - 4, cy - 8), (ex, ey), (cx - 42, cy - 12 + 13 * k)], [4, 3.4, 3], 1.); m |= rect(X, Y, cx - 45, cy - 12 + 13 * k, 12, 9, .3 * k); rimmed(a, rect(X, Y, cx - 45, cy - 12 + 13 * k, 12, 9, .3 * k), .85 - .02 * (Y - cy + 20)); s |= m
    m = wheel(a, cx + 24, cy + 14, 13, -an * 2, 9, 3.4); s |= m; crank = tube(a, [(cx + 24 + 8 * np.cos(-an * 2), cy + 14 + 5.4 * np.sin(-an * 2)), (cx + 2, cy + 18)], 2.4, 1., own=.4)
    d = np.hypot((X - cx + 3) / 13, (Y - cy - 3) / 8.8); a[d < 1.12] = 1; a[d < .98] = 2; f = d < .9                       # the furnace: a mouth with two lids
    if op > .02: gp = np.abs(Y - cy - 3) < 8.4 * op; a[f & gp] = 3; a[f & gp & (fbm(X / 3.5, Y / 2.6 + t * .4) > .56)] = 1
    lid = f & (np.abs(Y - cy - 3) >= 8.4 * op); lay(a, lid, np.where((np.abs(X - cx + 3) % 5 < 1), .1, .55), -round(cx), -round(cy))
    for ex in (-8, 4):                                                                     # two lamps for eyes
        e = np.hypot((X - cx - ex) / 1.4, Y - cy + 9.5); a[e < 3.4] = 2; a[e < 2.6] = 1; a[(e < 1.2) & (np.abs(X - cx - ex + .8) < 1.4)] = 2
        a[(np.abs(Y - cy + 12.2 + (X - cx - ex) * (.25 if ex > 0 else -.1)) < .9) & (np.abs(X - cx - ex) < 5)] = 2
    if op > .55: box = boxed(cx - 16, cy - 4, cx + 8, cy + 10)
    return s, box
def arena(p):
    a = dark(); w = 2 * np.pi / 200
    for i in range(5):
        x = (i * 40 + 10 - p) % 200 - 36; b = a.copy(); r = 12 + i * 5 % 9; m = wheel(b, x, 12 + i * 17 % 32, r, p * w * (3 if i % 2 else -4), 10, 3, k=.34); a[grow(m)] = 2; a[m] = b[m]
    x = X + 2 * p; m = (Y > 51 - 1.6 * ((x % 40) < 6)); rimmed(a, m, np.clip(np.where(Y < 52, 1, .5) - .35 * (x % 20 < 1.5), .1, 1), 2 * p); m2 = Y < 2 + 1.6 * ((x % 40) < 6); rimmed(a, m2, .55, 2 * p); motes(a, p, 22, 1); return a, m | m2
def one(c, i):
    if c in 'ehi': import more5; return more5.one(c, i)
    box = NONE; n = dict(a=440, d=280).get(c[0], 320)
    if c == 'a': a = back(i); s = put(a, DECK, 2 * i); s = wheels(a, i, s); say(a, i, 14, 76, 'MILE FIVE', TITLE); say(a, i, 190, 50, 'THE LAMPS ARE OUT')
    elif c in ('d', 'd+'):
        a, s = tunnel(i, c == 'd+')
        if i > 200: say(a, i, 204, 66, 'UP: THE HAMMERS', 'DOWN: THE FURNACE')
    elif c == 'u': a, s = rams(i)
    elif c == 'l': a, s = furnace(i)
    elif c == 'b':
        a, s = arena(i); k = smooth(60, 184, i)
        if i > 58:
            b = a.copy(); h, _ = engine(b, i, 1, tl=0); d = int(round(96 * (1 - k)))
            if d < W: hh = nosol(); hh[:, d:] = h[:, :W - d]; g = grow(hh); sh = a.copy(); sh[:, d:] = b[:, :W - d]; a[g] = sh[g]; s = s | hh if i > 150 else s
        if 50 < i < 120 and i % 20 < 15: warning(a, 9)
    elif c in '123': a, s = arena(i); h, box = engine(a, i, int(c)); s = s | h
    else:
        a, _ = arena(i); s = nosol(); k = smooth(30, 140, i); b = a.copy(); h, _ = engine(b, i, 3, tl=60 * (1 - k)); d = int(44 * k ** 1.6); hh = nosol(); hh[d:] = h[:H - d]; g = grow(hh); sh = a.copy(); sh[d:] = b[:H - d]; a[g] = sh[g]; bursts(a, 98, 30, i, 12, 36, 9, 26); say(a, i, 116, 48, 'AFTER ALL THIS TIME', 'IT CAN STOP'); fade(a, smooth(166, 179, i), i)
    if c in ('a', 'd', 'd+', 'u', 'l'): joint(a, i, n)
    if c == 'b': joint(a, i, 200, last=False)
    return a.astype(np.uint8), s, css, box
