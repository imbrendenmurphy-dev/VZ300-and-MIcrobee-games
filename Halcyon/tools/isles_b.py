"""The fifteen small islands: one good idea each.  (tools/areas.py: Area; the brushes are in isles_a.py)"""
import numpy as np, random, math
import land as L, story as ST
from land import M, W, H, xx, yy, V, TX, CHK, G, Y, B, R, Paint, blob, fbm, water, ground, jetty, boat, house, light, fig
from areas import Area, low, crabs
from isles_a import base, pier, cliff, mouth, way, steps, stilts, K4, F
F.update(PIP=fig("...LLLL... ..LTTTTL.. .LTTTTTTL. .LSLSSLSL. ..LSSSSL.. ..LCCCCL.. .LSCCCCSL. ..LCCCCL.. ..LTLLTL.. ..LL..LL.."), SEAL=fig("....LLLL.... ...LCCCCL... ..LCLCCLCL.. ..LCCLLCCL.. ..LSSCCSSL.. ...LCCCCL... ..LCCCCCCL.. .LCCCSSCCCL. LCCCCSSCCCCL LLLLLLLLLLLL"), MAUD=fig("..LLLLLL.. .LSSTTSSL. LLLLLLLLLL .LSLSSLSL. .LSSSSSSL. ..LTTTTL.. .LCCTTCCL. LSCCCCCCSL .LCCCCCCL. .LCCLLCCL. .LCCLLCCL. .LLL..LLL."),
    GHOST=fig("...SSSS... ..S....S.. .S.L..L.S. .S......S. .S..LL..S. ..S....S.. .S.SSSS.S. S..S..S..S S........S S.S.SS.S.S .S.S..S.S. .........."), HALF=fig("...LLLL... ...LTTL... ...LTTL... .LLLLLLLL. .LSLSSLSL. .LSSLLSSL. ..LSSSSL.. .LTTSSTTL. LSTTSSTTSL .LTTTTTTL. .LTTLLTTL. .LLL..LLL."), MARBLE=fig(".LLLL. LSCCCL LCTTCL LCCTSL LSCCCL .LLLL."), KEEPER=fig("...LLLL... ..LTTTTL.. .LLLLLLLL. .LSLSSLSL. .LSSSSSSL. .LSSSSSSL. .LLSSSSLL. LSLLSSLLSL .LLLLLLLL. .LLLLLLLL. .LLLLLLLL. .LLL..LLL."),
    PERRY=fig("...LLLL... ..LTSSTL.. .LTSSSSTL. .LSLSSLSL. .LSSSSSSL. ..LCCCCL.. .LCSSSSCL. LSCSSSSCSL .LCSSSSCL. .LCCCCCCL. LCCCCCCCCL LLLLLLLLLL"), GOAT=fig("LL.LL......... LSL.LSLLLLLLL. .LSSSLSSSSSSSL LSLSSSSSSSSSSL LSSSSSSSSSSSSL .LLLLSSSSSSSL. ....LSLSLLSLSL ....LSLSL.LSLS ....LL.LL.LLLL"), TANSY=fig("..LLLLLL.. .LLTTTTLL. .LTTTTTTL. .LSLSSLSL. .LSSSSSSL. ..LSTTSL.. .LLLSSLLL. LSLLLLLLSL .LLLLLLLL. .LLLLLLLL. LLLLLLLLLL LLLLLLLLLL"),
    BELL=fig("......LL...... .....LYYL..... ....LSSSSL.... ...LSSSSSSL... ...LSTSSTSL... ...LSTSSTSL... ...LSSSSSSL... ..LSSSSSSSSL.. ..LSTTTTTTSL.. .LSSSSSSSSSSL. LLLLLLLLLLLLLL ......TT......".replace('Y', 'S')), HAT=fig("....LLLLL... ...LTTTTTL.. ...LTTTTTL.. LLLLSSSSSLLL .LLLLLLLLLL."), PIPE=fig("LL......LLLL LSLLLLLLTTTL .LLSSSSLTTTL ...LLLLLTTL. ........LLL."), GHEART=F['HEART'], GSALT=fig("..LLLL.. ..LTTL.. .LSSSSL. LSSSSSSL LSLSSLSL LSSSSSSL .LLLLLL."), GTOY=fig("..LLL.. .LTTTL. .LCCCL. .LSSSL. .LTTTL. .LSSSL. LLTTTLL LLLLLLL"))
# ---------------------------------------------------------------- the Tooth: a rock like a tooth, and posts all the way up (the hook lets go 7 short of a post, up or down, and 12 to a side: that must be on the ledge; tools/prove.py looks)
def tooth(lo):
    p, n, d = base(lo, 141, [(90, 150, 66, 60, 20)], 12, -12); I = p.I; m = cliff(p, n, [(156, 84, 56, 118, 14)], 40, 5, (Y, Y), Y, B, B); I[m & (yy < 60) & CHK & (xx < 140)] = R
    for x0, y0, x1, y1 in ((118, 100, 146, 122), (166, 50, 196, 62), (118, 52, 146, 64), (150, 16, 186, 30)): I[y0:y1, x0:x1] = G; I[y1:y1 + 3, x0:x1] = R; I[y0 - 1, x0:x1] = B; I[y1 + 3, x0:x1] = B; I[y0:y1, [x0 - 1, x1]] = B; p.solid[y0:y1, x0:x1] = False; p.deep[y0:y1, x0:x1] = False
    [p.tree(*a) for a in ((60, 140, 6), (72, 176, 7))]; p.rock(112, 178, 6, 4, 3); pier(p, 158, lo, d); return p
Area('tooth', 'THE TOOTH', tooth, lambda st, n: [('POST', 132, 122), ('POST', 192, 94), ('POST', 122, 60), ('POST', 180, 24), ('POST', 172, 98), ('C0', 158, 24), ('GULL', 96, 160)] if False else [('C0', 156, 26), ('POST', 132, 111), ('POST', 132, 168), ('POST', 184, 60), ('POST', 128, 55), ('POST', 176, 20), ('GULL', 96, 160)], lambda st: (32, 157), day='whistle',
     chests=[('TOOTH', [('TOOTH', 't_empty', ''), ('', None, 'heart;gift TOOTH GHEART t_heart')])], proof=[('BOAT', 'FISH', (104, 160)), ('!', (156, 26))])
# ---------------------------------------------------------------- Little Callow: somebody has built a lighthouse as high as a knee
def little(lo):
    p, n, d = base(lo, 151, [(128, 118, 72, 84, 26)], 16, -13); I = p.I
    stilts(p, 104, 82, 12, G, lo); x, y = 160, 100; I[y - 16:y, x - 4:x + 4] = np.where((yy[y - 16:y, x - 4:x + 4] // 4) % 2 == 0, R, Y); I[y - 18:y - 16, x - 5:x + 5] = B; I[y - 21:y - 18, x - 2:x + 2] = G; I[y - 23:y - 21, x - 3:x + 3] = R; I[y - 16:y, [x - 5, x + 4]] = B; p.block(x - 5, y - 8, x + 5, y); p.up.append(('light', x, y, 5))
    for a in ((84, 116, 7), (176, 132, 7), (112, 160, 7), (150, 60, 7)): p.tree(*a)
    p.rock(140, 150, 5, 4, 3); pier(p, 118, lo, d, 60); way(p, [(60, 118), (130, 112)], d); return p
PIP = [('PIPDONE', "I AM GOING TO BE YOU WHEN I AM BIG. YOU CAN BE SOMETHING ELSE.", ''), ('MARBLE', "IT FITS! LOOK! IT GOES ROUND!|SHIPS CAN SEE ME NOW. LITTLE ONES. HERE, THIS WAS IN THE SAND. IT BEATS A BIT.", 'set PIPDONE;heart;song FOUND'), ('LIT', "YOU ARE THE ONE FROM THE BIG LAMP! I MADE A LITTLE ONE. IT HAS NO GLASS.|A MARBLE WOULD DO. THE MAN AT THE BAZAAR HAS A GREEN ONE. HE KNOWS I LOOK AT IT.", ''), ('', "MY LAMP IS OUT. SO IS YOURS. WE COULD BE A CLUB.", '')]
Area('little', 'LITTLE CALLOW', little, lambda st, n: [(1, 142, 112)] + crabs(st, n, (110, 186)) * low(st), lambda st: (32, 117), day='callow', night='lull', people=[('PIP', PIP)], proof=[('BOAT', 'FISH', (142, 112))])
# ---------------------------------------------------------------- the Choir: rocks where the seals sing, after dark
def choir(lo):
    p, n, d = base(lo, 163, [(110, 128, 66, 64, 18), (190, 84, 24, 22, 8), (200, 160, 26, 22, 8), (96, 44, 24, 18, 8)], 14, -99, [(160, 110, 40, 40, 14)] if lo else ()); I = p.I; r = random.Random(3)
    for a in ((90, 100, 12, 7), (136, 104, 12, 7), (112, 146, 13, 8), (190, 74, 11, 7), (202, 152, 11, 7), (96, 38, 10, 6), (74, 142, 9, 6), (142, 146, 9, 6)): p.rock(*a, seed=a[0])
    pier(p, 124, lo, d); return p
SEAL = [('NIGHT SUN', "OO. OOOO. OO.|IT IS THE ONE ABOUT THE HERRING.", ''), ('NIGHT', "OOOO. OO. OOOO.|THEY SING THE SUN DOWN, AND THE MOON UP, AND IF ASKED, THE OTHER WAY ROUND.|BLOW ALONG WITH THEM. THE CONCH KNOWS THE KEY.", ''), ('', "IT LOOKS AT YOU AS IF YOU HAD COME EARLY TO A PARTY. IT IS NOT DARK YET.", '')]
Area('choir', 'THE CHOIR', choir, lambda st, n: [(1, 110, 126), (1, 90, 112), (1, 134, 118)] + ([(1, 74, 154), (1, 142, 158)] if n else []), lambda st: (32, 123), day=None, night='choir', people=[('SEAL', SEAL)],
     conch=[('NIGHT !SUN', "ALL OF THEM STOP. ONE COUGHS. THEN THEY SING IT AGAIN, SLOWLY, FOR YOU.|THE SONG OF THE SUN AND THE MOON! RETURN, AND THEN LEFT: NIGHT IS DAY, AND DAY IS NIGHT.", 'set SUN;song SUN;keep')], proof=[('BOAT', 'FISH', (110, 126))])
# ---------------------------------------------------------------- the Salt Cellar: white pans, and a mine with crabs in it
def salt(lo):
    p, n, d = base(lo, 173, [(126, 118, 88, 100, 26)], 14, -99); I = p.I; m = cliff(p, n, [(170, 66, 48, 44, 14)], 22, 8, (Y, Y), Y, B, B); mouth(p, 170, 98, None, 8)
    for i in range(3):
        for j in range(3): x, y = 62 + i * 26, 128 + j * 20; q = (abs(xx - x) < 11) & (abs(yy - y) < 7) & (d < -4); I[M.rim(q)] = R; I[q] = (G, Y, G)[(i + j) % 3]; I[q & (TX > .7)] = Y
    for x, y in ((84, 84), (104, 74), (70, 100)): t = M.poly([(x - 11, y), (x, y - 14), (x + 11, y)]); I[M.rim(t)] = B; I[t] = Y; I[t & (xx > x + 2) & CHK] = B; p.solid |= t
    pier(p, 118, lo, d); return p
MAUD = [('SALTDONE', "SALT. THE SEA LEAVES IT BEHIND, AND NEVER ASKS FOR IT BACK.", ''), ('CLEAR', "NOT ONE LEFT! AND THEY KEPT MY PICKAXE SO CLEAN.|TAKE THESE. AND TAKE HOB A POUND OF SALT, AND TELL HIM IT IS FROM NOB. OR THE OTHER WAY ROUND.", 'set SALTDONE;pearls 20;gift SALT GSALT t_salt'), ('', "I DIG SALT. CRABS LIKE SALT. IT HAS NOT BEEN AN EASY YEAR.|SEE THEM OFF FOR ME? ALL FIVE. I COUNTED. THEN I CLIMBED UP HERE.", '')]
MAUD.insert(-1, ('LIT', "SAW YOUR LAMP LAST NIGHT. SO DID THE CRABS. THEY WAVED.|" + MAUD[-1][1], MAUD[-1][2]))
Area('salt', 'SALT CELLAR', salt, lambda st, n: [(1, 130, 96)] + [('CRAB', x, y, '!SALTDONE') for x, y in ((150, 120), (176, 116), (160, 146), (120, 176), (190, 140))], lambda st: (32, 117), day='post', night='lull', people=[('MAUD', MAUD)], proof=[('BOAT', 'FISH', (130, 96), (160, 146), (190, 140))])
# ---------------------------------------------------------------- the Marigold: a wreck.  Her captain has not been told
def marigold(lo):
    p, n, d = base(lo, 181, [(90, 122, 62, 60, 20)], 12, -14, [(180, 150, 50, 40, 14)]); I = p.I
    h = M.poly([(120, 122), (214, 96), (232, 104), (218, 142), (150, 152), (128, 142)]); I[M.rim(h)] = B; I[h] = R; I[h & ((yy + xx // 4) % 5 == 0)] = B; I[h & (blob(180, 124, 22, 20, 12, n) < 0)] = B
    for x, y0, y1 in ((150, 60, 118), (192, 46, 104)): I[y0:y1, x:x + 3] = R; I[y0:y1, x + 3] = B; I[y0 + 10:y0 + 12, x - 14:x + 18] = R; M.art(I, "YYYYYYYYYYYY YYYYYYYYYYY .YYYYYYYY.Y ..YYY.YYY .YY...YY ..Y....Y", x - 12, y0 + 12, K4)
    p.solid |= h; p.up.append(('ship', 176, 120, 50))
    for a in ((70, 100, 7), (92, 148, 7), (62, 146, 6)): p.tree(*a)
    x, y = 184, 160; pier(p, 122, lo, d); way(p, [(48, 122), (100, 126)], d); return p
CAPT = [('EBB', "THE SEA HAS GONE. THEN I MAY GET DOWN, I SUPPOSE. ONE HATES TO BE THE FIRST.", ''), ('MARIG', "YOU OPENED IT? AND THERE WAS A HEART IN IT? MINE, I EXPECT. KEEP IT, KEEP IT. YOU ARE USING IT.", ''), ('', "WE ARE NOT SINKING. WE ARE RESTING. DO TELL THE CREW, IF YOU SEE THE CREW.|THERE IS A CHEST UNDER THE BOW, WHEN THE WATER IS LOW. I CANNOT LIFT THE LID. I CANNOT LIFT ANYTHING.", '')]
Area('marigold', 'THE MARIGOLD', marigold, lambda st, n: ([(1, 116, 118)] if n else []) + [('C0', 196, 168)] * low(st) + crabs(st, n, (160, 168)) * low(st), lambda st: (32, 121), day=None, night='gloam', people=[('GHOST', CAPT)], chests=[('MARIG', [('MARIG', 't_empty', ''), ('', None, 'heart;gift MARIG GHEART t_heart')])], proof=[('BOAT', 'FISH', (116, 118)), ('low', (196, 168)), ('high', '!', (196, 168))])
# ---------------------------------------------------------------- the Bazaar: a shop on a raft
def bazaar(lo):
    p = Paint(); I = p.I; n = fbm(30, 193); d = np.maximum(np.abs(xx - 128) - 84, np.abs(yy - 118) - 46).astype(float); water(p, d + 0., d, False, 194); q = d < 0; I[q] = R; I[q & (yy % 6 == 0)] = B; I[q & (yy % 6 > 0) & ((xx + yy // 6 * 17) % 34 == 0)] = B; I[M.rim(q)] = B; I[q & (np.abs(d) < 3)] = Y; p.solid |= (d < 0) & (d > -3)
    for x in range(52, 212, 22): e = M.ell(x, 166, 9, 5); I[M.rim(e)] = B; I[e] = G; I[e & (yy < 164)] = Y; p.deep |= e
    for x0, x1, c in ((62, 116, R), (140, 194, G)): I[78:98, x0:x1] = np.where((xx[78:98, x0:x1] - x0) // 6 % 2 == 0, c, Y); I[98:101, x0:x1] = np.where((xx[98:101, x0:x1] - x0) % 6 < 3, c, B); I[77, x0:x1] = B; I[78:112, [x0, x1 - 1]] = B; I[101:112, x0 + 1:x1 - 1] = B; I[106:112, x0:x1] = Y; I[112, x0:x1] = B; p.block(x0, 78, x1, 113); p.up.append(('stall', (x0 + x1) // 2, 112, 24))
    M.art(I, "R.G.Y.R RRGGYRR", 74, 103, K4); M.art(I, "G.Y..R. GGYYRRR", 156, 103, K4); [M.art(I, ".BBB. BYYYB BYRYB BYYYB .BBB.", x, 60 + (x % 3), K4) for x in (70, 98, 126, 154, 182)]; M.line(I, 60, 60, 196, 60, B); p.block(40, 60, 216, 66)
    pier(p, 126, False, d, 46); p.solid[119:132, 42:56] = False; p.deep[119:132, 42:56] = False; I[121:131, 42:50] = R; p.z('S0', 82, 113, 96, 120); p.z('S1', 160, 113, 174, 120); p.z('S2', 122, 113, 134, 120); return p
HALFP = [('M5', "BUSINESS IS TERRIBLE. EVERYBODY IS HAPPY.", ''), ('', "HALFPENNY, OF HALFPENNY AND SON. I AM THE SON. OF HALFPENNY I HAVE HEARD NOTHING.|LEFT HAND, MARBLES. RIGHT HAND, HEARTS. IN BETWEEN, ADVICE. ALL PRICES ARE FINAL, AND TOO HIGH.", '')]
Area('bazaar', 'THE BAZAAR', bazaar, lambda st, n: [(1, 128, 98)], lambda st: (32, 125), day='bazaar', night='lull', people=[('HALF', HALFP)],
     spots=[('BUY: MARBLE 10 P', [('MARBLE', "ONE MARBLE A CUSTOMER. THERE WAS ONLY THE ONE.", ''), ('!P10', "TEN PEARLS. IT IS A VERY GREEN MARBLE.", ''), ('', None, 'pearls -10;gift MARBLE MARBLE t_marble')]), ('BUY: HEART 40 P', [('BZHEART', "I ONLY HAD THE ONE, AND NOW I MISS IT.", ''), ('!P40', "FORTY PEARLS. IT HAS HARDLY BEEN USED.", ''), ('', None, 'pearls -40;heart;gift BZHEART GHEART t_heart')]),
            ('BUY: ADVICE 5 P', [('!P5', "ADVICE IS FIVE PEARLS. THAT ONE WAS FREE.", ''), ('!M1', "UNDER THE WATER, EVERY ROOM HAS TWO FLOORS. BLOW, AND TAKE THE OTHER.", 'pearls -5'), ('!M2', "IF THE WIND BLOWS THE WRONG WAY, HIT WHATEVER TELLS IT WHERE TO GO.", 'pearls -5'), ('!M3', "MOTHS CANNOT ABIDE A LIGHT. NOR LEAVE ONE ALONE.", 'pearls -5'), ('!M4', "WHEN SHE ROLLS, BE HEAVY. OR BE BEHIND SOMETHING.", 'pearls -5'), ('!M5', "HOT THINGS ARE SOFT. COLD THINGS CRACK. THIS IS ALSO TRUE OF UNCLES.", 'pearls -5'), ('', "GO HOME, THEN. BLOW THE TIDE OUT. ALL OF IT.", 'pearls -5')])], proof=[('BOAT', 'FISH', (128, 124), 'S0', 'S1')])
# ---------------------------------------------------------------- the Sieve: a reef like a maze, only there at low water
def sieve(lo):
    p, n, d = base(lo, 199, [(52, 122, 34, 34, 10)], 8, -10); I = p.I
    r = random.Random(7); cw, ch = 11, 9; ox, oy = 88, 26; todo = [(0, 5)]; seen = {(0, 5)}; op = set()
    while todo:
        x, y = todo[-1]; nb = [(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < 7 and 0 <= y + b < 9 and (x + a, y + b) not in seen]
        if not nb: todo.pop(); continue
        q = r.choice(nb); op.add(((x, y), q)); seen.add(q); todo.append(q)
    m = np.zeros((H, W), bool); at = lambda c: (ox + 10 + c[0] * 21, oy + 8 + c[1] * 20)
    for a, b in list(op) + [((-1, 5), (0, 5))]: (x0, y0), (x1, y1) = at(a), at(b); x0 = max(x0, 72); m |= (xx > min(x0, x1) - 7) & (xx < max(x0, x1) + 7) & (yy > min(y0, y1) - 5) & (yy < max(y0, y1) + 5)
    if lo: e = m; I[e] = Y; I[e & (TX > .7)] = R; I[M.rim(e) & (d > -8)] = G; p.deep[e] = False; p.maze = [at(c) for c in seen]
    else: I[M.rim(m) & (TX > .6)] = G
    p.tree(52, 100, 6); pier(p, 126, lo, d, 34, True); return p
Area('sieve', 'THE SIEVE', sieve, lambda st, n: [('C0', 224, 34), ('C1', 98, 194), ('CRAB', 162, 114), ('CRAB', 140, 54)] if low(st) else [], lambda st: (32, 125), day=None, chests=[('SIEVE1', [('SIEVE1', 't_empty', ''), ('', None, 'pearls 25;gift SIEVE1 PEARL t_p25')]), ('SIEVE2', [('SIEVE2', 't_empty', ''), ('', None, 'pearls 15;gift SIEVE2 PEARL t_p15')])], proof=[('BOAT', 'FISH'), ('low', (224, 34), (98, 194))])
# ---------------------------------------------------------------- the Quiet: only there by night.  Another lamp, and somebody who kept it
def quiet(lo):
    p, n, d = base(lo, 211, [(130, 116, 78, 92, 26)], 14, -12); I = p.I; light(p, 160, 96); p.zones = [z for z in p.zones if z[0] != L.Z['LAMP']]
    fog = (M.noise(26, 5, 5, W, H) > .58) & CHK; I[fog & (yy > 60)] = Y
    for a in ((90, 90, 7), (108, 160, 7), (184, 140, 6)): p.tree(*a)
    for x, y in ((112, 104), (128, 100), (104, 120)): I[y - 7:y, x - 3:x + 4] = Y; I[y - 8, x - 2:x + 3] = Y; I[M.rim((abs(xx - x) < 4) & (yy > y - 8) & (yy < y))] = B; p.block(x - 3, y - 5, x + 4, y)
    pier(p, 124, lo, d, 58); return p
OLDK = [('LETTER2', "THERE IS ALWAYS SOMEBODY. WHEN THERE IS NOT, IT IS US.", ''), ('M3', "I KEPT THIS LAMP BEFORE THERE WAS A CALLOW. IT WENT OUT. SO DID I. ONE GETS USED TO IT.|A MAN CAME BY WITH A SHELL. OLD, AND IN A HURRY. HE LEFT THIS WITH ME. HE SAID, IF SOMEBODY SMALL COMES.", 'gift LETTER2 GLETTER t_letter2'), ('', "YOU HAVE A LIGHT ON YOUR SIDE. I SEE IT FROM HERE. IT GOES ROUND.|COME AGAIN WHEN YOU HAVE BEEN IN THE DARK A WHILE.", '')]
Area('quiet', 'THE QUIET', quiet, lambda st, n: [(1, 146, 108)], lambda st: (32, 123), day=None, night='gloam', people=[('KEEPER', OLDK)], proof=[('BOAT', 'FISH', (146, 108))])
# ---------------------------------------------------------------- Pear Island: one garden, all pears
def pear(lo):
    p, n, d = base(lo, 223, [(130, 116, 84, 98, 26)], 14, -12); I = p.I; stilts(p, 174, 74, 13, R, lo)
    for i, (x, y) in enumerate(((86, 64), (116, 54), (146, 60), (76, 94), (106, 90), (136, 96), (90, 150), (120, 156), (150, 150), (180, 132))): p.tree(x, y, 8); [M.art(I, "Y YY YY", x + a, y + b, K4) for a, b in ((-5, -2), (1, -5), (3, 1))]
    pier(p, 122, lo, d); way(p, [(50, 122), (130, 122), (172, 84)], d); return p
PERRY = [('M2 !PEARH', "PEARS ARE LATE THIS YEAR. SO WAS HE, ALWAYS. HE PLANTED ONE FOR EACH TIME HE WAS LATE.|TAKE THE LAST OF THE JAM. IT IS GOOD FOR THE HEART. IT WAS HIS RECIPE, AND HE NEVER WROTE DOWN HOW MUCH SUGAR.", 'set PEARH;heart;song FOUND'), ('', "EAT A PEAR. EAT TWO. SOMEBODY HAS TO.", 'heal')]
PERRY.insert(-1, ('LIT', "CALLOW LIGHT IS BACK. HE USED TO SAY HE COULD NOT BE LATE WITH THAT TO STEER BY. HE MANAGED.|" + PERRY[-1][1], PERRY[-1][2]))
Area('pear', 'PEAR ISLAND', pear, lambda st, n: [(1, 154, 88)], lambda st: (32, 121), day='callow', night='lull', people=[('PERRY', PERRY)], proof=[('BOAT', 'FISH', (154, 88))])
# ---------------------------------------------------------------- One Goat: it ate the rest of the name
def goat(lo):
    p, n, d = base(lo, 233, [(128, 118, 80, 88, 26)], 14, -12); I = p.I; I[84:96, 118:130] = B; I[85:95, 119:129] = Y; I[85:95, 121:129:3] = B
    for x in range(88, 170, 12): I[140:148, x:x + 3] = R; I[143, x:x + (7 if x % 24 else 12)] = R; I[139, x:x + 3] = B
    for x, y in ((90, 80), (166, 90), (176, 126)): I[y - 4:y, x:x + 4] = R; I[y - 5, x:x + 4] = Y; p.block(x, y - 4, x + 4, y)                                                   # it has eaten the trees
    pier(p, 120, lo, d); return p
GOATR = [('GOATDONE', "MEH.|(FRIENDLY.)", ''), ('BAG', "MEH?|MEH! MEHEHEH.|IT EATS THE FISH, AND YOUR BAG, AND THEN BRINGS YOU WHAT IT COULD NOT EAT.", 'nobag;pearls 30;gift GOATDONE PEARL t_p30'), ('', "IT EATS YOUR SLEEVE. IT THINKS ABOUT IT. IT WOULD RATHER HAVE HAD A FISH. A SOUPFISH, SAY.", '')]
Area('goat', 'ONE GOAT', goat, lambda st, n: [(1, 126, 116)], lambda st: (32, 119), day='goat', night='lull', people=[('GOAT', GOATR)], proof=[('BOAT', 'FISH', (126, 116))])
# ---------------------------------------------------------------- the School of the Sword.  One teacher; the pupils have all graduated, or run
def school(lo):
    p, n, d = base(lo, 241, [(128, 116, 92, 100, 24)], 12, -14); I = p.I; stilts(p, 104, 62, 14, R, lo); a = M.ell(140, 124, 44, 30); I[M.rim(a)] = B; I[a] = Y; I[a & (TX > .85)] = R
    for x, y in ((92, 110), (92, 138), (190, 110), (190, 138)): I[y - 12:y, x:x + 4] = R; I[y - 14:y - 12, x - 1:x + 5] = B; I[y - 12:y, x + 4] = B; p.block(x - 1, y - 6, x + 5, y)
    for q in ((60, 84, 7), (186, 74, 7), (196, 164, 7), (84, 172, 6)): p.tree(*q)
    pier(p, 124, lo, d); way(p, [(50, 124), (96, 124)], d); return p
TANSY = [('SCHOOL', "YOU MAY SAY YOU WENT HERE. I SHALL SAY I REMEMBER.", ''), ('LESSON3 CLEAR', "I HAVE NOTHING MORE TO TEACH YOU. I HAD ONLY THE THREE LESSONS.|HERE IS YOUR PRIZE. IT IS A HEART. I KNOW IT IS THE WRONG WAY ROUND TO GIVE IT.", 'set SCHOOL;heart;song FOUND;keep'), ('LESSON2 CLEAR', "BETTER! LESSON THREE. ALL OF THEM AT ONCE. LIFE IS LIKE THAT. KEEP STILL, AND LET THE SHIELD LEARN SOMETHING TOO.", 'set LESSON3;own wave3'), ('LESSON1 CLEAR', "NOT BAD. LESSON TWO. THESE FLY. HOLD THE BLOW, AND LET IT GO ALL ROUND.", 'set LESSON2;own wave2'),
         ('LESSON1', "THEY ARE BEHIND YOU. THEY ARE ALWAYS BEHIND YOU. THAT IS THE LESSON.", ''), ('SWORD', "TANSY'S SCHOOL OF THE SWORD. LESSON ONE: CRABS. IN THE RING, PLEASE. WIPE YOUR FEET.", 'set LESSON1;own wave1'), ('', "NO SWORD? THEN IT IS A SCHOOL OF RUNNING ABOUT. COME BACK WITH A SWORD.", '')]
Area('school', 'THE SCHOOL', school, lambda st, n: [(1, 140, 88)], lambda st: (32, 123), day='bazaar', night='lull', code='school', people=[('TANSY', TANSY)], proof=[('BOAT', 'FISH', (140, 88), (140, 130))])
# ---------------------------------------------------------------- the Bell
def bell(lo):
    p, n, d = base(lo, 251, [(126, 122, 74, 84, 22)], 14, -13); I = p.I; x, y = 140, 104; I[y - 34:y + 2, [x - 14, x - 13, x + 13, x + 14]] = R; I[y - 38:y - 34, x - 18:x + 19] = R; I[y - 39, x - 18:x + 19] = B; I[y - 34, x - 18:x + 19] = B; p.block(x - 16, y - 8, x + 17, y + 1); p.up.append(('frame', x, y, 14))
    for a in ((84, 96, 7), (104, 162, 7), (178, 150, 6)): p.tree(*a)
    for a in ((96, 134, 6, 4), (172, 116, 6, 5)): p.rock(*a, seed=a[0])
    pier(p, 126, lo, d); way(p, [(50, 126), (138, 118)], d); return p
BELLR = [('M5', "BONG.|AND UNDER THE SEA, A LONG WAY TO THE SOUTH AND WEST, SOMETHING ANSWERS. UNDER YOUR OWN HOUSE.", 'song BELL'), ('', "BONG.|YOU WAIT. SOMETHING UNDER THE WATER ANSWERS, A LITTLE FLAT.", 'song BELL')]
Area('bell', 'THE BELL', bell, lambda st, n: [(1, 140, 100)] + crabs(st, n, (110, 180)) * low(st), lambda st: (32, 125), day=None, night='gloam', people=[('BELL', BELLR)], proof=[('BOAT', 'FISH', (140, 108))])
# ---------------------------------------------------------------- World's End: a bench, and what somebody left on it
def end(lo):
    p, n, d = base(lo, 263, [(116, 118, 76, 88, 24)], 14, -12); I = p.I; x, y = 150, 100; I[y - 8:y - 5, x - 14:x + 15] = R; I[y - 5, x - 14:x + 15] = B; I[y - 2:y, x - 14:x + 15] = R; I[y, x - 14:x + 15] = B; I[y - 8:y + 4, [x - 13, x + 13]] = B; p.block(x - 15, y - 6, x + 16, y + 1); p.up.append(('bench', x, y, 12))
    M.art(I, ".YYYYYYY. YYYYYYYYY", x - 4, y - 10, K4) if False else None; p.tree(178, 84, 9)
    for a in ((78, 86, 6), (86, 158, 7)): p.tree(*a)
    pier(p, 122, lo, d); way(p, [(50, 122), (146, 108)], d); return p
Area('end', "WORLD'S END", end, lambda st, n: [('C0', 122, 98, 'HATLEFT')] * 0 + [(1, 144, 104, '!GHAT'), (2, 158, 104, 'GHAT')], lambda st: (32, 121), day=None, night='gloam', people=[('HAT', [('', "HIS HAT. IT IS FOLDED, THE WAY HE NEVER FOLDED ANYTHING.|THERE IS A PIPE, TOO. IT IS COLD.|FROM HERE ONE CAN SEE CALLOW LIGHT. JUST. IT MUST HAVE BEEN DARK, THAT NIGHT.", 'gift GHAT HAT t_hat;again')]), ('PIPE', [('', "YOU LEAVE THE PIPE. HE WILL WANT SOMETHING TO COME BACK FOR.", '')])], proof=[('BOAT', 'FISH', (144, 104))])
# ---------------------------------------------------------------- Big Blue: she is asleep at the top, and awake underneath
def whale(lo):
    p = Paint(); n = fbm(34, 271); I = p.I; b = np.minimum(blob(120, 112, 92, 76, 8, n), blob(210, 78, 26, 20, 5, n)); water(p, b, b, False, 272); s = b < 0; I[s] = B; I[s & CHK] = G; I[s & (V < 150 + n * 30) & (TX > .5)] = G; I[M.rim(s)] = Y; I[s & (np.abs(V - 214 - (xx - 120) ** 2 * .004) < 1.6)] = Y
    I[M.ell(58, 122, 5, 4)] = Y; I[M.ell(58, 122, 3, 2)] = B; I[M.ell(150, 84, 7, 4)] = B; p.solid |= M.ell(150, 84, 8, 5); p.solid |= M.ell(58, 122, 6, 5); p.up.append(('whale', 120, 112, 80))
    for i, (x, y) in enumerate(((100, 90), (112, 134), (170, 122), (134, 108), (86, 142))): M.art(I, ".YYY. YRYRY YYYYY", x, y, K4)
    pier(p, 126, False, b, 44); return p
WHALE = [('WHDONE', "HE REMEMBERS THE TUNE?|THEN I SHALL SING IT TO HIM. HE WILL HEAR IT IN A YEAR OR SO. HE IS A SLOW LISTENER. THANK YOU, LITTLE LAMP.", ''), ('WHASK TOMSAID', "HE SAID ... YES?|OH.|OH, AND I HAVE NOTHING TO WEAR.|TAKE THIS. IT HAS BEEN IN MY TEETH SINCE THE LAST KING.", 'set WHDONE;heart;song FOUND'), ('WHASK', "HAVE YOU BEEN TO HIM? HE IS THE GREEN ONE, WITH THE HILL ON HIS BACK. ASK HIM IF HE STILL DANCES.", ''),
         ('TOM', "HELLO, LITTLE LAMP. I WENT ROUND YOU ONCE, IN THE DARK. YOU WERE VERY BRAVE, AND STEERED BADLY.|WOULD YOU CARRY A MESSAGE? TO OLD TOM. ASK HIM IF HE STILL DANCES. SAY IT CASUALLY.", 'set WHASK;keep'), ('', "SHE BREATHES IN. THAT TAKES A WHILE. SHE IS NOT AWAKE ENOUGH TO TALK.", '')]
Area('whale', 'BIG BLUE', whale, lambda st, n: [(1, 72, 122)], lambda st: (32, 125), day='choir', night='choir', people=[('SIGN', WHALE)], proof=[('BOAT', 'FISH', (72, 122))])
# ---------------------------------------------------------------- the Door: it stands on a rock, and is not in anything
def door(lo):
    p, n, d = base(lo, 283, [(82, 122, 56, 56, 18), (192, 110, 44, 72, 14)], 10, -12, cut=[(138, 118, 12, 110, 4)]); I = p.I
    for x, y, z in ((94, 100, 'D0'), (192, 86, 'D1')): I[y - 26:y + 1, x - 10:x + 11] = R; I[y - 23:y + 1, x - 7:x + 8] = B if z == 'D1' else Y; I[y - 12, x + 4] = B; I[M.rim((abs(xx - x) < 11) & (yy > y - 27) & (yy <= y))] = B; p.block(x - 10, y - 14, x - 5, y); p.block(x + 6, y - 14, x + 11, y); p.block(x - 6, y - 14, x + 7, y - 3); p.z(z, x - 5, y - 4, x + 6, y + 1); p.up.append(('door', x, y, 10))
    for a in ((58, 98, 6), (206, 150, 7), (172, 142, 6)): p.tree(*a)
    pier(p, 126, lo, d, 40); return p
Area('door', 'THE DOOR', door, lambda st, n: [(1, 72, 110), ('C0', 196, 124)], lambda st: (32, 125), day=None, night='gloam', people=[('SIGN', [('', "PLEASE CLOSE THE DOOR. THERE IS A DRAUGHT FROM THE OTHER SIDE.", '')])], chests=[('DOORCHEST', [('DOORCHEST', 't_empty', ''), ('', None, 'pearls 30;gift DOORCHEST PEARL t_p30')])],
     doors=[('', 'door', (192, 96), 2, None), ('', 'door', (94, 110), 2, None)], proof=[('BOAT', 'FISH', 'D0', (72, 110)), ('!', (196, 124)), ('from', (192, 96), (196, 124), 'D1')])
ST.SAID.update(t_heart=[['A HEART! IT SETTLES IN NEXT TO', 'YOURS, AND ASKS NO QUESTIONS.']], t_p25=[['TWENTY FIVE PEARLS, AND A', 'SMALL, IRRITATED OYSTER.']], t_p30=[['THIRTY PEARLS! SOMEBODY HAS', 'CHEWED THE CHEST.']], t_marble=[['A GREEN MARBLE. IF YOU LOOK', 'THROUGH IT, EVERYTHING IS AT', 'THE BOTTOM OF THE SEA.']], t_salt=[['A POUND OF SALT. IT WOULD LAST', 'ANYBODY ELSE A YEAR.']],
    t_hat=[["GRANDAD'S HAT. YOU TRY IT ON.", 'IT COMES DOWN OVER YOUR EYES,', 'WHICH IS JUST AS WELL.']], t_letter2=[['MERRIN. THREE KNOTS DOWN, IF', 'I KNOW YOU. I HAVE BEEN WRONG', 'ABOUT THE FOURTH THING.'], ['NOBODY IS UNTYING THE MOON.', 'SHE IS DOING IT HERSELF.'], ['I TIED THEM, FORTY YEARS AGO.', 'I WAS AFRAID OF THE DARK. ONE', 'IS, WITH A LAMP TO KEEP.'], ['THE LAST KNOT IS UNDER OUR OWN', 'KITCHEN. WHAT YOU DO WITH IT', 'IS NOT FOR ME TO SAY. GRANDAD']])
