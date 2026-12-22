#!/usr/bin/env python3
"""The nine faces: big comic portraits, 56 x 44 real pixels, four colours
(yellow skin, blue ink, red, green ground), each one fresh and one battered.

  face(i, beaten=False, w=56, h=44) -> h x w numpy array of colours 0-3
  portraits.py out.png             a sheet of them all

Drawn as shapes on a 56 x 66 canvas of square units at 12x, then reduced to
the VZ's tall pixels.  Blue wins a pixel early, so ink lines never break up.
"""
import hashlib, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
G, Y, B, R = 0, 1, 2, 3
SK = 4      # skin in shade: yellow and red, chequered
DK = 5      # blue and red, chequered
SP = 6      # yellow with sparse red
BG = 7      # green with sparse blue
K = 12
W, H = 56, 66


class Ink:
    def __init__(s, bg=G):
        s.im = Image.new('L', (W * K, H * K), bg); s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, c, ink=0):
        p = [(x * K, y * K) for x, y in pts]
        s.d.polygon(p, fill=c)
        if ink: s.line(pts + [pts[0]], ink)
    def blob(s, pts, c, ink=0):                 # a smooth closed curve through the points
        q = spline(pts, True); s.poly(q, c, ink)
    def line(s, pts, w=1.3, c=B):
        p = [(x * K, y * K) for x, y in pts]; r = w * K / 2
        s.d.line(p, fill=c, width=int(w * K))
        for x, y in p: s.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    def curve(s, pts, w=1.3, c=B): s.line(spline(pts, False), w, c)
    def ell(s, x, y, rx, ry, c, ink=0):
        if ink: s.d.ellipse([(x - rx - ink) * K, (y - ry - ink) * K, (x + rx + ink) * K, (y + ry + ink) * K], fill=B)
        s.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)


def spline(p, closed, n=10):
    m = len(p); out = []
    rng = range(m if closed else m - 1)
    for i in rng:
        a = p[(i - 1) % m] if closed or i > 0 else p[i]
        b = p[i]; c = p[(i + 1) % m]
        d = p[(i + 2) % m] if closed or i + 2 < m else c
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    if not closed: out.append(p[-1])
    return out


def reduce(im, w, h):
    a = np.asarray(im); out = np.zeros((h, w), np.uint8)
    for r in range(h):
        y0, y1 = int(r * a.shape[0] / h), int((r + 1) * a.shape[0] / h)
        for c in range(w):
            x0, x1 = int(c * a.shape[1] / w), int((c + 1) * a.shape[1] / w)
            n = np.bincount(a[y0:y1, x0:x1].ravel(), minlength=8); t = n.sum()
            v = B if n[B] >= .40 * t else int(np.argmax(n))
            if v == SK: v = R if (r + c) % 2 == 0 else Y
            elif v == DK: v = R if (r + c) % 2 == 0 else B
            elif v == SP: v = R if (r % 2 == 0 and c % 2 == (r // 2) % 2) else Y
            elif v == BG: v = B if (r % 2 == 0 and c % 2 == (r // 2) % 2) else G
            out[r, c] = v
    return out


# ------------------------------------------------------------------ the parts of a face (turned a little to the right)
def shoulders(d, c, y=56, wide=25, neck=7.5, ink=1.4, skin=False):
    d.blob([(30 - neck, 44), (30 + neck, 44), (30 + neck + 1, 60), (30 - neck - 1, 60)], SK)
    d.blob([(29 - wide, 68), (29 - wide + 3, y + 3), (30 - neck - 4, y - 1), (30, y + 4), (30 + neck + 4, y - 1),
            (29 + wide - 3, y + 3), (29 + wide, 68), (29, 74)], c, ink)


def head(d, wide=13.5, top=12, chin=50, jaw=8.5, cx=30, shade=True):
    p = [(cx - wide, top + 13), (cx - wide + 3, top + 3), (cx, top), (cx + wide - 3, top + 3), (cx + wide, top + 13),
         (cx + wide - 1, top + 25), (cx + jaw, chin - 4), (cx + 1.5, chin), (cx - jaw, chin - 4), (cx - wide + .5, top + 25)]
    d.ell(cx - wide - .5, top + 22, 3, 4.4, Y, 1.2)                # the near ear
    d.blob(p, Y, 1.5)
    if shade:                                                     # shade down the near side of the jaw
        d.blob([(cx - wide + 1.3, top + 15), (cx - wide + 4.5, top + 20), (cx - wide + 6, top + 29), (cx - jaw + 4, chin - 4),
                (cx - 1, chin - 1.4), (cx - jaw + .6, chin - 4.4), (cx - wide + 1.7, top + 25)], SK)


def eyes(d, y=31, cx=31, gap=6.6, mood=0, beaten=False, iris=B, lash=False, rx=3.1, ry=2.5):
    """mood: + angry brows, - raised"""
    for s in (-1, 1):
        x = cx + s * gap
        if beaten and s == 1:                                     # one shut and swollen
            d.ell(x, y + .5, 4.7, 4.4, DK, .6)
            d.line([(x - 3, y), (x + 3, y + 1.2)], 1.5)
            d.line([(x - 3, y - 6), (x + 3.4, y - 5)], 1.8)
            continue
        d.ell(x, y, rx, ry, G if iris == G else Y, 1.0)
        if beaten:                                                # the other rolling
            d.ell(x + .3, y - .8, 1.2, 1.2, B)
        else:
            d.ell(x + 1.0, y + .2, 1.75, 2.2, B)
        if lash: d.line([(x + s * 3, y - 2), (x + s * 5, y - 4)], 1.2)
        o = -mood * s
        by = y - 6 + (3 if beaten else 0) * 0
        d.line([(x - 3.6, by + (-o if s > 0 else o) * 0 + (mood if s > 0 else -mood) * .8),
                (x + 3.6, by + (-mood if s > 0 else mood) * .8)], 2.2)


def nose(d, x=33, y=36, big=1.0):
    d.curve([(x - .5, y - 5), (x + 1.6 * big, y), (x + 2.4 * big, y + 1.8), (x - .8, y + 2.6)], 1.15)


def mouth(d, kind, x=31, y=43, beaten=False):
    if beaten:
        d.blob([(x - 6, y + 1), (x - 2, y - 1.5), (x + 2, y), (x + 6, y - 1.2), (x + 5, y + 3), (x, y + 4), (x - 5, y + 3.4)], B)
        d.poly([(x - 4, y), (x - 1.2, y - .5), (x - 1.2, y + 1.7), (x - 4, y + 1.9)], Y)
        d.poly([(x + 2.3, y + .1), (x + 4.4, y - .4), (x + 4.2, y + 1.6), (x + 2.3, y + 1.8)], Y)
        return
    if kind == 'grin':
        d.blob([(x - 7, y - 1.4), (x, y + .4), (x + 7.5, y - 2.2), (x + 4.5, y + 3.2), (x, y + 4.2), (x - 4.6, y + 3)], Y, 1.2)
        d.line([(x - 5.4, y + 1.2), (x + 5.6, y + .8)], .9)
        for q in (-2.4, 1.2): d.line([(x + q, y), (x + q, y + 3)], .7)
    elif kind == 'firm':
        d.line([(x - 5, y + .4), (x + 5, y)], 1.5); d.line([(x - 2, y + 3), (x + 2.4, y + 3)], 1.1)
    elif kind == 'smile':
        d.curve([(x - 5.5, y - .8), (x, y + 1.8), (x + 6, y - 1.4)], 1.5); d.curve([(x - 2, y + 4), (x + .4, y + 4.4), (x + 2.6, y + 4)], 1)
    elif kind == 'lips':
        d.blob([(x - 4.4, y), (x - 1.4, y - 1.9), (x + .3, y - 1.1), (x + 2, y - 1.9), (x + 5, y), (x + .4, y + 2.6)], R)
        d.line([(x - 4, y + .1), (x + 4.6, y + .1)], .8)
    elif kind == 'shout':
        d.blob([(x - 6, y - 2), (x, y - 3), (x + 6.4, y - 2.4), (x + 5, y + 4), (x, y + 5.6), (x - 4.6, y + 4)], B)
        d.poly([(x - 4.4, y - 1.6), (x + 4.8, y - 2), (x + 4.2, y + .2), (x - 4, y + .4)], Y)
        d.ell(x + .4, y + 4, 2.6, 1.2, R)
    elif kind == 'sneer':
        d.curve([(x - 5, y + 1.6), (x, y + 1), (x + 6.4, y - 2.6)], 1.6)


def plaster(d, x, y, a=.5):
    c, s = math.cos(a), math.sin(a)
    q = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    d.poly([q(-4.6, -1.7), q(4.6, -1.7), q(4.6, 1.7), q(-4.6, 1.7)], Y, 1.0)
    d.ell(x, y, 1.1, .9, R)


def bruises(d):
    plaster(d, 22, 39.5, -.5)
    d.line([(41, 38), (38.6, 41)], 1.1, R); d.line([(43, 39.6), (40.6, 42)], 1.1, R)


def stars(d):
    for x, y in ((9, 10), (49, 8)):
        p = []
        for k in range(10):
            r = 5 if k % 2 == 0 else 2; a = -math.pi / 2 + k * math.pi / 5
            p.append((x + r * math.cos(a), y + r * math.sin(a)))
        d.poly(p, Y, 1.1)


# ------------------------------------------------------------------ the cast
def flick(d, z):
    shoulders(d, Y, 57, 24)
    d.poly([(17, 58), (23, 57), (30, 63), (37, 57), (43, 58), (43, 68), (17, 68)], B)
    head(d, 13.5, 13, 50, 8.5)
    d.blob([(15.5, 27), (14.5, 14), (20, 7), (26, 9), (30, 4.5), (36, 7), (42, 6.5), (46, 14), (45, 26), (42.5, 19), (37, 21),
            (33, 16), (28, 21), (24, 17), (20, 21), (18.5, 27)], B)
    d.curve([(21, 12), (26, 11), (31, 8.5)], 1, R); d.curve([(35, 11), (39, 10.5), (42, 13)], 1, R)
    eyes(d, 31, beaten=z, mood=.6); nose(d); mouth(d, 'grin', beaten=z)
    if not z: plaster(d, 32.4, 35.4, .08)


def dusty(d, z):
    d.blob([(12, 26), (9, 40), (12, 56), (18, 55), (19, 38), (18, 26)], Y, 1.3)            # the plait
    for q in (34, 40, 46, 52): d.line([(10.5, q), (18, q - 3)], 1.0)
    d.ell(14.5, 58, 3.6, 2.2, R, .8)
    shoulders(d, B, 56, 24)
    d.blob([(20, 52), (30, 56), (40, 51), (39, 58), (31, 66), (23, 59)], R, 1.2)
    d.ell(27, 58, .9, .9, Y); d.ell(33, 60, .9, .9, Y); d.ell(35, 55.5, .9, .9, Y)
    head(d, 12.5, 14, 49, 7)
    d.blob([(18, 30), (18, 20), (28, 19), (24, 24), (21, 30)], Y, 1.0)
    eyes(d, 32, beaten=z, lash=True, mood=.3); nose(d, 33, 37, .8); mouth(d, 'lips', 31, 43.4, z)
    d.blob([(1, 21), (12, 21), (30, 24), (48, 20), (56, 16), (52, 25), (40, 28.5), (24, 29), (9, 27)], R, 1.5)
    d.blob([(16, 23), (18, 9), (24, 4), (30, 7), (37, 3.4), (42, 8), (44, 21), (30, 25)], R, 1.5)
    d.blob([(16.4, 22), (17, 17), (30, 20.5), (43.4, 16), (44, 21), (30, 25)], Y, .8)


def nikos(d, z):
    d.blob([(6, 40), (3, 22), (10, 7), (26, .5), (43, 3), (50, 12), (44, 11), (32, 8), (20, 13), (14, 24), (14, 42)], R, 1.5)
    for a in range(9):
        t = math.radians(188 + a * 17); d.line([(28 + 16 * math.cos(t), 27 + 18 * math.sin(t)), (28 + 25 * math.cos(t), 27 + 26 * math.sin(t))], .8)
    shoulders(d, Y, 56, 27, 9)
    d.poly([(9, 60), (18, 56), (44, 66), (34, 70)], B)
    head(d, 13.5, 13, 51, 9.5)
    d.blob([(17, 36), (21, 41), (30, 38.6), (40, 40), (44, 35), (43, 46), (37, 54), (30, 57), (22, 53), (17.5, 46)], B)
    d.curve([(24, 47), (26, 51), (29, 53)], .9, R); d.curve([(35, 47), (35, 51), (32, 53.5)], .9, R)
    eyes(d, 31, beaten=z, mood=1.3)
    mouth(d, 'none', 31, 43.4, z) if z else d.blob([(26, 43), (31, 42), (36, 42.6), (31.4, 45.4)], Y)
    # a bronze-dark helmet: brow, nose guard and cheek plates round the eyes and the beard
    d.blob([(14.5, 46), (13.5, 26), (17, 13), (30, 9), (43, 13), (46.5, 26), (46, 44), (41.6, 48), (39.4, 40), (41.6, 35), (41, 28.4),
            (36, 26.6), (33.6, 28), (32.8, 38), (31.2, 40.6), (29.6, 38), (28.8, 28), (26, 26.6), (20.6, 28.4), (20.4, 35),
            (22.6, 40), (20, 48)], Y, 0)
    d.blob([(15.4, 45), (14.5, 26), (18, 14), (30, 10), (42, 14), (45.5, 26), (45, 43), (42, 45.6), (40.6, 40), (43, 35), (42.6, 26.6),
            (36, 24.4), (32.6, 25.6), (31.8, 36), (31.2, 38), (30.4, 36), (29.8, 25.6), (26, 24.4), (19.2, 26.6), (19, 35),
            (21.4, 40), (19, 46)], B, 0)
    d.curve([(20, 19), (30, 15.6), (40, 19)], 1.2, Y); d.curve([(17.4, 30), (17.4, 40)], 1, R)


def hana(d, z):
    d.blob([(16, 16), (6, 16), (3, 30), (7, 46), (12, 56), (12, 40), (15, 30)], B, 1)      # the ponytail
    d.curve([(8, 22), (7, 32), (9, 44)], 1, R)
    shoulders(d, R, 57, 22, 6)
    d.poly([(19, 57), (25, 54), (32, 66), (28, 70)], Y, 1.1); d.poly([(41, 57), (35, 54), (27, 70), (32, 70)], Y, 1.1)
    head(d, 12.5, 13, 48.5, 6.6)
    d.blob([(17, 33), (15.6, 18), (21, 9.6), (31, 7), (41, 10), (44.6, 20), (43.4, 33), (41, 25), (36, 21.6), (33, 27), (29, 21),
            (24, 27), (20, 25), (19.4, 34)], B)
    d.poly([(16, 21), (30, 17), (44, 20), (44.2, 24), (30, 21), (16.4, 25.4)], R, .9); d.ell(31, 19, 2.4, 2.1, Y, .7)
    eyes(d, 32, beaten=z, lash=True, mood=.7, ry=2.1); nose(d, 33, 37, .6); mouth(d, 'lips' if z else 'smile', 31, 42.6, z)


def amun(d, z):
    # the striped headcloth, behind and over
    d.blob([(12, 26), (14, 11), (24, 4), (36, 4), (46, 11), (48, 26), (53, 44), (52, 62), (42, 62), (41, 30), (19, 30), (18, 62), (6, 62), (6, 44)], Y, 1.5)
    for k in range(6):
        y = 32 + k * 5.4
        d.line([(7 - k * .1, y + 2), (18, y - 1)], 2.2); d.line([(52, y + 2), (42, y - 1)], 2.2)
    shoulders(d, Y, 58, 22, 7)
    d.blob([(12, 60), (30, 57), (47, 60), (44, 69), (15, 69)], R, 1.2)
    for x in (19, 25, 31, 37, 42): d.line([(x, 58.6), (x + (x - 30) * .1, 68)], .9, Y)
    head(d, 12.5, 14, 50, 7.4)
    d.blob([(12.4, 28), (14, 12), (24, 5), (36, 5), (46, 12), (47.6, 28), (42, 23), (30, 20.6), (18, 23)], Y, 1.4)
    for a in (-2, -1, 0, 1, 2): d.curve([(30 + a * 3, 6), (30 + a * 6, 13), (30 + a * 6.6, 21)], 2)
    d.blob([(28, 21), (28.4, 13), (30.4, 9.6), (32.6, 13), (32, 21)], R, 1)                    # the cobra
    eyes(d, 32, beaten=z, mood=.2, rx=3.4, ry=2.1)
    if not z:
        for s in (-1, 1): d.line([(31 + s * 9.6, 32), (31 + s * 12.6, 33)], 1.2)
    nose(d, 33, 37, .9); mouth(d, 'firm', 31, 43, z)
    d.poly([(28.6, 49), (33.4, 49), (33, 58), (31.4, 60), (29.6, 58)], B)


def sigrun(d, z):
    for s in (-1, 1):                                                       # plaits
        x = 30 + s * 15
        d.blob([(x - 3.4, 30), (x + 3.4, 30), (x + 4 + s, 46), (x + 2 + s, 58), (x - 3 + s, 58), (x - 4 + s, 46)], Y, 1.3)
        for q in (36, 42, 48, 54): d.line([(x - 3.4 + s, q), (x + 3.4 + s, q + (2 if s > 0 else -2))], 1.0)
        d.ell(x + s, 60, 3.4, 2, R, .8)
    shoulders(d, B, 57, 25, 8)
    d.blob([(8, 62), (18, 55), (30, 60), (42, 55), (52, 62), (46, 66), (30, 65), (14, 66)], Y, 1.2)       # fur
    head(d, 13.8, 13, 51, 9.5)
    eyes(d, 32, beaten=z, mood=1.0); nose(d, 33, 37, 1); mouth(d, 'shout', 31, 43.6, z)
    if not z:
        for x, y in ((22, 38), (24.6, 39.4), (39, 37.6), (41, 39)): d.ell(x, y, .75, .8, R)
    d.blob([(14.5, 27), (15, 15), (22, 7), (30, 4.6), (38, 7), (45, 15), (45.6, 27), (38, 24), (31, 23.4), (22, 24)], DK, 1.5)
    d.blob([(14, 28.6), (14.6, 23), (30, 19.4), (45.6, 23), (46, 28.6), (30, 25)], Y, 1.2)
    for x in (18, 24, 30, 36, 42): d.ell(x, 24.6 - (1.6 - abs(x - 30) * .13), .8, .8, B)
    for s in (-1, 1):                                                       # wings
        o = lambda x, y: (30 + s * x, y)
        d.blob([o(13, 22), o(14, 12), o(18, 3), o(21, 1.4), o(22, 7), o(25, 7), o(24, 12), o(26, 14), o(22, 19), o(17, 23)], Y, 1.4)
        d.line([o(15.4, 17), o(21, 8.6)], .9); d.line([o(17, 20), o(23, 13.4)], .9)


def lupe(d, z):
    d.blob([(14, 14), (6, 20), (4, 34), (10, 46), (9, 32), (16, 26)], B)
    shoulders(d, B, 57, 24, 7)
    d.poly([(18, 58), (42, 58), (36, 68), (24, 68)], R, 1.1)
    head(d, 13.4, 11, 50, 8.4)
    d.blob([(16.4, 26), (18, 14), (30, 9.6), (42, 14), (43.8, 26), (42.6, 37), (38, 46), (31, 50), (23, 46), (17.4, 37)], R, 1.4)
    d.blob([(17.6, 36), (17, 26), (18.6, 16), (23, 13), (21, 24), (21, 34), (25, 46), (22.6, 44.6)], DK)
    for s in (-1, 1):                                                       # the eye flames
        x = 31 + s * 6.8
        d.blob([(x - s * 4.8, 33.6), (x - s * 3, 28), (x + s * 1, 27.4), (x + s * 4, 21), (x + s * 5.2, 27), (x + s * 8.6, 25),
                (x + s * 5.4, 33), (x, 36)], Y, 1.2)
    d.poly([(30.8, 10), (34.6, 16), (30.8, 25), (27, 16)], Y, 1.1)
    for s in (-1, 1):
        x = 31 + s * 6.6
        if z and s == 1:
            d.line([(x - 3, 29), (x + 3, 33)], 1.5); d.line([(x + 3, 29), (x - 3, 33)], 1.5)
        else: d.ell(x + .6, 31.4, 2.0, 2.3, B)
    d.blob([(24, 41), (31, 38), (38.6, 40.6), (37, 47), (31, 49), (25, 47)], Y, 1.2)
    mouth(d, 'grin', 31, 42.6, z)
    if z: d.poly([(38, 14), (42, 19), (39, 21), (36, 17)], Y, 1)


def ravi(d, z):
    shoulders(d, Y, 57, 23, 7)
    d.poly([(8, 62), (16, 57), (46, 68), (36, 72)], R, 1.2)
    head(d, 12.6, 16, 50, 7.6)
    eyes(d, 33, beaten=z, mood=-.2); nose(d, 33, 38, 1)
    mouth(d, 'smile', 31, 45.6, z)
    if not z:
        d.blob([(31, 41), (25, 41), (20, 44.6), (15.6, 41), (17, 38), (19.4, 40), (25, 38.4), (31, 40), (38, 38), (43.6, 39.4), (46, 37.4),
                (47, 40.8), (43, 44), (37, 41)], B)
    else: d.blob([(31, 41), (25, 40), (19, 45), (17, 49), (23, 44), (31, 42.6), (39, 43), (46, 41), (43, 45), (47, 49), (39, 40)], B)
    d.blob([(12.6, 27), (9.6, 16), (16, 6), (30, 2), (44, 6), (50, 16), (47, 27), (38, 24), (30, 22.4), (22, 24)], R, 1.5)
    for a, b, c in (((12, 23), (26, 16), (43, 5.4)), ((11, 17), (22, 11), (34, 3)), ((18, 24.4), (33, 19), (48.6, 12)), ((29, 23), (39, 21), (49, 18))):
        d.curve([a, b, c], 1.1)
    d.ell(31, 16, 3.8, 4.4, Y, 1.2); d.ell(31, 16, 1.6, 2, G)
    d.blob([(30, 11), (28.6, 4), (31.6, .4), (34, 4), (32.4, 11)], Y, 1)


def sable(d, z):
    shoulders(d, B, 56, 25, 6.4)
    d.poly([(22, 54), (30, 58), (24, 68), (17, 58)], R, 1.1); d.poly([(38, 54), (30, 58), (36, 68), (43, 58)], R, 1.1)
    d.poly([(30, 58), (24, 53), (23.4, 61)], Y, 1); d.poly([(30, 58), (36, 53), (37, 61)], Y, 1)
    head(d, 12, 16, 51.5, 5.6)
    d.poly([(16.6, 26), (16.6, 38), (19.4, 34), (20.6, 26)], B); d.poly([(43.4, 26), (43.4, 36), (41.6, 33), (40, 26)], B)
    eyes(d, 33, beaten=z, mood=1.4, ry=2.0)
    nose(d, 33.6, 39, 1.3); mouth(d, 'sneer', 31, 45.2, z)
    if not z:
        d.ell(37.8, 33, 5, 4.8, G); d.ell(37.8, 33, 4.2, 4.2, Y); d.ell(38.6, 33.2, 1.75, 2, B)
        for q in range(24):
            t = q * math.pi / 12; d.line([(37.8 + 4.9 * math.cos(t), 33 + 4.9 * math.sin(t)), (37.8 + 4.9 * math.cos(t + .27), 33 + 4.9 * math.sin(t + .27))], 1.1)
        d.curve([(41.6, 36), (45, 44), (43, 54)], .9, R)
        d.line([(34, 26.4), (43, 24.6)], 2)
        d.curve([(31, 42.6), (25, 43), (19, 40.8), (16.6, 36.6), (19.6, 36)], 1.6); d.curve([(31.4, 42.4), (38, 42.4), (45, 39.4), (47, 35), (44, 34.6)], 1.6)
    else: d.curve([(31, 42), (24, 43), (19, 49)], 1.6); d.curve([(31, 42), (38, 41), (41, 37), (46, 39)], 1.6)
    d.poly([(29, 50), (33.4, 50), (31.4, 57.6)], B)
    d.poly([(17.4, 25), (16, 1), (44.6, -1), (43, 25)], B); d.blob([(9, 25), (18, 27), (30, 28), (43, 26.6), (52, 23.6), (50, 21), (30, 24), (10, 22)], B, 1.2)
    d.poly([(17.4, 22.6), (17, 16), (43.8, 15), (43.3, 22)], R)
    d.line([(22, 3), (22.6, 13)], 1.2, DK)


CAST = [flick, dusty, nikos, hana, amun, sigrun, lupe, ravi, sable]
NAMES = ['FLICK', 'DUSTY', 'NIKOS', 'HANA', 'AMUN', 'SIGRUN', 'LUPE', 'RAVI', 'SABLE']
_c = {}


def canvas(i, beaten=False, bg=G):
    d = Ink(bg)
    CAST[i](d, beaten)
    if beaten:
        bruises(d); stars(d)
    return d.im


_src = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]
_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build', 'cache')


def face(i, beaten=False, w=56, h=44, box=None, bg=G):
    k = (i, beaten, w, h, box, bg)
    if k not in _c:                              # (kept on disk until this file changes)
        fn = os.path.join(_dir, 'face_%s_%s.npy' % (_src, hashlib.md5(repr(k).encode()).hexdigest()[:10]))
        if os.path.exists(fn):
            _c[k] = np.load(fn); return _c[k]
        im = canvas(i, beaten, bg)
        if box: im = im.crop(tuple(int(v * K) for v in box))
        _c[k] = reduce(im, w, h)
        os.makedirs(_dir, exist_ok=True); np.save(fn, _c[k])
    return _c[k]


PAL = [np.array([(0x30, 0xD2, 0), (0xC1, 0xE5, 0), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)], np.uint8),
       np.array([(0xBF, 0xC8, 0xAD), (0x41, 0xAF, 0x71), (0xC8, 0x4E, 0xF0), (0xD4, 0x7F, 0)], np.uint8)]


def png(a, fn, css=0, k=4):
    im = Image.fromarray(PAL[css][a]); im.resize((a.shape[1] * k, int(a.shape[0] * k * 1.5)), Image.NEAREST).save(fn)


if __name__ == '__main__':
    rows = [np.hstack([np.hstack([face(i, z), np.full((44, 2), 2, np.uint8)]) for i in range(9)]) for z in (False, True)]
    png(np.vstack([rows[0], np.full((2, rows[0].shape[1]), 2, np.uint8), rows[1]]), sys.argv[1], k=3)
