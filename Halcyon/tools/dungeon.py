"""The five drowned places and the cellar: rooms of 16 x 14 squares, 16 dots each, painted so that one does not see the squares.  Two states each (s_tide), and something of its own that changes them (src/dungeon.asm: KIND).
  # wall   . floor   ~ always deep   a floor, deep in state 1   b deep, floor in state 1   A floor, shut in state 1   B shut, floor in state 1   k deep, but the anchor walks through   v vent
  < the way back   > the way on   H where one comes in by it   J where one comes back in   P post   C chest   T brambles   S what changes the state   c g creatures   G guardian   R ring   1 2 the last choice"""
import numpy as np, random
import land as L, story as ST
from land import M, W, H, xx, yy, V, TX, CHK, G, Y, B, R, Paint, fig
from areas import Area
F = L.FIG
F.update(RING=fig("...LLLLLL... ..LSSSSSSL.. .LSSLLLLSSL. LSSL....LSSL LSL......LSL LSL......LSL LSSL....LSSL .LSSLLLLSSL. ..LSSSSSSL.. ...LLLLLL... .....LL..... ....LTTL.... ....LTTL.... ....LLLL...."),
    BAILIFF0=fig("......LLLLLL........ ......LTTTTL........ ......LTTTTL........ ....LLLLLLLLLL...... .TT..LSLSSLSL..TT... TTTT.LSSSSSSL.TTTT.. TT.TLTTTTTTTTLT.TT.. .TTLTTTTTTTTTTLTT... ...LTTSTTTTSTTL..... ...LTTTTTTTTTTL..... ....LTTTTTTTTL...... ...L.LLLLLLLL.L..... ..L..L.L..L.L..L...."), BAILIFF1=fig("......LLLLLL........ ......LTTTTL........ ......LTTTTL........ TT..LLLLLLLLLL..TT.. TTT..LSLSSLSL..TTT.. .TTT.LSSSSSSL.TTT... ..TTLTTTTTTTTLTT.... ...LTTTTTTTTTTL..... ...LTTSTTTTSTTL..... ...LTTTTTTTTTTL..... ....LTTTTTTTTL...... ....LLLLLLLLLL...... ...L..L.LL.L..L....."), BAILIFF2=fig("..L..L.L..L.L..L.... ...L.LLLLLLLL.L..... ....LSSSSSSSSL...... ...LSSSSSSSSSSL..... ...LSSLSSSSLSSL..... .TTLSLSSSSSSLSLTT... TT.TLSSSSSSSSLT.TT.. TTTT.LLLLLLLL.TTTT.. .TT............TT... .......LLLLLL....... ......LLTTTTLL......"),
    BELLOW0=fig("LLL..............LLL LSSLLL........LLLSSL .LSSSSLL.LL.LLSSSSL. ..LSSSSSLTTLSSSSSL.. ...LLSSSLTTLSSSLL... .....LLLSSSSLLL..... ......LSLSSLSL...... ......LSSTTSSL...... .......LSTTSL....... .......LSSSSL....... ........LLLL........ .......L.LL.L......."), BELLOW1=fig(".........LL......... ........LTTL........ ....LLLLLTTLLLLL.... ..LLSSSSSSSSSSSSLL.. .LSSSSSSLSSLSSSSSSL. LSSSLLLLSTTSLLLLSSSL LSLL...LSTTSL...LLSL LL.....LSSSSL.....LL ........LLLL........ .......L.LL.L......."), BELLOW2=fig(".........LL......... ........LTTL........ ......LLLTTLLL...... .....LSSSSSSSSL..... ....LSSLSLLSLSSL.... ....LSSSLSSLSSSL.... ....LSSLSTTSLSSL.... .....LSSSTTSSSL..... ......LLLLLLLL...... ....L.L.L..L.L.L...."),
    SNUFF0=fig("LL...............LL. LTLL..L.....L..LLTL. LTSTLL.L...L.LLTSTL. .LTSSTLLLLLLLTSSTL.. .LTSLLSTSSSTSLLSTL.. ..LTSSSTLSLTSSSTL... ...LLTTTSSSTTTLL.... .....LLLTTTLLL...... .......LTTTL........ ........LTL......... .........L.........."), SNUFF1=fig("......L.....L....... .......L...L........ .......LLLLL........ ..LLLLLTSSSTLLLLL... .LTTSSTTLSLTTSSTTL.. LTTSLLSTSSSTSLLSTTL. LTSSTTTTTTTTTTTSSTL. .LLLLL.LTTTL.LLLLL.. ........LTL......... .........L.........."), SNUFF2=fig(".......L...L........ ......LLLLLLL....... .....LSSSSSSSL...... ....LSLSLSLSLSL..... ....LSSLSSSLSSL..... ....LSLSLSLSLSL..... .....LSSTTTSSL...... ......LSSSSSL....... .......LLLLL........"),
    BOSUN0=fig(".....LLLLLLLL....... ....LSSSSSSSSL...... ....LLLLLLLLLL...... .....LSLSSLSL....... .....LSSTTSSL....... .....LTTTTTTL....... ...LLLLTTTTLLLL..... ..LSSLLLLLLLLSSL.... .LSTTSLSSSSLSTTSL... .LSTTSLLLLLLSTTSL... ..LLLLSSSSSSLLLL.... .....LLLLLLLL....... .....LLLL.LLL......."), BOSUN1=fig(".....LLLLLLLL....... ....LSSSSSSSSL...... ....LLLLLLLLLL...... .....LSLSSLSL....... .....LSSTTSSL....... .LL..LTTTTTTL..LL... LSTLLLLTTTTLLLLTSL.. LSTTLLLLLLLLLLTTSL.. .LLLL.LSSSSL.LLLL... .....LLLLLLLL....... .....LSSSSSSL....... .....LLLLLLLL....... .....LLL.LLLL......."), BOSUN2=fig("......S...S...S..... .......S..S..S...... ....LLLLLLLLLL...... ...LSSSSSSSSSSL..... ...LLLLLLLLLLLL..... ....LSTSSSSTSL...... ...LLSSSTTSSSLL..... ..LTTLTTTTTTLTTL.... .LSTTLLTTTTLLTTSL... .LSLLSSSSSSSSLLSL... ..LLLLLLLLLLLLLL...."),
    KEEPER0=fig("....L.LL.LL.L....... ...LSLSSLSSLSL...... ...LSSSSSSSSSL...... ..LSTTTTTTTTTSL..... ..LTTSLTTTLSTTL..... ..LTTSLTTTLSTTL..... ..LTTTTTTTTTTTL..... ..LTTLSLSLSLTTL..... ..LTTTLSLSLTTTL..... .LTTTTTTTTTTTTTL.... .LTTSTTTTTTTSTTL.... ..LLTTTTTTTTTLL..... ....LLLLLLLLL......."), KEEPER1=fig("...L.LL.LL.LL....... ...LSSLSSLSSSL...... ...LSSSSSSSSSL...... ..LSTTTTTTTTTSL..... ..LTTSLTTTLSTTL..... ..LTTSLTTTLSTTL..... ..LTTTTTTTTTTTL..... ..LTTTLLLLLTTTL..... .LTTTTTTTTTTTTTL.... LTTSTTTTTTTTTSTTL... LTTTTTTTTTTTTTTTL... .LLTTTTTTTTTTTLL.... ...LLLLLLLLLLL......"), KEEPER2=fig("....LLLLLLLLL....... ...LCCCCLCCCCL...... ..LCCCCLCCCCCCL..... ..LCLCLCCCCLCLL..... ..LCCLCCCCCCLCL..... ..LCLCLCLCCLCLL..... ..LCCCCLCCCCCCL..... ..LCCCLCCLLLCCL..... .LCCCCLCCCCCCCCL.... .LCCCCCLCCCCCCCL.... ..LLCCLCCCCCCLL..... ....LLLLLLLLL......."),
    LOOSE0=fig("......LLLLLLL....... ....LLSSSSSSSLL..... ...LSSLLLLLLLSSL.... ..LSSL.......LSSL... ..LSL..LLLLL..LSL... ..LSL.LSSSSSL.LSL... ..LSSLLSLSLSLLSSL... ...LSSSSSSSSSSSL.... ....LLSSLLLSSLL..... ..LLSSLL...LLSSLL... .LSSLL.......LLSSL.. .LSL...........LSL.. ..L.............L..."), LOOSE1=fig(".......LLLLLLL...... .....LLSSSSSSSLL.... ....LSSLLLLLLLSSL... ...LSSL.......LSL... ...LSL.LLLLL.LSSL... ...LSLLSSSSSLLSL.... ...LSSLSLSLSLSSL.... ....LSSSSSSSSSL..... .....LLSSLLSSLL..... ....LSSLL.LLLSSLL... ...LSSL......LLSSL.. ....LSSL.......LSL.. .....LL.........L..."), LOOSE2=fig(".................... .......LLLLLL....... ....LLLSSSSSSLLL.... ..LLSSSLLLLLLSSSLL.. .LSSLLLSSSSSSLLLSSL. .LSLSSLTLSSLTLSSLSL. .LSSLLLSSSSSSLLLSSL. ..LLSSSLLLLLLSSSLL.. ....LLLSSSSSSLLL.... .......LLLLLL......."),
    BAT0=fig("LL........LL LTLL.LL.LLTL .LTTLTTLTTL. ..LTSTTSTL.. ...LTTTTL... ....L..L...."), BAT1=fig(".....LL..... ....LTTL.... .LLLSTTSLLL. LTTTTTTTTTTL LTLL.LL.LLTL LL........LL"), MOTH0=fig("LL..L..L..LL LSL..LL..LSL LSSLLTTLLSSL .LSTLTTLTSL. ..LL.LL.LL.. .....LL....."), MOTH1=fig("....L..L.... .....LL..... .LLLLTTLLLL. LSSTLTTLTSSL .LLL.LL.LLL. .....LL....."),
    GHOOK=fig("...LLLL. ..LSLLSL .LSL..LL .LSL.... ..LTL... ...LTL.. ..LTL... .LTL.... LTL....."), GLANT=fig("...LL... ..L..L.. .LLLLLL. .LTTTTL. LSSSSSSL LSSTTSSL LSTSSTSL LSSTTSSL .LTTTTL. .LLLLLL."), GANCH=fig("...LLL... ...L.L... .LLLLLLL. ....L.... ....L.... L...L...L LL..L..LL .LLLLLLL. ...LLL..."), STAR=fig('...L... ..LSL.. LLLSLLL LSSSSSL .LSSSL. LSLLLSL LL...LL'), GSTILL=F['GCONCH'], GHOMES=F['GCONCH'])
T = {1: dict(f=Y, f2=R, w=G, w2=B, deep='water'), 2: dict(f=G, f2=Y, w=Y, w2=R, deep='pit'), 3: dict(f=R, f2=B, w=Y, w2=R, deep='pit'), 4: dict(f=Y, f2=R, w=R, w2=B, deep='water'), 5: dict(f=R, f2=B, w=R, w2=Y, deep='lava'), 6: dict(f=Y, f2=G, w=G, w2=R, deep='water')}
def room(m, kind, st, seed):
    """the painting"""
    p = Paint(); t = T[kind]; I = p.I; n1, n2, n3 = (M.noise(7, 6, seed + i, W, H) for i in (0, 9, 18)); g = np.array([list(r) for r in m]); q = g[((yy + (n1 - .5) * 6).astype(int).clip(0, H - 1)) // 16, ((xx + (n2 - .5) * 6).astype(int).clip(0, W - 1)) // 16]; has = lambda s: np.isin(q, list(s))
    shut = has('B') if st == 0 else has('A'); wall = has('#'); fl = ~wall & ~shut; deep = has('~') | has('k') | (has('b') if st == 0 else has('a'))
    I[:] = B; I[(n3 > .7) & (TX > .6)] = t['w'] if kind != 5 else R; face = wall & np.roll(~wall, -11, 0) & (yy < H - 11)
    if kind == 1: I[face] = G; I[face & (yy % 5 == 0)] = B; I[face & ((xx + yy // 5 * 5) % 10 == 0)] = B; I[face & (n3 > .72)] = Y
    elif kind == 2: I[face] = Y; I[face & ((xx // 5 + 1) % 3 == 0) & CHK] = R; I[face & (np.hypot(xx % 18 - 9, (yy % 12 - 6) * 1.5) < 4)] = B
    elif kind == 3: I[face] = R; I[face & (yy % 4 == 0)] = B; I[face & ((xx + yy // 4 * 4) % 9 == 0)] = B; I[face & (n3 > .8)] = Y
    elif kind == 4: I[face] = R; I[face & (xx % 16 == 0)] = B; I[face & (xx % 8 == 4) & (yy % 6 == 2)] = Y
    elif kind == 5: I[face] = R; I[face & CHK & (n3 > .5)] = B; I[face & (np.abs(n1 - .5) < .05)] = Y
    else: I[face] = G; I[face & (np.abs(n1 - .5) < .07)] = R; I[face & (yy % 6 == 0) & (n3 > .4)] = B
    I[M.rim(~wall) & wall] = B; I[fl] = t['f']                                                       # ---- the floor
    if kind in (1, 6): s = fl & ((yy % 12 == 0) | ((xx + yy // 12 * 9) % 18 == 0)); I[s & (n3 > .3)] = t['f2']
    elif kind == 2: I[fl & (TX > .9)] = Y; I[fl & (n3 > .78) & CHK] = Y
    elif kind == 3: I[fl & (yy % 8 == 0)] = B; I[fl & ((xx + yy // 8 * 8) % 16 == 0)] = B; I[fl & (TX > .9)] = Y
    elif kind == 4: I[fl & (yy % 6 == 0)] = R; I[fl & ((xx + yy // 6 * 23) % 46 == 0)] = R
    else: I[fl & (np.abs(n1 - .5) < .03)] = B; I[fl & (TX > .9)] = Y
    I[fl & np.roll(wall, 3, 0)] = B if kind != 5 else Y                                               # shadow under the wall
    r = random.Random(seed)
    if t['deep'] == 'water':
        I[deep] = B; [M.line(I, x, y, x + 4, y, G) for x, y in ((r.randint(4, 245), r.randint(4, 218)) for _ in range(300)) if deep[y, x] and deep[y, min(255, x + 5)]]; I[M.rim(~deep & ~wall) & deep] = Y; bed = has('k'); I[bed & (yy % 7 < 2) & (xx % 16 > 3) & (xx % 16 < 12)] = R
    elif t['deep'] == 'pit': I[deep] = B; I[deep & np.roll(~deep, 4, 0)] = R; I[deep & np.roll(~deep, 4, 0) & CHK] = B
    else: I[deep] = Y; I[deep & (np.abs(n1 - .5) < .09)] = R; I[deep & (np.abs(n2 - .5) < .03)] = G; I[M.rim(~deep & ~wall) & deep] = B; I[has('k') & (yy % 7 < 2) & (xx % 16 > 3) & (xx % 16 < 12)] = B
    c = has('b') & (st == 1)                                                                          # what floats, what has cooled; what is only wet later
    if t['deep'] == 'lava': I[c] = B; I[c & (np.abs(n1 - .5) < .1)] = R; I[c & (TX > .9)] = G
    else: I[c] = R; I[c & (yy % 5 == 0)] = B; I[c & (xx % 16 < 1)] = Y; I[M.rim(~c) & c] = B
    c = has('a') & (st == 0); I[c & (TX > .55)] = G if kind != 2 else Y; I[c & (TX > .93)] = B
    for j in range(14):
        for i in range(16):
            ch = m[j][i]; x, y = i * 16, j * 16; cx, cy = x + 8, y + 12
            if ch in 'AB':
                k = slice(y, y + 16), slice(x, x + 16); up = shut[y + 8, x + 8]
                if up:
                    I[k] = R if kind != 5 else G; I[y, x:x + 16] = B; I[y + 15, x:x + 16] = B; I[y:y + 16, [x, x + 15]] = B
                    if kind == 4: I[y + 1:y + 15, x + 1:x + 15] = np.where((np.arange(14)[:, None] == np.arange(14)[None]) | (np.arange(14)[:, None] == 13 - np.arange(14)[None]), B, Y); I[y + 1, x + 1:x + 15] = R; I[y + 14, x + 1:x + 15] = R
                    else: I[y + 2:y + 14:3, x + 2:x + 14] = Y; I[y + 3:y + 14:3, x + 2:x + 14] = B
                else: I[y + 1, x + 1:x + 15:2] = B; I[y + 14, x + 1:x + 15:2] = B; I[y + 1:y + 15:3, [x + 1, x + 14]] = B
            elif ch == 'v': v = M.ell(cx, y + 8, 7, 5); I[M.rim(v)] = R if kind != 3 else Y; I[v] = B; I[M.ell(cx, y + 8, 4, 2.6)] = Y; I[M.ell(cx, y + 8, 2, 1.4)] = B; p.z('VENT', x + 4, y + 4, x + 12, y + 12)
            elif ch in '<>':
                z = 'D0' if ch == '<' else 'D1'; I[y:y + 16, x:x + 16] = B; I[y:y + 16, x:x + 16][(np.arange(16)[:, None] % 4 == (1 if ch == '>' else 2)) & (np.abs(np.arange(16) - 7.5)[None] < 7 - (0 if ch == '<' else 0))] = Y; p.z(z, x, y + (4 if ch == '<' else 0), x + 16, y + (16 if ch == '<' else 10))
            elif ch in 'S12':
                if ch == 'S':
                    if kind == 2: I[y + 2:y + 14, cx] = B; I[y + 2:y + 7, cx - 6:cx + 7] = np.where(np.abs(np.arange(13) - (11 if st == 0 else 6)) < 6, R, I[y + 2:y + 7, cx - 6:cx + 7]); I[y + 1, cx - 6:cx + 7] = B; I[y + 7, cx - 6:cx + 7] = B
                    elif kind == 3: I[y + 9:y + 13, cx - 4:cx + 5] = B; M.line(I, cx, y + 9, cx + (5 if st else -5), y + 2, B, 2); I[y + 1:y + 4, cx + (4 if st else -6):cx + (7 if st else -3)] = Y
                    else: b = M.ell(cx, y + 6, 5, 5) & (yy < y + 10); I[M.rim(b)] = B; I[b] = Y; I[y + 10, cx - 6:cx + 7] = B; I[y + 11:y + 13, cx - 1:cx + 1] = R
                    p.block(x + 4, y + 4, x + 12, y + 10)
                n = {'S': 'S0', '1': 'S0', '2': 'S1'}[ch]; p.z(n, x - 2, y + 10, x + 18, y + 20) if ch == 'S' else p.z(n, x, y, x + 16, y + 16)
                if ch in '12': I[y + 2:y + 14, x + 1:x + 15] = np.where(CHK[y + 2:y + 14, x + 1:x + 15], G if ch == '1' else R, Y)
    p.solid |= wall | shut; p.deep |= deep & ~has('v'); p.bed |= has('k'); p.deep[p.solid] = False; return p
def find(m, ch): return [(i, j) for j in range(14) for i in range(16) if m[j][i] == ch]
def dungeon(key, kind, title, rooms, out, tool, figs, want, tune, words, states, ring, after, gate='', wind=(0, 0, 0, 0), skin=None, turn=None):
    """three rooms; the third has the guardian.  tool: rules of the second room's chest"""
    n = len(rooms); fg = 'G%d' % kind; mk = 'M%d' % kind; ST.flag(fg)
    at = lambda m, ch: next(((i * 16 + 8, j * 16 + 10) for i, j in find(m, ch)), None)
    def back(m): x, y = at(m, '>'); return (x, y + 18)                                                  # where one stands who comes back through '>'
    for k, m in enumerate(rooms):
        assert len(m) == 14 and all(len(r) == 16 for r in m), (key, k, [len(r) for r in m]); last = k == n - 1; who = []; seed = kind * 100 + k * 7
        for ch, w, c in (('R', 1, None), ('P', 'POST', None), ('C', 'C0', None), ('T', 'BRAM', None), ('c', 'CRAB', None), ('g', 'GULL', None), ('G', 'O0', '!' + fg), ('X', 'BRAM', None)): who += [(w, i * 16 + 8, j * 16 + (13 if ch != 'T' else 14)) + ((c,) if c else ()) for i, j in find(m, ch)]
        who += [('BRAM', i * 16 + 8, j * 16 + 5) for i, j in find(m, 'X')]                                    # (two, one above the other: nobody squeezes by)
        ways = [('', out[0] if k == 0 else key + str(k), out[1] if k == 0 else back(rooms[k - 1]), 3 if k == 0 else 0, None)]
        if not last: ways.append((gate if k == n - 2 else '', key + str(k + 2), at(rooms[k + 1], 'H'), 0, words[1]) if gate else ('', key + str(k + 2), at(rooms[k + 1], 'H'), 0, None))
        ch = [] if not find(m, 'C') else [tool] if k == n - 2 else [(key.upper() + 'C', [(key.upper() + 'C', 't_empty', ''), ('', None, 'pearls 20;gift %sC PEARL t_twenty' % key.upper())])]
        sp = [turn] if find(m, 'S') else [('SPACE: TIE IT', ring[0]), ('SPACE: LET IT GO', ring[1])] if find(m, '1') else []
        ppl = [('RING', [(mk, "THE KNOT HOLDS. IT HUMS A LITTLE, LIKE A ROPE WITH A SHIP ON IT.", ''), (fg, None, after), ('', words[0], '')] if kind < 6 else [(fg, words[2], ''), ('', words[0], '')])] if last else []
        Area(key + str(k + 1), title, lambda lo, m=m, seed=seed: room(m, kind, 0 if lo else 1, seed), lambda st, nn, who=who: who, lambda st, m=m: at(m, 'H'), states=states, nights=False, inside=True, day=tune if not last else 'guard', people=ppl, chests=ch, doors=ways, spots=sp, code='dungeon', skin=skin, wind=wind,
             draws=(figs + ['SPARK'])[:3] if last else [], dark=kind == 3, equ=dict(KIND=kind, GUARD=int(last), WANT=want, GFLAG=ST.flag(fg)), proof=())
MAPS = {}
MAPS['stair'] = """
################ ################ ################
###>############ ############>### ######.R..######
###..####..C#### ####C#######..## ####........####
###bb####..##### ####.#######..## ##............##
###bb####aa##### ####b#######..## ##..aa....aa..##
##...aaaa...#### ##.....##P.~..## ##..aa.G..aa..##
##.c.####.c.#### ##.c...aa..~.P## ##............##
##...####...#### ##.....##..##### ##............##
####aa##bb###### ##########aa#### ##..aa....aa..##
####aa##bb###### #######....c.### ##............##
####........#### ######.......### ####........####
####...H....#### ######.H...##### ######.H..######
#######<######## #######<######## #######<########
################ ################ ################"""
MAPS['pipes'] = """
################ ################ ################
#######S#>###### ############>### ######.R..######
##C..A.....P#### ##C.######...### ####........####
##...###....#### ##..######...### ##..S......S..##
##########~~#### ##A#######~##### ##............##
##########~~#### ##....S###~##### ##....~~~~....##
######.....P#### ####.v~~~~v.P### ##....~G.~....##
######..g...#### ####.#####S.#### ##....~~~~....##
######B######### ####B#####..#### ##............##
####...S....#### ####...S.####### ##............##
######....###### ######....P##### ####........####
######.H..###### ######.H..###### ######.H..######
#######<######## #######<######## #######<########
################ ################ ################"""
MAPS['works'] = """
################ ################ ################
###>############ ##########>##### ######.R..######
###...A...###### ##C.#####...#### ####........####
###...#..S###### ##..#####TTT#### ##..S......S..##
#######..B..C### ##B######...#### ##............##
#######B######## ##..SXv~~...#### ##..##.G.##...##
####...g....#### ####.########### ##..##...##...##
####S.########## ####.########### ##............##
####A########### ####A########### ##............##
####....######## ####..S.g.P##### ##..##...##...##
####...g######## ######....###### ####........####
####...H.####### ######.H..###### ######.H..######
#######<######## #######<######## #######<########
################ ################ ################"""
MAPS['hold'] = """
################ ################ ################
####>########### ###########>#### ######.R..######
####..A..B..#### ##C..#####..#### ####........####
#######.##..#### ##...#####..#### ##............##
#####..T##.C#### ###A######kk#### ##..A......B..##
#####...######## ###...B...kk#### ##......G.....##
#####B########## #####.########## ##............##
####....A...#### #####A########## ##..B......A..##
########..c.#### #####...c.###### ##............##
#########.###### #######.######## ##............##
######A...###### ######....###### ####........####
######.H..###### ######.H..###### ######.H..######
#######<######## #######<######## #######<########
################ ################ ################"""
MAPS['kiln'] = """
################ ################ ################
#####>S######### ###S#######>#### ######.R..######
#####..####SC### ##C.######..#### ####........####
#####bb####..### ##..######kk#### ##..S......S..##
#####bb####bbS## ##bb######kk#### ##............##
##S...bbbbbb..## ##bb##bbbb..#### ##....bbbb....##
##..c.bbbbbb..## ##..S...bb.S#### ##....bG.b....##
##..#########S## #####.#####..### ##....b.......##
##bb########..## #####bb######### ##............##
##bb####...c.### #####bb######### ##............##
##...S.......### ####.S....###### ####........####
#####..H..###### ######.H..###### ######.H..######
#######<######## #######<######## #######<########
################ ################ ################"""
MAPS['cellar'] = """
################ ################
########>####### ######.R..######
#######..####### ####........####
####P...T.###### ##..1......2..##
####..########## ##............##
####~~########## ##.....G......##
####~~########## ##..aa....aa..##
####.P....kk..## ##..aa....aa..##
############bb## ##............##
############bb## ##............##
######....aa..## ####........####
######.H..###### ######.H..######
#######<######## #######<########
################ ################"""
def maps(k): r = [l.split() for l in MAPS[k].strip().split('\n')]; return [[l[i] for l in r] for i in range(len(r[0]))]
SD = ST.SAID
SD.update(t_endtie=[['THE KETTLE IS ON. THE BOAT IS', 'IN. HIS HAT HANGS BY THE DOOR,', 'WHERE HE CAN SEE IT FROM THE'], ['WATER. THERE IS ALWAYS SOME', 'MORE SEA. SAIL ON, IF YOU', 'LIKE.']], t_endgo=[['YOU WAKE. IT WAS A GOOD DREAM,', 'OR A GOOD IDEA. THE TIDE IS IN'], ['THE RING IS STILL DOWN THERE,', 'SHOULD YOU WANT TO THINK IT', 'OVER.']], t_twenty=[['TWENTY PEARLS. SOMEBODY WAS', 'SAVING UP FOR A WAY OUT.']], t_hook=[["THE BAILIFF'S HOOK! STAND IN", 'LINE WITH A POST AND PRESS', 'SPACE. IT PULLS YOU OVER.']], t_cloth=[['SAILCLOTH, WOVEN TIGHT! STAND', 'ON A VENT, AND IT CARRIES YOU', 'WHERE THE WIND IS GOING.'], ['YOUR BOAT WILL LIKE IT, TOO.']], t_lant=[['A LANTERN! THE DARK STEPS BACK', 'A LITTLE. AND A BLOW NOW SETS', 'BRAMBLES ALIGHT.']], t_anch=[['A SMALL, SERIOUS ANCHOR. WITH', 'IT YOU WALK ON THE BOTTOM,', 'WHERE THERE ARE STEPS.'], ['AND NO SHIP ROLLS YOU ABOUT.']],
    t_stillsong=[['SCRATCHED INTO THE CLAY: THE', 'HALCYON SONG. RETURN, RIGHT.', 'EVERYTHING HOLDS ITS BREATH.']], t_tied1=[['THE FIRST KNOT IS TIED.', ' ', 'THE MOON SITS A LITTLE BACK.'], ['AND THE CONCH HAS LEARNED A', 'NEW SONG: HOMEWARD. RETURN,', 'THEN DOWN. ANY TIME, ANYWHERE.'], ['NEXT THE BIRD LOOKS WEST. TO', 'WHISTLE ROCK, PAST OLD TOM.']],
    t_tied2=[['THE SECOND KNOT. THE WIND GOES', 'WHERE IT IS TOLD, FOR ONCE.'], ['FAR NORTH, IN GLOAM, IT IS', 'EVENING. IT IS ALWAYS EVENING.']], t_tied3=[['THE THIRD KNOT. ALL THE LAMPS', 'OF GLOAM COME ON AT ONCE.'], ['IN THE EAST A SHIP SOUNDS HER', 'HORN. SHE HAS NOT MOVED IN', 'EIGHTY YEARS.']], t_tied4=[['THE FOURTH KNOT. THE FLOOR IS', 'A FLOOR AGAIN.'], ['THERE IS SMOKE IN THE NORTH.', 'CINDER.']],
    t_tied5=[['THE FIFTH KNOT. AND YET THE', 'MOON PULLS, AS IF THERE WERE', 'ONE MORE.'], ['GO HOME. BLOW FOR THE TIDE ON', 'CALLOW. SEE HOW FAR IT GOES.']])
TURN = {2: ('SPACE: TURN VANE', [('', None, 'own turn')]), 3: ('SPACE: PULL LEVER', [('', None, 'own turn')]), 5: ('SPACE: RING BELL', [('', None, 'own turn')])}
# what the panel says of each guardian: its name (9), that it is down, what a blow does while it is not down (and when that has been done already)
CUES = {1: ('BAILIFF', 'HIT HIM NOW! HE HAS NO WATER', 'CLANK! BLOW, AND TAKE HIS WATER', 'BLOW THE WATER IN, THEN OUT'),
        2: ('BELLOWS', 'HIT HIM NOW! HE HAS THE HICCUPS', 'CLANK! TURN THE WIND AT A VANE', 'CLANK! TURN THE WIND AT A VANE'),
        3: ('SNUFFER', 'HIT IT NOW! IT IS DAZZLED', 'NO USE IN THE DARK. LIGHT!', 'NO USE. DARK FIRST, THEN LIGHT'),
        4: ('BOSUN', 'HIT HIM NOW! HE HAS FALLEN OVER', 'HE STANDS FIRM. WAIT FOR A ROLL', 'HE STANDS FIRM. WAIT FOR A ROLL'),
        5: ('KEEPER', 'HIT HIM NOW! HE HAS SET HARD', 'TOO SOFT! RING A BELL: COOL HIM', 'TOO SOFT! RING A BELL: COOL HIM'),
        6: ('LOOSE END', 'HIT IT NOW! IT IS HIGH AND DRY', 'IT FLOATS OFF. TAKE THE SEA AWAY', 'BLOW THE SEA IN, THEN OUT')}
CUES = {k: dict(bname=v[0].ljust(9), m_daze=v[1], m_no=v[2], m_no2=v[3], m_two='OUCH! TWO MORE LIKE THAT', m_one='OUCH! ONE MORE LIKE THAT', m_beat='IT IS BEATEN! SEE TO THE RING') for k, v in CUES.items()}
MEET = {1: ("THE BAILIFF! HE STANDS IN HIS PUDDLE AS IF HE OWNED IT. YOUR SWORD ONLY GOES CLANK ON HIM.|WHAT IS A CRAB WITHOUT WATER? ASK THE CONCH.", "THE BAILIFF AGAIN. SO: BLOW THE TIDE IN WITH THE CONCH. BLOW IT OUT.|DOWN HE GOES, AND YOU HIT HIM ONCE. AND THAT THREE TIMES."),
        2: ("OLD BELLOWS! ALL WIND, AND A SKIN LIKE A SAIL. BLADES BOUNCE OFF.|IT LEANS ON THE WIND. THERE ARE TWO VANES IN HERE.", "OLD BELLOWS AGAIN. SO: GO TO A VANE, PRESS SPACE. THE WIND TURNS.|IT GETS THE HICCUPS, AND YOU HIT IT ONCE. AND THAT THREE TIMES."),
        3: ("THE SNUFFER! QUICK, AND FOND OF THE DARK. YOU CANNOT HIT A SHADOW.|THERE ARE TWO LEVERS IN HERE, FOR THE LIGHT.", "THE SNUFFER AGAIN. SO: PULL A LEVER WITH SPACE. IN COMES THE LIGHT.|IT IS DAZZLED, AND YOU HIT IT ONCE. AND THAT THREE TIMES."),
        4: ("THE BOSUN! ON HIS FEET THERE IS NO HURTING HIM. |BUT THIS SHIP ROLLS, AND HIS SEA LEGS ARE NOT WHAT THEY WERE.", "THE BOSUN AGAIN. SO: KEEP AWAY FROM HIM UNTIL SHE ROLLS.|THEN HE FALLS OVER, AND YOU HIT HIM ONCE. AND THAT THREE TIMES."),
        5: ("THE KEEPER OF THE KILN! A BLADE GOES THROUGH HIM LIKE BUTTER.|CLAY SETS WHEN IT COOLS. THERE ARE TWO BELLS IN HERE.", "THE KEEPER AGAIN. SO: RING A BELL WITH SPACE. IT GETS COOL.|HE SETS HARD, AND YOU HIT HIM ONCE. AND THAT THREE TIMES."),
        6: ("THE LOOSE END! IT HAS PULLED FOR FORTY YEARS, AND IT FLOATS WHERE IT LIKES.|AS LONG AS THERE IS SEA TO FLOAT IN.", "THE LOOSE END AGAIN. SO: BLOW THE SEA IN WITH THE CONCH. BLOW IT OUT.|DOWN IT FLOPS, AND YOU HIT IT ONCE. AND THAT THREE TIMES.")}
for k, v in MEET.items(): SD['t_gsee%d' % k], SD['t_gdo%d' % k] = map(ST.wrap, v)
def tied(k): return 'set M%d%s;film moor%d t_tied%d' % (k, ' HOME' if k == 1 else '', k, k)
dungeon('stair', 1, 'DROWNED STAIR', maps('stair'), ('tamber', (176, 186)), ('HOOK', [('HOOK', 't_empty', ''), ('', None, 'gift HOOK GHOOK t_hook')]), ['BAILIFF0', 'BAILIFF1', 'BAILIFF2'], 0, 'stair', ["THE RING. THE ROPE ON IT IS NEARLY OFF. AND THE BAILIFF WANTS HIS TOLL FIRST.|HE CLACKS ABOUT, AS LONG AS HE HAS WATER UNDER HIM.", None], ('LOW', 'HIGH'), None, tied(1))
dungeon('pipes', 2, 'THE PIPES', maps('pipes'), ('whistle', (168, 120)), ('SAIL', [('SAIL', 't_empty', ''), ('', None, 'gift SAIL CLOTH t_cloth')]), ['BELLOW0', 'BELLOW1', 'BELLOW2'], 2, 'pipes', ["THE RING, AND SOMETHING HUGE BREATHING ON IT. OLD BELLOWS NEVER LOOKS WHERE THE WIND IS GOING.", None], ('EAST', 'NORTH'), None, tied(2), wind=(4, 0, 0, 253), skin=['CRAB0', 'CRAB1', 'CRABU', 'BAT0', 'BAT1'], turn=TURN[2])
dungeon('works', 3, 'LAMP WORKS', maps('works'), ('gloam', (195, 96)), ('LANTERN', [('LANTERN', 't_empty', ''), ('', None, 'gift LANTERN GLANT t_lant')]), ['SNUFF0', 'SNUFF1', 'SNUFF2'], 1, 'works', ["THE RING. IT IS WARM. SOMETHING SOFT GOES ROUND IT IN THE DARK, AND ROUND.", None], ('DARK', 'LIGHT'), None, tied(3), wind=(4, 0, 4, 0), skin=['CRAB0', 'CRAB1', 'CRABU', 'MOTH0', 'MOTH1'], turn=TURN[3])
dungeon('hold', 4, 'THE HOLD', maps('hold'), ('perpetua', (150, 134)), ('ANCHOR', [('ANCHOR', 't_empty', ''), ('', None, 'gift ANCHOR GANCH t_anch;own weigh')]), ['BOSUN0', 'BOSUN1', 'BOSUN2'], 2, 'hold', ["THE RING. THE BOSUN SAYS NOBODY LEAVES THE SHIP. HE HAS SAID IT FOR EIGHTY YEARS.|HE FALLS OVER WHENEVER SHE ROLLS. NOBODY HAS TOLD HIM.", None], ('PORT', 'STBD'), None, tied(4))
dungeon('kiln', 5, 'THE KILN', maps('kiln'), ('cinder', (160, 108)), ('STILL', [('STILL', 't_empty', ''), ('', None, 'gift STILL GSTILL t_stillsong;song STILL')]), ['KEEPER0', 'KEEPER1', 'KEEPER2'], 1, 'kiln', ["THE RING GLOWS. THE KEEPER OF THE KILN DOES TOO, AND HE IS SOFT AS BUTTER, AND TWICE AS HOT.", None], ('HOT', 'COOL'), None, tied(5), turn=TURN[5])
def ending(film): return [('!G6', "NOT WITH THAT THING HOLDING ON TO THE OTHER END.", ''), ('', None, 'set ENDED;clear G6;filmto %s callow 78 106 1 t_%s' % (film, film))]
ST.flag('ENDED')
dungeon('cellar', 6, 'UNDER CALLOW', maps('cellar'), ('ebb6', (200, 112)), None, ['LOOSE0', 'LOOSE1', 'LOOSE2'], 0, 'seabed', ["THE LAST RING. IT IS UNDER YOUR OWN KITCHEN. YOU CAN HEAR NAN, PUTTING THE KETTLE ON.|AND THE LOOSE END, WHICH HAS PULLED FOR FORTY YEARS, LOOKS UP.", None, "THE ROPE LIES STILL. IT GOES UP THROUGH THE CEILING, AND ON, TO HER.|LEFT, YOU TIE IT. SHE STAYS, AND SO DOES THE SEA.|RIGHT, YOU LET HER GO. THE SEA STAYS OUT, AND EVERYBODY CAN WALK HOME."], ('LOW', 'HIGH'), (ending('endtie'), ending('endgo')), '')
