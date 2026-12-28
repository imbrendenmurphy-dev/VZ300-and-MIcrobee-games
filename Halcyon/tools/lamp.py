"""The lamp is lit: up the tower in the dark; the glass goes back; a match, and then another; the wick thinks about it; light; Nan sees it; and so does somebody out at sea.
64 x 128 dots of 0 to 3 and a colour set.   py build/t/sheet.py, or py tools/lamp.py -> build/look_film_lamp.png"""
import numpy as np, math, os, sys, random
import scenes as S
from scenes import A, M, ell, poly, rim, line, xx, yy, TX, CHK, dot, G, Y, B, R, ease, beam, tower, waves
from scenes2 import new, stars, ball, bird2, cap, lerp, clamp, sin, cos, pi, glit, shake
CUT = dict(climb=0, room=78, match=216, wick=300, blaze=384, nan=444, sea=500); N = 632           # score.py keeps to these
def shape(I, m, c, edge=B): I[rim(m)] = edge; I[m] = c
def dim(I, was, L):
    """of all that is not as it was, only so much is seen"""
    I[(I != was) & (TX >= L)] = B
def limb(I, a, b, c=G, w=4, bend=0.):
    """a sleeve from the shoulder to the hand, bent at the elbow, and the hand"""
    m = ((a[0] + b[0]) / 2 + bend * .5, (a[1] + b[1]) / 2 + abs(bend) * .5); t = np.full(I.shape, 9, np.uint8)
    for p, q in ((a, m), (m, b)):
        d = np.array([q[0] - p[0], (q[1] - p[1]) * 1.5]); l = max(1e-6, d @ d); u = np.clip(((xx - p[0]) * d[0] + (yy - p[1]) * 1.5 * d[1]) / l, 0, 1); t[np.hypot(xx - p[0] - u * d[0], (yy - p[1]) * 1.5 - u * d[1]) < w * .5 + .4] = 1
    s = t == 1; I[rim(s)] = B; I[s] = c; h = ell(b[0], b[1], 2.9, 2.1); I[rim(h)] = B; I[h] = Y
def who(I, x, y, hands, step=0., flip=1, eye='o', coat=G, lean=0., back=None):
    """Merrin from the side, 36 rows tall, feet at x, y; hands: where they are.  eye: o open, - shut, u looking up"""
    X = lambda a: x + flip * a; sw = 4.5 * sin(step * pi); up = abs(sin(step * pi)) * .8; far, near = hands
    for k, c in ((-1, B), (1, B)): fx = X(k * sw + k * .8); q = poly([(X(-3 + k), y - 9), (X(3 + k), y - 9), (fx + 2.6, y - 2), (fx - 2.6, y - 2)]); shape(I, q, R); b = ell(fx + flip * 1.2, y - 1.6, 4, 2) & (yy <= y); shape(I, b, Y)
    y -= up; far and limb(I, (X(3 + lean), y - 18), far, G, 4, 1.5 * flip)
    q = poly([(X(-5 + lean), y - 21), (X(5 + lean), y - 21), (X(7.5), y - 7), (X(-7.5), y - 7)]); shape(I, q, coat); I[q & (np.abs(yy - (y - 10)) < 1.1)] = R; I[q & ((xx - X(-3)) * flip < 0) & CHK] = B
    near and limb(I, (X(-1 + lean), y - 18), near, G, 5, 1.5 * flip); head(I, x, y, flip, eye, lean)
def head(I, x, y, flip=1, eye='o', lean=0.):
    X = lambda a: x + flip * a; hx, hy = X(1.5 + lean * 1.4), y - 28.5; h = ell(hx, hy, 11, 8.2); shape(I, h, Y); I[ell(X(12 + lean * 1.4), hy + 1.4, 1.9, 1.3)] = Y                       # and a nose
    c = (h | ell(hx - flip * 1.5, hy - 2.5, 12, 8.4)) & (yy < hy - 1.2 + (hx + flip * 4 - xx) * flip * .22 * ((hx + flip * 4 - xx) * flip > 0)); I[rim(c)] = B; I[c] = R; I[c & (yy > hy - 3) & (yy < hy - 1.6) & CHK] = B     # the cap, down over the ears
    line(I, hx + flip * 3, hy - 2, hx + flip * 13, hy - 2.6, R, 2); I[ell(hx - flip * 1, hy - 10, 2.4, 1.7)] = Y
    ex = int(hx + flip * 6.5); ey = int(round(hy + 1))
    if eye == '-': line(I, ex - 1, ey + 1, ex + 1, ey + 1, B)
    else: I[ey - (eye == 'u'):ey + 2 - (eye == 'u'), ex:ex + 2] = B
    dot(I, hx + flip * 2, hy + 4, R); dot(I, hx + flip * 4, hy + 4, R); line(I, hx + flip * 7, hy + 5, hx + flip * (8 if eye == '-' else 9), hy + 5, R)
def lens(I, x, y, r, lit=0., glint=None):
    """the glass: a bull's eye in rings.  lit: how many of its rings (0 to 1)"""
    q = ell(x, y, r, r * .72); I[rim(q)] = B; d = np.hypot(xx - x, (yy - y) * 1.4); I[q] = np.where((d / r * 4.4).astype(int) % 2 == 1, G, Y)[q] if lit < 1 else Y; I[q & (d / r * 4.4 % 1 < .22)] = B
    if 0 < lit < 1: I[q & (d < r * lit)] = Y
    if glint is not None: g = q & (np.abs((xx - x) + (yy - y) * 1.5 - glint * r) < 1.6); I[g] = Y
def flame(I, x, y, s, f):
    """a flame standing on x, y, s rows tall"""
    if s <= .4: return
    w = 1.6 * sin(f * .9) * (.3 + s * .05); t = (y - yy) / s; m = (t >= 0) & (t <= 1) & (np.abs(xx - x - w * t * t) < s * .42 * np.sqrt(np.clip(t + .12, 0, 1)) * np.sqrt(np.clip(1.02 - t, 0, 1)) * 1.5 + .3); I[rim(m)] = B; I[m] = Y; s > 5 and I.__setitem__(m & (t < .5) & (np.abs(xx - x) < s * .11), R)
# ---------------------------------------------------------------- 1. up
WIN = [(150, -5), (124, 5), (98, -5), (72, 5), (49, -4)]
def climb(f):
    climber = lerp(152, 46, clamp((f - 2) / 64)); cy = min(96, max(2, climber - 40)); I = new(); stars(I, f, 9, 70, 63); ball(I, 104, 50 - cy * .55 + 4, 12); V = yy + cy; tx = 46
    for x, y, s in ((112, 44, 1.2), (12, 70, .9)): q = ell(x - f * .1, y - cy * .6, 15 * s, 2.4 * s) | ell(x - 6 - f * .1, y - 2 - cy * .6, 7 * s, 2.4 * s); I[q] = np.where(CHK, G, B)[q]
    w = 15 + (V - 34) * .055; m = (np.abs(xx - tx) < w) & (V > 34); I[rim(m)] = B; k = ((V - 34) // 17).astype(int) % 2; I[m] = np.where(k == 1, R, Y)[m]; u = (xx - tx) / w; I[m & (TX > .62 + .45 * u)] = B     # the moon is on its right
    for wy, wx in WIN:
        a = clamp(1.25 - abs(climber - wy) / 13.); q = (np.abs(xx - tx - wx) < 4.6) & (V > wy - 8) & (V < wy + 1) | ell(tx + wx, wy - cy - 8, 4.6, 3.2); I[rim(rim(q) | q)] = B; I[rim(q)] = R; I[q] = B; I[q & (TX < a)] = Y
        if a > .3:                                                                       # somebody goes by, with something round
            h = tx + wx + (wy - climber) * -.55 * (1 if wx > 0 else -1); I[ell(h, wy - cy - 5.5, 2.4, 1.9) & q] = R; I[ell(h, wy - cy - 1, 2.8, 2.6) & q] = B; g = h + (3.4 if wx < 0 else -3.4); I[ell(g, wy - cy - 3, 2, 1.5) & q] = G
    top = 34 - cy                                                                        # the gallery, and the lamp room, dark
    if top > -8:
        g = (np.abs(xx - tx) < 21) & (np.abs(yy - top) < 1.6); I[rim(g)] = B; I[g] = Y; [line(I, tx + a, top - 6, tx + a, top - 2, R) for a in range(-20, 21, 5)]; line(I, tx - 20, top - 7, tx + 20, top - 7, Y)
        r = (np.abs(xx - tx) < 11) & (yy < top - 1) & (yy > top - 18); I[r] = B; [line(I, tx + a, top - 18, tx + a, top - 2, Y) for a in (-11, -4, 3, 10)]; h = poly([(tx - 15, top - 18), (tx, top - 28), (tx + 15, top - 18)]); shape(I, h, R); I[h & (xx < tx - 2) & CHK] = B; I[ell(tx, top - 29, 2, 1.5)] = Y
        a = clamp((f - 66) / 8); I[r & (yy > top - 10) & (TX < a * .8)] = Y
    return I, 0
# ---------------------------------------------------------------- 2. the lamp room
LX, LY, FLOOR = 88, 24, 55
def room(I, f, lit=False):
    """what is behind; and then the lamp without its glass"""
    if not lit: stars(I, f, 12, 46, 40); ball(I, 22, 13, 8)
    for x in (2, 42, 66, 110): I[4:45, x:x + 2] = R
    I[:3] = R; I[3] = Y; w = (yy > 44) & (yy < FLOOR); I[w] = R; I[w & ((xx + 4) % 16 < 1)] = B; I[45] = Y; I[w & (yy > 46) & CHK] = B; I[FLOOR:] = Y; I[(yy > FLOOR) & (((yy - FLOOR) % 3 == 2) | ((xx + (yy - FLOOR) // 3 * 13) % 26 == 0))] = R; I[(yy > FLOOR + 1) & (TX > .55)] = B
def stand(I):
    p = poly([(LX - 9, 40), (LX + 9, 40), (LX + 13, FLOOR + 2), (LX - 13, FLOOR + 2)]); shape(I, p, R); I[p & (xx > LX + 4) & CHK] = B; I[p & (yy > 45) & (yy < 48)] = Y; t = (np.abs(xx - LX) < 12) & (yy > 36) & (yy < 40); shape(I, t, Y); I[t & (yy > 38)] = R
    for s in (-1, 1): line(I, LX + s * 13, 22, LX + s * 11, 37, Y, 2)                   # the fork that holds it
def inroom(f):
    k = f; I = new(); room(I, f); was = new(); stars(was, f, 12, 46, 40); ball(was, 22, 13, 8); stand(I)
    up = ease(k / 20); walk = clamp((k - 20) / 34); lift = ease((k - 60) / 20); x = 16 + 46 * walk; y = FLOOR + 4 + 30 * (1 - up)
    rub = clamp((k - 96) / 4) * (1 - clamp((k - 124) / 6)); toe = 2.6 * lift * (1 - ease((k - 84) / 6)); set_ = k >= 84
    g = (lerp(x + 13, LX, ease((k - 62) / 20)), lerp(y - 15, LY, lift) - 3 * sin(pi * clamp((k - 66) / 18)) + (.8 * sin(k * 1.2) if 0 < walk < 1 or 0 < lift < 1 else 0))
    if set_: g = (LX, LY + (1 if k < 86 else 0))
    if k < 46: h = poly([(6, FLOOR + 3), (30, FLOOR + 3), (33, FLOOR + 8), (3, FLOOR + 8)]); I[h] = B; I[rim(h)] = Y
    gl = None if not set_ else (k - 118) * .14 - 1.2 if k > 116 else None
    if set_: lens(I, *g, 12, 0, gl)
    if set_ and k < 96: hands = ((LX - 12 - (k - 84) * .9, LY + 6 + (k - 84) * .8), (LX - 13 - (k - 84) * 1.1, LY + 8 + (k - 84) * .9))
    elif rub > 0: hands = ((x + 9, y - 13), (lerp(x + 10, LX - 4 + 4 * cos(k * .75), rub), lerp(y - 12, LY + 3 * sin(k * .75), rub)))
    elif k >= 96: hands = ((x + 9, y - 12), (x + 7, y - 11))
    else: hands = ((g[0] + 5 - 3 * lift, g[1] + 7), (g[0] - 9, g[1] + 5))
    eye, lean = 'u' if lift > .3 else 'o', 1.5 * lift * (1 - clamp((k - 84) / 8)) + 2 * rub; who(I, x, y - toe, (hands[0], None), walk * 5 if 0 < walk < 1 else 0, eye=eye, lean=lean)
    if not set_: lens(I, *g, 12)
    limb(I, (x - 1 + 2 * rub, y - toe - 18), hands[1], G, 5, 1.5); hands[1][1] < y - 14 and head(I, x, y - toe, 1, eye, lean)
    if rub > .9: q = ell(hands[1][0] + 1.5, hands[1][1], 4, 3); shape(I, q, R)
    if y > FLOOR + 5: I[FLOOR + 8:] = np.where((yy[FLOOR + 8:] > FLOOR + 8) & (xx[FLOOR + 8:] < 34), np.where((yy[FLOOR + 8:] % 3 == 0), R, B), I[FLOOR + 8:])
    d = np.hypot(xx - x, (yy - y + 18) * 1.5); L = np.clip(1.3 - d / 85., .5, 1); dim(I, was, L)
    if k in (84, 85, 86): [line(I, LX + cos(a) * 15, LY + sin(a) * 11, LX + cos(a) * 19, LY + sin(a) * 14, Y) for a in np.arange(.3, 6.2, .75)]
    if 122 < k < 134: M.art(I, ("..Y.. ..Y.. YYYYY ..Y.. ..Y..", ".Y. YYY .Y.")[(k // 3) % 2], LX - 7, LY - 9, dict(Y=Y))
    return I, 0
# ---------------------------------------------------------------- 3. a match, and another
def match(f):
    I = new(); fails, takes = 16, 40; on = clamp((f - takes) / 5) if f >= takes else 0; mx, my = lerp(94, 88, ease((f - 54) / 24)), lerp(44, 38, ease((f - 46) / 30)); fl = .06 * sin(f * 1.3) + .04 * sin(f * 2.9)
    if on:
        look = ease((f - 58) / 14); b = poly([(30, 64), (40, 50), (76, 50), (90, 64)]); shape(I, b, G); I[b & (np.abs(xx - 58) < 2)] = B
        h = ell(58, 34, 31, 21.5); shape(I, h, Y); e = ell(26, 37, 4.5, 4.5); shape(I, e, Y); e = ell(90, 37, 3.5, 4.5); shape(I, e, Y)
        c = (ell(57, 26, 34, 21) & (yy < 24 - 3.4 * np.cos((xx - 58) / 19.))); I[rim(c)] = B; I[c] = R; I[c & (yy > 17 - 3.4 * np.cos((xx - 58) / 19.)) & (((xx + 1) // 2) % 2 == 0)] = B; I[ell(57, 4, 6, 4)] = Y; I[rim(ell(57, 4, 6, 4))] = B
        glow = []
        for ex in (45, 70):                                                             # eyes, with the flame in them
            blink = f in (52, 53); q = ell(ex, 34, 5.4, .8 if blink else 5.2); I[q] = B
            if not blink: gx, gy = ex + lerp(2.6, 1.2, look), 34 + lerp(1.4, -1.8, look); glow.append((gx, gy))
            line(I, ex - 4, 27 - 1.6 * look, ex + 4, 26.6 - 1.6 * look, R, 2)
        I[ell(58, 41, 2.6, 1.5)] = R
        for a, b_ in ((36, 41), (40, 43), (35, 44), (77, 41), (81, 43), (76, 44)): dot(I, a, b_, R)
        o = 1.4 + 1.2 * look; q = ell(59, 47.5, 4 - look * 1.4, o); I[q] = B; look < .5 and line(I, 54, 47, 64, 47, B)
        L = np.clip(1.25 * on * (1 + fl) - np.hypot(xx - mx, (yy - my) * 1.5) / lerp(50, 82, ease((f - takes) / 22)), .0, 1.); I[TX >= L] = B; on > .7 and [I.__setitem__((slice(int(b) - 1, int(b) + 1), slice(int(a), int(a) + 2)), Y) for a, b in glow]
    sx = clamp((f - fails + 5) / 6) if f < takes - 6 else clamp((f - takes + 5) / 6); hy = my + (8 if on else 10 - 4 * sx); hx = mx + (0 if on else (sx - 1) * 12)
    if on or 11 < f < 24 or f > 34:                                                      # the hand and the match
        q = ell(mx + 9 if on else hx + 9, hy + 6, 9, 6) | poly([(hx + 8, hy + 1), (hx + 40, hy + 14), (hx + 40, 70), (hx + 6, 70)]); lit = 1. if on else .28; T = I.copy(); shape(T, q, Y); s = q & (xx > hx + 17); T[s] = G; line(T, hx + 17, hy + 2, hx + 13, 64, B); [line(T, hx + 2, hy + 3 + i * 3, hx + 8, hy + 3 + i * 3, B) for i in (1, 2)]; w = rim(q) | q; I[w] = np.where(TX < lit, T, B)[w]
        line(I, hx, hy - 6, hx + 3, hy + 4, R if on else Y, 2); on or I.__setitem__(ell(hx, hy - 7, 1.6, 1.3), R)
    for t0 in (fails, takes):
        q = f - t0; r = random.Random(t0 + f)
        if 0 <= q < (5 if t0 == fails else 3): [dot(I, mx + r.uniform(-10, 10) * (1 + q * .4), my + 3 + r.uniform(-6, 5) * (1 + q * .3), Y if i % 3 else R) for i in range(16 - q * 3)]
    if fails + 4 < f < fails + 16: q = f - fails - 4; [dot(I, mx + 2 * sin(q * .5 + i), my - i * 1.6 - q * .5, G) for i in range(min(6, q))]        # smoke, no more
    if on: flame(I, mx, hy - 5, (13 - 4 * ease((f - takes - 3) / 8)) * on * (1 + fl), f)
    return I, 0
# ---------------------------------------------------------------- 4. the wick thinks about it
def wick(f):
    I = new(); c = (64, 37); d = np.hypot(xx - c[0], (yy - c[1]) * 1.5); rr = (6, 14, 23, 32, 42, 53, 66, 80)
    s = 3.4 * ease((f - 22) / 8) if f < 34 else 3.4 * (1 - ease((f - 34) / 8)) + 1.1 if f < 50 else lerp(1.1, 15, ease((f - 52) / 24) ** 1.3); n = 0 if f < 54 else clamp((f - 54) / 22) * 8; low = 34 <= f < 54
    for i, r in enumerate(rr):                                                           # the rings of the glass, one after another
        e = np.abs(d - r) < 1.1; I[e & (TX < (.4 if i % 2 else .55))] = G; bnd = (d > (rr[i - 1] + 1 if i else 0)) & (d < r - 1); lv = clamp(n - i)
        if lv: I[bnd & (TX < lv * (.95 if i % 2 == 0 else .62))] = Y; I[e] = R if lv > .5 else G
        elif s > 2: I[bnd & (TX < .22 * s / 3.4 * (1 - i / 5.)) & (yy > 20)] = R
    br = poly([(54, 64), (57, 50), (71, 50), (74, 64)]); shape(I, br, Y); I[br & (xx > 66) & CHK] = B; I[br & (np.abs(yy - 56) < 1)] = R; I[45:50, 62:67] = G; I[43:46, 63:66] = B if s < .5 else R; I[rim((np.abs(xx - 64) < 2.6) & (yy > 44) & (yy < 50))] = B
    if f < 34:                                                                           # the match comes to it, and goes
        t = ease(f / 18) * (1 - ease((f - 26) / 8)); x, y = lerp(-14, 58, t), lerp(52, 41, t); line(I, x - 14, y + 6, x, y, Y, 2); flame(I, x, y, 7 + sin(f * 1.3), f); h = ell(x - 21, y + 10, 9, 6) | poly([(x - 24, y + 5), (x - 60, y + 14), (x - 60, y + 27), (x - 20, y + 15)]); shape(I, h, Y); I[h & (xx < x - 27)] = G; line(I, x - 20, y + 7, x - 14, y + 8, B)
    flame(I, 64, 44, s, f if not low else f * .5)
    if 40 <= f < 52: q = f - 40; [dot(I, 64 + 2.5 * sin(q * .5 + i * .8), 41 - i * 2 - q * .6, G) for i in range(min(7, q))]
    if f in (80, 81): return new(0), 1                                                  # white
    if f >= 77: I[TX < (f - 76) * .3] = Y
    return I, 0
# ---------------------------------------------------------------- 5. light
def blaze(f):
    I = new(); a0 = -.35 + f * .055; d = np.hypot(xx - LX, (yy - LY) * 1.5); an = np.arctan2((yy - LY) * 1.5, xx - LX); stars(I, f, 12, 46, 40)
    m = (np.cos((an - a0) * 2) > .72) | (np.cos(an * 8 + f * .02) > .55) & (d < 34); I[m & (TX > np.clip(d / 260., 0, .5))] = Y; T = I.copy(); room(I, f, True); sky = (yy > 3) & (yy < 45); I[sky & (I == B)] = T[sky & (I == B)]
    x = 62 - 24 * ease(f / 12); y = FLOOR + 4; sh = poly([(x - 6, y - 1), (x + 6, y - 1), (x - 34, y + 4), (x - 60, y + 4)]); I[sh & (yy > FLOOR)] = B
    stand(I); I[rim(ell(LX, LY, 15, 10.6)) | rim(rim(ell(LX, LY, 15, 10.6)))] = B; lens(I, LX, LY, 13, 1); I[rim(ell(LX, LY, 9, 6.5))] = R; I[rim(ell(LX, LY, 4.6, 3.3))] = R
    c = ease((f - 28) / 7)
    if f < 28: q = 1 - ease((f - 20) / 8); who(I, x, y, ((x + 14, lerp(y - 14, y - 27, q)), (lerp(x + 10, x + 13, q), lerp(y - 12, y - 33, q))), (f / 6. if f < 12 else 0), eye='-' if f < 21 else 'o', lean=-2 * q)
    else: j = 6 * abs(sin((f - 30) * .32)) * (f >= 30); who(I, x, y - j, ((x + 18 * c + 2, lerp(y - 14, y - 37, c) - j), (x - 17 * c + 3 * (1 - c), lerp(y - 12, y - 35, c) - j)), eye='u' if f < 34 else 'o')
    return shake(I, 1 if f < 5 else 0, f), 0
# ---------------------------------------------------------------- 6. Nan is up
def nan(f):
    I = new(); stars(I, f, 21, 40, 34); hz = 40; sw = f / 56.; bx = lerp(150, -60, clamp((f - 8) / 30)); I[hz] = G; waves(I, f, hz, 4, (G, Y), 14); I[50:] = G
    h = (yy > 38 - 12 * np.exp(-((xx - 106) / 20.) ** 2)) & (yy < 51) & (xx > 66); I[h] = G; I[h & (TX > .5)] = B; was = I.copy(); a = 2.9 - (f - 8) * .085
    beam(I, 106, 11, a, 170, .13); beam(I, 106, 11, a + pi, 170, .13); tower(I, 106, 28, 3.6, 15, True); keep = I.copy()
    w = (xx < 40) & (yy > 14) & (yy < 56); I[w] = Y; I[w & ((yy % 5 == 0) | ((xx + yy // 5 * 6) % 12 == 0))] = G; r = poly([(-2, 0), (30, 0), (47, 15), (-2, 15)]); shape(I, r, R); I[r & (yy % 4 == 0)] = B; dr = (xx > 8) & (xx < 32) & (yy > 21) & (yy < 56); I[rim(dr) | rim(rim(dr))] = R; I[dr] = Y; I[dr & (xx < 14)] = R; I[56:] = np.where(TX[56:] > .8, Y, G)
    x, y = 50, 59; wave = f > 30; k = 3 * sin(f * .5); T = ease((f - 14) / 8)                   # Nan: a bun, a red shawl, an apron
    for s in (-3.5, 3.5): shape(I, ell(x + s + 1, y - 1, 4, 1.8), Y)
    q = poly([(x - 6, y - 23), (x + 6, y - 23), (x + 11, y - 2), (x - 11, y - 2)]); shape(I, q, R); ap = poly([(x - 1, y - 16), (x + 8, y - 16), (x + 9, y - 3), (x, y - 3)]) & q; I[ap] = G; I[ap & (yy == int(y - 15))] = Y
    limb(I, (x - 1, y - 20), (x + 9, y - 14) if not wave else (lerp(x + 9, x + 20 + k, ease((f - 30) / 6)), lerp(y - 14, y - 35, ease((f - 30) / 6))), R, 5, 2)
    hx, hy = x + 1.5, y - 29; shape(I, ell(hx - 9, hy - 6, 5, 3.8), G); hd = ell(hx, hy, 11, 8.2); shape(I, hd, Y); hr = hd & (yy < hy - 3 - (xx - hx) * .4); I[hr] = G; I[rim(hr) & hd] = B; I[ell(hx + 11.5, hy + 1.2, 1.8, 1.2)] = Y
    ey = int(hy + 1 - T); I[ey - 1:ey + 2, int(hx + 6):int(hx + 8)] = B; line(I, hx + 6, hy + 5, hx + 9, hy + 5 - T, R); dot(I, hx + 3, hy + 4, R); dot(I, hx + 5, hy + 3, R)
    lum = np.clip(1.2 - np.abs(xx - bx - (yy - 30) * .5) / 30., .5, 1.); door = np.clip(1.25 - np.hypot(xx - 30, (yy - 40) * 1.2) / 70., .5, 1.); after = np.where((xx > 36) & (xx < 78) & (yy > 18), 1., .75) * ease((f - 12) / 8); dim(I, keep, np.maximum(np.maximum(lum, door), after)); g = (yy >= 50) & (I == G) & (xx > 40); I[g & (TX >= np.maximum(lum, .5))] = B
    return I, 0
# ---------------------------------------------------------------- 7. so has somebody else
def sea(f):
    I = new(); S.nightsky(I, 5); ball(I, 106, 11, 9); a = 2.6 + f * .062
    for q in (0, pi): beam(I, 40, 14, a + q, 150, .15)
    h = 14 * np.exp(-((xx - 38) / 30.) ** 2) + 6 * np.exp(-((xx - 70) / 14.) ** 2); g = (yy > 44 - h) & (yy < 45) & (h > .8); I[g] = G; I[g & (xx > 44) & CHK] = B; I[45] = np.where(np.abs(xx[45] - 45) < 48, Y, G); I[46:] = B; tower(I, 40, 33, 5, 18, True); waves(I, f, 45); glit(I, 106, 45, f, 2, Y, .3)
    I[34:38, 60:67] = R; I[33, 61:66] = R; I[36, 62] = Y; I[36, 64] = Y                   # the house, somebody up
    if 14 < f < 82: u = ease((f - 14) / 20) * (1 - ease((f - 60) / 20)); y = 47 - 14 * u; x0 = 104; q = (np.abs(xx - x0) < 1.5 + (yy - y) * .14) & (yy > y) & (yy < 47); [q.__ior__(poly([(x0, y + 3), (x0 + s * 5, y - 2), (x0 + s * 13, y - 3), (x0 + s * 9, y + 2), (x0 + s * 2, y + 5)]) & (yy < 47)) for s in (-1, 1)]; I[rim(q) & (yy < 47)] = B; I[q] = G; I[q & (yy < y + 1)] = Y; I[47, 94:115] = Y
    if 80 < f < 104: t = (f - 80) / 24; q = rim(ell(104, 48, 6 + t * 26, 1 + t * 5)); I[q & (yy > 45) & (TX > t * .8)] = Y
    f > 60 and cap(I, f, 62, 'CALLOW LIGHT IS LIT', y=53, speed=.5); return I, 0
def film(f, n):
    k = [k for k in CUT if CUT[k] <= f][-1]; return dict(climb=climb, room=inroom, match=match, wick=wick, blaze=blaze, nan=nan, sea=sea)[k](f - CUT[k])
FILMS = [('lamp', film, N)]
if __name__ == '__main__':
    from PIL import Image
    C = np.array([[0, 255, 0], [255, 255, 0], [59, 8, 255], [204, 0, 59]], np.uint8); fs = list(range(5, N, 21)); o = Image.new('RGB', (6 * 262, (len(fs) + 5) // 6 * 198))
    for i, f in enumerate(fs): o.paste(Image.fromarray(C[film(f, N)[0] & 3]).resize((256, 192), 0), (i % 6 * 262, i // 6 * 198))
    o.save('build/look_film_lamp.png')
