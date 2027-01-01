"""What the film scenes are drawn with.  A picture is 64 x 128 dots of 0 to 3; places are in units of half a dot across, a third of a dot down (256 x 192), so round things are round.
Shades run along a ramp of the four colours, with a fine pattern only where two of them meet: big flat areas, as in the game."""
import numpy as np, math, random
from easel import get as plate
W, H = 128, 64; X, V = np.meshgrid(np.arange(W) * 2 + 1., np.arange(H) * 3 + 1.5); G, Y, B, R = 0, 1, 2, 3           # in the other set: buff, cyan, magenta, orange
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
NO = np.random.RandomState(4).rand(256, 512)
clamp = lambda t, a=0., b=1.: min(b, max(a, t)); ease = lambda t: (lambda t: t * t * (3 - 2 * t))(clamp(t)); lerp = lambda a, b, t: a + (b - a) * t
def tex(ox=0, oy=0): return np.roll(np.tile(BAY, (H // 4, W // 4)), (int(oy) % 4, int(ox) % 4), (0, 1))
TX = tex()
def noise(sx, sy, seed, ox=0., oy=0.):
    """smooth, 0 to 1, over places moved by ox, oy units"""
    r = np.random.RandomState(seed); g = r.rand(97, 97); x = (X + ox) / sx; y = (V + oy) / sy; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, e = x - i, y - j; f = f * f * (3 - 2 * f); e = e * e * (3 - 2 * e); q = lambda a, b: g[a % 97, b % 97]
    return (q(j, i) * (1 - f) + q(j, i + 1) * f) * (1 - e) + (q(j + 1, i) * (1 - f) + q(j + 1, i + 1) * f) * e
def new(c=B): return np.full((H, W), c, np.uint8)
def shade(I, m, s, ramp, soft=.6, t=None):
    """s: 0 the first colour of the ramp, 1 the last"""
    t = TX if t is None else t; p = np.clip(s, 0, 1) * (len(ramp) - 1); k = np.floor(p + .5 + (t - .5) * soft).astype(int).clip(0, len(ramp) - 1); I[m] = np.array(ramp, np.uint8)[k][m] if np.ndim(k) else ramp[k]
def disc(x, y, r, ry=None): return ((X - x) / r) ** 2 + ((V - y) / (ry or r)) ** 2 < 1
def ball(x, y, r, ry=None):
    """a round thing lit from the upper left: where, how bright"""
    u, v = (X - x) / r, (V - y) / (ry or r); h = 1 - u * u - v * v; return h > 0, .5 - .42 * (u + v * 1.1) * .7 + .25 * np.sqrt(np.clip(h, 0, 1))
def cap(x0, y0, x1, y1, r0, r1=None):
    """a rounded limb: where, how bright"""
    r1 = r0 if r1 is None else r1; qx, qy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * qx + (V - y0) * qy) / max(1e-6, qx * qx + qy * qy), 0, 1); r = r0 + (r1 - r0) * t; u, v = (X - x0 - t * qx) / r, (V - y0 - t * qy) / r; h = 1 - u * u - v * v; return h > 0, .5 - .42 * (u + v * 1.1) * .7 + .25 * np.sqrt(np.clip(h, 0, 1))
def poly(pts):
    """inside a polygon"""
    m = np.zeros((H, W), bool); n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if y0 != y1: m ^= ((V > min(y0, y1)) & (V <= max(y0, y1)) & (X < x0 + (V - y0) * (x1 - x0) / (y1 - y0)))
    return m
def edge(m): return m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
def rim(m): return ~m & (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1))
def dot(I, x, y, c):
    if 0 <= x < W and 0 <= y < H: I[int(y), int(x)] = c
def art(I, rows, x, y, k, flip=False):
    """a drawing in letters, by its top left dot; k: letter -> colour"""
    for j, r in enumerate(rows):
        for i, c in enumerate(r[::-1] if flip else r):
            if c != '.': dot(I, x + i, y + j, k[c])
def stars(I, f, seed, n=60, low=36, ox=0, c=(Y, G)):
    r = random.Random(seed)
    for i in range(n):
        x, y = (r.randint(0, 159) - int(ox)) % 160, r.randint(0, low)
        if (f + i * 7) % 50 > 3 and x < W and I[y, x] == I[0, 0]: I[y, x] = c[i % 3 == 0]
def moon(I, x, y, r=13, c=Y, bg=B): I[disc(x, y, r)] = c; I[disc(x, y, r) & disc(x + r * .5, y - r * .3, r * .86)] = bg
def tree(I, x, y, h, c, d, lit=None):
    """a fir by its foot, in dots"""
    for j in range(h):
        w = (j * 2 // 3) % 4 // 2 + j // 3
        for i in range(-w, w + 1): dot(I, x + i, y - h + j, d if i > 0 or j == h - 1 else lit if lit is not None and i == -w else c)
    dot(I, x, y, d)
def house(I, x, y, lit, roof=R, wall=Y, line=B, win=None, s=1):
    """a cottage by the middle of its foot, in dots; s: 1 far, 2 near"""
    w, h, rh = 5 * s, 4 * s, 4 * s
    for j in range(rh):
        for i in range(-w + (rh - 1 - j) // 1 - s, w - (rh - 1 - j) + s + 1): dot(I, x + i, y - h - rh + j, line if j == 0 or s > 1 and (i + j * 2) % 5 == 0 and j % 2 else roof)
    for j in range(h):
        for i in range(-w, w + 1): dot(I, x + i, y - h + j, line if abs(i) == w else wall)
    c = (Y if wall != Y else R) if lit else line; c = win if win is not None and lit else c
    for j in range(s):
        for i in range(s): dot(I, x - 3 * s + i + (s > 1), y - h + s + j, c); dot(I, x + 2 * s + i, y - h + s + j, c)
    for j in range(3 * s - s): dot(I, x, y - 1 - j, line); s > 1 and dot(I, x - 1, y - 1 - j, line)
# ---------------------------------------------------------------- words
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302""".split()))
def say(I, s, f, c=Y, bg=B, line=None, y=57):
    """a line of words in a band at the bottom, a letter with each picture; f: pictures since it began"""
    if f < 0: return
    I[y - 2:] = bg; I[y - 2] = c if line is None else line; x = (W - len(s) * 4 + 1) // 2
    for i, ch in enumerate(s[:f + 1]):
        for j, d in enumerate(F[ch]):
            for k in range(3):
                if int(d) >> (2 - k) & 1: dot(I, x + 4 * i + k, y + j, c)
