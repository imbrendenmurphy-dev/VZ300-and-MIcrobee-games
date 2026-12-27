"""The plan of the whole castle: 4 x 3 wings of 256 x 96 cells (a cell is 4 x 4 dots), two corners of them solid rock.  What is solid, what lies about, standing and turned.
Turned over, the whole castle is upside down: the wing at the top is at the bottom.  Places are in a wing's own cells: x0, y0, x1, y1, the last ones not included.
py tools/castle.py -> build/plan.png.   tools/prove.py shows that the game can be finished and that nobody is ever trapped."""
import numpy as np, os
CW, CH, COLS, ROWS = 256, 96, 4, 3
AIR, ROCK, LEDGE, VINE, WATER, HARM, ICE, CRACK, GRILLE, VEIL, BRIAR = range(11)                 # CRACK: the censer breaks it.  GRILLE: only smoke gets through.  VEIL: opens when nine candles are out and the castle is turned.  BRIAR: only the hound slips under it (always two cells high)
GALLERY, CHAPEL, CLOCK, LIBRARY, CRYPT, WALLS, RELIC, SKY, TOWER, THRONE, STAGE, STALLS, SALON, BALL, GLASS, ROOTS, CISTERN, KITCHEN = range(18)      # what a room is painted as
LAMP, PIKE, CENSER, RING, MOTH, HOARD, SMOKE, CANDLE, LAST = range(9); HOUND = 32                     # what can lie about
OUTER, THR, TOP, THEATRE, KEEP, DANCE, GLASSES, LAKE, TOMBS, FIRES = 0, 1, 2, 4, 5, 6, 7, 8, 9, 10
NAMES = {OUTER: 'THE OUTER WALL', THR: 'THE THRONE', TOP: 'THE CLOCK TOWER', THEATRE: 'THE THEATRE', KEEP: 'THE KEEP', DANCE: 'THE BALLROOM', GLASSES: 'THE GLASSHOUSE', LAKE: 'THE CISTERN', TOMBS: 'THE CATACOMBS', FIRES: 'THE KITCHENS'}
def zig(x0, x1, y0, y1, w=8, first=0):
    """ledges from side to side up a room from floor y1 to ceiling y0, never more than five cells apart, and right for climbing both ways up"""
    n = max(1, -(-(y1 - y0 - 10) // 5) + 1); ys = np.linspace(y1 - 5, y0 + 5, n).round().astype(int) if n > 1 else [(y0 + y1) // 2]
    return [((x0, int(y), x0 + w) if (i + first) % 2 == 0 else (x1 - w, int(y), x1)) for i, y in enumerate(ys)]
class Wing:
    """rooms: x0, y0, x1, y1, kind   ways: openings   ledges: x0, y, x1   chains   water, rock: put into rooms   bars: CRACK, GRILLE, VEIL   spikes: x0, y, x1, (standing, turned)
    beds, items (kind, x, y): (standing, turned); they fall to the floor below; those for the turned castle are in the turned castle's own cells   bell: x, floor standing, turned"""
    def __init__(s, **k):
        s.rooms = []; s.ways = []; s.ledges = []; s.chains = []; s.water = []; s.rock = []; s.bars = []; s.spikes = ([], []); s.bell = None; s.beds = ([], []); s.items = ([], []); s.hints = []; s.__dict__.update(k)
        for t in (0, 1): s.items[t][:] = [(q[0], q[1], s.floor(t, q[1], q[2])) for q in s.items[t]]; s.beds[t][:] = [(x, s.floor(t, x, y)) for x, y in s.beds[t]]
    def cells(s, turned):
        m = np.full((CH, CW), ROCK, np.uint8)
        for x0, y0, x1, y1, *_ in s.rooms + s.ways: m[y0:y1, x0:x1] = AIR
        if not turned:
            for x0, y0, x1, y1 in s.water: q = m[y0:y1, x0:x1]; q[q == AIR] = WATER
        for x0, y0, x1, y1 in s.rock: m[y0:y1, x0:x1] = ROCK
        for x0, y, x1 in s.ledges: q = m[y, x0:x1]; q[(q == AIR) | (q == WATER)] = LEDGE
        for x0, y0, x1, y1 in s.chains: q = m[y0:y1, x0:x1]; q[q != ROCK] = VINE
        for k, x0, y0, x1, y1 in s.bars: q = m[y0:y1, x0:x1]; q[q != ROCK] = k
        if turned: m = m[::-1].copy()
        for x0, y, x1 in s.spikes[turned]: q = m[y, x0:x1]; q[q == AIR] = HARM
        return m
    def floor(s, turned, x, y):
        """the floor's row, at or below y"""
        c = s.cells(turned)
        while y < CH - 1 and not (c[y, x] in (ROCK, LEDGE) and c[y - 1, x] in (AIR, WATER) and (c[y - 4:y, x - 1:x + 1] != ROCK).all()): y += 1
        assert y < CH - 1, ('nothing below', x, y); return y
def nook(x, y, n=4, up=False):
    """a run under thorns n cells long, and a place for one behind it.  y: its ceiling as it stands; up: its floor is there (else it is where it is turned over)"""
    return [(x, y, x + n, y + 2), (x + n, y - 3 if up else y, x + n + 4, y + 2 if up else y + 5)]
W = {}
# ---------------------------------------------------------------- the Keep: the corner of 0.1 and 0.2, with ways on
W[KEEP] = Wing(rooms=[(4, 6, 120, 30, GALLERY), (128, 6, 204, 44, CHAPEL), (212, 6, 250, 90, CLOCK), (76, 50, 204, 68, LIBRARY), (6, 74, 204, 90, CRYPT), (6, 38, 68, 68, WALLS), (80, 35, 118, 46, RELIC)],
    ways=[(120, 21, 128, 30), (204, 35, 212, 44), (204, 59, 212, 68), (204, 81, 212, 90), (68, 59, 76, 68), (12, 30, 18, 38), (12, 68, 18, 74), (68, 43, 80, 46), (250, 81, 256, 90), (0, 60, 6, 68), (172, 90, 178, 96), (220, 0, 228, 6), (118, 39, 126, 46), *nook(204, 50, 3)],
    chains=[(14, 22, 16, 66), (14, 66, 16, 88), (230, 10, 232, 86), (174, 79, 176, 96), (223, 0, 225, 9)], bars=[(CRACK, 2, 60, 4, 68), (VEIL, 220, 3, 228, 5), (GRILLE, 118, 39, 120, 46), (BRIAR, 204, 50, 207, 52)],
    ledges=[(54, 19, 66), (100, 25, 107), (108, 20, 116), (100, 15, 107), (109, 10, 118),
          (128, 30, 134), (133, 35, 139), (138, 40, 144), (134, 25, 140), (128, 20, 133), (134, 15, 141), (128, 10, 133), (194, 39, 201), (190, 34, 197), (196, 29, 204), (190, 24, 197), (196, 19, 204), (190, 14, 197), (196, 10, 203), (146, 12, 153),
          (212, 44, 220), (212, 68, 220), (221, 63, 228), (212, 58, 219), (221, 53, 228), (212, 49, 218), (221, 39, 228), (212, 34, 219), (221, 29, 228), (212, 24, 219), (221, 19, 228), (212, 12, 219), (236, 80, 244), (242, 74, 250), (236, 68, 243), (242, 60, 250), (236, 52, 243), (242, 44, 250), (236, 36, 243), (242, 28, 250), (236, 20, 243), (212, 81, 219), (221, 76, 228),
          (76, 63, 83), (84, 58, 92), (76, 54, 83), (196, 63, 204), (188, 58, 195), (196, 54, 204), (110, 61, 124), (138, 60, 152), (164, 61, 176),
          (28, 63, 38), (40, 57, 50), (52, 51, 62), (38, 46, 48), (24, 50, 34), (6, 58, 11), (20, 42, 28), (60, 60, 68),
          (196, 85, 203), (190, 80, 197), (22, 85, 30), (22, 79, 30), (70, 84, 84), (120, 84, 136), (156, 82, 170)], spikes=([(98, 89, 112)], [(44, 89, 58)]),
    bell=(164, 44, 90), beds=([(9, 30), (184, 44), (184, 90)], [(188, 22), (60, 90), (184, 90)]),
    items=([(LAMP, 114, 10), (LAMP, 246, 28), (HOARD, 62, 90), (PIKE, 103, 15), (RING, 100, 46), (HOARD, 149, 12), (CANDLE, 56, 19), (HOUND, 123, 46)], [(LAMP, 30, 90), (HOARD, 46, 58), (LAMP, 144, 46), (CENSER, 110, 90), (MOTH, 128, 11), (HOARD, 100, 61), (CANDLE, 161, 46), (LAMP, 209, 46)]),
    hints=[((53, 12, 67, 20), 1, 'YOU SAT FOR IT ONCE'), ((18, 20, 40, 31), 1, 'M AND ,: RUN    SPACE: JUMP'), ((40, 16, 66, 31), 1, 'S: STRIKE     A: DUCK'), ((80, 16, 96, 31), 1, 'STRIKE LOW UNDER A SHIELD'), ((4, 20, 13, 31), 1, 'Q AT A COFFIN, OR E: THE MAP'), ((13, 20, 18, 34), 1, 'HOLD Q TO CLIMB. A: DOWN'), ((4, 58, 16, 69), 9, 'CRACKED. SWING SOMETHING HEAVY'), ((143, 58, 157, 69), 1, 'Q: SPEAK TO THE LIBRARIAN'), ((144, 36, 157, 45), 5, 'Q: UP TO THE ORGAN LOFT'), ((157, 34, 182, 45), 1, 'RING IT. THREE TIMES'), ((146, 80, 182, 91), 2, 'RING IT AND IT TURNS BACK'), ((214, 78, 232, 92), 2, 'NINE CANDLES HOLD THIS VEIL')])
# ---------------------------------------------------------------- the Ballroom, east of the Keep: they dance on, whoever comes in
W[DANCE] = Wing(rooms=[(20, 10, 180, 66, BALL), (8, 74, 92, 90, SALON), (100, 74, 236, 90, SALON), (190, 30, 250, 66, SALON)],
    ways=[(0, 81, 8, 90), (92, 81, 100, 90), (24, 66, 32, 74), (180, 57, 190, 66), (250, 57, 256, 66), (228, 66, 236, 74), (150, 0, 158, 10), (200, 90, 208, 96)],
    chains=[(27, 57, 29, 88), (231, 57, 233, 88), (153, 0, 155, 14), (203, 79, 205, 96)], bars=[(GRILLE, 252, 57, 254, 66)],
    ledges=zig(36, 62, 10, 66) + zig(138, 172, 24, 66, 10, 1) + [(140, 21, 151), (158, 15, 168), (62, 50, 80), (62, 26, 80), (92, 42, 112), (92, 34, 112), (118, 50, 134), (118, 26, 134)] + zig(236, 250, 30, 66, 7) + [(100, 84, 107), (62, 82, 74), (140, 82, 154), (170, 82, 184), (214, 82, 224), (192, 60, 199), (200, 48, 214), (210, 40, 224)],
    beds=([(46, 90), (120, 90)], [(100, 86), (120, 22)]), items=([(CANDLE, 214, 38), (HOARD, 164, 13)], [(LAMP, 100, 60), (HOARD, 214, 60)]),
    hints=[((8, 78, 24, 91), 1, 'THE DANCERS DO NOT SEE YOU'), ((240, 55, 252, 67), 1, 'BARS. SMOKE WOULD PASS')])
# ---------------------------------------------------------------- the Clock Tower, above the Ballroom
W[TOP] = Wing(rooms=[(110, 66, 236, 90, CLOCK), (60, 6, 104, 90, CLOCK), (112, 8, 236, 58, CLOCK), (8, 8, 52, 40, SKY), (8, 50, 52, 90, RELIC)],
    ways=[(150, 90, 158, 96), (104, 81, 110, 90), (104, 21, 112, 30), (220, 58, 228, 66), (52, 31, 60, 40), (52, 82, 60, 90), *nook(236, 88, 4, True)], chains=[(153, 77, 155, 96), (223, 48, 225, 88)], bars=[(CRACK, 55, 82, 57, 90), (BRIAR, 236, 88, 240, 90)],
    ledges=zig(60, 80, 6, 90, 8) + zig(86, 104, 6, 90, 7, 1) + zig(112, 132, 8, 58) + zig(210, 236, 8, 58, 9, 1) + [(140, 46, 152), (156, 40, 168), (172, 34, 184), (188, 40, 200), (140, 20, 152), (156, 26, 168), (116, 80, 126), (130, 75, 140), (170, 80, 182), (190, 76, 202)] + zig(36, 52, 8, 40, 7) + zig(12, 34, 50, 90) + [(40, 81, 50)],
    spikes=([(166, 57, 186)], [(166, 87, 186)]), bell=(22, 40, 88), beds=([(44, 40), (130, 90)], [(44, 88), (200, 24)]), items=([(CANDLE, 194, 38), (HOARD, 20, 90), (LAMP, 98, 11), (HOARD, 242, 90)], [(LAMP, 20, 44), (HOARD, 230, 88)]),
    hints=[((44, 80, 68, 91), 9, 'CRACKED. SWING SOMETHING HEAVY'), ((8, 30, 36, 41), 1, 'ANOTHER BELL'), ((214, 80, 240, 91), 1, 'ONLY A HOUND FITS UNDER THORNS')])
# ---------------------------------------------------------------- the Throne, above the Keep.  Its way in opens only when the castle is turned
W[THR] = Wing(rooms=[(120, 66, 250, 90, SALON), (8, 66, 112, 90, THRONE), (8, 8, 250, 56, THRONE)], ways=[(220, 90, 228, 96), (112, 81, 120, 90), (112, 66, 120, 75), (12, 56, 20, 66)], chains=[(223, 71, 225, 96), (15, 45, 17, 88)],
    ledges=zig(24, 46, 8, 56) + [(60, 44, 74), (60, 20, 74), (84, 38, 98), (84, 26, 98), (108, 32, 124), (134, 38, 148), (134, 26, 148), (158, 44, 172), (158, 20, 172)] + zig(228, 250, 8, 56, 8) + zig(232, 250, 66, 90, 7) + [(40, 82, 54), (66, 78, 80), (92, 82, 104), (140, 82, 154), (170, 78, 184)],
    bell=(70, 56, 88), beds=([(160, 90), (120, 56)], [(160, 30), (40, 88)]), items=([(HOARD, 200, 56)], [(LAST, 206, 88), (LAMP, 91, 54)]), hints=[((180, 70, 216, 89), 2, 'HE IS THE LAST OF THEM')])
# ---------------------------------------------------------------- the Theatre, west of the Keep, behind a cracked wall
W[THEATRE] = Wing(rooms=[(204, 46, 250, 68, SALON), (66, 12, 196, 68, STALLS), (8, 12, 58, 60, STAGE), (8, 76, 220, 90, RELIC)],
    ways=[(250, 60, 256, 68), (196, 59, 204, 68), (58, 34, 66, 60), (28, 60, 36, 76), (36, 0, 44, 12), (120, 90, 128, 96), (208, 68, 216, 76)], rock=[(66, 60, 74, 68), (74, 64, 82, 68)],
    chains=[(31, 51, 33, 88), (39, 0, 41, 14), (123, 79, 125, 96), (211, 59, 213, 88)],
    ledges=zig(8, 28, 12, 60) + zig(38, 58, 12, 60, 8, 1) + zig(172, 196, 12, 68, 9) + [(90, 58, 104), (112, 53, 126), (90, 48, 104), (134, 48, 148), (152, 42, 166), (134, 34, 148), (112, 40, 126), (112, 28, 126), (90, 34, 104), (134, 22, 148), (90, 22, 104), (152, 28, 166)] + zig(230, 250, 46, 68, 8) + [(60, 84, 74), (90, 82, 104), (140, 84, 154), (170, 82, 184)],
    bell=(150, 68, 84), beds=([(230, 68), (180, 90)], [(182, 84), (60, 20)]), items=([(CANDLE, 14, 15), (LAMP, 97, 20)], [(HOARD, 97, 44), (HOARD, 14, 82)]), hints=[((140, 58, 160, 69), 1, 'THE BELL IS NOT A PROP')])
# ---------------------------------------------------------------- the Outer Wall, above the Theatre
MERLONS = (48, 64, 80, 96, 144, 160, 176, 192)
W[OUTER] = Wing(rooms=[(8, 8, 250, 46, SKY), (20, 54, 60, 90, TOWER), (100, 54, 150, 90, TOWER), (200, 54, 250, 90, TOWER)], ways=[(36, 90, 44, 96), (24, 46, 32, 54), (120, 46, 128, 54), (220, 46, 228, 54), (60, 87, 100, 90), (150, 81, 200, 90), *nook(60, 54)],
    rock=[(x, 44, x + 6, 46) for x in MERLONS] + [(x, 8, x + 6, 10) for x in MERLONS], chains=[(39, 77, 41, 96), (27, 37, 29, 70), (123, 37, 125, 70), (223, 37, 225, 70)], bars=[(GRILLE, 174, 81, 176, 90), (BRIAR, 60, 54, 64, 56)],
    ledges=zig(20, 46, 54, 90, 8) + zig(100, 128, 54, 90, 10) + zig(200, 228, 54, 90, 10) + [(34, 85, 52), (112, 80, 138), (212, 80, 238), (112, 64, 138), (212, 64, 238), (30, 64, 50), (30, 75, 50)] + zig(8, 22, 8, 46, 6) + [(56, 39, 72), (76, 34, 92), (96, 28, 112), (56, 15, 72), (76, 20, 92), (132, 39, 144), (150, 33, 166), (172, 27, 188), (150, 21, 166), (172, 15, 188), (196, 33, 212), (196, 21, 212)] + zig(230, 250, 8, 46, 8),
    beds=([(52, 90), (240, 46)], [(184, 86), (240, 42)]), items=([(CANDLE, 180, 25), (HOARD, 104, 90), (LAMP, 206, 90)], [(LAMP, 106, 40), (HOARD, 12, 88), (HOARD, 66, 42)]), hints=[((20, 80, 60, 91), 1, 'THE WIND HAS TEETH UP HERE')])
# ---------------------------------------------------------------- the Glasshouse, east of the Ballroom, behind bars
W[GLASSES] = Wing(rooms=[(8, 8, 190, 66, GLASS), (8, 74, 250, 90, ROOTS), (198, 18, 250, 66, GLASS)], ways=[(0, 57, 8, 66), (60, 66, 68, 74), (190, 58, 198, 66), (236, 66, 244, 74)], chains=[(63, 57, 65, 88), (239, 57, 241, 88)], bars=[(CRACK, 193, 58, 195, 66)],
    ledges=zig(14, 40, 8, 66, 9) + [(76, 60, 90), (86, 54, 100), (72, 48, 88), (92, 42, 110), (74, 36, 90), (92, 30, 108), (72, 24, 88), (90, 19, 106), (74, 13, 88), (116, 56, 130), (134, 50, 148), (118, 44, 132), (136, 38, 150), (118, 32, 132), (136, 26, 150), (118, 20, 132), (136, 14, 150)] + zig(164, 190, 8, 66, 9, 1) + zig(200, 230, 18, 66, 10) + [(30, 84, 44), (100, 82, 116), (140, 84, 154), (180, 82, 196), (220, 84, 232)],
    bell=(112, 66, 88), beds=([(48, 66), (90, 90)], [(48, 88), (210, 22)]), items=([(CANDLE, 225, 22), (LAMP, 98, 17)], [(HOARD, 170, 22), (HOARD, 206, 78)]), hints=[((184, 56, 204, 67), 9, 'CRACKED. SWING SOMETHING HEAVY'), ((100, 56, 124, 67), 1, 'IT IS OVERGROWN, BUT IT RINGS')])
# ---------------------------------------------------------------- the Cistern, below the Theatre
W[LAKE] = Wing(rooms=[(20, 6, 236, 30, CISTERN), (8, 38, 200, 90, CISTERN), (208, 38, 250, 90, CRYPT)], ways=[(120, 0, 128, 6), (40, 30, 48, 38), (150, 30, 158, 38), (200, 46, 208, 55), (250, 87, 256, 90)], water=[(8, 57, 200, 90)],
    rock=[(8, 55, 30, 90), (92, 54, 120, 90), (176, 55, 200, 90), (56, 66, 64, 90), (140, 70, 150, 90)], chains=[(123, 0, 125, 28), (43, 21, 45, 56), (153, 21, 155, 56)],
    ledges=zig(20, 40, 6, 30, 7) + zig(210, 236, 6, 30, 8) + [(60, 24, 76), (84, 19, 100), (60, 12, 76), (170, 24, 186), (190, 18, 204), (170, 12, 186), (136, 17, 148)] + zig(30, 56, 38, 88, 9) + zig(64, 92, 38, 88, 9) + zig(120, 140, 38, 88, 7) + zig(150, 176, 38, 88, 9) + [(46, 51, 58), (62, 46, 76), (78, 50, 90), (124, 50, 136), (142, 46, 156), (160, 50, 174)] + zig(208, 230, 38, 90, 8),
    bell=(106, 54, 58), beds=([(20, 55), (190, 30), (236, 90)], [(20, 58), (240, 58)]), items=([(CANDLE, 130, 90), (HOARD, 48, 90)], [(CANDLE, 70, 58), (LAMP, 214, 60)]), hints=[((92, 40, 120, 56), 1, 'THE WATER REMEMBERS THE BELL')])
# ---------------------------------------------------------------- the Catacombs, below the Keep
W[TOMBS] = Wing(rooms=[(60, 6, 230, 24, CRYPT), (6, 34, 120, 52, CRYPT), (130, 34, 250, 52, CRYPT), (6, 62, 190, 90, CRYPT), (198, 62, 250, 90, CRYPT)], ways=[(172, 0, 178, 6), (70, 24, 78, 34), (216, 24, 224, 34), (12, 52, 20, 62), (236, 52, 244, 62), (120, 44, 130, 52), (190, 81, 198, 90), (0, 87, 6, 90), (250, 81, 256, 90), *nook(230, 6)],
    chains=[(174, 0, 176, 22), (73, 15, 75, 50), (219, 15, 221, 50), (15, 43, 17, 88), (239, 43, 241, 88)], bars=[(CRACK, 124, 44, 126, 52), (GRILLE, 193, 81, 195, 90), (BRIAR, 230, 6, 234, 8)],
    ledges=zig(60, 78, 6, 24, 6) + zig(212, 230, 6, 24, 6, 1) + [(90, 19, 104), (110, 14, 124), (156, 19, 170), (186, 15, 200), (30, 46, 44), (50, 41, 64), (86, 46, 100), (150, 46, 164), (170, 41, 184), (196, 46, 208)] + zig(24, 50, 62, 90, 9) + zig(164, 190, 62, 90, 9) + [(60, 84, 74), (80, 78, 96), (102, 84, 116), (122, 78, 138), (142, 84, 156), (80, 68, 96), (122, 68, 138)] + zig(210, 236, 62, 90, 8),
    spikes=([(98, 51, 110), (140, 89, 152)], [(168, 61, 182), (90, 33, 102)]), beds=([(110, 24), (56, 90)], [(114, 90), (56, 34), (226, 34)]), items=([(CANDLE, 128, 66), (LAMP, 220, 90)], [(HOARD, 100, 58), (CANDLE, 158, 34), (LAMP, 236, 90)]), hints=[((114, 42, 136, 53), 9, 'CRACKED. SWING SOMETHING HEAVY'), ((160, 10, 190, 25), 1, 'HOLD Q: UP THE CHAIN'), ((70, 10, 150, 25), 1, 'THE DEAD ARE PATIENT')])
# ---------------------------------------------------------------- the Kitchens, below the Ballroom
W[FIRES] = Wing(rooms=[(100, 6, 250, 40, KITCHEN), (6, 10, 90, 44, KITCHEN), (6, 52, 120, 90, KITCHEN), (128, 52, 250, 90, KITCHEN)], ways=[(200, 0, 208, 6), (90, 31, 100, 40), (20, 44, 28, 52), (236, 40, 244, 52), (120, 81, 128, 90), (0, 81, 6, 90)], chains=[(203, 0, 205, 38), (23, 35, 25, 88), (239, 31, 241, 88)],
    ledges=zig(78, 90, 10, 44, 6) + zig(100, 124, 6, 40, 8) + zig(224, 236, 6, 40, 6) + [(134, 34, 148), (152, 29, 166), (170, 24, 184), (152, 18, 166), (134, 12, 148), (184, 34, 196), (184, 12, 196), (34, 38, 48), (54, 33, 68), (34, 27, 48), (54, 21, 68), (34, 16, 48)] + zig(30, 60, 52, 90, 10) + zig(96, 120, 52, 90, 8) + [(66, 84, 88), (66, 72, 88), (66, 60, 88)] + zig(128, 152, 52, 90, 8) + zig(210, 236, 52, 90, 8, 1) + [(160, 84, 176), (184, 78, 200), (160, 72, 176), (184, 66, 200), (160, 58, 176)],
    spikes=([(70, 89, 84), (164, 89, 178)], [(170, 89, 182)]), beds=([(156, 40), (150, 90)], [(156, 44), (60, 86), (244, 90)]), items=([(CANDLE, 168, 56), (LAMP, 10, 44)], [(SMOKE, 61, 72), (HOARD, 192, 88)]), hints=[((196, 26, 212, 41), 1, 'SOMETHING HAS BEEN COOKING'), ((50, 60, 76, 76), 2, 'SMOKE IN THE FLUE. IT WAITS')])
def slot(k, turned): return k % 4, (2 - k // 4 if turned else k // 4)
def world(turned):
    m = np.full((CH * ROWS, CW * COLS), ROCK, np.uint8)
    for k, w in W.items(): c, r = slot(k, turned); m[r * CH:r * CH + CH, c * CW:c * CW + CW] = w.cells(turned)
    return m
COL = np.array([[24, 24, 36], [100, 100, 112], [220, 220, 90], [60, 200, 60], [40, 70, 190], [230, 60, 40], [150, 210, 230], [190, 120, 60], [200, 90, 200], [250, 150, 40], [150, 40, 90]], np.uint8)
def picture(reach=None):
    from PIL import Image, ImageDraw; o = Image.new('RGB', (CW * COLS * 2, (CH * ROWS * 2 + 4) * 2))
    for t in (0, 1):
        a = COL[world(t)].copy()
        if reach is not None: m = reach[t]; a[m] = a[m] // 2 + np.array([90, 60, 0], np.uint8)
        im = Image.fromarray(a).resize((CW * COLS * 2, CH * ROWS * 2), 0); d = ImageDraw.Draw(im)
        for k, w in W.items():
            c, r = slot(k, t); q = lambda x, y: ((c * CW + x) * 2, (r * CH + y) * 2); d.text(q(2, 1), NAMES[k], (255, 255, 255))
            for i, x, y in w.items[t]: X, Y = q(x, y); d.rectangle((X - 4, Y - 8, X + 4, Y), (255, 0, 255) if i in (PIKE, CENSER, RING, MOTH, SMOKE, HOUND) else (255, 60, 60) if i in (CANDLE, LAST) else (255, 220, 120))
            for x, y in w.beds[t]: X, Y = q(x, y); d.rectangle((X - 6, Y - 4, X + 6, Y), (0, 255, 255))
            if w.bell: X, Y = q(w.bell[0], w.bell[1 + t]); d.rectangle((X - 6, Y - 16, X + 6, Y), (255, 140, 0))
        o.paste(im, (0, t * (CH * ROWS * 2 + 8)))
    o.save('build/plan.png')
if __name__ == '__main__': os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); picture()
