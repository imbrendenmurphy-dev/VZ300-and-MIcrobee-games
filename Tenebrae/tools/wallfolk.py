"""Those who keep the Outer Wall (src/cast_wall.asm).  Letters as in sprites.py.   py tools/wallfolk.py -> build/wallfolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a cannonball, rolling
IRON = [line(lay(12, 10, ("""
..ssss
.siiiis
siisiiis
sisiiiii
siiiihii
siiiiiii
.iiiiii
..iiii""", 2, 1))), line(lay(12, 10, ("""
..ssss
.siiiis
siiiiiis
siihiiii
siiiisii
siiiiiii
.iisiii
..iiii""", 2, 1)))]
# ---------------------------------------------------------------- a raven, its wings up, and as it comes down
_V = [line(lay(20, 11, ("""
.....ss
....sii.s
....iiis..s
.....iiis..s
......iiis..iii
i......iiiiiihii
iiiiiiiiiiiiiiisss
..iiiiiiiiiiii..s
....iiiiiii
......s..s""", 1, 0))), line(lay(20, 11, ("""


..............iii
i........iiiiihii
iiiiiiiiiiiiiiiisss
..iiiiiiiiiiiii.s
...iisiiiii
..isiiis
.isiis
siss
s""", 1, 0)))]
RAVEN = _V + [flip(a) for a in _V]
# ---------------------------------------------------------------- bats: hanging there with their wings about them; and all over the place
ROOST = [line(lay(16, 11, ("""
.s..s.s..s.s
.ii.i.ii.i.ii
.iiiiiiiiiiiii
iiiiiiiiiiiiii
iisiiisiiisiii
iisiiisiiisiii
.iii.iii.iiii
.iii.iii.iii
.hih.hih.hih
..i...i...i""", 1, 0)))]
BATS = [line(lay(20, 11, ("""
i...i
ii.ii.....i...i
iihihi....iiiii
i.iii....ihihii
...i......iiiii
...........i
.....i...i
.....ii.ii
.....ihihi
......iii
.......i""", 1, 0))), line(lay(20, 11, ("""
...........i...i
..ii.......iiiii
.ihihi....iihihii
iiiiiii...i.iii.i
i..i..i......i

......iii
.....ihihi
....iiiiiii
....i..i..i""", 1, 0)))]
# ---------------------------------------------------------------- an archer: he shoots at the sky
_A = line(lay(20, 19, ("""
..........ssss
.........s..i.s
........s..i...s
...iii.s..i.....s
..isssii.i
..ishsh.i
..issss.i
...sss.ii
..iiiiiii
.iiisiii
.iisiii
.iisiii
..hhhhh
..iiiii
..iiiiii
..ii..ii
..ii...ii
.sss...sss""", 1, 0)))
ARCHER = [_A, flip(_A)]
ARROW = [lay(4, 11, ("""
s.s
sis
.i
.i
.i
.i
.i
.s
sss
.s""", 0, 0))]
# ---------------------------------------------------------------- the north wind, on a pedestal
WINDHEAD = [line(lay(16, 18, ("""
..s.sss.s
.sssssssss
.ssiiiiiss
.siiiiiiis
.sisoiosis
.siiisiiis
.siissiiis
.siiiiiiis
..siiooiis
..ssiiiss
....sss
...iiiii
....iii
....isi
....iii
...iiiii
..sssssss""", 2, 0)))]
_B = line(lay(16, 18, ("""
.s.sss.s
sssssssss
.ssiiiiis
.sssiiiiis
..ssiisoii
..siiiiiiii
..iihhiiiioo
..ihhhhiiio
..iihhiiiioo
..ssiiiiii
...ssss
...iiiii
....iii
....isi
....iii
...iiiii
..sssssss""", 2, 0)))
BLOWS = [_B, flip(_B)]
GUST = [lay(16, 9, ("""
...ssssss
.........s
ssssss..s

....sssssssss

.sssssssss
..........s
.........s""", 0, 0))]
GROUPS = dict(A_IRON=IRON, A_RAVEN=RAVEN, A_ROOST=ROOST, A_BATS=BATS, A_ARCHER=ARCHER, A_ARROW=ARROW, A_WINDHEAD=WINDHEAD, A_BLOWS=BLOWS, A_GUST=GUST)
if __name__ == '__main__':
    import os, numpy as np; from PIL import Image; from sprites import KEYS; from paint import PAL
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); im = np.zeros((48, 460, 3), np.uint8); size = 0
    for w in (0, 1):
        im[w * 24:w * 24 + 24] = PAL[w][2]; x = 2
        for g in GROUPS.values():
            for a in g:
                size += (not w) * (((len(a[0]) + 3) // 4 + 1) * len(a) * 4 + 9)
                for j, r in enumerate(a):
                    for i, c in enumerate(r):
                        if c != '.': im[w * 24 + 22 - len(a) + j, x + i] = PAL[w][KEYS[w][c]]
                x += len(a[0]) + 3
    print('wide', x, 'bytes', size, 'of 4608'); Image.fromarray(im[:, :x]).resize((x * 6, 288), 0).save('build/wallfolk.png')
