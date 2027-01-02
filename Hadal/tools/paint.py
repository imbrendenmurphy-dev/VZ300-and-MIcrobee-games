"""What the film is painted with.  A dot is 0 green / buff, 1 yellow / cyan, 2 blue / magenta, 3 red / orange.
The rule: 2 is the dark; 0 and 1 are scenery; 3 (red, orange) is ONLY for what can hurt you or be hurt."""
import numpy as np
W, H = 128, 56
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
PAL = np.array([[(46, 210, 0), (196, 230, 0), (76, 58, 180), (156, 48, 48)], [(188, 200, 172), (64, 176, 128), (200, 78, 240), (208, 128, 0)]], np.uint8)
B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
def bayer(x, y): return B4[np.asarray(y).astype(int) & 3, np.asarray(x).astype(int) & 3]
def smooth(a, b, x): t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_g = np.random.default_rng(7).random((256, 256)).astype(np.float32)
def noise(x, y=0.):
    x, y = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: _g[b & 255, a & 255]
    return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
def fbm(x, y=0., n=3): return sum(noise(x * 2 ** k + 17 * k, y * 2 ** k + 5 * k) / 2 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
def ramp(tone, bx, by, order=(2, 0, 1)):
    """tone 0..1 -> dots, dithered on the grid (bx, by), which moves with what is painted: so the dither never crawls"""
    t = np.clip(tone, 0, .999) * (len(order) - 1); k = t.astype(int); f = smooth(.12, .88, t - k); return np.array(order, np.uint8)[np.minimum(k + (f > bayer(bx, by)), len(order) - 1)]
def pack(a): a = a.astype(np.uint8); return (a[..., 0::4] << 6 | a[..., 1::4] << 4 | a[..., 2::4] << 2 | a[..., 3::4])
def png(frames, css, out, cols=6, scale=2):
    from PIL import Image
    n = len(frames); rows = -(-n // cols); w, h = W * 2 * scale + 4, frames[0].shape[0] * 3 * scale + 4; im = np.zeros((rows * h, cols * w, 3), np.uint8) + 24
    for i, f in enumerate(frames): c = PAL[css[i]][f]; c = np.repeat(np.repeat(c, 3 * scale, 0), 2 * scale, 1); y, x = i // cols * h, i % cols * w; im[y:y + c.shape[0], x:x + c.shape[1]] = c
    Image.fromarray(im).save(out)
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?>;<"
FONT = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302 42124 02024 12421""".split()))
def text(a, s, x, y, c=1, big=1, rim=2):
    """words into a picture, with a dark rim"""
    m = np.zeros((5 * big, len(s) * 4 * big), bool)
    for i, ch in enumerate(s):
        for r, d in enumerate(FONT[ch]):
            for k in range(3):
                if int(d) >> (2 - k) & 1: m[r * big:(r + 1) * big, (i * 4 + k) * big:(i * 4 + k + 1) * big] = True
    if x is None: x = (W - m.shape[1] + big) // 2
    p = np.zeros((H, W), bool); p[y:y + m.shape[0], x:x + m.shape[1]] = m[:H - y, :W - x]
    if rim is not None: a[grow(p)] = rim
    a[p] = c
def warning(a, y, css=0):
    """WARNING, to be read at a glance: light letters on a red plate with a light edge (red letters on blue, as until 0.17, run into a dim purple on a real screen)"""
    w = 72; x = (W - w) // 2; a[y - 4:y + 14, x - 2:x + w + 2] = 2; l = 0 if css else 1; a[y - 3:y + 13, x - 1:x + w + 1] = l; a[y - 2:y + 12, x:x + w] = 3; text(a, 'WARNING', None, y, l, 2, None)
def grow(m):
    o = m.copy(); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]; q = o.copy(); return q
def depth(s, n=16):
    """how many dots inside, up to n"""
    d = np.zeros(s.shape, np.float32); m = s.copy()
    for _ in range(n):
        d += m; e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]; m = e
    return d
