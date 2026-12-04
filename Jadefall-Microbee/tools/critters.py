"""critters.py - every creature, item and prop at the Microbee's resolution.
Sizes follow the VZ originals (1 unit = 2.5 x 4 pixels), so the game's boxes still fit.
Each is drawn facing right; the game makes the left-facing copies."""
import math
from gfx import *


def snake(k):
    s = Spr(40, 24); s.pen = LIME
    if k < 2:
        s.curve([(1, 21.4), (7, 19), (13, 21.6), (19, 19), (25, 21.4), (29, 20.4)], 1.6, w2=4.2)
        s.curve([(28, 20.4), (21, 16), (12, 17.4), (9, 14.6), (14, 12.6), (20, 14)], 4.4, w2=4.4)
        s.curve([(19, 14), (24, 14.5), (25.6, 9.6), (22, 6.4)], 4.4, w2=3.6)
        s.ell(18.6, 1.8, 29.4, 8.2)
        s.rect(24, 3, 26, 5, 0); s.line([(23, 7), (29, 6.4)], .7, 0)
        for x, y in ((6, 20), (12, 20.6), (18, 20), (24, 20.6), (13, 16.4), (18, 16), (23, 17.6)):
            s.line([(x - .6, y - 1), (x + .6, y + 1)], .9, 0)
        if k: s.pen = SALMON; s.line([(29.4, 5.4), (33, 5), (35, 3.6)], .9); s.line([(33, 5), (35, 6.6)], .9)
    else:
        s.curve([(1, 21.4), (7, 19), (13, 21.6), (18, 19.4)], 1.6, w2=4.2)
        s.curve([(18, 19.6), (12, 15), (17, 11), (24, 12.4), (29, 8)], 4.6, w2=4)
        s.poly([(26, 2.6), (34, .6), (38.6, 3.4), (34, 5), (30, 7.4), (36, 8.4), (37.6, 11), (31, 12), (26, 9.6)])
        s.rect(30, 3, 32, 4, 0)
        for x in (35, 33): s.rect(x, 4, x + 1, 7)
        s.pen = SALMON; s.line([(31, 8), (39, 7)], .9)
        for x, y in ((8, 20), (14, 20.4), (15, 14.4), (20, 12), (25, 11)): s.line([(x - .6, y - 1), (x + .6, y + 1)], .9, 0)
    return s


def croc(k):
    s = Spr(48, 24); s.pen = LIME
    up = (0, 3.4, 8)[k]
    s.poly([(0, 13), (6, 11), (12, 8.4), (24, 7.4), (28, 10), (28, 19), (8, 19), (3, 15.4)])
    s.poly([(24, 13), (41, 14), (43, 16.4), (41, 18.6), (24, 19)])                       # lower jaw
    a = up
    s.poly([(22, 13), (23, 6.4 - a * .3), (27, 6.2 - a * .4), (33, 9.4 - a * .9), (41, 10 - a), (42.4, 12 - a), (40, 13.4 - a * .9), (27, 13.6)])
    s.ell(22.6, 3.6 - a * .2, 28.4, 9 - a * .3); s.rect(25, 5, 27, 6, 0)
    s.line([(22, 13.8), (30, 13.6 - a * .2), (41, 13.8 - a * .9)], .9, 0)
    for x in range(4, 23, 4): s.poly([(x, 9.4 - (x > 6) * .8), (x + 1.8, 5.6), (x + 3.6, 8.6)])
    for x in range(8, 24, 4):
        s.rect(x, 12, x + 2, 13, 0); s.rect(x + 2, 15, x + 4, 16, 0)
    for x in (30, 34, 38):
        t = (41 - x) / 14 * 0
        s.poly([(x, 14.2), (x + 1.2, 11.6 if k else 12.6), (x + 2.2, 14.2)])
        if k: s.poly([(x, 13.4 - a * .7), (x + 1, 16 - a * .7), (x + 2, 13.4 - a * .75)])
    for x in (9, 21): s.line([(x, 18), (x - 1, 21.6), (x + 2.6, 22)], 2.8)
    return s


def bat(k):
    s = Spr(24, 20); s.pen = PINK
    if k == 0:
        s.line([(10, 1), (10, 4)], 1); s.line([(13, 1), (13, 4)], 1)
        s.poly([(8, 3), (15, 3), (18, 10), (13.6, 15), (11.5, 13.4), (9.4, 15), (5, 10)])
        s.line([(11.5, 4), (11.5, 13)], .9, 0); s.line([(9, 5), (8, 11)], .8, 0); s.line([(14, 5), (15, 11)], .8, 0)
        s.ell(8.6, 12, 14.6, 18); s.rect(10, 14, 11, 16, 0); s.rect(13, 14, 14, 16, 0); s.px(9, 18); s.px(14, 18)
    else:
        u = k == 1
        s.ell(8.4, 6, 14.8, 15); s.poly([(8.6, 8), (9, 3.6), (11, 6.4)]); s.poly([(12.4, 6.4), (14.4, 3.6), (14.8, 8)])
        for d in (-1, 1):
            c = 11.6
            if u: w = [(c + d * 2, 9), (c + d * 7, 2), (c + d * 11.6, .6), (c + d * 10.4, 7), (c + d * 8, 6.6), (c + d * 6.6, 10.4), (c + d * 4.6, 9.8), (c + d * 2, 13)]
            else: w = [(c + d * 2, 7), (c + d * 7, 7), (c + d * 11.6, 12), (c + d * 11, 18), (c + d * 8.4, 14.6), (c + d * 6.6, 17), (c + d * 4.6, 13), (c + d * 2, 13)]
            s.poly(w)
            s.line([w[0], w[2]], .7, 0)
        s.rect(10, 8, 11, 10, 0); s.rect(13, 8, 14, 10, 0); s.px(11, 12, 0); s.px(12, 12, 0)
    return s


def monkey(k):
    s = Spr(24, 36); s.pen = BROWN
    s.curve([(6, 30), (1.4, 28), (2, 22), (5, 21)], 1.8)
    s.ell(5, 14, 15.6, 30.6); s.line([(7, 27), (4.4, 32), (9, 34)], 3.6); s.line([(13, 27), (15.4, 32), (18.6, 34)], 3.6)
    s.line([(8, 19.6), (7, 25)], .9, 0); s.line([(13.4, 19), (13.6, 25)], .9, 0); s.line([(7.6, 26), (13, 26)], .9, 0)
    if k: s.line([(13, 18), (19, 12), (20.6, 6)], 4.4, 0); s.line([(13, 18), (19, 12), (20.6, 6)], 2.8); s.ell(18, 1, 23.4, 6.4)
    else: s.line([(13, 19), (18, 22), (15.4, 26.4)], 4.2, 0); s.line([(13, 19), (18, 22), (15.4, 26.4)], 2.8)
    s.pen = YELLOW
    s.ell(2.2, 4, 7, 10); s.ell(15.6, 4, 20, 10); s.ell(4.4, 1, 17.8, 16)
    s.line([(6.6, 6.4), (10.8, 4), (15.6, 6.2)], .9, 0); s.line([(6.6, 6.4), (6.6, 11.6), (9, 14.8)], .9, 0)
    s.rect(9, 7, 11, 10, 0); s.rect(13, 7, 15, 10, 0); s.line([(10, 12.4), (14.6, 12.4)], 1.8 if k else 1, 0)
    return s


def nut(k=0):
    s = Spr(16, 12); s.pen = YELLOW; s.ell(.6, 1, 9.6, 10.4); s.px(3, 3, 0); s.px(6, 3, 0); s.px(4, 5, 0); s.line([(2, 8), (7, 8.4)], .6, 0)
    return s


def fish(k):
    s = Spr(24, 20); s.pen = CYAN
    if k == 0:      # leaping up
        s.poly([(12, 0), (17.6, 5), (18, 11), (13.6, 15), (10.4, 15), (6.6, 10), (8, 4)])
        s.poly([(12, 13), (18, 18.6), (12.4, 17), (6.6, 19.4)])
        s.rect(10, 4, 12, 6, 0); s.line([(8, 8.4), (16, 7.6)], .7, 0); s.line([(9, 11.6), (15.4, 11)], .7, 0)
        s.poly([(17.6, 7), (21.6, 9), (17.4, 11.4)])
    else:           # coming down
        s.poly([(12, 19.4), (17.6, 15), (18, 9), (13.6, 5), (10.4, 5), (6.6, 10), (8, 15.6)])
        s.poly([(12, 7), (18, 1), (12.4, 3), (6.6, .6)])
        s.rect(10, 14, 12, 16, 0); s.line([(8, 11.4), (16, 12.2)], .7, 0); s.line([(9, 8.4), (15.4, 9)], .7, 0)
        s.poly([(17.6, 12.6), (21.6, 10.6), (17.4, 8.4)])
    return s


def spider(k):
    s = Spr(24, 20); s.pen = SALMON
    for d in (-1, 1):
        for n, (ya, yb) in enumerate(((4.4, 2), (7, 7.4), (10, 13), (13, 18.4))):
            j = (-1) ** (n + k) * 1.0
            s.line([(11.6 + d * 2, 8.6 + n), (11.6 + d * 7.4, ya + j), (11.6 + d * 10.6, yb + j)], 1.1)
    s.ell(7.4, 1.4, 15.8, 10.8); s.ell(8.6, 9.4, 14.8, 15.2)
    s.line([(11.5, 3), (11.5, 8)], 1.2, 0); s.line([(9.6, 5.4), (13.6, 5.4)], 1, 0)
    s.px(10, 12, 0); s.px(13, 12, 0); s.px(10, 15); s.px(13, 15)
    return s


def scorp(k):
    s = Spr(24, 20); s.pen = SALMON
    s.ell(4, 10.6, 17, 17.2)
    for x in (7, 10, 13): s.line([(x, 11), (x, 16.4)], .7, 0)
    s.curve([(6, 13), (1.6, 10), (2.4, 4.6), (7, 2.4), (10.4, 4.4)], 2.8, w2=2); s.poly([(9, 3), (13, 5.6), (9.4, 7.4)])
    s.line([(2.2, 8), (4, 8.6)], .7, 0); s.line([(4, 3.4), (5.4, 5)], .7, 0)
    s.line([(16, 13), (19, 10.4 - k)], 1.8); s.ell(17.6, 6 - k, 23.4, 11.4 - k); s.line([(20.4, 8.6 - k), (23.6, 7 - k)], 1.4, 0)
    for n, x in enumerate((6, 9.6, 13.2, 16)): s.line([(x, 16), (x + (1.8 if (n + k) & 1 else -1.2), 19.2)], 1.1)
    s.px(16, 12, 0)
    return s


def bird(k):
    s = Spr(24, 16); s.pen = CYAN
    if k == 0:
        s.ell(3, 5, 15, 13); s.ell(10.4, 1, 17, 7.6); s.poly([(5, 8), (0, 12), (1, 14), (8, 12)])
        s.line([(5, 9), (11, 10)], .8, 0); s.px(14, 3, 0); s.pen = YELLOW; s.poly([(16.6, 3.4), (20, 5), (16.6, 6)])
        s.line([(8, 12), (8, 15)], .8); s.line([(11, 12), (11, 15)], .8)
    else:
        s.ell(5, 7, 16, 12.6); s.ell(13, 4.6, 19, 10.4); s.poly([(7, 8), (1, 8), (1.6, 11.4)])
        s.poly([(7, 8), (2.4, .6), (9, 3), (13, 8)]); s.poly([(12, 8), (14.4, .4), (17, 1), (15, 8)]); s.px(16, 6, 0)
        s.pen = YELLOW; s.poly([(18.6, 6.6), (21.6, 8), (18.6, 9)])
    return s


def fly(k):
    s = Spr(8, 8); s.pen = YELLOW
    if k: s.px(2, 4)
    else: s.rect(2, 1, 4, 5); s.rect(1, 2, 5, 4)
    return s


def idol():
    s = Spr(24, 24); s.pen = YELLOW
    s.poly([(5, 1), (15, 1), (16.6, 4), (15, 9), (5, 9), (3.4, 4)]); s.rect(6, 4, 8, 6, 0); s.rect(12, 4, 14, 6, 0); s.line([(8, 7.6), (12, 7.6)], .7, 0)
    s.poly([(5.6, 10), (14.4, 10), (16.4, 17), (3.6, 17)]); s.ell(8, 11.6, 12, 15.6, 0); s.px(9, 13); s.px(10, 13)
    s.line([(5, 11), (2.6, 14.6), (6, 16)], 1.8); s.line([(15, 11), (17.4, 14.6), (14, 16)], 1.8); s.rect(3, 18, 17, 22); s.line([(4, 20), (16, 20)], .7, 0)
    return s


def gem():
    s = Spr(24, 24); s.pen = LIME
    s.poly([(5, 4), (15, 4), (19, 9.4), (10, 20), (1, 9.4)]); s.line([(1.4, 9.4), (18.6, 9.4)], .8, 0)
    s.line([(5, 4), (7, 9.4), (10, 19)], .7, 0); s.line([(15, 4), (13, 9.4), (10, 19)], .7, 0); s.line([(7, 9.4), (10, 4.4), (13, 9.4)], .7, 0)
    s.pen = WHITE; s.px(20, 2); s.px(19, 3); s.px(21, 3); s.px(20, 4)
    return s


def mask():
    s = Spr(24, 24); s.pen = SALMON
    s.poly([(3, 5), (6, 1.4), (14, 1.4), (17, 5), (18, 11), (14.6, 18), (10, 22), (5.4, 18), (2, 11)])
    s.poly([(4.4, 8), (8.6, 9.4), (8, 12), (4.8, 11)], 0); s.poly([(15.6, 8), (11.4, 9.4), (12, 12), (15.2, 11)], 0)
    s.line([(10, 3), (10, 7)], 1, 0); s.line([(7, 3.4), (8, 6.4)], .8, 0); s.line([(13, 3.4), (12, 6.4)], .8, 0)
    s.ell(7, 15, 13, 18.6, 0); s.px(8, 15); s.px(11, 15); s.line([(10, 11), (9, 13.6), (11, 13.6)], .7, 0)
    return s


def coin():
    s = Spr(24, 24); s.pen = YELLOW
    s.ell(2, 3, 18, 19); s.ell(4, 5, 16, 17, 0); s.ell(5, 6, 15, 16); s.poly([(10, 7.4), (13, 11), (10, 14.6), (7, 11)], 0); s.px(9, 10); s.px(10, 11)
    return s


def stone():
    s = Spr(24, 24); s.pen = LIME
    for k in range(8):
        a = k * math.pi / 4
        s.poly([(10 + 10 * math.cos(a), 11 + 11 * math.sin(a)), (10 + 6 * math.cos(a + .36), 11 + 6.6 * math.sin(a + .36)), (10 + 6 * math.cos(a - .36), 11 + 6.6 * math.sin(a - .36))])
    s.ell(3.6, 4.4, 16.4, 17.6); s.ell(5.2, 6, 14.8, 16, 0); s.ell(6.2, 7, 13.8, 15); s.rect(8, 9, 9, 11, 0); s.rect(11, 9, 12, 11, 0); s.line([(8.4, 13), (11.6, 13)], .7, 0)
    return s


def page():
    s = Spr(24, 24); s.pen = WHITE
    s.poly([(3, 3), (15, 1), (18, 19), (6, 21)])
    for k in range(4): s.line([(6 + k * .55, 6 + k * 3.4), (13.6 + k * .55 - (k == 3) * 4, 4.8 + k * 3.4 + (k == 3) * .6)], .8, 0)
    return s


def lantern():
    s = Spr(24, 24); s.pen = YELLOW
    s.line([(5, 8), (6, 2), (14, 2), (15, 8)], 1); s.rect(5, 5, 15, 8); s.poly([(5, 9), (15, 9), (17, 14), (15, 19), (5, 19), (3, 14)])
    s.ell(7, 10.4, 13, 18, 0); s.poly([(10, 11), (12, 15), (10, 17.4), (8, 15)]); s.rect(4, 20, 16, 22)
    return s


def grapnel():
    s = Spr(24, 24); s.pen = WHITE
    s.line([(10, 5), (10, 17)], 1.8)
    for d in (-1, 1): s.curve([(10, 17), (10 + d * 5, 17), (10 + d * 8, 12), (10 + d * 8, 9)], 1.8, w2=1.2); s.poly([(10 + d * 5.6, 11), (10 + d * 8.4, 6.6), (10 + d * 9.6, 11)])
    s.ell(7.4, .6, 12.6, 5.8); s.ell(9, 2.2, 11, 4.2, 0); s.pen = YELLOW; s.curve([(10, 4), (16, 5), (17, 2), (21, 3)], 1)
    return s


def camp(k):
    s = Spr(24, 24); s.pen = YELLOW
    if k: s.curve([(10, 18), (4.6, 13), (7, 8), (9.4, 10), (10.4, 1.6), (15, 8), (14.4, 11), (17, 10), (16, 16), (10, 18)], 1); s.poly([(10, 18), (5, 13), (7, 8), (9.4, 10), (10.4, 2), (15, 8), (14.4, 11), (17, 10), (16, 16)])
    else: s.poly([(10, 18), (4, 14), (3.6, 8.6), (6.6, 11), (7, 4.4), (10.6, 7), (12, .6), (15.6, 9), (14.6, 12), (16.6, 13), (15, 17)])
    s.poly([(10, 17.6), (7.4, 14), (10, 9.4 + k), (12.8, 14)], 0); s.ell(9, 13.6, 11.6, 17.6)
    s.pen = BROWN; s.line([(2, 22), (17, 18)], 2.8); s.line([(3, 18), (18, 22)], 3.6, 0); s.line([(3, 18), (18, 22)], 2.8)
    return s


def lever(k):
    s = Spr(16, 24); s.pen = WHITE
    s.line([(5, 18), (1.6 if not k else 9, 3)], 1.9); x = 1.8 if not k else 8.8; s.ell(x - 1.8 + .3, 1, x + 2.4, 5)
    s.pen = GREY; s.poly([(1, 23), (2, 17), (9, 17), (10, 23)]); s.line([(3, 20.4), (8, 20.4)], .8, 0)
    return s


def sign():
    s = Spr(24, 24); s.pen = BROWN
    s.rect(9, 12, 12, 24); s.pen = YELLOW; s.poly([(1, 1), (17, 1), (20, 6.5), (17, 12), (1, 12)])
    s.line([(3, 4.4), (14, 4.4)], .9, 0); s.line([(3, 8.4), (10, 8.4)], .9, 0); s.px(12, 8, 0); s.px(14, 8, 0)
    return s


def plat():
    s = Spr(32, 12); s.pen = YELLOW
    s.rect(0, 0, 30, 6)
    for x in (9, 20): s.rect(x, 0, x + 1, 6, 0)
    s.line([(2, 3.4), (7, 3.4)], .7, 0); s.line([(12, 2.4), (17, 2.4)], .7, 0); s.line([(22, 4), (28, 4)], .7, 0)
    s.pen = BROWN; s.rect(3, 7, 6, 11); s.rect(24, 7, 27, 11); s.line([(6, 8.6), (24, 8.6)], 1.4)
    return s


def stal():
    s = Spr(16, 20); s.pen = GREY
    s.poly([(0, 0), (10, 0), (8, 6), (6.6, 12), (5, 18.4), (3.4, 12), (2, 6)]); s.line([(3, 1), (4, 8)], .9, 0); s.px(6, 4, 0); s.px(6, 6, 0)
    return s


def boulder(k):
    s = Spr(32, 32); s.pen = GREY; s.ox = -4
    s.ell(.5, 3.2, 28.5, 31.6)
    a = k * math.pi / 2
    for r, t, l in ((.55, .4, .5), (.7, 2.2, .4), (.3, 4.4, .6), (.75, 3.6, .3), (.72, 5.4, .4), (.2, 1.4, .3)):
        x, y = 14.5 + 13 * r * math.cos(t + a), 17.5 + 13 * r * math.sin(t + a)
        s.line([(x - 5 * l, y - 1.6), (x, y), (x + 1, y + 6 * l)], 1, 0)
    for n in range(7): s.line([(22 + n * .2, 25 - n), (24 - n * 1.6, 28.4 - n * .1)], .7, 0)
    s.ell(6, 7, 11, 11.6, 0); s.ell(6.9, 8, 11.4, 12.2)
    return s


def dart():
    s = Spr(16, 4); s.pen = WHITE; s.rect(0, 1, 11, 2); s.rect(10, 0, 13, 3); s.rect(0, 0, 3, 3); s.px(1, 1, 0)
    return s


def hook():
    s = Spr(16, 12); s.pen = YELLOW; s.ell(.4, .4, 9.6, 11.4); s.ell(2.6, 3, 7.4, 8.8, 0)
    return s


def bars():
    s = Spr(16, 80); s.pen = GREY
    for y in range(0, 80, 16): s.rect(1, y, 3, y + 16); s.rect(7, y, 9, y + 16); s.rect(0, y + 5, 10, y + 8); s.px(2, y + 6, 0); s.px(8, y + 6, 0)
    return s


def plate(k):
    s = Spr(16, 8); s.pen = GREY
    if k: s.rect(0, 6, 10, 8)
    else: s.rect(1, 2, 9, 4); s.rect(0, 5, 10, 8)
    return s


def drop():
    s = Spr(8, 8); s.pen = CYAN; s.poly([(2.4, 0), (4.6, 5), (2.5, 7.4), (.4, 5)])
    return s


def cart():
    s = Spr(32, 20); s.pen = YELLOW
    s.rect(0, 0, 30, 3); s.pen = GREY; s.poly([(1, 4), (29, 4), (26, 14), (4, 14)])
    for x in (8, 15, 22): s.line([(x, 4), (x, 14)], .8, 0)
    s.pen = YELLOW
    for x in (8, 22): s.ell(x - 4, 11, x + 4, 19.4, 0); s.ell(x - 3.4, 11.8, x + 3.4, 19); s.ell(x - 1, 14.2, x + 1, 16.6, 0)
    return s


LIST = [('snake0', lambda: snake(0)), ('snake1', lambda: snake(1)), ('snake2', lambda: snake(2)),
        ('croc0', lambda: croc(0)), ('croc1', lambda: croc(1)), ('croc2', lambda: croc(2)),
        ('bat0', lambda: bat(0)), ('bat1', lambda: bat(1)), ('bat2', lambda: bat(2)),
        ('monkey0', lambda: monkey(0)), ('monkey1', lambda: monkey(1)), ('nut', nut),
        ('fish0', lambda: fish(0)), ('fish1', lambda: fish(1)), ('spider0', lambda: spider(0)), ('spider1', lambda: spider(1)),
        ('scorp0', lambda: scorp(0)), ('scorp1', lambda: scorp(1)), ('bird0', lambda: bird(0)), ('bird1', lambda: bird(1)),
        ('fly0', lambda: fly(0)), ('fly1', lambda: fly(1)), ('idol', idol), ('gem', gem), ('mask', mask), ('coin', coin),
        ('stone', stone), ('page', page), ('lantern', lantern), ('grapnel', grapnel), ('camp0', lambda: camp(0)), ('camp1', lambda: camp(1)),
        ('lever0', lambda: lever(0)), ('lever1', lambda: lever(1)), ('sign', sign), ('plat', plat), ('stal', stal),
        ('boulder0', lambda: boulder(0)), ('boulder1', lambda: boulder(1)), ('dart', dart), ('hook', hook), ('bars', bars),
        ('plate0', lambda: plate(0)), ('plate1', lambda: plate(1)), ('drop', drop), ('cart', cart)]


def frames():
    return {n: f().done() for n, f in LIST}


if __name__ == '__main__':
    preview(frames(), '../build/preview/critters.png', 4, 8)
