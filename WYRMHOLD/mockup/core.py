"""Native 128x64 painter for the VZ300 hires mode (6847 CG2, colour set 0).

Every pixel is one of four colours: G Y B R (green, yellow, blue, red).
VZ hires pixels are tall: 2 wide x 3 high on a 4:3 screen, so all shapes are
drawn in pixel units with ASPECT = 2/3 applied to vertical radii.

Two layers of thinking, like a cel animation studio:
  * backgrounds are *painted*: tonal ramps rendered with ordered dither
  * characters are *cels*: flat colours, ink outline in blue, no dither
"""
import math
import numpy as np
from PIL import Image

W, H = 128, 64
ASPECT = 2.0 / 3.0          # vertical radius = horizontal radius * ASPECT
G, Y, B, R = 0, 1, 2, 3
PAL = [(0x30, 0xD2, 0x00), (0xC1, 0xE5, 0x00), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)]
NAMES = {'G': G, 'Y': Y, 'B': B, 'R': R}

BAYER = np.array([[0, 8, 2, 10],
                  [12, 4, 14, 6],
                  [3, 11, 1, 9],
                  [15, 7, 13, 5]])

YY, XX = np.mgrid[0:H, 0:W]
BAY = BAYER[YY % 4, XX % 4]
# Patterns tuned for tall pixels: quarter tone is staggered dots (no
# horizontal-line look), half tone is a checker.  Threshold map: a pixel
# switches to the second colour when level > QUAD.


def quad_mask(lvl, ox=0, oy=0):
    """Pixels taking the second colour at level lvl (0..16, in quarters).
    lvl may be an array.  Quarter: staggered dots; half: checker."""
    x = XX + ox
    y = YY + oy
    dot = (x - 2 * y) % 4 == 0
    chk = (x + y) % 2 == 0
    q = np.rint(np.asarray(lvl) / 4.0)
    return np.where(q <= 0, False, np.where(q == 1, dot, np.where(q == 2, chk,
                    np.where(q == 3, ~((x - 2 * y) % 4 == 2), True))))

rng = np.random.default_rng(7)
NOISE = rng.integers(0, 16, size=(H, W))


def ink(spec):
    """'B' solid; 'BR6' = 6/16 of R over B (ordered dither)."""
    a = NAMES[spec[0]]
    if len(spec) == 1:
        return (a, a, 0)
    return (a, NAMES[spec[1]], int(spec[2:]))


class Canvas:
    def __init__(self, fill='G'):
        self.px = np.full((H, W), NAMES[fill], np.uint8)
        self.cel = np.zeros((H, W), bool)   # pixels belonging to cel layer

    # ---------------------------------------------------------- inks
    def apply(self, mask, spec, pat='bayer', ox=0, oy=0):
        a, b, lvl = ink(spec) if isinstance(spec, str) else spec
        if pat == 'bayer':
            out = np.where(quad_mask(lvl, ox, oy), b, a)
        else:
            out = np.where(self._pat(pat, ox, oy) < lvl, b, a)
        self.px[mask] = out[mask]

    def _pat(self, pat, ox=0, oy=0):
        if pat == 'bayer4':
            return BAYER[(YY + oy) % 4, (XX + ox) % 4]
        if pat == 'noise':
            return np.roll(np.roll(NOISE, oy, 0), ox, 1)
        if pat == 'hlines':     # horizontal hatching, good for skies
            return np.where((YY + oy) % 2 == 0, BAY // 2, 8 + BAY // 2)
        return BAY

    def ramp(self, mask, field, stops, pat='bayer', steps=4):
        """Paint mask with a tonal ramp.  field: float array 0..1 per pixel.
        stops: list of colour letters from t=0 to t=1, e.g. 'BRY'.
        Between neighbouring stops we dither in 17 levels."""
        n = len(stops) - 1
        f = np.clip(field, 0, 0.99999) * n
        seg = f.astype(int)
        frac = f - seg
        lvl = np.floor(frac * steps + 0.5) * (16 // steps)
        ca = np.array([NAMES[c] for c in stops])
        lo = ca[seg]
        hi = ca[np.minimum(seg + 1, n)]
        if pat == 'bayer':
            sel = quad_mask(lvl)
        else:
            sel = self._pat(pat) < lvl
        out = np.where(sel, hi, lo)
        self.px[mask] = out[mask]

    # ---------------------------------------------------------- masks
    @staticmethod
    def ellipse(cx, cy, rx, ry=None):
        if ry is None:
            ry = rx * ASPECT
        return ((XX + 0.5 - cx) / rx) ** 2 + ((YY + 0.5 - cy) / ry) ** 2 <= 1.0

    @staticmethod
    def rect(x0, y0, x1, y1):
        return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)

    @staticmethod
    def poly(pts):
        """Even-odd fill sampled at pixel centres."""
        px = XX + 0.5
        py = YY + 0.5
        inside = np.zeros((H, W), bool)
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 == y2:
                continue
            cond = ((y1 > py) != (y2 > py))
            xint = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            inside ^= cond & (px < xint)
        return inside

    @staticmethod
    def capsule(x1, y1, x2, y2, r1, r2=None):
        """Tapered stroke from (x1,y1) radius r1 to (x2,y2) radius r2,
        in aspect-corrected space (radii in horizontal pixels)."""
        if r2 is None:
            r2 = r1
        px = XX + 0.5
        py = (YY + 0.5) / ASPECT
        ay, by = y1 / ASPECT, y2 / ASPECT
        dx, dy = x2 - x1, by - ay
        L2 = dx * dx + dy * dy + 1e-9
        t = np.clip(((px - x1) * dx + (py - ay) * dy) / L2, 0, 1)
        qx = x1 + t * dx
        qy = ay + t * dy
        d = np.sqrt((px - qx) ** 2 + (py - qy) ** 2)
        return d <= r1 + (r2 - r1) * t

    # ---------------------------------------------------------- cels
    def cel_fill(self, mask, colour):
        self.px[mask] = NAMES[colour]
        self.cel |= mask

    def outline(self, mask, colour='B', thick=1):
        """Ink line around a cel silhouette (outside, 4-neighbour)."""
        m = mask.copy()
        ring = np.zeros_like(m)
        for _ in range(thick):
            grown = m.copy()
            grown[1:, :] |= m[:-1, :]
            grown[:-1, :] |= m[1:, :]
            grown[:, 1:] |= m[:, :-1]
            grown[:, :-1] |= m[:, 1:]
            ring |= grown & ~m
            m = grown
        self.px[ring] = NAMES[colour]
        self.cel |= ring

    def plot(self, x, y, colour):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H:
            self.px[y, x] = NAMES[colour]

    def sprite(self, x0, y0, rows, key=None, mirror=False):
        """Hand-placed pixels: rows of chars, '.' or ' ' transparent."""
        key = key or {}
        for j, row in enumerate(rows):
            if mirror:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in '. ':
                    continue
                c = key.get(ch, ch)
                self.plot(x0 + i, y0 + j, c)

    # ---------------------------------------------------------- output
    def rgb(self, scale_x=4, scale_y=6):
        pal = np.array(PAL, np.uint8)
        img = pal[self.px]
        img = img.repeat(scale_y, 0).repeat(scale_x, 1)
        return Image.fromarray(img, 'RGB')

    def vzbytes(self):
        """2 bits a pixel, leftmost pixel in the top bits: 32 bytes a row."""
        p = self.px.reshape(H, W // 4, 4).astype(np.uint16)
        b = (p[:, :, 0] << 6) | (p[:, :, 1] << 4) | (p[:, :, 2] << 2) | p[:, :, 3]
        return b.astype(np.uint8).tobytes()


# ----------------------------------------------------------------- lettering
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "11110", "10001", "10001", "10001", "11110"],
    'C': ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "11110", "10000", "10000", "10000", "11111"],
    'F': ["11111", "10000", "11110", "10000", "10000", "10000", "10000"],
    'G': ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    'H': ["10001", "10001", "11111", "10001", "10001", "10001", "10001"],
    'I': ["111", "010", "010", "010", "010", "010", "111"],
    'K': ["10001", "10010", "11100", "10010", "10001", "10001", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'R': ["11110", "10001", "10001", "11110", "10010", "10001", "10001"],
    'S': ["01111", "10000", "01110", "00001", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "'": ["1", "1", "0", "0", "0", "0", "0"],
    '-': ["000", "000", "000", "111", "000", "000", "000"],
    '.': ["0", "0", "0", "0", "0", "0", "1"],
    ' ': ["000", "000", "000", "000", "000", "000", "000"],
}


def text_width(s, sx=1, gap=1):
    return sum(len(FONT[c][0]) * sx + gap for c in s) - gap


def text(cv, s, x, y, colour, shadow=None, sx=1, sy=1, gap=1, centre=False):
    if centre:
        x = (W - text_width(s, sx, gap)) // 2
    for layer, (dx, dy, col) in enumerate(([(1, 1, shadow)] if shadow else []) + [(0, 0, colour)]):
        cx = x
        for ch in s:
            g = FONT[ch]
            for j, row in enumerate(g):
                for i, bit in enumerate(row):
                    if bit == '1':
                        for a in range(sx):
                            for b in range(sy):
                                cv.plot(cx + i * sx + a + dx, y + j * sy + b + dy, col)
            cx += len(g[0]) * sx + gap
