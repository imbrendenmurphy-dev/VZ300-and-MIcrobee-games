"""V-Max's own large lettering: squared-off, cut corners, leaning into the wind.
py tools/letters.py makes build/letters.png to look at.  Shapes: strokes on a grid 6 wide, 8 high."""
import functools
import numpy as np
from PIL import Image, ImageDraw
SH = {k: [[(int(p[0]), int(p[1])) for p in s.split()] for s in v.split('|')] for k, v in {
 'A': '08 02 20 60 68|05 65', 'B': '04 54 65 68 08 00 50 62 54', 'C': '60 20 02 08 68', 'D': '00 08 48 66 62 40 00', 'E': '60 00 08 68|04 54', 'F': '60 00 08|04 54',
 'G': '60 10 01 08 68 65 45', 'H': '00 08|60 68|04 64', 'I': '10 18', 'J': '60 66 48 08 06', 'K': '00 08|60 24 04|24 68', 'L': '00 08 68', 'M': '08 00 34 60 68', 'N': '08 00 68 60',
 'O': '00 60 68 08 00', 'P': '08 00 60 65 05', 'Q': '00 60 68 08 00|45 68', 'R': '08 00 60 64 04|24 68', 'S': '60 20 02 04 64 66 48 08', 'T': '00 60|30 38', 'U': '00 08 48 66 60',
 'V': '00 03 38 63 60', 'W': '00 08 34 68 60', 'X': '00 68|60 08', 'Y': '00 02 34 62 60|34 38', 'Z': '00 60 08 68', '0': '20 60 66 48 08 02 20', '1': '10 30 38', '2': '00 60 64 04 08 68', '3': '00 60 68 08|14 64',
 '4': '00 04 64|60 68', '5': '60 00 04 64 68 08', '6': '60 00 08 68 64 04', '7': '00 60 28', '8': '00 60 68 08 00|04 64', '9': '64 04 00 60 68 08', '!': '10 15|18 18', '-': '14 54', ' ': '', '&': '68 02 10 30 32 05 08 48 65', '?': '00 60 64 34 35|38 38', "'": '10 12', '.': '18 18', '+': '14 54|32 36', '/': '08 60'}.items()}
WD = {'I': 2, '!': 2, "'": 2, '.': 2, ' ': 3, '1': 3}
@functools.lru_cache(None)
def shape(ch, w, h, tx, ty):
    """one letter w x h dots with strokes tx, ty thick, 4 x finer -> cover 0-1"""
    S = 8; im = Image.new('L', (w * S, h * S)); d = ImageDraw.Draw(im); n = WD.get(ch, 6); W, H = w * S, h * S; a, b = tx * S, ty * S
    q = lambda p: (p[0] / n * (W - a) if n != 2 else 0, p[1] / 8 * (H - b))
    for s in filter(None, SH[ch]):
        for i in range(max(1, len(s) - 1)):
            p0, p1 = q(s[i]), q(s[min(i + 1, len(s) - 1)]); pts = [(x + dx, y + dy) for x, y in (p0, p1) for dx in (0, a) for dy in (0, b)]
            c = sorted(pts); lo = []; hi = []                                  # the hull: a square nib drawn along the stroke
            cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
            for v in c:
                while len(lo) > 1 and cr(lo[-2], lo[-1], v) <= 0: lo.pop()
                lo.append(v)
            for v in reversed(c):
                while len(hi) > 1 and cr(hi[-2], hi[-1], v) <= 0: hi.pop()
                hi.append(v)
            d.polygon(lo[:-1] + hi[:-1], fill=255)
    return np.asarray(im).reshape(h, S, w, S).mean((1, 3)) / 255
def width(ch, w): return max(3, round(w * {2: .36, 3: .6}.get(WD.get(ch, 6), 1.3 if ch in 'MW' else 1.12 if ch in 'NQ' else 1)))
def mask(s, w, h, tx=2.4, ty=1.7, slant=.3, gap=2):
    """-> rows x dots, True where the letters are"""
    X = 0; parts = []
    for ch in s: ww = width(ch, w); parts.append((X, shape(ch, ww, h, min(tx, ww), ty) > .5)); X += ww + gap
    m = np.zeros((h, X - gap + int((h - 1) * slant + .5)), bool)
    for x, q in parts:
        for j in range(h): o = round((h - 1 - j) * slant); m[j, x + o:x + o + q.shape[1]] |= q[j]
    return m
def grow(m): 
    p = np.pad(m, 1); return p | np.roll(p, 1, 0) | np.roll(p, -1, 0) | np.roll(p, 1, 1) | np.roll(p, -1, 1) | np.roll(np.roll(p, 1, 0), 1, 1) | np.roll(np.roll(p, -1, 0), 1, 1) | np.roll(np.roll(p, 1, 0), -1, 1) | np.roll(np.roll(p, -1, 0), -1, 1)
def art(s, w, h, face='YYG', edge='B', drop=None, shine=None, **k):
    """lettering with an edge (and a second one, thrown down and right) -> rows of letters, '.' = clear"""
    m = mask(s, w, h, **k); e = grow(m); H, W = e.shape; dx, dy = (3, 1) if drop else (0, 0)
    g = np.full((H + dy, W + dx), '.')
    if drop:
        for i in range(1, dx + 1): g[min(i, dy):H + min(i, dy), i:W + i][e] = drop
    g[:H, :W][e] = edge
    for j in range(h):
        g[1 + j, 1:W - 1][m[j]] = face[min(len(face) - 1, j * len(face) // h)]
    return g
def fit(s, most, h, w=11, **k):
    """as wide as there is room for"""
    while True:
        g = art(s, w, h, tx=max(2, min(3, w * .29)), ty=2 if h > 9 else 1.5, **k)
        if g.shape[1] <= most: return g
        w -= .5
def rows(g): return [''.join(r) for r in g]
def logo():
    """V-MAX, 26 rows, with speed lines trailing from it"""
    g = art('V-MAX', 19, 23, face='YYYYGGG', drop='R', tx=5, ty=4, slant=.42, gap=2); m = g == '.'
    for y, x in ((7, 27), (12, 33), (17, 30)):
        pass
    return g
RGB = {'G': (0x30, 0xD2, 0), 'Y': (0xC1, 0xE5, 0), 'B': (0x4C, 0x3A, 0xB4), 'R': (0x9A, 0x32, 0x36), '.': (40, 40, 40)}
RGB2 = {'G': (0xBF, 0xC8, 0xAD), 'Y': (0x41, 0xAF, 0x71), 'B': (0xC8, 0x4E, 0xF0), 'R': (0xD4, 0x7F, 0), '.': (40, 40, 40)}
def look(gs, fn, two=(), k=5):
    W = max(g.shape[1] for g in gs) + 4; im = Image.new('RGB', (W, sum(g.shape[0] + 3 for g in gs)), (40, 40, 40)); y = 1
    for i, g in enumerate(gs):
        p = RGB2 if i in two else RGB
        for j, r in enumerate(g):
            for x, c in enumerate(r): im.putpixel((x + 2, y + j), p[c])
        y += g.shape[0] + 3
    im.resize((im.width * k, im.height * k * 3 // 2), 0).save(fn)
if __name__ == '__main__':
    L = [logo()]
    N = ['NEON CITY', 'RED CANYON', 'SUNSET COAST', 'POLAR RUN', 'MOON HARBOUR', 'ORBIT ONE', 'LOST TEMPLE', 'INFERNO']
    L += [fit(s, 124, 13) for s in N] + [fit(s, 92, 12) for s in ('GET READY', 'FINAL LAP', 'LOW POWER', 'SLIPSTREAM', 'LAP 2', 'GO!', '3 2 1', 'GHOST!')] + [fit(s, 100, 9) for s in ('STANDINGS', 'RECORDS')]
    look(L, 'build/letters.png', (3, 8), 4)
