"""Grandad's paper map: every island drawn small on a blue sea, and the paper with a cloud on it that lies over what nobody has found.   py tools/chart.py -> build/look_chart.png
Always in the land's colours (0 green, 1 yellow, 2 blue, 3 red), by day too: only there is there a blue sea."""
import numpy as np, random, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as WO
H, W = 56, 128; G, Y, B, R = range(4)
def spot(x, y): return x * 5 // 256 + 2, (6300 - y) * 9 // 1024 + 1            # (extra.asm: whereami)
SPOT = [spot(*p) for p in WO.AT]
BOX = (12, 6, 24, 11)                           # round every spot: so far left, so far above, wide, high.  The frame goes round it
# g green, y yellow, r red, b blue (the sea's own), . nothing.  The last row lies three under the spot
ICONS = dict(
callow="""
...........rr...
...........yy...
...rr......rr...
..rrrr.....yy...
..ybyy....grrg..
.gyyyyggggggggg.
yyggggggggggggyy
..yyyyyyyyyyyy..""", gull="""
...........y...y
.ggggggg....y.y.
gggggggggg...y..
yyyyyyyyyyy.....
ybyybbyybyyyyy..
yyyybbyyyyggggy.
yygggggggggggyy.
..yyyyyyyyyyy...""", tom="""
....rrrrrr......
..rrggrrggrr....
.rggrggggrggr.ggg
.rrrggggggrrrggbg
.rggrggggrggrggg.
..rrggrrggrr....
..ggrrrrrrgg....
.ggg......ggg...""", post="""
...rrrrrrrr.....
..rrrrrrrrrr....
..yyyyyyyyyy.rr.
..yrryyyyrry.rr.
..yryrrrryry.rr.
.gyryyyyyyrygrrg
yyggggggggggggyy
..yyyyyyyyyyyy..""", brothers="""
.........y.........
..rrr....y....ggg..
.rrrrr...y...ggggg.
..yby....y....yby..
.gyyyggg.y.gggyyyg.
yggggggy.y.yggggggy
.yyyyyy..y..yyyyyy.
.........y.........""", tamber="""
......rrrr......
.rr..rrrrrr..rr.
rrrr..ybby..rrrr
.yy...yyyy...yy.
.yy...y..y...yy.
.yyggggggggggyy.
yyggggggggggggyy
..yyyyyyyyyyyy..""", whistle="""
..gggggggggg....
.ggbbgggbbggg...
.yyyyyyyyyyyy...
.ybbyyybbyyby...
.yyyyyyyyyyyy...
.gyyybbyyyyyggg.
yggggbbggggggggy
..yyyyyyyyyyyy..""", gloam="""
..........yy.y..
............r...
...........rr...
.g...rrrrrrrr...
ggg..ryyrryyr.g.
gbgb.rrrrrrrrgbg
ygbgbgbrrgbgbgby
..yyyyyyyyyyyy..""", perpetua="""
....rr..rr..rr...
....rr..rr..rr...
...yyyyyyyyyyyy..
...ybybybybybyy..
yyyyyyyyyyyyyyyyy
.yybybybybybybyy.
..rrrrrrrrrrrrr..
.ggggyyyyyyggg...""", cinder="""
......y..y......
.....y..y.......
.....yryyry.....
....rryyryrr....
...rrrryyrrrr...
..rrrryyrrrrrr..
.grrrrryyrrrrrg.
yyggggggggggggyy""", tooth="""
........yy......
.......yyyy.....
.......yyyyb....
......ggggyb....
......yyyyyyb...
.ggg.yyyyyggg...
gggggyyyyyyyybb.
yyyyyyyyyyyyyy..""", little="""
..........r...
...ggg....y...
..ggggg...r...
...yby....y...
.ggyyyggggggg.
ygggggggggggyy
..yyyyyyyyyy..""", choir="""
......rr.rr.....
.rr...ry.ry..rr.
.ry...rr.rr..ry.
.rr..........rr.
yyyy.rr..rr.yyyy
.....ry..ry.....
...yyrryyrryy...
.....yyyyyy.....""", salt="""
.....y.....y....
....yyy...yyy...
...yyyrr.yyyrr..
..yyyyrrryyyyrr.
.yyyyyrryyyyyrrr
yyyyyyyyyyyyyyyy
yygrgrgryyyyyyyy
..yyyyyyyyyyyy..""", marigold="""
.......r....r...
.....yyr..yyr...
....yyyr.yyyr...
.......r....r..r
......rrrrrrrrrr
.gg..rrryrryrrr.
gggg..rrrrrrrr..
yyyyy...........""", bazaar="""
.ryryry..gygygy.
ryryryrygygygygy
.y....y..y....y.
.y.rr.y..y.rr.y.
rrrrrrrrrrrrrrrr
rryrrryrrryrrryr
.gg..gg..gg..gg.""", sieve="""
.....ggggggggggg
.....g...g.....g
.gg..g.g.g.ggg.g
gggg...g...g...g
yyyy.ggggggg.g.g
.....g.......g..
.....ggggggggggg""", quiet="""
...........gg...
...........yy...
yyyyyyyy...gg.yy
...........yy...
...yy..yy..gg...
...yy..yy..yy...
yggggggggggggggy
................
yyyy.yyyyy.yyyyy""", pear="""
.......r.gg.....
.......rgg......
......yyyy......
......yyyy......
.gg..yyyyyy..gg.
gggg.yyyyyy.gggg
yrggggyyyyggggry
..yyyyyyyyyyyy..""", goat="""
..r.r...........
..yyy........y..
.ybyyyyyyyyyyy..
.yyyyyyyyyyyy...
..y.yyyyyyyyy...
....y.y..y.y....
.gggggggggggggg.
yyggggggggggggyy""", school="""
.......rr.......
....rrrrrrrr....
..rrrrrrrrrrrr..
...yyyyyyyyyy...
...ybyyrryyby...
.ggyyyyrryyyygg.
yyggggyyyyggggyy
..yyyyyyyyyyyy..""", bell="""
..rrrrrrrrrrrr..
..r....yy....r..
..r...yyyy...r..
..r...yyyy...r..
..r..yyyyyy..r..
.gr....rr....rg.
yyggggggggggggyy
..yyyyyyyyyyyy..""", end="""
..........yyyy..
.........yyyyyy.
.rrrrrr..yyyyyy.
.r....r.yyyyyyyy
.rrrrrr.yyyyyyyy
.gr..rgggggggggg
yyggggggggggggyy
..yyyyyyyyyyyy..""", whale="""
...y.y...........
....y............
....y.........g.g
..gggggggg....ggg
.gggggggggggg..g.
ggbggggggggggggg.
gggggggggggggg...
.yyyyyyyyyyy.....""", door="""
..rrrr....rrrr..
..ryyr....rbbr..
..ryyr....rbbr..
..ryyr....rbbr..
..ryyr....rbbr..
.gryyrg..grbbrg.
yggyyggyygggggyy
.yyyyyy..yyyyyy.""")
def icon(key): r = ICONS[key].strip('\n').split('\n'); w = max(map(len, r)); return np.array([['gybr.'.index(c) if c != '.' else 255 for c in l.ljust(w, '.')] for l in r], np.uint8)
def cloud():
    r = """
......ggggg.........
....gg.....gggg.....
...g..........gg....
.gg.........gg..ggg.
g....g....g........g
g...g.gggg.g.......g
.ggggggggggggggggggg""".strip('\n').split('\n'); return np.array([[0 if c == 'g' else 255 for c in l] for l in r], np.uint8)
def frame(inner):
    """what is chosen stands in this: four corners in two colours (red shows on the paper, yellow on the sea), which change places.   In the day's numbers: extradata turns them"""
    a = np.full((BOX[3], BOX[2]), 255, np.uint8); one, two = (0, 3) if inner else (3, 0)
    a[0] = a[-1] = one; a[:, :2] = a[:, -2:] = one; a[1, 2:-2] = a[-2, 2:-2] = two; a[1:-1, 2:4] = a[1:-1, -4:-2] = two; a[:, 7:-7] = 255; a[4:-4] = 255; a[2:-2, 4:-4] = 255; return a
STAR = np.array([[255, 0, 255, 255], [0, 0, 0, 255], [255, 0, 255, 255]], np.uint8)               # nothing is left to find there: a little star at its shoulder
def hops():
    """from every place to the next one: up, down, left, right"""
    at = {(p[2], p[3]): k for k, p in enumerate(WO.PLACES)}; return bytes(at.get((c + a, r + b), k) for k, (_, _, c, r, *_) in enumerate(WO.PLACES) for a, b in ((0, 1), (0, -1), (-1, 0), (1, 0)))
def owners():
    """whose piece of the map each dot is (255: the rim).  The seams between them run in waves"""
    yy, xx = np.mgrid[:H, :W]; o = np.full((H, W), 255, np.uint8); best = np.full((H, W), 1e9)
    for k, (x, y) in enumerate(SPOT):
        d = np.maximum(abs(xx - x + .5 + 1.4 * np.sin(yy * 1.05 + 2)) / 11.7, abs(yy - y + 1 + .75 * np.sin(xx * .62 + .8)) / 5.25); m = d < best; best[m] = d[m]; o[m] = k
    o[0] = o[-1] = 255; o[:, :3] = o[:, -3:] = 255
    for k, (x, y) in enumerate(SPOT):                                            # and nothing of an island lies on its neighbour's
        a = icon(WO.PLACES[k][0]); h, w = a.shape; t = o[y + 4 - h:y + 4, x - w // 2:x - w // 2 + w]; assert t.shape == a.shape, ('the chart: over the rim', k); t[a != 255] = k
    return o
def chart():
    """-> the map with all of it known, the paper with clouds all over"""
    r = random.Random(8); S = np.full((H, W), B, np.uint8); P = np.full((H, W), Y, np.uint8)
    for i in range(75): x, y = r.randint(4, 120), r.randint(2, 53); S[y, x:x + r.randint(1, 3)] = G
    for k, (x, y) in enumerate(SPOT):
        a = icon(WO.PLACES[k][0]); h, w = a.shape; t = S[y + 4 - h:y + 4, x - w // 2:x - w // 2 + w]; m = a != 255; n = S[y + 3 - h:y + 5, x - w // 2 - 1:x - w // 2 + w + 1]; p = np.zeros((h + 2, w + 2), bool); p[1:-1, 1:-1] = m; q = p.copy()
        for d in (1, -1): q |= np.roll(p, d, 1) | np.roll(p, d, 0)
        q = q[:n.shape[0], :n.shape[1]]; n[q & (n == G)] = B; t[m] = a[m]                          # (no wave touches it)
        a = cloud(); h, w = a.shape; t = P[y - 3:y - 3 + h, x - 10:x - 10 + w]; t[a != 255] = a[a != 255]
    for I in (S, P): I[[0, H - 1]] = Y; I[:, [0, 1, 2, -3, -2, -1]] = Y; I[:, [1, -2]] = R
    return S, P
def spans():
    """for every place the pieces of rows that are its own: row, first dot, the one after the last; 255 ends it"""
    o = owners(); d = []
    for k in range(len(SPOT)):
        for y in range(H):
            e = np.flatnonzero(np.diff(np.concatenate([[0], (o[y] == k).astype(int), [0]]))); d += [v for a, b in zip(e[::2], e[1::2]) for v in (y, int(a), int(b))]
        d.append(255)
    return bytes(d)
def seen(known): S, P = chart(); o = owners(); I = S.copy(); m = (o != 255) & ~np.isin(o, list(known)); I[m] = P[m]; return I
if __name__ == '__main__':
    from PIL import Image
    C = np.array([(48, 210, 0), (195, 228, 0), (75, 55, 180), (150, 50, 50)], np.uint8); im = [Image.fromarray(C[seen(k)]).resize((128 * 7, 56 * 10), 0) for k in (range(25), (0, 1, 2, 3, 15, 4, 24))]; o = Image.new('RGB', (896, 1130)); o.paste(im[0], (0, 0)); o.paste(im[1], (0, 570)); o.save('build/look_chart.png'); print(len(spans()))
