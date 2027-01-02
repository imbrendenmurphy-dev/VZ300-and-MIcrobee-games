"""What is ours: the submarine (three tilts), its screw (four pictures), the drone, the pods.  o dark, s the light one, g the other, r red (a little of it, so that they stand out), . clear.
The game keeps them once, in the warm colours, and swaps s and g itself when the set changes (`recolour` in src/game.asm)."""
from paint import FONT
SUB = """........ooooo.........
.......orrrrro........
.......osoogsoo.......
..ooooossssssssoooo...
oossssssssssssssssgoo.
orgsssooossooossooosso
orggssogossogossogosso
oogggsooogsooogsoooggo
..ooggrrrrrrrrrrgggoo.
....ooooossssooooo....""".split()
# the screw, end on to us as it turns: 6 x 9, its shaft at the right
SCREW = ["""...oo...
..osso..
..osso..
..ossooo
..oogggo
..ossooo
..osso..
..osso..
...oo...""", """........
...oo...
..ogso..
..ogsooo
..oogggo
..osgooo
..osgo..
...oo...
........""", """........
........
..ooo...
.osggooo
.ogsgggo
.oggsooo
..ooo...
........
........""", """........
...oo...
..osgo..
..osgooo
..oogggo
..ogsooo
..ogso..
...oo...
........"""]
SCREW = [[r[2:] for r in q.split()] for q in SCREW]
DRONE = """..ooooo...
.osssssoo.
ossoogrgso
ogsoogrggo
.ogggggoo.
..osoos...
..oo.oo...""".split()
def tilted(d):
    a = [['.'] * 22 for _ in range(12)]
    for y, r in enumerate(SUB):
        for x, c in enumerate(r): a[max(0, min(11, y + 1 + round((x - 10.5) * .1 * d)))][x] = c
    return [''.join(r) for r in a]
LAMP = '''....oooo....
...osssso...
..osooooso..
.osssssssso.
..orrrrrro..
..orsssrso..
..orsssrso..
..orsssrso..
..orrrrrro..
.osssssssso.
..oooooooo..'''.split()
def pod(ch):
    if ch == 'L': return LAMP
    a = [list(q) for q in ['..oooooooo..', '.orrrrrrrro.', 'osssssssssso'] + ['osoooooooo' 'so'] * 5 + ['osssssssssso', '.orrrrrrrro.', '..oooooooo..']]
    for y, d in enumerate(FONT[ch]):
        for x in range(3):
            if int(d) >> (2 - x) & 1: a[3 + y][4 + x] = 's'
    return [''.join(q) for q in a]
GLOW = '.....oo..... ..o..oo..o.. ...oooooo... ..oossssoo.. oooosrrsoooo ..oossssoo.. ...oooooo... ..o..oo..o.. .....oo.....'.split()            # a lost lantern as long as it is hidden
GLOW_S = '.....oo..... ...oooooo... ..oosrrsoo.. ...oooooo... .....oo.....'.split()
PODS = 'WHSDBRL'                                                                            # gun, hull, sonar, drone, bubble, rapid fire; and a lost lantern
if __name__ == '__main__':
    import numpy as np; from paint import png
    fr = []
    for i in range(12):
        f = np.full((56, 128), 2, np.uint8)
        def put(rows, x, y):
            for j, r in enumerate(rows):
                for k, c in enumerate(r):
                    if c != '.': f[y + j, x + k] = dict(o=2, s=1, g=0, r=3)[c]
        d = (0, -1, 1)[i // 4]; put(tilted(d), 16, 6); put(SCREW[i % 4], 12, 7 - d); put(DRONE, 44, 10)
        for k, c in enumerate(PODS): put(pod(c), 4 + 20 * k, 38)
        fr.append(f)
    png(fr, [0] * 12, 'build/ours.png', 4, 2)
