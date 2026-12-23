"""Lettering, the pilots, the cockpit strip and the gunsight."""
import functools, math
import numpy as np
from r3d import *
import letters
F35 = {k: v.split() for k, v in {
 'A': '010 101 111 101 101', 'B': '110 101 110 101 110', 'C': '011 100 100 100 011', 'D': '110 101 101 101 110', 'E': '111 100 110 100 111', 'F': '111 100 110 100 100', 'G': '011 100 101 101 011',
 'H': '101 101 111 101 101', 'I': '111 010 010 010 111', 'J': '001 001 001 101 010', 'K': '101 101 110 101 101', 'L': '100 100 100 100 111', 'M': '10001 11011 10101 10001 10001', 'N': '1001 1101 1011 1001 1001', 'O': '010 101 101 101 010',
 'P': '110 101 110 100 100', 'Q': '010 101 101 010 001', 'R': '110 101 110 101 101', 'S': '011 100 010 001 110', 'T': '111 010 010 010 010', 'U': '101 101 101 101 111', 'V': '101 101 101 101 010', 'W': '10001 10001 10101 11011 10001',
 'X': '101 101 010 101 101', 'Y': '101 101 010 010 010', 'Z': '111 001 010 100 111', '0': '111 101 101 101 111', '1': '010 110 010 010 111', '2': '110 001 010 100 111', '3': '110 001 010 001 110', '4': '101 101 111 001 001',
 '5': '111 100 110 001 110', '6': '011 100 111 101 111', '7': '111 001 001 010 010', '8': '111 101 111 101 111', '9': '111 101 111 001 110', ' ': '00 00 00 00 00', '.': '0 0 0 0 1', '!': '1 1 1 0 1', "'": '1 1 0 0 0', '-': '00 00 11 00 00', ',': '0 0 0 1 1', ':': '0 1 0 1 0', '?': '110 001 010 000 010', '/': '001 001 010 100 100', '+': '000 010 111 010 000'}.items()}


def width(s): return sum(len(F35[c][0]) + 1 for c in s) - 1
def say(p, s, x, y, c, bg=None):
    """small letters; x None = centred"""
    w = width(s); x = (W - w) // 2 if x is None else x
    if bg: p.rect(x - 2, y - 1, x + w + 2, y + 6, bg)
    for ch in s:
        g = F35[ch]
        for j, r in enumerate(g):
            for i, b in enumerate(r):
                if b == '1' and 0 <= x + i < W and 0 <= y + j < H: p.a[y + j, x + i] = IDX[c]
        x += len(g[0]) + 1
    return x


@functools.lru_cache(None)
def big(s, w, h, face, edge, drop, slant): return letters.art(s, w, h, face=face, edge=edge, drop=drop, slant=slant, tx=max(1.4, w * .27), ty=max(1, h * .15))
def banner(p, s, y, w=9, h=11, face='YYG', edge='B', drop=None, x=None, slant=.25, wipe=1.0):
    g = big(s, w, h, face, edge, drop, slant); x = (W - g.shape[1]) // 2 if x is None else x; n = int(g.shape[1] * wipe)
    p.art([''.join(r[:n]) for r in g], x, y); return g.shape


# ---------------------------------------------------------------- the pilots: helmets, 0-4
PILOT = [('VIXEN', 'FOX ONE', 'LEADS FROM THE FRONT', 'BRY', 'Y', 'R'), ('FENNEC', 'FOX TWO', 'HEARS THEM COMING', 'RGY', 'G', 'Y'), ('CORSAC', 'FOX THREE', 'NEVER BREAKS OFF', 'BR', 'R', 'Y'),
         ('SILVER', 'FOX FOUR', 'ONE SHOT IS PLENTY', 'BGY', 'G', 'B'), ('KIT', 'FOX FIVE', 'THAT IS YOU', 'RYY', 'Y', 'G')]


def poly(p, pts, c, level=None):
    ok = np.zeros((H, W), bool)
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i - 1], pts[i]
        if y1 != y2: ok ^= ((y1 > YC) != (y2 > YC)) & (XC < x1 + (YC - y1) * (x2 - x1) / (y2 - y1))
    ok[p.y1:] = False
    if level is None: p.a[ok] = IDX[c]
    else: p.paint(ok, level, c)
    return ok


def helmet(p, who, cx, cy, s, t=0.0, css=0):
    """a pilot's head, s = half its width in dots"""
    n, _, _, shell, mark, visor = PILOT[who]; q = lambda x, y: (cx + x * s, cy + y * s * ASP); ink = 'B'
    ear = [1.0, 1.75, 1.0, 1.15, .8][who]; tw = .06 * math.sin(t * 9) * (math.sin(t * 2.1) > .6)
    poly(p, [q(-1.7, 3), q(-1.25, 1.35), q(-.6, 1.0), q(.6, 1.0), q(1.25, 1.35), q(1.7, 3)], shell, .55); poly(p, [q(-.5, 1.0), q(.5, 1.0), q(.3, 3), q(-.3, 3)], mark)
    for d in (-1, 1):
        w = 1.35 if who == 1 else 1; e = ear * (.55 if who == 2 and d > 0 else 1); tip = q(d * (.95 + .25 * (w - 1) * 3 + tw), -.62 - .95 * e)
        poly(p, [q(d * .18, -.8), tip, q(d * 1.02 * w ** .3, -.1)], shell, .95 if d < 0 else .45); a, b, c = q(d * .42, -.78), (tip[0] * .8 + q(d * .7, -.4)[0] * .2, tip[1] * .8 + q(d * .7, -.4)[1] * .2), q(d * .88, -.32); poly(p, [a, b, c], 'B' if who in (0, 4) else 'R')
    x, y = (XC - cx) / s, (YC - cy) / ASP / s
    m = (np.abs(x) / 1.02) ** 2.3 + (np.abs(y) / (1.02 + .1 * (y > 0))) ** 2.3 <= 1; rim = (np.abs(x) / (1.02 + 2.2 / s)) ** 2.3 + (np.abs(y) / (1.08 + 2.2 / s)) ** 2.3 <= 1
    rim[p.y1:] = m[p.y1:] = False; p.a[rim & (y > -.6)] = IDX[ink]; p.paint(m, np.clip(.62 - .55 * x - .5 * y, 0, 1), shell)
    if who == 0: p.a[m & (np.abs(x) < .1) & (y < -.2)] = IDX['Y']
    if who == 3: p.a[m & (np.abs(np.abs(x) - .3) < .09) & (y < -.2)] = IDX['Y']
    if who == 4: p.a[m & (np.abs(x + .1 * y) < .2) & (y < -.2)] = IDX['G']
    if who == 2: p.a[m & (np.abs(x - .5 - .4 * y) < .06) & (y < .1)] = IDX['Y']
    v = (np.abs(x) < .8) & (y > -.22 - .12 * (1 - x * x)) & (y < .34 - .30 * np.abs(x)); p.a[v] = IDX['B']
    v2 = (np.abs(x) < .72) & (y > -.13 - .12 * (1 - x * x)) & (y < .25 - .30 * np.abs(x)); p.a[v2 & m] = IDX[visor]
    g = v2 & (np.abs(x + .35 - .25 * y - ((t * .6) % 2.4 - .3)) < .10); p.a[g] = IDX['B' if visor == 'Y' else 'Y']
    p.a[m & (np.abs(x) < .34) & (y > .5) & (y < .95) & ((YY + int(cy)) % 2 == 0)] = IDX['B']
    if who == 0: poly(p, [q(-1.1, 1.05), q(1.1, 1.05), q(1.3, 1.5), q(-1.3, 1.5)], 'R'); poly(p, [q(1.0, 1.15), q(2.3, 1.0 + .25 * math.sin(t * 7)), q(2.2, 1.6 + .25 * math.sin(t * 7 + 1)), q(1.1, 1.5)], 'R')


FACE = [["Y....Y", "RY..YR", "RRYYRR", "RGGGGR", "RRRRRR", ".RYYR."], ["G....G", "GG..GG", "GGGGGG", "GRRRRG", "YGGGGY", ".YYYY."], ["R....." , "RR..RR", "RRYRRR", "RYYYYR", "RRRRRR", ".BRRB."], ["G....G", "GY..YG", "GYGGYG", "GRRRRG", "GGGGGG", ".GYYG."], ["......", "Y....Y", "YYGGYY", "YRRRRY", "YYYYYY", ".YGGY."]]
S1 = {'G': 'C', 'Y': 'W', 'B': 'M', 'R': 'O'}


NUMS = ('.XXXX. XX..XX XX..XX XX..XX XX..XX XX..XX XX..XX .XXXX.', '..XX.. .XXX.. ..XX.. ..XX.. ..XX.. ..XX.. ..XX.. .XXXX.', '.XXXX. XX..XX ....XX ...XX. ..XX.. .XX... XX.... XXXXXX',
        '.XXXX. XX..XX ....XX ..XXX. ....XX ....XX XX..XX .XXXX.', '...XX. ..XXX. .X.XX. XX.XX. XXXXXX ...XX. ...XX. ...XX.', 'XXXXXX XX.... XX.... XXXXX. ....XX ....XX XX..XX .XXXX.')      # ships left: 6 x 8 dots, in the middle of the ring
def ships_left(p, n, c): p.art([r.replace('X', 'Y') for r in NUMS[n].split()], 61, 54, c)
def hud(p, css, score, shield, ships=0, talk=None, armed=1.0, wing=(1, 1, 1, 1)):
    """rows 52-63.  talk = (pilot, words)"""
    K = (lambda c: S1[c]) if css else (lambda c: c)
    p.rect(0, 52, W, 64, K('B')); p.rect(0, 52, W, 53, K('G'))
    if talk:
        w, s = talk; p.rect(1, 54, 11, 63, K('R') if w not in (0, 2) else K('G')); p.art([''.join(ch * 1 for ch in r) for r in FACE[w]], 3, 55, S1 if css else None); p.rect(12, 52, W, 53, K('B')) if len(s) > 1 else None; say(p, s[0], 14, 53 if len(s) > 1 else 56, K('Y'));
        if len(s) > 1: say(p, s[1], 14, 59 + 0, K('Y'))
        return
    say(p, 'SHIELD', 1, 54, K('Y')); p.rect(1, 60, 27, 63, K('R')); p.rect(1, 60, 1 + int(26 * shield), 63, K('G') if shield > .35 else K('Y'))
    for i, w in enumerate(wing): p.art(["Y..Y", "YYYY", ".YY."] if w else ["R..R", "RRRR", ".RR."], 32 + i * 5, 60, S1 if css else None)
    say(p, 'WING', 31, 54, K('Y'))
    m = np.hypot((XC - 64), (YC - 58) / ASP) < 9.2; m[:53] = False; p.a[m] = IDX[K('G')]; m &= np.hypot((XC - 64), (YC - 58) / ASP) < 7.6; p.a[m] = IDX[K('B')]
    if ships: ships_left(p, ships, S1 if css else None)
    say(p, '%06d' % score, 103, 54, K('Y')); say(p, 'HEAT', 80, 54, K('Y')); p.rect(80, 60, 127, 63, K('R')); p.rect(80, 60, 80 + int(47 * armed), 63, K('Y'))


def sight(p, x, y, css, lock=False):
    c = ('W' if lock else 'C') if css else ('Y' if lock else 'G'); e = 'M' if css else 'B'; x, y = int(round(x)), int(round(y)); r = 5 if lock else 7; v = 3 if lock else 4
    for d in (-1, 1):
        for k in range(3): p.dot(x + d * r, y + d * 0 + (k - 1), c); 
        for k in range(3): p.dot(x + d * (r - k), y - v, c); p.dot(x + d * (r - k), y + v, c)
        p.dot(x + d * r, y - v + 1, c); p.dot(x + d * r, y + v - 1, c)
    p.dot(x, y, c)


def bolts(p, x, y, k, css):
    """our guns: k 0-1 from the wingtips to the target"""
    a, b = max(0, k * 1.25 - .45), min(1, k * 1.25); c, d = ('W', 'C') if css else ('Y', 'G')
    for sx in (-6, 133):
        X = lambda q: sx + (x - sx) * q; Y = lambda q: 53 + (y - 53) * q
        p.line(X(a), Y(a), X(b), Y(b), d, 5 * (1 - a) + .8, 4 * (1 - b) + .8); p.line(X(a), Y(a), X(b), Y(b), c, 2.4 * (1 - a) + .5, 1.8 * (1 - b) + .5)
