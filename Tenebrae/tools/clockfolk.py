"""Those who live in the Clock Tower (src/cast_clock.asm).  Letters as in sprites.py.   py tools/clockfolk.py -> build/clockfolk.png"""
import math
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a tin soldier, as wide as he is stiff, a key in his back
_HAT = """
..iiii
.iiiiii
.shhhhs
.ssssss"""
_FACE = """
sososs
ssssss
.shhs"""
_COAT = """
.hhhhhh
hhsssshh
hhhsshhh
hhsssshh
.hhhhhh"""
_KEY = """
ss
.s
.siii
.s
ss"""
def tin(k):
    return line(lay(16, 18, (_KEY, 0, 8), (_HAT, 4, 1), (_FACE, 5, 5), (_COAT, 4, 8), (('.ii..ii\n.ii..ii\nsss..sss', '..iiii\n..iii.ii\n..sss.ss')[k], 4, 13)))
TIN1, TIN2 = tin(0), tin(1); TIN = [TIN1, TIN2, flip(TIN1), flip(TIN2)]
DOWN = [line(lay(16, 11, (_COAT, 4, 4), (_HAT, 4, 1), ('.ssssss', 4, 4), ('ssii..iiss', 3, 9)))]              # run down: folded up over his own feet, his eyes shut
# ---------------------------------------------------------------- the two hands of some clock, without it
def hands(k):
    w, h = 16, 12; a = math.pi * k / 4; dx, dy = math.sin(a), -math.cos(a); g = [['.'] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            X, Y = x - 7.5, (y - 5.5) * 1.5; t = X * dx + Y * dy; u = abs(X * dy - Y * dx)
            if t > 0 and u < (1.05 if t < 3.4 else (8.4 - t) * .62): g[y][x] = 's'       # the long one ends in a point, the short one behind it is red
            if -6.6 < t <= 0 and u < 1.4: g[y][x] = 'h'
            if math.hypot(X, Y) < 1.8: g[y][x] = 'i'
    return line([''.join(r) for r in g])
HANDS = [[r[4:12] for r in hands(0)], *(hands(k) for k in (1, 2, 3))]                                                 # upright  /  level  \\
# ---------------------------------------------------------------- a weight, and a piece of what it hangs from
WEIGHT = [line(lay(12, 15, ("""
....s
...s.s
....s
.iiiiiii
iissiiiii
iisiiiiii
iisiiiihi
iisiiiihi
iisiiiihi
iisiiiihi
iiiiiiiii
.sssssss
...iii""", 1, 1)))]
CHAIN = [art(".s..\ns.s.\ns.s.\n.s..\n.i..\n.i..\n.i..\n.s..")]
# ---------------------------------------------------------------- a wheel that has got loose
def cog(k):
    w, h = 16, 12; o = []
    for y in range(h):
        r = ''
        for x in range(w):
            X, Y = x - 7.5, (y - 5.5) * 1.5; p = math.hypot(X, Y); a = math.atan2(Y, X) + k * math.pi / 8; tooth = math.cos(a * 8) > .1; spoke = abs(math.sin(a * 2 + k * .4)) < .42
            r += '.' if p > (8.6 if tooth else 6.7) else 'h' if p < 2 else 's' if p > 4.8 else 'i' if spoke else 'o'
        o.append(r)
    return o
COG = [cog(0), cog(1)]
# ---------------------------------------------------------------- the cuckoo's house, shut and open; the bird, and what it sits on
def house(k):
    door = ("""
ssss
siis
siis
siis
ssss""", """
oooo
oooo
oooo
oooo
ssss""")[k]
    return line(lay(16, 16, ("""
......ss
.....ssss
...ssiiiiss
.ssiiiiiiiiss
ssiiiiiiiiiiss
..iiiiiiiiii
..iiiiiiiiii
..iiiiiiiiii
..iiiiiiiiii
..ihiiiiiihi
..ihhiiiihhi
..iiiiiiiiii
...ssssssss
.....i..s""", 1, 1), (door, 6, 6)))
HOUSE = [house(0), house(1)]
_B = line(lay(15, 11, ("""
h..hhh
.hhhhhh
.hhhsohss
.hhhsshssss
hhhhhhhsss
.hhsssh
..sssss
...i.i""", 1, 1)))
BIRD = [_B, flip(_B)]
SPRING = [art("""
s.i.s.i.
.s.i.s.i
.i.s.i.s
i.s.i.s.""")]
GROUPS = dict(A_TIN=TIN, A_DOWN=DOWN, A_HANDS=HANDS, A_WEIGHT=WEIGHT, A_LINK=CHAIN, A_COG=COG, A_HOUSE=HOUSE, A_BIRD=BIRD, A_SPRING=SPRING)
if __name__ == '__main__':
    import os, numpy as np; from PIL import Image; from sprites import KEYS; from paint import PAL
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); im = np.full((2 * 24, 22 * 18), 2, np.uint8); im = np.zeros((48, 22 * 19, 3), np.uint8)
    for w in (0, 1):
        im[w * 24:w * 24 + 24] = PAL[w][2]; x = 2
        for g in GROUPS.values():
            for a in g:
                for j, r in enumerate(a):
                    for i, c in enumerate(r):
                        if c != '.': im[w * 24 + 22 - len(a) + j, x + i] = PAL[w][KEYS[w][c]]
                x += len(a[0]) + 4
    Image.fromarray(im).resize((im.shape[1] * 5, im.shape[0] * 7), 0).save('build/clockfolk.png'); print('wide', x)
