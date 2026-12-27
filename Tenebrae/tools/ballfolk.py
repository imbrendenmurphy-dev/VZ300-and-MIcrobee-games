"""Those who live in the Ballroom (src/cast_ball.asm).  Letters as in sprites.py.   py tools/ballfolk.py -> build/ballfolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a couple: she in red, he in his green coat, both long dead.  Three pictures and one of them turned round make a whole turn
COUPLE1 = line(lay(16, 17, ("""
...ss....ss
..ssss..shhs
..soss..shhs
...ss....ss
..iissssshh
.iiiiiihhhhh
.iiiiii.hhh
.iisiii.hsh
..iiii.hhhhh
..iiii.hhshh
..iiiihhhshhh
..ii.ihhshhhh
..ii.ihhshhhhh
..ii.hhhshhhhh
..ss.hhshhhhhh
.sss.sssssssss""", 1, 1)))
COUPLE2 = line(lay(16, 17, ("""
.....ssss
....shhhhs
....ssssss
.....ssss
...iihhhhii
..iiihhhhiii
..siihhhhiis
....ihsshi
...hhhsshhh
...hhhhhhhh
..hhhshhshhh
..hhhshhshhh
.hhhshhhhshhh
.hhhshhhhshhh
hhhshhhhhhshhh
ssssssssssssss""", 1, 1)))
COUPLE = [COUPLE1, COUPLE2, flip(COUPLE1)]
# ---------------------------------------------------------------- the one who is left: he, coat tails flying, both hands out; and first, his head bowed
WIDOW = line(lay(16, 17, ("""
......ssss
.....sshhs
.....sssss
.....sssss
....ssss
...iiiii..sss
..iiiiiiiiiss
..iisiii
..iiisiiiiisss
.iiiiii...ss
iiiiiii
iiiiiiii
ii.iiiiii
i..ii..iii
...ii...ii
..ss....sss""", 0, 1)))
MOURN = [line(lay(12, 15, ("""
...sss
..ssss
..ssoss
...ssss
..iissss
.iiiiiii
.iisiiii
.iisiisi
.iiiisss
.iiiiii
.iiiiii
.ii.iii
.ii.ii
sss.sss""", 1, 1)))]
WIDOW = [WIDOW, flip(WIDOW)]
# ---------------------------------------------------------------- a mask nobody is wearing: looked at (its eyes shut), and not looked at
def mask(k): return line(lay(16, 9, ("""
h............h
hh..........hh
.hsss.ss.sssh
.sssssssssss
sss%sss%ssss
.ss%sss%sss
.ssssss.ssss
..sss.i..ss""".replace('%s', '%s') % (('ooo', 'ooo', 'sss', 'sss') if k == 0 else ('hhh', 'hhh', 'ohh', 'hho')), 1, 1)))
MASK = [mask(0), mask(1)]
# ---------------------------------------------------------------- a chandelier, what falls from it, and where that lands
LUSTRE = [line(lay(20, 15, ("""
........ss
........ii
........ii
.......ssss
...h....ii....h
...h.h..ii..h.h
...s.s.isssis.s
.iisiisiiiiiisiii
.i..ii..ss..ii..i
.siis.isiisi.siis
...s.iis..siis.s
......siiiis
........ss
........s""", 1, 1)))]
DROP = [line(lay(6, 7, ("""
.h
.h
hh
hsh
hsh
.h""", 1, 1)))]
SPLAT = [line(lay(12, 5, ("""
.h...h..h
...h..h
.hhshhhh
hhsshshhhh""", 1, 1)))]
# ---------------------------------------------------------------- a footman: he has lost his head, and not his manners
_F = line(lay(16, 18, ("""
.......s.s.s
.......sssss
.......s.s.s
.....sssssssss
........ss""", 0, 0), ("""
..ssss
...ss...ss
.iissii.ii
iiihsiiiii
iiisiiiii
ii.hsii
ii.siii
.ssiiii""", 1, 5), ("""
.iiiii
.ii.ii
.ss.ss
.ss.ss
.iii.iii""", 2, 13)))
FOOT = [_F, flip(_F)]
GLASS = [line(lay(8, 8, ("""
sssss
shhhs
shhhs
.sss
..s
..s
.sss""", 1, 1)))]
# ---------------------------------------------------------------- a mirror.  Whoever strikes it is struck: what is in it, and its blade
MIRROR = [line(lay(12, 20, ("""
.....ss
...ssiiss
..siiiiiis
.siooooosis
.sooooosoos
sioooosooos
sooooosoooo
soooossoooos
sooossooooos
soossoooooos
soosoooosoos
soooooossoos
sooooossooos
.soooosooos
.siooosoois
..siiiiiis
...ssiiss
..iissssii
.ssss..ssss""", 0, 1)))]
WHOM = [art("""
..hh..
.hhhh.
.shsh.
.hhhh.
..hh..
.hhhh.
hhhhhh
hhhhhh
.hhhh.
.hhhh.""")]
_B = art("""
...........ss...
hhsssssssssssss.
hhssssssssssssss
...........ss...""")
MBLADE = [line(lay(16, 5, (_B, 0, 1)))]; MBLADE.append(flip(MBLADE[0]))
GROUPS = dict(A_COUPLE=COUPLE, A_WIDOW=WIDOW, A_MOURN=MOURN, A_MASK=MASK, A_LUSTRE=LUSTRE, A_DROP=DROP, A_SPLAT=SPLAT, A_FOOT=FOOT, A_GLASS=GLASS, A_MIRROR=MIRROR, A_WHOM=WHOM, A_MBLADE=MBLADE)
if __name__ == '__main__':
    import os, numpy as np; from PIL import Image; from sprites import KEYS; from paint import PAL
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); X = 440; im = np.zeros((48, X, 3), np.uint8)
    for w in (0, 1):
        im[w * 24:w * 24 + 24] = PAL[w][2]; x = 2
        for g in GROUPS.values():
            for a in g:
                for j, r in enumerate(a):
                    for i, c in enumerate(r):
                        if c != '.': im[w * 24 + 22 - len(a) + j, x + i] = PAL[w][KEYS[w][c]]
                x += len(a[0]) + 3
    Image.fromarray(im[:, :x]).resize((x * 5, im.shape[0] * 7), 0).save('build/ballfolk.png')
    b = sum((-(-len(a[0]) // 4) + 1) * len(a) * 4 + 7 for g in GROUPS.values() for a in g); print('wide', x, 'bytes', b, {k: sum((-(-len(a[0]) // 4) + 1) * len(a) * 4 + 7 for a in g) for k, g in GROUPS.items()})
