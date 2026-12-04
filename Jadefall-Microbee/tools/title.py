"""title.py - the title picture: dawn over the temple, the falls, the carved logo."""
from types import SimpleNamespace
from painter import *
import terrain

GLYPH = {        # strokes on a 10 x 14 grid, drawn as carved slabs
 'J': [(5.4, 0, 9.6, 2.6), (6.4, 0, 9, 11), (1, 11, 8.2, 14), (0.4, 8, 3, 12.6)],
 'D': [(0.6, 0, 3.4, 14), (0, 0, 7.4, 2.8), (0, 11.2, 7.4, 14), (6.8, 1.6, 9.6, 12.4)],
 'E': [(0.6, 0, 3.4, 14), (0, 0, 9.2, 2.8), (2, 5.8, 7.6, 8.4), (0, 11.2, 9.4, 14)],
 'F': [(0.6, 0, 3.4, 14), (0, 0, 9.2, 2.8), (2, 5.8, 7.8, 8.4), (0, 12.4, 4.4, 14)],
 'L': [(0.6, 0, 3.4, 14), (0, 0, 4.2, 1.6), (0, 11.2, 9.2, 14), (7, 9.4, 9.2, 14)],
}


def letter(d, ch, x, y, sx, sy, fill=1):
    if ch == 'A':
        d.polygon([(x + a * sx, y + b * sy) for a, b in ((3.6, 0), (6.4, 0), (10, 14), (7, 14), (6.1, 10), (3.9, 10), (3, 14), (0, 14))], fill=fill)
        d.polygon([(x + a * sx, y + b * sy) for a, b in ((5, 3.6), (5.8, 7.6), (4.2, 7.6))], fill=0)
        return
    for a, b, c, e in GLYPH[ch]: d.rectangle([x + a * sx, y + b * sy, x + c * sx - 1, y + e * sy - 1], fill=fill)


def paint_title():
    r = SimpleNamespace(id=63, map=['.' * 32] * 14, sky=0, bdoff=0)
    R = Room(r, 'jungle'); rnd = random.Random(8)
    sky(R, 16, steps=[(BLACK, None, 0)] * 8 + [(BLACK, BLUE, .4), (BLACK, BLUE, .75), (BLUE, MAGENTA, .3), (BLUE, MAGENTA, .65), (MAGENTA, None, 0), (MAGENTA, SALMON, .3), (MAGENTA, SALMON, .55), (RED, YELLOW, .35)])
    for k in range(26):                                 # the last stars
        x, y = rnd.randrange(4, 316), rnd.randrange(2, 62); R.put((XX == x) & (YY == y), WHITE, 40)
    R.put((XX - 160) ** 2 + (YY - 104) ** 2 < 42 ** 2, YELLOW, 4)       # the sun behind the temple
    ridge(R, 124, 26, 4, 1.5, MAGENTA, SALMON)
    prof = ridge(R, 136, 12, 60, 0, BLACK, None)
    im, d = R.shape()
    for x in range(-6, 330, 8): clump(d, x, prof[max(0, min(319, x))] + 8, 9, rnd, 14, 7)
    R.put(np.array(im, bool) & (YY >= prof[None, :] + 1), GREEN, 1.4)
    # the temple: six steps, a stair, a shrine with the Jade Sun
    for k in range(7):
        w = 16 + k * 16; y = 80 + k * 8
        for cx, cy in terrain.box(160 - w, y, 160 + w, y + 8): R.wipe(cx, cy)
        u = XX - 160; v = YY - y
        m = (np.abs(u + .5) < w) & (v >= 0) & (v < 8)
        R.put(m & (v > 0) & ((v < 3) | (BAY < np.where(u < 0, .8, .42))) & ~((XX + k * 8) % 16 == 0), BROWN if k else YELLOW, 4)
        R.ink[m & (np.abs(u + .5) < 8)] = NONE
        if k: R.put(m & (np.abs(u + .5) < 8) & (v % 4 < 2), YELLOW, 6)
    for cx, cy in terrain.box(144, 64, 176, 80): R.wipe(cx, cy)
    m = (XX >= 144) & (XX < 176) & (YY >= 64) & (YY < 80); R.put(m & (YY > 65) & ((YY < 69) | (np.abs(XX - 159.5) > 8)) & ((XX % 8 > 0)), YELLOW, 4)
    im, d = R.shape(); d.ellipse([154, 70, 165, 79], fill=1); R.stamp(im, LIME, 30)
    # falls on both sides, from cliffs, into the water
    for x0, x1 in ((32, 56), (264, 288)):
        for cx, cy in terrain.box(x0 - 24, 104, x1 + 24, 208):
            R.wipe(cx, cy)
        a, b, l, ids = terrain.ROCK['jungle']; a, b, l = (np.tile(q, (4, 5))[:H, :W] for q in (a, b, l))
        m = (XX >= x0 - 22 + (YY % 13 < 5) * 2) & (XX < x1 + 22 - (YY % 11 < 5) * 2) & (YY >= 106) & (YY < 208)
        R.put(m & (b - a > 1.5) & (BAY < .6 + l / 22), BROWN, 2)
        R.put(m & (YY < 112) & (YY > 105), LIME, 3)
        for cx, cy in terrain.box(x0, 104, x1, 208): R.wipe(cx, cy, BLUE); R.put_anim(cx, cy, 'fall', CYAN)
    for cx, cy in terrain.box(0, 208, 320, 224): R.wipe(cx, cy, BLUE); R.put_anim(cx, cy, 'surf' if cy == 26 else 'water', CYAN if cy == 26 else SKY)
    # palms and ferns in front
    im, d = R.shape()
    for x in range(64, 260, 14): clump(d, x, 198 + 5 * math.sin(x), 13, rnd, 22, 9)
    R.put(np.array(im, bool) & (YY > 170) & (YY < 208), GREEN, 2)
    im, d = R.shape()
    for x in (4, 314):
        for q in range(5): frond(d, x, 104, -90 + (q - 2) * 34, 30, (q - 2) * .9, 1, 5)
    R.put(np.array(im, bool) & (YY < 112), LIME, 3)
    # the logo
    sx, sy = 3.3, 3.0; gap = 4; w = 8 * 10 * sx + 7 * gap; x = (W - w) / 2; y = 10
    im, d = R.shape(); sh, ds = R.shape(); edge = []
    for ch in 'JADEFALL':
        letter(d, ch, x, y, sx, sy); x += 10 * sx + gap
    f = np.array(im, bool)
    g = np.zeros_like(f)
    for dy in range(-2, 5):
        for dx in range(-2, 4): g |= np.roll(f, (dy, dx), (0, 1))
    cut = np.zeros_like(f)
    for s in range(1, 4): cut |= np.roll(f, (s, s), (0, 1))
    for cy in range(0, 8):
        for cx in range(40):
            sl = np.s_[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
            if g[sl].any(): R.wipe(cx, cy)
    top = f & ~np.roll(f, (1, 0), (0, 1)) | f & ~np.roll(f, (0, 1), (0, 1))
    crack = ((XX * 7 + YY * 13) % 41 == 0) | ((XX * 5 - YY * 9) % 53 == 0)
    R.put(f & ~crack, LIME, 5)
    for a, b, c in ((8, 24, YELLOW), (24, 40, LIME), (40, 56, GREEN)): R.ink[f & ~crack & (YY >= a) & (YY < b)] = c
    R.put(cut & ~f & ((XX + YY) % 2 == 0), GREEN, .5)
    im, d = R.shape()
    return R


if __name__ == '__main__':
    R = paint_title(); im = R.image(terrain.anim_frames()[2])
    print(len({bytes(R.bits[a, b]) for a in range(28) for b in range(40) if (a, b) not in R.anim}))
    im.resize((960, 672), Image.NEAREST).save('../build/preview/title.png')
