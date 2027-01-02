"""The enemies: a fresh drawing for every picture of the film.  -> arrays of dots, 255 clear.  3 (red) is theirs alone."""
import numpy as np
from paint import *
S = 4                                                                                    # drawn four times too big, then brought down
def grid(w, h): y, x = np.mgrid[0:h * S, 0:w * S]; return (x + .5) / S, (y + .5) / S
def down(masks, w, h, cover=.42):
    """[(colour, mask)], later ones on top -> dots with a dark rim"""
    a = np.full((h, w), 255, np.uint8); any_ = np.zeros((h * S, w * S), bool)
    for c, m in masks: any_ |= m
    f = lambda m: m.reshape(h, S, w, S).mean((1, 3)); body = f(any_) > cover; best = np.zeros((h, w)); top = np.zeros((h * S, w * S), int) - 1
    for i, (c, m) in enumerate(masks): top[m] = i
    for i, (c, m) in enumerate(masks): v = f(top == i); k = body & (v > best); a[k] = c; best = np.maximum(best, v)
    a[(a == 255) & grow(a != 255)] = 2; return a
def darter(t, css=0):
    """a thin thing with a hinged tail, 18 x 8, swimming left"""
    x, y = grid(18, 8); hi = 0 if css else 1; bend = lambda u: np.clip((u - 6) / 10, 0, 1) ** 1.5 * 2.2 * np.sin(t * .9 - u * .25); c = 3.9 + bend(x); r = np.where(x < 7, 2.4 * np.sqrt(np.clip(1 - ((7 - x) / 6.4) ** 2, 0, 1)), 2.4 * np.clip(1 - (x - 7) / 8, .14, 1)); d = np.abs(y - c)
    body = (d < r) & (x > .8) & (x < 15.5); tail = (x > 13) & (x < 17.4) & (d < (x - 12.6) * .75); fin = (x > 7) & (x < 11) & (y < c - r + .6) & (y > c - r - (x - 6.6) * .5)
    return down([(3, tail | fin), (3, body), (hi, body & (y < c - r * .35)), (2, (np.hypot(x - 4.2, (y - c + .2) * 1.5) < 1.1))], 18, 8)
def jelly(t, css=0, fire=0):
    """a bell that opens and shuts, 14 x 11"""
    x, y = grid(14, 11); hi = 0 if css else 1; p = .5 + .5 * np.sin(t * .28); rx, ry = 4.6 + 1.6 * p, 5.6 - 1.2 * p; dx, dy = x - 7, y - 5.6; bell = ((dx / rx) ** 2 + (dy / ry) ** 2 < 1) & (dy < .4 + .5 * np.cos(dx * 2.2)); m = [(3, bell), (hi, bell & (((dx + 1) / rx) ** 2 + ((dy + .6) / ry) ** 2 > .62) & (dy < -.8))]
    legs = np.zeros(x.shape, bool)
    for k in (-3, -1, 1, 3): legs |= (np.abs(dx - k * (.75 + .35 * p) - .9 * np.sin(y * .9 - t * .3 + k)) < .5) & (dy > 0) & (y < 10.4 - abs(k) * .4)
    core = np.hypot(dx, (dy + 1.7) * 1.4) < (2.4 if fire else 1.2); return down([(hi, legs)] + m + [(hi if fire else 2, core)], 14, 11, .36)
def manta(t, css=0, fire=0):
    """a ray seen from the front and a little above, 38 x 24: the wings beat, it banks"""
    x, y = grid(38, 24); hi = 0 if css else 1; b = np.sin(t * .2); bank = .11 * np.sin(t * .07); dx, dy0 = x - 19, y - 12; dy = dy0 - dx * bank; u = np.abs(dx) / 18.; wing = -b * 5.6 * u ** 1.6 + 1.4 * np.sin(u * 5 - t * .2) * u; th = np.clip(1 - u, 0, 1) ** .75 * 5.2 + .25; d = dy - wing
    w = (np.abs(d) < th * np.where(d > 0, .8, 1)) & (u < 1); rib = w & (np.abs(((u * 18) + 1.2) % 4 - 2) < .55) & (u > .22) & (d > -th * .35); lit = w & (d < -th * .38); belly = w & (d > th * .35) & ~rib
    horn = (np.abs(np.abs(dx) - 3.6 - (dy - 3) * .22) < .8) & (dy > 2) & (dy < 7); maw = (np.hypot(dx / 3.3, (dy - 1.6) / 1.9) < 1); eye = np.hypot(np.abs(dx) - 4.9, (dy + .9) * 1.4) < 1.15; glow = np.hypot(dx / 2, (dy - 1.6) / 1.1) < 1
    return down([(3, w), (hi, lit), (2, rib), (3, horn), (2, maw), (hi if fire else 3, glow), (2, eye)], 38, 24, .4)
# ---------------------------------------------------------------- the other miles' own.  Same sizes: 18 x 8, 14 x 11, 38 x (18 rows)
def art(*m, w, h, cover=.42): return down(list(m), w, h, cover)
def mask3(x, y, cx, cy, r, w=1.5): return np.hypot(x - cx, (y - cy) * w) < r
def cutlass(t, css=0):
    """two: a thing like a knife, that shivers"""
    x, y = grid(18, 8); hi = 0 if css else 1; c = 4 + .9 * np.sin(t * .8 + x * .5) * np.clip((x - 5) / 10, 0, 1); d = np.abs(y - c); r = np.clip((x - .6) / 7, 0, 1) * 1.9 * np.clip((17.5 - x) / 6, .35, 1) + .3; b = (d < r) & (x > .6) & (x < 17); f = (x > 9) & (x < 13) & (y < c) & (c - y < 1.4 + (x - 9) * .65); tail = (x > 14.6) & (x < 17.6) & (d < (x - 13.8) * .95); return art((3, f | tail), (3, b), (hi, b & (np.abs(y - c + .3) < .55) & (x < 13)), (2, mask3(x, y, 5.6, 3.6, .9)), w=18, h=8)
def mine(t, css=0, fire=0):
    """two: a mine on its own business"""
    x, y = grid(14, 11); hi = 0 if css else 1; dx, dy = x - 7, (y - 5.5) * 1.45; q = np.arctan2(dy, dx) - t * .05; r = np.hypot(dx, dy); b = r < 4.4; sp = (r < 7.2) & (np.abs(np.sin(q * 4)) * r < .95); return art((3, sp), (3, b), (hi, mask3(x, y, 5.6, 4.4, 1.7)), (hi if fire else 2, r < (2.6 if fire else 1.)), w=14, h=11)
def gunboat(t, css=0, fire=0):
    """two: what is left of a gunboat, walking the water with its screws"""
    x, y = grid(38, 18); hi = 0 if css else 1; ro = .5 * np.sin(t * .11); y = y - ro - (x - 19) * .03 * np.sin(t * .08); b = (np.abs(x - 19) < 17 - np.clip(y - 9, 0, 9) * 1.5) & (y > 8) & (y < 14.5); deck = b & (y < 9.8); tw = (x > 15) & (x < 27) & (y > 4) & (y <= 8); br = (x > 17) & (x < 23) & (y > 1.6) & (y <= 4); gun = (x > 2) & (x < 12) & (np.abs(y - 6.2 - (x - 10) * .12) < .8); tur = mask3(x, y, 11.5, 7.6, 3.2, 1.2) & (y < 8.6); port = b & (np.abs(y - 11.7) < .9) & (np.abs((x % 6) - 3) < 1.); scr = (np.abs(x - 36.2) < .8 + .5 * np.sin(t * 1.1)) & (np.abs(y - 11) < 1 + 3 * abs(np.sin(t * .9))); return art((3, scr), (3, b), (3, tw), (3, br), (hi, deck), (3, tur), (3, gun), (hi, port), (2, tw & (np.abs(y - 6) < .8) & (x % 4 < 2)), (hi, mask3(x, y, 2.6, 5.2, 2.6 if fire else .8)), w=38, h=18)
def cinder(t, css=0):
    """three: a hot fish, all fin"""
    x, y = grid(18, 8); hi = 0 if css else 1; f = np.sin(t * .9); c = 4; b = ((x - 7) / 6) ** 2 + ((y - c) / 2.5) ** 2 < 1; tail = (x > 12) & (x < 17.6) & (np.abs(y - c - f * (x - 12) * .3) < .5 + (x - 12) * .5) & ~((x > 15) & (np.abs(y - c - f) < .7)); fin = (x > 5) & (x < 12) & (np.abs(np.abs(y - c) - 2.6) < .9 + .5 * f) & ((x * 1.3).astype(int) % 2 == 0); return art((3, fin | tail), (3, b), (hi, b & (y < c - .3) & (x > 5) & (((x - 7) / 5) ** 2 + ((y - c) / 1.9) ** 2 < 1)), (2, mask3(x, y, 3.8, 3.7, 1.)), w=18, h=8)
def crablet(t, css=0, fire=0):
    """three: a vent crab, swimming"""
    x, y = grid(14, 11); hi = 0 if css else 1; f = np.sin(t * .5); b = ((x - 7) / 4.6) ** 2 + ((y - 5.4) / 2.9) ** 2 < 1; leg = np.zeros(x.shape, bool)
    for k in (-1, 1):
        for j in range(3): leg |= (np.abs(y - 6 - j * 1.1 - np.abs(x - 7) * (.2 + .18 * f * (-1) ** j)) < .45) & ((x - 7) * k > 3) & (np.abs(x - 7) < 6.6)
    cl = mask3(x, y, 2.4, 2.4 - .5 * f, 1.9, 1.2) | mask3(x, y, 11.6, 2.4 + .5 * f, 1.9, 1.2); return art((3, leg | cl), (3, b), (hi, b & (y < 4.6)), (hi if fire else 2, mask3(x, y, 5.2, 5.4, 1.5 if fire else .9) | mask3(x, y, 8.8, 5.4, 1.5 if fire else .9)), w=14, h=11)
def salamander(t, css=0, fire=0):
    """three: long, and folded over itself"""
    x, y = grid(38, 18); hi = 0 if css else 1; q = t * .21; c = 9 + 5 * np.sin(x * .27 + q) * np.clip((x - 5) / 9, 0, 1); r = 3.4 * np.clip((37.5 - x) / 22, 0, 1) ** .6 * np.clip((x - 1) / 4, 0, 1) ** .5 + .2; sl = 1 / np.sqrt(1 + (1.35 * np.cos(x * .27 + q)) ** 2); d = (y - c) * sl; b = np.abs(d) < r; fr = (np.abs(d + r + .6) < 1.1) & (x % 3.2 < 1.7) & (x > 8) & (x < 33); hd = ((x - 5.5) / 5) ** 2 + ((y - c) / 3.6) ** 2 < 1; mo = (x < 6) & (np.abs(y - c - 1.2) < (1.5 if fire else .5)); return art((3, fr), (3, b), (hi, b & (d < -r * .3)), (2, b & (x % 5 < .9) & (x > 11)), (3, hd), (hi, hd & (y < c - 1.6)), (hi if fire else 2, mo & hd), (2, mask3(x, y, 6.6, 0, 1.) | (np.hypot(x - 6.8, y - c + 1) < 1)), w=38, h=18)
def dart(t, css=1):
    """four: a splinter, spinning on its length"""
    x, y = grid(18, 8); hi = 0 if css else 1; r = 3.1 * np.where(x < 6, (x - .4) / 5.6, (17.6 - x) / 11.6); d = y - 4; b = np.abs(d) < r; e = r * np.sin(t * .55); e2 = r * np.sin(t * .55 + 2.1); return art((3, b), (hi, b & (d > min(1, 1) * np.minimum(e, e2)) & (d < np.maximum(e, e2) * .8)), (2, b & (np.abs(d - e) < .35)), w=18, h=8)
def nautilus(t, css=1, fire=0):
    """four: a shell of glass"""
    x, y = grid(14, 11); hi = 0 if css else 1; dx, dy = x - 8, (y - 4.9) * 1.35; r = np.hypot(dx, dy); q = np.arctan2(dy, dx); sp = r < 5.3; ln = np.abs(((np.log(r + .3) * 2.6 + q / (2 * np.pi) + .02 * t) % 1) - .5) < .13; arms = np.zeros(x.shape, bool)
    for k in range(4): arms |= (np.abs(y - 6 - k * 1. - .8 * np.sin(x * .9 + t * .3 + k)) < .42) & (x < 4.6) & (x > .5)
    return art((hi, arms), (3, sp), (hi, sp & ln & (r > 1)), (2, mask3(x, y, 4.6, 5.2, 1.1)), (hi if fire else 3, mask3(x, y, 8, 4.9, 2.2 if fire else .7)), w=14, h=11)
def star(t, css=1, fire=0):
    """four: a star of blades"""
    x, y = grid(38, 18); hi = 0 if css else 1; dx, dy = (x - 19) / 1.32, (y - 9) * 1.5; r = np.hypot(dx, dy); q = np.arctan2(dy, dx) - t * .055; n = 7; u = (q * n / (2 * np.pi)) % 1; rr = 5 + 8.6 * np.abs(1 - 2 * u) ** 1.3; b = r < rr; return art((3, b), (hi, b & (u < .5) & (r > 4)), (2, b & (np.abs(u - .5) < .05)), (2, r < 4.6), (3, r < 3.7), (hi, r < (3 if fire else 1.5)), w=38, h=18)
def bit(t, css=0):
    """five: a drill that has got loose"""
    x, y = grid(18, 8); hi = 0 if css else 1; r = np.where(x < 9, x * .36, 2.7); d = y - 4; b = (np.abs(d) < r) & (x < 13.5) & (x > .4); th = b & (x < 9) & ((x - d * .8 + t * .9) % 3.2 < 1.3); box = b & (x > 9.4) & (d < -.6); jet = (x > 13.4) & (x < 15.4 + 2 * (t % 2)) & (np.abs(d) < 1.3); return art((hi, jet), (3, b), (hi, th | box), (2, b & (np.abs(x - 9.2) < .5)), w=18, h=8)
def rotor(t, css=0, fire=0):
    """five: a wheel that hunts"""
    x, y = grid(14, 11); hi = 0 if css else 1; dx, dy = x - 7, (y - 5.5) * 1.4; r = np.hypot(dx, dy); q = np.arctan2(dy, dx) - t * .22; b = r < 5 + 1.7 * (np.cos(q * 6) > 0); return art((3, b), (hi, b & (np.abs(r - 4.3) < .6)), (2, (r < 3.6) & (np.abs(np.sin(q * 1.5)) * r > .8)), (hi if fire else 3, r < (2.6 if fire else 1.5)), w=14, h=11)
def crane(t, css=0, fire=0):
    """five: a grab, come down from its rail"""
    x, y = grid(38, 18); hi = 0 if css else 1; o = .5 + .5 * np.sin(t * .16); b = (np.abs(x - 19) < 9) & (y > 1) & (y < 6.6); tr = (np.abs(np.abs(x - 19) - 11) < 2.6) & (np.abs(y - 3) < 1.9); jaw = np.zeros(x.shape, bool); inn = jaw.copy()
    for k in (-1, 1): u = (x - 19) * k; c = 3 + (y - 6) * (1.1 + .7 * o) - np.clip(y - 11, 0, 9) * (1.4 + .5 * o); jaw |= (np.abs(u - c) < 2.5 - np.clip(y - 12, 0, 6) * .28) & (y > 6) & (y < 17.4); inn |= (np.abs(u - c - 1.2) < .7) & (y > 6.5) & (y < 14)
    return art((3, jaw), (hi, inn), (3, b), (hi, b & (y < 2.4)), (3, tr), (2, mask3(x, y, 8, 3, 1) | mask3(x, y, 30, 3, 1)), (2, mask3(x, y, 19, 4.6, 3.2, 1.4)), (hi if fire else 3, mask3(x, y, 19, 4.6, 2.4 if fire else 1.7, 1.4)), w=38, h=18)
def larva(t, css=0):
    """six: a small one of its own"""
    x, y = grid(18, 8); hi = 0 if css else 1; c = 4 + 1.5 * np.sin(x * .62 - t * .8) * np.clip((x - 4) / 8, 0, 1); d = np.abs(y - c); hd = mask3(x, y, 4.4, 4, 3.9, 1.25); b = (d < 1.5 * np.clip((18 - x) / 10, .2, 1)) & (x > 5); return art((3, b), (hi, b & ((x + t * .5) % 4 < 1.2)), (hi, hd), (3, mask3(x, y, 3.7, 4, 2.5, 1.25)), (2, mask3(x, y, 3.3, 4, 1.1)), w=18, h=8)
def skull(t, css=0, fire=0):
    """six: it was somebody's"""
    x, y = grid(14, 11); hi = 0 if css else 1; o = 1.1 + 1. * np.sin(t * .24); top = ((x - 7.4) / 5.6) ** 2 + ((y - 4) / 3.7) ** 2 < 1; jw = (np.abs(x - 6) < 3.6) & (y > 7.2 + o * .5) & (y < 9 + o * .8); ey = mask3(x, y, 4.6, 4.2, 1.6, 1.2) | mask3(x, y, 9.2, 4.2, 1.6, 1.2); gl = mask3(x, y, 4.6, 4.2, .9, 1.2) | mask3(x, y, 9.2, 4.2, .9, 1.2); return art((3, jw), (3, top), (hi, top & (y < 2.4)), (2, ey), (hi if fire else 3, gl), (2, top & (y > 6.4) & (x.astype(int) % 2 == 0)), w=14, h=11)
def squid(t, css=0, fire=0):
    """six: a hunter, 38 x 18, its point ahead and its arms trailing.  Everything hangs on the one middle line c, eye and light too, and no arm is ever thinner than a dot: nothing
    breaks up from one drawing to the next (until 0.17 the eye stood still while the body swam, and the arms came apart)"""
    x, y = grid(38, 18); hi = 0 if css else 1; c = 9 + round(.9 * np.sin(t * .09)); p = np.sin(t * .18); d = y - c
    r = np.where(x < 14, 4.7 * np.clip((x - .6) / 13.4, 0, 1) ** .55, 4.7 - .22 * (x - 14)) + .35 * p; hull = (np.abs(d) < r) & (x > .6) & (x < 21); fin = (x > 2.5) & (x < 12) & (np.abs(d) < 1 + (x - 2.5) * .78 + .5 * p) & (np.abs(d) < 7.6)
    arms = np.zeros(x.shape, bool); u = np.clip((x - 19) / 18, 0, 1)
    for k in (-2, -1, 0, 1, 2): arms |= (np.abs(d - k * (1.7 + (1.5 + .35 * p) * u) - 1.1 * u * np.sin(x * .3 - t * .26 + k * .5)) < 1. - .25 * u) & (x > 18) & (x < (37.4 if k % 2 == 0 else 33.4))
    e = np.hypot(x - 17, d); return art((3, arms), (3, fin), (3, hull), (hi, hull & (d < -r * .42) & (x > 4) & (x < 14)), (2, e < 3.2), (hi, e < 2.5), (3 if fire else 2, e < 1.25), w=38, h=18)
# ---------------------------------------------------------------- those that turn up in more than one mile
def ribbon(t, css=0):
    """an eel: nothing but a wave going by"""
    x, y = grid(18, 8); hi = 0 if css else 1; c = 4 + 2.1 * np.sin(x * .55 - t * .7) * np.clip((x + 1) / 7, .25, 1); r = 1.35 * np.clip((18.5 - x) / 9, .35, 1) + .5 * (x < 4.5); b = (np.abs(y - c) * .82 < r) & (x > .5) & (x < 17.6); return art((3, b), (hi, b & (y < c - .2) & (x > 3.6)), (2, mask3(x, y, 2.6, 4 + 2.1 * np.sin(1.4 - t * .7) * .5, .8)), w=18, h=8)
def krill(t, css=0):
    """a shrimp that swims by snapping its tail"""
    x, y = grid(18, 8); hi = 0 if css else 1; f = .5 + .5 * np.sin(t * .8); c = 3 + np.clip((x - 7) / 8, 0, 1) ** 2 * (4 * f - .6); d = np.abs(y - c); b = (d < 2 * np.clip((17 - x) / 8, .3, 1)) & (x > 3) & (x < 15.5); ring = b & (x > 7) & (x % 2.6 < .9); fan = (x > 14) & (x < 17.7) & (d < (x - 12.8) * .5); leg = (y > c + 1) & (y < 7.4) & (x > 5) & (x < 12) & ((x + y * .5 + t * .7) % 2.4 < .9); feel = (np.abs(y - 2.2 + (4 - x) * .45) < .45) & (x < 4.4) & (x > .4); return art((hi, leg | feel), (3, b | fan), (2, ring), (hi, b & (y < c - .7) & (x < 8)), (2, mask3(x, y, 4.6, 3, .9)), w=18, h=8, cover=.36)
def torpedo(t, css=0):
    """somebody aimed it long ago"""
    x, y = grid(18, 8); hi = 0 if css else 1; d = np.abs(y - 4); r = np.where(x < 4, 2.5 * np.sqrt(np.clip(1 - ((4 - x) / 3.6) ** 2, 0, 1)), np.where(x > 12, 2.5 - (x - 12) * .55, 2.5)); b = (d < r) & (x > .4) & (x < 15); fin = (x > 12.4) & (x < 15.4) & (d < 3.6); s = np.abs(np.sin(t * 1.1)) * 3 + .5; screw = (np.abs(x - 16.6) < .8) & (d < s); return art((3, fin), (hi, screw), (3, b), (hi, b & (x > 5) & (x < 11) & (y < 3.4)), (hi, b & (x < 2.6)), (2, b & (np.abs(x - 4.6) < .5)), w=18, h=8)
def comet(t, css=1):
    """a head of light, and what it leaves behind"""
    x, y = grid(18, 8); hi = 0 if css else 1; tail = (np.abs(y - 4 - .9 * np.sin(x * .9 + t * .8)) < 2.4 * np.clip((18 - x) / 14, 0, 1)) & (x > 4) & ((x * 1.1 - t * .9 + (y > 4) * 1.6) % 4.2 < 2.7); hd = mask3(x, y, 4.2, 4, 3.8, 1.05); return art((3, tail), (3, hd), (hi, mask3(x, y, 4.2, 4, 2.7, 1.05)), (2, mask3(x, y, 4.2, 4, 1.2 + .4 * np.sin(t * .6), 1.05)), w=18, h=8)
def puffer(t, css=0, fire=0):
    """a round fish; angry, it is all spines"""
    x, y = grid(14, 11); hi = 0 if css else 1; q = 1. if fire else .5 + .5 * np.sin(t * .16); r = 3.4 + 1.1 * q; dx, dy = x - 6.6, (y - 5.5) * 1.12; a = np.arctan2(dy, dx); z = np.hypot(dx, dy); sp = (z < r + 1.6 * q) & (np.cos(a * 9) > .45); tail = (x > 10) & (x < 13.7) & (np.abs(y - 5.5 - .8 * np.sin(t * .7)) < (x - 9.4) * .55); return art((3, sp | tail), (3, z < r), (hi, (z < r - .2) & (dy > r * .25)), (hi if fire else 2, mask3(x, y, 4.4, 4.4, 1.35)), (2, mask3(x, y, 4., 4.4, .7)), (2, (np.abs(y - 6.7) < .4) & (x > 2.6) & (x < 5)), w=14, h=11)
def angler(t, css=0, fire=0):
    """mostly mouth; the light is not for you to see by"""
    x, y = grid(14, 11); hi = 0 if css else 1; o = 1.6 if fire else .5 + .5 * np.sin(t * .2); b = ((x - 8) / 4.9) ** 2 + ((y - 6.6) / 3.7) ** 2 < 1; maw = (x < 7.6) & (np.abs(y - 7) < .5 + (7.6 - x) * .3 * o); teeth = maw & (x % 1.8 < .7) & (np.abs(y - 7) > (7.6 - x) * .3 * o - .7); tail = (x > 11.6) & (x < 13.8) & (np.abs(y - 6.4 - .7 * np.sin(t * .6)) < (x - 10.8) * .9); rod = np.abs(np.hypot(x - 5.6, y - 3.6) - 2.6) < .4; rod &= y < 3.4; lure = mask3(x, y, 2.6, 3.1 + .4 * np.sin(t * .3), 1.7 if fire else 1.15, 1); return art((3, rod | tail), (3, b), (2, maw), (hi, teeth), (hi, b & (y < 4.6)), (2, mask3(x, y, 8, 5.2, .95)), (hi, lure), w=14, h=11, cover=.36)
def eyebot(t, css=0, fire=0):
    """an eye on three claws, out on its rounds"""
    x, y = grid(14, 11); hi = 0 if css else 1; dx, dy = x - 7, y - 4.6; b = np.hypot(dx, dy * 1.15) < 4.1; f = .7 * np.sin(t * .35); cl = np.zeros(x.shape, bool)
    for k in (-1, 0, 1): cl |= (np.abs(dx - k * (3. + f * .8 + np.clip(7.5 - y, -3, 2) * -.25)) < .75) & (y > 6.5) & (y < 10.5 - abs(k) * .4)
    look = 1.4 * np.sin(t * .13); return art((3, cl), (3, b), (hi, b & (dy < -2)), (2, mask3(x, y, 7, 4.8, 2.7, 1.15)), (hi if fire else 3, mask3(x, y, 6.4 + look * .6, 4.8, 2.1 if fire else 1.3, 1.1)), (hi, (np.abs(dx) < .5) & (y < 1.2)), w=14, h=11)
def prism(t, css=1, fire=0):
    """eight sides, and none of them the same colour for long"""
    x, y = grid(14, 11); hi = 0 if css else 1; dx, dy = np.abs(x - 7), np.abs(y - 5.5); b = dx / 6.4 + dy / 5.2 < 1; k = np.cos(t * .19); e = (x - 7) / np.maximum(.4, 6.4 * (1 - dy / 5.2)); f1 = b & (e < k * .9) & (e > k * .9 - .75); return art((3, b), (hi, f1), (2, b & (np.abs(e - k * .9) < .1)), (2, b & (np.abs(y - 5.5) < .4)), (hi if fire else 3, mask3(x, y, 7, 5.5, 2.5 if fire else 1.1)), w=14, h=11)
def ember(t, css=0, fire=0):
    """a lamp of hot stone with its own smoke"""
    x, y = grid(14, 11); hi = 0 if css else 1; a = np.arctan2(y - 6.6, x - 7); b = np.hypot((x - 7) / 1.15, y - 6.6) < 3.5 + .5 * np.sin(a * 5 + 1); cr = b & (np.abs(np.sin(x * 1.1 + 1.2 * np.sin(y * 1.2)) ) < .3 + .15 * np.sin(t * .3)); smoke = (np.abs(x - 8 - 1.6 * np.sin(y * .9 + t * .35)) < .5 + (4 - y) * .22) & (y < 4.4) & ((y * 1.2 + t * .5) % 3 < 2); return art((3, smoke), (3, b), (hi, cr), (hi if fire else 2, mask3(x, y, 5.6, 6.4, 1.9 if fire else 1.)), w=14, h=11)
def skate(t, css=0):
    """a little ray, all wing"""
    x, y = grid(18, 8); hi = 0 if css else 1; f = np.sin(t * .75); u = np.clip(1 - np.abs(x - 7) / 6.6, 0, 1); c = 4 + f * 1.6 * (np.abs(x - 7) / 6.6 - .4); b = (np.abs(y - 4) < 3.7 * u ** .8 * (.72 + .28 * f)) & (x < 14); tail = (x > 11) & (x < 17.8) & (np.abs(y - 4 - .8 * np.sin(x - t * .6)) < .6); return art((3, tail), (3, b), (hi, b & (np.abs(y - 4) < 1.2) & (x > 3.4)), (hi, b & (np.abs(y - 4) > 2.5 * u)), (2, mask3(x, y, 4.4, 2.9, .7) | mask3(x, y, 4.4, 5.1, .7)), w=18, h=8)
def sawfish(t, css=0):
    """half of it is saw"""
    x, y = grid(18, 8); hi = 0 if css else 1; c = 4 + .9 * np.sin(t * .7 - x * .3) * np.clip((x - 8) / 8, 0, 1); d = np.abs(y - c); saw = (x < 7.4) & (x > .4) & (d < .7 + .9 * (((x + t * .5) % 1.9) < .9)); r = 2.6 * np.clip((x - 5.6) / 2.4, 0, 1) * np.clip((17 - x) / 8, .16, 1); b = (d < r) & (x < 15.6); tail = (x > 14) & (x < 17.8) & (d < (x - 13.4) * .85); fin = (x > 9) & (x < 12) & (y < c) & (c - y < 3.6 - (12 - x) * .5); return art((hi, saw), (3, fin | tail), (3, b), (hi, b & (y > c + .7)), (2, mask3(x, y, 8.6, 3.4, .75)), w=18, h=8)
def urchin(t, css=0, fire=0):
    """it rolls; every spine is a gun"""
    x, y = grid(14, 11); hi = 0 if css else 1; dx, dy = x - 7, (y - 5.5) * 1.25; r = np.hypot(dx, dy); q = np.arctan2(dy, dx) - t * .09; sp = (r < (7.2 if fire else 6.6)) & (np.abs(np.sin(q * 5)) * r < 1.25); return art((hi if fire else 3, sp), (3, r < 3.9), (2, (r < 3.9) & (r > 2.9)), (hi, r < (2.7 if fire else 1.5)), w=14, h=11)
def turret(t, css=0, fire=0):
    """a gun that floats, looking for somebody"""
    x, y = grid(14, 11); hi = 0 if css else 1; b = .4 * np.sin(t * .2); y = y - b; dome = (((x - 7.6) / 4.8) ** 2 + ((y - 6) / 4.4) ** 2 < 1) & (y < 6.4); base = (np.abs(x - 7.6) < 5.6) & (y > 6) & (y < 8); an = .25 * np.sin(t * .1); bar = (x < 6) & (x > (0. if fire else .9)) & (np.abs(y - 4.6 - (6 - x) * an) < 1.05); lamp = (np.abs(x - 7.6) < 4) & (y > 8) & (y < 10) & ((x + t * .3) % 2.7 < 1.5); return art((3, lamp), (hi, bar), (3, dome), (hi, dome & (y < 3.4)), (3, base), (hi, base & (y < 6.8)), (hi if fire else 2, mask3(x, y, 7.8, 5., 1.7 if fire else 1.2)), w=14, h=11)
# who swims where: a mile's quick ones and its slow ones.  From one scene to the next one of the two is another
QUICK = [(darter, ribbon, krill, skate), (cutlass, torpedo, ribbon, sawfish), (cinder, krill, skate, ribbon), (dart, comet, ribbon, sawfish), (bit, torpedo, sawfish, dart), (larva, skate, ribbon, comet)]
SLOW = [(jelly, puffer, angler, urchin), (mine, turret, angler, puffer), (crablet, ember, turret, puffer), (nautilus, prism, urchin, jelly), (rotor, eyebot, turret, mine), (skull, angler, urchin, prism)]
KINDS = [(darter, jelly, lambda t, c=0, f=0: manta(t, c, f)), (cutlass, mine, gunboat), (cinder, crablet, salamander), (dart, nautilus, star), (bit, rotor, crane), (larva, skull, squid)]
def masked(a, shift):
    """-> bytes: mask, dots for each four; shifted right by so many dots"""
    h, w = a.shape; n = -(-(w + 2) // 4); b = np.full((h, n * 4), 255, np.uint8); b[:, shift:shift + w] = a; k = b == 255; m = pack(np.where(k, 3, 0)); v = pack(np.where(k, 0, b)); return np.stack([m, v], -1).astype(np.uint8).tobytes(), n
if __name__ == '__main__':
    fr, cs = [], []
    for m in range(6):
        c = int(m == 3)
        for t in range(0, 32, 8):
            f = np.full((H, W), 2, np.uint8)
            for g, x, y in [(q(t + 3 * i, c), 2 + 21 * i, 3) for i, q in enumerate(QUICK[m])] + [(q(t, c, i == t // 8), 4 + 21 * i, 16) for i, q in enumerate(SLOW[m])] + [(KINDS[m][2](t, c, 0), 88, 5)]: g = g[:H - y, :W - x]; k = g != 255; f[y:y + g.shape[0], x:x + g.shape[1]][k] = g[k]
            fr.append(f); cs.append(c)
    png(fr, cs, 'build/foes.png', 4, 2)
