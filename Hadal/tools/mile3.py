"""Mile three, THE CHIMNEYS: smoking vents; a fall down a shaft; the gallery, or the tube with fire in it; the worm.  Red scenery here is fire: it hurts."""
from scene import *
TITLE = 'THE CHIMNEYS'; css = 0
SEGS = [('a', 380), ('f', 420), ('fork', 'u', 'l', 320), ('e', 480), ('h', 480), ('i', 440), ('b', 200)]; PHASES, DEATH = 2, 160
VENTS = [(170, 30), (262, 22), (352, 34), (430, 18), (520, 28), (606, 20), (690, 32), (770, 26)]
def vents():
    x, y = grid(960, H); fl = 49 + 8 * (fbm(x / 22, 13) - .5) + 3 * (fbm(x / 6, 19) - .5); s = y > fl
    for i, (vx, top) in enumerate(VENTS): w = 5 + (y - top) * .22 + 2.6 * (noise(y / 3.5, i * 9) - .5) * 2; s |= (np.abs(x - vx - 2 * np.sin(y / 7 + i)) < w) & (y > top); s |= (np.abs(x - vx - 13) < 3 + (y - top - 12) * .2) & (y > top + 12)
    ce = -4 + 9 * smooth(500, 800, x) + 7 * (fbm(x / 15, 33) - .4) * smooth(400, 600, x); s |= y < ce; return s
VS = vents(); VENT = world(VS)
def farvents(p):
    a = dark(); a[:] = ramp(np.clip(.05 + .2 * smooth(30, 60, Y) + .1 * (fbm((X + p // 2) / 20, Y / 9) - .45), 0, .3), X + p // 2, Y)
    for i in range(12):
        x = i * 46 - p * .5 + 20 + (i * 17) % 23; top = 18 + (i * 13) % 20
        if -30 < x < W + 30: w = 3 + (Y - top) * .2 + noise(Y / 3, i); m = (np.abs(X - x) < w) & (Y > top); a[grow(m) & ~m] = 2; lay(a, m, np.clip(.36 - (X - x) / (w + 1) * .16, .1, .5), -round(x)); smoke(a, x, top, p, i, .6, .22)
    return a
def smoke(a, x, top, p, i, big=1., tone=.5):
    up = top - Y; w = (2.5 + up * .3) * big * 1.6; c = x - up * .55 + 3 * np.sin(up / 6 - p * .13 + i) * np.clip(up / 12, 0, 1.4); d = np.abs(X - c) / w; m = (up > 0) & (d < 1); n = fbm((X - c) / 5 + i * 9, (Y + p * 1.3) / 5); t = tone * (1 - d) * np.clip(1.25 - up / 42, 0, 1) * (n * 2.1 - .35); k = m & (a == 2) & (t > .03); lay(a, k, t, -round(x), int(p * 1.3))
def embers(a, p, n, v=1.):
    for i in range(n):
        x, y = (i * 37.3 - p * 2) % 150 - 10 + 2 * np.sin(p * .1 + i), (i * 23.7 - p * (.5 + i % 3 * .4) * v) % 60 - 2
        if 0 <= x < W and 0 <= y < H and a[int(y), int(x)] == 2: a[int(y), int(x)] = 1
# ---------------------------------------------------------------- the fall
SH = 56 + 564; PE = 300                                                                    # so far down, in so many steps
SHELF = [(120, 1, 62), (178, 0, 50), (236, 1, 54), (300, 0, 56), (356, 1, 66), (410, 0, 40), (470, 1, 50), (532, 0, 58), (592, 1, 60), (650, 0, 46), (712, 1, 54), (770, 0, 50)]
def shaft():
    y, x = np.mgrid[0:SH, 0:W].astype(np.float32); L = (5 + 8 * (fbm(y / 14, 3) - .4)) * smooth(48, 66, y) * (1 - smooth(SH - 80, SH - 60, y)); R = 126 - 7 * fbm(y / 11, 8) + 20 * smooth(SH - 74, SH - 58, y); s = (x < L) | (x > R) | (y > SH - 7 + 3 * noise(x / 9, 4))
    for q, right, ln in SHELF[:7]: u = (W - x) if right else x; th = 7 * np.clip(1 - u / ln, 0, 1) ** .5 + 1.5 * noise(x / 4, q); s |= (u < ln) & (y > q - th * .35) & (y < q + th * 1.25)
    return s, x, y
FS, _x, _y = shaft(); SHAFT = world(FS, None, _x, _y)
LAVA = [(178, 47, 34), (300, 53, 32), (470, 80, 38), (592, 70, 36), (770, 46, 30)]        # off these shelves fire runs: row, dot, how far down
def fallspeed(p): f = lambda q: 2 * q - 18 if q >= 18 else q * q / 18.; return f(p) if p < 150 else SH - H - f(PE - p)
def fall(p):
    oy = int(min(SH - H, max(0, fallspeed(p)))); a = dark(); v = fbm(X / 9, (Y + oy * .5) / 13); t = (v - .4) * .7 + .1 * np.abs(X - 64) / 64; a[:] = ramp(np.clip(t, 0, .34), X, Y + oy // 2); far = np.abs(X - 64) > 44 - 9 * noise((Y + oy * .5) / 7, 60); lay(a, far, np.clip(.2 + .22 * (fbm(X / 5, (Y + oy // 2) / 5) - .3), .03, .5), 0, oy // 2)
    for i in range(16):                                                                    # the water goes by
        x = (i * 47) % 126; y = (i * 31.7 - oy * (1.2 + i % 3 * .3)) % 80 - 12; k = 3 + i % 4
        for q in range(k):
            if 0 <= y + q < H and a[int(y + q), x] == 2: a[int(y + q), x] = 0
    s = put(a, SHAFT, 0, oy)
    for q, x0, ln in LAVA[:3]:
        yy = q - oy
        if -ln - 8 < yy < H: c = x0 + 1.2 * np.sin((Y + oy) / 3 - p * .5); m = (np.abs(X - c) < 2.4 + np.clip((Y - yy) / 14, 0, 1.4)) & (Y > yy - 1) & (Y < yy + ln); a[grow(m) & ~m] = 2; a[m] = 3; a[m & (np.abs(X - c) < 1) & ((Y * 1. - p * 3) % 9 < 4)] = 1; s = s | m
    return a, s
# ---------------------------------------------------------------- two ways on
def galleries():
    x, y = grid(800, H); s = (y > 48 + 5 * (fbm(x / 13, 4) - .4)) | (y < 6 + 8 * (fbm(x / 16, 44) - .4))
    for i, vx in enumerate(range(140, 680, 90)): top = (33, 37, 31, 38, 34, 32)[i % 6]; w = 4 + np.abs(y - top) * .2; s |= (np.abs(x - vx) < w) & ((y > top) if i % 2 == 0 else (y < 56 - top))
    return s
GS = galleries(); GAL = world(GS)
def lavatube():
    x, y = grid(800, H); c = 24 + 8 * np.sin(x / 47) * smooth(100, 200, x); s = y < c - 20 + 5 * (fbm(x / 9, 70) - .4)
    for i, q in enumerate(range(170, 660, 70)): n = (11, 13, 9, 14, 11, 9, 12)[i % 7]; s |= (np.abs(x - q) < 6 * np.clip(1 - (y - c + 20) / n, 0, 1)) & (y > c - 20)
    return s, c[0]
TS, TC = lavatube(); TUBE = world(TS)
def tube_(p):
    a = dark(); a[:] = ramp(np.clip(.04 + .36 * smooth(18, 56, Y) * (.6 + .5 * fbm((X + p) / 11, (Y + p * .4) / 6)), 0, .45), X + p, Y); embers(a, p, 26, 1.6); s = put(a, TUBE, 2 * p); x = X + 2 * p; c = np.interp(np.arange(W) + 2 * p, np.arange(800), TC); r = np.minimum(c + 21, 49) + 7 * (1 - float(smooth(20, 70, p))) + 2 * np.sin(x[0] / 9 + p * .1) + 1.2 * np.sin(x[0] / 4 - p * .17); m = Y > r
    for i, q in enumerate(range(200, 680, 96)):                                           # a leap of fire
        k = (p + i * 17) % 64 / 64.; h = 14 * 4 * k * (1 - k) if k < 1 else 0; m |= np.hypot((x - q - 10 * k) / 1.5, Y - (r - h + 5)) < 4.2
    a[grow(m) & ~m] = 2; a[m] = 3; d = Y - r; a[m & (d > 0) & (d < 1.2)] = 1; a[m & (d > 2) & (fbm(x / 11 + p * .03, Y / 2.4 + 30) > .69)] = 1; a[m & (d > 2) & (fbm(x / 9 - p * .02, Y / 2 + 60) > .74)] = 2; return a, s | m
# ---------------------------------------------------------------- the worm
def pose(t):
    w = 2 * np.pi * t / LOOP; lunge = smooth(120, 132, t) - smooth(146, 172, t); return 78 + 6 * np.sin(w * 2) - 30 * lunge, 24 + 12 * np.sin(w * 1) + 3 * np.sin(w * 3) + 4 * lunge, .1 + .9 * (smooth(44, 56, t) - smooth(92, 102, t)) + .95 * (smooth(114, 126, t) - smooth(148, 156, t)), smooth(20, 26, t) - smooth(80, 86, t) + smooth(166, 172, t) - smooth(192, 198, t)
def worm(a, t, plates=True, tl=None, sink=0.):
    q = t % LOOP if tl is None else tl; hx, hy, jaw, glow = pose(q); hy += sink; w = 2 * np.pi * q / LOOP; u = np.linspace(0, 1, 26); bx = hx + 8 + u * (150 - hx) - 34 * np.sin(u * np.pi * 1.5) * (1 - u) * 0 + 10 * np.sin(u * 7 - w * 4) * u; by = hy + (62 - hy) * u ** 1.4 + 17 * np.sin(u * 8.5 - w * 3) * np.sin(u * np.pi) ; r = 10 + 8 * np.sin(np.clip(u * 1.2, 0, 1) * np.pi * .6)
    pts = np.stack([bx, by], -1); s = tube(a, pts, r, draw=False)
    for i in range(2, 22, 3):                                                              # bristles, and lights along it
        nx, ny = by[i + 1] - by[i - 1], -(bx[i + 1] - bx[i - 1]); l = np.hypot(nx, ny) + 1e-6; nx, ny = nx / l, ny / l; sw = 2 * np.sin(w * 10 + i); tube(a, [(bx[i] + nx * r[i] * .8, by[i] + ny * r[i] * .55), (bx[i] + nx * (r[i] + 7) + sw, by[i] + ny * (r[i] + 7) * .66)], [1.8, .7], 1., own=.5)
    tube(a, pts, r, 1., .1, bands=-.34, phase=-w * 8)
    for i in range(1, 25, 2):
        lx, ly = int(bx[i]), int(by[i] + 2)
        if 0 <= lx < W - 1 and 0 <= ly < H and np.sin(w * 6 - i) > 0: a[ly, lx:lx + 2] = 1
    for k in range(4):                                                                     # four jaws round a hole
        an = (-1, -.38, .38, 1)[k] * (.35 + .95 * jaw); c, sn = np.cos(an), np.sin(an); ln = 21 - 3 * (k in (1, 2)); jp = [(hx + 5 - v * ln * c + 4 * v * (1 - v) * 2, hy + (v * ln * sn + 7 * np.sin(v * 3.1) * np.sign(an) * .7) / 1.5) for v in np.linspace(0, 1, 8)]; m = tube(a, jp, np.linspace(5.6, .9, 8), 1., own=.26); s |= m
    s |= ball(a, hx + 8, hy, 13, 9.5, 1., tex=.5)
    if jaw > .45: g = np.hypot((X - hx + 1) / (3 + 4.5 * jaw), (Y - hy) / (2 + 4.6 * jaw)); a[g < 1.75] = 2; a[g < 1.55] = 0; a[(g < 1.55) & (Y < hy)] = 1; a[g < 1.2] = 2; m = g < 1; a[m] = 2 if plates else 3; tooth = m & (g > .66) & (np.sin(np.arctan2(Y - hy, X - hx) * 9 + t * .1) > 0); a[tooth] = 1; a[(g < .4) & m] = 2 if plates else 1
    box = NONE
    if plates:                                                                             # a plate on its brow, with a light under it
        ox, oy = hx + 14, hy - 8 - 3 * glow; ball(a, ox, oy + 1, 9, 6, 1.1, own=.3)
        if glow > .5: e = np.hypot((X - ox + 1) / 1.35, Y - oy); a[e < 5] = 2; a[e < 4.1] = 3; a[e < 1.9 + .3 * np.sin(t * .6)] = 1; box = boxed(ox - 7, oy - 5, ox + 6, oy + 5)
    elif jaw > .6: box = boxed(hx - 8, hy - 6, hx + 7, hy + 6)
    return s, box
def arena(p):
    a = dark(); x = X + p; w = 2 * np.pi / 200; a[:] = ramp(np.clip(.04 + .2 * smooth(26, 56, Y) + .1 * np.sin(x * w * 7 + Y * .2) * np.sin(x * w * 3 - Y * .13), 0, .3), X + p, Y)
    for i in range(6):
        c = (i * 200 / 6 + 14 - p) % 200 - 30; m = (np.abs(X - c) < 3 + (Y - 22 - i * 3 % 11) * .16) & (Y > 22 + i * 3 % 11); lay(a, m, np.clip(.3 - (X - c) * .03, .1, .5), p)
    r = 50 + wave(X[0] + 2 * p, (1.8, 6, 0), (1.2, 14, 1), (.8, 26, 2)); m = Y > r; rimmed(a, m, np.clip(.9 - (Y - r) * .12, .1, 1), 2 * p); r = 5 + wave(X[0] + 2 * p, (1.8, 8, 0), (1.3, 18, 1)); m2 = Y < r; rimmed(a, m2, np.clip(.2 + .8 * (r - Y < 1.2), .1, 1), 2 * p); motes(a, p, 30, 1); return a, m | m2
def one(c, i):
    if c in 'ehi': import more3; return more3.one(c, i)
    box = NONE
    if c == 'a':
        a = farvents(i)
        for k, (vx, top) in enumerate(VENTS): smoke(a, vx - 2 * i, top, i, k, 1.1, .75)
        embers(a, i, 14); s = put(a, VENT, 2 * i); say(a, i, 14, 76, 'MILE THREE', TITLE); say(a, i, 170, 56, 'IT GOES STRAIGHT DOWN')
    elif c == 'f':
        a, s = fall(i)
        if i > 340: say(a, i, 344, 72, 'UP: THE GALLERY', 'DOWN: THE FIRE')
    elif c == 'u': a = farvents(400 + i); embers(a, i, 14); s = put(a, GAL, 2 * i)
    elif c == 'l': a, s = tube_(i); say(a, i, 6, 50, 'DO NOT TOUCH IT')
    elif c == 'b':
        a, s = arena(i); k = smooth(70, 190, i)
        if i > 66: h, _ = worm(a, i, True, tl=0, sink=64 * (1 - k)); s = s | h if i > 170 else s
        if 50 < i < 120 and i % 20 < 15: warning(a, 9)
    elif c in '12': a, s = arena(i); h, box = worm(a, i, c == '1'); s = s | h
    else: a, _ = arena(i); k = smooth(20, 130, i); sh = (3 * (i % 2) - 1) * (i < 70); worm(a, i + sh, False, tl=(i * 3) % 60 * (1 - k) + 100 * k, sink=58 * k ** 1.4); bursts(a, 84, 30, i, 9, 34, 7, 24); s = nosol(); say(a, i, 100, 48, 'THE FIRE KEEPS IT'); fade(a, smooth(146, 159, i), i)
    n = dict(a=380, f=420).get(c, 320)
    if c in 'aful': joint(a, i, n)
    if c == 'b': joint(a, i, 200, last=False)
    return a.astype(np.uint8), s, css, box
