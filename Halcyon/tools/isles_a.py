"""The five large islands: Tamber, Whistle Rock, Gloam, the Perpetua, Cinder.  (tools/areas.py: Area)"""
import numpy as np, random, math
import land as L, story as ST
from land import M, W, H, xx, yy, V, TX, CHK, G, Y, B, R, Paint, blob, fbm, water, ground, jetty, boat, house, fig
from areas import Area, low, crabs
F = L.FIG; K4 = dict(G=G, Y=Y, B=B, R=R)
def base(lo, seed, blobs, out=14, grass=-12, reef=(), wob=30, cut=()):
    """sand and grass inside the blobs (x, y, rx, ry, wobble); at low water the sea goes out by so much, and leaves the reefs bare"""
    p = Paint(); n = fbm(wob, seed); d = np.minimum.reduce([blob(*b, n) for b in blobs])
    for b in cut: d = np.maximum(d, -blob(*b, n))
    wet = d - out if lo else d
    for b in cut: wet = np.maximum(wet, -blob(*b, n) - (5 if lo else 0))
    if lo and reef: wet = np.minimum(wet, np.minimum.reduce([blob(*b, n) for b in reef]))
    water(p, wet, d, lo, seed + 1); ground(p, d, grass, seed + 2); return p, n, d
def pier(p, y, lo, d, x1=44, fish=True):
    """the jetty in the west, where one puts in"""
    jetty(p, 8, x1, y, lo); p.solid[y - 6:y + 3, 8:12] = True; boat(p, 18, y + 13, lo); p.z('BOAT', 12, y - 6, 24, y + 2); fish and p.z('FISH', 28, y - 6, 40, y + 2)
    q = (np.abs(yy - y + 1) < 4) & (xx > x1 - 4) & (xx < x1 + 20); p.deep[q] = False; p.solid[q] = False; p.I[q & (d > -3)] = Y; return (32, y - 1)
def cliff(p, n, blobs, h=20, seed=4, top=(Y, G), face=Y, line=B, grain=R):
    """a rock with a top and a face h rows high; nobody gets up it"""
    I = p.I; n2 = M.noise(7, 9, seed, W, H); m = np.minimum.reduce([blob(*b, n) for b in blobs]) < 0; f = m & ~np.roll(m, -h, 0); t = m & ~f
    I[t] = np.where(n2 > .66, *top)[t]; I[f] = face; I[f & ((xx * 3 + (n2 * 22).astype(int)) % 11 < 2)] = line; I[f & (yy % 5 == 0) & (n2 > .55)] = grain; I[f & CHK & (np.roll(m, -5, 0) == 0)] = line; I[M.rim(m)] = B; I[t & np.roll(f, -1, 0)] = B; p.solid |= m
    p.up.append(('cliff', *(int(v[m].mean()) for v in (xx, yy)), max(np.ptp(xx[m]), np.ptp(yy[m])) // 2)); return m
def mouth(p, x, y, z=None, r=8, c=R):
    """an arch one goes in at; its sill at y"""
    q = M.ell(x, y - r * .6, r, r) & (yy < y + 1); p.I[M.rim(q) & (yy <= y)] = c; p.I[q] = B; p.solid |= M.ell(x, y - r * .6, r + 2, r + 2) & (yy < y); p.solid[y - 3:y + 6, x - 5:x + 5] = False; p.deep[y - 3:y + 6, x - 5:x + 5] = False
    if z: p.z(z, x - 4, y - 3, x + 4, y + 1)
def way(p, pts, d, w=5, c=Y):
    """a trodden path from point to point"""
    m = np.zeros((H, W), bool)
    for (a, b), (e, f) in zip(pts, pts[1:]): t = np.clip(((xx - a) * (e - a) + (yy - b) * (f - b)) / max(1, (e - a) ** 2 + (f - b) ** 2), 0, 1); m |= np.hypot(xx - a - t * (e - a), (yy - b - t * (f - b)) * 1.5) < w
    m &= d < -3; p.I[m & (TX > .3)] = c; return m
def steps(p, x0, x1, y0, y1): p.I[y0:y1, x0:x1] = np.where(yy[y0:y1, x0:x1] % 3 == 0, B, Y); p.solid[y0:y1, x0:x1] = False; p.deep[y0:y1, x0:x1] = False
def stilts(p, x, y, w=12, roof=R, lo=False, wall=Y):
    """a small house on legs, its front at x, y"""
    I = p.I; p.up.append(('house', x, y, 0)); h = M.poly([(x - w - 3, y - 12), (x - w + 2, y - 21), (x + w - 2, y - 21), (x + w + 3, y - 12)]); I[M.rim(h)] = B; I[h] = roof; I[h & (yy % 3 == 0) & ((xx + yy) % 4 < 2)] = B; I[y - 12:y - 2, x - w:x + w] = B; I[y - 11:y - 3, x - w + 1:x + w - 1] = wall
    for q in (-w + 3, w - 7): I[y - 9:y - 5, x + q:x + q + 4] = B; I[y - 8:y - 6, x + q + 1:x + q + 3] = Y; p.glow[y - 8:y - 6, x + q + 1:x + q + 3] = True
    I[y - 9:y - 3, x - 2:x + 3] = B
    for q in range(-w, w, 6): I[y - 2:y + 3, x + q:x + q + 2] = B
    p.block(x - w - 2, y - 20, x + w + 2, y + 1)
F.update(UMBER=fig("..LLLLLL.. .LSSSSSSL. LSSSSSSSSL .LSLSSLSL. .LSSSSSSL. ..LLTTLL.. .LSSTTSSL. LTSSSSSSTL LSSSSSSSSL .LSSSSSSL. .LSSSSSSL. .LLLLLLLL."), OTTO=fig("...LLLL... ..LTTTTL.. .LTLTTLTL. .LSLSSLSL. ..LSSSSL.. ..LCCCCL.. .LCCCCCCL. LSLCCCCLSL ..LTLLTL.. ..LL..LL.."),
    REED=fig("...LLLL... ..LSSSSL.. .LSSSSSSL. .LSLSSLSL. .LSSSSSSL. ..LCCCCL.. .LCCTTCCL. LSCCTTCCSL .LCCCCCCL. .LCCCCCCL. LCCCCCCCCL LLLLLLLLLL"), WICK=fig("....LL.... ...LTTL... ..LTTTTL.. .LLLLLLLL. .LSLSSLSL. .LSSSSSSL. ..LTTTTL.. .LTLTTLTL. LSTTTTTTSL .LTTTTTTL. .LTTLLTTL. .LLL..LLL."),
    DUCHESS=fig(".L.LLLL.L. LTLSSSSLTL .LSSSSSSL. .LSLSSLSL. .LSSTTSSL. ..LLSSLL.. .LTTTTTTL. LSTTSSTTSL .LTTSSTTL. LTTTTTTTTL LTTTTTTTTL LLLLLLLLLL"), PURSER=fig("..LLLLLL.. .LLLLLLLL. .LSSSSSSL. .LSLSSLSL. .LSSSSSSL. ..LTTTTL.. .LSSLLSSL. LSSSLLSSSL .LSSLLSSL. .LSSSSSSL. .LLLLLLLL. .LLL..LLL."),
    ASH=fig("..LLLLLL.. .LTTTTTTL. .LSSSSSSL. .LSLSSLSL. .LTSSSSTL. .LTTTTTTL. LLLTTTTLLL LSLLTTLLSL LSLLLLLLSL .LSLLLLSL. .LSLLLLSL. .LLL..LLL."), SIGN=fig("LLLLLLLLLL LSSSSSSSSL LSLLSLLLSL LSSSSSSSSL LSLLLSLLSL LLLLLLLLLL ....LL.... ....LL...."))
# ---------------------------------------------------------------- Tamber: a town on stilts, all roofs and no manners.  Its stair goes on down under the water
def tamber(lo):
    p, n, d = base(lo, 71, [(136, 92, 88, 104, 30), (92, 118, 50, 60, 20)], 14, -14, [(176, 196, 34, 20, 12), (150, 178, 20, 26, 8)]); I = p.I
    way(p, [(50, 126), (96, 122), (150, 116), (196, 112)], d); way(p, [(136, 118), (142, 154)], d)
    for x, y, r, w in ((92, 58, R, 12), (128, 44, G, 13), (166, 52, R, 12), (110, 96, R, 11), (152, 92, G, 12), (196, 86, R, 13)): stilts(p, x, y, w, r, lo)
    for x, y in ((66, 76), (204, 122), (70, 144)): p.tree(x, y, 7)
    for x in (178, 190, 202): I[124:130, x:x + 8] = R; I[124, x:x + 8] = B; I[129, x:x + 8] = B; M.art(I, "Y.G GY.", x + 2, 125, K4); p.block(x, 124, x + 8, 130)                                     # the market nobody lets you touch
    p.rock(150, 156, 6, 4, 3); p.rock(118, 150, 7, 5, 8)
    x, y = 176, 196                                                               # the stair
    if lo: q = M.ell(x, y, 15, 9); I[M.rim(q)] = B; I[q] = R; I[q & (yy % 3 == 0)] = B; I[M.ell(x, y + 1, 8, 5)] = B; p.z('D0', x - 6, y - 3, x + 6, y + 4)
    pier(p, 126, lo, d); return p
UMBER = [('EBB', "EVERY CHAIR IN TOWN IS ON ITS SIDE, AND THE HARBOUR IS A FIELD. WHO DO I SEE ABOUT THAT?", ''), ('M1', "THE STAIR HAS STOPPED GROANING. I CANNOT SLEEP FOR THE QUIET.|HAVE A BUN. HAVE TWO. DO NOT TELL ANYBODY I AM NICE.", 'heal'),
         ('TOM', "MOORINGS? NEVER HEARD OF ANY. THERE IS ONLY THE STAIR, AND NOBODY GOES DOWN THE STAIR.|MY MOTHER SWEPT IT AS FAR AS THE WATER. IT GOES ON. LOW WATER, SOUTH OF THE MARKET.", ''), ('', "BUY SOMETHING OR MOVE ALONG. THERE IS A QUEUE.|THERE IS ALWAYS A QUEUE. YOU ARE IT.", '')]
OTTO = [('M1', "I WENT DOWN NINE STEPS! THEN I REMEMBERED SOMETHING UP HERE.", ''), ('', "THERE IS A CRAB DOWN THERE IN A HAT. HE TAKES YOUR SHOES IF YOU CANNOT PAY.|I HAVE NO SHOES. I AM NOT AFRAID OF HIM.", '')]
UMBER.insert(-1, ('LIT', "SO THAT IS YOUR LAMP. IT WENT ROUND MY BEDROOM ALL NIGHT. I HAVE NOT SLEPT SO WELL IN YEARS.|" + UMBER[-1][1], UMBER[-1][2]))
Area('tamber', 'TAMBER', tamber, lambda st, n: [(1, 128, 112), (2, 70, 122)] + crabs(st, n, (156, 176), (188, 180)) * low(st), lambda st: (32, 125), day='tamber', night='lull', people=[('UMBER', UMBER), ('OTTO', OTTO)],
     doors=[('SWORD', 'stair1', (128, 196), 0, "IT GOES DOWN AND DOWN, AND SOMETHING CLACKS. NOT WITHOUT A SWORD.")], proof=[('BOAT', 'FISH', (128, 112), (70, 122)), ('low', 'D0'), ('high', '!', (176, 196))])
# ---------------------------------------------------------------- Whistle Rock: more holes than rock
def whistle(lo):
    p, n, d = base(lo, 83, [(120, 122, 98, 116, 30)], 14, -14); I = p.I; m = cliff(p, n, [(150, 62, 84, 74, 26), (84, 52, 40, 46, 16)], 26, 14)
    r = random.Random(4)
    for i in range(26):
        x, y = r.randint(60, 226), r.randint(16, 100)
        if m[y, x] and m[min(223, y + 5), x] and m[y - 4, x]: q = M.ell(x, y, 4, 4); I[M.rim(q)] = R; I[q] = B
    gap = (np.abs(yy - 146 - np.sin(xx * .07) * 3) < 9) & (xx > 104) & (d < 6); I[gap] = B; I[gap & ~np.roll(gap, 4, 0)] = R; I[M.rim(gap) & (d < 0)] = B; p.deep |= gap                                    # a cleft right across: only the hook goes over
    ok = (xx > 104) & (yy > 100) & (yy < 146); q = ~m & ok & (d < 0); wall = (np.abs(xx - 106 - np.sin(yy * .2) * 2) < 5) & (yy > 84) & (yy < 158); I[wall] = R; I[wall & CHK] = Y; I[M.rim(wall)] = B; p.solid |= wall
    mouth(p, 168, 110, 'D0'); [p.rock(*a, seed=a[0]) for a in ((60, 168, 7, 5), (92, 184, 6, 4), (208, 176, 7, 5), (190, 126, 5, 4))]
    for a in ((58, 100, 7), (72, 120, 6), (150, 184, 7), (120, 196, 6), (212, 160, 6)): p.tree(*a)
    pier(p, 142, lo, d); way(p, [(50, 142), (100, 170), (152, 170)], d); return p
REED = [('M2', "HEAR THAT? IT IS IN TUNE. FORTY YEARS IT WAS A LITTLE FLAT.|I USED TO THINK IT WAS ME.", ''), ('HOOK', "THAT IS A GOOD HOOK. THERE ARE POSTS ALL OVER THIS ROCK.|FACE ONE, PRESS SPACE, AND MIND YOUR ELBOWS.", ''), ('', "THE ROCK SINGS, DEAR. I ONLY WRITE IT DOWN. BUT SOMETHING IN THE PIPES HAS GOT LOOSE, AND PUFFS.|THERE IS A CLEFT IN THE WAY. PEOPLE USED TO HAVE HOOKS FOR THAT.", '')]
REED.insert(-1, ('LIT', "I SAW A LIGHT IN THE SOUTH LAST NIGHT. TWO BEATS AND A REST. I HAVE WRITTEN IT DOWN.|" + REED[-1][1], REED[-1][2]))
Area('whistle', 'WHISTLE ROCK', whistle, lambda st, n: [(1, 88, 158), ('POST', 160, 122), ('GULL', 182, 176), ('GULL', 218, 170)] + [('C0', 206, 190)] * low(st), lambda st: (32, 141), day='whistle', people=[('REED', REED)], chests=[('WHCHEST', [('WHCHEST', 't_empty', ''), ('', None, 'pearls 15;gift WHCHEST PEARL t_p15')])],
     doors=[('HOOK', 'pipes1', (128, 200), 0, "IT HUMS. YOU ARE NOT READY TO HUM BACK.")], proof=[('BOAT', 'FISH', (88, 158), (160, 166)), ('!', 'D0'), ('from', (160, 129), 'D0'), ('low', (206, 190))])
# ---------------------------------------------------------------- Gloam: mangroves, always dusk
def gloam(lo):
    p, n, d = base(lo, 97, [(80, 124, 60, 90, 22), (184, 92, 58, 84, 22), (176, 188, 34, 26, 12)], 10, -10, [(122, 190, 40, 9, 6)] if lo else (), cut=[(130, 100, 22, 150, 4)]); I = p.I; g = (d < -10); I[g & CHK & (M.noise(7, 5, 9, W, H) > .5)] = B
    r = random.Random(12)
    for i in range(34):
        x, y = r.randint(24, 236), r.randint(18, 206)
        if d[y, x] < -5 and min(abs(x - 58) + abs(y - 126), abs(x - 112) + abs(y - 118), abs(x - 160) + abs(y - 118), abs(x - 184) + abs(y - 96), abs(x - 176) + abs(y - 188), abs(x - 90) + abs(y - 110), abs(x - 96) + abs(y - 150)) > 24 and not p.solid[max(0, y - 6):y + 8, max(0, x - 8):x + 8].any() and abs(y - 118) > 9: p.tree(x, y, r.choice((6, 7, 8))); [M.line(I, x + q, y + 5, x + q * 2, y + 9, R) for q in (-3, 0, 3)]
    x, y = 196, 86; I[y - 38:y, x - 24:x + 22] = R; I[y - 38:y, x - 24:x + 22][(yy[y - 38:y, x - 24:x + 22] % 4 == 0) | ((xx[y - 38:y, x - 24:x + 22] + yy[y - 38:y, x - 24:x + 22] // 4 * 4) % 9 == 0)] = B; I[y - 40:y - 38, x - 26:x + 24] = B; I[y - 60:y - 38, x + 6:x + 14] = R; I[y - 60:y - 38, x + 6] = B; I[y - 60:y - 38, x + 14] = B; I[y - 60, x + 6:x + 15] = B; p.block(x - 25, y - 60, x + 23, y); p.up.append(('works', x, y, 24))
    for q in (-18, 8): I[y - 28:y - 18, x + q:x + q + 9] = B; I[y - 27:y - 19, x + q + 1:x + q + 8] = Y; I[y - 24, x + q:x + q + 9] = B; I[y - 28:y - 18, x + q + 4] = B; p.glow[y - 27:y - 19, x + q + 1:x + q + 8] = True
    mouth(p, x - 1, y, 'D0', 7)
    v = M.ell(108, 118, 9, 6); I[M.rim(v)] = R; I[v] = B; I[M.ell(108, 118, 5, 3)] = Y; I[M.ell(108, 118, 3, 2)] = B; p.z('VENT', 102, 114, 114, 122)
    pier(p, 126, lo, d); way(p, [(50, 126), (108, 118)], d); way(p, [(156, 118), (190, 94)], d); return p
WICK = [('M3', "THE BIG LAMP DOWN THERE IS LIT, AND NOTHING IS EATING IT. I COULD READ, IF I COULD READ.", ''), ('SAIL', "THAT IS SAILCLOTH! STAND WHERE THE GROUND BREATHES, OVER THERE, AND HOLD ON TO THE CORNERS.", ''), ('', "IT IS ALWAYS EVENING HERE. WE MADE ALL THE LAMPS THERE ARE, ONCE. THEN SOMETHING GOT INTO THE WORKS THAT LIKES THEM.|THE WORKS ARE OVER THE WATER. THE GROUND BLOWS UPWARD HERE, BUT ONE WOULD NEED A SAIL.", '')]
Area('gloam', 'GLOAM', gloam, lambda st, n: [(1, 74, 120), ('CRAB', 96, 160)] + [('C0', 176, 186)] * low(st), lambda st: (32, 125), day='gloam', night='gloam', people=[('WICK', WICK)], chests=[('GLCHEST', [('GLCHEST', 't_empty', ''), ('', None, 'pearls 15;gift GLCHEST PEARL t_p15')])], wind=(4, 0, 4, 0),
     doors=[('SAIL', 'works1', (128, 200), 0, "SHUT. IT HUMS TO ITSELF.")], proof=[('BOAT', 'FISH', (74, 120), 'VENT'), ('!', 'D0'), ('from', (164, 118), 'D0'), ('low', (176, 186))])
# ---------------------------------------------------------------- the Perpetua: a liner that ran aground and never noticed
def perpetua(lo):
    p, n, d = base(lo, 109, [(128, 158, 104, 66, 24), (70, 130, 40, 40, 14)], 14, -16); I = p.I
    hull = M.poly([(52, 66), (232, 58), (240, 64), (222, 118), (84, 118), (62, 96)]); I[M.rim(hull)] = B; I[hull] = Y; I[hull & (yy > 98)] = R; I[hull & (yy == 98)] = B; I[hull & (yy > 98) & CHK & (xx % 9 < 2)] = B
    for x in range(78, 226, 10): q = M.ell(x, 84, 2.4, 2.4); I[M.rim(q)] = R; I[q] = B; p.glow |= q
    dk = (yy > 40) & (yy < 63) & (xx > 92) & (xx < 206); I[dk] = Y; I[dk & (yy % 7 == 5)] = B; I[dk & (yy % 7 < 4) & (yy % 7 > 0) & (xx % 6 < 3)] = B; I[M.rim(dk)] = B
    for x in (116, 146, 176): f = (abs(xx - x - (40 - yy) * .16) < 7) & (yy > 12) & (yy < 41); I[f] = R; I[f & (yy < 19)] = B; I[f & (yy > 21) & (yy < 25)] = Y; I[M.rim(f)] = B; p.solid |= f
    p.solid |= hull | dk; p.up.append(('ship', 146, 90, 90)); M.say(I, 'PERPETUA', 128, 89, B)
    mouth(p, 150, 118, 'D0', 8); I[118:121, 138:163] = B
    for x, y in ((60, 160), (206, 170), (108, 190), (172, 188)): p.tree(x, y, 7)
    for x, y in ((92, 134), (196, 138)): I[y - 6:y, x - 7:x + 8] = np.where(xx[y - 6:y, x - 7:x + 8] // 3 % 2 == 0, R, Y); I[y - 7, x - 8:x + 9] = B; I[y:y + 5, x] = B; p.block(x - 3, y - 2, x + 4, y + 4)                                  # sunshades
    p.rock(220, 150, 6, 4, 2); p.rock(86, 172, 6, 4, 4); pier(p, 142, lo, d); way(p, [(50, 142), (112, 148), (150, 124)], d); return p
DUCHESS = [('EBB', "THE TIDE IS OUT, DEAR. IT WILL MAKE THE LANDING MUCH EASIER.", ''), ('M4', "WE HAVE STOPPED ROLLING. ARE WE IN PORT? NO, DO NOT TELL ME. I HAVE NOT FINISHED MY HOLIDAY.", ''), ('', "WE SAILED ON A TUESDAY. FOR A FORTNIGHT.|THAT WAS MY GRANDMOTHER. BUT I STILL DRESS FOR DINNER.", '')]
PURSER = [('M4', "SHE LIES STILL. I HAVE PUT IT IN THE LOG. I HAD TO LOOK UP THE WORD.", ''), ('LANTERN', "A LANTERN! THAT WILL SEE TO THE BRAMBLES. THEY CAME ABOARD WITHOUT A TICKET.|HIT THEM ONCE, AND STAND BACK.", ''), ('', "THE HOLD IS CLOSED TO PASSENGERS. ALSO TO CREW. IT HAS GROWN SHUT.|IT ROLLS DOWN THERE, AS IF WE WERE AT SEA. WE ARE NOT. DO NOT TELL THE DUCHESS.", '')]
Area('perpetua', 'THE PERPETUA', perpetua, lambda st, n: [(1, 76, 146), (2, 108, 132), ('BRAM', 150, 128), ('BRAM', 138, 127), ('BRAM', 162, 127)], lambda st: (32, 141), day='perpetua', night='lull', people=[('DUCHESS', DUCHESS), ('PURSER', PURSER)], doors=[('LANTERN', 'hold1', (128, 200), 0, "TOO MANY THORNS, AND TOO DARK BEHIND THEM.")], proof=[('BOAT', 'FISH', 'D0', (92, 146), (126, 134))])
# ---------------------------------------------------------------- Cinder: a volcano, a hot lagoon, a potter
def cinder(lo):
    p, n, d = base(lo, 127, [(130, 116, 104, 124, 30)], 14, -15); I = p.I; m = cliff(p, n, [(150, 58, 76, 72, 22)], 30, 24, (R, Y), R, B, Y)
    cr = M.ell(150, 34, 26, 12); I[M.rim(cr)] = B; I[cr] = Y; I[cr & (M.noise(4, 3, 6, W, H) > .5)] = R; p.glow |= cr
    for a, b in ((140, 44), (168, 42)): t = np.abs(xx - a - np.sin(yy * .2) * 4) < 3; t &= (yy > b) & (yy < 84); I[t] = Y; I[M.rim(t)] = B; p.glow |= t
    lag = blob(166, 124, 52, 40, 12, n) < 0; lag &= ~m; I[lag] = G; I[lag & (TX > .8)] = Y; I[M.rim(lag) & ~m] = B; I[lag & (M.noise(5, 4, 3, W, H) > .74)] = Y; p.deep |= lag; p.bed |= lag & (np.abs(xx - 160) < 14)
    I[lag & (np.abs(xx - 160) < 12) & (yy % 6 < 2)] = B; mouth(p, 160, 101, 'D0', 8)
    x, y = 82, 96; k = M.ell(x, y - 10, 14, 14) & (yy < y); I[M.rim(k)] = B; I[k] = R; I[k & (yy % 4 == 0)] = B; I[y - 7:y, x - 4:x + 4] = B; I[y - 4:y, x - 2:x + 2] = Y; p.glow[y - 4:y, x - 2:x + 2] = True; p.block(x - 14, y - 22, x + 14, y); p.up.append(('house', x, y, 0))
    for q in range(5): M.art(I, ".BB. BRRB BYYB .BB.", 100 + q * 7, 92, K4)
    p.block(99, 91, 136, 97); [p.tree(*a) for a in ((58, 80, 6), (62, 160, 7), (120, 182, 7), (206, 170, 6))]; [p.rock(*a, seed=a[0]) for a in ((92, 170, 7, 5), (160, 176, 6, 4), (220, 130, 6, 5))]
    pier(p, 126, lo, d); way(p, [(50, 126), (104, 124), (150, 160), (160, 150)], d); return p
ASH = [('M5', "MY KILN DREW PERFECTLY LAST NIGHT. A BOWL CAME OUT ROUND. I HAVE NO IDEA WHAT TO DO WITH IT.", ''), ('ANCHOR', "HEAVY THING YOU HAVE THERE. THE LAGOON IS WARM. WALK IN, WHERE THE STEPS ARE. HOLD YOUR BREATH. IT IS NOT FAR.", ''), ('', "WHAT? I AM BUSY. EVERYTHING I MAKE COMES OUT LOPSIDED, SINCE THE MOUNTAIN GOT HICCUPS.|THE DOOR IS UNDER THE LAGOON SIDE. YOU FLOAT, I EXPECT. NICE PEOPLE DO.", '')]
Area('cinder', 'CINDER', cinder, lambda st, n: [(1, 92, 110), ('CRAB', 130, 172)] + [('C0', 200, 188)], lambda st: (32, 125), day='cinder', night='lull', people=[('ASH', ASH)], chests=[('CICHEST', [('CICHEST', 't_empty', ''), ('', None, 'pearls 20;gift CICHEST PEARL t_p20')])],
     doors=[('ANCHOR', 'kiln1', (128, 200), 0, "TOO HOT.")], proof=[('BOAT', 'FISH', (92, 110), (200, 188)), ('!', 'D0'), ('heavy', 'D0')])
ST.SAID.update(t_p15=[['FIFTEEN PEARLS! THEY HAVE', 'BEEN COUNTED BEFORE, BY', 'SOMEBODY WITH COLD FINGERS.']], t_p20=[['TWENTY PEARLS, STILL WARM.']])
