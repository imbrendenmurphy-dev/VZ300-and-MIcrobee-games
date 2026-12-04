"""terrain.py - the things on a room's map: ground, ledges, ladders, pillars, spikes, water.
Used by painter.py."""
from painter import *

ROCK = {'jungle': worley(64, 16, 3, 1, 1.35), 'cave': worley(64, 16, 8, 1, 1.1), 'mine': worley(64, 25, 21, 1, 1)}


def jag(n):
    return (((n * 2654435761) & 0xFFFFFFFF) >> 7) & 3


def ground(R):
    st = R.style
    base = dict(jungle=BROWN, cave=GREY, temple=BROWN, mine=BROWN)[st]
    for cy in range(28):
        for cx in range(40):
            if not R.solid(cx, cy): continue
            dp = min([max(abs(dx), abs(dy)) for dy in range(-3, 4) for dx in range(-3, 4)
                      if 0 <= cy + dy < 28 and 0 <= cx + dx < 40 and not R.solid(cx + dx, cy + dy)] or [9])
            R.wipe(cx, cy); R.mode[cy, cx] = KEEP
            sl = np.s_[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
            y, x, by = YY[sl], XX[sl], BAY[sl]
            up, dn = R.cell(cx, cy - 1) not in '#~^%W' and cy > 0, not R.solid(cx, cy + 1) and cy < 27
            lf, rt = cx > 0 and not R.solid(cx - 1, cy), cx < 39 and not R.solid(cx + 1, cy)
            c = base
            jx = np.array([jag(int(v) * 3 + 1) for v in x[0]])[None, :]
            jy = np.array([jag(int(v) * 5 + 2) // 2 for v in y[:, 0]])[:, None]
            if st == 'temple':                      # ashlar, some blocks carved
                row = y // 16; xo = (x + (row % 2) * 16) % 32; yo = y % 16
                m = (xo > 0) & (yo > 0)
                lvl = .78 if dp < 3 else .42
                m &= np.where((xo > 28) | (yo > 13), by < .45 * lvl, np.where((xo < 3) | (yo < 3), (by < .7) | (dp < 3), by < lvl))
                k = (((int(x[0, 0]) + (int(y[0, 0]) // 16 % 2) * 16) // 32) * 5 + (int(y[0, 0]) // 16) * 3 + R.r.id) % 7
                if k == 1 and dp < 5:
                    u, v = xo - 8, yo - 3
                    m &= ~(((u >= 0) & (u < 16) & (v >= 0) & (v < 10)) & (((v == 0) | (v == 9) | (u == 0) | (u == 15)) | ((v == 4) & (u > 3) & (u < 12)) | ((u == 4) & (v > 3) & (v < 7))))
                if up: c = YELLOW; m = m | (y % 8 == 1) | (y % 8 == 2)
                m = m & ~(up & (y % 8 == 0)) & ~(dn & (y % 8 == 7))
            else:
                a, b, l, ids = ROCK[st]
                a, b, l = a[y % 64, x % 64], b[y % 64, x % 64], l[y % 64, x % 64]
                m = (b - a > 1.5) & (by < .62 + l / 22 - (.42 if dp >= 3 else 0))
                if st == 'cave' and dp >= 3: c = DARK
                if st == 'mine' and dp >= 3: c = RED
                if up and st == 'jungle':           # turf
                    c = LIME; t = y % 8
                    m = (t >= np.maximum(0, jx - 1)) & (t <= 3 + jx) | ((by < .2) & (t > 4))
                elif up: m = (m | (y % 8 == 1) | ((y % 8 == 2) & (by < .6))) & (y % 8 > 0)
                if dn: m = m & (y % 8 < 7 - jx * .8)
                if lf and not up: m = m & (x % 8 >= jy + 1)
                if rt and not up: m = m & (x % 8 <= 6 - jy)
            R.ink[sl] = np.where(m, c, NONE); R.pri[sl] = 2
    dressing(R)


def dressing(R):
    """things hanging from ceilings, tufts on the ground"""
    st = R.style; rnd = random.Random(R.r.id + 900)
    for cy in range(1, 27):
        for cx in range(40):
            if R.cell(cx, cy) != '.': continue
            x, y = cx * 8, cy * 8
            if R.solid(cx, cy - 1):
                q = rnd.random(); im, d = R.shape()
                if st == 'cave' and q < .45:
                    ln = rnd.randrange(5, 8) if q < .25 or cy > 25 or R.cell(cx, cy + 1) != '.' else rnd.randrange(9, 16)
                    d.polygon([(x + 1, y), (x + 6, y), (x + 4, y + ln)], fill=1); d.line([x + 4, y, x + 4, y + ln - 4], 0); R.stamp(im, GREY, 2)
                elif st == 'jungle' and q < .35:
                    for k in range(3): d.line([x + 1 + k * 2, y, x + 1 + k * 2 + rnd.randrange(-1, 2), y + rnd.randrange(3, 8)], 1)
                    R.stamp(im, GREEN, 2)
                elif st == 'temple' and q < .12:
                    d.line([x + 3, y, x + 3, y + 7], 1); d.line([x + 3, y + 3, x + 6, y + 6], 1); d.line([x + 3, y + 5, x + 1, y + 7], 1); R.stamp(im, GREEN, 2)
            if R.solid(cx, cy + 1):
                q = rnd.random(); im, d = R.shape(); y += 8
                if st == 'jungle' and q < .55:
                    for k in range(4): xx = x + k * 2; d.line([xx, y, xx + rnd.randrange(-2, 3), y - rnd.randrange(2, 7)], 1)
                    R.stamp(im, LIME, 1.5)
                elif st == 'cave' and q < .22:
                    ln = rnd.randrange(4, 8); d.polygon([(x + 1, y), (x + 6, y), (x + 3, y - ln)], fill=1); d.line([x + 4, y, x + 4, y - ln + 3], 0); R.stamp(im, GREY, 2)
                elif st == 'mine' and q < .16:
                    d.ellipse([x, y - 5, x + 5, y + 3], fill=1); d.line([x + 3, y - 2, x + 6, y], 0); d.ellipse([x + 4, y - 3, x + 7, y + 2], fill=1); R.stamp(im, GREY, 2)
                elif st == 'temple' and q < .1:
                    d.line([x + 2, y, x + 1, y - 5], 1); d.line([x + 3, y, x + 5, y - 6], 1); d.line([x + 4, y, x + 7, y - 3], 1); R.stamp(im, GREEN, 2)


def runs(R, chars):
    """(cx0, cx1, map row) runs of screen cells whose map character is in chars"""
    for my in range(14):
        cx = 0
        while cx < 40:
            a = cx
            while cx < 40 and R.cell(cx, my * 2) in chars: cx += 1
            if cx > a: yield a, cx, my
            else: cx += 1


def box(x0, y0, x1, y1):
    for cy in range(max(0, y0 // 8), min(28, (y1 + 7) // 8)):
        for cx in range(max(0, x0 // 8), min(40, (x1 + 7) // 8)): yield cx, cy


def trunk_tex(R, x0, x1, y0, y1, c, seed):
    """bark between two columns, lit from the left"""
    r = random.Random(seed); ph = [r.random() * 6 for _ in range(4)]
    m = (XX >= x0) & (XX < x1 - 1) & (YY >= y0) & (YY < y1)
    w = x1 - x0; u = (XX - x0 + .5) / w
    f = np.sin(u * w * 1.15 + 1.6 * np.sin(YY * .05 + ph[0]) + .8 * np.sin(YY * .17 + ph[1]))
    R.put(m & (f > .12 - (1.05 - u * .95) * .8 + u * .3) & ~((BAY > .9) & (u > .4)), c, 1.5)


def pillar(R, a, b, t, u):
    """a carved column"""
    for cx, cy in box(a, t, b, u): R.wipe(cx, cy)
    w = b - a; x, y = XX - a, YY - t; h = u - t
    m = (x >= 0) & (x < w) & (y >= 0) & (y < h)
    fl = (x % 8 > 1) if w > 8 else (x > 0) & (x < 7) & (x != 4)
    R.put(m & fl & (BAY < .95 - x / w * .75) & ~(y % 24 == 23), YELLOW if R.r.id == 36 else BROWN, 2)
    for yy in (0, h - 8):
        band = m & (y >= yy) & (y < yy + 8)
        R.ink[band] = NONE; R.put(band & (y % 8 > 0) & (y % 8 < 7) & ~((y % 8 == 3) & (x % 8 > 1) & (x % 8 < 7)), YELLOW, 3)
    if w >= 16 and h > 70:          # a jade face half way up
        cy = t + h // 2 // 8 * 8 - 8; cx = a + w // 2
        R.ink[(YY >= cy) & (YY < cy + 16) & (XX >= a) & (XX < b)] = NONE
        im, d = R.shape(); d.ellipse([cx - 7, cy, cx + 6, cy + 15], fill=1); d.rectangle([cx - 4, cy + 5, cx - 3, cy + 7], fill=0); d.rectangle([cx + 2, cy + 5, cx + 3, cy + 7], fill=0)
        d.line([cx - 3, cy + 11, cx + 2, cy + 11], 0); R.stamp(im, LIME, 9)


def trunk(R, x0, y0, x1, y1, rnd):
    st = R.style
    a, b, t, u = x0 * 10, x1 * 10, y0 * 16, y1 * 16
    a = round(a / 8) * 8; b = max(a + 8, round(b / 8) * 8) if x1 - x0 > 1 else a + 8
    if st == 'jungle':
        if b - a < 16: b = a + 16
        for cx, cy in box(a, t, b, u):
            if not R.solid(cx, cy): R.wipe(cx, cy)
        trunk_tex(R, a, min(W, b), t, u, BROWN, x0 * 9 + R.r.id)
        if t > 0:                                   # a palm's crown
            im, d = R.shape(); x = (a + b) / 2
            for q in range(7): frond(d, x, t + 4, -80 + (q - 3) * 34, 34, (q - 3) * .8, 1, 8)
            R.stamp(im, GREEN, 1.5)
            im, d = R.shape()
            for q in range(7): frond(d, x, t + 3, -90 + (q - 3) * 32, 42 - abs(q - 3) * 2, (q - 3) * .55, 1, 9)
            R.stamp(im, LIME, 3)
    elif st == 'mine' and b - a < 16:               # a pit prop, a cap piece and (often) a lantern
        for cx, cy in box(a, t, b, u): R.wipe(cx, cy)
        R.put((XX >= a + 1) & (XX < b - 1) & (YY >= t) & (YY < u) & (((XX - a) % 8 < 4) | (BAY < .4)) & ~(((YY + XX * 3) % 23) == 0), BROWN, 2)
        p, q = max(0, a - 16), min(W, b + 16)
        for cx, cy in box(p, t, q, t + 8): R.wipe(cx, cy)
        v = YY - t; R.put((XX >= p) & (XX < q) & (v > 0) & (v < 7) & ((v < 3) | (BAY < .5)), BROWN, 2)
        im, d = R.shape()
        for s in (-1, 1): d.line([(a + 4 + s * 4, t + 24), (a + 4 + s * 15, t + 8)], 1, width=3)
        R.stamp(im, BROWN, 3)
        if rnd.random() < .8:
            x, y = a + 4, t + 48
            R.wipe(a // 8, y // 8); im, d = R.shape()
            d.rectangle([x - 3, y + 1, x + 2, y + 7], fill=1); d.line([(x - 3, y), (x, y - 1), (x + 2, y)], 1); d.rectangle([x - 1, y + 3, x, y + 5], fill=0)
            R.stamp(im, YELLOW, 9)
            halo = np.hypot(XX - x, YY - y - 4); R.put((halo > 8) & (halo < 22) & (BAY < .1) & (R.ink == NONE), YELLOW, .4)
    else: pillar(R, a, b, t, u)


def ledge(R, a, b, my, rnd):
    st = R.style; y = my * 16; x0, x1 = a * 8, b * 8
    for cx in range(a, b): R.wipe(cx, my * 2); R.mode[my * 2, cx] = KEEP
    u, v = XX - x0, YY - y
    m = (u >= 0) & (XX < x1) & (v >= 0) & (v < 8); low = (u >= 0) & (XX < x1) & (v >= 8) & (v < 16)
    if st == 'jungle':
        R.put(m & (v >= 1) & (v <= 6) & ~((v == 4) & ((u * 7 // 5) % 11 < 6)) & ~((v == 6) & (u % 7 < 4)) & ((v < 4) | (BAY < .6)), BROWN, 3)
        im, d = R.shape()
        for x in range(x0 + 2, x1, 5):
            if rnd.random() < .7: clump(d, x, y + 10, 3, rnd, 3, 6)
        for s, x in ((150, x0 + 6), (30, x1 - 6)):
            if rnd.random() < .8:
                for q in range(3): broadleaf(d, x, y + 9, s + (q - 1) * 34, 12, 3)
        R.put(np.array(im, bool) & (YY >= y + 8), GREEN, 2)
    elif st == 'cave':
        R.put(m & (v >= 1) & ((v < 3) | (BAY < .75 - v * .06)) & ~((u % 19 == 0) & (v > 1)), GREY, 3)
        t = np.abs(u - (x1 - x0) / 2) / ((x1 - x0) / 2); R.put(low & (v < 15 - 9 * t ** 2) & (BAY < .62 - (v - 8) * .05), GREY, 2)
    elif st == 'temple':
        R.put(m & (v >= 1) & (v <= 6) & ~(u % 16 == 0) & ~((v == 4) & (u % 16 > 3) & (u % 16 < 13)), YELLOW, 3)
        R.put(low & ((v == 8) | (((u % 16 < 5) | (u % 16 > 12)) & (v < 13) & (BAY < .7))), BROWN, 2)
    else:
        R.put(m & (v >= 1) & (v <= 5) & ~(u % 20 == 0) & ~((v == 3) & (u % 20 > 4) & (u % 20 < 14)), BROWN, 3)
        R.put(low & (((u - (v - 8)) % 40 < 3)), BROWN, 2)


def features(R):
    st = R.style; rnd = random.Random(R.r.id * 17); g = R.g
    for x0 in range(32):
        for y0 in range(14):
            if g[y0][x0] == 'T' and (x0 == 0 or g[y0][x0 - 1] != 'T') and (y0 == 0 or g[y0 - 1][x0] != 'T'):
                x1 = x0
                while x1 < 32 and g[y0][x1] == 'T': x1 += 1
                y1 = y0
                while y1 < 14 and g[y1][x0] in 'T=': y1 += 1
                trunk(R, x0, y0, x1, y1, rnd)
    for a, b, my in runs(R, 'o'):                   # windows onto the sky
        for cx in range(a, b):
            for cy in (my * 2, my * 2 + 1):
                R.wipe(cx, cy, TEAL)
                R.put((XX // 8 == cx) & (YY // 8 == cy) & (BAY < .35), CYAN, 1)
    for a, b, my in runs(R, '='): ledge(R, a, b, my, rnd)
    for a, b, my in runs(R, 'C'):                   # rotten boards
        y = my * 16
        for cx, cy in box(a * 8, y, b * 8, y + 16): R.wipe(cx, cy); R.mode[cy, cx] = KEEP
        u, v = XX - a * 8, YY - y; m = (u >= 0) & (XX < b * 8) & (v >= 0) & (v < 16)
        sag = (u // 10) * 5 % 3
        R.put(m & (u % 10 > 0) & (v >= 1 + sag) & (v <= 7 + sag) & ~((v == 4 + sag) & (u % 10 > 2) & (u % 10 < 8)), YELLOW, 2)
        R.put(m & ((v == 11) | (v == 12) | ((u % 20 == 4) & (v > 7 + sag) & (v < 11))), BROWN, 4)
    for x0 in range(32):                            # ladders; in the jungle, twisted vines
        for my in range(14):
            if g[my][x0] not in 'H4|': continue
            x, y = x0 * 10, my * 16
            for cx, cy in box(x, y, x + 10, y + 16):
                R.wipe(cx, cy, R.paper[cy, cx] if not R.solid(cx, cy) else BLACK); R.mode[cy, cx] = KEEP if g[my][x0] == '4' and cy == my * 2 else FLAT
            im, d = R.shape()
            if st == 'jungle':
                for yy in range(y, y + 16):
                    for ph in (0, math.pi): xx = round(x + 4.5 + 3.2 * math.sin(yy * .39 + ph)); d.rectangle([xx, yy, xx + 1, yy], fill=1)
                if (my + x0) % 2 == 0: d.polygon([(x + 8, y + 4), (x + 12, y + 6), (x + 9, y + 9)], fill=1)
                else: d.polygon([(x + 1, y + 10), (x - 3, y + 12), (x, y + 14)], fill=1)
                R.stamp(im, LIME, 5)
            else:
                d.rectangle([x, y, x + 1, y + 15], fill=1); d.rectangle([x + 8, y, x + 9, y + 15], fill=1)
                for yy in (2, 7, 12): d.rectangle([x + 1, y + yy, x + 8, y + yy + 1], fill=1)
                R.stamp(im, YELLOW, 5)
    for a, b, my in runs(R, '^'):                   # spikes
        top = my == 0 or g[my - 1][min(31, (a * 8 + 4) // 10)] != '^'
        for cx, cy in box(a * 8, my * 16, b * 8, my * 16 + 16): R.wipe(cx, cy)
        u, v = XX % 8, YY - my * 16; m = (XX >= a * 8) & (XX < b * 8) & (v >= 0) & (v < 16)
        if top: R.put(m & (np.abs(u - 3.5) * 3.6 < v - 1 - ((XX // 8) % 2) * 3) & ~((u == 4) & (v > 7)), WHITE, 2)
        else: R.put(m & (BAY < .35) & (v % 8 < 6), RED if st in ('temple', 'mine') else DARK, 2)
    for my in range(14):                            # liquids and the falls: animated characters
        for cx in range(40):
            ch = R.cell(cx, my * 2)
            if ch not in '~%W': continue
            for cy in (my * 2, my * 2 + 1):
                surface = cy == my * 2 and R.cell(cx, cy - 1) not in '~%W'
                if ch == '~':
                    R.wipe(cx, cy, BLUE); R.put_anim(cx, cy, 'surf' if surface else 'water', CYAN if surface else SKY)
                elif ch == 'W': R.wipe(cx, cy, BLUE); R.put_anim(cx, cy, 'fall', CYAN)
                else:
                    R.wipe(cx, cy)
                    if surface: R.put_anim(cx, cy, 'mud', YELLOW)
                    else: R.mode[cy, cx] = KEEP; R.put((XX // 8 == cx) & (YY // 8 == cy) & (BAY < .7 - .1 * (cy - my * 2)) & ~(((XX + YY * 3) % 17) < 3), BROWN, 2)
    for a, b, my in runs(R, 'F'):
        if my == 13 or R.g[my + 1][min(31, (a * 8 + 4) // 10)] not in '#=': continue
        im, d = R.shape(); x = (a + b) * 4
        for q in range(7): frond(d, x, my * 16 + 16, -90 + (q - 3) * 24, 22, (q - 3) * .6, 1, 4)
        R.stamp(im, LIME, 2)


def specials(R):
    if R.style == 'jungle' and not R.r.sky:         # the canopy stays whole around a vine
        for cy in range(4):
            for cx in range(40):
                if (R.ink[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] == GREEN).mean() > .45: R.mode[cy, cx] = KEEP
    if R.r.id == 25:                                # the crystal grotto
        im, d = R.shape()
        for x, y in ((30, 127), (150, 127), (262, 111)):
            for a, l, w in ((-125, 16, 3), (-95, 26, 4), (-60, 18, 3)): crystal(d, x, y, a, l, w)
        R.stamp(im, CYAN, 3); im, d = R.shape()
        for x in (70, 120, 200, 250):
            y = next(yy for yy in range(0, 200, 8) if not R.solid(x // 8, yy // 8))
            for a, l, w in ((120, 14, 3), (90, 22, 3), (65, 15, 3)): crystal(d, x, y, a, l, w)
        R.stamp(im, PINK, 3)
    if R.r.id == 34:                                # the Sun Dial
        x, y = 160, 144
        for cx, cy in box(x - 32, y - 64, x + 32, y): R.ink[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = NONE
        im, d = R.shape()
        d.polygon([(x - 26, y - 1), (x + 26, y - 1), (x + 20, y - 6), (x - 20, y - 6)], fill=1); d.rectangle([x - 8, y - 14, x + 8, y - 7], fill=1); d.rectangle([x - 4, y - 12, x + 4, y - 9], fill=0)
        R.stamp(im, YELLOW, 5)
        im, d = R.shape(); relief_sun(d, x, y - 38, 14); R.stamp(im, LIME, 5)


def anim_frames():
    """8 frames x NANIM characters x 8 bytes"""
    out = np.zeros((8, NANIM, 8), np.uint8)
    def pack(fam, f, m):
        first, w, h = FAM[fam]
        for j in range(h):
            for i in range(w): out[f, first + j * w + i] = np.packbits(m[j * 8:j * 8 + 8, i * 8:i * 8 + 8], axis=1)[:, 0]
    y, x = np.mgrid[0:8, 0:32]; y2, x2 = np.mgrid[0:16, 0:32]
    for f in range(8):
        s = 2.2 + 1.5 * np.sin((x + f * 4) * 2 * np.pi / 32) + .6 * np.sin((x - f * 4) * 4 * np.pi / 32)
        pack('surf', f, (np.abs(y - s) < .8) | ((y > s) & (((x * 3 + y * 5 + f * 4) % 16) < 2)))
        u = x2 + f * 4 + (y2 // 8) * 14
        pack('water', f, ((y2 % 8 == 3) & (u % 32 < 9)) | ((y2 % 8 == 4) & ((u + 9) % 32 < 5)))
        ph = (x2 * 7 + (x2 // 3) * 5) % 16
        pack('fall', f, (((y2 - f * 2 + ph) % 16) < 8 + (x2 * 5 % 4)) & (x2 % 5 != 0) | (((y2 - f * 2 + ph * 3) % 16) < 3))
        s = 2 + .9 * np.sin(x * 2 * np.pi / 16 + f * np.pi / 4)
        bub = ((x - 9) ** 2 + (y - 5) ** 2 < (2.2 if f in (2, 3, 4) else 0)) | ((x - 24) ** 2 + (y - 4) ** 2 < (3 if f in (5, 6) else 0))
        pack('mud', f, (y >= s) & (((x + y * 2) % 4 < 3) | (y < s + 1.4)) & ~bub)
    return out
