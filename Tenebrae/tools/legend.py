"""The opening, but for the guardians' cuts, and how it began: drawn anew for 1.8 with solid things and light on them (tools/ray.py), like the endings.  Every scene is as long as it was in 1.7, and what is heard falls on the same pictures.
py tools/legend.py [intro | story][:scene] -> build/end_look.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from endings import *
def sun_(a, h=.45): return (math.sin(a), h, -math.cos(a))
# ---------------------------------------------------------------- things
def bell3(v, c, a, k=1., clap=0., web=0):
    """a real bell, hung at c, swung by a"""
    c = np.asarray(c, float); M = rot(0, 0, a); P_ = [(0, .30), (.10, .56), (.42, .68), (.95, .76), (1.45, .92), (1.80, 1.20), (1.98, 1.30)]
    for i, ((y0, r0), (y1, r1)) in enumerate(zip(P_, P_[1:])):
        def skin(q, P, i=i): low_ = q[:, 4] < -.7; b = i in (1, 4); return np.where(low_, .05, .95 if not b else .9), np.where(low_ | (not b), 0., 1.), np.where(low_, 0, .5 * b * 0 + .06)
        v.cone(c + M @ V(0, -y1, 0) * k, r1 * k, r0 * k, (y1 - y0) * k, M, skin)
    v.box(c + M @ V(0, .12, 0) * k, (.34 * k, .16 * k, .16 * k), M, .7); v.cone(c + M @ V(0, 0, 0) * k, .1 * k, .1 * k, .3 * k, M, .6); m = rot(0, 0, a * .35 + clap); v.cone(c + m @ V(0, -2.2, 0) * k, .06 * k, .05 * k, 1.6 * k, m, .7); v.ball(c + m @ V(0, -2.28, 0) * k, .25 * k, None, .95)
def loft(v, w=3.4, h=5.2):
    """the open top of the tower: four posts, a floor of beams above, the sky between"""
    for x in (-w, w):
        for z in (-w, w): v.box((x, 0, z), (.42, h, .42), None, lambda q, P: (np.where(np.mod(P[:, 1], .9) < .1, .3, .8), np.zeros(len(q)), np.zeros(len(q)))); v.box((x, h - .3, z), (.62, .16, .62), None, .9)
    for s in (-w, w): v.box((0, h + .1, s), (w + .4, .32, .42), None, .8); v.box((s, h + .1, 0), (.42, .32, w + .4), None, .8)
    v.box((0, h - .25, 0), (w, .2, .2), None, .85)
    for i in range(5): v.box((0, h + .55, (i - 2) * 1.6), (w + .4, .1, .3), None, .45)
def rings(p, x, y, e, c=LT):
    if 0 <= e < 20: d = np.hypot(X5 + .5 - x, (Y5 + .5 - y) * 1.5); a = p.v[:ROWS]; a[(np.abs(d - 26 - e * 4.6) < 1.5 - e * .04) & (a != HOT)] = c; a[(np.abs(d - 20 - e * 4.6) < .8) & (a == DK) & (e < 10)] = MD
def storm(v, L, h, t, hit, moon, size=.12, hot=0, glow=.35): q, g = K3.heaven(v, t, moon, size=size, glow=glow, hot=hot); a = K3.dress(v, L + q, v.h + g); return a
def skyflash(a, v): b = v.mask() < .5; m = b & (a == DK); a[m] = np.where((X5 + Y5) % 2 < 1, LT, DK)[m]
def coffin(v, c, lid=(0., 0., 0.), M=None, op=True):
    """lid: slid aside, dropped, tipped"""
    c = np.asarray(c, float); S_ = lambda q, P: (np.where((np.abs(q[:, 0]) < 1.7) & (np.abs(q[:, 1]) < .30) & (np.abs(q[:, 5]) > .5), np.where((np.abs(q[:, 0]) < 1.55) & (np.abs(q[:, 1]) < .22), .25, 1.35), .95), np.zeros(len(q)), np.zeros(len(q)))
    for s in (-1, 1): v.box(c + V(0, .45, s * .82), (2.05, .45, .10), None, S_); v.box(c + V(s * 2.0, .45, 0), (.10, .45, .82), None, .8)
    v.box(c + V(0, .10, 0), (2., .10, .8), None, lambda q, P: (np.full(len(q), .5), np.ones(len(q)), np.zeros(len(q)))); v.box(c + V(0, -.10, 0), (2.3, .12, 1.05), None, .85)
    L_ = lambda q, P: (np.where((np.abs(q[:, 4]) > .5) & ((np.abs(q[:, 2]) < .10) & (np.abs(q[:, 0]) < 1.6) | (np.abs(q[:, 0] - .8) < .12) & (np.abs(q[:, 2]) < .55)), 1.7, .85), np.zeros(len(q)), np.zeros(len(q))); v.box(c + V(0, 1.02 - lid[1], -lid[0]), (2.2, .10, 1.0), rot(lid[2]) if lid[2] else None, L_)
def crypt(v, z=5.):
    v.plane((0, 1, 0), -.22, lambda q, P: (np.where((np.mod(P[:, 0] + np.floor(P[:, 2] / 1.6) * 1.1, 2.2) < .10) | (np.mod(P[:, 2], 1.6) < .12), .05, .34), np.zeros(len(P)), np.zeros(len(P)))); v.plane((0, 0, -1), -z, lambda q, P: (_niche(P), np.zeros(len(P)), np.zeros(len(P))))
    for x in (-5.4, 5.4): v.cone((x, -.2, z - .8), .55, .5, 6, None, N3._shaft); v.box((x, 0, z - .8), (.8, .3, .7), None, .8)
def _niche(P): x = np.mod(P[:, 0] + 1.8, 3.6) - 1.8; y = P[:, 1]; n = (np.abs(x) < 1.15) & (y > .5) & (y < 3.4 - .5 * x * x); e = (np.abs(np.abs(x) - 1.25) < .12) & (y > .5) & (y < 2.9) | (np.abs(y - 3.6 + .5 * x * x) < .12) & (np.abs(x) < 1.3); return np.where(e, 1.1, np.where(n, .06, np.where((np.mod(y, .8) < .08), .08, .26)))
def great_eye(k, b, pu, dx=0., cold=True, moonlit=1.):
    """an eye that fills everything; b: how open; pu: how wide the pupil"""
    x = U / k; y = -(T_ + 1) / k; xx = np.clip(x / 52, -1, 1); up = 23 * b * (1 - np.abs(xx + .12 * (1 - xx * xx)) ** 2.3) - 2 * (1 - b); dn = -16.5 * (.55 + .45 * b) * (1 - np.abs(xx - .15 * (1 - xx * xx)) ** 2.); dn = np.where(up < dn + 1, up, dn) if b < .3 else dn; o = (y < up) & (y > dn) & (abs(x) < 52)
    L = .60 + .16 * np.cos(x * .035 + .5) - .0095 * np.abs(y - 6); cr = np.abs(y - (up + 6.5 + 2 * (1 - b))) < 1.5; L = np.where(cr & (abs(x) < 47), .08, L); br = (np.abs(y - (33 - .008 * (x + 8) ** 2)) < 4.2 - .03 * np.abs(x - 6)) & (abs(x) < 50); L = np.where(br, np.where(np.sin(x * 1.1 + y * 1.4) > .1, .02, .5), L) * moonlit; h = np.where(br, 1., 0. if cold else 1.); a = quant(L, h); r = np.hypot(x - 1 - dx, y - 1.5); th = np.arctan2(y - 1.5, x - 1 - dx)
    a[o] = np.where((np.abs(xx) > .72) & (BAY > .5), HOT, LT)[o]; i = o & (r < 19); q = .50 + .32 * np.cos(th * 17 + np.sin(r * .5) * 1.2) * (r > pu) + .30 * ((r - 10) / 9) * (y < 2); q = np.where(r > 17, 0, q); a[i] = quant(q, np.zeros(q.shape))[i]; a[o & (r < pu)] = DK; a[o & (np.hypot(x + 7, y - 8) < 3.4)] = LT; a[o & (np.hypot(x - 7 - dx, y + 6) < 1.5)] = LT
    ln = (np.abs(y - up) < 1.6 + .9 * (1 - xx * xx)) & (abs(x) < 53); a[ln] = DK; a[(np.abs(y - dn) < .8) & (abs(x) < 50)] = DK
    for j in range(15): c = -46 + j * 6.6; q = c / 52; y0 = 23 * b * (1 - abs(q + .12 * (1 - q * q)) ** 2.3) - 2 * (1 - b); l = 8 - abs(c) * .05; s = 1 if b > .25 else -1; z = np.clip((y - y0) * s / l, 0, 1); a[(np.abs(x - c - (c * .13) * z ** 1.5) < 1.15 - .6 * z) & ((y - y0) * s > 0) & ((y - y0) * s < l)] = DK
    return a
def dimmed(a, k, seed=0):
    """k of it is dark"""
    a[np.roll(BAY, seed, 1) < k] = DK; return a
# ================================================================ THE OPENING
MOON0 = unit(V(.02, .46, 1)); FROM = V(0, 3., -66.)
def moonrise(t):
    """150: a moon as big as a house, and who lives in front of it; then down to the sea, and what stands there"""
    p = Pic(); d = ease(62, 142, t); e = FROM + V(0, 0, 0); pitch = .46 * (1 - d) + .075 * d; v = View(e, e + V(.02, pitch, 1), 1.25); K3.castle(v, .8); K3.sea(v, t, moon=MOON0); L = v.light(.05, [((-.7, .5, -.3), .8)]); a = storm(v, L, 0, t, 0, MOON0, .36, glow=.30); lay(p, a); q = p.v; mx, my, _ = v.dot(e + MOON0 * 50); near = lambda x, y: math.hypot(x - mx, (y - my) * 1.5) < 30
    for i, (a_, b, c, w) in enumerate(((10, -9, 1.0, 26), (74, 5, .55, 32), (120, 14, .8, 24), (160, -15, .7, 20), (40, 19, .45, 30), (190, 9, .9, 28))):      # clouds, dark before it, edged with its light
        x = (a_ - t * c + 400) % 230 - 50; y = my + b; m = (ell(x, y, w, 2.6) | ell(x + 11, y - 2.2, w * .5, 2.8) | ell(x - 12, y - 1.2, w * .45, 2.2) | ell(x + 2, y - 3, w * .3, 2.6))[:ROWS] & (Y5 < v.dot(e + V(0, 0, 90))[1] - 1); o = np.hypot(X5 - mx, (Y5 - my) * 1.5) < 31; q[:ROWS][m] = np.where(BAY > .62, MD, DK)[m]; q[:ROWS][m & ~np.roll(m, 1, 0)] = LT; q[:ROWS][m & ~np.roll(m, 1, 0) & ~o] = MD
    for i in range(9):                                                                      # nearer and nearer
        s = t - 12 - i * 7; k = .34 + s * .0085 * (1 + i % 3 * .5); x = -14 + s * (1.0 + .32 * (i % 4)); y = my + 13 - i % 4 * 6 - s * .10 + 5 * math.sin(s * .07 + i); w = (0, .6, .9, .4, -.3, -.6)[(t + i * 2) // 2 % 6]
        if s > 0 and -20 < x < 148: on = near(x, y); wing(q, x, y, k * 1.15 + .06, w, DK, HOT) if on else (wing(q, x, y, k * 1.15 + .16, w, HOT, LT))
    t < 14 and dissolve(q, 1 - t / 14.); return p
def over_the_sea(t):
    """144: low over the water, round it, and up to the window of the bell"""
    p = Pic(); u = t / 143.; s = u ** 1.25; r = 66 * (1 - s) ** 1.7 + 5.2 * min(1, s * 1.6); a = .62 * math.sin(math.pi * min(1, u * 1.02)) ** 1.3 * min(1, u * 2.5); y = 3. - 2.2 * ease(0, .35, u) + 7.6 * ease(.55, 1., u); e = V(-.4 * u + r * math.sin(a), y, -r * math.cos(a)); to = V(-.4 * u, 6.2 + 2.2 * ease(.5, 1., u), 0); roll = -.22 * math.sin(math.pi * u * 2) * (1 - u) ** .5; v = View(e, to, 1.12, roll); hit = t in (36, 37, 38, 41, 42, 102, 103, 104, 107, 108); K3.castle(v, .9); K3.sea(v, t, moon=MOON0)
    L = v.light(.05 + .10 * hit, [((-.8, .45, -.35), 1.2)] + [(tuple(e / 10 + V(0, 1, 0)), 1.2)] * hit); im = storm(v, L, 0, t, hit, MOON0, .24, glow=.30); hit and skyflash(im, v); lay(p, im); hit and bolt_(p.v, 100 if t < 60 else 24, t // 60 + 2); p.shake = int(hit)
    if t > 6:                                                                               # spray, when it is low
        for i, (b, c) in enumerate(rnd(60, 77).reshape(-1, 2)): k = (t * 1.3 + i * 5) % 24; z = y < 1.8 and k < 12; z and dots(p.v, 64 + (b - .5) * (60 + k * 16), 46 + c * 6 + k * .6 - 4 * math.sin(k * .26), LT, 1 + int(k > 7))
    if t > 134: dissolve(p.v, (t - 134) / 10.)
    return p
def bell_rings(t):
    """146: nobody has hold of the rope.  From underneath"""
    p = Pic(); w = max(0, t - 14); a = .78 * sm(w / 24) * math.sin(w * PI2 / 72 + .2); o = .10 * math.sin(t * .02); v = View((1.7 * math.sin(.35 + o * 4 + t * .006), .1 + .004 * t, -4.6 + .010 * t), (0, 2.75, 0), 1.0, .05 * math.sin(t * .04)); loft(v); bell3(v, (0, 4.75, 0), a, 1.32, clap=-.42 * math.cos(w * PI2 / 72 + .2) * sm(w / 24)); m = unit(V(-.42, .42, 1)); L = v.light(.10, [((-.75, .25, -.65), .95), ((.3, -.9, -.4), .22)], rim=.25); im = storm(v, L, 0, t, 0, m, .26); lay(p, im); x, y, _ = v.dot((0, 3.6, 0)); f = max(0, t - 36)
    for q in (36, 72, 108):
        if q <= t < q + 6: p.shake = 1
        rings(p, x, y, t - q)
    for i, (b, c, d) in enumerate(rnd(3 * 22, 91).reshape(-1, 3)):                           # those who slept in it leave
        s = t - 36 - i * .9 - 36 * (i % 3 == 2)
        if 0 < s < 46: k = .3 + s * .034; h = 6.3 * b; wing(p.v, 64 + math.cos(h) * s * 2.3, 12 + math.sin(h) * s * 1.2 + s * .25, k, (0, .6, .9, .4, -.3, -.6)[(t + i) // 2 % 6], HOT if i % 2 else MD, LT)
    t < 6 and dissolve(p.v, 1 - (t + .5) / 6); return p
def shaft(t):
    """144: and the sound goes down, and we after it"""
    p = Pic(); u = t / 143.; y0 = -.0 - 100 * (.25 * u + .75 * u * u * (1.55 - .55 * u)) ; bot = -112.; R = 4.2; an = t * .022; e = V(.7 * math.cos(an), y0, .7 * math.sin(an)); v = View(e, e + V(.10 * math.sin(t * .05), -1, .02 + .10 * math.cos(t * .05)), .82, an * .8); d, o = v.d, v.o
    A = d[:, 0] ** 2 + d[:, 2] ** 2; B = o[0] * d[:, 0] + o[2] * d[:, 2]; C = o[0] ** 2 + o[2] ** 2 - R * R; tt = (-B + np.sqrt(np.maximum(0, B * B - A * C))) / np.maximum(A, 1e-9); P = o + d * tt[:, None]; i = np.nonzero(P[:, 1] > bot)[0]; P = P[i]; n = np.stack([-P[:, 0], np.zeros(len(i)), -P[:, 2]], 1) / R; th = np.arctan2(P[:, 2], P[:, 0]); yy = P[:, 1]
    row = np.floor(yy / 1.5); br = (np.mod(yy, 1.5) < .16) | (np.abs(np.mod(th * 14 / PI2 + row * .5, 1)) < .05); win = (np.mod(yy, 14) > 9.6) & (np.mod(yy, 14) < 12.4) & (np.abs(np.mod(th * 4 / PI2, 1) - .5) < .09); led = np.mod(yy, 7.) < .55; al = np.where(win, .1, np.where(led, 1.5, np.where(br, .62, .10))); sound_ = np.zeros(len(i))
    for q in (-4, 32, 68, 104): s = t - q; s > 0 and sound_.__iadd__(np.exp(-((yy - (-s * 2.6 - .022 * s * s)) / 1.1) ** 2))                                   # the bell, on its way
    v.put(i, tt[i], n, lambda q, W_: (al, np.zeros(len(al)), np.where(win, .95, 0) + .95 * np.minimum(1, sound_)), np.concatenate([P, n], 1))
    v.plane((0, 1, 0), bot, lambda q, P: (np.where((np.mod(P[:, 0], 1.6) < .12) | (np.mod(P[:, 2], 1.6) < .12), .3, .8), np.zeros(len(P)), np.zeros(len(P))))
    k0 = int(-y0 / .62); lamps = []
    for k in range(max(0, k0 - 1), min(k0 + 58, int(-bot / .62))):                          # stairs, round and round
        b = k * .36; y = -k * .62 - .5; v.box((3.45 * math.cos(b), y, 3.45 * math.sin(b)), (.95, .10, .56), rot(0, -b), lambda q, P: (np.where(np.abs(q[:, 2]) > .44, .1, 1.25), np.zeros(len(q)), np.full(len(q), .10)))
        if k % 13 == 4: c = V(3.7 * math.cos(b + .5), y + 2.0, 3.7 * math.sin(b + .5)); y < y0 - 1.2 and I3.fire(v, c, .55, t + k); lamps.append((c * V(.8, 1, .8), 1.3, 3.6))
    coffin(v, (0, bot + .2, 0)); lamps.append((V(2.6, bot + 2.4, -1.4), 1.2, 4.)); bot + 2 < y0 - 1 and I3.fire(v, V(2.6, bot + 1.9, -1.4), .5, t); L = v.light(.05, [], sorted(lamps, key=lambda q: abs(q[0][1] - y0))[:7], fog=.018); lay(p, K3.dress(v, L, v.h))
    for i, (a, b) in enumerate(rnd(40, 55).reshape(-1, 2)): s = (t * (1.1 + b) + i * 9) % 40; r = 4 + s * s * .06; dots(p.v, 64 + math.cos(a * 6.3) * r, 27 + math.sin(a * 6.3) * r / 1.5, LT, 1 + int(s > 26))      # dust, past us
    t < 5 and dissolve(p.v, 1 - (t + .5) / 5); return p
def lid(t):
    """60: it moves; there are fingers"""
    p = Pic(); k = ease(20, 47, t); fall = max(0, t - 45); drop = min(.95, .012 * fall ** 2); v = View((-1.5 + .4 * t / 60, 2.7 + .2 * t / 60, -4.7 + .7 * t / 60), (.35, .55, 0), 1.15); crypt(v); coffin(v, (0, 0, 0), (1.15 * k + .55 * min(1, fall / 8.), drop, .95 * min(1, fall / 8.))); N3.candle3(v, (2.95, -.2, -1.5), 1., t, 1.0); fl = 1 + .1 * math.sin(t * 1.1); L = v.light(.05, [((-.4, .9, -.5), .22)], [(V(1.9, 2.5, -2.6), 1.9 * fl, 3.1)]); lay(p, K3.dress(v, L, v.h))
    if t > 26:                                                                              # out of the dark, over the edge
        g = ease(26, 34, t); q = [v.dot((x, .92, -.93))[:2] for x in (.55, .78, 1.01, 1.24)]; f = Flat(p.v, 0, 0, 1., DK)
        for x, y in q: X0, Y0 = x + .5, -y * 1.5; f.rod((X0, Y0 + 3.2 * g), (X0 + .2, Y0 - 2.8 * g), 1.5, 1.2, LT)
        for i, (a, b) in enumerate(rnd(48, 66).reshape(-1, 2)): s = (t * .7 + i * 5) % 34; x, y, _ = v.dot(((a - .5) * 3.4, .95 + s * .05, (b - .5) * 1.2)); s < (t - 24) and dots(p.v, x + 2 * math.sin(s * .2 + i), y, MD if i % 3 else LT)       # what a hundred years leave
    t in (22, 48) and setattr(p, 'fx', 12); p.fx = 9 if t == 48 else p.fx; p.shake = int(48 <= t < 53); t < 6 and dissolve(p.v, 1 - (t + .5) / 6); return p
def eye_opens(t):
    """44: green"""
    p = Pic(); b = 0 if t < 5 else min(1.06, .02 + ((t - 5) / 11.) ** 1.6) if t < 17 else 1.02 - .08 * ease(17, 24, t); pu = 15 - 9 * ease(12, 26, t) + .5 * math.sin(t * .5); a = great_eye(1.0 + .010 * t, max(.02, b), pu, dx=5 * (ease(27, 31, t) - ease(35, 39, t)) - 3 * ease(35, 39, t)); lay(p, a); g = max(0, 1 - t / 14.) ; g > 0 and dissolve(p.v, g ** .5 * .96); t == 5 and setattr(p, 'fx', 15); return p
def there_she_is(t):
    """52: the storm shows her"""
    p = Pic(); hit = t in (26, 27, 28, 31, 32); k = ease(0, 44, t); z = 5.6 - 2.1 * k; v = View((0, -.25 + .1 * k, -z), (0, -.1, 0), 1.35); I3.head(v, (0, -1.1 * (1 - ease(0, 20, t)) - .02, 0), rot(.42 * (1 - ease(6, 26, t)) - .02, .5 * (1 - ease(10, 30, t)), .02), 1., lid=min(1., .5 + t / 30.) , warm=0, smile=.25 * ease(34, 50, t), look=(0, 0)); L = v.light(.05 + .10 * hit, [((-.85, .5, -.55), 1.05 + .35 * hit), ((.9, .1, -.1), .30)], rim=.15); q, h = K3.heaven(v, t, unit(V(.45, .30, 1)), size=.15, glow=.5); im = v.seen(L + q, 1., v.h + h); hit and skyflash(im, v); im = I3.eyes(v, im); lay(p, im); m = v.mask() > .3
    a = p.v[:ROWS]
    for i in range(46): x = (i * 37 + t * 5) % 150 - 10; y = (i * 23 + t * 9) % 60 - 4; s = seg(x, y, x + 2, y + 4, .8)[:ROWS]; a[s & ~m] = MD if i % 3 else LT       # rain
    hit and bolt_(p.v, 104, 9); hit and p.v[:ROWS].__setitem__(m, im[m]); p.shake = int(hit); t < 5 and dissolve(p.v, 1 - (t + .5) / 5); return p
def turns_over(t):
    """80: all of it, over the sea"""
    p = Pic(); k = sm((t - 14) / 58); R = about((.0, .0, 1.), math.pi * k) @ about((0, 1, 0), .5 * math.sin(math.pi * k)); O_ = V(0, 5.0, 0); up = 3.2 * math.sin(math.pi * k) + 1.6 * k; v = View((0, 3.4 + 1.5 * k, -20.5), (0, 5.6 + .6 * k, 0), 1.12, .06 * math.sin(math.pi * k)); T3 = lambda c: O_ + R @ (np.asarray(c, float) - O_)
    for c, r in K3.ROCK: v.ball(T3(c) + V(0, up, 0), r, R, K3.crag)
    K3.castle(v, 1., up, lambda q, c: (T3(c) - c, R), rock=False); m = unit(V(-.36, .46, 1)); K3.sea(v, t * 2, moon=m); L = v.light(.05, [((-.8, .45, -.35), 1.2)]); im = storm(v, L, 0, t, 0, m, .22); lay(p, im)
    for i, (a, b, c) in enumerate(rnd(3 * 60, 14).reshape(-1, 3)):                           # what was not fixed
        s = t - 18 - i * .8
        if 0 < s < 40: x, y, _ = v.dot(((a - .5) * 14, 9 + up - 9 * b - .016 * s * s, -3)); dots(p.v, x, y, LT if i % 3 else HOT, 1 + int(c > .6))
    rings(p, *v.dot((0, 6, 0))[:2], t - 2); p.shake = int(10 < t < 60 and t % 3 > 0)
    if k > .5: p.css = 16; p.v[:] = TURN[p.v]
    return p
INTRO = [(moonrise, 150), (over_the_sea, 144), (bell_rings, 146), (shaft, 144), (lid, 60), (eye_opens, 44), (there_she_is, 52)]
# ================================================================ HOW IT BEGAN
def hundred_years(t):
    """190: night after night after night"""
    p = Pic(); w = t * PI2 / 44; hz = (w / PI2) % 1.; az = -1.15 + 2.3 * hz; m = unit(V(math.sin(az), .10 + .62 * math.sin(math.pi * hz), math.cos(az))); a = -.55 + .75 * t / 190.; d = 17.5 - 2.2 * t / 190; v = View((math.sin(a) * d, 2.4 + 1.2 * t / 190, -math.cos(a) * d), (0, 5.7, 0), 1.05); K3.castle(v, float(np.clip(1.05 - t / 150., .03, 1))); K3.sea(v, t * 3, moon=m); c, s = math.cos(a), math.sin(a); L = v.light(.06, [((-math.sin(az) * 1.0 * -1, .35 + .5 * math.sin(math.pi * hz), -.55), 1.25)]); lay(p, storm(v, L, 0, t, 0, m, .13)); q = p.v[:ROWS]
    b = v.mask() < .3
    for i in range(4): x = (i * 61 - t * 5.5 + 800) % 210 - 40; y = 6 + i * 5; k = (ell(x, y, 24, 1.8) | ell(x + 9, y - 1.6, 12, 2.))[:ROWS] & b; q[k & (BAY > .45)] = MD       # clouds that have no time
    for i in range(70 if 95 < t < 145 else 0): x = (i * 43 + 9 * math.sin(t * .2 + i) + t * 2) % 128; y = (i * 17 + t * (1.5 + i % 3)) % 55; dots(p.v, x, y, LT)       # one of the winters
    t == 100 and setattr(p, 'fx', 26); return p
def oculus(v, c, r, look, slit, t):
    """what is left of him"""
    f = unit(V(look[0], look[1], -1.)); x = unit(np.cross([0, 1, 0], f)); y = np.cross(f, x)
    def skin(q, P): n = q[:, :3] / r; z = n @ f; u = n @ x; w = n @ y; g = np.hypot(u, w); a = np.full(len(n), 1.15); h = np.zeros(len(n)); e = np.full(len(n), .05); th = np.arctan2(w, u); vein = (np.abs(np.sin(th * 5 + np.sin(g * 9) * .7)) < .12) & (g > .62); h[vein] = 1; a[vein] = .5; i = (z > 0) & (g < .52); h[i] = 1; a[i] = np.where(np.cos(th * 16) > .1, .55, .30)[i]; e[i] = .22; a[(z > 0) & (abs(g - .52) < .05)] = 0; pu = (z > 0) & ((u / slit) ** 2 + (w / .42) ** 2 < 1); a[pu] = 0; e[pu] = 0; gl = (z > 0) & ((u + .16) ** 2 + (w - .20) ** 2 < .006); e[gl] = 1; h[gl] = 0; return a, h, e
    v.ball(c, r, None, skin)
def fifteen(t):
    """200: one after the other, and the more there are, the more one sees of him"""
    p = Pic(); n = max(0, min(15, (t - 30) // 9 + 1)) if t >= 30 else 0; glare = ease(160, 170, t); lk = [-.55, .55, 0.][min(2, max(0, t - 40) // 50)] if t < 160 else 0; lk0 = [0, -.55, .55, 0][min(3, max(0, t - 40) // 50 + 0)] if t < 160 else 0; f_ = ease(0, 8, (t - 40) % 50) if 40 < t < 160 else 1; lk = lk0 + (lk - lk0) * f_ if t < 160 else lk; v = View((.5 * math.sin(t * .02), .35, -6.3 + 1.2 * t / 200.), (0, .55, 0), 1.2); G = lambda a, h=0.: (lambda q, P: (np.full(len(q), a), np.full(len(q), h), np.zeros(len(q))))
    oculus(v, V(0, .62, 0), .98, (lk, -.12 * (1 - glare)), .17 - .09 * glare, t); I3.crown(v, V(0, 1.42 + .03 * math.sin(t * .08), 0), rot(-.14), .92, 0, t)
    erm = lambda q, P: (np.where(hash3(np.floor(P[:, 0] * 3.2), np.floor(P[:, 1] * 2.6)) < .16, .05, 1.05), np.zeros(len(q)), np.zeros(len(q)))
    for s in (-1, 1): v.ball((s * 1.55, .10, .30), (.42, 1.55, .7), rot(0, 0, -s * .36), erm); v.ball((s * 1.34, .0, .34), (.40, 1.30, .7), rot(0, 0, -s * .36), G(.5, 1.))
    v.ball((0, -2.0, .35), (2.6, 1.75, 1.2), None, lambda q, P: (np.where(np.mod(np.arctan2(P[:, 0], 2.8 + P[:, 1]) * 9, 1) < .3, .25, .62), np.ones(len(q)), np.zeros(len(q)))); lamps = []; new = (t - 30) % 9
    for i in range(15):
        a = (i - 7) * .165; c = V(3.6 * math.sin(a), -1.72, -.9 - 1.9 * math.cos(a)); v.cone(c, .10, .10, .72 + .12 * (i % 3), None, 1.2)
        if i < n: q = c + V(0, .84 + .12 * (i % 3), 0); g = 1 + .7 * max(0, 1 - new / 5.) * (i == n - 1); I3.fire(v, q, .24 * g, t + i * 5); lamps.append((q + V(0, .25, -.1), .36 * g, 2.6))
    L = v.light(.012 + .0 * t, [], lamps, rim=.10 * n / 15); lay(p, v.seen(L, 1. + .25 * glare)); t >= 30 and new == 0 and t < 165 and setattr(p, 'fx', 1); t == 168 and setattr(p, 'fx', 21); return p
def she_rang(t):
    """175: with her whole weight"""
    p = Pic(); w = t * PI2 / 50; a = .52 * math.sin(w - .6); pull = .5 - .5 * math.sin(w - .2); v = View((.9, -1.2, -7.4), (.55, 1.35, 0), 1.08); loft(v, 4.3, 4.9); bell3(v, (1.5, 4.75, .3), a, 1.75, clap=-.3 * math.cos(w - .6)); m = unit(V(-.36, .25, 1)); L = v.light(.10, [((-.75, .35, -.6), .95)], rim=.2); im = storm(v, L, 0, t, 0, m, .25); lay(p, im); q = p.v; a_ = q[:ROWS]
    f = Flat(q, 40, 53.5, 1.20, DK); y = 6.5 * (1 - pull); cr = 5. * pull; bx, by = v.dot((.9, 4.75, .3))[:2]; rx = 14.; X0 = 40 + rx * 1.2; h1 = 31 + 12 * (1 - pull) - cr * .8                        # the rope, through her hands
    a_[(np.abs(X5 - X0 - .3) < 1.) & (Y5 > 14)] = LT; a_[(np.abs(X5 - X0 - .3) < 1.) & (Y5 > 14) & ((Y5 * 2 + (h1 * 2).astype(int) if False else (Y5 + int(h1 * .9)).astype(int)) % 4 == 0)] = HOT; sg = seg(X0, 14, bx, by, 1.4)[:ROWS]; a_[sg & (Y5 <= 14) & (a_ != LT)] = LT; a_[Y5 >= 53] = MD; a_[(Y5 >= 53) & (Y5 < 54)] = LT
    hip = 18 - cr * 1.1 + y * .25; ln = -3.4 * pull; w2 = lambda i: .8 * math.sin(i * .9 - w * 2)
    for s, c in ((1, DK), (-1, LT)): kx, ky = 3.4 * pull + 1.5 * s + 1, hip * .52; f.rod((ln, hip), (kx, ky), 2.5, 1.9, MD); f.rod((kx, ky), (1.8 * s - .5, 1), 1.9, 1.5, LT if s < 0 else MD); f.rod((1.8 * s - .5, .6), (1.8 * s + 2.4, .4), 1.3, 1., LT)
    tx, ty = ln + 1.0, hip + 11.5; f.rod((tx + 1, ty + 1), (rx - .2, h1 + 4), 1.7, 1.3, MD); f.poly([(tx - 3.6, ty + 1.4), (tx + 3.2, ty + 1.4), (ln + 2.8, hip + 3), (ln + 5.8 + w2(1), hip - 8), (ln - 6.8 + w2(0), hip - 8.4), (ln - 2.9, hip + 3)], MD); f.poly([(tx + 1.4, ty + 1), (tx + 2.9, ty + .4), (ln + 2.7, hip + 3), (ln + 5.4 + w2(1), hip - 8), (ln + 3.6 + w2(1), hip - 8), (ln + 1.4, hip + 3)], LT)
    ha = [(tx - 1.6, ty + 9)] + [(tx - 2.4 - i * 1.4 - 1.2 * pull, ty + 8.4 - i * 2.7 + w2(i + 2)) for i in range(1, 8)]; f.chain(ha, 4.4, 1.2, HOT); f.rod((tx, ty + 2), (tx + .2, ty + 4), 1.4, 1.4, LT); hx, hy = tx + 1.0, ty + 6.6; f.rod((hx, hy), (hx + .2, hy + 1.8), 3.3, 3.3, LT); f.poly([(hx + 2.8, hy + 1.6), (hx + 4.6, hy + .2), (hx + 2.8, hy - .5)], LT); f.poly([(hx - 3.6, hy - 1.4), (hx - 3.8, hy + 4), (hx - 1, hy + 6), (hx + 2.6, hy + 5.6), (hx + 3.6, hy + 3.2), (hx + .6, hy + 3.6), (hx - 1, hy + 1.2), (hx - 1.4, hy - 1.8)], HOT); f.rod((hx + 1.8, hy + 1.2), (hx + 1.85, hy + 1.6), .6, .6, DK)
    f.rod((tx + 1, ty), (tx + 7.6, (ty + h1) / 2 - 1.4), 1.8, 1.5, MD); f.rod((tx + 7.6, (ty + h1) / 2 - 1.4), (rx, h1), 1.5, 1.2, MD); [f.rod((rx + .2, h1 + d), (rx + .3, h1 + d + .1), 1.9, 1.9, LT) for d in (0, 4)]
    t % 50 == 12 and setattr(p, 'fx', 14); e = (t - 12) % 50 if t >= 12 else 99; x, yy, _ = v.dot((1.5, 3.2, .3)); keep = f.all.copy(); im = q[:ROWS].copy(); rings(p, x, yy, e * 1.0, MD if e > 6 else LT); q[:ROWS][keep] = im[keep]; return p
def laid(t):
    """165: her face, and the lid; and then only the candle"""
    p = Pic(); fl = 1 + .1 * math.sin(t * 1.1) + .05 * math.sin(t * 2.3)
    if t < 84:
        k = ease(36, 76, t) ; v = View((0, -.30, -5.0 + .4 * t / 84), (0, -.30, 0), 1.25); v.plane((0, 0, -1), -.9, lambda q, P: (np.where((np.abs(np.mod(P[:, 0] + P[:, 1], .9) - .45) < .05) | (np.abs(np.mod(P[:, 0] - P[:, 1], .9) - .45) < .05), .02, .22), np.zeros(len(P)), np.zeros(len(P)))); [v.box((s * 1.98, 0, 0), (.16, 4, 1.1), None, .8) for s in (-1, 1)]; I3.head(v, (0, .05, .1), rot(-.05, 0, .03), 1., lid=.03, warm=.0, smile=.12); W_ = lambda q, P: (np.full(len(q), .9), np.zeros(len(q)), np.zeros(len(q))); v.ball((0, -2.35, .2), (1.25, .9, .5), None, lambda q, P: (np.full(len(q), .7), np.zeros(len(q)), np.zeros(len(q))))
        if k > 0: v.box((4.6 * (1 - k) + .0, 0, -1.5), (2.3, 4.2, .12), None, lambda q, P: (np.where((np.abs(q[:, 0]) < .13) | (np.abs(q[:, 1] - .7) < .15) & (np.abs(q[:, 0]) < 1.0), 1.5, np.where(np.abs(np.abs(q[:, 0]) - 1.9) < .07, .15, .8)), np.zeros(len(q)), np.zeros(len(q))))
        L = v.light(.05, [], [(V(1.5, 1.3, -3.9), 1.5 * fl, 3.4)]); im = v.seen(L, 1.); f = v.t.reshape(H - 1 if False else ROWS * 2, W * 2)[::2, ::2]; z = I3.eyes(v, im.copy()); lay(p, np.where(f > 3.0 + .0 * f, z, im) if k < .99 else im); p.shake = int(76 <= t < 81); t == 76 and setattr(p, 'fx', 9); return p
    q = t - 84; h = 1 - .62 * ease(6, 74, q); v = View((-2.5 + .7 * q / 80, 2.1, -4.9 + .3 * q / 80), (.35, .75, 0), 1.1); crypt(v); coffin(v, (0, 0, 0)); c = V(2.75, -.2, -1.35); v.cone(c, .34, .10, .16, None, .7); v.cone(c + V(0, .16, 0), .07, .07, .75, None, .7); v.cone(c + V(0, .9, 0), .28, .28, .07, None, .9); v.cone(c + V(0, .97, 0), .17, .17, 1.15 * h, None, 1.3); T3 = c + V(0, 1.10 + 1.15 * h, 0); I3.fire(v, T3, .36, t); L = v.light(.05, [], [(T3 + V(-.5, .5, -.9), 1.8 * fl, 3.1)]); lay(p, K3.dress(v, L, v.h)); a = p.v
    for i, (A_, B_) in enumerate((((-2.2, 1.12, -1.), (-4.4, 3.4, 4)), ((-1.2, 1.12, .9), (-3.0, 4.2, 4.6)), ((2.1, 1.1, .8), (4.2, 3.6, 4.)), ((-2.2, 1.0, -1.), (-3.2, -.2, -1.6)), ((2.0, 1.12, -.9), (2.7, 1.4, -.6)), ((-2.2, .8, -1), (-2.9, 2.2, 1.5)), ((-3.3, 2.3, 1.5), (-2.2, 2.6, 3)))):
        g = ease(8 + i * 7, 26 + i * 7, q); x0, y0, _ = v.dot(A_); x1, y1, _ = v.dot(B_)
        if g > 0:
            for j in range(4): e = min(1, g * (1.2 - j * .15)); m = seg(x0 + j * 1.5, y0, x0 + j * 1.5 + (x1 - x0) * e, y0 + (y1 - y0) * e + j * 2.4 * e, .9); a[m & ((X + Y).astype(int) % 5 > 0)] = MD if j else LT      # webs
    return p
def no_hand(t):
    """215: it hung still.  Then somebody rang it"""
    p = Pic(); w = max(0, t - 70); a = .62 * sm(w / 60) * math.sin(w * PI2 / 44); o = -.5 + .75 * t / 215.; v = View((5.4 * math.sin(o), 1.5 + .5 * math.sin(t * .01), -5.4 * math.cos(o)), (0, 3.2, 0), 1.02); loft(v); bell3(v, (0, 4.8, 0), a, 1.35, clap=-.35 * sm(w / 60) * math.cos(w * PI2 / 44)); m = unit(V(-.1, .30, 1)); L = v.light(.09, [((-.75, .45, -.5), 1.0)], rim=.2); lay(p, storm(v, L, 0, t, 0, m, .25)); q = p.v; x, y, _ = v.dot((0, 3.4, 0))
    if t < 100:                                                                             # webs from bell to beam, and who made them; they tear
        r = ease(70, 96, t)
        for i in range(9): A_ = v.dot((1.3 * math.cos(i * .7) * 1.1, 2.6 - .0 * i, 1.3 * math.sin(i * .7))); B_ = v.dot((3.2 * math.cos(i * .7 + .3), 4.9 if i % 2 else 1.2, 3.2 * math.sin(i * .7 + .3))); e = 1 - r; s = seg(B_[0], B_[1], B_[0] + (A_[0] - B_[0]) * e, B_[1] + (A_[1] - B_[1]) * e + 9 * r, .9); q[s & (q == DK)] = LT if i % 3 == 0 else MD
        sy = 3 + t * .34 if t < 72 else 27.5 - (t - 72) * 1.6; q[0:max(0, int(sy)), 98] = LT
        if sy > 0: f = Flat(q, 98.5, sy, .9, DK); [f.chain([(0, 0), (s * 3.2, 2.2 + j * 1.1 + .4 * math.sin(t * .5 + j)), (s * 5.0, -1.4 + j * 1.5)], .6, .45, LT) for s in (-1, 1) for j in (-1, 0, 1, 2)]; f.rod((0, -.4), (0, -2.6), 2.3, 2.7, LT); f.rod((0, 1.4), (0, 1.5), 1.6, 1.6, LT); f.rod((0, -2.2), (0, -2.9), 1., 1., HOT)
    for z in (125, 147, 169, 191):
        if t == z: p.fx = 99                                                                # (the bell itself)
        if z <= t < z + 4: p.shake = 1
        rings(p, x, y, t - z)
    return p
def in_the_dark(t):
    """150: two eyes; and then a line of light"""
    p = Pic(); e = 0 if t < 30 else 1 if (t - 30) % 46 > 3 else 0; u = ease(96, 138, t); look = 0 if t < 66 else -.9 if t < 84 else .9 if t < 96 else 0; v = View((0, -.05, -3.35 + .003 * t), (0, -.05, 0), 1.35); I3.head(v, (0, -.02, 0), rot(-.02, 0, .02), 1., look=(look, 0), lid=max(.03, e * min(1., (t - 28) / 8.) * (1.12 if t < 96 else 1.0)), warm=0); L = v.light(.10, [((.55, .75, -.6), 1.1)], rim=.1); im = v.seen(L, 1.); z = I3.eyes(v, im.copy()); a = np.full(im.shape, DK, np.uint8); ex = [v.dot((s * .36, .10, -.9))[:2] for s in (-1, 1)]
    if e and t >= 30: [a.__setitem__(m, z[m]) for m in [((X5 + .5 - x) / 8.2) ** 2 + ((Y5 + .5 - y) / 3.9) ** 2 < 1 for x, y in ex]]
    d = (Y5 - ex[0][1] - (X5 - 64) * .06); b = np.abs(d) < 40 * u; a[b] = z[b]; b0 = np.abs(d) < 40 * u - 1.3; u > 0 and a.__setitem__(b & ~b0, LT); lay(p, a)
    if 100 < t: [dots(p.v, (i * 29 + t * .4) % 128, ex[0][1] + ((i * 13 + t * .8) % 70 - 35) * u, LT) for i in range(26)]      # dust falls in
    t == 30 and setattr(p, 'fx', 15); t in (96, 116) and setattr(p, 'fx', 12); t > 142 and dissolve(p.v, (t - 142) / 8., LT); return p
STORY = [(hundred_years, 190, 'THE CASTLE HAS BEEN DEAD|A HUNDRED YEARS.'), (fifteen, 200, 'ITS LORD WOULD NOT DIE. HE LIT|FIFTEEN CANDLES. WHILE ONE OF|THEM BURNS, HIS COURT LIVES.'), (she_rang, 175, 'THE LAST ONE HE LIT FOR ILSE|VARR, WHO RANG THE BELL.|NOBODY ASKED HER.'),
         (laid, 165, 'SHE DIED, AS PEOPLE DO.|HER CANDLE DID NOT.'), (no_hand, 215, 'NO HAND HAS TOUCHED THE BELL|SINCE. UNTIL TONIGHT.'), (in_the_dark, 150, '')]
def lines():
    """-> what the panel says in the story: (picture, words)"""
    o = []; a = 0
    for _, m, text in STORY: t = [q for q in text.split('|') if q]; o += [(a + 6 + int(k * (m - 6) / len(t)), q) for k, q in enumerate(t)] if t else [(a, ' ')]; a += m
    return o
def comes(f, m):
    def g(t):
        p = f(t); t < 5 and dissolve(p.v, 1 - (t + .5) / 5); t > m - 6 and dissolve(p.v, (t - m + 6) / 6.); return p
    return g
def story(): return [(comes(f, m), m) for f, m, _ in STORY]
def spires():
    """its towers, still, for under the name: -> picture, where it is stone"""
    if not hasattr(spires, 'o'):
        v = View((-3.4, 9.5, -15.5), (.35, 12.85, 0), 1.45); K3.castle(v, .9); L = v.light(.05, [((-.75, .5, -.45), 1.25)]); a = K3.dress(v, L, v.h); spires.o = np.vstack([a, a[-1:]]), np.vstack([v.mask() > .5] + [v.mask()[-1:] > .5])
    return spires.o
ALL_ = dict(intro=INTRO + [(turns_over, 80)], story=[q[:2] for q in STORY])
def shown_(a): p = ALL_[a[0]][a[1]][0](a[2]); return p.v[:ROWS].astype(np.uint8), int(p.css > 0)
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from multiprocessing import Pool; J = []
    for w in sys.argv[1:] or ['intro', 'story']:
        n, _, i = w.partition(':')
        for q in [int(i)] if i else range(len(ALL_[n])): k = 18 if i else 6; J += [(n, q, int(ALL_[n][q][1] * (z + .5) / k)) for z in range(k)]
    with Pool(7) as q: K3.sheet(q.map(shown_, J, 1), 'build/end_look.png', 6)
