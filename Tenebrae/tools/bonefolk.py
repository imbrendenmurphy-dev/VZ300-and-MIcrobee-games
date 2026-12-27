"""Those who lie in the Catacombs, and do not (src/cast_bones.asm).  Letters as in sprites.py.   py tools/bonefolk.py -> build/bonefolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- bones that walk; the heap they fall into; the heap thinking better of it
def bones(legs, arms): return line(lay(16, 18, ("""
....sssss
...sssssss
...soosoos
...sssosss
....sssss
.....s.s
......s
...sssssss
......s
....sssss
......s
.....sss
....ss.ss""", 1, 0), (arms, 0, 7), (legs, 1, 13)))
WALK = [bones("""
...ss...s
...s....s
..ss....ss""", """
...s.......s
..s.........s
..s.........s
...s........s
...........s"""), bones("""
....s...ss
....s....s
...ss....ss""", """
...s.......s
..s.........s
..s.........s
..s........s
...s""")]
HEAP = [line(lay(20, 9, ("""
.......sssss
......sssssss
......soosoos
...s..sssosss.s
..sss.ssssss.sss
s..ssss.i.ssss.ss
ssss.ssssss.sssss""", 1, 1)))]
RISES = [line(lay(16, 13, ("""
...sssss
..sssssss
..shoshos
..sssosss
...sssss
....s.s
..sssssss.s
.s...s...s
s..sssss
.s...s..sss
ssssssssss.ss""", 1, 1)))]
# ---------------------------------------------------------------- a skull: its teeth shut, its teeth apart
SKULL = [line(lay(14, 12, ("""
...ssssss
.ssssssssss
.ssssssssss
sshhsssshhss
sshhsssshhss
.sssssosssss
..sssososss
...ssssss
...s.ss.s
...ssssss""", 0, 1))), line(lay(14, 13, ("""
...ssssss
.sssssssssi
ssssssssssss
shhhsssshhhs
shhhsssshhhs
.ssssoossss
..ssssssss
...s.ss.s
...hhhhhh
...s.ss.s
...ssssss""", 0, 1)))]
# ---------------------------------------------------------------- a spider, its legs in and out; and its thread
SPIDER = [line(lay(24, 12, ("""
......s........s
.....s.s..ss..s.s
....s...siiiis...s
...s..ssiisiiiss..s
..s..s.iiissiii.s..s
..s.s.siihssshiis.s.s
.s..s..iihhhhii..s..s
.s.s...siiiiiis...s.s
.s.s..s..s..s..s..s.s
...s..s........s..s""", 0, 1))), line(lay(24, 12, ("""
..ss..............ss
.s..ss....ss....ss..s
s.....s.siiiis.s.....s
s....sssiisiiisss....s
.sss...iiissiii...sss
s...sssiihsshiisss...s
s......iihhhhii......s
...sssssiiiiiisssss
..s......s..s......s
.s......s....s......s""", 0, 1)))]
THREAD = [art("s.\n..\ns.\n..\ns.\n..\ns.\n..")]
# ---------------------------------------------------------------- the sexton: his spade in the ground; his spade over his shoulder; what comes of it; where he has gone
SEXTON = [line(lay(16, 18, ("""
.....iii
...iiiiii
..iiiiiiiii
....ssss
....soso
....ssss
...sisss
..iiiiii...s
.iiiiiiii..s
.iiihiissss
.iiiiiiii.s
.iiihiissss
..iiiii...s
..iiiii...s
..ii.ii...s
..ii.ii..sss
..ss.ss..sss""", 1, 1))), line(lay(16, 18, ("""
sss..iii
ssssiiiiii
.ssiiiiiiiii
...sssss
....soso
....ssss
...sisss
..iiiisii
.iiiiiisii
.iiihiisss
.iiiiiiii
.iiihiii
..iiiii
..iiiiii
..ii..ii
.ii...ii
.ss....ss""", 1, 1)))]
SEXTON = [SEXTON[0], flip(SEXTON[0]), SEXTON[1], flip(SEXTON[1])]
CLOD = [line(lay(8, 7, ("""
..ii
.iiisi
.isiii
.iiiis
..ii""", 1, 1)))]
MOUND = [line(lay(16, 5, ("""
.....ii.s
..i.iiiii
.iiisiiiii
iisiiiiisii""", 2, 1)))]
# ---------------------------------------------------------------- a hand under the floor: its fingertips; and here is the other one
HAND = [line(lay(16, 5, ("""
...s..s..s
..ss..s..ss
..iiiiiiiii""", 1, 1))), line(lay(20, 11, ("""
...s..........s
.s.ss........ss.s
.ss.ss......ss.ss
s.s.ss......ss.s.s
ss.s.s......s.s.ss
.ssssss....ssssss
..sssss....sssss
...ssss....ssss
...sss......sss
..ssss......ssss""", 1, 1)))]
GROUPS = dict(A_WALK=WALK, A_HEAP=HEAP, A_RISES=RISES, A_SKULL=SKULL, A_SPIDER=SPIDER, A_THREAD=THREAD, A_SEXTON=SEXTON, A_CLOD=CLOD, A_MOUND=MOUND, A_HAND=HAND)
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
    print('wide', x, 'bytes', size, 'of 4608'); Image.fromarray(im[:, :x]).resize((x * 5, 336), 0).save('build/bonefolk.png')
