#!/usr/bin/env python3
"""Z-AXIS world builder.

World coordinates: a = along (rows of scroll), lx = lateral pixel (0..159 is the deck),
h = height in rows.  The game shows a screen row y as P row (s + 63 - y), where P is a
'pre-sheared' picture of the level: a world point lands in P at

    row  = a + h
    col  = lx - 2h + PX0          (pixels, 0..511; 128 bytes a row)

and the renderer slides each screen row right by 2 px per row up, which puts
everything back upright, and pans the whole view sideways with the ship.  This file draws the levels into P (painter's order),
encodes every P row against the rows before it, and writes build/gen/world.asm
with the rows, the solid boxes for collisions and the object spawns.
"""
import os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, 'build', 'gen')
os.makedirs(GEN, exist_ok=True)

PX0 = 92
PW = 512
G, Y, B, R = 0, 1, 2, 3          # green yellow blue red (CSS 0)
DECKW = 160
SLAB = 6                          # deck thickness (rows)
TOPH = 26                         # the ship's ceiling

# ---------------------------------------------------------------- textures
# The deck is the back of a dreadnought: long runs of hull plating, seams every
# 48 rows, conduits, vents, hatches, a spine trench down the middle and rails with
# running lights at the edges.  Everything repeats every 48 rows along, so the
# row codec copies it from 48 rows back for nothing; across it may vary freely.
HULL = [  # (x0, x1, kind) across the 160-pixel deck
    (0, 4, 'rail'), (4, 6, 'seam'), (6, 28, 'plate'), (28, 30, 'seam'), (30, 34, 'pipe'),
    (34, 36, 'seam'), (36, 62, 'armour'), (62, 64, 'seam'), (64, 76, 'plate'), (76, 84, 'spine'),
    (84, 96, 'plate'), (96, 98, 'seam'), (98, 124, 'armour'), (124, 126, 'seam'), (126, 130, 'pipe'),
    (130, 132, 'seam'), (132, 154, 'plate'), (154, 156, 'seam'), (156, 160, 'rail'),
]
HULLX = [None] * 160
for (x0, x1, kd) in HULL:
    for x in range(x0, x1):
        HULLX[x] = (kd, x0, x1)

def deck_tex(a, lx, style):
    """the hull at (a, lx).  style 0 = the forward hull, 1 = the armoured stern"""
    kd, x0, x1 = HULLX[min(max(lx, 0), 159)]
    pa = a % 48
    px = lx - x0
    if style == 5:                        # the reactor section: a containment grid, hot cells
        if kd == 'seam':
            return Y
        if kd == 'rail':
            return Y if (pa % 8 == 0 and px in (1, 2)) else R
        if kd == 'pipe':
            return R if pa % 12 in (0, 1) else (Y, G, G, Y)[px]
        if kd == 'spine':                 # the feed channel: pulses of yellow on red
            if px in (0, 7):
                return Y
            return Y if (pa // 3 + px // 2) % 4 == 0 else R
        if pa == 0:
            return Y
        if kd == 'armour':                # a row of hot cells, part way along
            cx = px % 8
            if 2 <= cx < 6 and 10 <= pa < 20 and 2 <= px < x1 - x0 - 2:
                return R if (cx in (2, 5) or pa in (10, 19)) else Y
            return G
        if pa in (24, 25) and 2 <= px < x1 - x0 - 2:
            return Y if px % 4 < 2 else G     # a lit seam
        if 34 <= pa < 40 and 4 <= px < 8:
            return R                          # a hatch
        return G
    if style == 3:                        # the command section: red plating, gold trim
        if kd == 'seam':
            return Y
        if kd == 'rail':
            return Y if (pa % 8 == 0 and px in (1, 2)) else G
        if kd == 'pipe':
            return Y if pa % 16 in (0, 1) else (G, Y, Y, G)[px]
        if kd == 'spine':
            if px in (0, 7):
                return Y
            return Y if (px in (3, 4) and pa % 6 < 3) else G
        if pa == 0:
            return Y
        if kd == 'armour':
            if 14 <= pa < 26 and 4 <= px < x1 - x0 - 4:
                return Y if pa & 1 else G
            return R if (a + lx) & 1 else G
        if 30 <= pa < 38 and 4 <= px < 10:
            return Y if (pa in (30, 37) or px in (4, 9)) else G
        return R
    if style == 2:                        # the drive section: dark plating, hot conduits
        plain = G
        dark = Y if (a + lx) & 1 else G
        if kd == 'seam':
            return Y
        if kd == 'pipe':
            if pa % 16 in (0, 1):
                return G
            return (Y, R, R, Y)[px]
        if kd == 'spine':                 # an exhaust trench: glowing
            if px in (0, 7):
                return Y
            return R if (pa + px) % 4 else Y
    else:
        plain = Y
        dark = (Y if (a + lx) & 1 else G) if style == 0 else (Y if (a + lx) & 1 else R)
    if kd == 'seam':
        return G
    if kd == 'rail':
        if pa % 8 == 0 and px in (1, 2):
            return Y                      # running lights
        return R
    if kd == 'pipe':
        if pa % 16 in (0, 1):
            return Y                      # couplings
        return (G, R, R, G)[px]
    if kd == 'spine':
        if px in (0, 7):
            return G
        if px in (3, 4):
            return Y if pa % 6 < 3 else G   # the centre line, dashed
        return G if style == 0 else R
    # plating, with a cross seam every 48 rows
    if pa == 0:
        return Y if style == 2 else G
    if kd == 'armour':
        w_ = x1 - x0
        # a vent grille in every armour run, part way along
        if 14 <= pa < 26 and 4 <= px < w_ - 4:
            return G if pa & 1 else (R if style == 1 else Y)
        return dark
    # plain plate: rivets by the seams, a hatch now and then
    if pa in (2, 46) and px in (2, x1 - x0 - 3):
        return Y if style == 2 else G
    if 30 <= pa < 38 and 4 <= px < 10:
        if pa in (30, 37) or px in (4, 9):
            return R                      # hatch rim
        return (G, R, Y)[style]
    return plain

def edge_right(a, h):
    """the hull's flank: ribs every 8 rows"""
    if a % 8 in (0, 1):
        return Y
    return R

def stripe_tex(a, lx):
    """hazard stripes (on the deck before a wall)"""
    return R if ((lx + a) // 4) & 1 else Y

def pad_tex(a, lx):
    pa, px = a % 16, lx % 16
    if pa == 0 or px in (0, 1):
        return Y                          # a landing grid
    if 7 <= pa <= 8 and 7 <= px <= 8:
        return R
    return G

# ---------------------------------------------------------------- the picture
class World:
    def __init__(self, length, stars=False):
        self.len = length
        self.P = np.full((length + 64, PW), B, dtype=np.uint8)
        if stars:
            rng = np.random.RandomState(7)
            for r in range(16):
                for _ in range(3):
                    x = rng.randint(0, PW)
                    for rr in range(r, length + 64, 16):
                        self.P[rr, x] = Y if rng.rand() < 0.5 else G
            # the pattern repeats every 16 rows: redo it exactly
            pat = self.P[0:16].copy()
            for rr in range(0, length + 64):
                self.P[rr] = pat[rr % 16]
        self.boxes = []      # draw list
        self.solid = []      # collision boxes (a0,a1,x0,x1,h0,h1)
        self.objs = []       # (a, type, lx, h, extra)
        self.decks = []      # (a0, a1) runs of deck
        self.zones = []      # (a, zone event)
        self.flats = []      # deck markings (row, column, colour): painted over the deck

    def shift(self, d):
        """move everything d rows further along (d a multiple of 48 keeps the hull's pattern)"""
        assert d % 48 == 0
        self.len += d
        self.P = np.concatenate([np.full((d, PW), B, dtype=np.uint8), self.P])
        self.boxes = [(a0 + d, a1 + d) + b[2:] for b in self.boxes for (a0, a1) in [b[:2]]]
        self.solid = [(a0 + d, a1 + d) + b[2:] for b in self.solid for (a0, a1) in [b[:2]]]
        self.objs = [(o[0] + d,) + o[1:] for o in self.objs]
        self.decks = [(a0 + d, a1 + d) + k[2:] for k in self.decks for (a0, a1) in [k[:2]]]
        self.zones = [(a + d, z) for (a, z) in self.zones]
        self.flats = [(r + d, c, col) for (r, c, col) in self.flats]

    def flat(self, r, c, col):
        self.flats.append((r, c, col))

    def put(self, r, c, col):
        if 0 <= r < self.P.shape[0] and 0 <= c < PW:
            self.P[r, c] = col

    # faces -------------------------------------------------------------
    def box(self, a0, a1, x0, x1, h0, h1, top, front, right, solid=True):
        self.boxes.append((a0, a1, x0, x1, h0, h1, top, front, right))
        if solid:
            self.solid.append((a0, a1, x0, x1, h0, h1))

    def draw(self):
        # painter: the decks, then their markings, then everything standing on them:
        # far first, then left to right, then low to high
        key = lambda b: (-b[1], -b[0], b[2], b[4])
        decks = sorted([b for b in self.boxes if b[5] <= 0], key=key)
        rest = sorted([b for b in self.boxes if b[5] > 0], key=key)
        self._paint(decks)
        for (r, c, col) in self.flats:
            self.put(r, c, col)
        self._paint(rest)

    def _paint(self, boxes):
        for (a0, a1, x0, x1, h0, h1, top, front, right) in boxes:
            if right is not None:
                for a in range(a0, a1):
                    for h in range(h0, h1):
                        c = right(a, h) if callable(right) else right
                        for d in (0, 1):
                            self.put(a + h, x1 - 2 * h + PX0 - 2 + d, c)
            if front is not None:
                for h in range(h0, h1):
                    for lx in range(x0, x1):
                        c = front(h, lx) if callable(front) else front
                        self.put(a0 + h, lx - 2 * h + PX0, c)
            if top is not None:
                for a in range(a0, a1):
                    for lx in range(x0, x1):
                        c = top(a, lx) if callable(top) else top
                        self.put(a + h1, lx - 2 * h1 + PX0, c)

# ---------------------------------------------------------------- pieces
def wall_front(h, lx):
    if h % 4 == 3:
        return Y
    return R

def wall_front2(h, lx):           # citadel walls: brick
    if h % 4 == 3:
        return G
    return R if ((lx + (8 if (h // 4) & 1 else 0)) % 16) else G


def girder_tex(a, px, wd):
    """an open lattice gantry hung over space: rails, cross braces and the void between"""
    if px < 2 or px >= wd - 2:
        return Y if a % 8 == 0 else R
    pa = a % 16
    if pa in (0, 1):
        return Y                          # cross beams
    c = wd // 2
    if c - 2 <= px < c + 2:
        return Y if pa == 8 else R        # the centre spar, with a light
    return B                              # open space between

def deck(w, a0, a1, style=0, front=True, xs=0, xe=DECKW):
    w.decks.append((a0, a1, xs, xe))
    if style == 4:
        tex = lambda a, lx: girder_tex(a, lx - xs, xe - xs)
    else:
        tex = lambda a, lx: deck_tex(a, lx, style)
    w.box(a0, a1, xs, xe, -SLAB, 0, tex, (lambda h, lx: R if h % 3 else Y) if front else None,
          edge_right, solid=False)

def wall(w, a, height, gaps=(), thick=4, style=0):
    """a wall across the deck at a, with openings (x0, x1, h0, h1)"""
    fr = wall_front if style == 0 else wall_front2
    # split into columns at the gap edges
    xs = sorted(set([0, DECKW] + [g[0] for g in gaps] + [g[1] for g in gaps]))
    for i in range(len(xs) - 1):
        c0, c1 = xs[i], xs[i + 1]
        hs = [(0, height)]
        for g in gaps:
            if g[0] <= c0 and c1 <= g[1]:
                nh = []
                for (p, q) in hs:
                    if g[2] > p:
                        nh.append((p, min(q, g[2])))
                    if g[3] < q:
                        nh.append((max(p, g[3]), q))
                hs = nh
        for (p, q) in hs:
            if q > p:
                w.box(a, a + thick, c0, c1, p, q, Y, fr, G)

def tower(w, a, x0, x1, height, thick=6):
    w.box(a, a + thick, x0, x1, 0, height, Y,
          lambda h, lx: Y if (h % 6 == 5) else (R if lx % 4 else G), G)

def block(w, a, x0, x1, height, thick=8):
    w.box(a, a + thick, x0, x1, 0, height, lambda a_, lx: G if (a_ + lx) & 1 else Y, R, G)

def pad(w, a0, a1, x0, x1):
    w.box(a0, a1, x0, x1, 0, 0, None, None, None, solid=False)
    for a in range(a0, a1):
        for lx in range(x0, x1):
            w.flat(a, lx + PX0, pad_tex(a - a0, lx - x0))

def stripes(w, a0, a1):
    for a in range(a0, a1):
        for lx in range(DECKW):
            w.flat(a, lx + PX0, stripe_tex(a, lx))

# object types (match defs.asm)
OT_GUN, OT_FUEL, OT_DISH, OT_SILO, OT_FIGHTER, OT_ZAP, OT_WARDEN, OT_MINE, OT_SAT = range(1, 10)
(OT_TANK, OT_HUNTER, OT_VENT, OT_ORB, OT_CANNON, OT_PZAP, OT_SWEEP, OT_LAYER,
 OT_BEACON, OT_HEART, OT_SHIELD) = range(13, 24)
# the zone sprites each object type needs (tools/gfx.py)
TYPE_SPR = {OT_WARDEN: ['warden', 'core0', 'core1', 'wshot'], OT_TANK: ['tank0', 'tank1'],
            OT_HUNTER: ['hunter0', 'hunter1'], OT_VENT: ['vent', 'plume0', 'plume1'],
            OT_ORB: ['orb0', 'orb1'], OT_CANNON: ['cannon'], OT_LAYER: ['layer'],
            OT_BEACON: ['beacon0', 'beacon1'], OT_HEART: ['heart', 'core1', 'wshot'],
            OT_SHIELD: ['shield']}

def obj(w, a, t, lx, h=0, extra=0):
    w.objs.append((a, t, lx, h, extra))

# ---------------------------------------------------------------- the levels
# ---------------------------------------------------------------- dreadnought fittings
# Vertical structures (solid) and deck furniture (flat), all original pieces.

def mast(w, a, x, h, beacon=True):
    """an antenna mast: a thin post with a cross-arm near the top, and a light"""
    w.box(a, a + 2, x, x + 2, 0, h, Y, lambda hh, lx: Y if hh % 4 == 0 else R, G)
    w.box(a, a + 2, x - 4, x + 6, h - 3, h - 1, Y, R, G)
    if beacon:
        obj(w, a, OT_BEACON, x + 1, h)

def arch(w, a, x0, x1, h0, h1, thick=6):
    """a portal frame across the deck: legs at x0 and x1, a beam from h0 to h1.
    Fly between the legs under the beam, or over it."""
    leg = lambda hh, lx: Y if hh % 6 == 5 else R
    w.box(a, a + thick, x0, x0 + 6, 0, h0, Y, leg, G)
    w.box(a, a + thick, x1 - 6, x1, 0, h0, Y, leg, G)
    w.box(a, a + thick, x0, x1, h0, h1, lambda a_, lx: Y if (lx // 4 + a_) % 2 else R,
          lambda hh, lx: (R if (lx // 6 + hh) % 2 else Y), G)

def pipe_span(w, a, h, x0=0, x1=DECKW, thick=3):
    """a conduit across the deck at height h on two trestles: under it or over it"""
    w.box(a, a + thick, x0, x0 + 4, 0, h, Y, R, G)
    w.box(a, a + thick, x1 - 4, x1, 0, h, Y, R, G)
    w.box(a, a + thick, x0, x1, h, h + 3, lambda a_, lx: G if lx % 16 < 2 else Y,
          lambda hh, lx: G if lx % 16 < 2 else (Y if hh == 2 else R), G)

def stack(w, a, x, wd, h, thick=8):
    """an exhaust stack: banded sides, a dark mouth with a hot rim"""
    w.box(a, a + thick, x, x + wd, 0, h,
          lambda a_, lx: Y if (a_ in (a, a + thick - 1) or lx in (x, x + wd - 1)) else G,
          lambda hh, lx: Y if hh % 5 == 4 else R, lambda a_, hh: Y if hh % 5 == 4 else G)

def dome(w, a, x, wd, h, thick=12):
    """a turret housing: three steps, each narrower"""
    for i in range(3):
        t = thick - 4 * i
        w.box(a + 2 * i, a + 2 * i + t, x + 3 * i, x + wd - 3 * i, h * i // 3, h * (i + 1) // 3,
              lambda a_, lx: G if (a_ + lx) & 1 else Y, lambda hh, lx: R if hh % 3 else Y, G)

def container(w, a, x, wd=14, h=6, thick=6, col=R):
    """cargo pods: ribbed boxes"""
    w.box(a, a + thick, x, x + wd, 0, h, Y, lambda hh, lx: Y if lx % 4 == 0 else col,
          lambda a_, hh: Y if a_ % 3 == 0 else G)

def crane(w, a, x, reach, h=20, thick=4):
    """a deck crane: a tower at x and a boom reaching sideways at height h (overhead)"""
    w.box(a, a + thick, x, x + 4, 0, h + 3, Y, lambda hh, lx: Y if hh % 4 == 0 else R, G)
    x0, x1 = (x + 4, x + 4 + reach) if reach > 0 else (x + reach, x)
    w.box(a, a + thick, x0, x1, h, h + 3, Y, lambda hh, lx: R if (lx // 3) % 2 else Y, G)

def conning(w, a, x, wd, h, thick=20):
    """a conning tower: tiers with lit window slits"""
    win = lambda hh, lx: Y if (hh % 6 == 3 and lx % 4 < 2) else (G if hh % 6 == 5 else R)
    w.box(a, a + thick, x, x + wd, 0, h * 2 // 3, Y, win, G)
    w.box(a + 4, a + thick - 4, x + 4, x + wd - 4, h * 2 // 3, h, Y, win, G)

def bulkhead(w, a, height, gaps=(), thick=4):
    """a shutter bulkhead: vertical slats"""
    sl = lambda hh, lx: G if lx % 6 == 0 else (Y if hh % 8 == 7 else R)
    xs = sorted(set([0, DECKW] + [g[0] for g in gaps] + [g[1] for g in gaps]))
    for i in range(len(xs) - 1):
        c0, c1 = xs[i], xs[i + 1]
        hs = [(0, height)]
        for g in gaps:
            if g[0] <= c0 and c1 <= g[1]:
                nh = []
                for (p_, q) in hs:
                    if g[2] > p_:
                        nh.append((p_, min(q, g[2])))
                    if g[3] < q:
                        nh.append((max(p_, g[3]), q))
                hs = nh
        for (p_, q) in hs:
            if q > p_:
                w.box(a, a + thick, c0, c1, p_, q, Y, sl, G)

# flat furniture: painted straight onto the deck (no collision)
def decal(w, a0, a1, x0, x1, f):
    for a in range(a0, a1):
        for lx in range(x0, x1):
            c = f(a - a0, lx - x0)
            if c is not None:
                w.flat(a, lx + PX0, c)

def hangar(w, a, x, wd=40, ln=24):
    """hangar doors: two leaves with a hazard border and a seam"""
    def f(pa, px):
        if pa < 2 or pa >= ln - 2 or px < 2 or px >= wd - 2:
            return R if ((pa + px) // 3) & 1 else Y
        if px in (wd // 2 - 1, wd // 2):
            return G
        return G if pa % 6 == 0 else R
    decal(w, a, a + ln, x, x + wd, f)

def lights(w, a0, a1, x, step=6):
    """a row of landing lights along the deck"""
    for a in range(a0, a1, step):
        w.flat(a, x + PX0, Y)
        w.flat(a, x + 1 + PX0, Y)

def chevrons(w, a, x, wd=24, n=3):
    """arrows painted on the deck, pointing on"""
    def f(pa, px):
        c = abs(px - wd // 2)
        return Y if (pa - c // 2) % 6 in (0, 1) and pa < 6 * n else None
    decal(w, a, a + 6 * n + wd // 4, x, x + wd, f)

def grille(w, a, x, wd=16, ln=10):
    decal(w, a, a + ln, x, x + wd, lambda pa, px: G if pa & 1 else (Y if px in (0, wd - 1) else R))

def numeral(w, a, x, ch):
    """a big deck number (3x5 cells of 3 pixels)"""
    F = {'1': ['.#.', '##.', '.#.', '.#.', '###'], '2': ['##.', '..#', '.#.', '#..', '###'],
         '3': ['##.', '..#', '.#.', '..#', '##.'], '4': ['#.#', '#.#', '###', '..#', '..#'],
         '5': ['###', '#..', '##.', '..#', '##.'], '7': ['###', '..#', '.#.', '.#.', '.#.'],
         'Z': ['###', '..#', '.#.', '#..', '###']}
    g = F[ch]
    def f(pa, px):
        r = 4 - pa // 3
        return Y if 0 <= r < 5 and g[r][px // 3] == '#' else None
    decal(w, a, a + 15, x, x + 9, f)

def lanes(w, a0, a1, xs, height=12, style=0):
    """low walls along the deck, splitting it into lanes"""
    fr = wall_front if style == 0 else wall_front2
    for x in xs:
        w.box(a0, a1, x, x + 4, 0, height, Y, fr, G)

def X(x):
    """an old 64-wide lateral, spread over the 160 deck"""
    return int(round(x * 2.5))

def level1():
    """Zone 1 - the Rampart: a broad deck, walls, gun lines, lanes and energy cells."""
    L = 1760
    w = World(L)
    a = 40                                       # open space at the start
    deck(w, a, 1000)
    pad(w, a + 8, a + 40, 56, 104)               # the arrival pad
    a += 64
    obj(w, a + 10, OT_FUEL, 24)
    obj(w, a + 16, OT_GUN, 120)
    obj(w, a + 30, OT_GUN, 80)
    obj(w, a + 40, OT_FUEL, 140)
    obj(w, a + 44, OT_DISH, 36)
    a += 80
    stripes(w, a - 10, a - 4)
    wall(w, a, 18, [(20, 44, 0, 10), (68, 92, 0, 12), (116, 140, 0, 10)])   # three low doors
    w.zones.append((a + 12, 3))
    a += 30
    obj(w, a, OT_GUN, 14)
    obj(w, a + 4, OT_GUN, 80)
    obj(w, a + 8, OT_GUN, 146)
    obj(w, a + 30, OT_FUEL, 110)
    tower(w, a + 40, 0, 10, 16)
    tower(w, a + 40, 76, 86, 18)
    tower(w, a + 40, 150, 160, 16)
    obj(w, a + 60, OT_SILO, 40)
    obj(w, a + 66, OT_SILO, 120)
    a += 90
    stripes(w, a - 10, a - 4)
    wall(w, a, 22, [(4, 20, 6, 16), (64, 96, 0, 8), (140, 156, 6, 16)])
    a += 30
    obj(w, a + 4, OT_FUEL, 32)
    obj(w, a + 10, OT_GUN, 150)
    obj(w, a + 14, OT_DISH, 120)
    obj(w, a + 20, OT_GUN, 12)
    block(w, a + 30, 20, 40, 10)
    block(w, a + 30, 76, 96, 6)
    block(w, a + 30, 124, 144, 12)
    obj(w, a + 50, OT_ZAP, 0, 4, 10)             # barrier across the deck, h 4..10
    a += 80
    obj(w, a, OT_GUN, 20)
    obj(w, a + 4, OT_GUN, 44)
    obj(w, a + 8, OT_GUN, 116)
    obj(w, a + 12, OT_GUN, 140)
    obj(w, a + 20, OT_SILO, 12)
    obj(w, a + 24, OT_SILO, 80)
    obj(w, a + 28, OT_SILO, 148)
    obj(w, a + 40, OT_FUEL, 60)
    obj(w, a + 42, OT_FUEL, 100)
    a += 70
    w.zones.append((a - 30, 3))
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(30, 50, 13, 23), (70, 90, 0, 8), (110, 130, 13, 23)])
    a += 30
    for i in range(8):                           # a staircase of towers across
        tower(w, a + i * 14, 4 + i * 20, 14 + i * 20, 8 + i * 2)
    obj(w, a + 12, OT_GUN, 150)
    obj(w, a + 36, OT_FUEL, 8)
    obj(w, a + 50, OT_FUEL, 84)
    obj(w, a + 60, OT_DISH, 140)
    a += 130
    obj(w, a, OT_ZAP, 0, 10, 26)                 # barrier at the top: go under
    obj(w, a + 30, OT_GUN, 32)
    obj(w, a + 32, OT_GUN, 128)
    obj(w, a + 34, OT_FUEL, 10)
    obj(w, a + 36, OT_FUEL, 80)
    obj(w, a + 38, OT_FUEL, 150)
    a += 60
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(4, 20, 0, 8), (70, 90, 16, 26), (140, 156, 0, 8)])
    a += 30
    w.zones.append((a + 6, 3))
    lanes(w, a + 10, a + 90, [50, 106])          # three lanes
    obj(w, a + 20, OT_FUEL, 24)
    obj(w, a + 30, OT_GUN, 80)
    obj(w, a + 40, OT_SILO, 132)
    obj(w, a + 56, OT_GUN, 20)
    obj(w, a + 60, OT_DISH, 80)
    obj(w, a + 70, OT_FUEL, 140)
    a += 110
    obj(w, a + 10, OT_SILO, 80)
    obj(w, a + 30, OT_GUN, 30)
    obj(w, a + 34, OT_GUN, 130)
    obj(w, a + 50, OT_FUEL, 80)
    # deck ends at 1000: open space with fighters
    a = 1040
    w.zones.append((a - 60, 3))
    w.zones.append((a - 30, 1))                  # 'space' music / warning
    waves = [
        [(0, 30, 6, 0), (0, 130, 6, 1)],
        [(0, 80, 14, 2), (8, 40, 10, 0), (8, 120, 18, 1)],
        [(0, 20, 4, 0), (6, 60, 4, 0), (12, 100, 4, 1), (18, 140, 4, 1)],
        [(0, 80, 4, 2), (4, 80, 12, 2), (8, 80, 20, 3)],
        [(0, 50, 16, 1), (0, 110, 16, 0), (14, 80, 8, 2)],
        [(0, 24, 20, 0), (6, 64, 14, 1), (12, 104, 8, 0), (18, 144, 2, 1)],
    ]
    for i, wv in enumerate(waves):
        for (da, lx, h, e) in wv:
            obj(w, a + i * 90 + da, OT_FIGHTER, lx, h, e)
        if i == 2:
            obj(w, a + i * 90 + 50, OT_SAT, 80, 12)
    obj(w, a + 6 * 90 + 10, OT_SAT, 50, 6)
    w.zones.append((L - 64, 99))                 # level end
    return w

def level2():
    """Zone 2 - the Citadel: brick walls, tight doors, lanes, and the Warden at the end."""
    L = 1560
    w = World(L)
    a = 40
    deck(w, a, 1460, style=1)
    pad(w, a + 8, a + 40, 56, 104)
    a += 70
    obj(w, a, OT_GUN, 30)
    obj(w, a + 4, OT_GUN, 80)
    obj(w, a + 8, OT_GUN, 130)
    obj(w, a + 20, OT_FUEL, 80)
    a += 50
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(20, 60, 0, 12), (120, 140, 14, 26)], style=1)
    a += 26
    obj(w, a + 10, OT_SILO, 125)
    obj(w, a + 20, OT_FUEL, 25)
    obj(w, a + 34, OT_MINE, 75, 0)
    obj(w, a + 40, OT_MINE, 140, 0)
    a += 50
    wall(w, a, 26, [(10, 30, 0, 10), (100, 140, 12, 24)], style=1)
    a += 26
    obj(w, a + 6, OT_GUN, 30)
    obj(w, a + 10, OT_GUN, 150)
    obj(w, a + 20, OT_DISH, 120)
    obj(w, a + 30, OT_ZAP, 0, 0, 8)
    a += 60
    w.zones.append((a - 20, 3))
    for i in range(6):
        block(w, a + i * 18, 6 + i * 25, 26 + i * 25, 8 + (i % 3) * 4)
    obj(w, a + 20, OT_FUEL, 125)
    obj(w, a + 50, OT_FUEL, 20)
    obj(w, a + 70, OT_GUN, 75)
    a += 130
    wall(w, a, 26, [(30, 46, 0, 26), (112, 128, 0, 26)], style=1)   # two narrow slots
    a += 26
    obj(w, a + 10, OT_SILO, 25)
    obj(w, a + 14, OT_SILO, 80)
    obj(w, a + 18, OT_SILO, 135)
    obj(w, a + 30, OT_MINE, 50, 0)
    obj(w, a + 36, OT_MINE, 110, 0)
    obj(w, a + 50, OT_FUEL, 80)
    a += 70
    wall(w, a, 20, [(0, 160, 12, 20)], style=1)        # fly over the low part
    a += 30
    w.zones.append((a + 4, 3))
    lanes(w, a + 10, a + 100, [36, 76, 116], height=14, style=1)   # four lanes
    obj(w, a + 20, OT_GUN, 18)
    obj(w, a + 26, OT_FUEL, 56)
    obj(w, a + 40, OT_GUN, 96)
    obj(w, a + 50, OT_DISH, 138)
    obj(w, a + 64, OT_SILO, 56)
    obj(w, a + 80, OT_FUEL, 18)
    obj(w, a + 84, OT_GUN, 138)
    a += 120
    obj(w, a, OT_ZAP, 0, 14, 26)
    obj(w, a + 30, OT_GUN, 40)
    obj(w, a + 32, OT_GUN, 120)
    obj(w, a + 50, OT_DISH, 80)
    a += 70
    wall(w, a, 26, [(5, 40, 4, 14), (120, 155, 4, 14)], style=1)
    a += 30
    obj(w, a + 10, OT_FUEL, 50)
    obj(w, a + 12, OT_FUEL, 110)
    for i in range(6):
        tower(w, a + 30 + i * 16, 140 - i * 26, 152 - i * 26, 12 + i * 2)
    a += 140
    w.zones.append((a - 30, 3))
    obj(w, a, OT_ZAP, 0, 4, 12)
    obj(w, a + 30, OT_SILO, 80)
    obj(w, a + 34, OT_SILO, 30)
    obj(w, a + 40, OT_FUEL, 130)
    a += 60
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(50, 110, 6, 18)], style=1)
    a += 30
    # the Warden's hall: a big pad
    w.zones.append((a + 6, 3))
    pad(w, a + 20, a + 120, 0, 160)
    w.zones.append((a + 40, 2))                       # the Warden appears
    obj(w, a + 60, OT_WARDEN, 80, 12)
    w.zones.append((L - 64, 99))
    return w

def fins(w, a, xs, height, thick=2):
    """radiator fins: thin plates standing across the hull"""
    for x in xs:
        w.box(a, a + thick, x, x + 3, 0, height, Y, lambda h, lx: R if h % 3 else Y, G)

def level3():
    """Zone 3 - the Drive: radiator fins, barriers, mines over hot plating, and the
    great nozzles at the stern before open space."""
    L = 1640
    w = World(L)
    a = 40
    # the approach: a few fighters before the hull comes up
    for (da, lx, h, e) in [(0, 40, 10, 0), (10, 120, 10, 1), (30, 80, 18, 2)]:
        obj(w, a + da, OT_FIGHTER, lx, h, e)
    a = 110
    deck(w, a, 1420, style=2)
    pad(w, a + 8, a + 40, 56, 104)
    a += 60
    obj(w, a, OT_GUN, 24)
    obj(w, a + 6, OT_GUN, 136)
    obj(w, a + 20, OT_FUEL, 80)
    a += 40
    w.zones.append((a - 10, 3))
    fins(w, a, range(4, 160, 12), 10)            # low fins: fly over them
    obj(w, a + 20, OT_MINE, 50, 0)
    obj(w, a + 26, OT_MINE, 110, 0)
    a += 50
    fins(w, a, list(range(0, 60, 8)) + list(range(100, 160, 8)), 22)   # tall fins, a channel down the middle
    obj(w, a + 10, OT_FUEL, 80)
    obj(w, a + 30, OT_GUN, 70)
    obj(w, a + 34, OT_GUN, 90)
    a += 60
    obj(w, a, OT_ZAP, 0, 0, 10)                  # go over
    obj(w, a + 30, OT_ZAP, 0, 14, 26)            # go under
    obj(w, a + 50, OT_SILO, 30)
    obj(w, a + 54, OT_SILO, 130)
    obj(w, a + 60, OT_FUEL, 80)
    a += 90
    w.zones.append((a - 10, 3))
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(10, 30, 14, 24), (70, 90, 0, 10), (130, 150, 14, 24)])
    a += 30
    lanes(w, a + 10, a + 110, [38, 78, 118], height=16)
    obj(w, a + 20, OT_GUN, 20)
    obj(w, a + 26, OT_FUEL, 60)
    obj(w, a + 30, OT_GUN, 100)
    obj(w, a + 40, OT_MINE, 140, 0)
    obj(w, a + 56, OT_SILO, 60)
    obj(w, a + 64, OT_DISH, 140)
    obj(w, a + 80, OT_FUEL, 20)
    obj(w, a + 90, OT_GUN, 100)
    a += 130
    w.zones.append((a - 10, 3))
    for i in range(5):                           # heat exchangers: blocks in a zig-zag
        block(w, a + i * 20, (10, 90, 30, 110, 50)[i], (10, 90, 30, 110, 50)[i] + 24, 10 + i * 2)
    obj(w, a + 10, OT_GUN, 140)
    obj(w, a + 50, OT_FUEL, 140)
    obj(w, a + 70, OT_GUN, 20)
    a += 120
    obj(w, a, OT_ZAP, 0, 6, 16)
    obj(w, a + 20, OT_MINE, 40, 0)
    obj(w, a + 24, OT_MINE, 80, 0)
    obj(w, a + 28, OT_MINE, 120, 0)
    obj(w, a + 50, OT_FUEL, 80)
    a += 70
    w.zones.append((a - 10, 3))
    fins(w, a, range(2, 160, 10), 14)
    fins(w, a + 20, range(7, 160, 10), 14)
    obj(w, a + 40, OT_SILO, 40)
    obj(w, a + 44, OT_SILO, 80)
    obj(w, a + 48, OT_SILO, 120)
    a += 80
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(60, 100, 6, 18)])
    a += 30
    w.zones.append((a + 4, 3))
    # the nozzles: four great towers at the stern, one way between each
    for i, x in enumerate((0, 44, 88, 132)):
        tower(w, a + 40, x, x + 28, 22 + (i & 1) * 4, thick=16)
    obj(w, a + 10, OT_GUN, 36)
    obj(w, a + 14, OT_GUN, 124)
    obj(w, a + 20, OT_FUEL, 80)
    # off the stern into space: a last wave
    a = 1460
    w.zones.append((a - 20, 1))
    for (da, lx, h, e) in [(0, 30, 8, 0), (0, 130, 8, 1), (12, 80, 16, 2), (24, 50, 4, 3), (24, 110, 20, 3)]:
        obj(w, a + da, OT_FIGHTER, lx, h, e)
    obj(w, a + 50, OT_SAT, 80, 10)
    w.zones.append((L - 64, 99))
    return w

def gantry(w, a0, a1, x0, x1):
    deck(w, a0, a1, style=4, xs=x0, xe=x1)

def level4():
    """Zone 4 - the Gantry: the command section's red hull, then catwalks hung over
    open space, a zig-zag run, and the bridge tower with one window to fly through."""
    L = 1600
    w = World(L)
    a = 40
    deck(w, a, 330, style=3)
    pad(w, a + 8, a + 40, 56, 104)
    a += 64
    obj(w, a, OT_GUN, 30)
    obj(w, a + 4, OT_GUN, 130)
    obj(w, a + 16, OT_FUEL, 80)
    obj(w, a + 30, OT_DISH, 20)
    obj(w, a + 34, OT_DISH, 140)
    a += 60
    stripes(w, a - 10, a - 4)
    wall(w, a, 24, [(10, 40, 12, 22), (65, 95, 0, 10), (120, 150, 12, 22)])
    a += 30
    w.zones.append((a + 4, 3))
    obj(w, a + 10, OT_SILO, 30)
    obj(w, a + 14, OT_SILO, 130)
    obj(w, a + 24, OT_FUEL, 80)
    obj(w, a + 40, OT_ZAP, 0, 0, 8)
    obj(w, a + 60, OT_MINE, 60, 0)
    obj(w, a + 66, OT_MINE, 100, 0)
    # off the hull's edge: three catwalks over open space
    a = 330
    for (x0, x1) in ((0, 40), (60, 100), (120, 160)):
        gantry(w, a, a + 300, x0, x1)
    w.zones.append((a + 10, 3))
    obj(w, a + 30, OT_GUN, 20)
    obj(w, a + 34, OT_GUN, 140)
    obj(w, a + 40, OT_FIGHTER, 50, 10, 0)
    obj(w, a + 46, OT_FIGHTER, 110, 10, 1)
    obj(w, a + 70, OT_FUEL, 80)
    obj(w, a + 90, OT_ZAP, 0, 10, 26)
    obj(w, a + 110, OT_SILO, 20)
    obj(w, a + 114, OT_SILO, 80)
    obj(w, a + 118, OT_SILO, 140)
    obj(w, a + 140, OT_FIGHTER, 50, 16, 2)
    obj(w, a + 150, OT_FIGHTER, 110, 6, 3)
    obj(w, a + 170, OT_FUEL, 20)
    obj(w, a + 174, OT_GUN, 80)
    obj(w, a + 178, OT_FUEL, 140)
    for i, x in enumerate((0, 60, 120)):          # gate posts on the catwalks
        tower(w, a + 200 + i * 20, x, x + 8, 16)
        tower(w, a + 200 + i * 20, x + 32, x + 40, 16)
    obj(w, a + 260, OT_MINE, 40, 0)
    obj(w, a + 266, OT_MINE, 120, 0)
    # back onto the hull: blocks and lanes
    a = 630
    deck(w, a, 980, style=3)
    w.zones.append((a + 10, 3))
    obj(w, a + 20, OT_FUEL, 80)
    for i in range(4):
        x = (14, 110, 40, 84)[i]
        block(w, a + 40 + i * 22, x, x + 30, 8 + i * 3)
    obj(w, a + 50, OT_GUN, 150)
    obj(w, a + 90, OT_GUN, 10)
    a += 140
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(0, 24, 0, 12), (136, 160, 14, 26)])
    a += 30
    w.zones.append((a + 4, 3))
    lanes(w, a + 10, a + 110, [36, 76, 116], height=14)
    obj(w, a + 20, OT_DISH, 18)
    obj(w, a + 24, OT_GUN, 56)
    obj(w, a + 40, OT_FUEL, 96)
    obj(w, a + 50, OT_SILO, 138)
    obj(w, a + 70, OT_GUN, 18)
    obj(w, a + 80, OT_FUEL, 138)
    obj(w, a + 94, OT_GUN, 96)
    # the zig-zag catwalk
    a = 980
    w.zones.append((a, 3))
    zz = (60, 20, 60, 110, 70, 60)
    for i, x in enumerate(zz):
        gantry(w, a + i * 40, a + i * 40 + 44, x, x + 40)
        if i % 2:
            obj(w, a + i * 40 + 20, (OT_GUN, OT_FUEL, OT_SILO, OT_FUEL)[i // 2], x + 20)
        else:
            obj(w, a + i * 40 + 20, OT_FIGHTER, (x + 80) % 160, 12, i & 3)
    # the bridge
    a = 1220
    deck(w, a, 1540, style=3)
    w.zones.append((a + 10, 3))
    obj(w, a + 20, OT_FUEL, 80)
    obj(w, a + 40, OT_GUN, 20)
    obj(w, a + 44, OT_GUN, 140)
    obj(w, a + 60, OT_ZAP, 0, 4, 12)
    obj(w, a + 80, OT_SILO, 50)
    obj(w, a + 84, OT_SILO, 110)
    obj(w, a + 100, OT_DISH, 20)
    obj(w, a + 102, OT_DISH, 140)
    obj(w, a + 110, OT_FUEL, 80)
    a += 140
    stripes(w, a - 10, a - 4)
    w.zones.append((a - 20, 3))
    wall(w, a, 26, [(64, 96, 8, 18)], thick=20)    # the bridge: one window
    a += 20
    for i, x in enumerate((10, 130)):
        tower(w, a + 20, x, x + 20, 22 + i * 2, thick=10)
    obj(w, a + 30, OT_FUEL, 80)
    obj(w, a + 50, OT_GUN, 60)
    obj(w, a + 54, OT_GUN, 100)
    obj(w, a + 80, OT_SAT, 80, 12)
    w.zones.append((L - 64, 99))
    return w

def level5():
    """Zone 5 - the Reactor: the dreadnought's heart.  Containment rings with pulse
    barriers, coolant towers, a vent field, the shielding wall, radiator lanes, and the
    Heart itself in its cage of spinning plates"""
    L = 1560
    w = World(L)
    a = 40
    deck(w, a, 1480, style=5)
    pad(w, a + 8, a + 40, 56, 104)
    a += 70
    obj(w, a, OT_GUN, 30)
    obj(w, a + 4, OT_GUN, 130)
    obj(w, a + 14, OT_FUEL, 80)
    obj(w, a + 30, OT_SILO, 20)
    obj(w, a + 34, OT_SILO, 140)
    a += 60
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(0, 30, 14, 26), (65, 95, 0, 12), (130, 160, 14, 26)], style=1)
    a += 30
    w.zones.append((a + 4, 3))
    obj(w, a + 16, OT_FUEL, 30)
    obj(w, a + 20, OT_GUN, 130)
    # the containment rings: portal frames, a pulse barrier under each beam
    a = 300
    for i in range(3):
        aa = a + i * 40
        arch(w, aa, 10, 150, 14, 19)
        if i != 1:
            obj(w, aa + 2, OT_PZAP, 0, 0, 14)
    obj(w, a + 20, OT_FUEL, 80)
    obj(w, a + 60, OT_DISH, 40)
    obj(w, a + 100, OT_GUN, 120)
    a = 440
    w.zones.append((a, 3))
    obj(w, a + 20, OT_SILO, 50)
    obj(w, a + 24, OT_SILO, 110)
    a += 40
    stripes(w, a - 10, a - 4)
    wall(w, a, 22, [(20, 140, 12, 22)], style=1)     # over the low part only
    a += 30
    obj(w, a + 10, OT_FUEL, 80)
    obj(w, a + 30, OT_MINE, 40, 0)
    obj(w, a + 36, OT_MINE, 120, 0)
    # the shielding wall: two slots, thick
    a = 640
    w.zones.append((a - 30, 3))
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(28, 44, 4, 16), (116, 132, 10, 22)], thick=12, style=1)
    a += 12
    obj(w, a + 20, OT_FUEL, 36)
    obj(w, a + 22, OT_FUEL, 124)
    # radiator lanes
    a = 720
    w.zones.append((a, 3))
    for i in range(5):
        fins(w, a + 10 + i * 14, [28, 60, 96, 128], 10 + (i % 2) * 6)
    obj(w, a + 30, OT_GUN, 80)
    obj(w, a + 60, OT_GUN, 10)
    obj(w, a + 64, OT_GUN, 150)
    a = 840
    lanes(w, a, a + 90, [40, 80, 120], height=14, style=1)
    obj(w, a + 20, OT_FUEL, 20)
    obj(w, a + 40, OT_SILO, 100)
    obj(w, a + 60, OT_FUEL, 140)
    obj(w, a + 70, OT_GUN, 60)
    a = 960
    w.zones.append((a, 3))
    for i in range(5):
        x = (20, 104, 62, 10, 120)[i]
        block(w, a + 10 + i * 20, x, x + 30, 8 + (i % 3) * 5)
    obj(w, a + 40, OT_FUEL, 80)
    a = 1100
    stripes(w, a - 10, a - 4)
    wall(w, a, 26, [(56, 104, 6, 20)], thick=8, style=1)
    a += 8
    w.zones.append((a + 10, 3))
    obj(w, a + 20, OT_FUEL, 40)
    obj(w, a + 24, OT_FUEL, 120)
    obj(w, a + 40, OT_GUN, 80)
    # the Heart's chamber
    a = 1200
    w.zones.append((a + 4, 3))
    pad(w, a + 30, a + 190, 0, 160)
    ha = a + 120
    w.zones.append((ha - 18, 4))                      # the Heart: the scroll stops
    obj(w, ha, OT_HEART, 80, 8)
    for k in range(4):
        obj(w, ha, OT_SHIELD, 80, 8, k)
    w.zones.append((L - 64, 99))
    return w

# ---------------------------------------------------------------- fittings and new hands
# Each zone's builder lays out its walls and guns; these add the dreadnought's
# furniture and the newer enemies in the stretches between.

def edge_lights(w, a0, a1):
    lights(w, a0, a1, 7)
    lights(w, a0, a1, DECKW - 9)

def extra1(w):
    """the Rampart: masts, a portal frame, cargo, a crane, hangar doors, crawlers,
    pulse barriers; hunters and a mine-layer out in open space"""
    edge_lights(w, 46, 1000)
    numeral(w, 84, 22, '1')
    chevrons(w, 84, 68)
    arch(w, 160, 20, 140, 14, 20)
    mast(w, 318, 12, 22)
    mast(w, 318, 146, 22)
    container(w, 392, 24)
    container(w, 392, 42, col=G)
    container(w, 396, 120)
    obj(w, 402, OT_TANK, 90, 0, 16)
    crane(w, 652, 146, -54, 18)
    hangar(w, 716, 60)
    obj(w, 730, OT_PZAP, 0, 0, 10)
    pipe_span(w, 836, 12)
    dome(w, 906, 66, 28, 15)
    obj(w, 912, OT_TANK, 26, 0, 16)
    obj(w, 916, OT_TANK, 134, 0, 16)
    container(w, 942, 20)
    container(w, 942, 126, col=G)
    mast(w, 962, 40, 20)
    mast(w, 962, 118, 20)
    grille(w, 980, 72)
    for (a, lx, h) in [(1076, 80, 12), (1100, 40, 6), (1104, 120, 18)]:
        obj(w, a, OT_HUNTER, lx, h)
    obj(w, 1150, OT_LAYER, 80, 12)
    for (a, lx, h) in [(1340, 30, 8), (1350, 130, 16), (1372, 80, 4)]:
        obj(w, a, OT_HUNTER, lx, h)

def extra2(w):
    """the Citadel: shutter bulkheads, turret domes, stacks, a conning tower, twin
    cannons, sentries and sweepers"""
    edge_lights(w, 46, 1460)
    numeral(w, 84, 22, '2')
    chevrons(w, 84, 116)
    bulkhead(w, 176, 24, [(60, 100, 0, 14)])
    dome(w, 426, 18, 28, 14)
    dome(w, 426, 114, 28, 14)
    obj(w, 470, OT_CANNON, 80)
    stack(w, 562, 8, 14, 20)
    stack(w, 562, 138, 14, 20)
    obj(w, 576, OT_SWEEP, 0, 10, 16)
    obj(w, 712, OT_ORB, 80, 12, 12)
    conning(w, 780, 58, 44, 24, thick=16)
    obj(w, 950, OT_CANNON, 20)
    obj(w, 956, OT_CANNON, 140)
    pipe_span(w, 1012, 14)
    stack(w, 1030, 64, 32, 10, thick=10)
    obj(w, 1050, OT_ORB, 40, 14, 14)
    obj(w, 1062, OT_ORB, 120, 10, 10)
    mast(w, 1074, 6, 22, beacon=False)
    mast(w, 1074, 152, 22, beacon=False)

def extra3(w):
    """the Drive: plasma vents, stacks, conduit spans, sweepers; a vent field, a
    mine-layer and hunters past the nozzles"""
    edge_lights(w, 116, 1420)
    numeral(w, 152, 22, '3')
    obj(w, 438, OT_VENT, 80, 0, 18)
    pipe_span(w, 426, 10)
    stack(w, 668, 20, 12, 22)
    stack(w, 668, 128, 12, 22)
    obj(w, 838, OT_VENT, 80, 0, 22)
    obj(w, 860, OT_SWEEP, 0, 10, 16)
    # the vent field
    for i, (da, lx) in enumerate([(0, 40), (18, 120), (36, 80), (54, 30), (72, 130)]):
        obj(w, 970 + da, OT_VENT, lx, 0, 16 + (i % 3) * 4)
    grille(w, 1050, 20, 24, 12)
    grille(w, 1050, 116, 24, 12)
    obj(w, 1060, OT_LAYER, 80, 14)
    stack(w, 1110, 10, 16, 24)
    stack(w, 1110, 134, 16, 24)
    for (a, lx, h) in [(1140, 60, 10), (1150, 100, 16), (1164, 80, 4)]:
        obj(w, a, OT_HUNTER, lx, h)
    pipe_span(w, 1190, 16)
    obj(w, 1230, OT_SWEEP, 0, 10, 16)
    dome(w, 1270, 66, 28, 15)
    obj(w, 1276, OT_VENT, 24, 0, 22)
    obj(w, 1280, OT_VENT, 136, 0, 22)
    container(w, 1320, 30)
    container(w, 1320, 116, col=G)
    mast(w, 1360, 40, 22)
    mast(w, 1360, 118, 22)
    obj(w, 1390, OT_PZAP, 0, 0, 14)

def extra4(w):
    """the Gantry: a portal frame, masts on the catwalks, a crane, sentries over the
    gaps, hunters, a mine-layer over the zig-zag, pulse barriers"""
    edge_lights(w, 46, 330)
    edge_lights(w, 630, 980)
    edge_lights(w, 1220, 1540)
    numeral(w, 84, 22, '4')
    chevrons(w, 84, 116)
    arch(w, 180, 10, 150, 16, 22)
    hangar(w, 270, 60)
    mast(w, 300, 4, 22)
    mast(w, 300, 154, 22)
    obj(w, 290, OT_TANK, 80, 0, 30)
    obj(w, 346, OT_ORB, 50, 0, 12)
    obj(w, 352, OT_ORB, 110, 0, 14)
    obj(w, 612, OT_HUNTER, 50, 10)
    obj(w, 622, OT_HUNTER, 110, 14)
    crane(w, 784, 150, -60, 18)
    obj(w, 930, OT_PZAP, 0, 0, 12)
    obj(w, 948, OT_TANK, 40, 0, 24)
    obj(w, 952, OT_TANK, 120, 0, 24)
    container(w, 970, 64)
    obj(w, 1000, OT_LAYER, 80, 14)
    obj(w, 1040, OT_ORB, 100, 0, 10)
    obj(w, 1130, OT_HUNTER, 40, 12)
    obj(w, 1170, OT_ORB, 40, 0, 12)

def extra5(w):
    """the Reactor: coolant towers, a dome, a crane, a vent field, sentries, sweepers,
    pulse barriers and hunters"""
    edge_lights(w, 46, 1200)
    numeral(w, 84, 22, '5')
    chevrons(w, 84, 116)
    stack(w, 250, 8, 16, 24)
    stack(w, 250, 136, 16, 24)
    mast(w, 270, 40, 20, beacon=False)
    mast(w, 270, 118, 20, beacon=False)
    obj(w, 286, OT_ORB, 40, 0, 10)
    obj(w, 290, OT_ORB, 120, 0, 10)
    obj(w, 410, OT_ORB, 80, 18, 18)
    # the vent field
    for i, (da, lx) in enumerate([(0, 30), (20, 130), (40, 80), (60, 50)]):
        obj(w, 516 + da, OT_VENT, lx, 0, 16 + (i % 3) * 4)
    obj(w, 600, OT_HUNTER, 40, 10)
    obj(w, 606, OT_HUNTER, 120, 14)
    container(w, 690, 20)
    container(w, 690, 124, col=G)
    obj(w, 700, OT_PZAP, 0, 0, 10)
    obj(w, 812, OT_SWEEP, 0, 10, 16)
    for (a, lx, h) in [(830, 80, 12), (840, 40, 6), (846, 120, 18)]:
        obj(w, a, OT_HUNTER, lx, h)
    dome(w, 940, 66, 28, 15)
    obj(w, 948, OT_ORB, 30, 0, 12)
    obj(w, 952, OT_ORB, 130, 0, 14)
    crane(w, 1070, 150, -60, 20)
    obj(w, 1082, OT_VENT, 80, 0, 20)
    obj(w, 1150, OT_PZAP, 0, 0, 12)
    obj(w, 1170, OT_HUNTER, 50, 8)
    obj(w, 1176, OT_HUNTER, 110, 16)
    mast(w, 1210, 6, 22, beacon=False)
    mast(w, 1210, 152, 22, beacon=False)
    stack(w, 1222, 0, 12, 26, thick=6)
    stack(w, 1222, 148, 12, 26, thick=6)

def _with(base, ext):
    def f():
        w = base()
        ext(w)
        return w
    f.__doc__ = base.__doc__
    return f

SCHOOL = 288                      # the flight school's length: Zone 1 starts this much later
SCHOOL_END = 40 + SCHOOL - 8      # its last checkpoint (where the attract demo starts)

def school(w):
    """the flight school before the Rampart: a quiet stretch of deck where each thing
    comes alone, with a tip (zone events 10 on, shown the first time round only)"""
    w.shift(SCHOOL)
    # the Rampart's deck now starts at the school's start: one deck, no seam
    for i, b in enumerate(w.boxes):
        if b[0] == 40 + SCHOOL and b[5] == 0 and b[4] < 0:
            w.boxes[i] = (40,) + b[1:]
            break
    else:
        raise AssertionError('no deck at the start of Zone 1')
    w.decks = [((40,) + k[1:]) if k[0] == 40 + SCHOOL else k for k in w.decks]
    edge_lights(w, 46, 40 + SCHOOL)
    pad(w, 48, 80, 56, 104)
    # 1: energy cells, low on the deck, in line ahead: aim once, hold fire
    w.zones.append((106, 10))
    for a in (136, 146, 156):
        obj(w, a, OT_FUEL, 80)
    # 2: a low wall right across
    w.zones.append((158, 11))
    stripes(w, 184, 190)
    wall(w, 194, 10)
    w.zones.append((206, 12))
    # 3: a wall with one wide door at the bottom
    w.zones.append((222, 13))
    stripes(w, 232, 238)
    wall(w, 242, 22, [(48, 112, 0, 12)])
    lights(w, 216, 240, 46, 4)
    lights(w, 216, 240, 112, 4)
    # 4: one gun (it opens fire about 40 rows off), then the Rampart proper
    w.zones.append((256, 14))
    obj(w, 312, OT_GUN, 80)
    w.zones.append((SCHOOL_END, 3))

LEVELS = [_with(_with(level1, extra1), school), _with(level2, extra2), _with(level3, extra3), _with(level4, extra4),
          _with(level5, extra5)]

# ---------------------------------------------------------------- encoding
RB = PW // 4                      # bytes a row

def pack(row):
    """512 pixels -> 128 bytes"""
    r = row.reshape(RB, 4).astype(np.int32)
    return ((r[:, 0] << 6) | (r[:, 1] << 4) | (r[:, 2] << 2) | r[:, 3]).astype(np.uint8)

SPACE = 0xAA
DEC_LO, DEC_N = 8, 60     # the only bytes of a row that ever hold anything (video.asm)
KS = (1, 2, 3, 4, 8, 16, 32, 48)

def shiftl2(b):
    """V1 = the row shifted left 2 pixels"""
    o = np.empty_like(b)
    nxt = np.append(b[1:], SPACE)
    o[:] = ((b.astype(np.int32) << 4) & 0xF0) | (nxt >> 4)
    return o

def predict(ring0, ring1, r, mode, k):
    """modes: 0 exact R0[r-k]; 1 R1[r-k] (left 2); 2 R1[r-k] one byte right (right 2);
              3 R0 one byte left (left 4); 4 R0 one byte right (right 4)"""
    s0 = ring0[(r - k) & 63]
    s1 = ring1[(r - k) & 63]
    if mode == 0:
        return s0.copy()
    if mode == 1:
        return s1.copy()
    if mode == 2:
        return np.concatenate(([SPACE], s1[:-1])).astype(np.uint8)
    if mode == 3:
        return np.concatenate((s0[1:], [SPACE])).astype(np.uint8)
    return np.concatenate(([SPACE], s0[:-1])).astype(np.uint8)

NPRED = 5 * len(KS)

def all_preds(ring0, ring1, r):
    """every predictor's row, DEC window only: array (NPRED, DEC_N)"""
    out = np.empty((NPRED, DEC_N), dtype=np.uint8)
    for pb in range(NPRED):
        out[pb] = predict(ring0, ring1, r, pb >> 3, KS[pb & 7])[DEC_LO:DEC_LO + DEC_N]
    return out

def runlen(eq):
    """eq: bool (..., N) -> length of the True run starting at each position"""
    L = np.zeros(eq.shape[:-1] + (eq.shape[-1] + 1,), dtype=np.int32)
    for i in range(eq.shape[-1] - 1, -1, -1):
        L[..., i] = np.where(eq[..., i], L[..., i + 1] + 1, 0)
    return L[..., :-1]

def patches(prow, row, cbest, cq, frun):
    """patches over the DEC window (positions relative to DEC_LO):
       0x00+p len data (literal), 0x40+p len pred (copy from another predictor),
       0x80+p len val (fill), 0xFF end.  Cheapest cover by dynamic programming."""
    N = DEC_N
    INF = 1 << 30
    d0 = [INF] * (N + 1)        # not in a literal
    d1 = [INF] * (N + 1)        # in a literal
    b0 = [None] * (N + 1)
    b1 = [None] * (N + 1)
    d0[0] = 0
    eq = prow == row
    for i in range(N):
        # leave a literal for free
        if d1[i] < d0[i]:
            d0[i] = d1[i]; b0[i] = ('end', i)
        c = d0[i]
        if c < INF:
            if eq[i] and c < d0[i + 1]:
                d0[i + 1] = c; b0[i + 1] = ('eq', i)
            if c + 3 < d1[i + 1]:
                d1[i + 1] = c + 3; b1[i + 1] = ('lit0', i)
            L = int(frun[i])
            if L >= 2 and c + 3 < d0[i + L]:
                d0[i + L] = c + 3; b0[i + L] = ('fill', i)
            L = int(cbest[i])
            if L >= 3 and c + 3 < d0[i + L]:
                d0[i + L] = c + 3; b0[i + L] = ('copy', i)
        c = d1[i]
        if c < INF and c + 1 < d1[i + 1]:
            d1[i + 1] = c + 1; b1[i + 1] = ('lit', i)
    if d1[N] < d0[N]:
        d0[N] = d1[N]; b0[N] = ('end', N)
    # walk back
    ops = []
    i, st = N, 0
    lit_end = None
    while i > 0 or st == 1:
        if st == 0:
            t, j = b0[i]
            if t == 'end':
                st = 1; lit_end = i
                continue
            if t == 'eq':
                i = j; continue
            if t == 'fill':
                ops.append(bytes([0x80 + j, i - j, int(row[j])])); i = j; continue
            if t == 'copy':
                ops.append(bytes([0x40 + j, i - j, int(cq[j])])); i = j; continue
        else:
            t, j = b1[i]
            if t == 'lit0':
                ops.append(bytes([j, lit_end - j]) + bytes(int(x) for x in row[j:lit_end]))
                i = j; st = 0; continue
            i = j; continue
    ops.reverse()
    return b''.join(ops) + b'\xff'

def encode(P):
    """per row: [pred] patches.. $FF, or a run [$40 + n-1][pred] of n rows with no patches"""
    ring0 = np.full((64, RB), SPACE, dtype=np.uint8)
    ring1 = np.full((64, RB), SPACE, dtype=np.uint8)
    rows = []          # (pred byte, patch bytes)
    last = None
    for r in range(P.shape[0]):
        full = pack(P[r])
        row = full[DEC_LO:DEC_LO + DEC_N]
        pr = all_preds(ring0, ring1, r)
        eq = pr == row[None, :]
        L = runlen(eq)                       # (NPRED, N)
        cq = L.argmax(axis=0)
        cbest = L[cq, np.arange(DEC_N)]
        same = np.append(row[1:] == row[:-1], False)
        frun = runlen(same[None, :])[0] + 1
        score = eq.sum(axis=1)
        order = list(np.argsort(-score, kind='stable')[:6])
        if last is not None and last not in order:
            order.insert(0, last)
        best = None
        for pb in order:
            p = patches(pr[pb], row, cbest, cq, frun)
            if best is None or len(p) < len(best[1]) or (len(p) == len(best[1]) and pb == last):
                best = (int(pb), p)
        rows.append(best)
        last = best[0]
        ring0[r & 63] = full
        ring1[r & 63] = shiftl2(full)
    out = []
    i = 0
    while i < len(rows):
        pb, p = rows[i]
        if p == b'\xff':
            j = i
            while j < len(rows) and rows[j] == (pb, b'\xff') and j - i < 64:
                j += 1
            if j - i >= 2:
                out.append(bytes([0x40 + j - i - 1, pb]))
                i = j
                continue
        out.append(bytes([pb]) + p)
        i += 1
    return out, None

WRAP = 0xFE                       # at a row's start: the rows go on in the second segment

def decode_check(enc, P):
    """run the decoder exactly as the Z80 does and compare"""
    ring0 = np.full((64, RB), SPACE, dtype=np.uint8)
    ring1 = np.full((64, RB), SPACE, dtype=np.uint8)
    data = b''.join(enc)
    i = 0
    rep = 0
    pb = 0
    for r in range(P.shape[0]):
        if rep:
            rep -= 1
            row = predict(ring0, ring1, r, pb >> 3, KS[pb & 7])
        else:
            t = data[i]
            if t >= 0x40:
                rep = t - 0x40
                pb = data[i + 1]
                i += 2
                row = predict(ring0, ring1, r, pb >> 3, KS[pb & 7])
            else:
                pb = t
                i += 1
                row = predict(ring0, ring1, r, pb >> 3, KS[pb & 7])
                while data[i] != 0xFF:
                    t = data[i]
                    op, pos = t >> 6, (t & 0x3F) + DEC_LO
                    if op == 2:
                        n, v = data[i + 1], data[i + 2]
                        row[pos:pos + n] = v
                        i += 3
                    elif op == 1:
                        n, q = data[i + 1], data[i + 2]
                        src = predict(ring0, ring1, r, q >> 3, KS[q & 7])
                        row[pos:pos + n] = src[pos:pos + n]
                        i += 3
                    else:
                        n = data[i + 1]
                        row[pos:pos + n] = list(data[i + 2:i + 2 + n])
                        i += 2 + n
                i += 1
        assert (row == pack(P[r])).all(), 'decode mismatch at row %d' % r
        ring0[r & 63] = row
        ring1[r & 63] = shiftl2(row)

# ---------------------------------------------------------------- preview
PAL = [(0x18, 0xE0, 0x18), (0xF0, 0xF0, 0x60), (0x18, 0x18, 0xE8), (0xE8, 0x20, 0x20)]

def screen_at(P, s, cam=0):
    img = np.full((64, 128), B, dtype=np.uint8)
    for y in range(6, 64):
        k = 63 - y
        r = s + k
        if r >= P.shape[0]:
            continue
        st = 116 - 2 * k + cam
        img[y] = P[r, st:st + 128]
    return img

def save_png(img, path, scale=4):
    from PIL import Image
    pal = np.array(PAL, dtype=np.uint8)
    rgb = pal[img]
    im = Image.fromarray(rgb).resize((img.shape[1] * scale * 2 // 2 * 2 // 2 * 1, img.shape[0] * scale * 3 // 2), Image.NEAREST)
    im = Image.fromarray(rgb).resize((img.shape[1] * 2 * scale // 2, img.shape[0] * 3 * scale // 2), Image.NEAREST)
    im.save(path)

# ---------------------------------------------------------------- output
ZBASE = 0x4000            # a zone's rows load into DOS RAM bank 1 here (10K)
ZMAX = 0x2800
ZHDR = 0xE000             # ... and its header and tables into main RAM here (4K)
ZHMAX = 0x1000

def zone_file(w, enc, stamp):
    """sectors for ZHDR: header (stamp, rows, len, solid, objs, zones, decks, header sectors,
    row sectors, second segment) and the tables, then the rows that don't fit in the bank;
    then sectors for ZBASE: the rows"""
    solid = b''
    for (a0, a1, x0, x1, h0, h1) in sorted(w.solid):
        solid += bytes([a0 & 255, a0 >> 8, a1 & 255, a1 >> 8, x0, x1, max(h0, 0), h1])
    solid += b'\xff\xff'
    decks = b''
    for (a0, a1, x0, x1) in sorted(w.decks):
        decks += bytes([a0 & 255, a0 >> 8, a1 & 255, a1 >> 8, x0, x1])
    decks += b'\xff\xff'
    objs = b''
    for (a, t, lx, h, ex) in sorted(w.objs):
        objs += bytes([a & 255, a >> 8, t, lx, h, ex])
    objs += b'\xff\xff'
    zones = b''
    for (a, z) in sorted(w.zones):
        zones += bytes([a & 255, a >> 8, z])
    zones += b'\xff\xff'
    parts = [solid, objs, zones, decks]
    addr = ZHDR + 22
    ptrs = []
    for p in parts:
        ptrs.append(addr)
        addr += len(p)
    seg2 = addr
    # the rows: into the bank while they fit, then a WRAP and on after the tables
    data = b''
    rest = b''
    i = 0
    while i < len(enc) and len(data) + len(enc[i]) + 1 <= ZMAX:
        data += enc[i]
        i += 1
    if i < len(enc):
        data += bytes([WRAP])
        rest = b''.join(enc[i:])
    hsize = addr - ZHDR + len(rest)
    assert hsize <= ZHMAX, 'zone tables and overflow too big: %d bytes' % hsize
    hs = (hsize + 511) // 512
    rs = (len(data) + 511) // 512
    # the zone's own sprites
    import gfx
    names = set()
    for (a, t, lx, h, ex) in w.objs:
        names.update(TYPE_SPR.get(t, []))
    spr = gfx.zone_blob(names)
    ss = (len(spr) + 511) // 512
    hdr = [stamp, ZBASE, w.P.shape[0], ptrs[0], ptrs[1], ptrs[2], ptrs[3], hs, rs, seg2, ss]
    head = b''.join(bytes([v & 255, v >> 8]) for v in hdr) + b''.join(parts) + rest
    head += bytes(hs * 512 - len(head))
    spr += bytes(ss * 512 - len(spr))
    w.spr_bytes = len(spr)
    return head + spr + data + bytes(rs * 512 - len(data)), hsize, len(data)

def main():
    import zlib
    total = 0
    files = []
    for n, fn in enumerate(LEVELS):
        w = fn()
        w.draw()
        nz = np.nonzero((w.P != B).any(axis=0))[0]
        assert nz.min() // 4 > DEC_LO and nz.max() // 4 < DEC_LO + DEC_N, 'level %d leaves bytes %d-%d' % (n + 1, DEC_LO, DEC_LO + DEC_N - 1)
        enc, _ = encode(w.P)
        decode_check(enc, w.P)
        data = b''.join(enc)
        total += len(data)
        nrows = w.P.shape[0]
        print('level %d: %d rows, %d bytes (%.1f/row), %d solids, %d objects' % (
            n + 1, nrows, len(data), len(data) / nrows, len(w.solid), len(w.objs)))
        if '--preview' in sys.argv:
            for s in (0, 60, 150, 260, 400, 600, 900, 1100):
                if s + 64 < w.P.shape[0]:
                    for cam in (0, 48, 96):
                        save_png(screen_at(w.P, s, cam), os.path.join(ROOT, 'build', 'pv%d_%04d_%02d.png' % (n + 1, s, cam)))
        files.append((w, enc))
    stamp = zlib.crc32(b''.join(b''.join(e) for (_, e) in files)) & 0xFFFF
    for n, (w, enc) in enumerate(files):
        z, hsize, rsize = zone_file(w, enc, stamp)
        open(os.path.join(ROOT, 'build', 'ZAXISZ%d.DAT' % (n + 1)), 'wb').write(z)
        print('ZAXISZ%d.DAT %d bytes (tables+overflow %d of %d, rows %d of %d, sprites %d)' % (n + 1, len(z), hsize, ZHMAX, rsize, ZMAX, w.spr_bytes))
    print('total level data %d bytes' % total)
    open(os.path.join(GEN, 'world.asm'), 'w').write(
        '; generated by tools/world.py - do not edit\nZONE_STAMP equ $%04X\nNLEVELS equ %d\nSCHOOL_END equ %d\n' % (stamp, len(files), SCHOOL_END))

if __name__ == '__main__':
    main()
