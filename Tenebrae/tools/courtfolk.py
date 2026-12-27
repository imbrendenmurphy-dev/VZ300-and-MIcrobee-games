"""The Lord's court (src/cast_court.asm).  Letters as in sprites.py.   py tools/courtfolk.py -> build/courtfolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a courtier: two steps, and his bow
_C = [line(lay(12, 18, ("""
...sss
..sssss
.sssiis
.sssioi
.sssiiii
..ssii
...sss
..ihhis
.iihhii.s
.iihhiisss
.iihhii.s
.iihhii
.iihhii
..iiii
..i..i
%s""" % f, 0, 0))) for f in ("..s..s\n..ss.ss", "...ss\n...sss")]
_BOW = line(lay(12, 18, ("""
.
.
.
.
....iii
..iiiiii
.iihhiisss
.iihhisssss
.iihi.ssiis
..iii.ssioi
..iii..siii
..iii...ss
..i.i.....s
..i..i.ssss
..s..s
..ss.ss""", 0, 0)))
COURTIER = _C + [_BOW] + [flip(a) for a in _C + [_BOW]]
# ---------------------------------------------------------------- the crown that wants a head
CROWN = [line(lay(12, 8, ("""
s...h...s
ss.sss.ss
s.sssss.s
sssssssss
sshshshss
isssssssi""", 1, 0)))]
# ---------------------------------------------------------------- one of his banners: the eye shut, and open
_K = """
ssssssssssss
.hhhhhhhhhh
.h.h.h.h.hh
.hh.h.h.h.h
.%s
.%s
.%s
.%s
.hh.h.h.h.h
.h.h.h.h.hh
.hh.h.h.h.h
..h.h.h.hh
...h.h.h.
....h.h.
.....h"""
BANNER = [lay(12, 16, (_K % q, 0, 0)) for q in (("h.h.h.h.hh", "h........h", "hssssssssh", "h.s.ss.s.h"), ("h..ssss..h", "hsshhhhssh", "hsshoohssh", "h..ssss..h"))]
# ---------------------------------------------------------------- the jester, one arm up and then the other; and what he throws
_J = [line(lay(12, 18, (t, 0, 0))) for t in ("""
s..h.s
hh.h..h
.hhhhh
..sss....s
.sioos...s
.ssssi..ss
..hhs..ss
..sss.ss
.shihiss
ss.ihi
s..hih
s..ihi
...hihi
..hh.ii
..hh.ii
..ss.ss
.sss.sss""", """
....s.h..s
...h..h.hh
....hhhhh
.s...sss
.s..soois
.ss.issss
..ss.shh
...ss.sss
....ssihihs
.....ihi.ss
.....hih..s
.....ihi..s
....ihih
....ii.hh
....ii.hh
....ss.ss
...sss.sss""")]
JESTER = _J
JBALL = [lay(4, 5, (".ss\nshhs\nshhs\n.ss", 0, 0))]
# ---------------------------------------------------------------- a little gilt chair, that runs
_H = [line(lay(12, 14, ("""
s.s
sss
shs
shs
shs
shs
sssssssss
shhhhhhhs
sssssssss
.i.....i
%s""" % f, 1, 0))) for f in (".i.....i\n.s.....s", "i.i...i.i\ns..s.s..s")]
CHAIR = _H + [flip(a) for a in _H]
GROUPS = dict(A_COURTIER=COURTIER, A_CROWN=CROWN, A_BANNER=BANNER, A_JESTER=JESTER, A_JBALL=JBALL, A_CHAIR=CHAIR)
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
    print('wide', x, 'bytes', size, 'of 4608'); Image.fromarray(im[:, :x]).resize((x * 7, 336), 0).save('build/courtfolk.png')
