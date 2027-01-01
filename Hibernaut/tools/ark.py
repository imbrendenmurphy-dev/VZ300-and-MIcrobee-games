"""Paints the ark: every region of world.py, cold and warm, whole and with each of its walls opened.   py tools/ark.py [region ...] -> build/ark<r>.npz, build/ark<r>.png
As in the slice, what is solid and what is painted come from the same cells.  Colours: cold 0 buff 1 cyan 2 magenta 3 orange (never in the scenery); warm 0 green 1 yellow 2 blue 3 red (danger, or a thing to shoot)."""
import numpy as np, math, os, sys
from PIL import Image, ImageDraw
import paint as P
from paint import W, H, PAL, xx, yy, CHK, QTR, EIG, noise, dots, box, edge, grow, DIG
from world import *
X, Y = xx, yy
N1, N2, N3, F1, F2, NB = noise(16, 10, 3), noise(9, 6, 5), noise(30, 18, 9), noise(3, 2, 6), noise(5, 4, 11), noise(44, 26, 17)
def seg(ax, ay, bx, by): px, py, qx, qy = X - ax, Y - ay, bx - ax, by - ay; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy)
# ---------------------------------------------------------------- what is behind it all.  -> the picture so far
def b_stacks(v, w, q, r):
    rack = ((X % 88) < 7) | ((Y % 60) < 4); brace = np.abs((X % 88) * 60 / 88 - (Y % 60)) < 1.2; rib = rack & (((X % 88) == 0) | ((X % 88) == 6) | ((Y % 60 == 0) & ((X % 88) >= 7)) | ((Y % 60 == 3) & ((X % 88) >= 7)))
    if w: v[(N1 > .1) & QTR] = 0; v[rack & EIG] = 0; v[rib & CHK & (N3 > -.15)] = 0; v[(N3 > .16) & QTR] = 0; v[(N3 > .22) & (F1 > .4)] = 0
    else: v[(N1 > .05) & QTR] = 1; v[rack & QTR] = 1; v[rib & (N3 > -.2)] = 1; v[brace & (N3 > 0) & CHK] = 1
def b_orchard(v, w, q, r):
    ink = 0 if w else 1; v[(N1 > .12) & QTR] = ink
    for x, y0, y1, d in [(416, 40, 240, 13), (300, 150, 240, 6), (520, 110, 240, 7), (70, 90, 128, 5), (720, 130, 240, 8), (900, 124, 240, 9)]:       # trunks, and what grows from them
        bend = 6 * np.sin(Y * .03 + x); m = (np.abs(X - x - bend) < d * (.8 + .5 * ((Y - y0) / (y1 - y0)))) & (Y > y0) & (Y < y1); v[m & CHK] = ink; v[m & (np.abs(X - x - bend) < d * .3) & (F2 > 0)] = ink; v[edge(m)] = ink
        for i in range(9):
            by = y0 + (y1 - y0) * (i + 1) / 11; s = 1 if i % 2 else -1; l = r.randint(4 * d, 9 * d); a = seg(x, by, x + s * l, by - l * .5); v[(a < 1.6) & CHK | (a < .8)] = ink
            c = np.hypot(X - x - s * l, (Y - by + l * .5) * 1.3); g = c < d * 1.6 + 3 * F2
            if w: v[g & CHK] = 0; v[g & (F2 > .12)] = 1; v[g & (F1 > .43)] = 3 if i % 4 == 0 else 1
            else: k = (np.abs(X - x - s * l) + np.abs(Y - by + l * .5)); v[k < d * 1.3] = 0; v[(k < d * 1.3) & (k > d * 1.3 - 1.5)] = 1; v[np.abs(X - x - s * l) + np.abs(Y - by + l * .5) < 2.5] = 2
def b_well(v, w, q, r):
    ink = 0 if w else 1
    if w: v[(Y > 178) & (N1 > .05) & QTR] = 0; v[(Y < 176) & (N3 > 0) & EIG] = 0; v[(np.abs((X + 20 * N3) % 97 - 40) < 9) & (Y > 180) & (Y < 330) & QTR] = 0
    else:
        k = np.abs((X * .7 + Y * 1.1 + 40 * NB) % 64 - 32); l = np.abs((X * .9 - Y * .8 + 50 * NB) % 90 - 45); v[(k < 1) | (l < .9)] = 1; v[(k < 12) & QTR] = 1; v[(l < 14) & QTR & (N3 > 0)] = 1
    for i in range(16): x = 130 + i * 52; h = r.randint(12, 44); m = (Y > 32) & (Y < 32 + h) & (np.abs(X - x) < (32 + h - Y) * .22); v[m & CHK] = ink; v[edge(m)] = ink
def b_foundry(v, w, q, r):
    ink = 0 if w else 1; v[(N1 > .14) & QTR] = ink
    for i in range(9):                                                                   # chimneys
        x = 40 + i * 118; m = np.abs(X - x) < 11; v[m & QTR] = ink; v[np.abs(np.abs(X - x) - 11) < 1] = ink; v[(np.abs(X - x) < 1) & (Y % 4 < 2)] = ink; v[(np.abs(np.abs(X - x) - 7) < 1) & (Y % 20 < 2)] = 2 if not w else 0      # (rivets: bands across them looked like something to stand on)
    for x, y, d in [(200, 60, 34), (420, 330, 38), (470, 215, 30), (690, 100, 40), (900, 310, 40), (640, 210, 24), (110, 200, 30), (930, 205, 22)]:   # wheels
        a = np.arctan2(Y - y, X - x); p = np.hypot(X - x, Y - y); m = p < d + 4 * (np.sin(a * 10) > 0); v[m] = 2 if w else 0; v[m & QTR] = ink; v[edge(m)] = ink; v[np.abs(p - d * .7) < 1] = ink; v[(p < d * .7) & (np.abs(np.sin(a * 2.5 + x)) < .16)] = ink; v[p < d * .2] = 1 if w else 2
def b_choir(v, w, q, r):
    ink = 0 if w else 1; k = (X // 14).astype(int); h = np.array([40 + 150 * abs(math.sin(i * .37)) + 40 * math.sin(i * 1.3) for i in range(90)])[k]; d = np.abs(X % 14 - 6); m = (Y > h) & (d < 5)
    v[m & QTR] = ink; v[m & (d >= 4)] = ink; v[(d < 5) & (np.abs(Y - h) < 1.5)] = 1 if w else 2; v[m & (np.abs(Y - h - 16) < 4) & (d < 3)] = 2; v[m & (np.abs(Y - h - 12) < .6) & (d < 3)] = 1
    for i in range(4): v[(np.abs(Y - 70 - 80 * i - 10 * np.sin(X * .02 + i)) < .6) & (X % 3 < 2)] = ink
def b_sleepers(v, w, q, r):
    ink = 0 if w else 1; a, b = X % 26, Y % 34; m = ((a - 12.5) / 9.5) ** 2 + ((b - 17) / 14) ** 2 < 1; i = ((a - 12.5) / 7) ** 2 + ((b - 17) / 11) ** 2 < 1; e = ((a - 12.5) / 3.4) ** 2 + ((b - 13) / 3.6) ** 2 < 1; s = (np.abs(a - 12.5) < 5) & (b > 17) & (b < 26)
    id_ = (X // 26).astype(int) * 7 + (Y // 34).astype(int) * 13; v[m & ~i] = ink; gone = (id_ % 11 == 3) if not w else (id_ % 3 != 0)
    v[i & QTR] = ink; v[i & (e | s) & ~gone] = ink; v[i & e & ~gone & (np.abs(a - 12.5) < 2) & (np.abs(b - 13) < 1)] = 2 if not w else 1; v[(b < 2) & CHK] = ink; v[i & gone] = 2
def b_hull(v, w, q, r):
    v[:] = 2; st = np.random.RandomState(4).rand(H, W); v[st > .994] = 0; v[(st > .988) & (st < .991)] = 1
    for cx, cy, rx, ry in [(700, 110, 150, 92), (180, 60, 16, 11)]:                      # the world below us, and its moon
        d = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2; m = d < 1; v[m] = 1; v[m & (N3 + .4 * N2 > .08)] = 0; v[m & (N1 > .2)] = 0; sh = ((X - cx + rx * .35) / rx) ** 2 + ((Y - cy + ry * .3) / ry) ** 2 > 1; v[m & sh & CHK] = 2; v[m & (((X - cx + rx * .6) / rx) ** 2 + ((Y - cy + ry * .5) / ry) ** 2 > 1.3)] = 2
        lights = m & sh & (st > .975); v[lights] = 0                                     # (somebody lives there)
def b_heart(v, w, q, r):
    ink = 0 if w else 1; p = np.hypot(X - 304, (Y - 270) * 1.5); a = np.arctan2((Y - 270) * 1.5, X - 304); v[(np.abs(p % 46 - 23) < 1.2)] = ink; v[(p % 46 < 10) & QTR] = ink; v[(np.abs(np.sin(a * 9 + 1.5 * np.sin(p * .02))) < .05)] = ink; v[(N1 > .15) & QTR] = ink
BACK = [b_stacks, b_orchard, b_well, b_foundry, b_choir, b_sleepers, b_hull, b_heart]
def text(v, s, x, y, c):
    for i, ch in enumerate(s):
        for j, z in enumerate(DIG[ch]):
            for b in range(3):
                if int(z) >> (2 - b) & 1: v[y + j, x + i * 4 + b] = c
WHO = {CURL: '2', ARC: '3', LAMP: '4', PICKS: '5', FINS: '6', LINE: '7', COAT: '8', WIND: '9', BREAKER: '10', DAMPER: '11'}
def paint(n, w, opened=(), murals=None):
    q = REG[n]; c = q.cells(w, opened); r = np.random.RandomState(12 + n); hull = n == HULL; v = np.full((H, W), 2 if w or hull else 0, np.uint8); solid = dots(np.isin(c, (ROCK, CRACK, PLATE, GATE))); lt, md, dk = (1, 0, 2) if w else (0, 1, 2)
    BACK[n](v, w, q, r)
    for k, *z in q.zones:
        a = box(*z); m = np.zeros((H, W), bool); m[a] = True
        if k == DARK: v[m] = 2; v[m & EIG & (N1 > 0)] = md
        elif not hull: v[m & (F1 > .3)] = lt; v[m & (N2 > .1) & QTR] = md
    if n == STACKS:                                                                      # the window: stars, and a world that ought not to be there
        sl = box(196, 47, 224, 55); a = v[sl]; h, ww = a.shape; y, x = np.mgrid[0:h, 0:ww]; a[:] = 2; a[np.random.RandomState(4).rand(h, ww) > .985] = lt; d = ((x - 70) / 26) ** 2 + ((y - 22) / 17) ** 2; a[d < 1] = md; a[(d < 1) & (((x - 60) / 26) ** 2 + ((y - 17) / 17) ** 2 > 1) & ((x + y) % 2 == 0)] = 2; a[(d < 1) & (F2[:h, :ww] > .1)] = lt
        a[:, ::28] = a[:, 1::28] = a[:2] = a[-2:] = 1; a[:, 2::28] = 2
    if murals and n in murals: murals[n](v, w, q)
    top = solid & ~np.vstack([np.ones((1, W), bool), solid[:-1]]); under = lambda d: np.vstack([np.zeros((d, W), bool), top[:-d]]) & solid; bot = solid & ~np.vstack([solid[1:], np.ones((1, W), bool)]); lef = solid & ~np.hstack([np.ones((H, 1), bool), solid[:, :-1]]); rig = solid & ~np.hstack([solid[:, 1:], np.ones((H, 1), bool)])
    rk = 1 if hull else 2; ink = 2 if hull else md; v[solid] = rk                        # rock, a texture of its own in each region
    if n in (STACKS, ORCHARD, HEART): v[solid & ((N2 > .1) | bool(w)) & CHK] = ink; v[solid & (F1 > .36)] = ink; v[solid & (N2 > .14) & bool(w)] = ink; v[solid & (N2 > .14) & (F1 < -.3)] = rk; v[solid & (noise(40, 26, 21) > .2) & EIG & (not w)] = ink
    if n == ORCHARD: k = np.abs(np.sin(X * .09 + 3 * N2) * 9 + Y % 23 - 11); v[solid & (k < 1)] = ink; v[solid & (k > 1) & (k < 2)] = rk
    if n == HEART: v[solid & (np.abs((X * .5 + Y + 24 * NB) % 26 - 13) < 1)] = lt
    if n == WELL: k = (X * .6 + Y * 1.3 + 30 * NB) % 20; v[solid & (k < 1.4)] = ink; v[solid & (k > 14) & CHK] = ink; v[solid & (N2 > .2) & QTR] = ink
    if n == FOUNDRY: a, b = X % 32, Y % 24; v[solid & ((a < 1) | (b < 1))] = ink; v[solid & (a > 2) & (a < 5) & (b > 2) & (b < 4)] = lt; v[solid & (N3 > .05) & CHK & (a > 1) & (b > 1)] = ink
    if n == CHOIR: v[solid & (X % 8 < 1)] = ink; v[solid & (X % 8 > 5) & CHK] = ink; v[solid & (Y % 32 < 2)] = ink; v[solid & (Y % 32 == 2)] = rk
    if n == SLEEPERS: a, b = (X + (Y // 16 % 2) * 12) % 24, Y % 16; v[solid & ((a < 1) | (b < 1))] = ink; v[solid & (N3 > .1) & QTR] = ink; v[solid & (a > 9) & (a < 15) & (b > 6) & (b < 9)] = ink
    if hull: a, b = X % 40, Y % 20; v[solid & ((a < 1) | (b < 1))] = 2; v[solid & (a > 2) & (a < 4) & (b > 2) & (b < 4)] = 0; v[solid & (N2 > .1) & CHK] = 2; v[solid & (N2 < -.18) & CHK] = 0
    v[(lef | rig | bot) & (F2 > -.1)] = ink if not hull else 0
    for z in q.crates:
        a = v[box(*z)]; h, ww = a.shape; y, x = np.mgrid[0:h, 0:ww]; bd, da = (0, 2) if w else (1, 2)
        if n in (STACKS, SLEEPERS, HULL, WELL): a[:] = da; a[(x % 4 < 2) & (y > 3) & (y < h - 2)] = bd; a[y == h // 2] = da
        elif n == ORCHARD: a[:] = da; a[((x - ww / 2) / (ww / 2)) ** 2 + ((y - h) / h) ** 2 < 1] = bd; a[(((x - ww / 2) / (ww / 2)) ** 2 + ((y - h) / h) ** 2 < .8) & (x % 5 < 2)] = da
        else: a[:] = bd; d = np.maximum(np.abs(x - ww / 2) / (ww / 2), np.abs(y - h / 2) / (h / 2)); a[(d * 4 % 1.3) < .5] = da
        a[:, :2] = a[:, -2:] = bd; a[-1:] = da; a[3] = da
        if ww > 20 and h > 13 and n != ORCHARD: a[5:12, 4:14] = da; text(a, '%02d' % (z[0] % 90 + 7), 5, 6, lt)
    v[top | under(1)] = lt; v[under(1) & (F1 > .1) & bool(w)] = 0; v[under(2)] = 2
    for x0, y, x1 in q.ledges + [(a, b, d) for k, a, b, d, _ in (q.warm if w else q.cold) if k == LEDGE]:
        if not (c[y, x0:x1] == LEDGE).any(): continue
        a = v[box(x0, y, x1, y + 1)]; a[:2] = lt; a[1] = a[1] if not w else 0; a[2:3] = 2; a[3, ::2] = 2; a[3:, ::16] = 2
        if n == ORCHARD: a[1, ::3] = md; a[2, ::5] = md
    for i, (k, x0, y0, x1, y1, *sw) in enumerate(q.walls):
        a = v[box(x0, y0, x1, y1)]; yy_, xx_ = np.mgrid[y0 * 4:y1 * 4, x0 * 4:x1 * 4]
        if i not in opened:
            a[:] = 2; u = F2[y0 * 4:y1 * 4, x0 * 4:x1 * 4]; ch = (xx_ + yy_) % 2 == 0
            if k == CRACK: a[ch & (u > 0)] = md; a[np.abs((xx_ + np.round(3 * np.sin(yy_ * .9)) * 1.3 + yy_ * .6) % 9 - 4) < .7] = lt; a[np.abs((yy_ + np.round(2 * np.sin(xx_ * .8))) % 11 - 5) < .6] = lt
            if k == PLATE: a[(yy_ % 12 < 9)] = md; a[(yy_ % 12 < 9) & (np.abs((xx_ + yy_) % 8 - 4) < 1)] = 2; a[(yy_ % 12 == 4) & (xx_ % 4 == 1)] = lt; a[(np.abs(xx_ - x0 * 4 - (x1 - x0) * 2) < 1)] = lt
            if k == GATE: a[(xx_ % 4 < 2)] = md; a[(xx_ % 4 < 1)] = lt; a[yy_ % 16 < 3] = 2; a[(yy_ % 16 == 1)] = lt
            a[:, 0] = a[:, -1] = md
        elif k != GATE:
            for j in range(8): x, y = x0 * 4 - 3 + r.randint(0, 16), y1 * 4 - 1 - r.randint(0, 2); v[y - 1:y + 1, x:x + 2 + j % 2] = 2 if not w else j % 2
        if k == GATE:                                                                    # the dead machine that opens it: a coil in a cage
            x, y = sw[0] * 4, sw[1] * 4; v[y - 14:y, x - 7:x + 7] = 2; v[y - 14, x - 7:x + 7] = lt; v[y - 13:y, [x - 7, x + 6]] = md; v[y - 11:y - 2:2, x - 4:x + 4] = lt if i in opened else md; v[y - 18:y - 14, x - 1:x + 1] = md
    ice = dots(c == ICE)
    if ice.any(): v[ice] = 1 if not hull else 0; v[ice & (noise(5, 12, 8) > .16) & CHK] = 0 if not hull else 1; v[ice & (np.abs((X * .8 + Y * 1.4) % 41 - 20) < .8)] = 0; it = ice & ~np.vstack([np.ones((1, W), bool), ice[:-1]]); v[it] = 0; v[np.vstack([it[:1] & False, it[:-1]])] = 0; v[edge(ice) & ~it] = 2
    for y, x in zip(*np.nonzero(c == HARM)):
        a = v[y * 4 - 2:y * 4 + 4, x * 4:x * 4 + 4]
        if n == FOUNDRY: a[2:] = (3 if w else 1); a[1, (x % 3):(x % 3) + 2] = 3 if w else 1; a[3, x % 4] = lt; a[2, ::2] = lt
        else:
            for j in range(6): k = 1 + (j > 2); a[j, 2 - (k > 1):3] = 3 if w else (0 if hull else 1); a[j, 3] = 2
    wt = dots(np.isin(c, (WATER, FLOWR, FLOWL)))
    if wt.any(): v[wt & ~((n == WELL) & (Y > 178))] = 2; v[wt & (Y % 5 == 1) & (noise(8, 1.3, 9) > .12)] = 0; s = wt & ~np.vstack([np.ones((1, W), bool), dots(np.isin(c, (WATER, FLOWR, FLOWL, VINE, ROCK, GATE, CRACK, PLATE)))[:-1]]); v[s] = 1
    for k, s in ((FLOWR, 1), (FLOWL, -1)):                                               # a current: arrows of foam
        m = dots(c == k)
        if m.any(): v[m] = 2; v[m & ((X * s + np.abs(Y % 12 - 6) * 1.5) % 14 < 2)] = 1; v[m & ((X * s + np.abs(Y % 12 - 6) * 1.5) % 14 >= 2) & ((X * s + np.abs(Y % 12 - 6) * 1.5) % 14 < 4) & CHK] = 0
    if w:
        for y, x in zip(*np.nonzero((c == VINE) & ~np.hstack([np.zeros((CH, 1), bool), (c == VINE)[:, :-1]]))):
            for j in range(y * 4, y * 4 + 4):
                for k in (2, 6, 10): d = x * 4 + k + int(round(1.4 * math.sin(j * .42 + k + x))); v[j, d] = 0; v[j, d + 1] = 0; v[j, d + (2 if j % 6 < 3 else -1)] = 1 if j % 3 == 0 else 0
                if j % 8 == 3: v[j, x * 4 + 3:x * 4 + 10] = 1
            if c[y - 1, x] != VINE: n_ = int((c[y, x:x + 3] == VINE).sum()) * 4; v[y * 4, x * 4:x * 4 + n_] = 1; v[y * 4 + 1, x * 4:x * 4 + n_] = 0; v[y * 4 + 2, x * 4:x * 4 + n_] = 2                    # one can stand on it
    empty = c == AIR; grass = {STACKS: .34, ORCHARD: .7, WELL: .3, FOUNDRY: .06, CHOIR: .2, SLEEPERS: .3, HEART: .25, HULL: 0}[n]; hang = {STACKS: .3, ORCHARD: .55, WELL: .3, FOUNDRY: .1, CHOIR: .15, SLEEPERS: .2, HEART: .25, HULL: 0}[n]
    for x in range(2, CW - 2):
        for y in range(1, CH - 4):
            if empty[y, x] and c[y - 1, x] == ROCK and r.rand() < hang:
                if w:
                    l = r.randint(4, 26); x0 = x * 4 + r.randint(0, 3)
                    for j in range(l):
                        if not empty[(y * 4 + j) // 4, x0 // 4]: break
                        d = x0 + int(round(math.sin(j * .5 + x))); v[y * 4 + j, d] = 0
                        if j % 4 == 0: v[y * 4 + j, d + (1 if j % 8 else -1)] = 1 if j % 3 == 0 else 0
                else:
                    l = r.randint(3, 11); x0 = x * 4
                    for j in range(l): k = max(1, int(3 * (1 - j / l) + .7)); v[y * 4 + j, x0:x0 + k] = 1; v[y * 4 + j, x0] = 0
            if w and empty[y, x] and c[y + 1, x] == ROCK and r.rand() < grass:
                x0 = x * 4; b = y * 4 + 3; h = r.randint(2, 5)
                for i in range(4): v[b - r.randint(0, h):b + 1, x0 + i] = 0
                if r.rand() < .25: v[b - h - 3:b - h, x0 + 1:x0 + 3] = 1; v[b - h:b + 1, x0 + 1] = 0
    for y, x in zip(*np.nonzero(c == RING)): d = np.hypot(X - x * 4 - 2, Y - y * 4 - 2); v[d < 7] = 2; v[(d < 6) & (d > 3)] = lt; v[y * 4 - 40 if y > 10 else 0:y * 4 - 4, x * 4 + 1:x * 4 + 3] = md
    if q.hearth:                                                                         # an iron bowl on a stand under a hood
        x, y = q.hearth[0] * 4, q.hearth[1] * 4
        for j in range(22): k = 11 if j < 3 else 4 if j < 9 else 8 + (j - 9) // 2; v[y - 1 - j, x - k:x + k] = 2; v[y - 1 - j, x - k:x - k + 2] = v[y - 1 - j, x + k - 2:x + k] = 1
        v[y - 22, x - 14:x + 14] = 1; v[y - 21, x - 14:x + 14] = 2
    for cx, cy in q.cradles: x, y = cx * 4, cy * 4; d = ((X - x) / 10) ** 2 + ((Y - y + 7) / 7.5) ** 2; m = (d < 1) & (Y < y); v[m] = 1; v[(d < .55) & (Y < y)] = 2; v[(d < .55) & (Y > y - 5) & (Y < y) & CHK] = 0; v[y - 1, x - 11:x + 11] = lt
    for x0, y0, x1, y1, t, *_ in q.doors:                                                # a bulkhead: heavy frame, dark inside, the number of where it goes
        a = v[box(x0, y0, x1, y1)]; h, ww = a.shape; a[:] = 2; a[:, ::2] = a[:, ::2]; a[0:2] = lt; a[::6] = md; fx = x1 * 4 if x0 < 128 else x0 * 4 - 4; b = v[y0 * 4:y1 * 4, fx:fx + 4]; b[:] = 2; b[:, 1:3] = lt; b[::4] = md; v[y0 * 4 - 9:y0 * 4 - 1, fx - 2:fx + 6] = 2; text(v, str(t + 1), fx, y0 * 4 - 7, lt)
    for k, x, f in q.items:                                                              # those who came before us, where they lie
        if k > 9: continue
        x, y = x * 4 - 20, f * 4; m = ((X - x) / 17) ** 2 + ((Y - y + 6) / 17) ** 2 < 1; m &= Y < y
        if not w: v[m] = 1 if not hull else 0; v[m & CHK & (F2 > .05)] = 0 if not hull else 1; v[edge(m) & (Y < y - 1)] = 0
        b = ((X - x) / 7) ** 2 + ((Y - y + 7) / 5) ** 2 < 1; v[b] = lt; v[edge(b)] = 2; v[y - 9:y - 6, x + 1:x + 5] = 2; v[y - 5:y - 4, x - 4:x + 3] = 2; v[y - 24:y - 17, x - 5:x + 5] = 2; text(v, WHO[k], x - 1 - 2 * (len(WHO[k]) > 1), y - 23, lt)
    if n == HEART:                                                                       # the bridge: three desks, one for each way it can end
        for i, x in enumerate((190, 212, 236)):
            x, y = x * 4, 24 * 4; v[y - 10:y, x - 2:x + 2] = 2; v[y - 9:y, x - 1:x + 1] = lt; v[y - 15:y - 9, x - 8:x + 8] = 2; v[y - 14:y - 10, x - 7:x + 7] = md; v[y - 14, x - 7:x + 7] = lt; v[y - 38:y - 18, x - 11:x + 11] = 2; e = v[y - 38:y - 18, x - 11:x + 11]; h, ww = e.shape; e[[0, -1]] = lt; e[:, [0, -1]] = lt; yq, xq = np.mgrid[0:h, 0:ww]
            if i == 0: e[((xq - 11) / 6) ** 2 + ((yq - 10) / 5) ** 2 < 1] = lt; e[(np.abs(xq - 11) < 1) & (yq > 1) & (yq < 18)] = lt; e[(np.abs(yq - 10) < 1) & (xq > 1) & (xq < 20)] = lt
            if i == 1: m = ((xq - 11) / 7) ** 2 + ((yq - 10) / 6) ** 2 < 1; e[m & ~(((xq - 14) / 7) ** 2 + ((yq - 8) / 6) ** 2 < 1)] = lt
            if i == 2: e[(yq > 9) & (yq < 17) & (np.abs(xq - 11) < 7)] = md; e[(yq > 3) & (yq < 10) & (np.abs(xq - 11) < (yq - 3) * 1.6)] = lt; e[(yq > 11) & (yq < 17) & (np.abs(xq - 11) < 2)] = 2
    if not w: assert not (v == 3).any(), 'orange is for what is warm'
    return v, c
def region(n, murals=None):
    """-> img[warm], cell[warm], and for each wall the same with it open"""
    q = REG[n]; out = {}
    for w in (0, 1):
        v, c = paint(n, w, (), murals); out['img%d' % w] = v; out['cell%d' % w] = c
        for i, (k, x0, y0, x1, y1, *sw) in enumerate(q.walls):
            a, ca = paint(n, w, (i,), murals); m = v.copy()                              # only the wall itself, and its switch, may differ
            for b in [box(x0 - 1, y0 - 1, x1 + 1, y1 + 1)] + ([box(sw[0] - 3, sw[1] - 6, sw[0] + 3, sw[1])] if sw else []): m[b] = a[b]
            out['img%d_%d' % (w, i)] = m; out['cell%d_%d' % (w, i)] = ca
    return out
def one(n):
    import guards; o = region(n, guards.MURALS); np.savez_compressed('build/ark%d.npz' % n, **o); s = Image.new('RGB', (W, 2 * H + 4))
    for w in (0, 1): s.paste(Image.fromarray(PAL[w][o['img%d' % w]]), (0, w * (H + 4)))
    s.save('build/ark%d.png' % n); return n
if __name__ == '__main__':
    from multiprocessing import Pool; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ns = [int(a) for a in sys.argv[1:]] or range(8)
    with Pool(4) as p: print('painted', p.map(one, ns, 1))
