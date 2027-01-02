"""Mile six, HADAL: the field of bones; the veil, or the throat; the garden of arms; and the one below, who sees you."""
from scene import *
TITLE = 'HADAL'
SEGS = [('a', 400), ('fork', 'u', 'l', 320), ('h', 440), ('g', 320), ('i', 440), ('e', 440), ('b', 280)]; PHASES, DEATH = 3, 240
def bones():
    x, y = grid(960, H); fl = 48 + 7 * (fbm(x / 26, 23) - .5) + 2 * (fbm(x / 6, 29) - .5); g = y > fl; b = np.zeros_like(g)
    def arc(cx, r, ry, wd, lean=0., a0=0.):                                                # a rib standing out of the ground
        u, v = (x - cx - lean * (52 - y)) / r, (y - 52) / ry; q = np.hypot(u, v); return (np.abs(q - 1) * min(r, ry * 1.5) < wd * (.5 + .5 * np.clip((52 - y) / ry, 0, 1))) & (y < 53)
    for i, cx in enumerate((180, 206, 232, 258, 284, 310)): m = arc(cx + 30, 34, (30, 38, 43, 42, 37, 29)[i], 3); b |= m & (x < cx + 34) & (y > (39, 32, 37, 33, 40, 35)[i] + 3 * noise(x / 1.5, i))
    b |= (np.abs(y - 6 - ((x - 245) / 42) ** 2 * 1.4) < 2.2) & (x > 170) & (x < 322) & ((x % 12) < 9)
    sk = (np.hypot((x - 430) / 34, (y - 40) / 19) < 1) | (np.hypot((x - 400) / 26, (y - 48) / 10) < 1); eye = np.hypot((x - 424) / 9, (y - 36) / 6) < 1; b |= sk & ~eye & ~((np.abs(y - 47) < 1.6) & (x < 420))
    for i, cx in enumerate((540, 566, 592, 618, 644, 670)): m = arc(cx + 26, 30, (26, 33, 38, 38, 32, 25)[i], 2.6, .15); b |= m & (x < cx + 38) & (y > (37, 33, 38, 32, 36, 33)[i] + 3 * noise(x / 1.5, i + 9))
    for cx, h, ln in ((720, 26, .5), (752, 20, -.4), (786, 30, .25), (824, 22, -.3)): b |= (np.abs(x - cx - (52 - y) * ln - 3 * np.sin(y / 9)) < 2.6 + 2.6 * np.exp(-((y - (52 - h)) / 2.2) ** 2)) & (y > 50 - h)
    return g | b, b
BS, BB = bones(); BONE = np.where(BS, ramp(np.clip(relief(BS, *grid(960, H)) * np.where(BB, 1.25, .62) + np.where(BB, .16, 0), 0, 1), *grid(960, H)), 255).astype(np.uint8)
def deepback(p, k=1.):
    a = dark(); a[:] = ramp(np.clip(.03 + .16 * k * smooth(.5, .8, fbm((X + p * .5) / 24, (Y + 4 * np.sin(p * .02)) / 13)), 0, .3), X + p // 2, Y)
    for i in range(9):                                                                     # great ribs a long way off
        x = i * 44 - p * .5 + 10; r = 30; q = np.hypot((X - x) / r, (Y - 50) / (34 - i * 5 % 13)); m = (np.abs(q - 1) < .07) & (X < x + 4); lay(a, m, .2 * k, p // 2)
    return a
def veil(p):
    """curtains of light that bend"""
    a = dark(); x = X + 1.5 * p; t = np.zeros((H, W), np.float32)
    for i, (l, sp, am) in enumerate(((37, .05, 6), (23, -.07, 4), (61, .03, 9))): q = x + am * np.sin(Y / 9 + p * sp + i) + 5 * np.sin(Y / 21 - p * .02 * (i + 1)); t += .24 * np.clip(np.sin(q * 2 * np.pi / l), 0, 1) ** 5 * np.clip(1.1 - Y / 46, 0, 1)
    a[:] = ramp(np.clip(t, 0, .44), np.floor(x), Y); return a
def spires():
    x, y = grid(800, H); s = y > 50 + 3 * (fbm(x / 13, 71) - .5)
    for i, cx in enumerate(range(150, 680, 76)):
        top = (33, 29, 36, 31, 34, 28, 32)[i % 7]; up = i % 2 == 0; v = (y - top) if up else (56 - top - y); s |= (np.abs(x - cx - 4 * np.sin(y / 11 + i)) < 2.2 + .16 * v + 1.4 * np.sin(v * .9)) & (v > 0)
    return s
SPS = spires(); SPIRE = world(SPS)
def throat(q):
    x = np.arange(W) + 2. * q; sw = np.sin(q * .06); c = 28 + 9 * np.sin(x / 44) * smooth(90, 170, x); half = 20.5 + 2.4 * np.sin(x / 13 - q * .16) + 2 * sw; hv = np.zeros(W)
    for i, vx in enumerate(range(170, 680, 84)): g = np.exp(-((x - vx) / 9) ** 2); half -= g * (1 + 3.2 * (.5 - .5 * np.cos((q + i * 31) * 2 * np.pi / 76))); hv = np.maximum(hv, g)
    a = dark(); xx = X + 2 * q
    for i in range(-1, 7): c0 = i * 34 - (q % 34); d = X - c0 - 8 * (1 - ((Y - 28) / 28) ** 2); m = np.abs(d) < 3; a[grow(m)] = 2; lay(a, m, np.clip(.3 - .06 * d, .05, .4), q)
    d = np.abs(Y - c) - half; s = d > 0; t = .34 + .34 * np.sin(d * .8 + 4 * fbm(xx / 11, Y / 7) - q * .1) - .01 * d + .4 * np.exp(-d); t[np.abs(fbm(xx / 7, Y / 5 + 60) - .5) < .04] = 0; rimmed(a, s, np.clip(t, .06, 1), 2 * q); a[s & (d < 1.1)] = 1
    for i, q0 in enumerate(range(130, 700, 21)):                                           # teeth in rings
        k = int(q0 - 2 * q)
        if 0 <= k < W: up = 1 if i % 2 else -1; e = c[k] + up * half[k]; n = 3.5 + i % 3 * 1.2; m = (np.abs(X - k) < 2.6 * (1 - np.clip((up * (e - Y)) / n, 0, 1)) + .3) & (up * (e - Y) > -1) & (up * (e - Y) < n); a[m] = 1; s = s | m
    return a, s
def arm(a, x, base, up, ln, p, ph, r=5., sway=1., order=(2, 0, 1)):
    """an arm with cups on it, waving"""
    u = np.linspace(0, 1, 18); an = .25 * np.sin(p * .05 + ph) * sway + 1.25 * u ** 1.5 * np.sin(p * .063 + ph * 2 - u * 1.6) * sway; dx = np.cumsum(np.sin(an)) * ln / 18 * 1.4; dy = np.cumsum(np.cos(an)) * ln / 18; pts = np.stack([x + dx, base - up * dy], -1); m = tube(a, pts, np.linspace(r, 1.1, 18), 1., .16, order=order)
    for i in range(1, 16, 2):
        q = np.hypot(X - pts[i, 0] + 1, (Y - pts[i, 1]) * 1.5) < max(.9, r * .34 * (1 - i / 18)); a[q & m] = 2
    return m
ARMS = [(150, 1, 38, 0, 6), (214, -1, 34, 1.4, 5.4), (268, 1, 34, 2.6, 5.4), (330, -1, 40, 4, 6), (398, 1, 40, .8, 6), (452, -1, 32, 5, 5), (508, 1, 36, 3.1, 5.6), (570, -1, 38, 2, 6), (632, 1, 30, 4.4, 5)]
def garden(p):
    a = deepback(700 + p, .8); x = X[0] + 2 * p; r = 52 + 3 * (fbm(x / 15, 81) - .5); s = Y > r; r2 = 3 + 3 * (fbm(x / 14, 91) - .5); s = s | (Y < r2); rimmed(a, s, np.clip(.8 - .1 * np.maximum(Y - r, r2 - Y), .1, 1), 2 * p); g = s.copy()
    for i in range(5):                                                                     # thin ones behind
        x0 = i * 50 + 20 - p; x0 = x0 % 260 - 40; b = a.copy(); m = arm(b, x0, 54, 1, 30, p, i * 1.7, 3.2, .8); k = m & ~g; a[k] = np.where(b[k] == 1, 0, np.where((X + Y)[k] % 2 < 1, b[k], 2))
    for x0, up, ln, ph, rr in ARMS:
        x0 = x0 - 2 * p
        if -50 < x0 < W + 50: s = s | arm(a, x0, 54 if up > 0 else 2, up, ln * .78, p, ph, rr)
    return a, s
# ---------------------------------------------------------------- the one below
def pose(t):
    w = 2 * np.pi * t / LOOP; near = smooth(120, 136, t) - smooth(158, 186, t); return 96 + 3 * np.sin(w) - 14 * near, 28 + 3 * np.sin(w * 2), w, near
def lid(t, ph):
    k = smooth(34, 44, t) - smooth(90, 98, t) + smooth(124, 132, t) - smooth(156, 162, t); return k if ph < 3 else max(k, smooth(182, 188, t) - smooth(196, 199, t))
def below(a, t, ph=1, tl=None, up=1., seen=1.):
    q = t % LOOP if tl is None else tl; cx, cy, w, near = pose(q); s = nosol(); box = NONE; O = (2, 1, 0) if ph == 2 else (2, 0, 1); hi = O[2]; lo = O[1]
    for i in range(6 if ph < 3 else 4):                                                    # its arms, from behind
        an = -2.5 + i * 1.0 + .16 * np.sin(w * 2 + i); bx, by = cx + 26 * np.cos(an), cy + 17 * np.sin(an); u = np.linspace(0, 1, 16); cu_ = an + (1.5 * np.sin(w * 2 + i * 1.9) + .5) * u ** 1.4; ln = 40 + 9 * np.sin(w * 3 + i * 2); pts = np.stack([bx + np.cumsum(np.cos(cu_)) * ln / 16, by + np.cumsum(np.sin(cu_)) * ln / 16 / 1.5], -1)
        m = tube(a, pts, np.linspace(6.4, 1.2, 16), up, .14, order=O); s |= m
        for j in range(1, 14, 2): c = np.hypot(X - pts[j, 0], (Y - pts[j, 1]) * 1.5) < max(.9, 2.2 * (1 - j / 16)); a[c & m] = 2
    px, py = X - cx, (Y - cy) * 1.5; rr = np.hypot(px, py); th = np.arctan2(py, px); R = 37 + 1.6 * np.sin(th * 9 + w * 4) + 2 * np.sin(w * 6) * (ph == 3); bd = rr < R; tn = np.clip((-.55 * px - .6 * py) / R * .62 + .52 * np.sqrt(np.clip(1 - (rr / R) ** 2, 0, 1)) + .1 + .34 * (fbm(px / 7 + 40, py / 6 + 40) - .5), .04, 1) * up; tn = np.where(np.abs(np.sin(th * 7 + rr * .16 - w * 2)) < .13, tn * .3, tn); rimmed(a, bd, tn, -round(cx), -round(cy), O); s |= bd
    op = lid(q, ph) if seen >= 1 else 0.; ex, ey = cx - 9, cy; u, v = (X - ex) / 25, (Y - ey) / 15.; slit = np.clip(1 - u * u, 0, 1); al = (np.abs(v) < slit * 1.0); a[grow(al)] = 2; look = -4 + 2 * np.sin(w * 3)
    if ph < 3:
        gap = al & (np.abs(v) < slit * op); lay(a, al & ~gap, np.clip(.62 - .3 * np.abs(np.sin(v * 9)) + .1 * (v < 0), .1, 1) * up, -round(cx), -round(cy), O); a[al & (np.abs(np.abs(v) - slit * op) < .1) & (op < .98)] = hi
        a[gap] = hi; vein = gap & (np.abs(fbm(X / 5 + 9, Y / 4 + 30) - .5) < .03); a[vein] = lo; e = np.hypot((X - ex - look) / 1.45, Y - ey); a[gap & (e < 10)] = 2; a[gap & (e < 8.8)] = 3; ry = gap & (e < 8.8) & (np.sin(np.arctan2(Y - ey, (X - ex - look) / 1.45) * 14) > .75) & (e > 4.6); a[ry] = hi; a[gap & (np.hypot((X - ex - look) / 1.1, (Y - ey) / 1.9) < 2.6 + .7 * near)] = 2; a[gap & (np.hypot((X - ex - look + 3) / 1.4, Y - ey + 3) < 1.3)] = hi
        if op > .6: box = boxed(ex + look - 13, ey - 8, ex + look + 12, ey + 8)
    else:                                                                                  # the eye is out: what was behind it
        a[al] = 2; b = .5 + .5 * np.sin(w * 12); hr = np.hypot((X - ex - 2) / (13 + 2.4 * b), (Y - ey) / (8.6 + 1.6 * b)); k = hr < 1; a[grow(k)] = 2; lay(a, k, .4, 0, 0, O); a[k & (hr > .82)] = lo
        for i in range(9): z = i * .7; m = al & (np.abs(np.sin((np.arctan2(Y - ey, X - ex) + z) * 4.5)) < .1) & (hr > 1.1); a[m] = lo
        if op > .5: a[k] = 3; a[hr < .55 + .12 * b] = hi; a[hr < .25] = 3; box = boxed(ex - 12, ey - 8, ex + 15, ey + 8)
        for i in range(10):                                                                # torn lids
            z = -20 + i * 4.4; n = 5 + (i * 5) % 6; r1 = 15 * np.sqrt(max(0, 1 - (z / 25) ** 2)); m = ((np.abs(X - ex - z) < 1.8 * (1 - (Y - ey + r1) / n)) & (Y >= ey - r1) & (Y < ey - r1 + n)) | ((np.abs(X - ex - z - 2) < 1.8 * (1 - (ey + r1 - Y) / n)) & (Y <= ey + r1) & (Y > ey + r1 - n)); a[m] = hi
    return s, box
def arena(p, ph=1):
    O = (2, 1, 0) if ph == 2 else (2, 0, 1); a = dark(); w = 2 * np.pi / 200; q = np.hypot(X - 96, (Y - 28) * 1.5); a[:] = ramp(np.clip(.17 * np.clip(np.sin(q * .16 - p * w * (5 if ph == 1 else 9)), 0, 1) ** 4 + .03, 0, .3), X, Y, O); r = 51 + wave(X[0] + p, (1.6, 5, 0), (1.1, 12, 1)); m = Y > r; rimmed(a, m, np.clip(.8 - (Y - r) * .12, .1, 1), p, 0, O); motes(a, p, 34, O[2]); return a, m
def one(c, i):
    if c in 'ehi': import more6; return more6.one(c, i)
    box = NONE; css = 0; n = dict(a=400, b=280).get(c, 320)
    if c == 'a':
        a = deepback(i); motes(a, i, 30); s = put(a, BONE, 2 * i); say(a, i, 14, 76, 'MILE SIX', TITLE); say(a, i, 120, 50, 'NOTHING LIVES HERE')
        if i > 310: say(a, i, 314, 76, 'UP: THE VEIL', 'DOWN: THE THROAT')
    elif c == 'u': a = veil(i); s = put(a, SPIRE, 2 * i)
    elif c == 'l': a, s = throat(i)
    elif c == 'g': a, s = garden(i); say(a, i, 150, 50, 'IT KNOWS YOU ARE HERE')
    elif c == 'b':
        q = i - 80; a, s = arena(i % 200 if q >= 0 else i + 120); k = smooth(0, 150, q)
        if 50 < i < 230: b = np.random.default_rng(1).random((H, W)); a[(b > .3 + k) & (a != 2)] = 2
        if q > 10: b = a.copy(); h, _ = below(b, i, 1, tl=q, up=max(.05, k), seen=0); rr = np.hypot(X - 96, (Y - 28) * 1.5); g = rr < 100 * smooth(0, 160, q); a[g] = b[g]; s = s | h if q > 90 else s
        if 60 < i < 140 and i % 20 < 15: warning(a, 9)
    elif c in '123': ph = int(c); a, s = arena(i, ph); h, box = below(a, i, ph); s = s | h; css = int(ph == 2)
    else:
        a, _ = arena(i, 3); s = nosol(); k = smooth(60, 170, i)
        if i < 176: b = a.copy(); below(b, i, 3, tl=(i * 5) % 30 + 60 if i < 110 else 80, up=1 - .5 * k); rr = np.hypot(X - 88, (Y - 28) * 1.5); g = rr < 90 * (1 - k); a[g] = b[g]
        bursts(a, 88, 28, i, 14, 38, 13, 30); css = int(i < 60 and i // 4 % 4 == 1)
        if i > 110: l = smooth(110, 170, i); v = np.clip(np.sin(np.arctan2(Y - 28, X - 88) * 11 + i * .05), 0, 1) ** 2 * l * np.clip(1.1 - np.hypot(X - 88, (Y - 28) * 1.5) / (40 + 90 * l), 0, 1); m = (v > .08) & (a == 2); lay(a, m, v, 0, 0); e = np.hypot(X - 88, (Y - 28) * 1.5) < 4 + 9 * l; a[e] = 1
        say(a, i, 150, 74, 'THERE IS A LIGHT IN IT'); fade(a, smooth(226, 239, i), i)
    if c in ('a', 'u', 'l', 'g'): joint(a, i, n)
    if c == 'b': joint(a, i, 280, last=False)
    return a.astype(np.uint8), s, css, box
