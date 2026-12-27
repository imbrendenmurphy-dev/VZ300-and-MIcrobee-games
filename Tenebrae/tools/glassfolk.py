"""Those who live in the Glasshouse (src/cast_glass.asm).  Letters as in sprites.py.   py tools/glassfolk.py -> build/glassfolk.png"""
from sprites import art, flip, lay, line
# ---------------------------------------------------------------- a rose in a pot: the pot, its head shut and open, a bit of its neck
POT = [line(lay(16, 13, ("""
.i........i
.iii....iii
..iii.iiii
...iiiii
.....ii
.ssssssssss
.shhhhhhhhs
..hhshhhhh
..hhshhhhh
...hshhhh
...ssssss""", 1, 1)))]
_SHUT = line(lay(12, 10, ("""
...hhhh
..hhsshh
.hhshhhhh
.hhshsshh
.hhhshhhh
..hhhhhh
..iihhii
...iii""", 1, 1)))
_OPEN = line(lay(12, 10, ("""
...hhhhh
.hhhhhhhs
hhhshhs.s
hhshh
hhshh...
hhhshhs.s
.hhhhhhhs
.iihhhhh""", 0, 1)))
ROSE = [_SHUT, flip(_SHUT), _OPEN, flip(_OPEN)]
NECK = [art(".ii.\niiis\niiii\n.ii.")]
# ---------------------------------------------------------------- bees, a great many
def bees(k):
    P = ((1, 3), (5, 1), (9, 3), (13, 1), (3, 6), (7, 5), (11, 6), (1, 9), (6, 9), (10, 10), (13, 8)); g = [['.'] * 16 for _ in range(13)]
    for i, (x, y) in enumerate(P):
        x += ((0, 1, -1, 1)[i % 4] if k else 0); y += ((-1, 1, 0)[i % 3] if k else 0)
        for dx, dy, c in ((0, 0, 'h'), (1, 0, 's'), (2, 0, 'h'), (1, -1, 's' if (i + k) % 2 else '.')):
            if 0 <= x + dx < 16 and 0 <= y + dy < 13 and c != '.': g[y + dy][x + dx] = c
    return [''.join(r) for r in g]
BEES = [bees(0), bees(1)]
# ---------------------------------------------------------------- a creeper that grows down from the roof: where it begins, its stem, its mouth shut and open
ROOT = [line(lay(16, 6, ("""
iiiisiiiiiisii
.iiiiisiiiiii
...iiiiiii
.....iii""", 1, 1)))]
STEM = [art("..ii....\n..iis...\n.siii...\n...iii..\n....ii..\n...sii..\n...iiis.\n..iii..."), art("....ii..\n...sii..\n...iiis.\n..iii...\n..ii....\n..iis...\n.siii...\n...iii..")]
MOUTH = [line(lay(16, 11, ("""
.....ii
...iiiiii
..iiiiiiii
.iisiiiisii
.iiiiiiiiii
.shshshshsh
..hshshshs
...iiiiii
....iii""", 1, 1))), line(lay(16, 11, ("""
.....ii
...iiiiii
.iisiiiisii
iiiiiiiiiiii
ishshshshshi
i.h.h.h.h..i
i..........i
ii.s.s.s.sii
.iihhhhhhii""", 1, 1)))]
# ---------------------------------------------------------------- a mandrake: a tuft of leaves; what hangs on it; the breath; the scream; and the scream itself
TUFT = [line(lay(12, 7, ("""
..i...i
i.ii.ii.i
.iisiisii
..iiiiii
...iiii""", 1, 1)))]
def man(face, w): return line(lay(16, 18, ("""
..i...i..i
...ii.i.ii
....iiiii
.....ii""", 1, 1), (face, w, 5)))
DRAKE = [man("""
...ssss
..ssssss
..ososss
..ssssss
.s.ssss.s
.sssssss.s
...sssss
...ss.ss
..ss...ss
..s.....s""", 1), man("""
..ssssss
.ssssssss
ssossosssss
ssssssssss
sssshhsssss
ssssssssss
.ssssssss
..sss.sss
..ss...ss""", 1), man("""
...sssss
..ooooso
..sssssss
..shhhhss
.sshhhhss
s.shhhhs.s
s.sshhss.s
...sssss
...ss.ss
...s...s""", 1)]
_W = art("s.......\n.ss.....\n...s....\nh...s...\n.h..s...\n.h...s..\n..h..s..\n..h..s..\n.h...s..\n.h..s...\nh...s...\n...s....\n.ss.....\ns.......")
WAVE = [_W, flip(_W)]
# ---------------------------------------------------------------- a toadstool: at rest, and somebody has just landed on it
STOOL = [line(lay(20, 13, ("""
......hhhhhh
...hhhsshhhhhh
..hhhhsshhhsshh
.hhsshhhhhhsshhh
.hhsshhhhhhhhhhh
.ssssssssssssss
.....siiiss
.....siiis
.....siiis
....ssiiiss
....siiiiis""", 1, 1)))]
FLAT = [line(lay(20, 13, ("""
....hhhhhhhhh
.hhhsshhhhhsshhhh
hhhhsshhhhhsshhhhh
ssssssssssssssssss
...ssiiiiiiss
...siiiiiiiis""", 1, 6)))]
GROUPS = dict(A_POT=POT, A_ROSE=ROSE, A_NECK=NECK, A_BEES=BEES, A_ROOT=ROOT, A_STEM=STEM, A_MOUTH=MOUTH, A_TUFT=TUFT, A_DRAKE=DRAKE, A_WAVE=WAVE, A_STOOL=STOOL, A_FLAT=FLAT)
if __name__ == '__main__':
    import os, numpy as np; from PIL import Image; from sprites import KEYS; from paint import PAL
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); im = np.zeros((48, 420, 3), np.uint8); size = 0
    for w in (0, 1):
        im[w * 24:w * 24 + 24] = PAL[w][2]; x = 2
        for g in GROUPS.values():
            for a in g:
                size += (not w) * (((len(a[0]) + 3) // 4 + 1) * len(a) * 4 + 7)
                for j, r in enumerate(a):
                    for i, c in enumerate(r):
                        if c != '.': im[w * 24 + 22 - len(a) + j, x + i] = PAL[w][KEYS[w][c]]
                x += len(a[0]) + 3
    print('wide', x, 'bytes', size); Image.fromarray(im[:, :x]).resize((x * 5, 240), 0).save('build/glassfolk.png')
