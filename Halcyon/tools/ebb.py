"""The Long Ebb: six rooms of sea bed, from the reef off Callow round to what is under the house.  Nothing here fights much.  (tools/areas.py: Area)"""
import numpy as np, random
import land as L, story as ST
from land import M, W, H, xx, yy, V, TX, CHK, G, Y, B, R, Paint, blob, fbm, fig
from areas import Area
from isles_a import K4, F
from isles_b import *
import dungeon
def bed(k, seed, pools=(), stalk=None):
    """sand with ripples, weed, banks of coral above and below; the stalk of an island (x, half its width)"""
    p = Paint(); I = p.I; n = fbm(30, seed); n1, n2 = M.noise(16, 5, seed + 3, W, H), M.noise(6, 5, seed + 5, W, H); r = random.Random(seed); I[:] = Y
    w = np.abs((yy + np.sin(xx * .06 + seed) * 5 + n1 * 14) % 11 - 1) < .8; I[w & (n2 > .42)] = R; I[TX > .96] = B
    top = yy < 34 + n * 60; bot = yy > 186 + n * 60; c = top | bot; I[c] = R; I[c & CHK & (n2 > .5)] = B; I[c & (n2 > .74)] = G; I[c & (np.abs(n1 - .5) < .05)] = Y; I[M.rim(c) & ~c] = B; f = top & ~np.roll(top, -8, 0); I[f] = B; I[f & CHK] = R; p.solid |= c
    for a in pools: d = blob(*a, n); q = d < 0; I[q] = B; I[q & (d > -2)] = G; [M.line(I, x, y, x + 4, y, G) for x, y in ((r.randint(4, 245), r.randint(4, 218)) for _ in range(120)) if q[y, x] and q[y, min(255, x + 5)]]; p.deep |= q
    for i in range(46):
        x, y = r.randint(10, 240), r.randint(44, 184)
        if I[y, x] == Y and not p.deep[y, x]: M.art(I, ("G.G GG. .GG .G.", ".R. RRR R.R", "..G.G GGG.G .GGG. ..G..", "B.B .B.")[i % 4], x, y, K4)
    if stalk:
        x, w = stalk; s = (np.abs(xx - x + n * 20) < w + np.maximum(0, 60 - yy) * .9 + np.maximum(0, yy - 92) * .5) & (yy < 112); I[s] = R; I[s & (np.abs((xx + n1 * 20) % 9 - 1) < 1)] = B; I[s & (n2 > .7)] = Y; I[s & (yy < 20 + n * 30)] = G; I[M.rim(s) & ~s] = B; p.solid |= s
    p.solid[108:124, 0:14] = False; p.solid[108:124, 242:] = False; p.deep[106:124, 0:20] = False; p.z('D0', 4, 104, 12, 128); p.z('D1', 244, 104, 252, 128); p.solid[104:128, 4:24] = False; p.solid[104:128, 232:252] = False; return p
def under(lo): p = bed(1, 301, stalk=(120, 30)); I = p.I; [M.line(I, 60, y0, 110, y0 - 40, B) for y0 in (150, 151)]; p.rock(60, 154, 9, 6, 3); p.rock(188, 150, 8, 5, 5); return p
def wreck(lo):
    p = bed(2, 307, [(60, 160, 30, 16, 8)]); I = p.I; h = M.poly([(92, 74), (178, 62), (206, 84), (190, 122), (110, 128), (84, 104)]); I[M.rim(h)] = B; I[h] = R; I[h & ((yy + xx // 6) % 6 == 0)] = B; q = M.ell(150, 112, 22, 18) & h; I[q] = B; p.solid |= h; p.solid[100:128, 138:162] = False; I[118:128, 138:162] = Y
    for x in (118, 172): I[40:78, x:x + 3] = R; I[40:78, x + 3] = B
    return p
def town(lo):
    p = bed(3, 311)
    from isles_a import stilts
    for x, y, r in ((62, 76, G), (106, 68, R), (200, 74, G), (56, 172, R)): stilts(p, x, y, 13, r)
    I = p.I; x, y = 150, 104; I[y - 30:y, [x - 13, x + 13]] = R; I[y - 33:y - 30, x - 15:x + 16] = R; p.block(x - 14, y - 6, x - 10, y); p.block(x + 11, y - 6, x + 15, y); return p
def bones(lo):
    p = bed(4, 313); I = p.I
    for i, x in enumerate(range(74, 206, 16)):
        a = 38 - abs(i - 4) * 5; t = np.abs(np.hypot((xx - x) * 1.6, (yy - 118) * .9) - a) < 2.6; t &= (xx <= x + 2) & (np.abs(yy - 118) > 9); I[t] = Y; I[M.rim(t) & ~t] = B; p.solid |= t & (yy < 104)
    I[92:95, 70:210] = Y; I[91, 70:210] = B; I[95, 70:210] = B; s = M.ell(224, 84, 20, 14); I[M.rim(s)] = B; I[s] = Y; I[M.ell(230, 82, 5, 4)] = B; p.solid |= s; p.solid[104:134, 40:248] = False; return p
def camp(lo):
    p = bed(5, 317, [(200, 158, 26, 12, 6)]); I = p.I; h = M.ell(126, 88, 34, 16) & (yy < 90); I[M.rim(h)] = B; I[h] = R; I[h & (yy % 4 == 0)] = B; I[90, 90:162] = B; I[72, 112:140] = Y; p.solid |= h; [M.art(I, "B.. .B. ... ..B B..", x, y, K4) for x, y in zip(range(170, 246, 9), (108, 111, 109, 113, 111, 115, 113, 116, 114))]; p.rock(96, 116, 5, 3, 3); return p
def house_(lo):
    p = bed(6, 331, stalk=(140, 44)); from_ = None; I = p.I; q = M.ell(140, 106, 10, 9) & (yy < 113); I[M.rim(q)] = Y; I[q] = B; p.solid[104:122, 134:147] = False; p.z('S0', 134, 106, 147, 114) if False else None; p.zones = [z for z in p.zones if z[0] != L.Z['D1']]; p.z('D1', 134, 106, 147, 113); p.solid[100:130, 236:] = True; I[60:113, [137, 143]] = Y; I[60:104:4, 137:144] = Y; return p
SAY = dict(HUSK="THIS IS WHAT SHE SINGS TO, WHEN SHE GOES DOWN AND STAYS DOWN. IT WAS HER MOTHER.|IT IS VERY QUIET. YOU TAKE YOUR HAT OFF, AND FIND YOU HAVE ONE.", KETTLE="HIS BOAT, KEEL UP, LIKE A TABLE. A KETTLE, A BOOK, TWO CUPS.|THE KETTLE IS WARM.|THERE ARE FOOTPRINTS. THEY GO THE WAY YOU ARE GOING, AND THEN THEY STOP, WHERE THE SEA USED TO BEGIN.", BELLD="BONG.|SO THIS IS WHO ANSWERED. IT IS CRACKED. IT WAS NEVER FLAT, ONLY SAD.")
F.update(KETTLE=fig("....LL.... ...LSSL... ..LLLLLL.. LLLTTTTL.L .LLTTTTTLL ..LTTTTL.L ..LTTTTLL. ..LLLLLL.. .L..TT..L. L..TSST..L"))
ST.SAID.update(t_letter3=[['MERRIN. IF YOU ARE READING', 'THIS WITH DRY FEET, WELL DONE.'], ['LET HER GO, AND I CAN WALK', 'HOME. TIE HER, AND THERE IS', 'STILL A SEA TO SAIL ON.'], ['I WOULD NOT KNOW EITHER.', '              GRANDAD']], t_ebbout=[['THE SEA GOES OUT. IT GOES ON', 'GOING OUT. IT GOES OUT AS IF', 'IT HAD LEFT SOMETHING ON.'], ['PAST THE REEF, IN THE SOUTH,', 'WHERE THE SWORD WAS, ONE CAN', 'WALK DOWN NOW.']])
ROOMS = [(under, [], None), (wreck, [('C0', 150, 116), ('CRAB', 60, 118), ('CRAB', 210, 140)], None), (town, [(1, 150, 102), ('CRAB', 100, 150)], ('BELL', SAY['BELLD'], 'song BELL')), (bones, [(1, 216, 112)], ('SIGN', SAY['HUSK'], '')), (camp, [(1, 146, 104), ('C0', 64, 150)], ('KETTLE', SAY['KETTLE'], '')), (house_, [], None)]
for i, (f, who, one) in enumerate(ROOMS):
    n = i + 1; last = n == 6
    Area('ebb%d' % n, 'THE LONG EBB' if not last else 'UNDER THE HOUSE'[:13], f, lambda st, nn, who=who: who, lambda st: (24, 118), states=('', ''), nights=False, inside=True, day='seabed', people=[(one[0], [('', one[1], one[2])])] if one else [], chests=[] if not [1 for w in who if w[0] == 'C0'] else [('LETTER3', [('LETTER3', 't_letter3', ''), ('', None, 'gift LETTER3 GLETTER t_letter3')])] if n == 2 else [('EBHEART', [('EBHEART', 't_empty', ''), ('', None, 'heart;gift EBHEART GHEART t_heart')])],
         doors=[('', 'callow', (64, 206), 0, None) if n == 1 else ('', 'ebb%d' % (n - 1), (236, 116), 0, None), ('', 'cellar1' if last else 'ebb%d' % (n + 1), (104, 186) if last else (24, 116), 0, None)], proof=[('D0', 'D1', *[(x, y) for w, x, y in who if not isinstance(w, str) or w[0] != 'C' or w == 'C0'])])
