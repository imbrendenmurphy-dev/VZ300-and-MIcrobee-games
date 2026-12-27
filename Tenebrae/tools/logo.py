"""The name, as it stands on the title: cut like letters on a tomb.  The T is a sword, its hilt a beam over the word; the last E trails off under all of it.   py tools/logo.py -> build/logo.png
Every letter is a few polygons (x in dots, y in rows; a row is one and a half dots high), painted 12 times as large and thinned out again."""
import numpy as np, os, sys
from PIL import Image, ImageDraw
LW, LH, K = 124, 29, 12
def lozenge(x, y, a, b): return [(x, y - b), (x + a, y), (x, y + b), (x - a, y)]
def stem(x, y0, y1, w, f=1.1):
    """a stroke that widens to both ends"""
    m = (y0 + y1) / 2; return [(x - f, y0), (x + w + f, y0), (x + w, y0 + 2.2), (x + w - .2, m), (x + w, y1 - 2.2), (x + w + f, y1), (x - f, y1), (x, y1 - 2.2), (x + .2, m), (x, y0 + 2.2)]
def E(x, y0=8, y1=23):
    m = (y0 + y1) / 2; return [stem(x + 1.2, y0, y1, 3.2)], [[(x + 3, y0), (x + 11.6, y0), (x + 11.2, y0 + 4.4), (x + 9.6, y0 + 1.7), (x + 3, y0 + 1.5)], [(x + 3, m - .8), (x + 7.5, m - .8), (x + 9.4, m - 2.6), (x + 9.4, m + 2.6), (x + 7.5, m + .8), (x + 3, m + .8)], [(x + 3, y1 - 1.5), (x + 9.4, y1 - 1.7), (x + 12, y1 - 5), (x + 11.6, y1), (x + 3, y1)]], []
def N(x, y0=8, y1=23): return [[(x - .6, y0), (x + 4.6, y0), (x + 12.4, y1 - 3), (x + 12.4, y1 + 3.5), (x + 10.2, y1), (x + 3, y0 + 6), (x + 3, y1 - 1.6), (x + 4.2, y1), (x - .4, y1), (x + 1.2, y1 - 1.6), (x + 1.2, y0 + 2)]], [[(x + 8.8, y0), (x + 14, y0), (x + 12.4, y0 + 1.8), (x + 12.4, y1), (x + 10.6, y1 - 3), (x + 10.6, y0 + 1.8)]], []
def B(x, y0=8, y1=23): m = (y0 + y1) / 2 - .4; return [stem(x + 1.2, y0, y1, 3.2)], [[(x + 3, y0), (x + 8, y0), (x + 11, y0 + 3.4), (x + 8, m), (x + 12, m + 3.7), (x + 8.6, y1), (x + 3, y1)]], [[(x + 4.5, y0 + 1.5), (x + 6.8, y0 + 1.5), (x + 7.9, y0 + 3.5), (x + 6.2, m - .8), (x + 4.5, m - .8)], [(x + 4.5, m + .8), (x + 6.6, m + .8), (x + 8.7, m + 3.8), (x + 7, y1 - 1.5), (x + 4.5, y1 - 1.5)]]
def R(x, y0=8, y1=23): m = (y0 + y1) / 2; return [stem(x + 1.2, y0, y1, 3.2)], [[(x + 3, y0), (x + 8, y0), (x + 11.2, y0 + 3.6), (x + 8, m + .6), (x + 3, m + .6)], [(x + 5, m), (x + 8.4, m), (x + 12.4, y1 - 2), (x + 15, y1 + 2.6), (x + 9.6, y1)]], [[(x + 4.5, y0 + 1.5), (x + 6.8, y0 + 1.5), (x + 8, y0 + 3.6), (x + 6.4, m - .9), (x + 4.5, m - .9)]]
def A(x, y0=8, y1=23): return [[(x + 5.6, y0 - 3.4), (x + 7.6, y0), (x + 12, y1 - 2), (x + 13.6, y1), (x + 7.6, y1), (x + 8.7, y1 - 1.6), (x + 5.4, y0 + 4)]], [[(x + 5.6, y0 - 3.4), (x + 6.6, y0 + 1.5), (x + 2.6, y1 - 1.6), (x + 4, y1), (x - 1.2, y1), (x + .6, y1 - 1.6)], [(x + 2.6, y1 - 6.4), (x + 6, y1 - 4), (x + 9.4, y1 - 6.4), (x + 9.4, y1 - 4.6), (x + 6, y1 - 2.2), (x + 2.6, y1 - 4.6)]], []
def sword(x):
    """the T"""
    return [[(x + 7.6, 1), (x + 12.4, 1), (x + 11.9, 6), (x + 11.9, 22), (x + 10, 28.6), (x + 8.1, 22), (x + 8.1, 6)]], [[(x - 1, 6.6), (x + .6, 1.4), (x + 3, 2.6), (x + 18, 2.6), (x + 23, 1.2), (x + 21.4, 4.4), (x + 19, 7.4), (x + 17.4, 4.8), (x + 4, 4.8), (x + 2.2, 5)], [(x + 6, 21), (x + 14, 21), (x + 12.4, 22.6), (x + 7.6, 22.6)]], []
def last(x): a, b, c = E(x, 5, 23); return a, b[:2] + [[(x + 3, 21.4), (x + 9.4, 21.2), (x + 13, 17), (x + 12.8, 22), (x + 10, 24), (x - 2, 25.4), (x - 40, 26.6), (x - 86, 26), (x - 40, 25.6), (x + 1, 23)]], c
WORD = [(sword, 1), (E, 19.5), (N, 33), (E, 49), (B, 62.5), (R, 76), (A, 91), (last, 107)]
def mask(only=None):
    im = Image.new('L', (LW * K, LH * K), 0); d = ImageDraw.Draw(im); q = lambda p: [(a * K, b * K) for a, b in p]
    for f, x in WORD:
        a, b, c = f(x); [d.polygon(q(p), 255) for p in a + b]; [d.polygon(q(p), 0) for p in c]
    d.polygon(q(lozenge(60, 26.2, 5, 2.4)), 255); return np.asarray(im, float).reshape(LH, K, LW, K).mean((1, 3)) / 255
def logo():
    """-> rows of letters as sprites.py has them: s light, h red, o dark round it, . nothing"""
    m = mask() > .47; p = np.pad(m, 1); low = ~p[2:, 1:-1] | ~p[2:, 2:]; o = np.zeros_like(m)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): o |= np.roll(np.roll(p, a, 0), b, 1)[1:-1, 1:-1]
    y, x = np.mgrid[0:LH, 0:LW]; red = m & (low & (y > 9) | (y > 18) & ((x + y) % 2 == 0) & ~(y > 23)); eye = (abs(x - 60) < 2) & (abs(y - 26) < 1) & m; r = np.full((LH, LW), '.'); r[o] = 'o'; r[m] = 's'; r[red] = 'h'; r[eye] = 'h'; return [''.join(q) for q in r]
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = {'.': (76, 58, 180), 'o': (76, 58, 180), 's': (193, 229, 0), 'h': (154, 50, 54)}; Image.fromarray(np.array([[P[c] for c in r] for r in logo()], np.uint8)).resize((LW * 8, LH * 12), 0).save('build/logo.png')
