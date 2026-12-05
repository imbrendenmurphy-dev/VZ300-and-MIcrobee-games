"""scenes.py - the title, the story pictures and the Hall of Masters' heading: 320 x 216, each with its own characters.
The story pictures use the top 19 rows; the words go under them."""
from stages import *
import fighters as F

PH = 152


def big(style, name, k):
    """a fighter's picture k times as large"""
    keep = F.S, F.CW, F.CH, F.BASE, F.OX
    F.S, F.CW, F.CH, F.BASE, F.OX = F.S * k, int(F.CW * k), int(F.CH * k), F.BASE * k, int(F.OX * k)
    try: return F.draw(style, **dict(F.POSES[F.pidx(name)][1]))
    finally: F.S, F.CW, F.CH, F.BASE, F.OX = keep


def put(cv, style, name, x, base, k=1., flip=False, col=None):
    """the fighter's hip about x, its soles on line base"""
    fr = big(style, name, k); ys, xs = np.nonzero(fr); fr = fr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if flip: fr = fr[:, ::-1]
    h, w = fr.shape; hx = int((F.OX + 20) * k) - xs.min(); hx = w - hx if flip else hx
    cv.fig(fr, x - hx, base - h + 1, col)


def stars(cv, n, h, seed):
    r = random.Random(seed)
    for _ in range(n): cv.px(r.randrange(cv.w), r.randrange(h), WHITE)
    for _ in range(n // 9): x, y = r.randrange(4, cv.w - 4), r.randrange(4, h); cv.rect(x - 1, y, x + 1, y, WHITE); cv.rect(x, y - 1, x, y + 1, WHITE)


def canvas(p): c = Cv(320, 216, BLACK); c.prect(0, 0, 319, PH - 1, p); return c


def scene_open():
    """Three Pines dojo burns"""
    c = canvas(BLACK); stars(c, 60, 60, 80); q = random.Random(81)
    c.prect(0, 112, 319, PH - 1, GREEN); c.line([(0, 112), (319, 112)], LIME)
    for x in range(0, 320, 9): y = q.randrange(116, PH - 4); c.line([(x, y), (x + 2, y - 3), (x + 4, y)], LIME)
    for x, h in ((12, 60), (150, 74), (178, 56)):
        c.line([(x, 112), (x + 2, 112 - h)], TEAL, 3)
        for k in range(4): w = 16 - k * 3; y = 112 - h + 34 - k * 11; c.poly([(x - w, y), (x + w + 3, y), (x + 1, y - 15)], TEAL)
    c.rect(36, 70, 139, 111, SALMON)
    for x in range(40, 132, 16): c.rect(x + 2, 76, x + 11, 108, 0); c.poly([(x + 3, 108), (x + 5, 88 + q.randrange(12)), (x + 7, 98), (x + 9, 84 + q.randrange(14)), (x + 11, 108)], YELLOW)
    eave(c, 26, 148, 46, 24, SALMON)
    for i in range(17):
        x = 24 + i * 7; h = q.randint(22, 46); c.poly([(x - 5, 54), (x + q.randint(-4, 4), 54 - h), (x + 6, 54)], YELLOW)
        c.poly([(x - 2, 54), (x + q.randint(-2, 2), 58 - h * .55), (x + 3, 54)], 0)
    for _ in range(26): x, y = q.randrange(20, 170), q.randrange(2, 40); c.rect(x, y, x + 1, y, SALMON)
    put(c, F.STYLES['guard'], 'RUN2', 222, 140); put(c, OLDM, 'HIT', 250, 140); put(c, F.STYLES['guard'], 'RUN4', 286, 140)
    put(c, F.HERO, 'BOW', 44, 148)
    return c
OLDM = F.OLD


def scene_fort():
    """the fortress beyond the Tiger Gate"""
    c = canvas(BLUE); stars(c, 60, 70, 82); c.ell(286, 26, 18, 18, YELLOW); c.ell(293, 21, 16, 16, 0)
    peak(c, 60, 66, 90, TEAL, base=PH, cap=None, seed=3)
    c.poly([(96, PH), (148, 56), (172, 50), (214, 50), (236, 58), (312, PH)], GREEN); r = random.Random(4)
    for k in range(16): x, y = r.randrange(150, 250), r.randrange(64, 146); c.line([(x, y), (x + 6, y + 8), (x + 4, y + 15)], 0)
    c.rect(150, 30, 235, 50, GREY)
    for x in range(150, 236, 8): c.rect(x, 26, x + 3, 30, GREY)
    for k, y in enumerate((35, 42)): c.rect(150, y, 235, y, 0)
    for x in range(154, 234, 12): c.rect(x, 30, x, 35, 0); c.rect(x + 6, 35, x + 6, 42, 0)
    pagoda(c, 193, 29, 3, 34, 5, SALMON, SALMON)
    for x in (156, 230): c.rect(x - 7, 18, x + 7, 30, GREY); c.poly([(x - 12, 18), (x + 12, 18), (x + 6, 12), (x - 6, 12)], SALMON)
    road = [(150, PH), (206, 132), (160, 112), (212, 92), (176, 74), (192, 52)]
    c.line(road, 0, 9); c.line(road, YELLOW, 5)
    for k, (x, y) in enumerate(((168, 118), (180, 113), (192, 107), (204, 101))):
        col = WHITE if k == 2 else SALMON; c.ell(x, y - 13, 2, 2, col); c.rect(x - 2, y - 10, x + 2, y - 4, col); c.line([(x - 1, y - 4), (x - 3, y)], col, 2); c.line([(x + 1, y - 4), (x + 3, y)], col, 2)
    # the gate
    c.prect(24, 88, 111, PH - 1, BLACK)
    for x in (16, 104): c.rect(x, 80, x + 15, PH - 1, SALMON); c.rect(x + 4, 84, x + 4, PH - 1, 0); c.rect(x + 11, 84, x + 11, PH - 1, 0)
    c.rect(0, 48, 135, 87, 0); eave(c, 4, 131, 46, 24, SALMON); c.rect(16, 72, 119, 87, YELLOW)
    for x in range(20, 116, 12): c.rect(x, 74, x + 1, 85, 0)
    c.rect(67, 88, 68, PH - 1, YELLOW); tiger(c, 68, 118, 24, YELLOW)
    return c


def scene_ashes():
    """Ren in the ashes, at dawn"""
    c = canvas(RED); sun(c, 246, 92, 48, YELLOW); cloud(c, 40, 16, 70, SALMON); cloud(c, 170, 10, 60, SALMON); cloud(c, 120, 34, 50, SALMON)
    peak(c, 40, 70, 70, MAGENTA, base=PH, cap=None, seed=5); c.prect(0, 112, 319, PH - 1, BLACK); c.line([(0, 112), (319, 112)], SALMON)
    q = random.Random(83)
    for x, h, l in ((100, 62, 4), (136, 44, -8), (176, 74, 2), (214, 30, 6), (250, 54, -5)):
        c.line([(x, 116), (x + l, 116 - h)], GREY, 6); c.line([(x - 1, 112), (x + l - 1, 120 - h)], 0)
    c.line([(96, 58), (182, 44)], GREY, 5); c.line([(168, 50), (256, 66)], GREY, 4)
    c.poly([(84, 124), (104, 108), (140, 116), (172, 104), (214, 114), (260, 106), (290, 124)], GREY)
    for _ in range(40): x, y = q.randrange(94, 280), q.randrange(110, 124); c.line([(x - 3, y), (x + 3, y + 1)], 0)
    for _ in range(40): x, y = q.randrange(90, 290), q.randrange(120, 146); c.rect(x, y, x + 1, y, SALMON)
    for k, sx in enumerate((120, 178, 236)):
        for y in range(2, 46, 3): x = sx + 6 * math.sin(y / 7 + k) + (46 - y) * .4; c.rect(x, y, x + 2, y, GREY)
    put(c, F.HERO, 'BOW', 40, 146, 1.2)
    return c


def scene_road():
    """the mountain road"""
    c = canvas(BLUE); sun(c, 60, 34, 26, SALMON); cloud(c, 94, 10, 66); cloud(c, 230, 16, 70)
    for k, (x, t, w) in enumerate([(180, 34, 110), (286, 54, 70), (96, 62, 70)]): peak(c, x, t, w, TEAL, base=PH, seed=k + 90, cap=WHITE if t < 60 else None)
    pagoda(c, 180, 36, 2, 22, 5, SALMON, SALMON)
    ridge(c, 108, 6, GREEN, seed=9, base=PH); r = random.Random(7)
    road = [(0, 146), (90, 136), (170, 124), (110, 112), (190, 98), (160, 84), (182, 66)]
    c.line(road, 0, 14); c.line(road[:4], YELLOW, 9); c.line(road[3:], YELLOW, 5)
    for k in range(26): x, y = r.randrange(0, 320), r.randrange(112, 148); c.line([(x, y), (x + 3, y - 4), (x + 5, y)], 0) if c.get(x, y) == GREEN else None
    trunk(c, [(292, PH), (284, 120), (298, 96), (288, 80)], YELLOW, 6); leaves(c, 250, 64, 318, 86, GREEN, 91, 34, (9, 15)); leaves(c, 264, 98, 316, 106, GREEN, 92, 10, (7, 12))
    put(c, F.HERO, 'RUN2', 48, 146, 1.2)
    return c


def scene_kuro():
    """Kurokage in his hall"""
    c = canvas(BLACK); c.ell(112, 76, 88, 80, YELLOW); c.ell(112, 76, 84, 76, 0); c.ell(112, 76, 78, 70, RED); c.ell(112, 78, 66, 60, 0)
    for x in (0, 296): c.rect(x, 0, x + 23, PH - 1, SALMON); [c.rect(x + d, 0, x + d, PH - 1, 0) for d in (3, 8, 15, 20)]
    c.rect(216, 8, 279, 135, SALMON); c.rect(220, 12, 275, 131, 0); c.rect(212, 4, 283, 8, YELLOW); c.rect(212, 134, 283, 138, YELLOW); tiger(c, 248, 66, 23, SALMON)
    c.line([(234, 104), (262, 104)], SALMON, 3); c.line([(248, 98), (248, 124)], SALMON, 3); c.line([(236, 122), (260, 122)], SALMON, 3)
    # the warlord: helmet, mask, shoulders
    c.poly([(8, PH), (24, 118), (64, 102), (160, 102), (200, 118), (216, PH)], PINK); c.line([(8, PH), (24, 118), (64, 102), (160, 102), (200, 118), (216, PH)], 0, 2)
    for y in (118, 130, 142): c.line([(20, y + 4), (64, y), (160, y), (204, y + 4)], 0, 2)
    for y in (124, 136, 148): c.line([(24, y + 3), (64, y), (160, y), (200, y + 3)], YELLOW)
    c.poly([(48, 100), (54, 66), (70, 40), (92, 28), (132, 28), (154, 40), (170, 66), (176, 100), (150, 92), (74, 92)], 0)
    c.poly([(52, 98), (58, 66), (73, 42), (94, 31), (130, 31), (151, 42), (166, 66), (172, 98), (148, 86), (76, 86)], PINK)
    for t in (84, 98, 112, 126, 140): c.line([(112 + (t - 112) * .3, 32), (t, 62)], 0, 2)
    c.poly([(66, 62), (158, 62), (166, 72), (58, 72)], YELLOW); c.line([(58, 73), (166, 73)], 0, 2)
    for k in (-1, 1): c.poly([(112 + k * 4, 52), (112 + k * 26, 40), (112 + k * 46, 18), (112 + k * 50, 0), (112 + k * 54, 22), (112 + k * 32, 50), (112 + k * 8, 62)], YELLOW); c.line([(112 + k * 4, 60), (112 + k * 34, 48), (112 + k * 55, 20)], 0, 2)
    c.ell(112, 52, 8, 8, YELLOW); c.ell(112, 52, 4, 4, 0)
    c.poly([(78, 74), (146, 74), (144, 98), (128, 114), (96, 114), (80, 98)], WHITE)
    for k in (-1, 1):
        c.poly([(112 + k * 6, 84), (112 + k * 28, 76), (112 + k * 28, 80), (112 + k * 20, 88)], 0); c.rect(112 + k * 15 - 1, 81, 112 + k * 15 + 1, 83, SALMON)
        c.line([(112 + k * 8, 94), (112 + k * 26, 100)], 0, 2)
    c.poly([(112, 84), (107, 96), (117, 96)], 0); c.poly([(94, 100), (130, 100), (126, 109), (98, 109)], 0)
    for x in range(98, 128, 6): c.rect(x, 101, x + 3, 104, WHITE)
    return c


def scene_cage():
    """Master Hoshi above the summit"""
    c = canvas(RED); sun(c, 160, 116, 66, YELLOW); c.prect(0, 136, 319, PH - 1, BLACK); cloud(c, 120, 10, 70, SALMON); cloud(c, 250, 22, 60, SALMON)
    peak(c, 20, 100, 60, MAGENTA, base=136, cap=None, hatch=False); peak(c, 300, 96, 70, MAGENTA, base=136, cap=None, hatch=False)
    c.rect(0, 136, 319, 137, SALMON)
    for x in range(0, 320, 40): c.line([(160 + (x - 160) * .8, 140), (160 + (x - 160) * 1.2, PH - 1)], SALMON)
    c.prect(40, 24, 119, 119, BLACK); put(c, F.OLD, 'BOW', 70, 108); c.rect(78, 0, 81, 18, GREY)
    c.poly([(34, 24), (125, 24), (100, 12), (60, 12)], GREY); c.rect(34, 112, 125, 119, GREY)
    for x in range(40, 121, 13): c.rect(x, 24, x + 2, 112, GREY)
    put(c, F.STYLES['kuro'], 'FIGHT1', 244, 148, 1.3, True)
    return c


def scene_end():
    """home, at sunrise"""
    c = canvas(MAGENTA); sun(c, 160, 100, 64, YELLOW); cloud(c, 20, 18, 70); cloud(c, 230, 12, 66); cloud(c, 250, 40, 50)
    peak(c, 36, 84, 64, BLUE, base=128, cap=None, hatch=False); peak(c, 290, 80, 74, BLUE, base=128, cap=None, hatch=False)
    c.prect(0, 128, 319, PH - 1, GREEN); c.line([(0, 128), (319, 128)], LIME); torii(c, 94, 130, 132, 96, SALMON, 1.8); r = random.Random(5)
    for x in range(0, 320, 7): y = r.randrange(132, 150); c.line([(x, y), (x + 2, y - 3), (x + 3, y)], LIME)
    put(c, F.HERO, 'STAND', 140, 144); put(c, F.OLD, 'STAND', 182, 144, 1, True)
    for x, y in ((60, 30), (76, 38), (92, 28), (226, 60), (240, 54)): c.line([(x - 6, y - 3), (x - 2, y - 2), (x, y), (x + 2, y - 2), (x + 6, y - 3)], WHITE)
    trunk(c, [(20, PH), (26, 110), (18, 84)], YELLOW, 6); leaves(c, -10, 60, 58, 88, PINK, 8, 34, (9, 15))
    return c


def hi_header():
    c = Cv(320, 216, BLACK); sun(c, 160, 40, 36, SALMON); torii(c, 104, 78, 112, 56, YELLOW, 1.4); tiger(c, 160, 52, 15, YELLOW)
    put(c, F.HERO, 'BOW', 40, 79); put(c, F.OLD, 'BOW', 280, 79, 1, True); c.rect(0, 80, 319, 81, YELLOW)
    return c


# ---- brush letters for the title: strokes (points, width at each end) in a 10 x 14 box
LET = {
 'T': [((0, 1.6), (10, 1), 2.6, 2.2), ((5, 1), (5.4, 13.4), 2.8, 1.8)],
 'I': [((1, 1.4), (6, 1), 2.2, 2), ((3.5, 1), (3.6, 13), 2.8, 2.6), ((.6, 13), (6.6, 12.6), 2, 2.2)],
 'G': [((9.4, 2.6), (5, .9), 2.4, 2.6), ((5, .9), (1.2, 4.6), 2.6, 2.8), ((1.2, 4.6), (1.4, 10), 2.8, 2.8), ((1.4, 10), (5, 13.1), 2.8, 2.6), ((5, 13.1), (9, 11.6), 2.4, 2.6), ((9, 13.4), (9, 7.6), 2.6, 2.4), ((9.4, 7.6), (5.4, 7.8), 2.2, 2)],
 'E': [((1.4, .8), (1.4, 13.2), 2.8, 2.8), ((1, 1.2), (9, 1), 2.4, 1.8), ((1.4, 7), (7.6, 6.8), 2.2, 1.8), ((1, 13), (9.6, 12.8), 2.4, 2)],
 'R': [((1.4, .8), (1.4, 13.4), 2.8, 2.6), ((1, 1.2), (6.6, 1.2), 2.4, 2.4), ((6.6, 1.2), (8.6, 4), 2.4, 2.6), ((8.6, 4), (6.4, 7), 2.6, 2.4), ((6.4, 7), (1.4, 7.2), 2.2, 2), ((5, 7.4), (10, 13.8), 2.4, 1.4)],
 'A': [((5.2, .4), (.6, 13.6), 2.4, 1.8), ((5, .4), (9.8, 13.6), 2.8, 2.2), ((2.4, 9), (8, 8.8), 2, 2)]}


def logo(c, text, x0, y0, sx, sy, col, grow=0, adv=12):
    x = x0
    for ch in text:
        for (ax, ay), (bx, by), wa, wb in LET.get(ch, ()):
            n = 60
            for i in range(n + 1):
                t = i / n; r = (wa + (wb - wa) * t) / 2; c.ell(x + (ax + (bx - ax) * t) * sx, y0 + (ay + (by - ay) * t) * sy, r * sx + grow, r * sy * .95 + grow, col)
        x += {'I': 8.4, ' ': 6}.get(ch, adv) * sx


def title():
    c = Cv(320, 216, RED); sun(c, 160, 106, 62, YELLOW)
    cloud(c, 8, 74, 60, SALMON); cloud(c, 250, 82, 60, SALMON)
    c.prect(0, 168, 319, 215, BLACK)
    for x, t, w in ((40, 122, 70), (286, 116, 80)): peak(c, x, t, w, MAGENTA, base=168, cap=None, hatch=False)
    # the fortress on its hill, black against the sun
    c.poly([(84, 168), (124, 146), (150, 140), (172, 140), (200, 147), (238, 168)], 0)
    y = 141
    for w in (40, 32, 25, 18):
        c.rect(160 - w / 2 + 3, y - 11, 160 + w / 2 - 3, y, 0); c.poly([(160 - w / 2 - 9, y - 11), (160 - w / 2 - 5, y - 8), (160 + w / 2 + 5, y - 8), (160 + w / 2 + 9, y - 11), (160 + w / 3, y - 15), (160 - w / 3, y - 15)], 0); y -= 15
    c.rect(159, y - 10, 160, y, 0)
    ridge(c, 160, 4, GREEN, seed=3, base=168); c.rect(0, 167, 319, 168, YELLOW)
    trunk(c, [(22, 168), (30, 138), (20, 112), (36, 90)], YELLOW, 7); c.line([(24, 118), (56, 104)], YELLOW, 3); leaves(c, -8, 70, 66, 104, PINK, 9, 52, (9, 15), 1.2)
    put(c, F.HERO, 'FIGHT1', 106, 165); put(c, F.STYLES['kuro'], 'FIGHT1', 236, 165, 1, True)
    c.prect(0, 0, 319, 63, RED)

    logo(c, 'TIGER GATE', 13, 9, 2.72, 3.3, YELLOW);
    return c


PICTURES = [('title', title), ('open', scene_open), ('fort', scene_fort), ('ashes', scene_ashes), ('road', scene_road), ('kuro', scene_kuro),
            ('cage', scene_cage), ('end', scene_end), ('hi', hi_header)]


def picture(f):
    c = f()
    if f not in (title, hi_header): c.prect(0, PH, 319, 215, BLACK)
    return encode(c)


def show(enc):
    b, p, i, _ = enc; R, C = p.shape; m = np.unpackbits(b, axis=2).reshape(R, C, 8, 8); v = np.where(m > 0, i[:, :, None, None], p[:, :, None, None])
    return Image.fromarray(np.array(PAL, np.uint8)[v.transpose(0, 2, 1, 3).reshape(R * 8, C * 8)])


if __name__ == '__main__':
    im = Image.new('RGB', (3 * 648, 3 * 440))
    for k, (n, f) in enumerate(PICTURES): im.paste(show(picture(f)).resize((640, 432), 0), (k % 3 * 648, k // 3 * 440))
    im.save('build/scenes.png')
