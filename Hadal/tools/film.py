"""Films the stage.  py tools/film.py -> build/film.npz;  py tools/film.py sheet FROM TO STEP out.png -> a look at it
Clips: flight (0..FLY), then the boss: a loop with the lantern, the same loop without, its end; and the title.  25 pictures a second."""
import sys, numpy as np
from paint import *
CITY, TRENCH, JAWS, GUT, ABYSS, ENTER, FLY = 0, 300, 600, 690, 1110, 1200, 1320          # where each part begins
LOOP, DEATH, TITLE = 200, 170, 200
rng = np.random.default_rng(3)
# ================================================================ the country outside: three strips, painted once
L, HS = 1700, 160
def cam(p): return 98 * smooth(300, 610, p)
sy, sx = np.mgrid[0:HS, 0:L].astype(np.float32); xs = np.arange(L, dtype=np.float32)
def bed():
    """what is solid, world dots x rows; and how light it is"""
    c0 = cam((xs - 64) / 2); lump = fbm(xs / 23, 3) * 9 + fbm(xs / 7, 9) * 3 - 6
    floor = 49 + lump * .8 - 6 * smooth(620, 760, xs) + 2 * smooth(900, 1000, xs); ceil = -20 + 27 * smooth(600, 720, xs) + (fbm(xs / 19, 40) * 13 - 6) * smooth(600, 700, xs)
    gap = 1130; ceil -= 14 * smooth(1120, 1210, xs); floor += 6 * smooth(1120, 1210, xs)                      # open water before the jaws
    s = (sy > (floor + c0)) | (sy < (ceil + c0)); t = np.full(s.shape, -1., np.float32)                        # t: tones set by hand
    def column(x, w, top, bottom, broken=False):
        for i in range(w + 4):
            cap = 2 <= i < w + 2; y0 = top + (int(noise(i / 2.3, x) * 7) if broken else 0) + (0 if cap else 0)
            for y in range(int(y0), int(bottom)):
                head = y < y0 + 3 and not broken
                if cap or head: s[y, x + i] = True; u = (i - 1.5) / (w + 1); t[y, x + i] = (.98 - .75 * u if not head else .9 - .4 * u) - (.28 if (i % 3 == 0 and not head) else 0)
    def beam(x0, x1, y, h=4):
        for q in range(x0, x1):
            if noise(q / 9, y) < .16: continue
            for r in range(h): s[y + r, q] = True; t[y + r, q] = (1., .62, .5, .22, .2, .1)[r] - (.3 if q % 9 == 0 else 0)
    f = lambda x: int(floor[x] + c0[x])
    column(170, 7, 31, 60, True); column(205, 7, 27, 60); column(236, 7, 25, 60); beam(200, 250, 21, 4); column(284, 7, 36, 60, True)
    column(352, 8, 0, 15, True); beam(330, 392, 0, 3); column(376, 8, 0, 20, True); column(372, 8, 40, 60)
    column(440, 7, 24, 60, True); column(456, 7, 30, 60); beam(438, 470, 40, 3); column(520, 8, 0, 21, True); column(548, 8, 0, 14); beam(505, 575, 0, 4); column(536, 9, 37, 60, True)
    for x, up, h in ((760, 0, 9), (820, 1, 9), (886, 0, 9), (944, 1, 8), (1000, 0, 9), (1062, 1, 8)):    # teeth of rock in the trench
        e = (ceil if up else floor)[x] + c0[x]
        for i in range(-13, 14):
            w = h * max(0, 1 - abs(i + 3 * np.sin(i)) / 13) ** .8
            for y in range(int(w) + 5): yy = int(e + (y - 3 if up else 3 - y)); s[min(yy, HS - 1), x + i] = True
    # the face of the thing: a wall with a mouth in it
    fx = 1250; my = 28 + c0[1290]; u = np.clip((xs - fx) / 60, 0, 1); half = 24 - 3 * smooth(0, 1, u) - 2 * smooth(1330, 1380, xs) - smooth(1340, 1390, xs) * (4 * fbm(xs / 9, 21) + 3 * np.maximum(0, np.sin(xs * .35)) ** 2 - 3); lip = np.where(xs >= fx, half, 99)
    out = xs >= fx; bulge = 26 * np.sqrt(np.clip(1 - ((sy - my) / 78) ** 2, 0, 1)); face = (sx > fx + 26 - bulge) & (np.abs(sy - my) > np.where(out, half + 5 * np.clip(1 - (xs - fx) / 14, 0, 1) ** 2, 27)); s[:, 1262:] = False; s |= face; teeth = np.zeros(s.shape, bool)
    for k, x in enumerate(range(1258, 1352, 12)):
        for up in (-1, 1):
            xx = x + (6 if up > 0 else 0); ln = (10, 7, 9, 6)[k % 4]
            for i in range(-4, 5):
                q = xx + i
                if 0 <= q < L:
                    base = my + up * half[q] if q >= fx else my + up * 26; n = ln * (1 - abs(i) / 4.6)
                    for y in range(int(n) + 1): yy = int(base - up * y); s[yy, q] = True; teeth[yy, q] = True; t[yy, q] = 1. - .16 * (i + 3)
    dark = smooth(1330, 1372, xs); d = depth(s, 14); hgt = np.sqrt(d) * 2.4 + fbm(sx / 6, sy / 5) * 4.2 + fbm(sx / 2.4, sy / 2.4) * 1.1; gx = np.zeros_like(hgt); gy = np.zeros_like(hgt); gx[:, 1:-1] = hgt[:, 2:] - hgt[:, :-2]; gy[1:-1] = hgt[2:] - hgt[:-2]
    tone = .5 + .17 * gx + .2 * gy - .02 * d; tone = np.where(d < 3, np.maximum(tone, .5), np.maximum(tone, .24)); top = s & ~np.roll(s, 1, 0); tone[top] = 1; tone[np.roll(top, 1, 0) & s] += .2; und = s & ~np.roll(s, -1, 0) & (sy < HS - 1); tone[und] = np.where((sx[und] // 3) % 3 < 2, 1, .6); tone = np.where(t >= 0, t, tone); tone = np.where(s, np.clip(tone, .12, 1), 0)
    tone = np.where(s, tone * (1 - .6 * dark) + 0, 0); tone = np.where(s & (d < 2), np.maximum(tone, .75), tone); return s, tone, teeth
SOL, TON, TEETH = bed(); BED = np.where(SOL, ramp(TON, sx, sy), 255).astype(np.uint8)
def skyline(seed, n, lo, hi, wlo, whi, base, w):
    r = np.random.default_rng(seed); m = np.zeros((56, w), np.float32)
    x = 0
    while x < w:
        k = r.integers(wlo, whi); h = r.integers(lo, hi); top = base - h; e = min(w, x + k); m[max(0, top):, x:e] = np.maximum(m[max(0, top):, x:e], .7); m[max(0, top):, x:min(w, x + 2)] = 1; kind = r.integers(4)
        if kind == 0: m[max(0, top - 6):top, x + k // 2:x + k // 2 + 1] = .9                                 # a mast
        if kind == 1:
            for i in range(k): q = int(5 * (1 - abs(2 * i / k - 1))); m[max(0, top - q):top, min(w - 1, x + i)] = .8     # a gable
        if kind == 2:
            for i in range(k): q = int(4 * np.sqrt(max(0, 1 - (2 * i / k - 1) ** 2))); m[max(0, top - q):top, min(w - 1, x + i)] = .8     # a dome
        for yy in range(top + 3, 56, 5):
            for xx in range(x + 3, e - 2, 4):
                if r.random() < .75: m[yy:yy + 2, xx:xx + 1] = 0                                               # windows
        x += k + r.integers(1, n)
    return m
FAR = skyline(5, 6, 8, 26, 6, 14, 50, 500); MID = skyline(11, 26, 14, 36, 11, 22, 56, 900)
# ================================================================ pieces of the picture
def layer(a, mask, tone, ox, oy, order=(2, 0, 1)):
    """paint where mask, dithered on the layer's own grid"""
    v = ramp(tone, X + ox, Y + oy, order); a[mask] = v[mask]
def strip(m, ox, oy=0):
    j = np.clip(np.arange(W) + int(ox), 0, m.shape[1] - 1); i = np.arange(H) + int(oy); out = m[np.clip(i, 0, H - 1)][:, j].copy(); out[i < 0] = 0; return out
def rays(p, k): return k * np.clip(np.sin((X + Y * .9) / 11 + p * .03) + .6 * np.sin((X + Y * .9) / 5.3 - p * .021) - .55, 0, 1) * np.clip(1 - Y / 44, 0, 1)
SN = [(rng.integers(0, 256), rng.integers(0, 200), sp, rng.random() * 9) for sp in (.5, 1, 1, 2, 2, 3) for _ in range(9)]
def snow(a, p, vx=1., vy=.15, n=54, c=0, oy=0):
    for x, y, s, f in SN[:n]:
        xx = int((x - p * s * vx) % 160) - 16; yy = int((y + p * vy * s + 1.5 * np.sin(p * .05 + f) - oy * s * .5) % 60) - 2
        if 0 <= xx < W and 0 <= yy < H and a[yy, xx] == 2: a[yy, xx] = c
def bubbles(a, p, n, speed, c=1):
    for i in range(int(n)):
        x = int((i * 53.7 - p * speed * (1 + i % 3 * .5)) % 150) - 10; y = int((i * 31.3 - p * .7) % 60) - 2; r = i % 3
        for dx, dy in (((0, 0),), ((0, 0), (1, 0)), ((0, 1), (1, 0), (2, 1), (1, 2)))[r]:
            if 0 <= x + dx < W and 0 <= y + dy < H: a[y + dy, x + dx] = c
def surface(a, p):
    """light on the underside of the sea"""
    v = noise((X + 2 * p) / 9, Y / 1.7 + p * .06) + .5 * noise((X + p) / 4 + 9, Y / 1.2 - p * .05); k = v * 1.1 - Y / 7.5; layer(a, k > .4, np.clip(k * .55, .2, .5), 0, 0)
def leviathan(a, x0, y0, t, k=1.):
    """a very long thing behind everything: body along x, waves running down it.  Never solid"""
    u = X - x0; ln = 330.; w = np.clip(u / ln, 0, 1); c = y0 + 5 * np.sin(u * .022 - t * .05) * (.3 + w); r = 19 * np.clip(w * 9, 0, 1) ** .5 * np.clip((1 - w) * 1.35, 0, 1) ** .7 + .01; v = (Y - c) / r; m = (np.abs(v) < 1) & (u > 0) & (u < ln)
    nz = np.sqrt(np.clip(1 - v * v, 0, 1)); tone = (.32 * np.clip(-v * .7 + nz * .55, 0, 1) + .09 * noise(u / 7, v * 4) + .04) * k; mouth = (u < 34) & (np.abs(v - .32 - u * .004) < .1); tone[mouth] = 0
    fin = (np.abs(u - 92 - (Y - c) * .7) < 13 - (Y - c - r * .5) * .55) & (Y > c + r * .5); a[fin & ~m] = ramp(np.full(a.shape, .13 * k), X - x0, Y)[fin & ~m]; layer(a, m, tone, -int(round(x0)), 0)
    for i in range(16):
        q = 46 + i * 15; z = min(q / ln, 1); cy = y0 + 5 * np.sin(q * .022 - t * .05) * (.3 + z) + 3; xx = int(x0 + q); b = np.sin(t * .13 - i * .55)
        if 0 <= xx < W - 1 and 0 <= int(cy) < H and b > -.2: a[int(cy), xx] = 1; a[int(cy), xx + 1] = 1 if b > .5 else 0
    ex, ey = x0 + 24, y0 - 6 + 1.5 * np.sin(24 * .022 - t * .05); e = np.hypot((X - ex) / 1.35, Y - ey); a[e < 4.2] = 2; a[(e < 3.1)] = 1; a[(np.abs(X - ex + .8) < 1.1) & (e < 2.6)] = 2
def outside(p):
    ox, oy = int(2 * p), int(round(float(cam(p)))); a = np.full((H, W), 2, np.uint8); sky = 1 - smooth(0, 26, oy); deep = smooth(20, 90, oy)
    base = np.clip(.14 - Y / 260 - oy / 500, 0, 1) + (rays(p, .26) if sky > 0 else 0) * sky; a[:] = ramp(base * .9, X, Y)
    if oy < 60: f = strip(FAR, p // 2, oy // 3); layer(a, f > .1, f * .17, p // 2, oy // 3)
    if oy < 60: f = strip(MID, p, oy // 2); a[(strip(MID, p, oy // 2) > .1)] = 2; layer(a, f > .1, np.where(f > .95, .42, f * .33), p, oy // 2)
    if oy < 12: b = a.copy(); surface(b, p); k = np.arange(H) < 9 - oy; a[k] = b[k]
    if oy > 30:                                                                             # the far wall of the trench
        v = fbm((X + p) / 17, (Y + oy * .5) / 9); r = (v - .42) * 1.1 * deep; a[:] = np.where(a == 2, ramp(np.clip(r, 0, .3), X + p, Y + oy // 2), a)
    lx = 150 - (p - 345) * 1.72
    if -340 < lx < 130 and p > 340: leviathan(a, lx, 30 - oy * .06, p, .7)
    for i, kx in enumerate(range(250, 700, 37)):                                            # kelp, nearer than the wall, not solid
        x = kx - p * 1.5 + 60
        if -8 < x < W + 8:
            top = 12 + (i * 7) % 17 + 60 - oy; yy = np.arange(H); c = x + 3.2 * np.sin(yy * .16 + p * .06 + i) + 1.2 * np.sin(yy * .4 - p * .09)
            for y in range(max(0, int(top)), H):
                q = int(c[y]); lf = 2 if (y + i) % 5 < 2 else 1
                for z in range(q - (lf if y % 10 < 5 else 0), q + 1 + (lf if y % 10 >= 5 else 0)):
                    if 0 <= z < W: a[y, z] = 0 if z != q or y % 3 else 2
    snow(a, p, 1, .1, 30 + int(24 * deep)); b = BED[oy:oy + H, ox:ox + W]; s = b != 255; rim = grow(s) & ~s; a[rim] = 2; a[s] = b[s]; return a, s.copy(), 0
# ================================================================ inside it.  Magenta, buff, teal: another world
VALVES = [(150, 0), (262, 20), (374, 44), (486, 8), (598, 30), (704, 50)]                  # where, and when they breathe
def valve(q, ph): return .5 - .5 * np.cos((q + ph) * 2 * np.pi / 84)                       # 0 wide open, 1 shut
def gutwalls(q):
    x = np.arange(W) + 2. * q; br = np.sin(q * .075); top = 7 + 2.6 * np.sin(x / 21) + 2 * np.sin(x / 9.5 - q * .11) + 1.6 * br; bot = 48 + 2.6 * np.sin(x / 25 + 2) + 2 * np.sin(x / 8.7 + q * .1) - 1.6 * br; hv = np.zeros(W)
    for vx, ph in VALVES: g = np.exp(-((x - vx) / 8.5) ** 2); s = valve(q, ph) ** .8; top += g * (2 + 7 * s); bot -= g * (2 + 7 * s); hv = np.maximum(hv, g)
    return top, bot, hv
def inside(q):
    x = X + 2 * q; top, bot, hv = gutwalls(q); beat = np.clip(np.sin(q * .15), 0, 1) ** 3; O = (2, 1, 0); a = np.full((H, W), 2, np.uint8); mid = (Y - 27.5) / 27.5
    v = fbm((X + q * .5) / 13, Y / 7 + .3 * np.sin(q * .04)); a[:] = ramp(np.clip((v - .4) * .8 + .12 * np.abs(mid) + .07 * beat, 0, .42), X + q // 2, Y, O)
    for k in range(-2, 24):                                                                # ribs, going away from us: two rows of them at two speeds
        for sp, wd, tn, bow, off in ((.5, 2.5, .3, 7, 0), (1, 3.6, .62, 13, 19)):
            c = k * 38 + off - q * sp + 60
            if -20 < c < W + 20: d = X - c - bow * (1 - mid ** 2) * -1; m = np.abs(d) < wd * (.75 + .35 * np.abs(mid)); a[(np.abs(d) < wd * (.75 + .35 * np.abs(mid)) + 1.2)] = 2; layer(a, m, np.clip(tn * (.9 - .55 * d / wd) + .1 * beat, 0, 1), int(c), 0, O)
    s = (Y < top) | (Y > bot); d = np.where(Y < top, top - Y, Y - bot); fold = np.sin(d * .72 + 3 * fbm(x / 12, 7) - q * .05) * .5 + .5; vein = np.abs(fbm(x / 8, d / 5 + 60) - .5) < .035
    t = .42 + .3 * fold - .012 * d + .16 * beat * np.exp(-d / 5) + .3 * np.exp(-d * 1.1); t += hv * .3 * fold; t[vein] = 0; edge = s & (d < 1.15); rim = grow(s) & ~s; a[rim] = 2; w = ramp(np.clip(t, .05, 1), X + 2 * q, Y, O); a[s] = w[s]; a[edge] = 0
    for i in range(9):                                                                     # what floats there
        xx = int((i * 41 - q * 1.5) % 150) - 8; yy = int(14 + (i * 17) % 28 + 2 * np.sin(q * .08 + i))
        if 0 <= xx < W - 1 and a[yy, xx] == 2: a[yy, xx] = 0
    return a, s, 1
# ================================================================ the deep, and who lives there
def deep(p, light=0.):
    a = np.full((H, W), 2, np.uint8); r = 45 + 5 * fbm((X[0] + p) / 21, 77) + 3 * fbm((X[0] + p) / 6, 78); m = Y > r; layer(a, m, np.clip(.24 - (Y - r) * .02 + light * .2, 0, 1), p, 0); m2 = Y > 51.5 + 3 * fbm((X[0] + 2 * p) / 12, 5) - 1; layer(a, m2, np.clip(.5 - (Y - 50) * .07, .1, 1), 2 * p, 0); snow(a, p, 1, .12, 54); return a, m2
def lantern(a, x, y, t, size=1.):
    e = np.hypot((X - x) / 1.4, Y - y); glow = np.clip(1 - e / (15 * size), 0, 1) ** 2 * (.62 + .12 * np.sin(t * .4)); k = a == 2; v = ramp(np.clip(glow, 0, 1), X, Y); a[k] = v[k]
    a[e < 4.3 * size] = 2; a[e < 3.5 * size] = 3; a[np.hypot((X - x + .8) / 1.4, Y - y + .7) < 1.7 * size + .3 * np.sin(t * .5)] = 1
def angler(a, cx, cy, t, jaw=.1, lamp=None, light=1., gullet=0., roll=0., lure=True, stalk=True):
    """the fish: an upper head and a lower jaw on one hinge.  -> solid, where the lantern is, where the gullet is"""
    px0, py0 = X - cx, (Y - cy) * 1.5; cr, sr = np.cos(roll), np.sin(roll); px, py = px0 * cr + py0 * sr, -px0 * sr + py0 * cr; solid = np.zeros((H, W), bool); hx, hy = 10., 7.                 # the hinge
    lampx, lampy = lamp if lamp else (cx - 58, cy - 14); Lx, Ly = (lampx - cx), (lampy - cy) * 1.5
    def shade(x, y, rx, ry, extra, own):                                                    # a round thing lit by its own lamp
        u, v = x / rx, y / ry; r2 = u * u + v * v; nz = np.sqrt(np.clip(1 - r2, 0, 1)); dx, dy = Lx - x, Ly - y; dd = np.sqrt(dx * dx + dy * dy + 500); n = (u * dx / dd + v * dy / dd + nz * 22 / dd); return np.clip(n * 1.02 * light + .16 + .2 * np.clip(u * .8 - v * .5, 0, 1) + own, 0, 1) + extra
    skin = (fbm((px + 90) / 5, (py + 90) / 6) - .5) * .5 - .22 * (noise((px + 200) / 3.1, (py + 200) / 3.4) > .8)
    # tail and fins, beating
    f = np.sin(t * .22); tl = (px > 34) & (px < 66) & (np.abs(py - 9 * f * ((px - 34) / 32) ** 2) < 5 + (px - 34) * .75); v = .2 + .16 * np.sin(np.arctan2(py, px - 28) * 26); a[grow(tl)] = 2; layer(a, tl, np.clip(v, .05, 1), 0, 0)
    df = (px > -4) & (px < 40) & (py < -20) & (py > -46 - 4 * np.sin(px * .8) - 3 * f + abs(1) * np.abs(px - 14) * .7); a[grow(df)] = 2; layer(a, df, .26 + .2 * np.sin(px * 1.6), 0, 0)
    # the hollow of the mouth, seen before the jaws are laid on it
    body = (px / 46) ** 2 + (py / 34) ** 2 < 1
    a1, a2 = .10 + jaw * .3, .06 + jaw * .75                                               # how far each jaw is turned from the line of the mouth
    ang = np.arctan2(py - hy, -(px - hx)); left = px < hx; cave = body & left & (ang > -a1) & (ang < a2); x1, y1 = px - hx, py - hy
    c, s = np.cos(a2), np.sin(a2); jx, jy = x1 * c - y1 * s * 1., x1 * s + y1 * c                                         # the lower jaw's own axes
    low = ((jx + 17) / 42) ** 2 + ((jy - 1) / 25) ** 2 < 1; low &= (jy > 0) & (jx < 24); c, s = np.cos(a1), np.sin(a1); ux, uy = x1 * c + y1 * s, -x1 * s + y1 * c; up = body & ((uy < 0) | (px > hx - 2)) & ~(left & (ang > -a1) & (ang < a2)); hol = (px > -44) & left & (ang > -a1 - .1) & (ang < a2 + .1) & (px > -40 + 3 * np.abs(ang * 10)); full = up | low | cave
    a[grow(full)] = 2; a[cave | hol] = 2
    if gullet > 0:
        g = np.hypot((px + 10) / 13, (py - hy - (a2 - a1) * 11) / (3 + 9 * jaw)); m = (g < 1) & (cave | hol); a[m] = 3; a[(g < .62 + .1 * np.sin(t * .6)) & m] = 1; a[(g < .3) & m] = 3
    layer(a, low, shade(jx + 14, jy - 1 - 0, 44, 27, skin, .05), -int(cx), -int(cy)); layer(a, up, shade(px, py, 47, 35, skin, .03), -int(cx), -int(cy))
    a[up & (np.abs(uy + 1.5) < 1.6) & (ux < -2)] = 1; a[low & (jy < 2.2) & (jx < -2)] = 1; solid |= up | low                                                       # lips
    gill = up & (np.abs(np.hypot((px - 8) / 1., (py + 2)) - 21) < 1.2) & (px > 14); a[gill] = 2; gill = up & (np.abs(np.hypot((px - 8) / 1., (py + 2)) - 26) < 1.2) & (px > 16); a[gill] = 2
    pf = (np.abs(py - 8 - (px - 22) * .45 * f) < (px - 14) * .42) & (px > 15) & (px < 36); a[grow(pf)] = 2; layer(a, pf, .5 + .4 * np.sin(np.arctan2(py - 8, px - 10) * 22), 0, 0)
    for k in range(7):                                                                     # teeth
        tx = -9 - k * 5.4; ln = (12, 7, 15, 9, 16, 8, 11)[k]; w = 2.3
        m = (uy > -1) & (uy < ln) & (np.abs(ux - tx + uy * .12) < w * (1 - uy / ln) + .35) & (px > -47); a[m] = 1; a[m & (ux - tx > .7)] = 0
        ln = (8, 13, 7, 15, 9, 13, 8)[k]; tx -= 2.6; m = (jy < 1) & (jy > -ln) & (np.abs(jx - tx - jy * .12) < w * (1 + jy / ln) + .35); a[m] = 1; a[m & (jx - tx > .7)] = 0
    ex, ey = -14, -19; e = np.hypot(px - ex, py - ey); a[e < 7.4] = 2; k = e < 5.6; a[k] = 1; a[np.hypot(px - ex + 1.8, py - ey - .6) < 2.6] = 2
    brow = (np.abs(py - ey + 5.4 + (px - ex) * .22) < 1.8) & (np.abs(px - ex) < 9); a[brow] = 2
    x0 = cx - 20 * cr; y0 = cy - (27 * cr + 6) / 1.5                                        # the stalk
    if stalk:
        n = 60; end = 1. if lure else .42
        for i in range(int(n * end)):
            u = i / n; bx = x0 * (1 - u) ** 2 + 2 * u * (1 - u) * (cx - 42) + u * u * lampx; by = y0 * (1 - u) ** 2 + 2 * u * (1 - u) * (cy - 40) + u * u * (lampy - 3)
            for q in (0, 1):
                xx, yy = int(bx), int(by) + q
                if 0 <= xx < W and 0 <= yy < H: a[yy, xx] = 0 if q else 1
    return solid
def pose(t):
    """where the fish is, picture t of its loop; the loop closes"""
    w = 2 * np.pi * t / LOOP; cx = 98 + 3 * np.sin(w * 2) - 25 * (smooth(128, 146, t) - smooth(158, 188, t)); cy = 29 + 5 * np.sin(w) + 1.5 * np.sin(w * 3)
    jaw = .12 + .06 * np.sin(w * 5) + .95 * (smooth(62, 74, t) - smooth(100, 110, t)) + 1.05 * (smooth(122, 134, t) - smooth(144, 149, t)); return cx, cy, jaw, (cx - 55 + 5 * np.sin(w * 3) + 3 * np.sin(w * 7), cy - 15 + max(6 - cy + 15, 4 * np.sin(w * 4) - 8 * (smooth(116, 130, t) - smooth(156, 180, t))))
def boxed(x0, y0, x1, y1): return tuple(int(np.clip(v, 0, m)) for v, m in ((x0, 127), (y0, 55), (x1, 127), (y1, 55)))
def boss(t, lure):
    a, s = deep(FLY + t, .1); cx, cy, jaw, l = pose(t % LOOP)
    if lure: sol = angler(a, cx, cy, t, jaw, l, 1.); lantern(a, *l, t); return a, s | sol, 0, boxed(l[0] - 6, l[1] - 4, l[0] + 6, l[1] + 4)
    sol = angler(a, cx, cy, t, jaw, (cx - 40, cy + 4), .35 + .5 * min(1, jaw), max(0, jaw - .2), lure=False); return a, s | sol, 0, boxed(cx - 22, cy - 1, cx + 2, cy + 13) if jaw > .55 else (255, 0, 0, 0)
def burst(a, x, y, t, r):
    """a round of fire and what is thrown out of it"""
    if t < 0 or t > 22: return
    e = np.hypot((X - x) / 1.5, Y - y) + 2.4 * noise(X / 3 + x, Y / 2.4 + t * .3); q = r * smooth(0, 9, t); a[(e < q) & (e > q * smooth(5, 22, t))] = 3; a[(e < q * .72) & (e > q * smooth(3, 17, t))] = 1; k = (e < q * .4) & (t < 7); a[k] = 0
    for i in range(9):
        g = i * .7 + x; d = q * (1.1 + t * .05); xx, yy = int(x + np.cos(g) * d * 1.5), int(y + np.sin(g) * d)
        if 0 <= xx < W - 1 and 0 <= yy < H: a[yy, xx:xx + 2] = 1
def ending(t):
    a, _ = deep(FLY + LOOP + t, .1); k = smooth(30, 130, t); cx, cy, jaw, l = pose(0); sh = (3 * (t % 2) - 1) * (1 - smooth(60, 90, t)); cx += sh + 10 * k; cy += 52 * smooth(55, 150, t)
    angler(a, cx, cy, t * (1 - .5 * k), .5 + .4 * np.sin(t * .5) * (1 - k), (cx - 40, cy + 4), .75 * (1 - k * .7), .8 * (1 - smooth(50, 70, t)), roll=-.5 * k, lure=False)
    for i, (at, x, y, r) in enumerate(((0, -18, 4, 12), (6, 14, -10, 9), (13, -30, -8, 8), (20, 4, 12, 11), (28, 26, 2, 10), (35, -12, -14, 12), (43, 10, 4, 15), (52, -26, 8, 10), (60, 16, -6, 18), (74, -4, 0, 12), (90, 12, -8, 9))): burst(a, cx + x, cy + y, t - at, r)
    if t > 96: text(a, 'THE LANTERN IS OUT', None, 18, 1 if t % 8 > 1 or t > 112 else 2)
    if t > 118: text(a, 'THE SEA IS DARK AGAIN', None, 27, 0)
    return a, np.zeros((H, W), bool), 0
# ================================================================ the title
LOGO = {'H': [((0, 0), (5, 24)), ((14, 0), (19, 24)), ((5, 10), (14, 14))], 'A': None, 'D': None, 'L': [((0, 0), (5, 24)), ((5, 19), (18, 24))]}
def logo():
    m = np.zeros((24 * 4, 112 * 4), bool); y, x = np.mgrid[0:96, 0:448] / 4.; at = 0
    for ch in 'HADAL':
        u = x - at; box = (u >= 0) & (u < 20)
        if LOGO[ch]:
            for (x0, y0), (x1, y1) in LOGO[ch]: m |= (u >= x0) & (u < x1) & (y >= y0) & (y < y1)
        elif ch == 'A': e = 9.5 - (y / 24) * 8.0; m |= box & (np.abs(u - 9.5) < 2.6 + (y / 24) * 7.4) & ~((np.abs(u - 9.5) < (y - 6.5) / 24 * 7.6) & ((y < 14.2) | (y > 18.2)))
        else: r = np.maximum(np.abs(y - 12) / 12, 0); out = u < 10 + 9 * np.sqrt(np.clip(1 - r ** 2.6, 0, 1)); inn = (u > 5) & (np.abs(y - 12) < 7.4) & (u < 8 + 6 * np.sqrt(np.clip(1 - (np.abs(y - 12) / 7.4) ** 2.4, 0, 1))); m |= box & out & ~inn
        at += 23
    return m.reshape(24, 4, 112, 4).mean((1, 3)) > .5
LG = logo()
def title(t):
    w = 2 * np.pi * t / TITLE; a, s = deep(0, .1); a[:] = 2; r = 47 + 4 * np.sin(X[0] * 2 * np.pi / 100 + w) + 2 * np.sin(X[0] / 6.1); base = np.clip(.17 - Y / 300, 0, 1) + .2 * np.clip(np.sin((X + Y) / 10 + w) + .6 * np.sin((X + Y) / 5 - w) - .5, 0, 1) * np.clip(1 - Y / 48, 0, 1); a[:] = ramp(base, X, Y)
    x = 150 - (t / TITLE) * 500; leviathan(a, x, 34, t, 1.); layer(a, Y > r, np.clip(.5 - (Y - r) * .06, .05, 1), 0, 0)
    for i, (x, y, sp, f) in enumerate(SN[:40]):
        xx = int(x * .5 + 3 * np.sin(w + f)); yy = int((y + t * 56 / TITLE * (1 + i % 2)) % 56)
        if a[yy, xx] == 2: a[yy, xx] = 0
    full = np.zeros((H, W), bool); g = np.zeros((H, W), np.float32)
    for y in range(24): d = int(round(1.3 * np.sin(y * .45 + w * 6))) if y > 13 else 0; full[8 + y, 8 + d:120 + d] = LG[y]; g[8 + y] = 1 - y / 27
    rim = grow(grow(full)) & ~full; a[rim] = 2; sweep = np.abs(X + Y - (t * 3 % 400) + 20) < 5; v = ramp(np.clip(g + .05 + sweep, .32, 1), X, Y); a[full] = v[full]
    text(a, 'SIX MILES DOWN', None, 37, 1); return a, np.zeros((H, W), bool), 0
# ================================================================ the whole flight
NONE = (255, 0, 0, 0)
def flight(p):
    box = NONE
    if p < GUT: a, s, c = outside(p)
    elif p < ABYSS:
        a, s, c = inside(p - GUT)
        if p < GUT + 14: a[rng.random((H, W)) > (p - GUT + 2) / 15] = 2                      # the eyes get used to it
        if p > ABYSS - 16: bubbles(a, p, (p - ABYSS + 16) * 5, 7, 0)
    else:
        a, s = deep(p, .0); c = 0
        if p < ABYSS + 40: bubbles(a, p, int(80 * (1 - (p - ABYSS) / 40)), 6)
        if p >= ENTER - 60:                                                                # first only a light; then who carries it
            q = p - ENTER; k = smooth(-60, 75, q); cx, cy, jaw, l = pose(0); lx, ly = l[0] + 90 * (1 - k), l[1] + 8 * np.sin(q * .06) * (1 - k); see = smooth(20, 70, q)
            if see > 0:
                b = a.copy(); sol = angler(b, cx + 75 * (1 - smooth(10, 95, q)), cy, q * 1. + LOOP - (FLY - ENTER), jaw * smooth(100, 118, q) + (1 - smooth(100, 118, q)) * (.1 + .9 * (smooth(68, 78, q) - smooth(90, 98, q))), (lx, ly), see); show = np.hypot((X - lx) / 1.4, Y - ly) < 12 + 110 * smooth(15, 85, q); a = np.where(show, b, a)
                if q > 60: s = s | sol
            lantern(a, lx, ly, p, .35 + .65 * smooth(-60, 40, q))
        if ENTER - 40 < p < ENTER + 20 and p % 20 < 15: warning(a, 7)
    if 12 < p < 90: text(a, 'THE DROWNED QUARTER', None, 14, 1); text(a, 'HOLD SPACE TO FIRE', None, 23, 0)
    if GUT + 20 < p < GUT + 80: text(a, 'IT HAS SWALLOWED US', None, 19, 0)
    if GUT + 24 < p < GUT + 80: text(a, 'WAIT FOR THE WALLS', None, 28, 0)
    return a.astype(np.uint8), s, c, box
def one(k):
    n, i = k
    if n == 'fly': return flight(i)
    if n in 'AB': return boss(i, n == 'A')
    a, s, c = (ending if n == 'end' else title)(i); return a, s, c, NONE
CLIPS = [('fly', FLY), ('A', LOOP), ('B', LOOP), ('end', DEATH), ('title', TITLE)]
if __name__ == '__main__':
    if len(sys.argv) > 1: n, a, b, st, out = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]; r = [one((n, i)) for i in range(a, b, st)]; png([q[0] for q in r], [q[2] for q in r], out, 5, 1); sys.exit()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(7) as ex: r = list(ex.map(one, [(n, i) for n, k in CLIPS for i in range(k)], chunksize=20))
    np.savez_compressed('build/film.npz', img=np.stack([q[0] for q in r]), sol=np.stack([q[1] for q in r]), css=np.array([q[2] for q in r]), box=np.array([q[3] for q in r], np.uint8)); print('film', len(r), 'pictures')
