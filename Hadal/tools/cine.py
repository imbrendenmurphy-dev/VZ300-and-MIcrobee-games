"""The films between: the opening, the ending, the log (behind the table of scores), the title."""
import os
from scene import *
import film as F, coast as K
DEMOP = 270                                                                                # pictures of each piece of the game
CLIPS = [('title', 400), ('log', 400), ('open', 400), ('end', 520), ('harbour', 640), ('boat', 480), ('chart', 776), ('kit', 480)] + [('demo%d' % k, 2 * DEMOP) for k in (1, 2, 3)] + [('intro', 900), ('howto', 800), ('hum', 560), ('wardens', 648), ('spk', 552), ('tap', 552), ('duo', 552)]
CLIPS += [('gone%d' % m, 240) for m in range(1, 7)] + [('cont', 250), ('over', 110), ('all', 420)]             # story.py
# what is shown until somebody plays: film, what is written on it (1 the log), what the panel says (0 how to begin, 1 the keys)
SHOWS = [('intro', 0, 0), ('title', 0, 0), ('harbour', 0, 0), ('demo1', 0, 1), ('howto', 0, 1), ('log', 1, 0), ('hum', 0, 0), ('kit', 0, 1), ('demo2', 0, 1), ('title', 0, 0), ('boat', 0, 0), ('wardens', 0, 0), ('log', 1, 0), ('chart', 0, 0), ('demo3', 0, 1)]
from ours import SUB, SCREW
_text = text
def text(a, s, x, y, c=1, big=1, rim=2):
    """words that can be read over scenery: a rim two dots wide"""
    b = np.full_like(a, 255); _text(b, s, x, y, c, big, None); m = b != 255
    if rim is not None: a[grow(grow(m))] = rim
    a[m] = b[m]
def sub(a, x, y, flip=False, t=0):
    for j, r in enumerate(SUB):
        for i, c in enumerate(r[::-1] if flip else r):
            if c != '.' and 0 <= int(y) + j < H and 0 <= int(x) + i < W: a[int(y) + j, int(x) + i] = dict(o=2, s=1, g=0, r=3)[c]
    if not flip:                                                                           # its screw, turning
        q = SCREW[t // 2 % 4]
        for j, r in enumerate(q):
            for i, c in enumerate(r):
                if c != '.' and 0 <= int(y) + j + 1 < H and 0 <= int(x) + i - 4 < W: a[int(y) + j + 1, int(x) + i - 4] = dict(o=2, s=1, g=0, r=3)[c]
def swell(p, hz): return hz + 1.6 * np.sin((X[0] + p * .6) / 11) + .9 * np.sin((X[0] - p * .4) / 5.3)
def opening(i):
    """they lower it, and it goes"""
    if i < 196:
        T = K.light(); hz = 40; K.sky(T, i, hz, 108, 10, 8); K.headland(T, -30, 60, hz, 13, 4); K.lighthouse(T, i, 11, hz - 7, 11, 0, 0, 1); hx, hy = K.ship(T, i, hz); K.sea(T, i, hz, .8); sy = 25 + 14 * float(smooth(104, 180, i)); cab = (np.abs(X - hx) < .6) & (Y > hy) & (Y < sy); T[cab] = .6; a = K.dots(T); b = a.copy(); sub(a, hx - 12, sy, t=0); w = Y > hz + 1; a[w & (bayer(X, Y) < .5)] = b[w & (bayer(X, Y) < .5)]
        for k in range(26):                                                                # the water it throws up
            t = i - 168 - k % 7
            if 0 < t < 24: x, y = hx + ((k * 37) % 40 - 20) * (.3 + t * .05), hz + 2 - (1.3 + k % 5 * .32) * t + .075 * t * t; 0 <= x < W and 0 <= y < hz + 2 and a.__setitem__((int(y), int(x)), 1)
        i > 180 and K.plunge(a, i, (i - 180) * 1.5)
    else:
        T = K.light(); q = float(smooth(196, 300, i)); up = max(0, i - 262) * 1.3; sy = 14 + 12 * q + 1.5 * np.sin(i * .07); sx = 48 - 14 * q
        K.under(T, i, 1 - float(smooth(214, 340, i)), 3 - 34 * float(smooth(206, 290, i))); hl = np.hypot((X - 46) / 36, (Y - 2 + 42 * float(smooth(204, 290, i))) / 7) < 1; K.over(T, hl, .04); m, t = K.rock(up, 5, 40 * (1 - float(smooth(262, 312, i)))); e = np.hypot((X - sx - 30) / 1.5, Y - sy - 5); T[m] = (t * np.clip(2.4 * np.exp(-e / 24), 0, 1))[m]; K.cone(T, sx + 25, sy + 5, .9, .03 + .12 * q); a = K.dots(T); motes(a, i, int(40 * smooth(240, 320, i)), 0, 0)
        for j in range(24): t = (i - 190 - j * 3) % 60; y = sy + 4 - t * 1.1; x = sx + 11 + 9 * np.sin(j * 2.4) + 2 * np.sin(t * .3 + j); 0 <= y < H and a.__setitem__((int(y), int(x)), 1)
        sub(a, sx, sy, t=i); i < 206 and K.plunge(a, i, (i - 180) * 1.5)
        if i < 212: a[(bayer(X, Y) < (212 - i) / 8.) & (i >= 206)] = 1
    if 20 < i < 100: text(a, 'THE LIGHTS WENT OUT', None, 2, 1)
    if 52 < i < 100: text(a, 'IN EVERY HARBOUR', None, 49, 1)
    if 224 < i < 292: text(a, 'SOMETHING BELOW', None, 3, 1); text(a, 'TOOK THEM', None, 49, 1)
    if 306 < i < 384: text(a, 'SIX MILES DOWN', None, 3, 1); text(a, 'THERE IS A HUM', None, 49, 0)
    fade(a, 1 - smooth(0, 12, i), i); fade(a, smooth(388, 399, i), i); return a
def glow(a, x, y, t, r=1.):
    e = np.hypot((X - x) / 1.4, Y - y); v = np.clip(1 - e / (22 * r), 0, 1) ** 1.6 * (.75 + .1 * np.sin(t * .3)); k = a == 2; a[k] = ramp(np.clip(v, 0, 1), X, Y)[k]; a[e < 3.6 * r + .5 * np.sin(t * .4)] = 1
def ending(i):
    """up again, a mile at a time, with the light; then morning"""
    sx, T = 54, K.light(); sy = 24 + 2 * np.sin(i * .06)
    if i < 330:
        out = 44 * float(smooth(230, 318, i)) ** 1.5; K.deep(T, i, sx + 27, sy + 5, 24, -2. * i, out=out); up = float(smooth(190, 330, i)); m, _ = K.rock(-2. * i, 0, out); U = K.light(); K.under(U, i, up, 20 - 24 * (1 - up)); T = np.where(m, T, T + .9 * U); K.orb(T, sx + 27, sy + 5, 11, i); a = K.dots(T, 0, 0)
        if 90 < i < 210: F.leviathan(a, 150 - (i - 90) * 3.4, 44, i, .8)
        for j in range(26): x, y = (j * 47) % 128, (j * 29 + i * (1.6 + j % 3)) % 64 - 4; a[int(y) % H, x] = 0 if a[int(y) % H, x] == 2 else a[int(y) % H, x]
        sub(a, sx, sy, t=i); i > 314 and a.__setitem__(bayer(X, Y) < (i - 314) / 15., 1)
    else:                                                                                  # out of the water; one lamp after the other; the sun
        t = i - 330; dawn = float(smooth(408, 512, i)); hz = 36; sy = 36 - 10 * np.sin(np.pi * np.clip(t / 26., 0, 1)) + 1.2 * np.sin(i * .07); sx = 52; lit = float(smooth(400, 410, i)); an = (i - 424) * .06 - 1.4
        K.sky(T, i, hz, 84, 17, 6.5 * (dawn < .02), 1., 0) if dawn < .02 else K.sky(T, i, hz, 74, dawn=dawn); K.headland(T, 30, 150, hz, 8, 6, .2 + .2 * dawn); K.town(T, i, hz, float(smooth(20, 74, t)), -64, day=.45 * dawn); K.beam(T, i, 114, 9.6, an, lit * (1 - .6 * dawn), hz); K.rocks(T, i, 116, hz, 15, 5); K.lighthouse(T, i, 114, hz - 3, 19, lit, an, -1); K.orb(T, sx + 27, sy + 5, 9 - 3 * dawn, i); K.sea(T, i, hz, .9); a = K.dots(T); b = a.copy(); sub(a, sx, sy, t=i); w = Y > sy + 9; a[w & (bayer(X, Y) < .5)] = b[w & (bayer(X, Y) < .5)]
        for k in range(30):
            q = t - k % 6; x, y = sx + 12 + ((k * 37) % 46 - 23) * (.3 + q * .05), 44 - (1.4 + k % 5 * .32) * q + .075 * q * q
            if 0 < q < 30 and 0 <= x < W and 0 <= y < 44: a[int(y), int(x)] = 1
        if t < 8: a[bayer(X, Y) < 1 - t / 8.] = 1
    for at, l1, l2 in ((14, 'YOU CARRY IT UP', None), (110, 'IT IS NOT HEAVY', None), (216, 'IT WEIGHS SIX MILES', None), (340, 'ALONG THE COAST', 'THE LAMPS COME ON')):
        if at < i < at + 76: text(a, l1, None, 3, 1); l2 and text(a, l2, None, 49, 1)
    if i > 432: text(a, 'MORNING', None, 3, 1, 2)
    fade(a, 1 - smooth(0, 12, i), i); return a
def log(t):
    w = 2 * np.pi * t / 200; a = dark(); a[:] = ramp(np.clip(.1 - Y / 400 + F.rays(0, 0) + .12 * np.clip(np.sin((X + Y * .8) / 9 + w) + .6 * np.sin((X + Y * .8) / 4 - w) - .8, 0, 1), 0, 1), X, Y); motes(a, t, 40); r = 51 + wave(X[0] + t, (1.6, 3, 0), (1, 7, 1)); m = Y > r; rimmed(a, m, np.clip(.7 - (Y - r) * .1, .1, 1), t); a[2:50, 24:104] = np.where((X[2:50, 24:104] + Y[2:50, 24:104]) % 9 < -1, 0, 2); return a
# ---------------------------------------------------------------- the stories told while nobody plays
OUT = [190 + int(k * 168 / len(K.LAMPS)) for k in range(len(K.LAMPS))]
def eye(a, cx, cy, op, t, r=20):
    u, v = (X - cx) / (r * 1.45), (Y - cy) / (r * .62 * max(op, .04)); m = u * u + np.abs(v) ** 1.6 < 1; a[grow(grow(m)) & ~m] = 0; a[m] = ramp(np.clip(.62 - .42 * np.abs(v) - .25 * (fbm(X / 5, Y / 3) > .6), 0, 1), X, Y)[m]; x = X - cx - 2 * np.sin(t * .05); d = np.hypot(x / 1.4, Y - cy); an = np.arctan2(Y - cy, x / 1.4); a[m & (d < r * .46)] = 3; a[m & (d < r * .42) & (d > r * .15) & (np.sin(an * 14 + .3 * np.sin(d)) > .3)] = 1; a[m & (np.abs(d - r * .46) < .6)] = 2; a[m & (np.abs(x) < r * .09 + .7 * np.sin(t * .06) ** 2) & (d < r * .4)] = 2; a[m & (np.hypot((x - r * .2) / 1.4, Y - cy + r * .2) < r * .07)] = 1
def harbour(i):
    """every window goes out, and its light goes down into the sea; at last the great one"""
    import intro as I
    if i < 366:
        T = K.light(); hz, dx, an = 38, 5 - i * .026, i * .05 - 1.9; K.sky(T, i, hz, 9, 12, 5); K.beam(T, i, 119, 9.5, an, 1, hz); K.town(T, i, hz, dx=int(round(dx)) - 1, on=lambda k: i < OUT[k] - 6 or i < OUT[k] and int(i) % 2); K.rocks(T, i, 121, hz, 14, 4); K.lighthouse(T, i, 119, hz - 2, 21, 1, an, -1); L = []
        for k, (x, b) in enumerate(K.LAMPS):                                               # each light goes down into the sea
            t = i - OUT[k]
            if 0 <= t < 120: xx = x + dx + (64 - x) * min(1, t / 260) + 2.5 * np.sin(t * .13 + k); yy = hz - 2 - b + t * .3 + .0016 * t * t; yy < H and L.append((xx, yy, k + t))
        K.sea(T, i, hz)
        for x, y, q in L: T += .5 * np.exp(-np.hypot((X - x) / 1.5, Y - y) / 1.3)
        a = K.dots(T)
        for x, y, q in L: 0 <= x < W and a.__setitem__((int(y), int(x)), 1)
    elif i < 432:                                                                          # the great one
        t = i - 366; T = K.light(); k = 1. if t < 22 else (1. if int(t) % 5 < 3 else .25) * (1 - (t - 22) / 40.) if t < 44 else 0.; K.lens(T, i, t * .085 - .6 - .0009 * t * t, max(0., k)); a = K.dots(T); t > 58 and a.__setitem__(bayer(X, Y) < (t - 58) / 8., 2)
    else:
        t = i - 432; T = K.light(); op = float(smooth(530, 560, i) - smooth(618, 628, i)); far = float(smooth(506, 540, i)); R = 46 - 26 * float(smooth(0, 90, t)) + 20 * far; cy = 27 - 46 * (1 - float(smooth(0, 44, t))); m, r = K.rock(2.2 * t + .006 * t * t, 9); e = np.hypot((X - 64) / 1.5, Y - cy); g = np.exp(-np.abs(e - R * .5) / 20); T[m] = (r * np.clip(1.9 * g, 0, 1) * (1 - far))[m]; T += .30 * np.exp(-e / 17) * (1 - far); P = []
        for k in range(64): an = k * 2.39996 + t * (.05 + .0005 * (k % 9)); q = R * (.35 + .65 * ((k * 29) % 64) / 64); P.append((64 + np.cos(an) * q * 1.5, cy + 4 + np.sin(an) * q * .46 + ((k * 17) % 13 - 6) * (1 - far), np.sin(an), k))
        for x, y, z, k in P: k % 2 or T.__iadd__(.34 * np.exp(-np.hypot((X - x) / 1.5, Y - y) / 2.2) * (1 - .6 * op))
        a = K.dots(T)
        if op > .02: I.bigeye(a, i, op, 69, 29)
        for x, y, z, k in P:
            if 0 <= x < W - 1 and 0 <= y < H and not (op > .3 and z < 0): a[int(y), int(x):int(x) + 1 + (z > .2)] = 1; y >= 1 and a.__setitem__((int(y) - 1, int(x)), 0)
        t < 10 and a.__setitem__(bayer(X, Y) < 1 - t / 10., 2)
    if 24 < i < 116: text(a, 'EVERY HARBOUR HAD ITS LIGHTS', None, 49, 1)
    if 190 < i < 290: text(a, 'THEN CAME A NIGHT WITHOUT', None, 49, 1)
    if 440 < i < 516: text(a, 'THEY DID NOT BURN DOWN', None, 3, 1); text(a, 'THEY WENT DOWN', None, 49, 1)
    if 548 < i < 620: text(a, 'SOMETHING KEEPS THEM', None, 49, 1)
    fade(a, 1 - smooth(0, 12, i), i); fade(a, smooth(628, 639, i), i); return a
def boat3(a, cx, cy, t, spin, lamp=1.):
    """our boat, near enough to touch"""
    x, y = X - cx, (Y - cy) * 1.5; m = np.zeros((H, W), bool)
    for k in range(3):                                                                     # the screw
        h = np.cos(spin + k * 2 * np.pi / 3); q = (np.abs(x + 45 - 1.5 * h) < 2.1) & (y * h > 0) & (np.abs(y) < abs(h) * 19) & (np.abs(y) > 1); rimmed(a, q, np.full((H, W), .55 + .4 * (h > 0)), 0, 0); m |= q
    sh = (x < -30) & (x > -46) & (np.abs(y) < 2.6); rimmed(a, sh, np.clip(.8 - np.abs(y) * .2, .1, 1), 0, 0)
    fin = (x > -43) & (x < -25) & (np.abs(y) < 8 + (-25 - x) * .75) & (np.abs(y) > 3); rimmed(a, fin, np.where(y < 0, .8, .35), 0, 0)
    tw = (np.abs(x - 2) < 11 + (y + 18) * .15) & (y < -10) & (y > -30); rimmed(a, tw, np.clip(.75 - (x - 2) * .03, .1, 1), 0, 0); pe = (np.abs(x - 6) < 1.2) & (y < -28) & (y > -40) | (x > 5) & (x < 11) & (np.abs(y + 39) < 2); rimmed(a, pe, np.full((H, W), .95), 0, 0); wi = (np.abs(x - 6) < 4) & (np.abs(y + 21) < 3.4); a[wi] = 2; a[wi & (x - y * .5 < 15) & (x - y * .5 > 13)] = 1
    r = np.where(x < 0, 17.5 * np.sqrt(np.clip(1 - (x / 38) ** 2, 0, 1)), 17.5 * np.sqrt(np.clip(1 - (x / 41) ** 2, 0, 1))); h = np.abs(y) < r; v = y / np.maximum(r, 1); tn = .62 - .5 * v + .16 * (np.abs(v + .5) < .14) - .3 * (np.abs((x + 60) % 15 - 7) < .5) - .14 * (np.abs(y - 9) < .8); rimmed(a, h, np.clip(tn, .06, 1), 0, 0)
    for k in range(-2, 3):
        if k == 2: continue
        d = np.hypot(x - k * 13 - 4, y - 1); a[d < 5.2] = 1; a[d < 3.7] = 2; g = (d < 3.2) & (x - y > k * 13 + 3); a[g] = 0
    d = np.hypot(x - 35, (y - 3)); a[d < 6] = 0; a[d < 4.6] = 1 if lamp > .5 else 2
    if lamp > .5: bm = (x > 40) & (np.abs(y - 3 - (x - 40) * .04) < 4 + (x - 40) * .3) & (bayer(X, Y) < .62 - (x - 40) * .006) & (a == 2); a[bm] = 1
def leaves(i):
    """out past the light that burns no more"""
    t = i - 380; T = K.light(); hz = 37; x = -24 + t * 1.05; y = 31.5 + 1.1 * np.sin(i * .09); K.sky(T, i, hz, 22, 10, 7.5); K.headland(T, 40, 170, hz, 11, 8); K.rocks(T, i, 108, hz, 26, 7); K.lighthouse(T, i, 104, hz - 4, 24, 0, 0, -1); K.cone(T, x + 25, y + 5, 1., -.03, .16, 90); K.sea(T, i, hz); w = (Y > y + 8.5 + .05 * (x - X)) & (Y < y + 11 + .11 * (x - X)) & (X < x + 4) & (np.sin(X * .9 + i * .7 + Y * 2) > -.1); T[w] = 1; a = K.dots(T); b = a.copy(); sub(a, x, y, t=i); w = Y > y + 9; a[w & (bayer(X, Y) < .6)] = b[w & (bayer(X, Y) < .6)]; return a
def boat(i):
    if i >= 380:
        a = leaves(i); i < 440 and text(a, 'ROOM FOR ONE', None, 2, 1); fade(a, 1 - smooth(380, 388, i), i); fade(a, smooth(468, 479, i), i); return a
    a = dark(); go = 190 * float(smooth(345, 384, i)) ** 1.6; wet = 14 * float(smooth(250, 330, i)); fl = 54 - 26 * float(smooth(250, 330, i))
    for x in range(-4, 140, 22): m = (np.abs(X - x) < 1.4) & (Y > 4); lay(a, m, .2, 0, 0)                  # the shed
    m = (np.abs(Y - 3 - np.abs((X % 44) - 22) * .16) < 1.2); lay(a, m, .3, 0, 0)
    for x in (30, 98): m = (np.abs(X - x) < .7) & (Y < 9); a[m] = 0; e = np.hypot((X - x) / 1.5, Y - 10); a[(e < 5) & (bayer(X, Y) < .3 - e * .03)] = 0; a[e < 1.6] = 1
    bob = 1.6 * np.sin(i * .07) * float(smooth(300, 330, i)); lamp = 1. if i > 214 or 196 < i < 206 or 184 < i < 188 else 0.
    if i < 330:                                                                            # what it stands on
        for x in (40, 84): m = (np.abs(X - x) < 6 - (Y - 44) * .2) & (Y > 38) & (Y < 54); rimmed(a, m, np.where((X + Y) % 6 < 2, .7, .3), 0, 0)
    boat3(a, 62 + go, 29 + bob, i, (i * .05 if i < 120 else 6 + (i - 120) * .02 if i < 290 else 9.4 + (i - 290) * .02 + ((i - 290) / 20.) ** 2), lamp)
    if 20 < i < 170 and i % 40 < 22:                                                       # sparks
        r = np.random.default_rng(i // 40); sx, sy = r.integers(34, 92), r.integers(22, 38)
        for k in range(14): t = (i * 1.7 + k * 3.1) % 17; an = k * 2.4; x, y = sx + np.cos(an) * t * .9, sy + np.sin(an) * t * .4 + t * t * .06; a[int(np.clip(y, 0, 55)), int(np.clip(x, 0, 127))] = 1
        a[np.hypot((X - sx) / 1.4, Y - sy) < 1.8 + i % 3 * .5] = 1
    w = Y > fl + swell(i, 0) * .6; lay(a, w & (a == 2) | w & (Y > fl + 3 + swell(i, 0) * .6), np.clip(.3 - (Y - fl) * .012 + .14 * np.sin((X + i) / 6 + Y), .02, 1), i, 0) if i > 250 else None
    if i <= 330: g = Y > 53.5; a[g] = 0
    if i > 250: a[np.abs(Y - fl - swell(i, 0) * .6) < .8] = 1
    if 24 < i < 112: text(a, 'ONE LAMP WAS LEFT', None, 2, 1)
    if 130 < i < 226: text(a, 'SO THEY BUILT IT A BOAT', None, 2, 1)
    if 330 < i < 440: text(a, 'ROOM FOR ONE', None, 2, 1)
    fade(a, 1 - smooth(0, 12, i), i); fade(a, smooth(468, 479, i), i); return a
import mile1, mile2, mile3, mile4, mile5, mile6
VIEWS = [(mile1, 'a', 150), (mile2, 'a', 90), (mile3, 'a', 70), (mile4, 'a', 60), (mile5, 'a', 40), (mile6, 'a', 60)]; NAMES = ['THE DROWNED QUARTER', 'THE IRON GRAVE', 'THE CHIMNEYS', 'THE GLASS FOREST', 'THE WORKS', 'HADAL']; NUM = 'ONE TWO THREE FOUR FIVE SIX'.split(); GAP = 100
def chart(i):
    """straight down, past all of it"""
    k = min(5, i // 125); t = i - 125 * k; y0 = GAP * (k + (float(smooth(84, 125, t)) if k < 5 else 0)); a = dark(); bg = np.clip(.12 - y0 / 3600 - Y / 900, 0, 1); a[:] = ramp(bg, X, Y + int(y0))
    for m in {k, min(5, k + 1)}:
        o = int(m * GAP - y0)
        if -H < o < H:
            M, c, s = VIEWS[m]; import scene as Z
            Z.CAP = []; b, z, css, *_ = M.one(c, s + i // 4 % 60); Z.CAP = None; b = b.astype(np.uint8); b = np.array([1, 0, 2, 0], np.uint8)[b] if css else np.where(b == 3, 0, b); yy = Y - o; inside_ = (yy >= 0) & (yy < H); edge = np.minimum(yy, H - 1 - yy) / 9. + .0; show = inside_ & (edge + .02 > bayer(X, Y)); src = np.clip(yy, 0, H - 1).astype(int); pic = b[src, X.astype(int)]; a[show] = pic[show]
    for j in range(20): x, y = (j * 47) % 128, (j * 29 - i * .5 - y0 * 1.) % 60 - 2; yy = int(y) % H; a[yy, x] = 0 if a[yy, x] == 2 else a[yy, x]
    sx = 54 + 9 * np.sin(i * .02); glow(a, sx + 26, 31, i, .6); sub(a, sx, 25 + 1.5 * np.sin(i * .08), t=i)
    if 6 < t < 82: text(a, 'MILE ' + NUM[k], None, 5, 1); text(a, NAMES[k], None, 46, 1)
    fade(a, 1 - smooth(0, 12, i), i); fade(a, smooth(762, 775, i), i); return a
KITY = [10, 15, 1.2]                                                                       # where the pods begin, how far apart, how much they bob (wide.py has less room)
def kit(i):
    """what floats down, and what not to touch"""
    import ours, foes
    a = dark(); a[:] = ramp(np.clip(.05 + .1 * np.clip(np.sin((X + Y * .8) / 9 + i * .03) - .5, 0, 1) - Y / 900, 0, 1), X, Y); motes(a, i, 26)
    T = K.light(); K.under(T, i, .55, -9); m, r = K.rock(i * .25, 2, 11); T[m] = r[m] * .6; T[np.clip(Y, 9, 99) == 9] *= .5; a = np.where((a == 2) & (bayer(X + 1, Y + 2) < .8), K.dots(T * .8), a).astype(np.uint8)
    def draw(rows, x, y):
        for j, r in enumerate(rows):
            for k, c in enumerate(r):
                if c != '.' and 0 <= x + k < W and 0 <= y + j < H: a[y + j, x + k] = dict(o=2, s=1, g=0, r=3)[c]
    if i < 240:
        text(a, 'TAKE WHAT FLOATS DOWN', None, 2, 1)
        for k, (ch, w) in enumerate(zip(ours.PODS, ('GUN', 'HULL', 'SONAR', 'HELPER', 'BUBBLE', 'RAPID'))):
            if i > 20 + k * 14: x, y = (20, 70)[k // 3], KITY[0] + KITY[1] * (k % 3); draw(ours.pod(ch), x, y + int(round(KITY[2] * np.sin(i * .09 + k)))); text(a, w, x + 16, y + 3, 1)
    else:
        t = i - 240; text(a, 'THESE ARE NOT FRIENDS', None, 2, 1)
        L = [(q, 1) for m in range(6) for q in foes.QUICK[m][:2]] + [(q, 2) for m in range(6) for q in foes.SLOW[m][:2]]; seen = []; L = [q for q in L if q[0] not in seen and not seen.append(q[0])]
        for k, (q, kind) in enumerate(L):
            g = q(t + k * 5, 0) if kind == 1 else q(t + k * 5, 0, (t + k * 17) % 60 > 50); x = 132 + (k // 3) * 27 - int(t * 1.5) + (k % 3) * 5; y = 10 + (k % 3) * 15 + int(round(2.5 * np.sin(t * .08 + k)))
            for j in range(g.shape[0]):
                for z in range(g.shape[1]):
                    if g[j, z] != 255 and 0 <= x + z < W and 0 <= y + j < H: a[y + j, x + z] = g[j, z]
    fade(a, 1 - smooth(0, 10, i), i); fade(a, smooth(228, 239, i) if i < 240 else 1 - smooth(240, 250, i), i); fade(a, smooth(468, 479, i), i); return a
# pieces of the game as it was played: tests/record.py films the emulator; the film, what was heard and where it was from are in tools/demo.npz
DEMO = np.load(__file__.replace('cine.py', 'demo.npz')) if os.path.exists(__file__.replace('cine.py', 'demo.npz')) else None
def demo(n, i):
    if DEMO is None: a = F.title(i % 200)[0]; return a, 0
    a = DEMO['img%d' % n][i].copy(); k, j = divmod(i, DEMOP); L = 'MILE ' + NUM[2 * (n - 1) + k]; css = int(DEMO['css%d' % n][i])
    fade(a, 1 - smooth(0, 9, j), i); fade(a, smooth(DEMOP - 10, DEMOP - 1, j), i); return a, css
def one(c, i):
    if c[:4] == 'demo': a, k = demo(int(c[4:]), i); return a.astype(np.uint8), nosol(), k, NONE
    if c in ('intro', 'howto', 'hum', 'wardens'): import intro; a, k = intro.one(c, i); return a, nosol(), k, NONE
    if c[:4] == 'gone' or c in ('cont', 'over', 'all'): import story; a, k = story.one(c, i); return a.astype(np.uint8), nosol(), k, NONE
    if c in ('spk', 'tap', 'duo'): import outs; return outs.out(('spk', 'tap', 'duo').index(c), int(i)), nosol(), 0, NONE
    a = F.title(i % 200)[0] if c == 'title' else dict(log=lambda j: log(j % 200), open=opening, end=ending, harbour=harbour, boat=boat, chart=chart, kit=kit)[c](i); return a.astype(np.uint8), nosol(), 0, NONE
if __name__ == '__main__':
    fr = [one(c, i)[0] for c, L in (('harbour', (60, 150, 240, 330, 400, 450, 480, 560, 600)), ('boat', (60, 150, 210, 300, 345, 400, 430)), ('chart', (40, 110, 160, 290, 420, 540, 700, 230)), ('kit', (60, 180, 300, 360, 400, 450))) for i in L]; png(fr, [0] * len(fr), 'build/cine.png', 5, 2)
