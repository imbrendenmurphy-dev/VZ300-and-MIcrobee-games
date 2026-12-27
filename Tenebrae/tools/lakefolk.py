"""Those who live in the Cistern (src/cast_lake.asm).  Letters as in sprites.py.   py tools/lakefolk.py -> build/lakefolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a crab, its claws before it; and on its back
CRAB = [line(lay(24, 12, ("""
.hh...........hh
hh.h..s...s..h.hh
hhhh..i...i..hhhh
.hh...h...h...hh
..h.hhhhhhhhh.h
..hhhshhhhhshhh
...hhhshhhshhh
..hhhhhhhhhhhhh
.h..hhhhhhhhh..h
h..h..h...h..h..h
h..h.h.....h.h..h""", 3, 1))), line(lay(24, 12, ("""
.hh...........hh
h.hh..s...s..hh.h
hhhh..i...i..hhhh
.hh...h...h...hh
..h.hhhhhhhhh.h
..hhhshhhhhshhh
...hhhshhhshhh
..hhhhhhhhhhhhh
..h.hhhhhhhhh.h
.h..h.h...h.h..h
..h..h.....h..h""", 3, 1)))]
OVER = [line(lay(20, 9, ("""
.h..h.....h..h
..h..h...h..h..h
h.hh.hsssh.hh.hh
hhhhsssssssshhh
.hhsssisissshh
..hssssssssshh
...hhhhhhhhh""", 1, 1)))]
# ---------------------------------------------------------------- a light in the water; and what holds it out in front of itself
LURE = [line(lay(8, 7, ("""
..hh
.hssh
.hssh
..hh""", 1, 1)))]
_A = line(lay(24, 15, ("""
......iiiiii....hh
....ii......i..hssh
...i.........i.hssh
...iiiii......i.hh
..iiiiiiiii
i.iiiiiiiiiii
iiiiiisiiihhsii
.iiiisiisihhs.s
.iisiisiiii.s..
iiiiiiisii....s
iiiisiiiii.s.s.
i..iiiiiiiisisii
...ii.iiiiiiiii
......iii""", 1, 0)))
ANGLER = [_A, flip(_A)]
# ---------------------------------------------------------------- what drips: hanging, lying, getting up, standing there
DROP = [line(lay(8, 8, ("""
iiiii
.iii
.isi
.iii
..i""", 1, 0)))]
POOL = [line(lay(20, 5, ("""
...iiisiiii
.iisiiiiiiiisii
iiiiiiiiiisiiiiii""", 1, 1)))]
RISE = [line(lay(16, 11, ("""
.....iii
....iisii
....ihiih
....iiiii
...iisiii
..iiiiiiii
..iisiiiii
.iiisiiiiii
iiiiiiiiisii""", 1, 1)))]
STANDS = [line(lay(16, 18, ("""
i...iiii
ii.iisiii..i
.i.ihhihh.ii
.i.iiiiii.i
.ii.iooi.ii
..iiiiiiii
...isiiii
...isiiii
...iisiii
...iisiii
...iiiiii
...iisiii
..iiisiiii
..iiisiiii
..iisiiiii
.iiisiiiiii
iiiiiiiiisii""", 1, 0)))]
# ---------------------------------------------------------------- a diver who has been down there too long
def diver(l): return line(lay(20, 18, ("""
......ssss
.....ssssss
....ssiiiiss
....sihiihis
....siiiiiis
....ssiiiiss
.....ssssss
...iisssssii
..iiiiiiiiiii
..iisiihiisii
..ii.iiiii.ii
..ii.sssss.ii
..ss.iiiii.ss""", 1, 0), (l, 1, 13)))
DIVER = [diver("""
....iiiiiii
....iii.iii
....iii..ii
...ssss.ssss"""), diver("""
....iiiiiii
...iii..iii
...ii...iii
..ssss..ssss""")]
# ---------------------------------------------------------------- an eel out of its hole; and what it can do
EEL = [line(lay(16, 16, ("""
....iiii
...iisiii
..iihiiiii
.iiiiisiiii
.ss.s..siii
........iii
.......isii
......isii
.....isii
.....iis
.....isii
......isii
...iiiisiii
.iiiisiiiiii""", 1, 1))), line(lay(16, 16, ("""
....ssss
.s.ssiiss.s
..ssihiiss
.s.ssiiiss.s
....ss.isss
.s....ssiis
.....ssiiss.s
...ssiiiss
.s.ssiiss..s
...ssiiss
.s.sssiiss.s
.....ssiiss
...ssssiisss
.sssiiiiiiiss""", 1, 1)))]
SPARK = [line(lay(12, 9, ("""
.....s
....ss
...ss
..sssss
.....ss
....ss
....s""", 0, 1))), line(lay(12, 9, ("""
..s
..ss
...ss
.sssss
.ss
..ss
...s""", 1, 1)))]
GROUPS = dict(A_CRAB=CRAB, A_OVER=OVER, A_LURE=LURE, A_ANGLER=ANGLER, A_DRIP=DROP, A_POOL=POOL, A_RISE=RISE, A_STANDS=STANDS, A_DIVER=DIVER, A_EEL=EEL, A_SPARK=SPARK)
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
    print('wide', x, 'bytes', size, 'of 4608'); Image.fromarray(im[:, :x]).resize((x * 5, 336), 0).save('build/lakefolk.png')
