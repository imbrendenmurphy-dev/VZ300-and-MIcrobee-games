"""Mile five, two screens high: the works; no lamps; under the hammers, or by the furnace; the line; steam; the saws; down to the engine."""
from tallkit import *
import mile5
from mile5 import drop
CSS, ORDER = 0, (2, 0, 1); GATE = dict(d=[(56, 30)], b=[(84, 24)]); M = 4
def back(p, k=1.):
    a = dark(); x = X + p // 2; t = np.where((x % 56 < 4) | ((Y + 5) % 36 < 3), .2, 0.); t = np.where((x % 56 < 1) & (Y % 4 < 2), .4, t); lay(a, t > 0, t * k, p // 2)
    for i in range(int(p * .5 - 50) // 62, int(p * .5 + W + 50) // 62 + 1): x = i * 62 + 16 - p * .5; r = 18 + (i * 7) % 20; b = a.copy(); m = wheel(b, x, 18 + (i * 41) % 78, r, p * .28 * (-1) ** i / r * 1. + i, 8 + r // 2, 3, k=.36 * k); a[grow(m)] = 2; a[m] = b[m]
    for i in range(3):                                                                     # rods going up and down behind
        x = (i * 74 + 40 - p) % 222 - 40; h = 34 + 24 * np.sin(p * .06 + i * 2); m = (np.abs(X - x) < 3) & (Y < h + 14); a[grow(m)] = 2; lay(a, m, .13 * k, -round(x)); m = (np.abs(X - x) < 11) & (np.abs(Y - h - 14) < 5); a[grow(m)] = 2; lay(a, m, .2 * k, -round(x))
    return a
def frame(p, a, y0=4, y1=106): x = X + 2 * p; b = (x % 60 < 6) * 2; m = (Y < y0 + b) | (Y > y1 - b); sat(m, a, np.where(Y > 56, np.where(Y < y1 + 1.2, 1, .5), np.where(Y > y0 - 1.4, .95, .35)) - .3 * (x % 20 < 1), 2 * p); return m
# ================================================================ a: the works
COGS = [(x, (109, 3, 112, 0)[i % 4], (62, 66, 70, 60)[i % 4], (22, 24, 26, 21)[i % 4], 1 - 2 * (i % 2)) for i, x in enumerate(spots(M, 'a', 118))]
def works(p):
    a = back(p); s = nosol()
    for x, y, r, n, d in COGS:
        x = x - 2 * p
        if -r - 8 < x < W + r + 8: s = s | wheel(a, x, y, r, d * p * .9 / r, n, 5., spokes=6); s = s | wheel(a, x + d * 0 + 34, y + (16 if y > 56 else -14) * 0 + (-22 if y > 56 else 22), 15, -d * p * 3.6 / r, 9, 4.)
    s = s | frame(p, a); say(a, p, 14, 76, 'MILE FIVE', 'THE WORKS'); say(a, p, 190, 50, 'THE LAMPS ARE OUT'); return a, s
# ================================================================ d: without lamps
@lru_cache(1)
def tunw():
    n = width(M, 'd'); x, y, s, t = blank(n); lo, hi = 2 * reel.WIN[M]['d'][0] + 128, 2 * reel.WIN[M]['d'][1]; k = smooth(lo, lo + 60, x) * (1 - smooth(hi - 60, hi, x)); c = 56 - 18 * np.sin((x - lo) / 55) * k; s |= np.abs(y - c) > 36 - 3 * ((x // 40) % 2)
    for i, bx in enumerate(spots(M, 'd', 100)): e = c[0, bx] + (25 if i % 2 else -25); s |= rect(x, y, bx, e, 30, 22, 0) | rect(x, y, bx, e - (8 if i % 2 else -8), 38, 4, 0)
    e = s & ~(np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1)); up = s & ~np.roll(s, 1, 0); up[0] = False; return s, painted(s, np.where(up, 1, plates(x, y, 20, 12)).astype(np.float32)), e
def unlit(p): a = dark(); snow(a, p, 24); w = tunw(); s = cut(w[0], 2 * p); a[cut(w[2], 2 * p) & (noise((X + int(2 * p)) * .9, Y * .9) > .74)] = 0; say(a, p, 80, 70, 'FEEL YOUR WAY', 'S OR BUTTON 2: SONAR'); return a, s
def lit(p): a = dark(); s = lay_in(a, tunw()[1], 2 * p); q = np.hypot(X - 30, (Y - 56) * 1.5); a[((q - p * 5) % 60 < 1.6) & (a == 2)] = 0; bg = (a == 2) & (((X + p) % 22 < 1) | ((Y + 3) % 14 < 1)) & ((X + Y) % 2 < 1) & ~grow(s); a[bg] = 0; say(a, p, 80, 70, 'FEEL YOUR WAY', 'THE WALLS ANSWER'); return a, s
# ================================================================ u: the hammers
RAMS = [(x, i % 2, (0, 30, 50, 12, 26, 60)[i % 6]) for i, x in enumerate(spots(M, 'u', 92))]
def hammer(a, x, tip, up, w=14):
    sg = 1 if up else -1; v = (tip - Y) * sg; rod = (np.abs(X - x) < w * .4) & (v > 10); hd = (np.abs(X - x) < w) & (v >= 0) & (v < 13); col = (np.abs(X - x) < w * .62) & (np.abs(v - 17) < 2.2); sat(rod, a, .7 - .09 * np.abs(X - x + 2) - .3 * ((Y - tip) % 7 < 1), -round(x)); t = .62 - (X - x) * .028; t = np.where(v < 1.4, 1, t); t = np.where(np.abs(np.abs(X - x) - w + 3) < .6, t * .4, t); t = np.where((np.abs(np.abs(X - x) - 6) < 1) & (np.abs(v - 7) < 1), 1, t); sat(hd | col, a, t, -round(x)); return rod | hd | col
def rams(p):
    a = back(500 + p); s = nosol()
    for x, up, ph in RAMS:
        x = x - 2 * p; k = float(drop(p + ph, 84))
        if -24 < x < W + 24: s = s | (hammer(a, x, 24 + 44 * k, True) if up == 0 else hammer(a, x, 87 - 44 * k, False))
    s = s | frame(p, a); say(a, p, 8, 52, 'THE HAMMERS', 'WAIT, THEN GO'); return a, s
# ================================================================ l: the furnace.  Ladles that tip, over a river of it
LAD = [(x, (24, 44, 32)[i % 3], i * 27) for i, x in enumerate(spots(M, 'l', 104))]
def furnace(p):
    a = dark(); a[:] = ramp(np.clip(.02 + .34 * smooth(30, 108, Y) * (.55 + .5 * noise((X + p) / 15, Y / 10 + p * .03)), 0, .42), X + p, Y); x = X + 1.5 * p; m = (np.abs(x % 104 - 52) < 5) & (Y < 98) | (np.abs(Y - 14) < 2); a[grow(m)] = 2; lay(a, m, .3 - .03 * (x % 104 - 52) * (np.abs(x % 104 - 52) < 5), int(1.5 * p)); embers(a, p, 30, 1.4); x = X + 2 * p; s = Y < 4 + 2 * ((x % 40) < 5); sat(s, a, .4 + .6 * (Y > 2), 2 * p); r = 99 + 2 * np.sin(x[0] / 9 + p * .12) + 1.3 * np.sin(x[0] / 3.7 - p * .2); f = Y > r
    for q, y0, ph0 in LAD:
        c = q - 2 * p
        if -50 < c < W + 50:
            ph = (p + ph0) % 100 / 100.; tilt = 1.1 * float(smooth(.3, .4, ph) - smooth(.56, .66, ph)); u, v = X - c, (Y - y0) * 1.5; cs, sn = np.cos(tilt), np.sin(tilt); uu, vv = u * cs + v * sn, -u * sn + v * cs; pot = (np.abs(uu) < 17 - .24 * vv) & (vv > -13) & (vv < 16); st = (np.abs(np.abs(u) - 2.4) < .9) & (Y < y0 - 7) & (Y % 4 < 3); s = s | pot | st; rimmed(a, st, .8); sat(pot, a, .7 - .024 * uu - .25 * (np.abs(vv + 6) < 1.4) - .25 * (np.abs(vv - 5) < 1), -round(c)); a[pot & (vv < -10)] = 1
            if tilt > .55: g = (np.abs(X - c - 19 - .9 * np.sin(Y / 3 - p * .6)) < 3) & (Y > y0 + 3) & (Y < 98); f = f | g
    a[grow(f) & ~f] = 2; a[f] = 3; d = Y - r; a[f & (d > 0) & (d < 1.2)] = 1; a[f & (d < 0) & ((Y - p * 3) % 9 < 3) & (noise(X * .9, 3) > .5)] = 1; a[f & (d > 2) & (fbm(x / 13 + p * .03, Y / 3 + 30) > .68)] = 1; say(a, p, 8, 52, 'THE FURNACE', 'IT IS STILL LIT'); return a, s | f
# ================================================================ e: the line.  Things hang from a chain that runs towards us; under it a belt runs slower
HANG = [(300 + i * 118, (40, 18, 46, 28)[i % 4], i % 3) for i in range(8)]; CART = [(236 + i * 88, (22, 28, 16)[i % 3]) for i in range(6)]
def line(p):
    a = back(900 + p, .7); s = frame(p, a, 4, 104); x = X + 3 * p; ch = (Y > 5) & (Y < 9) & (x % 8 < 6); a[(Y > 4) & (Y < 10)] = 2; a[ch] = 1; s = s | (Y < 9)
    for x0, y, k in HANG:
        c = x0 - 3 * p + 20
        if -24 < c < W + 24:
            c += 2.4 * np.sin(p * .08 + x0); rod = (np.abs(X - c) < 1.7) & (Y > 8) & (Y < y + 1); sat(rod, a, .8 - .4 * (Y % 6 < 1)); u, v = X - c, Y - y
            if k == 0: m = (np.abs(u) < 13) & (v >= 0) & (v < 17); t = np.where((np.abs(u) > 11) | (v < 1.4) | (v > 15.4) | (np.abs(np.abs(u) * 1.4 - v + 1) < 1), 1, .32)
            elif k == 1: q = np.hypot(u, (v - 10) * 1.5); m = q < 15; t = np.where((q > 12.6) | (q < 4), .95, .3) + .3 * (np.abs(np.sin(np.arctan2(v - 10, u) * 3 + p * .1)) < .2)
            else: m = ((np.abs(u) < 5.6) & (v >= 0) & (v < 13)) | ((np.abs(u) < 12) & (v > 3) & (v < 7)) | (np.hypot(u, (v + .5) * 1.5) < 7.4) | (np.abs(np.abs(u) - 3.4) < 2) & (v > 0) & (v < 20) | (np.abs(np.abs(u) - 10.4) < 1.7) & (v > 3) & (v < 13); t = .75 - .05 * u - .5 * ((np.abs(np.abs(u) - 2.6) < 1) & (np.abs(v - .2) < 1))      # a man of iron, not finished
            sat(m, a, t, -round(c), -y); s = s | m | rod
    for x0, h in CART:
        c = x0 - 1.5 * p
        if -24 < c < W + 24: y = 104 - h; u, v = X - c, Y - y; m = (np.abs(u) < 13) & (v >= 0) & (v < h); t = np.where(v < 1.4, 1, .62 - .03 * u - .35 * (np.abs(v % 9 - 4) < .7) - .3 * (np.abs(np.abs(u) - 9) < .7)); sat(m, a, t, -round(c), -y); s = s | m
    b = (Y > 102.5) & (Y < 105); a[b] = np.where((X + int(1.5 * p)) % 8 < 5, 1, 2)[b]; say(a, p, 10, 60, 'THE LINE', 'NOBODY TOLD IT TO STOP'); return a, s
# ================================================================ h: steam
JETS = [(x, i % 3 == 1, (i * 29) % 72, (58, 66, 50, 62)[i % 4]) for i, x in enumerate(spots(M, 'h', 78))]
def steam(p):
    a = dark(); x = X + p
    for y0, w in ((18, 5), (34, 3), (52, 6), (74, 3), (90, 4)): m = np.abs(Y - y0 - 5 * np.sign(np.sin(x / 47. + y0))) < w; a[grow(m)] = 2; lay(a, m, np.clip(.2 - .04 * (Y - y0), .04, .24), p)
    a[(x % 92 < 4) & ((Y + X) % 2 < 1)] = 0; s = frame(p, a, 4, 105); j_ = nosol()
    for x0, top, ph, h in JETS:
        c = x0 - 2 * p
        if -24 < c < W + 24:
            t = (p + ph) % 72; k = float(smooth(26, 32, t) - smooth(46, 56, t)); by = 6 if top else 104; sg = 1 if top else -1; v = (Y - by) * sg; m = (np.abs(X - c) < 8) & (v > -2) & (v < 5) | (np.abs(X - c) < 5.4) & (v > 0) & (v < 9); sat(m, a, .8 - .08 * (X - c)); s = s | m
            if 6 < t < 26:                                                                 # it hisses first
                for j in range(9): xx, yy = int(c + 5 * np.sin(j * 2 + t)), int(by + sg * (9 + (t * 1.3 + j * 3) % 18)); (0 <= xx < W and 0 <= yy < H) and a.__setitem__((yy, xx), 1)
            if k > .03: z = 9 + h * k; w = 2.6 + .12 * v + 2 * np.sin(v * .5 - p * 1.3); m = (np.abs(X - c) < w) & (v > 8) & (v < z); a[grow(m)] = 2; n = noise(X / 2.6, Y / 2.6 - sg * p * 1.2); a[m] = np.where(n > .42, 1, 0)[m]; j_ |= m
    say(a, p, 10, 60, 'STEAM', 'IT HISSES FIRST'); return a, s | j_
# ================================================================ i: the saws, from the top to the bottom and back
SAWS = [(x, (0, 2.2, 4.1, 1.2, 5.3)[i % 5], (19, 15, 22)[i % 3], (.034, .042, .03)[i % 3]) for i, x in enumerate(spots(M, 'i', 96))]
def saws(p):
    a = back(1300 + p, .6); s = frame(p, a, 4, 106)
    for x0, ph, r, v in SAWS:
        x = x0 - 2 * p
        if -34 < x < W + 34:
            m = (np.abs(X - x) < 2) & ~s; a[(np.abs(X - x) < 3.4) & ~s] = 2; a[m & (Y % 3 < 2)] = 0; sn = np.sin(p * v + ph); y = 56 + 37 * sn; d = np.hypot(X - x, (Y - y) * 1.5); q = np.arctan2((Y - y) * 1.5, X - x) - p * .3; z = (q * 14 / (2 * np.pi)) % 1; m = d < r + 4.6 * (1 - z); t = .5 + .3 * np.clip((-.6 * (X - x) - .7 * (Y - y) * 1.5) / r, -1, 1); t = np.where(d > r - 1.4, 1, t); t = np.where(np.abs(d - r * .62) < .9, .1, t); t = np.where((np.abs(np.sin(q * 1.5)) * d < 1.6) & (d < r * .6), .1, t); sat(m, a, t, -round(x), -round(y)); a[d < 2.4] = 2; s = s | m
            if abs(sn) > .92:                                                              # sparks where it bites
                for j in range(14): xx, yy = int(x - 5 - (p * 3 + j * 5) % 26), int((104 if sn > 0 else 6) - np.sign(sn) * ((j * 3 + p) % 13)); (0 <= xx < W and 0 <= yy < H) and a.__setitem__((yy, xx), 1)
    say(a, p, 10, 60, 'THE SAWS'); return a, s
RAW = {'a': works, 'd': unlit, 'd+': lit, 'u': rams, 'l': furnace, 'e': line, 'h': steam, 'i': saws, 'b': lambda p: room(mile5, p, lambda a, q: a.__setitem__(slice(0, 56), back(1600 + q)[:56]))}
