"""The things that move.  o outline, s suit (light), i the other light, h heat, . is clear.  Heat is orange in the cold and red in the warm: whatever is warm, or dangerous, or ours, has some."""
KEYS = [dict(o=2, s=0, i=1, h=3), dict(o=2, s=1, i=0, h=3)]                              # cold, warm
def art(s): r = s.split(); assert len({len(x) for x in r}) == 1, [(x, len(x)) for x in r]; return r
def flip(a): return [r[::-1] for r in a]
def turn(a): return [''.join(r[i] for r in a[::-1]) for i in range(len(a[0]))]
HEAD = """...oooo.....
..osssso....
.ossshhho...
.ossshhho...
..osssso...."""
BODY = """
.ohsssoooooo
ohhossssssso
ohhosssooooo
.ohossso....
..oosssso..."""
STAND = art(HEAD + BODY + """
..ossosso...
..osoooso...
.ossoossso..
.oooooooo...""")
RUN1 = art(HEAD + BODY + """
.osssoosso..
osssoo.osso.
osoo...oosso
ooo......ooo""")
RUN2 = art(HEAD + BODY + """
..osssso....
..ossosso...
..osoossso..
..ooo.oooo..""")
RUN3 = art(HEAD + BODY + """
..osssso....
.ossosso....
osssooso....
ooooooosso..""")
JUMP = art(HEAD + BODY + """
.osssossso..
.ossoooosso.
osso...ooso.
ooo.....oo..""")
UP = art("""...oooooso..
..ossssoso..
.osshhhoso..
.osshhhoso..
..ossssoso..
.ohssssssso.
ohhossssoo..
ohhosssso...
.ohossso....
..oossso....
..ossosso...
..osoooso...
.ossoossso..
.oooooooo...""")
DIAG = art("""........ooo.
...oooooosso
..ossssoosso
.osssshhsso.
.ossshhsso..
.oosssssso..
ohhosssoo...
ohhossso....
.ohossso....
..oossso....
..ossosso...
..osoooso...
.ossoossso..
.oooooooo...""")
DOWN = art(HEAD + """
.ohsssoo....
ohhossssso..
ohhosssooso.
.ohossso.so.
..ooossooso.
.ossossooso.
.osooosso...
osso.ossoo..
ooo..ooo....""")
CLIMB = art("""....oooo....
...osssso...
..osssssso..
..osssssso..
...osssso...
.ooohhhhooo.
ossohhhhosso
osoohhhhooso
ooosssssoooo
...osssso...
..ossoosso..
..osso.oso..
..ossooooo..
..oooo......""")
CURL = art("""...oooo...
..ohhsso..
.ohhsssso.
ohhsshhsso
osssshhsoo
.ossssoso.
..osssso..
...oooo...""")
# ---- nobody presses anything: breathing out, a look back (only the head, over the one that stands), a good stretch, sitting down, the visor going dark (over the one that sits), and the breath in the cold
BREATHE = art('............\n' + HEAD + """
.ohsssoooooo
ohhossssssso
ohhosssooooo
..oosssso...
..ossosso...
..osoooso...
.ossoossso..
.oooooooo...""")
LOOK = art("""...oooo.....
..osssso....
.ohhhssso...
.ohhhssso...
..osssso....""")
STRETCH = art(""".oo......oo.
osso.oo.osso
ossoossoosso
.osohhhhoso.
.osohhhhoso.
..osssssso..
...osssso...
...ohhhho...
...ohhhho...
...osssso...
..ossoosso..
..osooooso..
..ossoosso..
..oooooooo..""")
SIT = art("""....oooo....
...osssso...
..oshhhhso..
..oshhhhso..
...osssso...
..oohhhhoo..
.ossohhosso.
.osssssssso.
ossoossoosso
oooooooooooo""")
DOZE = art("""..osssssso..
..osooooso..""")
BREATH = [art("""......
..ii..
.iiii.
..ii.."""), art("""i.ii..
.i..ii
i.ii.i
..i.i.""")]
# ---- hurt, thrown back; down from high up; warming the hands at a hearth; swimming (these, and all of 12 but the vine and the curl, look to the right: src/game.asm turns them round)
FLINCH = art("""..oooo......
.osssso.....
osshhhso....
osshhhso.oo.
.osssso.osso
.ohssssssso.
ohhossssoo..
ohhosssso...
.ohosssssoo.
..oosssoosso
..ossosoosso
.osso.osooo.
.oso..osso..
.oo....ooo..""")
CROUCH = art("""...oooo.....
..osssso....
.ossshhho...
.ossshhho...
..osssso....
.ohsssoooooo
ohhossssssso
ohhosssooooo
.oossssssoo.
ossoossoosso
oooooooooooo""")
HANDS = [art("""...oooo.....
..osssso....
.ossshhho...
.ossshhho...
..ossssooooo
.ohsssssssso
ohhossssssso
ohhosssooooo
.oosssssoo..
.ossooossso.
.oooooooooo."""), art("""...oooo.....
..osssso....
.ossshhho...
.ossshhho...
..osssso....
.ohsssoooooo
ohhossssssso
ohhossssssso
.oosssoooooo
.ossooossso.
.oooooooooo.""")]
SWIM = [['.' + r + '.' for r in art(a)] for a in ("""...........oooo...
.....ohhooossssoo.
oo..oohhhossshhho.
ossosssssossshhho.
osssssssssossssoo.
oossooosssooooo...
oss.o.osssssssso..
oo.....oooooooo...""", """...........oooo...
.....ohhooossssoo.
....oohhhossshhho.
ooossssssossshhho.
osssssssssossssoo.
oosssoossooooo....
..ossossso........
...oooooo.........""")]
IDLE = [BREATHE, LOOK, STRETCH, SIT, DOZE] + BREATH + [FLINCH, CROUCH] + HANDS + SWIM
HERO = [STAND, RUN1, RUN2, RUN3, JUMP, UP, DIAG, DOWN, CLIMB, flip(CLIMB), CURL, flip(CURL), flip(CURL)[::-1], CURL[::-1]]
CRAWL1 = art("""....ooooo.....
..oohhhhhoo...
.ohhhohohhho..
.ohhhhhhhosso.
ohhohohohhsoo.
ohhhhhhhhhhho.
.oosoosoosoo..
..so..so..so..""")
CRAWL2 = art("""....ooooo.....
..oohhhhhoo...
.ohhhohohhho..
.ohhhhhhhosso.
ohhohohohhsoo.
ohhhhhhhhhhho.
.oosoosoosoo..
.os..os..os...""")
CRAWL = [CRAWL1, CRAWL2, flip(CRAWL1), flip(CRAWL2)]
FLIT = [art("""....ooooo....
..oohhhhhoo..
.ohhhhhhhhho.
ohhssohssohho
ohhsoohsoohho
ohhhhhhhhhhho
.ooohhhhhooo.
..o.ohoho.o..
..h..h.h..h..
.....h.h....."""), art(""".............
...ooooooo...
.oohhhhhhhoo.
ohhssohssohho
ohhsoohsoohho
ohhhhhhhhhhho
.oohhhhhhhoo.
..oohohohoo..
..h.h.h.h.h..
.h..h...h..h.""")]
ICICLE = [art("""ooooooo
oiissio
oiissio
.oisio.
.oisio.
.oisio.
..oso..
..oso..
...o...
...o...""")]
PUFF = [art("""....h.....
.h.hhh.h..
..hssssh..
.hsso.ssh.
..hssssh..
.h.hhh..h.
....h....."""), art("""h....h...h
...h...h..
.h......h.
h...ss...h
.h......h.
...h...h..
h....h...h""")]
EMBER = [art("""..ooo..
.ohhho.
ohhsho.
ohsssho
ohsssho
.ohhho.
..ooo..""".replace('ohhsho.', 'ohhshho'))]
CELL = [art("""..oooooo..
.ossssssso
.ohhhhhhho
.ohsshhhho
.ohshhhhho
.ohhhhhhho
.ohhhhhhho
.ossssssso
..oooooo..""")]
GIFT = [art("""....oooo....
..oohhhhoo..
.ohhsssshho.
ohhsoooosshh
ohssoooosshh
ohhsoooosshh
.ohhsssshho.
..oohhhhoo..
....oooo....""".replace('hh\n', 'ho\n'))]
SHOT = [art("""oooooooo
ohhhssso
oooooooo""")]
SHOTV = [art("""oooo
osso
osso
ohho
ohho
oooo""")]
SHOTD = [art(""".oooo.
ohssho
ohssho
.oooo.""")]
SPLAT = [art("""h..h..h.
..h.sh..
h.hssh.h
..h.h...
.h..h..h""")]
SPARK = [art(""".oooo.
ohhhho
ohssho
ohhhho
.oooo."""), art(""".oooo.
osssso
oshhso
osssso
.oooo.""")]
def boom(w, h, r):
    import math; return [''.join('.' if (d := math.hypot((x - w / 2 + .5) / (w / 2), (y - h / 2 + .5) / (h / 2)) + .16 * math.sin(6 * math.atan2(y - h / 2 + .5, (x - w / 2 + .5) * .7))) > 1 or d < r else 'h' if d > .72 else 's' for x in range(w)) for y in range(h)]
BOOM = [boom(20, 15, .5), boom(14, 11, 0)]
def fire(t, w=18, h=18):
    import math; o = []
    for y in range(h):
        k = y / (h - 1); half = (w / 2) * (k ** .7) * (.8 + .2 * math.sin(k * 7 + t * 1.6)); mid = w / 2 + 2.2 * (1 - k) * math.sin(k * 5 + t * 1.57)
        o.append(''.join('.' if abs(x + .5 - mid) > half + 1 else 'o' if abs(x + .5 - mid) > half else 's' if abs(x + .5 - mid) < half * .5 - 1 + k else 'h' for x in range(w)))
    return o
FIRE = [fire(t) for t in (0, 2.6)] + [fire(0, 12, 8)]
LOG = [art("""..oooooo..
.osssssso.
ossiiiisso
osiohhoiso
osiohhoiso
ossiiiisso
.osssssso.
..oooooo..""")]
F5 = dict(H='10001 10001 11111 10001 10001', I='11111 00100 00100 00100 11111', B='11110 10001 11110 10001 11110', E='11111 10000 11110 10000 11111', R='11110 10001 11110 10010 10001', N='10001 11001 10101 10011 10001', A='01110 10001 11111 10001 10001', U='10001 10001 10001 10001 01110', T='11111 00100 00100 00100 00100')
def logo():
    """HIBERNAUT, 104 x 18: light above, warm below"""
    import numpy as np; m = np.zeros((18, 104), int); x = 2
    for ch in 'HIBERNAUT':
        g = np.array([[int(c) for c in r] for r in F5[ch].split()]); g = np.kron(g, np.ones((3, 2), int)); m[2:17, x:x + 10] = g; x += 11
    r = [['.'] * 104 for _ in range(18)]
    for y in range(18):
        for x in range(104):
            if m[y, x]: r[y][x] = 'h' if y > 14 or y > 11 and (x + y) % 2 else 's'
            elif m[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any(): r[y][x] = 'o'
    return [''.join(q) for q in r]
if __name__ == '__main__':
    import numpy as np, os; from PIL import Image; import paint as P; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    G = [HERO, CRAWL + FLIT + ICICLE + PUFF + EMBER + CELL + GIFT + SHOT + SHOTV + SHOTD + SPLAT + SPARK, BOOM + FIRE, [logo()]]; s = np.zeros((200, 380, 3), np.uint8)
    for w in (0, 1):
        for j, g in enumerate(G):
            x = 2; s[j * 24 + w * 100:j * 24 + w * 100 + 24] = P.PAL[w][0 if w == 0 else 2]
            for a in g:
                for y, r in enumerate(a):
                    for i, c in enumerate(r):
                        if c != '.': s[j * 24 + w * 100 + 2 + y, x + i] = P.PAL[w][KEYS[w][c]]
                x += len(a[0]) + 3
    Image.fromarray(s).resize((1520, 1200), 0).save('build/sprites.png')
