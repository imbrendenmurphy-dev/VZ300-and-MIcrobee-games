"""Mile two, THE IRON GRAVE: among the wrecks; over the decks, or through a hold that rolls; a passage without light; the hermit."""
from scene import *
TITLE = 'THE IRON GRAVE'; css = 0
SEGS = [('a', 420), ('fork', 'u', 'l', 320), ('e', 480), ('dark', 'd', 320), ('h', 480), ('i', 480), ('b', 200)]; PHASES, DEATH = 2, 160
def hull(x, y, x0, base, ln, ht, tilt):
    """a ship on the sea floor, bow left"""
    u = (x - x0) / ln; yy = y - base - (x - x0) * tilt; deck = -ht * (1 + .35 * np.clip(.2 - u, 0, 1) / .2 + .15 * np.clip(u - .85, 0, 1) / .15); m = (u > 0) & (u < 1) & (yy > deck) & (u > .12 * np.clip((yy + ht * 1.2) / ht, 0, 1)); return m, yy - deck, u
def far(seed, w, scale, base):
    x, y = grid(w, H); t = np.zeros((H, w), np.float32); r = np.random.default_rng(seed); x0 = 10
    while x0 < w - 60:
        ln = int(r.integers(60, 130) * scale); ht = r.integers(9, 16) * scale; tl = (r.random() - .5) * .18; m, dk, u = hull(x, y, x0, base, ln, ht, tl); up = np.zeros_like(m)
        for k in range(3): q = x0 + ln * (.3 + .17 * k); hh = r.integers(6, 15) * scale; up |= (np.abs(x - q - (y - base) * tl) < 3.4 * scale) & (dk < 0) & (dk > -hh)
        q = x0 + ln * .2; up |= (np.abs(x - q) < .8) & (dk < 0) & (dk > -20 * scale); up |= (dk < 0) & (np.abs(dk + (x - q) * .5) < .6) & (x > q); house = (u > .28) & (u < .72) & (dk < 0) & (dk > -5 * scale); up |= house
        t = np.where(m, .62 - .02 * dk, t); t = np.where(up, .8, t); t = np.where(m & (np.abs(dk - 4) < .8) & (x % 6 < 2), 0, t); t = np.where(house & (x % 5 < 2) & (np.abs(dk + 2.5) < .7), 0, t); x0 += ln + int(r.integers(8, 50))
    return t
FAR, MID = far(3, 500, .7, 46), far(8, 900, 1.15, 54)
def cut(m, ox):
    j = np.clip(np.arange(W) + int(ox), 0, m.shape[1] - 1); return m[:, j]
def yard():
    x, y = grid(1300, H); fl = 48 + 6 * (fbm(x / 24, 3) - .5) * 1.6 + 2 * (fbm(x / 7, 9) - .5); s = y > fl; m = np.zeros_like(s)
    for r in ((190, 50, 46, 7, -.5), (222, 40, 5, 30, .2), (300, 8, 6, 40, .08), (322, 4, 60, 6, .1), (392, 47, 12, 22, -.3), (420, 52, 50, 8, .15), (505, 6, 8, 36, -.16), (520, 50, 9, 30, .4), (610, 46, 52, 8, -.34), (640, 6, 5, 28, 0), (664, 2, 58, 7, 0), (722, 48, 8, 34, .16), (792, 5, 7, 34, .2), (800, 48, 30, 14, -.2)): m |= rect(x, y, *r)
    for cx in (300, 505, 640): m |= (np.abs(x - cx - 6 * np.sin(y / 9)) < 1.6) & (y < 26) & (y % 4 < 3)
    h, dk, u = hull(x, y, 880, 66, 420, 74, 0); hole = np.hypot((x - 900) / 34, (y - 27) / (17 + 3 * noise(x / 4, y / 3))) < 1; m |= h & ~hole & ~((x > 900) & (np.abs(y - 27) < 17)); s |= m; return s, m
YS, YM = yard(); YARD = world(YS, YM)
def decks():
    x, y = grid(2 * 320 + 160, H); s = y > 49 + 1.4 * np.sin(x / 40); m = s.copy()
    for i, r in enumerate(((150, 44, 26, 14, 0), (150, 36, 14, 6, 0), (134, 39, 22, 2.5, .1), (252, 2, 16, 26, 0), (268, 42, 3, 24, .3), (330, 43, 34, 16, 0), (322, 34, 18, 6, 0), (404, 8, 60, 5, .16), (440, 44, 18, 14, .1), (505, 2, 20, 24, -.1), (560, 43, 26, 16, 0), (548, 36, 26, 2.5, -.14), (640, 4, 50, 14, 0))): m |= rect(x, y, *r)
    m |= y < 3 + 2 * noise(x / 6, 3) * (x > 200); return m, m
DS, DM = decks(); DECK = world(DS, DM)
def passage():
    x, y = grid(2 * 320 + 160, H); u = x / 64.; c = 28 + 6 * np.sin(u * 1.5) * smooth(60, 160, x) * (1 - smooth(640, 720, x)); s = (np.abs(y - c) > 19 + 2 * (np.sin(x / 9) > .3)); m = s.copy()
    for i, bx in enumerate(range(190, 700, 86)): g = c + (6, -6, 5, -5, 6, -4)[i % 6]; m |= (np.abs(x - bx) < 4) & (np.abs(y - g) > 13)
    return m, m
PS, PM = passage(); PASS = world(PS, PM); PEDGE = PS & ~np.roll(np.roll(PS, 1, 0) & np.roll(PS, -1, 0) & np.roll(PS, 1, 1) & np.roll(PS, -1, 1), 0, 0)
def sea(p, k=1.):
    a = dark(); a[:] = ramp(np.clip(.12 - Y / 240 + .16 * k * np.clip(np.sin((X + Y * .7) / 13 + p * .025) + .6 * np.sin((X + Y * .7) / 5.7 - p * .018) - .6, 0, 1) * np.clip(1 - Y / 40, 0, 1), 0, 1), X, Y); f = cut(FAR, p // 2); lay(a, f > .1, f * .17, p // 2); f = cut(MID, p); a[cut(MID, p) > .1] = 2; lay(a, f > .1, f * .36, p); return a
def roll(p): return p * .033 + .9 * np.sin(p * .045)
def hold(p):
    """inside a drum of iron that turns about us"""
    th = roll(p); v = (Y - 27.5) / 30; an = np.arcsin(np.clip(v, -1, 1)); s = (an + th) * 34 + 2000; x = X + 2 * p; a = dark(); c = np.cos(an); sh = .1 + .26 * c * (.75 + .25 * np.sin(s / 34 + .6)); t = sh * (.75 + .5 * noise(x / 9, s / 7)); seam = (s % 26.7 < 1.3) | (x % 32 < 1); t = np.where(seam, 0, t); rib = np.abs(x % 64 - 8) < 3.2; t = np.where(rib, .58 * c + .1 - .1 * (np.abs(x % 64 - 8) > 2), t); pipe = np.abs(s % 53.4 - 13) < 2.4; t = np.where(pipe & ~rib, .5 * c + .2 - .1 * (s % 53.4 - 13), t)
    po = np.hypot(x % 64 - 40, (s % 53.4 - 38) * 1.3); t = np.where(po < 7.4, .72 * c, t); t = np.where(po < 5.4, .0, t); t = np.where((po < 4.4) & ((x + s) % 5 < 2), .42, t); a[:] = ramp(np.clip(t * .56, 0, .42), x, np.floor(s)); m = np.zeros((H, W), bool); edge = (Y < 4 + (x % 32 < 5)) | (Y > 51 - (x % 32 < 5)); m |= edge; gate = np.zeros_like(m)
    for i, bx in enumerate(range(170, 640, 74)):
        d = x - bx; yc = 27.5 + 11 * np.sin(th + i * 1.9); g = (np.abs(d) < 4) & (np.abs(Y - yc) > 13.5); gate |= g
        rm = (np.abs(d) < 5.5) & (np.abs(np.abs(Y - yc) - 14.5) < 1.3); gate |= rm
    t = np.where(gate, .82 - .09 * ((x - 170) % 74 + 4) % 74 + .0, .5); m |= gate; tt = np.where(gate, np.clip(.5 + .4 * ((((x - 166) % 74) < 2.5)) - .3 * (((x - 166) % 74) > 6) - .25 * (s % 13 < 1), .1, 1), .55 - .4 * (x % 16 < 1)); rimmed(a, m, tt, 2 * p, 0); a[edge & (np.abs(Y - 27.5) < 24.4)] = 1; return a, m
def passdark(p, lit):
    o = int(2 * p); a = dark()
    if lit: s = put(a, PASS, o); q = np.hypot(X - 30, (Y - 28) * 1.5); w = (q - p * 5) % 60 < 1.6; k = w & (a == 2); a[k] = 0; bg = (a == 2) & (((X + p) % 22 < 1) | ((Y + 3) % 14 < 1)) & ~grow(s); a[bg & ((X + Y) % 2 < 1)] = 0; return a, s
    s = PS[:, o:o + W]; e = PEDGE[:, o:o + W]; x, y = X + o, Y; a[e & (noise(x * .9, y * .9) > .74)] = 0; motes(a, p, 12); return a, s
# ---------------------------------------------------------------- the hermit
def pose(t):
    w = 2 * np.pi * t / LOOP; cx = 92 + 5 * np.sin(w) - 12 * (smooth(120, 136, t) - smooth(160, 190, t)); cy = 34 + 2.5 * np.sin(w * 4); reach = smooth(40, 58, t) - smooth(96, 112, t); grab = smooth(118, 132, t) - smooth(150, 164, t); return cx, cy, reach, grab
def hermit(a, t, claw=True, see=1., tl=None):
    cx, cy, reach, grab = pose(t % LOOP if tl is None else tl); sol = nosol(); sx, sy = cx + 24, cy - 8
    u, v = X - sx, (Y - sy) * 1.5; c, s = np.cos(-.42), np.sin(-.42); uu, vv = u * c + v * s, -u * s + v * c; dk = vv + 20 + 3 * np.clip(-uu / 30, 0, 1); sh = (uu > -36 + np.clip(vv + 18, 0, 60) * .45) & (uu < 60) & (dk > 0) & (vv < 26 - np.clip(uu - 10, 0, 50) * .2)
    tn = .5 - .012 * vv + .16 * np.sin(vv * .5) * 0 - .3 * ((uu % 13 < 1.2) | ((vv + 40) % 10 < 1.2)) - .3 * (fbm(uu / 8 + 60, vv / 6 + 60, 2) > .6); tn = np.where(dk < 3, 1, tn); prt = (np.hypot((uu + 40) % 13 - 6.5, vv + 9) < 2.6); tn = np.where(prt & sh, 0, tn)
    fun = (np.abs(uu - 8) < 7) & (vv < -18) & (vv > -36); f2 = (np.abs(uu - 28) < 5) & (vv < -18) & (vv > -32); rimmed(a, fun | f2, np.where(np.abs(vv + 29) < 2.5, .95, .45 - .03 * (uu % 9)), 0, 0); rimmed(a, sh, np.clip(tn, .08, 1), 0, 0); sol |= sh | fun
    for i in range(4):                                                                     # legs, two and two
        ph = t * 2 * np.pi * 6 / LOOP + i * 1.6; fx = cx - 6 + i * 13 + 5 * np.sin(ph); fy = 52 - 3 * max(0, np.cos(ph)); tube(a, limb(cx + 2 + i * 7, cy + 8, fx, fy, 9 + 2 * i), np.linspace(3.6, 1.2, 12), .9)
    b = ball(a, cx - 2, cy + 3, 19, 11, 1., tex=.5); sol |= b
    for i, (ex, ey) in enumerate(((-13, -13), (-3, -16))): ex += 1.5 * np.sin(t * .1 + i); tube(a, [(cx - 7 + 6 * i, cy - 4), (cx + ex, cy + ey)], 1.6, 1); ball(a, cx + ex, cy + ey, 4.4, 3.2, .3, own=.8); a[np.hypot(X - cx - ex + 1.6, (Y - cy - ey) * 1.4) < 1.7] = 2
    op = .25 + .75 * max(grab, 0 if claw else reach); mo = np.hypot((X - cx + 13) / (8), (Y - cy - 5) / (1.5 + 5 * op)) < 1; a[grow(mo)] = 2
    if not claw and op > .6: a[mo] = 3; a[np.hypot((X - cx + 13) / 4.5, (Y - cy - 5) / 3) < .7 + .2 * np.sin(t * .6)] = 1
    for sg in (-1, 1): tube(a, limb(cx - 6, cy + 5 + 4 * sg, cx - 21, cy + 5 + sg * (1 + 6 * op), -4 * sg, 8), np.linspace(2.6, 1, 8), 1.)
    box = NONE
    if claw:
        gx, gy = cx - 34 - 20 * reach - 8 * grab, cy - 6 + 9 * np.sin(t * 2 * np.pi * 2 / LOOP) + 8 * reach; op = .2 + .8 * max(reach, grab) + .12 * np.sin(t * .5); tube(a, limb(cx - 8, cy + 1, gx + 14, gy + 1, 9), np.linspace(4, 5, 12), 1., bands=.15)
        px, py = X - gx, (Y - gy) * 1.5
        for sg in (-1, 1):
            an = sg * (.12 + .55 * op); c, s = np.cos(an), np.sin(an); q, w = -(px - 12) * c + py * s * 1., (px - 12) * s + py * c; q = -(px - 12) * c - py * -s; w = py * c + (px - 12) * -s if sg < 0 else py * c - (px - 12) * s; w = py * c + (px - 12) * s * 1.; q = -((px - 12) * c - py * s); rr = 11 * np.sqrt(np.clip(1 - ((q - 13) / 17.) ** 2, 0, 1)); m = (np.abs(q - 13) < 17) & (w * sg > .6) & (w * sg < rr); tt = .75 - .05 * w * sg + (-.25 if sg > 0 else .12); tt = np.where(w * sg < 2.4, 1 - .9 * (q % 5 < 1.6), tt); rimmed(a, m, np.clip(tt, .1, 1)); sol |= m
        kn = np.hypot(px - 13, py) < 7.5; a[grow(kn)] = 2; a[kn] = 0; k2 = np.hypot(px - 13, py) < 5.2; hot = max(reach, grab) > .5; a[k2] = 3 if hot else 2
        if hot: a[np.hypot(px - 13, py) < 2.4 + .8 * np.sin(t * .6)] = 1; box = boxed(gx + 5, gy - 4, gx + 20, gy + 5)
        sol |= kn
    elif max(grab, reach) > .55: box = boxed(cx - 21, cy, cx - 5, cy + 11)
    return sol, box
def bed(a, p):
    r = 50 + wave(X[0] + p, (1.6, 3, 0), (1, 7, 1), (.6, 13, 2)); m = Y > r; rimmed(a, m, np.clip(.75 - (Y - r) * .09 + .2 * np.sin((X + p) * 2 * np.pi * 20 / 200), .1, 1), p); return m
def arena(p):
    a = dark(); w = 2 * np.pi / 200; r = np.clip(np.sin((X * 1. + p) * w * 5 + Y * .2) + .6 * np.sin((X + p) * w * 11 + Y * .3) - .8, 0, 1) * np.clip(1 - Y / 40, 0, 1); a[:] = ramp(.16 * r, X, Y); q = X[0] + p
    top = 34 + 6 * np.sign(np.sin(q * w * 4)) + 3 * np.sin(q * w * 9); lay(a, (Y > top) & (Y < 50), .13, p); motes(a, p, 34); return a, bed(a, p)
def one(c, i):
    if c in 'ehi': import more2; return more2.one(c, i)
    box = NONE
    if c == 'a':
        a = sea(i); motes(a, i, 26); s = put(a, YARD, 2 * i); say(a, i, 14, 76, 'MILE TWO', TITLE)
        if i > 330: say(a, i, 330, 80, 'UP: THE DECKS', 'DOWN: THE HOLD')
    elif c == 'u': a = sea(420 + i, .6); motes(a, i, 26); s = put(a, DECK, 2 * i)
    elif c == 'l': a, s = hold(i); say(a, i, 6, 60, 'SHE IS ROLLING')
    elif c in ('d', 'd+'):
        a, s = passdark(i, c == 'd+')
        if c == 'd': say(a, i, 8, 116, 'NO LIGHT DOWN HERE', 'S OR BUTTON 2: SONAR')
        else: say(a, i, 8, 116, 'NO LIGHT DOWN HERE', 'THE WALLS ANSWER')
    elif c == 'b':
        a, s = arena(i); k = smooth(60, 180, i)
        if i > 50: b = a.copy(); h, _ = hermit(b, i, True, tl=0); d = int(round(100 * (1 - k))); a2 = dark(); s2 = nosol(); a2[:, d:] = b[:, :W - d]; s2[:, d:] = h[:, :W - d]; k2 = X >= max(0, d); a = np.where(k2 & (X > d + 2), a2, a); s = s | s2 if i > 150 else s
        if 60 < i < 130 and i % 20 < 15: warning(a, 7)
    elif c in '12': a, s = arena(i); h, box = hermit(a, i, c == '1'); s = s | h
    else:
        a, s = arena(i); k = smooth(30, 130, i); b = a.copy(); hermit(b, i, False, tl=100 * (1 - k)); d = int(26 * k ** 2) + (i % 2 if i < 90 else 0); a[d:] = np.where(b[:H - d] != a[:H - d], b[:H - d], a[d:]); s = nosol(); m = bed(a, i); bursts(a, 92, 28, i, 9, 34, 4, 24); say(a, i, 100, 48, 'THE HERMIT IS HOMELESS'); fade(a, smooth(146, 159, i), i)
    if c in ('a', 'u', 'l', 'd', 'd+'): joint(a, i, dict(a=420).get(c, 320))
    if c == 'b': joint(a, i, 200, last=False)
    return a.astype(np.uint8), s, css, box
