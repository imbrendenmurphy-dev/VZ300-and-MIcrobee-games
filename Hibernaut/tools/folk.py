"""Who lives where: a walker (14 x 8, two steps) and a flyer (13 x 10, two beats) for each region, and what spits.  Letters as in sprites.py.   py tools/folk.py -> build/folk.png"""
import sprites as S
from sprites import art, flip
BEETLE = [art("""....oooooo....
..oosshhssoo..
.osshhsshhsso.
.oshhsshhsshoo
osshhsshhssoho
osssssssssshho
.oohoohoohooo.
..ho..ho..ho.."""), art("""....oooooo....
..oosshhssoo..
.osshhsshhsso.
.oshhsshhsshoo
osshhsshhssoho
osssssssssshho
.oohoohoohooo.
.oh..oh..oh...""")]
CRAB = [art("""ooo........ooo
oho.oooooo.oho
ohoohhhhhhooho
.oohhohhohhoo.
..ohhhhhhhho..
.oohhsssshhoo.
oho.oooooo.oho
oo..........oo"""), art("""..............
ooo.oooooo.ooo
ohoohhhhhhooho
ohohhohhohhoho
.oohhhhhhhhoo.
..ohhsssshho..
.oho.oooo.oho.
..oo......oo..""")]
CART = [art("""...oooooooo...
..ohhhhhhhho..
.oohshhshhsoo.
osssssssssssso
osisisisisisso
osssssssssssso
.oosooooosoo..
..ooo...ooo..."""), art("""....oooooo....
..oohshhshoo..
.ohhhhhhhhhho.
osssssssssssso
ossisisisisiso
osssssssssssso
..oosooooosoo.
...ooo...ooo..""")]
BELL = [art(""".....oooo.....
....osssso....
...oshssiso...
...oshssiso...
..oshsssisso..
..oooooooooo..
...oohhhhoo...
....oo..oo...."""), art("""....oooo......
...osssso.....
...oshssioo...
...oshssisso..
..oshsssisso..
..oooooooooo..
....ohhhhoo...
...oo....oo...""")]
MINDER = [art(""".....ooooo....
....osssssoo..
....osssohhoo.
....osssohhoo.
..ooosssssoo..
.ossssssssso..
ooiooiooiooioo
.ooooooooooo.."""), art(""".....ooooo....
....osssssoo..
....ossshohoo.
....ossshohoo.
..ooosssssoo..
.ossssssssso..
oiooiooiooiooo
.ooooooooooo..""")]
MITE = [art("""..o........o..
...o.oooo.o...
...oohhhhoo...
.oohhohhohhoo.
o.ohhhhhhhho.o
..oohhhhhhoo..
.o..oooooo..o.
o..o......o..o"""), art("""..............
.o...oooo...o.
..oohhhhhhoo..
.oohhohhohhoo.
o.ohhhhhhhho.o
o.oohhhhhhoo.o
.o.ooooooo.o..
..o.o....o.o..""")]
MOTH = [art("""oo.........oo
osoo..o..ooso
ossso.o.ossso
osshsohosshso
.ossohhhosso.
..osohhhoso..
.ossohhhosso.
.osoo.h.ooso.
..o...h...o..
......o......"""), art(""".............
......o......
.oooo.o.oooo.
osssohohossso
osshohhhohsso
osssohhhossso
.ooosohosooo.
..ossohosso..
...oo.h.oo...
......o......""")]
JELLY = [art("""....ooooo....
..oosssssoo..
.osssssssshso
osshhhhhhhsso
osssssssssss.
.ooooooooooo.
..h.h.h.h.h..
..h..h.h..h..
...h.h.h.h...
...h.....h..."""), art("""...ooooooo...
.oosssssssoo.
osssssssssshs
oshhhhhhhhhso
.osssssssssso
..ooooooooo..
...h.h.h.h...
..h..h.h..h..
.h..h...h..h.
....h...h....""")]
SPARKW = [art("""......h......
..h...h...h..
...h.ooo.h...
....ohhho....
...ohssshh...
hhhohsssohhhh
...ohsssho...
....ohhho....
...h.ooo.h...
..h...h...h.."""), art(""".............
...h.....h...
....hoooh....
...oohhhoo...
.h.ohssshh.h.
..hohsssoh...
.h.ohsssho.h.
...oohhhoo...
....hoooh....
...h.....h...""")]
EYE = [art("""....ooooo....
..oosssssoo..
.osssssssssso
ossshhhhhssso
osshhooohhsso
osshhooohhsso
.osshhhhhsso.
..oosssssoo..
....ooooo....
......i......"""), art("""....ooooo....
..oosssssoo..
.osssssssssso
ossssssssssso
ossshhhhhssso
osshhooohhsso
.osssssssssso
..oosssssoo..
....ooooo....
.....i.i.....""")]
FROND = [art("""o.o......o.o
oho.o..o.oho
.ohooooooho.
..osssssso..
.oshhoohhso.
.osssoossso.
..osssssso..
..ooosso.o..
.oosssssoo..
osssooosssoo"""), art(""".o.o....o.o.
.ohoo..ooho.
..ohooooho..
..osssssso..
.oshhoohhso.
.oshoooohso.
..oshhhhso..
..ooosso.o..
.oosssssoo..
osssooosssoo""")]
def fit(a, w, h): return [(r + '.' * w)[:w] for r in a][:h]
WALK = [S.CRAWL[:2], BEETLE, CRAB, CART, BELL, MINDER, MITE, S.CRAWL[:2]]
FLY = [S.FLIT, MOTH, JELLY, SPARKW, MOTH, EYE, SPARKW, EYE]
def walkers(r): a = [fit(f, 14, 8) for f in WALK[r]]; return a + [flip(f) for f in a]
def flyers(r): return [fit(f, 13, 10) for f in FLY[r]]
SPITTER = [fit(f, 12, 10) for f in FROND]
if __name__ == '__main__':
    import numpy as np, os; from PIL import Image; import paint as P; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); s = np.zeros((2 * 8 * 13, 126, 3), np.uint8)
    for w in (0, 1):
        for r in range(8):
            x = 2; y0 = (w * 8 + r) * 13; s[y0:y0 + 13] = P.PAL[w][0 if w == 0 else 2]
            for a in walkers(r) + flyers(r) + SPITTER:
                for y, l in enumerate(a):
                    for i, c in enumerate(l):
                        if c != '.': s[y0 + 1 + y, x + i] = P.PAL[w][S.KEYS[w][c]]
                x += len(a[0]) + 1
    a = np.concatenate([s[:104], s[104:]], 1); Image.fromarray(a).resize((1764, 728), 0).save('build/folk.png')
