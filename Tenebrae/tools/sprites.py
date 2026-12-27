"""What moves.  s light, i middle, h blood, o dark, . clear.  The dark line round everything is drawn by line()."""
KEYS = [dict(o=2, s=1, i=0, h=3), dict(o=2, s=0, i=1, h=3)]                              # standing, turned
def art(s): r = [l for l in s.split('\n') if l]; w = max(map(len, r)); return [l.ljust(w, '.') for l in r]
def flip(a): return [r[::-1] for r in a]
def lay(w, h, *parts):
    g = [['.'] * w for _ in range(h)]
    for a, x, y in parts:
        for j, r in enumerate(art(a) if isinstance(a, str) else a):
            for i, c in enumerate(r):
                if c not in '. ' and 0 <= y + j < h and 0 <= x + i < w: g[y + j][x + i] = c
    return [''.join(r) for r in g]
def line(a):
    h, w = len(a), len(a[0]); return [''.join('o' if c == '.' and any(0 <= y + j < h and 0 <= x + i < w and a[y + j][x + i] not in '.o' for j, i in ((0, 1), (0, -1), (1, 0), (-1, 0))) else c for x, c in enumerate(r)) for y, r in enumerate(a)]
# ---------------------------------------------------------------- Ilse: pale, red hair, a green coat, a red cloak.  20 x 17, her feet in the middle
HEAD = """
..hhhh
.hhhhhh
.hhssss
hhhssos
hhhssss
hhhsss
hhh
.hh"""
BODY = """
.iii
iisii
iisii
.iii
.sss"""
LEGS = dict(stand="""
.iiiii
.iiiii
.iiiii
..ss.ss
..ss.sss""", a="""
.iiiii
.iiiiii
.iiiiiii
.ss...ss
ss.....ss""", b="""
.iiiii
.iiiii
.iiiiii
ss.ss
...sss""", c="""
.iiiii
.iiiiii
iiiiiiii
.ss..ss
ss...sss""", up="""
.iiiii
.iiiiiii
.iiiiiii
..ss.ss
...s""", fall="""
.iiiii
.iiiiii
iiiiiiii
.ss..ss
.ss...ss""", duck="""
.iiiiiii
iiiiiiii
.sss.sss""")
CLOAK = dict(hang="""
..hh
.hhh
.hhh
hhhh
hhhh
hhhhh
hhhhh
hhhhh
.hhhh""", run1="""
......hh
....hhhh
..hhhhhh
.hhhhhhh
hhhhhhh
hhh.hhh
.....h""", run2="""
......hh
....hhhh
...hhhhh
hhhhhhhh
.hhhhhhh
..hh.hhh
......h""", up="""
....hh
...hhh
..hhhh
..hhhh
.hhhhh
.hhhh
hhhh
hhh
hh""", fly="""
hh
hhhh
.hhhhh
.hhhhhh
..hhhhh
..hhhhh
....hhh""", duck="""
..hhh
.hhhh
hhhhh
hhhhh
hhhhh
hhhh""")
W, H = 20, 17
def ilse(cloak, legs, arm='', head=(6, 1), ax=0, ay=0, dy=0, cx=None, cy=6):
    w = max(len(l) for l in art(CLOAK[cloak])); cx = 10 - w if cx is None else cx
    return line(lay(W, H, (CLOAK[cloak], cx, cy + dy), (LEGS[legs], 7, 12 if legs != 'duck' else 14), (BODY, 8, 7 + dy), (HEAD, head[0], head[1] + dy), *([(arm, ax, ay)] if arm else [])))
STAND = ilse('hang', 'stand', 's\ni', ax=12, ay=9, cx=5); STAND2 = ilse('hang', 'stand', 's\ni', ax=12, ay=10, cx=4)
RUN = [ilse(c, l, 'ss', ax=x, ay=9 + y, cx=1, dy=y) for c, l, x, y in (('run1', 'a', 12, 0), ('run2', 'b', 11, 1), ('run1', 'c', 12, 0), ('run2', 'b', 11, 1))]
JUMP = ilse('up', 'up', 'ss', ax=12, ay=8, cx=3); FALL = ilse('fly', 'fall', 'ss', ax=12, ay=7, cx=3, cy=3)
HIT1 = ilse('run1', 'stand', '.s\ns', ax=5, ay=5, cx=1); HIT2 = ilse('run2', 'a', 'ssss', ax=12, ay=8, cx=1)
DUCK = ilse('duck', 'duck', 's', ax=12, ay=12, dy=4, cx=5, cy=6)
CLIMB = line(lay(W, H, (""".hhh
hhhhh
hhhhh
hhhhh""", 8, 1), ("""s......s
.s....s
..hhhh
.hhhhhh
.hhhhhh
.hhhhhh
.hhhhhh
..hhhh""", 6, 3), ("""iiiiii
iiiiii
.ss.ss
.ss
.ss""", 7, 11)))
# the order the engine asks for: 0 stand 1 to 4 run 5 jump 6 fall 7 blade back 8 blade out 9 duck 10 breathing 11 climb
POSES = [q for f in (STAND, *RUN, JUMP, FALL, HIT1, HIT2, DUCK, STAND2, CLIMB) for q in (f, flip(f))]
# ---------------------------------------------------------------- the hound: 24 x 11, feet on row 9.  0 stand, 1 to 4 run (gathered, stretched), 5 a leap up (or a bite), 6 coming down
_HEAD = """
..hh
.hhsss
hhssoss
hhssssss
.hssss"""
def dog(*parts): return line(lay(24, 11, *parts))
HOUNDS = [
    dog(("""
hhhhhhhhhhh
sssssssssssss
sssssssssssss
ssiiii.ssssss
s.s......s.s
.s.s.....s.s
.ss.ss...ss.ss""", 4, 3), (_HEAD, 15, 0), ("""
s
s
.s
.ss""", 1, 1)),
    dog(("""
..hhhhhhh
.ssssssssss
sssssssssss
ssssiiissss
.ss.ss.ss.ss
...ss.ss.s
....sss.s""", 4, 3), (_HEAD, 14, 0), ("""
s
.ss
...s""", 1, 3)),
    dog(("""
hhhhhhhhhhhh
ssssssssssssss
ssssiissssssss
sss......ssss""", 4, 3), (_HEAD, 15, 1), ("""
..ss
.ss
ss""", 1, 6), ("""
sss
..sss
....s""", 17, 6), ("""
ss
..ss""", 0, 2)),
    dog(("""
hhhhhhhhhhhh
ssssssssssssss
sssssssssssss
sssiiiiisssss
.ss......s.ss
ss......ss..s
.ss......ss.ss""", 4, 3), (_HEAD, 15, 1), ("""
sss
..s""", 1, 3)),
    dog(("""
.hhhhhhhhh
ssssssssssss
ssssssssssss
.sssiiissss
..s.s..s.ss
.ss..ss...s
..ss..ss..ss""", 4, 3), (_HEAD, 14, 1), ("""
s
.ss""", 1, 3)),
    dog(("""
.......hhhhh
...hhhhsssss
.ssssssssssss
ssssssssssss
sssssii...ss""", 4, 1), (_HEAD, 15, 0), ("""
...ss
..ss
.ss
ss""", 1, 5), ("""
sss
...ss""", 16, 6), ("""
s
ss
.s""", 2, 1)),
    dog(("""
.hhhhh
ssssshhhhhh
ssssssssssss
.sssssssssss
.ss.iiisssss""", 4, 1), (_HEAD, 15, 2), ("""
.ss
ss
s""", 4, 6), ("""
ss.s
.s.ss
.ss""", 13, 6), ("""
ss
.ss""", 1, 0))]
HOUNDS = [q for f in HOUNDS for q in (f, flip(f))]
ASLEEP = line(lay(16, 8, ("""
.....hhhhh
....ssssssss
.hh.ossssssss
hhssossssiisss
ssoosoiiiisss
ssssssosssss""", 1, 1)))
# ---------------------------------------------------------------- what she fights with: three pictures each (back, out, after), drawn on a sheet 72 x 40 with her feet at 36, 36, looking right.  Cut to what is drawn
import math
SX, SY = 36, 36
def sheet(): return [['.'] * 72 for _ in range(40)]
def dot(g, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < 72 and 0 <= y < 40: g[y][x] = c
def cut(g):
    """-> the drawing, and where its foot is from hers: dots to the right, rows down"""
    ys = [y for y in range(40) if any(c != '.' for c in g[y])]; xs = [x for x in range(72) if any(g[y][x] != '.' for y in ys)]; x0, x1 = xs[0] & ~1, xs[-1] + 1; w = x1 - x0; w += -w % 4
    return [''.join(g[y][x0:x0 + w]).ljust(w, '.') for y in range(ys[0], ys[-1] + 1)], x0 + w // 2 - SX, ys[-1] - SY
def sabre(t):
    g = sheet(); X0, Y0 = SX + 2, SY - 7
    if t == 2:
        for x in range(4, 22): dot(g, X0 + x, Y0 - 1, 's'); x < 18 and dot(g, X0 + x, Y0, 'i')
        for y in range(-3, 2): dot(g, X0 + 4, Y0 + y, 's')
        return g
    for y in range(40):
        for x in range(72):
            r = math.hypot(x - X0, (y - Y0) * 1.5) * (1.4 if t == 0 else 1); a = math.degrees(math.atan2((Y0 - y) * 1.5, x - X0)); lo, hi = ((45, 130), (-36, 72))[t]
            if lo < a < hi and 21.5 - 8 * (a - lo) / (hi - lo) < r < 23: g[y][x] = 's'
            elif t == 1 and lo + 14 < a < hi and 16 < r <= 21 and (x + y) % 2 == 0: g[y][x] = 'i'
    return g
def pike(t):
    g = sheet(); y = SY - 8; x0, x1 = ((-16, 12), (4, 35), (-6, 22))[t]
    for x in range(x0, x1 - 7): dot(g, SX + x, y, 'i'); t == 1 and x > 14 and x % 3 == 0 and dot(g, SX + x, y + 2, 'i')
    for i, h in enumerate((1, 2, 1, 1, 0, 0, 0)):
        for j in range(-h, h + 1): dot(g, SX + x1 - 7 + i, y + j, 's')
    return g
def censer(t):
    g = sheet(); hx, hy = SX + (2, 4, 5)[t], SY - (13, 10, 9)[t]; bx, by = SX + (-6, 18, 21)[t], SY - (22, 18, 4)[t]; n = 11
    for i in range(1, n): k = i / n; dot(g, hx + (bx - hx) * k, hy + (by - hy) * k - (2.5, 3, 1)[t] * math.sin(k * math.pi), 's' if i % 2 else 'i')
    for y, l in enumerate(("..ss..", ".siis.", "shhhhs", "sihhis", ".ssss.", "..ss..")):
        for x, c in enumerate(l): c != '.' and dot(g, bx - 3 + x, by - 3 + y, c)
    for i in range(3): a = i * 2.4; dot(g, bx - (6 + i) * (1, .8, .2)[t] + 2 * math.cos(a), by + (3, -4, -4)[t] - i * (.2, .5, .9)[t] + math.sin(a), 'i')      # smoke
    return g
#        name on the panel; how long, back until, out until; it cuts while (from, to); where: dots ahead, rows from her feet; so near (dots, rows); how hard; its sound
ARMS = [('SABRE', sabre, (7, 6, 4), (6, 3), 16, -9, 17, 12, 4, 2), ('PIKE', pike, (10, 9, 5), (9, 5), 25, -9, 18, 8, 5, 16), ('CHAIN', censer, (13, 10, 5), (10, 4), 17, -13, 19, 18, 9, 17)]
def swings(k):
    o = []
    for t in range(3):
        a, dx, dy = cut(ARMS[k][1](t)); o += [(line(a) if 0 else a, dx, dy), (flip(a), -dx, dy)]
    return o
# ---------------------------------------------------------------- those who live here
SKULL = """
.ssss
ssssss
shhshs
ssssss
.sisi"""
def bones(k):
    legs = (""".ss.ss
.s...s
ss...ss""", """..sss
..s.s
..ss.ss""")[k]
    return line(lay(16, 17, (SKULL, 5, 1), ("""...s
sssss
s.s.s
sssss
..s""", 5, 6), ("""s
.s
..s""" if k else """ss
..s""", 10, 7), ("""hhh
hhh
hhh
.h""", 2, 8), (legs, 5, 11), ("""s
s""", 7, 14) if 0 else ('ss..ss' if not k else '.ss.ss', 5, 14)))
CRAWL1, CRAWL2 = bones(0), bones(1); CRAWL = [CRAWL1, CRAWL2, flip(CRAWL1), flip(CRAWL2)]
BAT = [line(lay(18, 10, ("""
hh...........hh
hhhh.......hhhh
.hhhhh.h.hhhhh
...hhhhhhhhh
....hhshshh
.....hhhhh
......h.h""", 1, 1))), line(lay(18, 10, ("""
.......h.h
.....hhhhh
...hhhshshhh
.hhhhhhhhhhhhh
hhhh.hhhhh.hhhh
hh.....h.....hh
h.............h""", 1, 2)))]
FLIT = BAT
DROP = [line(lay(9, 11, ("""
...s
...s
sssssss
.sisis
..sis
...s""", 1, 1)))]                                                                       # what falls from the roof: a lamp
ICICLE = DROP
PUFF = [art("""
....h.....
.h.hhh.h..
..hssssh..
.hsso.ssh.
..hssssh..
.h.hhh..h.
....h....."""), art("""
h....h...h
...h...h..
.h......h.
h...ss...h
.h......h.
...h...h..
h....h...h""")]
EMBER = [line(lay(9, 7, ("""
.hh.hh
hshhhhh
.hhhhh
..hhh
...h""", 1, 1)))]                                                                       # a heart, of course
CELL = [line(lay(11, 11, ("""
...sss
..s...s
...sss
....i
.sshhhss
.shshhhs
.shshhhs
..shhhs
...sss""", 0, 1)))]
GIFT = CELL
SHOT = SHOTV = SHOTD = [art('oo\noo')]
SPLAT = [art("""
s...h...s
..s.s.h..
h..sss..h
.sssossss
h..sss..h
..h.s.s..
s...h...s""")]
SPARK = SPLAT; BOOM = [PUFF[0], PUFF[1]]
WAX = [line(lay(9, 9, ("""
...h
..hs
..ss
.sss
.sis
.sis
sssss""", 1, 1)))]
PIKE = line(lay(15, 12, ("""
...........ss
..........sss
.........ss
........i
.......i
......i
.....i
....i
...i
..i
.i""", 1, 0)))
CHAIN = line(lay(15, 12, ("""
.ss
s..s
s...s
.ss..i
......s
......i
.....sss
....shhhs
....shhhs
.....sss
......s""", 2, 0)))
HELM = """
....h
...hhh
..ssss
.ssssss
.soosoo
.ssssss
..sisi"""
def guard(k):                                                                            # one of the old lord's guards: plate, a red plume, a tall shield before it
    legs = ("""
.ii..ii
.ss..ss
.ss..ss
.ii..ii
sss.sss""", """
..iiii
..ssss
.ssss
.ii.ii
.sss.sss""")[k]
    return line(lay(16, 20, (legs, 2, 14), ("""
.iiiiii
ssiiiiss
s.iiii.s
s.siis.s
..iiii
..ssss""", 2, 8), (HELM, 2, 1), ("""
.ss
siis
shhs
shhs
shhs
siis
.ss""", 11, 8)))
G1, G2 = guard(0), guard(1); GUARD = [G1, G2, flip(G1), flip(G2)]
_L = """
.................ss
ssssssssssssssssssss
.................ss"""
LANCE = [art(_L), flip(art(_L))]
def singer(k):                                                                           # a choirboy, or what is left: a surplice, a round open mouth.  k: 0 hardly there, 1 there
    a = line(lay(16, 18, ("""
...ssss
..ssssss
..sossos
..ssssss
..sshhss
..sshhss
...ssss
..iiiiii
.ssssssss
ssssssssss
ss.ssss.ss
s..ssss..s
...sssss
...ssssss
....sss.ss
.....ss
......s""", 3, 0)))
    return a if k else [''.join(c if c in 'hsi' and (x + y) % 2 and (c != 'i') else '.' if c != 'o' or (x + y) % 2 else 'o' for x, c in enumerate(r)).replace('h', 'o') for y, r in enumerate(a)]
SINGER = [singer(0), singer(1)]
MOTH = [line(lay(16, 11, ("""
ss.........ss
sihs.s.s.shis
siihs.s.shiis
.siihsisihiis
..ssiisiiss
...sshshss
...sis.sis
....s...s""", 1, 1))), line(lay(16, 11, ("""
.....s.s
......s
...sssissss
..siihshiis
..sihsishis
..siisssiis
...ss.i.ss
......s""", 1, 1)))]
RING = line(lay(15, 12, ("""
.....h
....hhh
.....h
...sssss
..ss...ss
..s.....s
..s.....s
..ss...ss
...sssss""", 1, 1)))
MOTHB = line(lay(15, 12, ("""
s.........s
ss..s.s..ss
sihs.s.shis
siihsssshii
.siihshiis
..ssissis
..siisiis
...ss.ss""", 2, 1)))
def bell(k):
    import math; w, h = 36, 27; g = [['.'] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            u = x - 17.5 - k * (y - 2) * .22; half = 4 + 2 * (y > 3) + y * .33 + (y > 16) * (y - 16) * .8 if y > 1 else 3
            if y < 22 and abs(u) < half: g[y][x] = 'o' if half - abs(u) < 1.2 else 's' if u < -half * .35 and u > -half * .6 or y in (15, 21) else 'h' if y in (17, 18) and int(x) % 4 < 2 else 'i' if (x + y) % 2 or u > half * .5 else 's'
            if 22 <= y < 26 and abs(u + k * 3) < 3: g[y][x] = 's' if y < 25 else 'o'
    return line([''.join(r) for r in g])
FIRE = [bell(0), bell(1)]
F5 = dict(T='11111 00100 00100 00100 00100', E='11111 10000 11110 10000 11111', N='10001 11001 10101 10011 10001', B='11110 10001 11110 10001 11110', R='11110 10001 11110 10010 10001', A='00100 01010 10001 11111 10001')
CANDLE = [art("""
......h......
......h......
.....hh......
.....hhh.....
....hhhh.....
....hhshh....
...hhssshh...
...hhssshh...
....hsssh....
.....sss.....
......o......
....ooooo....
...osssiio...
...osssiio...
...ossiiio...
...osssiio...
...osisiio...
...osssiio...
...osssiio...
...ossiiio...
...osssiio...
...osssiio...
..osssssiio..
.oooooooooooo
.ossssssssso.
..oossssioo..
....ossio....
....ossio....
...osssiio...
..ossssssio..
..ooooooooo..""")]
def crack():
    """a wall that would fall down if somebody hit it hard: 8 x 32"""
    g = [['i' if (y % 8 == 0 or (x + (y // 8 % 2) * 4) % 8 == 0) else 'o' for x in range(8)] for y in range(32)]; x = 4.
    for y in range(32):
        x = min(6, max(1, x + (1.6, -.7, 1.2, -2.1, .4, -1.3, 1.9, -.6)[y * 5 % 8])); g[y][int(x)] = 's'; y % 5 == 2 and g[y].__setitem__(int(x) - 1, 's'); g[y][0] = g[y][7] = 's' if y % 8 else 'i'
    return [''.join(r) for r in g]
CRACK = [crack()]
def logo():
    m = [[0] * 104 for _ in range(18)]; x = 4
    for ch in 'TENEBRAE':
        for j, r in enumerate(F5[ch].split()):
            for i, c in enumerate(r):
                if c == '1':
                    for a in range(3):
                        for b in range(2): m[2 + j * 3 + a][x + i * 2 + b] = 1
        x += 12
    r = [['.'] * 104 for _ in range(18)]
    for y in range(18):
        for x in range(104):
            if m[y][x]: r[y][x] = 'h' if y > 13 or y > 10 and (x + y) % 2 else 's'
            elif any(m[j][i] for j in range(max(0, y - 1), min(18, y + 2)) for i in range(max(0, x - 1), min(104, x + 2))): r[y][x] = 'o'
    return [''.join(q) for q in r]
if __name__ == '__main__':
    import numpy as np, os; from PIL import Image; import paint as P; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); s = np.zeros((190, 320, 3), np.uint8); s[:] = P.PAL[0][2]
    def put(x, y, g):
        for j, r in enumerate(g):
            for i, c in enumerate(r):
                if c != '.' and 0 <= y + j < 190 and 0 <= x + i < 320: s[y + j, x + i] = P.PAL[0][KEYS[0][c]]
    for j, g in ((1, POSES[::2]), (20, CRAWL + BAT + DROP + PUFF + EMBER + CELL + SPLAT + WAX + [PIKE, CHAIN]), (40, GUARD + LANCE + SINGER)):
        x = 2
        for a in g: put(x, j, a); x += len(a[0]) + 2
    x = 2
    for a in HOUNDS + [ASLEEP]: put(x % 300, 62 + x // 300 * 12, a); x += 25
    for k in range(3):
        for t in range(3): a, dx, dy = swings(k)[t * 2]; x, y = 40 + t * 80, 100 + k * 42; put(x - 10, y - 16, HIT2 if t else HIT1); put(x + dx - len(a[0]) // 2, y + dy - len(a) + 1, a)
    Image.fromarray(s).resize((320 * 6, 190 * 9), 0).save('build/sprites.png')
