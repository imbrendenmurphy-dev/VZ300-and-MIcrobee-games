"""gfx.py - shared picture tools: the palette, one-ink sprites with a hole colour, previews.

A Microbee cell is 8 x 8 pixels with one ink and one paper, so a sprite is two
bit planes: INK (drawn in the sprite's colour) and MASK (everything the sprite
covers).  MASK without INK shows the cell's paper: outlines, eyes, folds.
Shapes are drawn at 8 x and thinned down, then the mask grows by one pixel."""
from PIL import Image, ImageDraw, ImageFilter
import math

PAL = [(0,0,0),(170,0,0),(0,170,0),(170,85,0),(0,0,170),(170,0,170),(0,170,170),(170,170,170),
       (85,85,85),(255,85,85),(85,255,85),(255,255,85),(85,85,255),(255,85,255),(85,255,255),(255,255,255)]
(BLACK,RED,GREEN,BROWN,BLUE,MAGENTA,TEAL,GREY,DARK,SALMON,LIME,YELLOW,SKY,PINK,CYAN,WHITE) = range(16)
S = 8


class Spr:
    """a sprite frame under construction, w x h pixels"""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.i = Image.new('L', (w * S, h * S), 0)      # ink
        self.m = Image.new('L', (w * S, h * S), 0)      # solid (before the outline)
        self.c = Image.new('L', (w * S, h * S), 0)      # which colour each pixel wants
        self.di, self.dm, self.dc = ImageDraw.Draw(self.i), ImageDraw.Draw(self.m), ImageDraw.Draw(self.c)
        self.pen = WHITE
        self.ox = 0             # drawn this far from the object's left edge

    def _both(self, fn, c, *a, **k):
        getattr(self.di, fn)(*a, fill=255 if c else 0, **k)
        getattr(self.dm, fn)(*a, fill=255, **k)
        if c: getattr(self.dc, fn)(*a, fill=self.pen, **k)

    def poly(self, pts, c=1):
        self._both('polygon', c, [(x * S, y * S) for x, y in pts])

    def ell(self, x0, y0, x1, y1, c=1):
        self._both('ellipse', c, [x0 * S, y0 * S, x1 * S, y1 * S])

    def rect(self, x0, y0, x1, y1, c=1):
        self._both('rectangle', c, [x0 * S, y0 * S, x1 * S - 1, y1 * S - 1])

    def line(self, pts, w, c=1):
        r = w * S / 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 4))
            for k in range(n + 1):
                x, y = (x0 + (x1 - x0) * k / n) * S, (y0 + (y1 - y0) * k / n) * S
                self._both('ellipse', c, [x - r, y - r, x + r, y + r])

    def curve(self, pts, w, c=1, w2=None):
        """a smooth line through the points (Catmull-Rom), tapering from w to w2"""
        if w2 is None: w2 = w
        p = [pts[0]] + list(pts) + [pts[-1]]
        out = []
        for a, b, cc, d in zip(p, p[1:], p[2:], p[3:]):
            for k in range(8):
                t = k / 8
                out.append(tuple(.5 * (2 * b[j] + (cc[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * cc[j] - d[j]) * t * t
                                      + (3 * b[j] - a[j] - 3 * cc[j] + d[j]) * t ** 3) for j in (0, 1)))
        out.append(pts[-1])
        n = len(out) - 1
        for k in range(n):
            ww = w + (w2 - w) * k / n
            self.line(out[k:k + 2], ww, c)

    def px(self, x, y, c=1):
        self.rect(x, y, x + 1, y + 1, c)

    def done(self, outline=1):
        """-> (ink, mask) as 2D lists of 0/1"""
        def down(im, t=128):
            im = im.resize((self.w, self.h), Image.BOX)
            return [[1 if im.getpixel((x, y)) >= t else 0 for x in range(self.w)] for y in range(self.h)]
        ink, m = down(self.i), down(self.m)
        if outline:
            o = [r[:] for r in m]
            for y in range(self.h):
                for x in range(self.w):
                    if not m[y][x]:
                        o[y][x] = int(any(0 <= x + a < self.w and 0 <= y + b < self.h and m[y + b][x + a]
                                          for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            m = o
        ink = [[a & b for a, b in zip(r, q)] for r, q in zip(ink, m)]
        # tab[r + 7] = the ink of a cell whose top line is the sprite's line r (-7 .. h - 1)
        small = self.c.resize((self.w, self.h), Image.NEAREST)
        rows = []
        for y in range(self.h):
            n = {}
            for x in range(self.w):
                if ink[y][x]:
                    c = small.getpixel((x, y)); n[c] = n.get(c, 0) + 1
            rows.append(n)
        tab, last = [], self.pen
        for r in range(-7, self.h):
            n = {}
            for y in range(max(0, r), min(self.h, r + 8)):
                for c, k in rows[y].items(): n[c] = n.get(c, 0) + k
            n.pop(0, None)
            if n: last = max(n, key=n.get)
            tab.append(last)
        return dict(ink=ink, mask=m, tab=tab, ox=self.ox, w=self.w, h=self.h)


def preview(frames, path, scale=4, cols=10, paper=BLACK):
    """frames: {name: done()'s result}"""
    cw = max(f['w'] for f in frames.values()) + 4
    ch = max(f['h'] for f in frames.values()) + 4
    n = len(frames); rows = (n + cols - 1) // cols
    im = Image.new('RGB', (cw * cols, ch * rows), (40, 40, 60))
    for k, (name, f) in enumerate(frames.items()):
        ox, oy = (k % cols) * cw + 2, (k // cols) * ch + 2
        for y in range(f['h']):
            for x in range(f['w']):
                c = f['tab'][y // 8 * 8 + 7] if f['ink'][y][x] else paper
                im.putpixel((ox + x, oy + y), PAL[c])
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)
