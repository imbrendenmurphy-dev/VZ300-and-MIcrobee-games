"""Those who live in the Theatre (src/cast_stage.asm).  Letters as in sprites.py.   py tools/stagefolk.py -> build/stagefolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a pantomime horse: the front half and the back half, each with a man in it
FRONT = line(lay(16, 18, ("""
.......s.s
......hssss
.....hssssss
....hssossssss
....hssssss.ss
...hsssss
sssssssss
ssisssss
sssssisss
sisssssss
sssssssss
.hhhhhhh
..ii.ii
..ii.ii
..ii..ii
.sss..sss""", 1, 1)))
BACK = line(lay(16, 13, ("""
....sssssssss
...sssissssss
..sssssssisss
.hsssssssssss
h.sssissssssi
h.sssssssisss
h..hhhhhhhhh
....ii..ii
...ii...ii
...ii..ii
..sss..sss""", 1, 1)))
HORSE = [FRONT, flip(FRONT), BACK, flip(BACK)]
# ---------------------------------------------------------------- a puppet, one arm up, one leg out; and a piece of its strings
_P = line(lay(12, 18, ("""
...hhhh
..hhhhhh
...ssss..s
...soso..s
s..ssss.hh
hh..ss.hh
.hhhhhhh
..hhshh
...hsh
...hhh
..iiiii
..ii.iii
..i...ii
.ss....i
.s....ss""", 1, 1)))
PUPPET = [_P, flip(_P)]
STRING = [art("s..s\ns..s\n....\ns..s\ns..s\n....\ns..s\ns..s")]
# ---------------------------------------------------------------- the limelight, and what it throws on the boards: only light, and too much of it
LAMP = [line(lay(16, 12, ("""
......i
......i
..iiiiiiiii
.iiisiiiiiii
.iisiiiiiiii
.iiiiiiiiiii
i.iiiiiiiii.i
..sssssssss
..shhshhshs
...sssssss""", 1, 1)))]
SPOT = [art("....ssssssssssss....\n.ss.s.s.s.s.s.s.sss.\n....ssssssssssss...."), art("....hhhhhhhhhhhh....\nhhhhshshshshshshhhhh\n..hhhhhhhhhhhhhhhh..")]
# ---------------------------------------------------------------- a tragedian: a ruff, a plume, a hand on his heart.  And how he dies, every night
_T = line(lay(16, 18, ("""
.....hhh
...hhhh
..iiiiii
..isssss
...sosss
...sssss
....ss
.sssssss
..iiiiii
.iissiii
.iiisssii
.iiihiii
..iiiiii
..ii.ii
..ii.ii
..ss..ss
..sss.sss""", 1, 0)))
ACTOR = [_T, flip(_T)]
FALLS = [line(lay(16, 16, ("""
.......hhh
.....hhh
ss..isssss
.ss.ssoso
..iissssss
...sssssss.ss
...iiiiii.ss
...iiiiiiii
...iihhii
....iiiii
....iiiiii
...iii..ii
...ii...ii
..sss...sss""", 0, 1)))]
LIES = [line(lay(20, 8, ("""
........s
.......ss
.hh..iiiisiiii..s
hhissshiiiiiiiisss
hisossihhiiiiiii.s
.issssiiiiiiiisss""", 1, 1)))]
_S = art("""
..s..........
hhsssssssssss
..s..........""")
FOIL = [line(lay(16, 5, (_S, 1, 1)))]; FOIL.append(flip(FOIL[0]))
# ---------------------------------------------------------------- a devil for the trapdoor, all paint and sulphur; and the lid, shut and open
DEVIL = [line(lay(16, 18, ("""
h........h
hh......hh..s.s
.hhhhhhhh...s.s
..hhhhhh...s.s.s
..hshhsh...sssss
..hhhhhh.....s
..hssssh.....s
...hhhh......s
..hhhhhhh...hs
.hhhsshhhhhhhh
hhhhsshhhh...s
hh.hhhhh.....s
hh.hhhhh.....s
s..hhhhh.....s
...hhhhhh....s
..hhhhhhh....s
..hhh.hhh....s""", 0, 1)))]
LID = [art("ssssssssssssssssssss\n.iiiiiiiiiiiiiiiiii."), art("ss................ss\n.ss..............ss.\n..ss............ss..\n...ssssssssssssss...\n.iioooooooooooooiii.")]
GROUPS = dict(A_HORSE=HORSE, A_PUPPET=PUPPET, A_STRING=STRING, A_LAMP=LAMP, A_SPOT=SPOT, A_ACTOR=ACTOR, A_FALLS=FALLS, A_LIES=LIES, A_FOIL=FOIL, A_DEVIL=DEVIL, A_LID=LID)
if __name__ == '__main__':
    import os, numpy as np; from PIL import Image; from sprites import KEYS; from paint import PAL
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); im = np.zeros((48, 460, 3), np.uint8)
    for w in (0, 1):
        im[w * 24:w * 24 + 24] = PAL[w][2]; x = 2
        for g in GROUPS.values():
            for a in g:
                for j, r in enumerate(a):
                    for i, c in enumerate(r):
                        if c != '.': im[w * 24 + 22 - len(a) + j, x + i] = PAL[w][KEYS[w][c]]
                x += len(a[0]) + 3
    Image.fromarray(im[:, :x]).resize((x * 5, 336), 0).save('build/stagefolk.png'); print('wide', x, 'bytes', sum((-(-len(a[0]) // 4) + 1) * len(a) * 4 + 7 for g in GROUPS.values() for a in g))
