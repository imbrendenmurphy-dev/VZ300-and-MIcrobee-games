"""Art for the front end (used by front_gen.py): the title screen and the team crests.

VZ pixels are 2 wide and 3 tall, so the shapes here are drawn narrow: a 14 x 17 letter looks
about 28 x 51 on the screen.
"""
import math

# ---------------------------------------------------------------- the title
# Colour set 0: 0 green, 1 yellow, 2 blue, 3 red.
BIG = {
    "S": ["...#########..", ".############.", "##############", "#####.....####", "####.......###", "#####.........",
          ".##########...", "..###########.", "....##########", ".........#####", "..........####", "###.......####",
          "####.....#####", "##############", ".############.", "..##########..", "...########..."],
    "C": ["...#########..", ".############.", "##############", "#####....#####", "####......####", "####.......###",
          "####..........", "####..........", "####..........", "####..........", "####..........", "####.......###",
          "####......####", "#####....#####", "##############", ".############.", "...#########.."],
    "E": ["#############", "#############", "#############", "####.........", "####.........", "####.........",
          "####.........", "###########..", "###########..", "###########..", "####.........", "####.........",
          "####.........", "####.........", "#############", "#############", "#############"],
    "R": ["###########...", "#############.", "##############", "####.....#####", "####......####", "####......####",
          "####.....#####", "#############.", "############..", "###########...", "####..####....", "####..#####...",
          "####...#####..", "####....####..", "####....#####.", "####.....#####", "####......####"],
}
MID = {
    "C": ["..#######.", ".#########", "####...###", "###.......", "###.......", "###.......", "####...###", ".#########",
          "..#######."],
    "L": ["###......", "###......", "###......", "###......", "###......", "###......", "###......", "#########", "#########"],
    "U": ["###....###", "###....###", "###....###", "###....###", "###....###", "###....###", "####..####", "##########",
          ".########."],
    "B": ["########..", "#########.", "###....###", "###....###", "#########.", "###....###", "###....###", "##########",
          "#########."],
}


def ball(w, h):
    """A football w x h: '#' white, 'p' a patch (a pentagon in the middle, five round it)."""
    cx, cy = w * 2 / 2, h * 3 / 2               # in screen units (2 x 3 a pixel)
    rx, ry = w, h * 1.5
    r = min(rx, ry)

    def pent(px, py, rad, rot):
        return [(px + rad * math.sin(rot + k * 2 * math.pi / 5), py - rad * math.cos(rot + k * 2 * math.pi / 5))
                for k in range(5)]

    def inside(poly, x, y):
        c = False
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c
    polys = [pent(cx, cy + r * 0.04, r * 0.30, 0)]
    for k in range(5):
        a = math.pi / 5 + k * 2 * math.pi / 5
        polys.append(pent(cx + r * 0.92 * math.sin(a), cy + r * 0.04 + r * 0.92 * math.cos(a), r * 0.34, math.pi / 5))
    out = []
    for y in range(h):
        row = ""
        for x in range(w):
            sx, sy = x * 2 + 1, y * 3 + 1.5
            if ((sx - cx) / rx) ** 2 + ((sy - cy) / ry) ** 2 > 1:
                row += "."
            elif any(inside(p, sx, sy) for p in polys) and ((sx - cx) / (rx - 2)) ** 2 + ((sy - cy) / (ry - 3)) ** 2 <= 1:
                row += "p"
            elif ((sx - cx + rx * 0.45) / (rx * 0.28)) ** 2 + ((sy - cy + ry * 0.5) / (ry * 0.2)) ** 2 <= 1:
                row += "s"
            else:
                row += "#"
        out.append(row)
    return out


def word(t, glyphs, left, top, slant, fill, edge, shade=None):
    """Glyphs (rows of '#', or a ball's '#ps') from left, outlined and shadowed in edge."""
    h = len(glyphs[0])
    put, x0 = {}, left
    for g in glyphs:
        isball = any("p" in row for row in g)
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch != ".":
                    put[x0 + x + (h - 1 - y) // slant, top + y] = 2 if ch == "p" else 1 if isball else fill
        x0 += len(g[0]) + 2
    for x, y in list(put):
        for dx, dy in [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)] + [(2, 1), (2, 2), (1, 2), (3, 2)]:
            if (x + dx, y + dy) not in put:
                t.ps(x + dx, y + dy, edge)
    for (x, y), c in put.items():
        t.ps(x, y, c)


def lights(t, x):
    """A floodlight: two rows of lamps on a mast."""
    t.rect(x + 5, 8, 2, 8, 3)
    t.rect(x, 2, 12, 6, 3)
    for r in (3, 5):
        for k in range(1, 11, 3):
            t.rect(x + k, r, 2, 1 if r == 5 else 1, 1)
    for a, b in ((-3, 1), (14, 1), (-4, 5), (15, 5), (-3, 9), (14, 9)):
        t.ps(x + a, b, 1)


def title_art(t):
    """A night match: CLUB SOCCER between the floodlights, the crowd, and the pitch."""
    import random
    rnd = random.Random(7)
    t.rect(0, 0, 128, 35, 2)
    lights(t, 10)
    lights(t, 106)
    word(t, [MID[c] for c in "CLUB"], 40, 2, 4, 3, 1)
    word(t, [BIG["S"], ball(20, 17), BIG["C"], BIG["C"], BIG["E"], BIG["R"]], 12, 15, 4, 1, 3)
    t.rect(0, 35, 128, 7, 2)                           # the crowd: heads over shirts, 4 pixels each
    for k, y in enumerate((35, 37, 39)):
        for i in range(-1, 33):
            x = i * 4 + (k % 2) * 2
            if k == 0 and rnd.random() < .25:
                continue
            c = rnd.choice((3, 3, 2, 1))
            t.rect(x, y + 1, 3, 1, c)
            t.ps(x + 1, y, 1 if c != 1 else 3)
    t.rect(0, 41, 128, 1, 1)                           # the touchline; then the pitch, plain where he runs


# the player who runs across: 12 x 14, y head and hands, r shirt, b shorts and boots
RUNNER = [
    [".....yyy....", ".....yyy....", "....rrr.....", "..rrrrrrr...", ".rr.rrr.rr..", ".y..rrr..ry.", "....rrr.....",
     "....bbbb....", "...bbbbbb...", "..bbb..bbb..", "..yy....yy..", ".yy......yy.", "bb.......bb.", "b.........bb"],
    [".....yyy....", ".....yyy....", "....rrr.....", "...rrrrr....", "...rrrrr....", "...rryrr....", "....rrr.....",
     "....bbb.....", "....bbbb....", "....bbb.....", "...yyyy.....", "..yy.yy.....", "..b..yy.....", ".....bbb...."],
    [".....yyy....", ".....yyy....", "....rrr.....", "...rrrrrr...", "..rrrrr.ry..", "..y.rrr.....", "....rrr.....",
     "....bbbb....", "....bbbbb...", "...bbb.bb...", "...yy..yy...", "..yy...yy...", ".bb....bbb..", ".b.........."],
]


# ---------------------------------------------------------------- the crests
# Colour set 0: 0 green, 1 yellow, 2 blue, 3 red.  32 x 28; '#' the emblem, 'o' a hole in it.
EMBLEMS = {
    "KOALA": [".#####..........#####.",
               "#######........#######",
               "##ooo############ooo##",
               "##oooo##########oooo##",
               "##ooo############ooo##",
               ".####################.",
               "..###o##########o###..",
               "...################...",
               "...######oooo######...",
               "....#####oooo#####....",
               "....#####oooo#####....",
               ".....############.....",
               "......##########......",
               "........######........"],
    "BUNYIP": ["......##..............",
              ".....###..............",
              "....######............",
              "...###########........",
              "..####o##########.....",
              ".##################...",
              "#####################.",
              "##########.#.#.#.#.##.",
              "#########.............",
              "#########.#.#.#.#.....",
              "#################.....",
              ".###############......",
              "..##########..........",
              "...######............."],
    "WOMBAT": ["..##..................",
              ".####.................",
              ".####.#########.......",
              "..##############......",
              ".#####################",
              "##o###################",
              "######################",
              "######################",
              ".#####################",
              "..###################.",
              "...####..######..####.",
              "...####...####...####.",
              "..#####..........####.",
              "......................"],
    "DINGO": ["...#...........#......",
              "...##.........##......",
              "...###.......###......",
              "...####.....####......",
              "...##o##...##o##......",
              "...#############......",
              "...####o###o####......",
              "...#############......",
              "....###########.......",
              ".....#########........",
              "......#######.........",
              "......##ooo##.........",
              ".......#ooo#..........",
              "........###..........."],
    "EMU": ["..........#####.......",
           ".........#######......",
           "........###o#####.....",
           "........##########....",
           ".........#####..######",
           "..........####........",
           "..........####........",
           "..........####........",
           ".........#####........",
           "......#########.......",
           "...##############.....",
           ".##################...",
           "#####################.",
           "######################"],
    "GOANNA": ["......##.......##.....",
              ".......##.....##......",
              "........#.....#.......",
              "........########..##..",
              ".......###########o##.",
              "......################",
              ".....#############....",
              "....###.########......",
              "...##...#.....#.......",
              "..##...##.....##......",
              ".##...##.......##.....",
              ".##...................",
              "..##..................",
              "...###................"],
    "MOZZIE": ["........##.....##.....",
              ".......####...####....",
              "......#####..#####....",
              "......#####..####.....",
              ".......####.####......",
              "........#######.......",
              "#####..#########......",
              ".....###o########.....",
              ".......###############",
              "........#.#.#.#######.",
              ".......#..#..#........",
              "......#...#...#.......",
              ".....#....#....#......",
              "......................"],
    "WALLABY": ["..##.##...............",
                "..##.##...............",
                "..#####...............",
                ".##o####..............",
                "########..............",
                "...######.............",
                "....######............",
                "....#######...........",
                "...#########..........",
                "...##########.........",
                "....#########.###.....",
                ".....##.###....####...",
                "....##...###.....####.",
                "..####...####......###"],
}
EMBLEM_ORDER = ["KOALA", "BUNYIP", "WOMBAT", "DINGO", "EMU", "GOANNA", "MOZZIE", "WALLABY"]
CW, CH = 32, 28


def shield(x, y):
    """Inside the shield shape (32 x 28): 2 = the field, 1 = the border, 0 = outside."""
    def inn(x, y, m):
        if y < m or y > CH - 1 - m // 2:
            return False
        cx = (CW - 1) / 2
        half = CW / 2 - m
        if y >= 15:                                   # the curve down to the point
            f = (y - 15) / (CH - 1 - m // 2 - 15)
            half *= math.cos(f * math.pi / 2) ** 0.7
        if y < m + 2 and abs(x - cx) > half - 3 + (y - m):   # notched corners
            return False
        return abs(x - cx) <= half
    return 2 if inn(x, y, 2) else 1 if inn(x, y, 0) else 0


def crest(team_i, shirt, shorts, head, code, font):
    """Rows of colours for team team_i's crest: a shield in the shirt colour, edged in the
    shorts colour (or another), the team's code across the top and its animal."""
    others = [c for c in (1, 2, 3) if c != shirt]
    border = shorts if shorts != shirt else (head if head != shirt else others[0])
    emb = head if head != shirt else [c for c in others if c != border][0]
    if emb == border:
        emb = [c for c in others if c != border][0]
    g = [[0] * CW for _ in range(CH)]
    for y in range(CH):
        for x in range(CW):
            s = shield(x, y)
            g[y][x] = shirt if s == 2 and y > 9 else emb if s == 2 and y == 9 else border if s else 0
    x = (CW - 11) // 2
    for ch in code:                                   # the code on the band, in the shirt colour
        bits = font[ch]
        for r in range(5):
            for k in range(3):
                if bits[r * 3 + k] == "1":
                    g[2 + r][x + k] = shirt
        x += 4
    e = EMBLEMS[EMBLEM_ORDER[team_i]]
    ex, ey = (CW - 22) // 2, 10
    for yy, row in enumerate(e):
        for xx, ch in enumerate(row[:22]):
            if ch != "." and shield(ex + xx, ey + yy) == 2:
                g[ey + yy][ex + xx] = emb if ch == "#" else shirt
    return g, border


# ---------------------------------------------------------------- the result poses
# 20 x 24, by role: h skin, b shirt (and socks), l shorts, d hair and boots; an outline in d is
# added round each.  Coloured by the team's kit (fe_setkit).
POSES = {
    "win1": ["..hh............hh..",
             "..hh............hh..",
             "..hh....dddd....hh..",
             "...hh..dddddd..hh...",
             "...hh..hhhhhh..hh...",
             "...hh..hdhhdh..hh...",
             "....hh.hhhhhh.hh....",
             "....hh.hhddhh.hh....",
             ".....bb.hhhh.bb.....",
             ".....bbbbbbbbbb.....",
             "......bbbbbbbb......",
             "......bbbbbbbb......",
             "......bbbbbbbb......",
             "......bbbbbbbb......",
             "......llllllll......",
             "......llllllll......",
             "......lll..lll......",
             "......hhh..hhh......",
             "......hhh..hhh......",
             "......bbb..bbb......",
             "......bbb..bbb......",
             "......bbb..bbb......",
             ".....dddd..dddd.....",
             ".....dddd..dddd....."],
    "win2": ["....................",
             "........dddd........",
             ".......dddddd.......",
             ".......hhhhhh.......",
             ".......hdhhdh.......",
             ".......hhhhhh.......",
             "hh.....hhddhh.....hh",
             ".hh.....hhhh.....hh.",
             "..hhbbbbbbbbbbbbhh..",
             "....bbbbbbbbbbbb....",
             "......bbbbbbbb......",
             "......bbbbbbbb......",
             "......bbbbbbbb......",
             "......bbbbbbbb......",
             "......llllllll......",
             ".....llllllllll.....",
             ".....llll..llll.....",
             "....hhh......hhh....",
             "....hhh......hhh....",
             "...bbb........bbb...",
             "...bbb........bbb...",
             "..bbb..........bbb..",
             ".dddd..........dddd.",
             ".ddd............ddd."],
    "lose": ["....................",
             "....................",
             "....................",
             "....................",
             "....................",
             "....................",
             "....................",
             "....................",
             "........dddd........",
             ".......dddddd.......",
             ".......dddddd.......",
             ".......hhhhhh.......",
             ".......hdhhdh.......",
             "........hhhh........",
             ".....bbbbbbbbbb.....",
             "....bbbbbbbbbbbb....",
             "....hbbbbbbbbbbh....",
             "...hh.bbbbbbbb.hh...",
             "..hh..llllllll..hh..",
             "......llllllll......",
             "....hhhh....hhhh....",
             "..bbbhh......hhbbb..",
             ".dddbb........bbddd.",
             ".ddd............ddd."],
    "lose2": ["....................",
              "....................",
              "....................",
              "....................",
              "....................",
              "....................",
              "....................",
              "....................",
              ".......dddd.........",
              "......dddddd........",
              "......dddddd........",
              "......hhhhhh........",
              "......hdhhdh........",
              ".......hhhh.........",
              ".....bbbbbbbbbb.....",
              "....bbbbbbbbbbbb....",
              "....hbbbbbbbbbbh....",
              "...hh.bbbbbbbb.hh...",
              "..hh..llllllll..hh..",
              "......llllllll......",
              "....hhhh....hhhh....",
              "..bbbhh......hhbbb..",
              ".dddbb........bbddd.",
              ".ddd............ddd."],
    "draw": ["....................",
             "........dddd........",
             ".......dddddd.......",
             ".......hhhhhh.......",
             ".......hdhhdh.......",
             ".......hhhhhh.......",
             ".......hhhhhh.......",
             "........hhhh........",
             ".....bbbbbbbbbb.....",
             "....bbbbbbbbbbbb....",
             "...hhbbbbbbbbbbhh...",
             "...hh.bbbbbbbb.hh...",
             "....hhbbbbbbbbhh....",
             "......bbbbbbbb......",
             "......llllllll......",
             "......llllllll......",
             "......lll..lll......",
             "......hhh..hhh......",
             "......hhh..hhh......",
             "......bbb..bbb......",
             "......bbb..bbb......",
             "......bbb..bbb......",
             ".....dddd..dddd.....",
             ".....dddd..dddd....."],
}
POSE_ORDER = ["win1", "win2", "lose", "lose2", "draw"]
PW, PH = 20, 24
PROLE = {".": 0, "h": 1, "b": 2, "l": 3, "d": 5}


def pose(name, outline=True):
    """Role numbers, PW x PH, with the outline added."""
    rows = POSES[name]
    assert len(rows) == PH and all(len(r) == PW for r in rows), (name, [len(r) for r in rows])
    g = [[PROLE[c] for c in r] for r in rows]
    if outline:
        o = [r[:] for r in g]
        for y in range(PH):
            for x in range(PW):
                if g[y][x] == 0 and any(0 <= y + dy < PH and 0 <= x + dx < PW and g[y + dy][x + dx]
                                        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                    o[y][x] = 5
        g = o
    return g
