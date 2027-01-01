"""HIBERNAUT's own large letters.      py tools/lettering.py  -> build/lettering.png
LOGO: hull plate with the corners cut, one crack right through the word; icicles under it in the cold, embers in the warm.
CARD: 9 rows, for PRESS FIRE, the cards and the names: heavy above, running out in a point below, as ice does."""
import numpy as np
def _l(*rects, w=12, cut=(), h=17):
    m = np.zeros((h, w), bool)
    for x0, y0, x1, y1, *off in rects: m[y0:y1 + 1, x0:x1 + 1] = not off
    y, x = np.mgrid[0:h, 0:w]
    for c in cut:                                                                               # corners cut, two dots
        d = {'q': x + y, 'w': (w - 1 - x) + y, 'a': x + (h - 1 - y), 's': (w - 1 - x) + (h - 1 - y)}[c]; m[d < 2] = False
    return m
def _n():
    m = _l((0, 0, 3, 16), (8, 0, 11, 16)); y, x = np.mgrid[0:17, 0:12]; m |= (np.abs((x - 1.5) * 1.35 - (y - 2)) < 3.2) & (y > 0); m[:, :4] = True; m[:, 8:] = True; m[0:2, 4:8] &= (x[0:2, 4:8] < 6); return m
BIG = {'H': _l((0, 0, 3, 16), (8, 0, 11, 16), (0, 7, 11, 9), cut='q'), 'I': _l((0, 0, 3, 16), w=4), 'B': _l((0, 0, 11, 16), (4, 3, 7, 6, 1), (4, 10, 7, 13, 1), (11, 8, 11, 8, 1), cut='ws'), 'E': _l((0, 0, 10, 16), (4, 3, 10, 6, 1), (4, 10, 10, 13, 1), (10, 7, 10, 9, 1), w=11, cut='qa'),
       'R': _l((0, 0, 11, 16), (4, 3, 7, 6, 1), (4, 10, 7, 16, 1), (11, 8, 11, 9, 1), cut='w'), 'N': _n(), 'A': _l((0, 0, 11, 16), (4, 3, 7, 6, 1), (4, 10, 7, 16, 1), cut='qw'), 'U': _l((0, 0, 11, 16), (4, 0, 7, 13, 1), cut='as'), 'T': _l((0, 0, 11, 2), (4, 0, 7, 16), cut='')}
def big(s='HIBERNAUT', gap=2):
    """-> dots, and which letter each belongs to"""
    g = [BIG[c] for c in s]; w = sum(q.shape[1] + gap for q in g) - gap; m = np.zeros((17, w), bool); n = np.full((17, w), -1); x = 0
    for i, q in enumerate(g): m[:, x:x + q.shape[1]] = q; n[:, x:x + q.shape[1]] = i; x += q.shape[1] + gap
    return m, n
CARD = {k: v.split() for k, v in {
'A': '.####. ##..## ##..## ##..## ###### ##..## ##..## ##..## #....#', 'B': '#####. ##..## ##..## #####. ##..## ##..## ##..## #####. ###...', 'C': '.##### ##.... ##.... ##.... ##.... ##.... ##.... .##### ..###.', 'D': '#####. ##..## ##..## ##..## ##..## ##..## ##..## #####. ###...', 'E': '###### ##.... ##.... ####.. ##.... ##.... ##.... ###### .####.',
'F': '###### ##.... ##.... ##.... ####.. ##.... ##.... ##.... #.....', 'G': '.##### ##.... ##.... ##.... ##.### ##..## ##..## .##### ..###.', 'H': '##..## ##..## ##..## ##..## ###### ##..## ##..## ##..## #....#', 'I': '## ## ## ## ## ## ## ## #.', 'J': '....## ....## ....## ....## ....## ##..## ##..## .####. ..##..',
'K': '##..## ##..## ##.##. ####.. ####.. ##.##. ##..## ##..## #....#', 'L': '##.... ##.... ##.... ##.... ##.... ##.... ##.... ###### .####.', 'M': '##....## ###..### ######## ##.##.## ##.##.## ##....## ##....## ##....## #......#', 'N': '##...## ###..## ####.## ##.#### ##..### ##...## ##...## ##...## #.....#', 'O': '.####. ##..## ##..## ##..## ##..## ##..## ##..## .####. ..##..',
'P': '#####. ##..## ##..## ##..## #####. ##.... ##.... ##.... #.....', 'Q': '.####. ##..## ##..## ##..## ##..## ##..## ##.##. .###.# ..#...', 'R': '#####. ##..## ##..## ##..## #####. ##.##. ##..## ##..## #....#', 'S': '.##### ##.... ##.... .###.. ...##. ....## ....## #####. .###..', 'T': '###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..#...',
'U': '##..## ##..## ##..## ##..## ##..## ##..## ##..## .####. ..##..', 'V': '##..## ##..## ##..## ##..## ##..## ##..## .####. ..##.. ..#...', 'W': '##....## ##....## ##....## ##.##.## ##.##.## ######## .######. .##..##. ..#..#..', 'X': '##..## ##..## .####. ..##.. ..##.. .####. ##..## ##..## #....#', 'Y': '##..## ##..## ##..## .####. ..##.. ..##.. ..##.. ..##.. ..#...', 'Z': '###### ....## ...##. ..##.. ..##.. .##... ##.... ###### .####.',
'0': '.####. ##..## ##..## ##..## ##..## ##..## ##..## .####. ..##..', '1': '.##. ###. .##. .##. .##. .##. .##. .##. .#..', '2': '#####. ....## ....## ...##. ..##.. .##... ##.... ###### .####.', '3': '#####. ....## ....## ..###. ....## ....## ....## #####. .###..', '?': '#####. ....## ....## ...##. ..##.. ..##.. ...... ..##.. ..#...', '!': '## ## ## ## ## ## .. ## #.', '.': '.. .. .. .. .. .. .. ## #.', ',': '.. .. .. .. .. .. ## ## #.', '-': '.... .... .... .... #### #### .... .... ....', "'": '## ## #. .. .. .. .. .. ..', ' ': '... ... ... ... ... ... ... ... ...'}.items()}
_bad = [(k, [len(r) for r in v]) for k, v in CARD.items() if len(v) != 9 or len({len(r) for r in v}) > 1]; assert not _bad, _bad
def line(s): return np.hstack([np.array([[c == '#' for c in r + '.'] for r in CARD[ch]]) for ch in s])[:, :-1]
def grow(m):
    p = np.pad(m, 1); o = p.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): o |= np.roll(p, (dy, dx), (0, 1))
    return o[1:-1, 1:-1]
def put(a, m, x, y, c, rim=2):
    """letters m onto picture a at x, y; c: a colour, or one for each row; rim: the colour all round them, or None"""
    f = np.zeros(a.shape, bool); h, w = m.shape; y0, x0 = max(0, -y), max(0, -x); q = m[y0:min(h, a.shape[0] - y), x0:min(w, a.shape[1] - x)]; f[y + y0:y + y0 + q.shape[0], x + x0:x + x0 + q.shape[1]] = q
    if rim is not None: a[grow(f)] = rim
    a[f] = c if np.isscalar(c) else np.broadcast_to(np.asarray(c)[:, None], a.shape)[f]
def logo(a, css, y=2, t=0, gone=0., show=9):
    """the name on picture a, whose rows have the colour sets css.  t: the light that runs over it   show: how many letters are there"""
    m, n = big(); H, W = m.shape; x = (128 - W) // 2; f = np.zeros(a.shape, bool); f[y:y + H, x:x + W] = m & (n < show); L = np.zeros(a.shape, int) - 1; L[y:y + H, x:x + W] = n; yy, xx = np.mgrid[0:a.shape[0], 0:128]; cold = np.broadcast_to(np.asarray(css)[:, None] == 1, a.shape)
    crack = (np.abs(yy - (y + 5 + (xx - x) * .13 + 1.6 * np.sin(xx * .6))) < .5) & (L == 99); foot = np.zeros(a.shape, bool)
    for c in range(x, x + W):                                                                   # icicles
        k = (c * 7919 + 13) % 11
        if f[y + H - 1, c] and k % 3 != 1: q = 2 + k // 2; foot[y + H:y + H + q, c] = True
        elif f[y + 2, c] and not f[y + 4, c] and k % 2: foot[y + 3:y + 4 + k % 3, c] = True
    ice = foot & cold; body = f & ~crack; rim = grow(f | ice); a[rim] = 2; r = yy - y; shine = np.abs((xx + yy * 1.5) - (t % 190) + 20) < 4
    a[ice] = 1; a[f & cold & (r < 11)] = 0; a[f & cold & (r >= 11)] = np.where((xx + yy) % 2, 0, 1)[f & cold & (r >= 11)]; a[f & cold & (r >= 14)] = 1
    a[f & ~cold & (r < 9)] = 1; a[f & ~cold & (r >= 9)] = np.where((xx + yy) % 2, 1, 3)[f & ~cold & (r >= 9)]; a[f & ~cold & (r >= 13)] = 3
    a[f & crack] = 2; a[body & shine & (r < 14)] = np.where(cold, 1, 0)[body & shine & (r < 14)]; return a
if __name__ == '__main__':
    from PIL import Image; P = np.array([[(48, 210, 0), (193, 229, 0), (76, 58, 180), (154, 50, 54)], [(191, 200, 173), (65, 175, 113), (200, 78, 240), (212, 127, 0)]], np.uint8); a = np.full((150, 128), 2, np.uint8); css = np.zeros(150, int); css[:32] = 1; css[80:] = 1; css[47:64] = 1
    logo(a, css, 3, 60); logo(a, css, 36)
    for i, s in enumerate(('PRESS FIRE', 'ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', 'NEW GAME 12?!', 'OLD MOTHER')): put(a, line(s), 4, 70 + 14 * i, 0)
    Image.fromarray(P[css[:, None].repeat(128, 1), a]).resize((128 * 6, 150 * 9), 0).save('build/lettering.png')
