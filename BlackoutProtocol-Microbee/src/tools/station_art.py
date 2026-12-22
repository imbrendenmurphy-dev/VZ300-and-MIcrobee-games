"""The station map (wrist-deck): a cutaway of the Halcyon Array, drawn here as one
336 x 288 picture, plus a miniature of every room made from its real floor plan.

Cells are 8 x 12: colour byte (background << 4 | ink) + 12 bytes.  Room at gap g,
level v is the 2 x 2 cells at column 2+(g+1)*3, row 5+3v; shaft s is column 4+3s;
wing w's caption is columns 4+6w..9+6w.
"""
import math, random
from PIL import Image, ImageDraw
import font
BLACK, RED, GREEN, BROWN, BLUE, MAG, CYAN, GREY = range(8)
DGREY, BRED, BGREEN, YELLOW, BBLUE, BMAG, BCYAN, WHITE = range(8, 16)
W, H = 336, 288
DIM = [BLUE, GREEN, CYAN, BROWN, MAG, RED]                  # a wing you haven't explored
NEON = [BCYAN, BGREEN, WHITE, YELLOW, BMAG, BRED]           # its roofs and captions
NAMES = ["DOCKS", "HYDRO", "CRYO", "REACT", "STARS", "CORE"]

def room_cell(gap, level): return 2 + (gap + 1) * 3, 5 + 3 * level

def picture(rooms):
    im = Image.new('1', (W, H)); d = ImageDraw.Draw(im); col = [[DGREY] * 42 for _ in range(24)]
    def ink(r0, c0, r1, c1, k):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1): col[r][c] = k
    def text(r, c, s, k):
        g = font.glyphs()
        for i, ch in enumerate(s):
            for y, b in enumerate(g[ord(ch) - 32]):
                for x in range(8): im.putpixel(((c + i) * 8 + x, r * 12 + y), 1 if b & (128 >> x) else 0)
            col[r][c + i] = k
    rnd = random.Random(7)
    # sky: stars, and the planet's limb rising behind the station
    for _ in range(95): im.putpixel((rnd.randrange(8, 328), rnd.randrange(14, 58)), 1)
    ground = 59
    wing_x = lambda w: (32 + 48 * w, 79 + 48 * w)
    # 0 docks: a shuttle on the pad and the docking arm
    d.rectangle((14, 52, 77, 53), fill=1); d.line((20, 53, 20, 59), fill=1); d.line((72, 53, 72, 59), fill=1)
    d.polygon([(26, 50), (30, 41), (52, 38), (66, 44), (70, 49), (66, 51), (28, 51)], fill=1)
    d.polygon([(27, 41), (23, 29), (31, 31), (39, 39)], fill=1)
    d.line((56, 43, 64, 46), fill=0); d.line((56, 44, 63, 47), fill=0); d.line((30, 46, 52, 46), fill=0)
    d.line((77, 52, 77, 24), fill=1); d.line((77, 24, 62, 30), fill=1); d.line((62, 30, 62, 37), fill=1); d.line((77, 30, 66, 34), fill=1)
    ink(1, 1, 4, 9, BCYAN)
    # 1 hydroponics: two glass domes with trees inside
    for cx, r in ((97, 15), (120, 11)):
        d.arc((cx - r, ground - r * 1.55, cx + r, ground + r * 1.55), 180, 360, fill=1)
        for k in (-0.5, 0.5): d.arc((cx - r * abs(k), ground - r * 1.55, cx + r * abs(k), ground + r * 1.55), 180, 360, fill=1)
        d.line((cx - r * 0.84, ground - r * 0.85, cx + r * 0.84, ground - r * 0.85), fill=1)
        for k in (-0.62, 0.0, 0.62):
            x = cx + r * k; d.line((x, ground - 2, x, ground - 7), fill=1); d.ellipse((x - 2, ground - 11, x + 2, ground - 7), fill=1)
    ink(1, 10, 4, 16, BGREEN)
    # 2 cryo: ribbed pressure tanks, frosted, with a pipe between
    for x0, top in ((136, 27), (150, 33), (164, 24)):
        d.rounded_rectangle((x0, top, x0 + 11, ground), 5, outline=1)
        for y in range(top + 6, ground, 5): d.line((x0, y, x0 + 11, y), fill=1)
        d.line((x0 + 2, top + 3, x0 + 2, ground), fill=1); d.line((x0 + 3, top + 2, x0 + 3, ground), fill=1)
    d.line((147, 45, 150, 45), fill=1); d.line((161, 48, 164, 48), fill=1)
    ink(1, 17, 4, 22, WHITE)
    # 3 reactor: cooling towers and their steam
    for cx, hh in ((189, 30), (210, 24)):
        L = []; Rr = []
        for y in range(hh + 1):
            w = 5.2 + 4.6 * ((y / hh - 0.38) / 0.62) ** 2; L.append((cx - w, ground - hh + y)); Rr.append((cx + w, ground - hh + y))
        d.line(L, fill=1); d.line(Rr, fill=1); d.line((L[0], Rr[0]), fill=1)
        for y in range(3, hh, 3):
            for x in range(int(L[y][0]) + 1, int(Rr[y][0]), 2):
                if x < cx + 1 or (x + y) % 4 == 0: im.putpixel((x, int(L[y][1])), 1)
        for k in range(26):
            a = k / 26; im.putpixel((int(cx + 6 * a + rnd.uniform(-4, 4) * (0.6 + a)), int(max(13, ground - hh - 2 - 13 * a))), 1)
    ink(1, 23, 4, 27, YELLOW)
    # 4 observatory: a radio dish and a slit dome
    d.chord((224, 20, 250, 46), 20, 200, fill=1); d.line((237, 33, 246, 21), fill=1); d.ellipse((245, 18, 248, 21), fill=1)
    d.line((234, 46, 229, ground), fill=1); d.line((236, 46, 241, ground), fill=1); d.line((231, 53, 239, 53), fill=1)
    d.pieslice((251, 40, 273, 62), 180, 360, fill=1); d.rectangle((252, 52, 272, ground), fill=1)
    d.polygon([(262, 50), (258, 41), (263, 39), (266, 50)], fill=0); d.line((262, 48, 258, 34), fill=1); d.line((263, 48, 259, 34), fill=1)
    ink(1, 28, 4, 34, BMAG)
    # 5 MERIDIAN: a stepped spire with its eye
    for (a, b, y) in ((280, 326, 53), (286, 320, 46), (292, 314, 38)): d.rectangle((a, y, b, ground), fill=1)
    d.polygon([(297, 38), (309, 38), (304, 15), (302, 15)], fill=1)
    d.ellipse((294, 40, 312, 51), fill=0); d.ellipse((298, 41, 308, 50), fill=1); d.rectangle((302, 44, 304, 47), fill=0)
    for y in (48, 55):
        for x in list(range(283, 293, 4)) + list(range(314, 326, 4)):
            if (y == 55) or 288 < x < 318: im.putpixel((x, y), 0); im.putpixel((x + 1, y), 0)
    ink(1, 35, 4, 40, BRED)
    # the decks: hull, floors between levels, shafts
    for r in range(5, 17): 
        d.line((13, r * 12, 13, r * 12 + 11), fill=1); d.line((323, r * 12, 323, r * 12 + 11), fill=1)
        d.line((11, r * 12 + 4, 11, r * 12 + 7), fill=1); d.line((325, r * 12 + 4, 325, r * 12 + 7), fill=1)
        col[r][1] = col[r][40] = GREY
    for v in range(4):
        y = (7 + 3 * v) * 12
        d.line((13, y, 323, y), fill=1); d.line((13, y + 11, 323, y + 11), fill=1)
        for c in range(2, 40):
            w = max(0, min(5, (c - 4) // 6)); col[7 + 3 * v][c] = DIM[w]
    for s in range(12):
        x = (4 + 3 * s) * 8
        d.rectangle((x, 60, x + 7, 203), fill=0)
        for y in range(60, 204): im.putpixel((x + 1, y), 1); im.putpixel((x + 6, y), 1)
        for y in range(62, 204, 6): im.putpixel((x + 3, y), 1); im.putpixel((x + 4, y), 1)
        for r in range(5, 17): col[r][4 + 3 * s] = BBLUE
    # unexplored rooms: dark hatched boxes in their wing's dim colour
    for rm in rooms:
        c, r = room_cell(rm.gap, rm.level); x, y = c * 8, r * 12
        d.rectangle((x, y, x + 15, y + 23), outline=1, fill=0)
        for yy in range(3, 22, 3):
            for xx in range(2 + yy % 2 * 2, 14, 4): im.putpixel((x + xx, y + yy), 1)
        ink(r, c, r + 1, c + 1, DIM[rm.wing])
    # the keel, tapering to the thrusters
    d.rectangle((13, 204, 323, 205), fill=1)
    d.line((13, 205, 26, 213), fill=1); d.line((323, 205, 310, 213), fill=1); d.line((26, 213, 310, 213), fill=1)
    for x in range(20, 318, 6): d.line((x, 206, x + 3, 211), fill=1)
    ink(17, 1, 17, 40, GREY)
    # captions, frames, the status strip
    for w, n in enumerate(NAMES): text(18, 4 + 6 * w + (6 - len(n)) // 2, n, NEON[w])
    text(0, 1, "HALCYON ARRAY", BCYAN)
    for x in range(8, 328, 2): im.putpixel((x, 21 * 12 - 1), 1)
    ink(20, 0, 20, 41, DGREY)
    text(21, 1, "SLEEP", GREY); text(21, 9, "RESET", GREY); text(21, 17, "PULSE", GREY); text(21, 25, "INTEL", GREY); text(21, 35, "LOG", GREY); text(21, 32, "/8", GREY)
    text(22, 1, " W ", 0xB0); text(22, 5, "BACK", WHITE); text(22, 11, " S ", 0xB0); text(22, 15, "SAVE", WHITE)
    text(22, 23, "SHARD", WHITE); text(22, 32, "SEARCHED", WHITE)
    for c, k, b in ((21, BMAG, SHARD), (30, BGREEN, TICK)):
        for y, row in enumerate(b):
            for x, ch in enumerate(row): im.putpixel((c * 8 + x, 22 * 12 + y), ch == 'X')
        col[22][c] = k
    text(0, 21, "BLACKOUT IN", BRED)
    out = b''
    for r in range(24):
        for c in range(42):
            out += bytes([col[r][c]] + [sum((1 if im.getpixel((c * 8 + x, r * 12 + y)) else 0) << (7 - x) for x in range(8)) for y in range(12)])
    return im, col, out

SHARD = ["........", "...XX...", "..XXXX..", ".XX.XXX.", ".X.XXXX.", "XX.XXXXX", "XXXXXXXX", ".XXXXXX.", ".XXXXXX.", "..XXXX..", "...XX...", "........"]
TICK = ["........", "......XX", "......XX", ".....XX.", ".....XX.", "XX..XX..", "XX..XX..", ".XXXX...", ".XXXX...", "..XX....", "..XX....", "........"]
SLOT0 = ["........", "...XX...", "..X..X..", ".X....X.", ".X....X.", "X......X", "X......X", ".X....X.", ".X....X.", "..X..X..", "...XX...", "........"]

SOLIDISH = None
def mini(rm, solid):
    """16 x 24 pixels of a room's own layout: floors with their gaps, furniture,
    terminals, lift pads, door openings."""
    b = [[0] * 16 for _ in range(24)]
    X = lambda c: min(15, max(0, round((c - 1) * 15 / 39)))
    Y = lambda r: min(23, round(r * 23 / 21))
    for x in range(16): b[0][x] = 1
    for y in range(24): b[y][0] = b[y][15] = 1
    for x in range(16):
        for f in range(1, 22):
            cs = [c for c in range(1, 41) if X(c) == x]
            if cs and sum(rm.t[f][c] in solid for c in cs) * 2 > len(cs): b[Y(f)][x] = 1
    for c0, fl in rm.pads:
        for y in range(Y(fl[0]), Y(fl[-1])): b[y][X(c0 + 1)] = y % 2
    for (r, c) in rm.searchables():
        y = Y(r + 1); x = min(14, max(1, X(c)))
        b[y - 1][x] = b[y - 2][x] = 1
    for r in range(22):
        for c in range(42):
            if rm.t[r][c] in ('termb', 'splb'):
                y = Y(r + 1); x = min(13, max(1, X(c)))
                for k in (1, 2, 3, 4): b[y - k][x] = b[y - k][x + 1] = 1
    for side, x in ((0, 0), (1, 15)):
        if rm.doors[side] is not None:
            y = Y(rm.doors[side])
            for k in (1, 2, 3, 4): b[y - k][x] = 0
    out = b''
    for cr in (0, 1):
        for cc in (0, 1):
            out += bytes(int(''.join(map(str, b[cr * 12 + y][cc * 8:cc * 8 + 8])), 2) for y in range(12))
    return b, out

def cell(rows): return bytes(int(r.replace('.', '0').replace('X', '1'), 2) for r in rows)
def minis(rooms, solid):
    return b''.join(mini(rm, solid)[1] for rm in rooms) + cell(SHARD) + cell(TICK) + cell(SLOT0)

RGB = [(0,0,0),(170,0,0),(0,170,0),(170,85,0),(0,0,170),(170,0,170),(0,170,170),(170,170,170),(85,85,85),(255,85,85),(85,255,85),(255,255,85),(85,85,255),(255,85,255),(85,255,255),(255,255,255)]
def preview(im, col, path):
    o = Image.new('RGB', (W, H))
    for y in range(H):
        for x in range(W):
            k = col[y // 12][x // 8]; o.putpixel((x, y), RGB[k & 15] if im.getpixel((x, y)) else RGB[k >> 4])
    o.resize((W * 3, H * 3), 0).save(path)
