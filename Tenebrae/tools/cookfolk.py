"""Those who work in the Kitchens (src/cast_cook.asm).  Letters as in sprites.py.   py tools/cookfolk.py -> build/cookfolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a rat, running
_R = [line(lay(16, 8, ("""
.........ii
i........iiii
.i...iiiiihii
..iiiiiiiiiiis
...iiiiiiiiii
...ii.i..i.i
..i....i....i""", 1, 0))), line(lay(16, 8, ("""
.........ii
.........iiii
ii...iiiiihii
..iiiiiiiiiiis
...iiiiiiiiii
....iii.iii
....i.i.i.i""", 1, 0)))]
RAT = _R + [flip(a) for a in _R]
# ---------------------------------------------------------------- a cleaver: upright, askew, and in the floor
CLEAVER = [line(lay(12, 13, ("""
....hh
....hh
....hh
....hh
.ssssssss
.sssssssi
.sssssssi
.s.sssssi
.sssssssi
.sssssssi
.ssssssss""", 1, 1))), line(lay(12, 13, ("""
.......hh
......hh
......hh
..sssshh
.sssssssi
.s.sssssi
ssssssssi
ssssssss
.sssssss
..sssss
....ss""", 1, 1)))]
# ---------------------------------------------------------------- a hook, and what it hangs from
HOOK = [line(lay(12, 13, ("""
...ss
...ss
...ii
...ii
...is
....s
....ss
s....ss
ss....s
.s....s
.ss..ss
..ssss""", 1, 1)))]
RUNG = [line(lay(4, 8, ("""
.s
s.s
s.s
.s
.i
.i
.i
.i""", 0, 0)))]
# ---------------------------------------------------------------- the scullion: a pile of plates, and somebody under it; and without them
_HEAD = """
...iiiii
..isssssi
..isisisi
..isssssi
...shhhs"""
SCULLION = [line(lay(16, 18, (_HEAD, 2, 4), ("""
.s........s
.ss.iiii.ss
..ssisssss
....issss
....issss
....isssss
...iiiiiii
...ii...ii
..ss...ss""", 1, 9))), line(lay(16, 18, (_HEAD, 2, 4), ("""
.s........s
.ss.iiii.ss
..ssisssss
....issss
....issss
....isssss
...iiiiiii
....ii.ii
...ss...ss""", 1, 9)))]
PLATES = [line(lay(16, 9, ("""
..sssssssss
....iiiii
.sssssssssss
...iiiiiii
..sssssssss
....iiiii
.sssssssssss
...iiiiiii""", 1, 1)))]
SHARDS = [line(lay(16, 6, ("""
......s
..s...ss..s
.ss.s..s.ss
.sssssissssss
sssisssssssis""", 1, 1)))]
# ---------------------------------------------------------------- the pepper pot, and its cloud
PEPPER = [line(lay(16, 15, ("""
.....h
...ssss
..ssssss
..s.s.ss
..ssssss
...iiii
..iiiiii
.iihiihii
.iiiiiiii
.iissssii
.iiiiiiii
..iiiiii
..ii..ii
.ss....ss""", 2, 1))), line(lay(16, 15, ("""
......h
....ssss
...ssssss
...s.s.ss
..ssssss
...iiii
..iiiiii
.iihiihii
.iiiiiiii
.iisoosii
.iissssii
..iiiiii
..ii..ii
.ss....ss""", 2, 1)))]
CLOUD = [lay(28, 14, ("""
.......s...i...s
....i....s...s....i
..s...s.....i...s...s
....s...i.s...s...i
.i....s.....s.....s...i
...s.....s.....i....s
.s...i.s....s...s.s....s
...s.....i....s.....i
.i...s.s....i....s....s
...s.......s...s....i
.....i..s....i...s
...s......s.....s..i
.......i.....s""", 2, 0))]
GROUPS = dict(A_RAT=RAT, A_CLEAVER=CLEAVER, A_MEATHOOK=HOOK, A_RUNG=RUNG, A_SCULLION=SCULLION, A_PLATES=PLATES, A_SHARDS=SHARDS, A_PEPPER=PEPPER, A_CLOUD=CLOUD)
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
    print('wide', x, 'bytes', size, 'of 4608'); Image.fromarray(im[:, :x]).resize((x * 6, 288), 0).save('build/cookfolk.png')
