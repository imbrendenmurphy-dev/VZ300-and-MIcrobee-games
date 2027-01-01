"""HIBERNAUT: mock screens for CONCEPT.md, 128 x 64 dots in the VZ's own four colours a picture.   py concept/mock.py
Drawings only: nothing here is the game. A dot is 2 wide and 3 high. Colours 0 to 3: warm = green yellow blue red, cold = buff cyan magenta orange."""
import numpy as np, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 128, 56
PAL = {'warm': [(48, 210, 0), (193, 229, 0), (76, 58, 180), (154, 50, 54)], 'cold': [(191, 200, 173), (65, 175, 113), (200, 78, 240), (212, 127, 0)]}      # (as VZonPC shows them)
yy, xx = np.mgrid[0:H, 0:W].astype(float)
CHK = ((yy + xx) % 2 == 0); QTR = (yy % 2 == 0) & ((xx + (yy % 4)) % 4 == 0); LINES = (yy % 3 == 0)
def noise(sx, sy, seed):
    r = np.random.RandomState(seed); g = r.rand(int(H / sy) + 3, int(W / sx) + 3); x, y = xx / sx, yy / sy; i, j = x.astype(int), y.astype(int); f, e = x - i, y - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - e) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * e - .5
def ell(cx, cy, rx, ry): return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
def poly(p):
    from PIL import ImageDraw
    i = Image.new('1', (W, H)); ImageDraw.Draw(i).polygon([(int(a), int(b)) for a, b in p], fill=1); return np.array(i)
def seg(ax, ay, bx, by):
    px, py, qx, qy = xx - ax, (yy - ay) * 1.5, bx - ax, (by - ay) * 1.5; t = np.clip((px * qx + py * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); return np.hypot(px - t * qx, py - t * qy)
def path(pts): return np.minimum.reduce([seg(*a, *b) for a, b in zip(pts, pts[1:])])
def edge(m):
    p = np.pad(m, 1, mode='edge'); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
def grow(m): p = np.pad(m, 1); return m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
def top(m): return m & ~np.vstack([m[:1] | True, m[:-1]])

# the hibernaut, 12 x 14: o = outline (blue / magenta), s = suit (yellow / buff), h = heat (red / orange), . = clear
STAND = """....oooo....
...osssso...
..ossshhho..
..ossshhho..
...osssso...
..ohsssoooo.
.ohhosssssso
.ohhossooooo
.ohhossso...
..oosssso...
..ossosso...
..osoooso...
.ossoooso...
.oooo.oooo..""".split()
RUN = """.....oooo...
....osssso..
...ossshhho.
...ossshhho.
....osssso..
..ohsssoooo.
.ohhossssssо
.ohhossooooo
..ohsssso...
..osssssso..
.osssoossso.
osso...osso.
oso....oosso
oo.......ooo""".replace('о', 'o').split()
CURL = """...oooo...
..osssso..
.oshhhsso.
oshhhhssso
osshhssoso
.osssssoo.
..osssso..
...oooo...""".split()
def spr(im, s, x, y, key):
    for j, r in enumerate(s):
        for i, c in enumerate(r):
            if c in key and 0 <= y + j < im.shape[0] and 0 <= x + i < W: im[y + j, x + i] = key[c]
WK, CK = {'o': 2, 's': 1, 'h': 3}, {'o': 2, 's': 0, 'h': 3}
F = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,%-\'', '757 656 744 656 747 744 755 575 727 116 556 447 577 655 757 764 757 665 747 722 557 552 557 525 522 717 757 262 717 717 551 747 447 711 757 751 000 002 512 070 220'.split()))
FONT = {'A': '25755', 'B': '65656', 'C': '34443', 'D': '65556', 'E': '74647', 'F': '74644', 'G': '34553', 'H': '55755', 'I': '72227', 'J': '11152', 'K': '55655', 'L': '44447', 'M': '57755', 'N': '65555', 'O': '25552', 'P': '65644', 'Q': '25573', 'R': '65655', 'S': '34216', 'T': '72222', 'U': '55557', 'V': '55552', 'W': '55775', 'X': '55255', 'Y': '55222', 'Z': '71247', '0': '75557', '1': '26227', '2': '61247', '3': '61216', '4': '55711', '5': '74616', '6': '34752', '7': '71122', '8': '25252', '9': '25716', '.': '00002', ',': '00024', '%': '51245', '-': '00700', "'": '22000'}
def text(im, s, x, y, c):
    for ch in s:
        for j, d in enumerate(FONT.get(ch, '00000')):
            for i in range(3):
                if int(d) >> (2 - i) & 1: im[y + j, x + i] = c
        x += 4
def finish(v, name, pal, heat, right, words=None):
    im = np.full((64, W), 2, np.uint8); im[:56] = v; ink = 1 if pal == 'warm' else 0
    if words:
        im[34:56] = 2; im[34] = ink
        for k, s in enumerate(words): text(im, s, 4, 37 + 6 * k, ink)
    im[56] = 3 if pal == 'cold' else 1; text(im, 'HEAT', 2, 58, ink)
    for k in range(10): im[58:62, 20 + 4 * k:23 + 4 * k] = 3 if k < heat else 2
    for k in range(heat, 10): im[61, 20 + 4 * k:23 + 4 * k] = ink
    text(im, right, 126 - 4 * len(right), 58, ink)
    p = np.array(PAL[pal], np.uint8)[im]; i = Image.fromarray(p).resize((512, 384), Image.NEAREST); i.save(os.path.join(HERE, name + '.png')); return i

def rock(v, m, seed, pal):
    n, f = noise(9, 6, seed), noise(3, 2, seed + 1)
    if pal == 'cold': v[m] = 2; v[m & (n > .12) & CHK] = 1; t = top(m); v[t | (np.roll(t, 1, 0) & m)] = 0; v[m & (f > .36)] = 1
    else: v[m] = 2; v[m & (n > .05) & CHK] = 0; v[m & (f > .38)] = 0; t = top(m); v[t | (np.roll(t, 1, 0) & m & (f > -.1))] = 0; v[t & (f > .1)] = 1
def cave(seed):
    w = noise(11, 8, seed) * 7; return (yy < 5 + w) | ((xx < 46 + w) & (yy > 40 + w * .3)) | (yy > 49 + w * .4) | ((xx > 121 + w * .5))
def beast(cx, cy, k):
    """the thing in the ice: a long skull, a jaw, a coil of ribs behind it.  -> body, bone, eye"""
    P = lambda a: [(cx + x * k, cy + y * k) for x, y in a]
    skull = poly(P([(-26, 2), (-20, -5), (-8, -10), (4, -10), (11, -5), (12, 3), (4, 5), (-10, 4)])); jaw = poly(P([(-23, 11), (-10, 9), (4, 6), (11, 4), (8, 11), (-4, 14), (-18, 14)]))
    sp = [(8, -2), (18, -9), (27, -7), (30, 2), (25, 10), (17, 13)]; c = path(P(sp)); coil = c < 5.2 * k
    teeth = np.zeros((H, W), bool)
    for i in range(6): teeth |= poly(P([(-23 + i * 4, 2.5), (-20 + i * 4, 3), (-21.5 + i * 4, 7)])); teeth |= poly(P([(-20 + i * 4, 10.5), (-17 + i * 4, 10), (-18.5 + i * 4, 6.8)]))
    ribs = coil & (np.floor((np.arctan2(yy - cy - 1 * k, xx - cx - 18 * k)) * 5) % 2 == 0)
    return skull | jaw | coil, teeth, ell(cx - 4 * k, cy - 4 * k, 3.4 * k, 2.3 * k), ribs, skull | jaw

def frozen():
    v = np.zeros((H, W), np.uint8); n = noise(16, 10, 3); v[(n > .1) & QTR] = 1; v[(yy > 30) & QTR] = 1
    ice = poly([(55, 7), (70, 2), (112, 3), (122, 14), (121, 50), (52, 50), (50, 30)]); v[ice] = 1; v[ice & (noise(5, 14, 8) > .2) & CHK] = 0
    b, t, e, r, h = beast(84, 27, 1.05); v[ice & grow(b)] = 1; v[b & CHK] = 2; v[h] = 2; v[r] = 2; v[edge(h)] = 2; v[h & (noise(4, 3, 4) > .25)] = 1; v[t] = 0; v[e] = 0; v[edge(e)] = 2
    v[ice & (np.abs((xx * .8 + yy * 1.4) % 41 - 20) < .8)] = 0; v[edge(ice)] = 0; rock(v, cave(5), 5, 'cold')
    for x, l in ((8, 9), (13, 14), (19, 7), (37, 11), (42, 6)): m = poly([(x, 4), (x + 4, 4), (x + 2, 4 + l)]); v[m] = 1; v[edge(m)] = 0
    spr(v, STAND, 30, 27, CK); return v
def thawed():
    v = np.full((H, W), 2, np.uint8); n = noise(16, 10, 3); v[(n > .1) & QTR] = 0
    hole = poly([(60, 10), (74, 5), (108, 6), (116, 16), (114, 40), (62, 40), (56, 26)]); v[hole & QTR] = 3; v[edge(hole) & CHK] = 3; v[seg(74, 40, 92, 8) < 1.2] = 3; v[seg(92, 40, 104, 12) < 1.2] = 3
    water = (yy > 42) & (xx > 44); v[water] = 2; v[(np.abs(yy - 42) < 1) & (xx > 44)] = 1; v[water & (yy % 3 == 0) & (noise(7, 1.2, 9) > .15)] = 0
    rock(v, cave(5), 5, 'warm')
    for x, l in ((8, 18), (14, 12), (21, 22), (38, 26), (57, 14), (76, 10), (101, 20), (113, 13)):
        for j in range(4, 4 + l): d = int(round(np.sin(j * .5 + x) * 1.2)); v[j, x + d] = 0; v[j, x + d + (1 if j % 4 < 2 else -1)] = 0 if j % 2 else 1
        v[3 + l:6 + l, x - 1:x + 2] = 1; v[4 + l, x] = 3
    for x in (4, 50, 88, 118): f = ell(x, 41, 5, 3); v[f] = 0; v[top(f)] = 1; v[(np.abs(xx - x) < 1) & (yy > 41) & (yy < 48)] = 1
    spr(v, STAND, 30, 27, WK); return v
def boss():
    v = np.full((H, W), 2, np.uint8); v[QTR & (noise(20, 9, 2) > 0)] = 0; b, t, e, r, h = beast(78, 24, 1.85)
    v[grow(b)] = 2; v[b] = 0; v[b & ~h & CHK] = 2; v[r] = 0; v[edge(r)] = 1; v[h] = 0; v[h & (yy < 17)] = 1; v[h & (yy < 21) & CHK] = 1; v[h & (noise(7, 4, 4) > .22)] = 2; v[edge(h)] = 2
    v[t] = 1; v[edge(e) | grow(e)] = 2; v[e] = 3; v[ell(69, 16, 2, 2)] = 1; throat = ell(66, 39, 13, 2.6); v[throat] = 3
    fl = yy > 51 + noise(12, 5, 6) * 3; rock(v, fl, 6, 'warm'); spr(v, RUN, 9, 37, WK)
    for i in range(3): x = 25 + i * 9; y = 41 - i * 6; v[y:y + 2, x:x + 5] = 1; v[y, x + 4] = 3
    return v
def arc():
    v = np.zeros((H, W), np.uint8); v[(noise(18, 9, 12) > .05) & QTR] = 1
    for x in (20, 62, 104): p = (np.abs(xx - x) < 5); v[p] = 1; v[p & CHK] = 0; v[np.abs(np.abs(xx - x) - 5) < .6] = 2
    w = noise(9, 6, 14) * 4; m = (yy < 6 + w) | (yy > 45 + w * .5) | ((yy > 33) & (xx > 98) & (xx < 122)) | ((xx < 18) & (yy > 24) & (yy < 30)); rock(v, m, 14, 'cold')
    spr(v, STAND, 42, 31, CK); pts = [(54, 37)]
    for i in range(1, 9): pts.append((54 + i * 5.2, 37 - i * 2.7 + (2.2 if i % 2 else -2.2)))
    d = path(pts); v[d < 2.3] = 2; v[d < 1.3] = 3
    for x, y in ((100, 13), (78, 8), (112, 26)):
        g = ell(x, y, 7, 4.5); v[grow(g)] = 2; v[g] = 3; v[ell(x - 2, y, 2.2, 1.6)] = 0
        for k in (-5, -1, 3): v[seg(x + k, y + 4, x + k * 1.6, y + 8) < .9] = 2
    for k in range(9): a = k * .7; v[seg(100 + 8 * np.cos(a), 13 + 6 * np.sin(a), 100 + 12 * np.cos(a), 13 + 9 * np.sin(a)) < .8] = 3
    return v
def number4():
    v = np.zeros((H, W), np.uint8); v[(noise(18, 9, 21) > 0) & QTR] = 1; m = (yy > 31 + noise(12, 5, 22) * 3) | (yy < 3 + noise(9, 5, 23) * 5) | (xx > 116 + noise(5, 6, 24) * 8); rock(v, m, 22, 'cold')
    ice = poly([(62, 32), (64, 14), (72, 8), (84, 9), (91, 17), (93, 32)]); v[ice] = 1; v[ice & CHK & (noise(5, 9, 8) > .1)] = 0; v[edge(ice)] = 0
    spr(v, STAND, 72, 17, {'o': 2, 's': 0, 'h': 2}); spr(v, STAND, 36, 17, CK); v[seg(86, 13, 86, 13) < 3] = 3; return v
def curl():
    v = np.full((H, W), 2, np.uint8); m = np.ones((H, W), bool); d = np.minimum(path([(0, 40), (46, 40), (60, 28), (84, 28), (96, 40), (128, 40)]), path([(60, 28), (60, 10), (128, 10)])); m[d < 9] = False; rock(v, m, 31, 'warm'); v[(~m) & QTR & (noise(9, 5, 3) > 0)] = 0
    e = (d >= 9) & (d < 10.6); v[e] = 1; v[(d >= 10.6) & (d < 12)] = 2
    for x in (22, 108): v[(np.abs(xx - x) < 3) & (d > 8.5) & (d < 13)] = 3
    spr(v, CURL, 66, 25, WK); 
    for x, y in ((56, 29), (50, 33), (44, 37)): v[y, x:x + 3] = 1
    f = ell(116, 38, 5, 4); v[grow(f)] = 2; v[f] = 3; v[ell(114, 37, 1.6, 1.4)] = 1
    for k in (-4, 0, 4): v[seg(116 + k, 41, 116 + k * 1.5, 45) < .8] = 3
    return v
if __name__ == '__main__':
    P = [finish(frozen(), '1-cold', 'cold', 7, 'THE STACKS'), finish(thawed(), '2-warm', 'warm', 9, 'THE STACKS'), finish(boss(), '3-boss', 'warm', 4, 'OLD MOTHER'),
         finish(arc(), '4-arc', 'cold', 5, 'FOUNDRY'), finish(number4(), '5-number', 'cold', 3, 'WELL', ['NUMBER FOUR.  THE SAME FACE.', 'THE SAME SUIT.  THEY CAME AS', 'FAR AS THIS.  TAKE THE LAMP.']), finish(curl(), '6-curl', 'warm', 8, 'ORCHARD')]
    s = Image.new('RGB', (3 * 520 + 8, 2 * 392 + 8))
    for k, i in enumerate(P): s.paste(i, (8 + k % 3 * 520, 8 + k // 3 * 392))
    s.save(os.path.join(HERE, 'screens.png'))
