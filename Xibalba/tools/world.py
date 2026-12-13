#!/usr/bin/env python3
"""XIBALBA world builder -> build/gen/world.asm, build/world.txt, build/preview_world.png

One long jungle trail of 256 flip screens that comes back round to the start,
with a tunnel under it.  Walking off a tunnel screen moves three screens along,
so the tunnels are shortcuts - if a brick wall isn't in the way.

Treasures lie in clusters; a through tunnel runs under most of the empty
stretches between them, and false tunnels end at walls.

Room record (about 10 bytes):
  b0      bit 0 vine, 1-3 decor seed, 4-5 trees, 6 a carving follows at the end
  b1      bits 0-2 floor shape, 3-5 objects, 6-7 decorations
  b2      bits 0-4 ladder column (0 = none), 5-6 tunnel walls
  walls   column each
  objects type | level << 7, x, param
  decor   column | kind << 5 (kind: index in DEC_KINDS)
  carving id | colour << 4, x, row
"""
import os, random, sys

# floor cell types
AIR, SOLID, WATER, TAR, SWAMP, LADTOP, BRIDGE, CRUMB = 0, 1, 2, 3, 4, 5, 6, 7
WALKABLE = (SOLID, LADTOP, BRIDGE, CRUMB)
HAZ = (WATER, TAR, SWAMP)
# object types
O_LOG, O_FIRE, O_COBRA, O_CROC, O_SHIFT, O_SCORP, O_BAT, O_SPIDER, O_EEL, O_TREAS = range(1, 11)
O_BOULDER, O_FROG, O_DROP, O_DART, O_CRUMB, O_FRUIT = range(11, 17)
MURALS = ['sun', 'serpent', 'pyramid', 'glyphs', 'mask', 'spiral', 'column']
MURAL_SIZE = {'sun': (16, 11), 'serpent': (24, 8), 'pyramid': (24, 11), 'glyphs': (24, 7),
              'mask': (16, 12), 'spiral': (16, 11), 'column': (8, 12)}
JUNGLE_FEET, TUNNEL_FEET = 37, 60
CAVE_FEET = [24, 42, 60]
UP_TOP, DOWN_BOT = 8, 68          # ladder ends that leave the room

TREE_PATTERNS = 4
DEC = ['stalactite', 'stalagmite', 'crystal', 'skull', 'mushroom', 'bones', 'torch', 'roots',
       'glyph', 'urn', 'spire', 'crystals', 'skeleton', 'face', 'sign_l', 'sign_r', 'sign_lr']

def feet_of(row, lev):
    return [JUNGLE_FEET, TUNNEL_FEET][lev] if row == 0 else CAVE_FEET[lev]

class Room:
    def __init__(self, row, col):
        self.row, self.col = row, col
        self.kind = 0 if row == 0 else 1
        self.nlev = 2 if row == 0 else 3
        self.floor = [[SOLID] * 32 for _ in range(self.nlev)]
        self.ladders = []     # (cell, ytop, ybot)
        self.walls = []       # (cell, level)
        self.vine = 0
        self.objs = []        # (type, level, x, param)
        self.decor = []       # (id, cell, row)
        self.mural = None     # (id | colour << 4, x, top row)
        self.trees = 0
        self.dseed = 0
        self.name = ''
        self.style = 0
        self.bridge = -1
        self.group = -1
        self.info = None

    def free(self, lev, c0, c1):
        """cells c0..c1 solid and not used by a ladder top / wall"""
        for c in range(c0, c1 + 1):
            if c < 0 or c > 31 or self.floor[lev][c] != SOLID:
                return False
        for (wc, wl) in self.walls:
            if wl == lev and wc - 1 <= c1 and wc + 2 >= c0:
                return False
        return True

    def encode(self):
        assert self.vine in (0, 64) and len(self.ladders) <= 1 and len(self.walls) <= 3
        assert len(self.objs) <= 6 and len(self.decor) <= 3
        lad = self.ladders[0][0] if self.ladders else 0
        b = [(1 if self.vine else 0) | self.dseed << 1 | self.trees << 4 | (0x40 if self.mural else 0),
             self.shape | len(self.objs) << 3 | len(self.decor) << 6,
             lad | len(self.walls) << 5]
        b += [wc for wc, wl in self.walls]
        for (t, lev, x, par) in self.objs:
            b += [t | lev << 7, x, par]
        for (d, cell, row) in self.decor:
            k = DEC_KINDS.index(DEC[d])
            assert DEC_ROWS[k] == row
            b.append(cell | k << 5)
        if self.mural:
            b += list(self.mural)
        return b

DEC_KINDS = ['roots', 'glyph', 'face', 'urn', 'skeleton', 'sign_l', 'sign_r', 'sign_lr']
DEC_ROWS = [45, 48, 48, 53, 53, 30, 30, 30]
PLAIN, S_WATER, S_TAR, S_SWAMP, S_HOLES = range(5)

# ---------------------------------------------------------------- the jungle ring
N_ROOMS = 256
N_TREASURE = 32
TUNNEL_STEP = 3
REGIONS = 8                 # each: a stretch with treasures, then an empty one

# name: (weight near the start, weight on the far side, frames lost crossing it)
TEMPLATES = {
    'logs1': (9, 3, 10), 'logs2': (6, 6, 25), 'logs3': (1, 6, 45), 'logs_still': (6, 3, 10),
    'fire': (6, 4, 5), 'fire_logs': (2, 6, 25), 'cobra': (5, 6, 5), 'frog': (3, 4, 25),
    'water_vine': (6, 4, 110), 'tar_vine': (5, 4, 110), 'swamp_vine': (3, 4, 110),
    'croc': (2, 5, 130), 'croc_vine': (3, 4, 100), 'tar_shift': (3, 4, 110), 'swamp_shift': (3, 4, 110),
    'shift_vine': (2, 3, 80), 'holes3': (6, 6, 10), 'holes_still': (2, 4, 15),
}
PITS = {'water_vine': (WATER, S_WATER), 'croc': (WATER, S_WATER), 'croc_vine': (WATER, S_WATER),
        'tar_vine': (TAR, S_TAR), 'swamp_vine': (SWAMP, S_SWAMP)}
SHIFTS = ('tar_shift', 'swamp_shift', 'shift_vine')
WIDE = tuple(PITS) + SHIFTS

def make_jungle(rnd, col, tpl):
    r = Room(0, col)
    r.trees = rnd.randrange(TREE_PATTERNS)
    r.dseed = rnd.randrange(8)
    r.name = tpl
    r.shape = PLAIN
    f = r.floor[0]
    if tpl in PITS:
        kind, r.shape = PITS[tpl]
        for c in range(10, 22):
            f[c] = kind
        if tpl != 'croc':
            r.vine = 64
        if tpl.startswith('croc'):
            for x in (48, 60, 72):
                r.objs.append((O_CROC, 0, x, 0))
    if tpl in SHIFTS:
        kind = TAR if tpl == 'tar_shift' else SWAMP if tpl == 'swamp_shift' else rnd.choice([TAR, SWAMP])
        r.objs.append((O_SHIFT, 0, 16, (kind << 4) | 6))
        if tpl == 'shift_vine':
            r.vine = 64
    xs = {'logs1': [100], 'logs2': [108, 68], 'logs3': [118, 78, 38], 'fire_logs': [104]}.get(tpl, [])
    for x in xs:
        r.objs.append((O_LOG, 0, x, 1))
    if tpl == 'logs_still':
        for x in rnd.choice([[64], [88], [40, 88], [36, 64, 92]]):
            r.objs.append((O_LOG, 0, x, 0))
    if tpl in ('fire', 'fire_logs'):
        r.objs.append((O_FIRE, 0, rnd.choice([60, 80, 92]) if tpl == 'fire' else 60, 0))
    if tpl == 'cobra':
        r.objs.append((O_COBRA, 0, rnd.choice([60, 76, 88]), 0))
    if tpl == 'frog':
        r.objs.append((O_FROG, 0, rnd.choice([60, 76]), rnd.randrange(256)))
    if tpl.startswith('holes'):
        r.shape = S_HOLES
        for c in (8, 9, 22, 23):
            f[c] = AIR
        if tpl == 'holes_still':
            r.objs.append((O_LOG, 0, 108, 0))
    return r

def add_ladder(rnd, r):
    """a hole with a ladder to the tunnel"""
    if r.ladders:
        return True
    cands = [15] if r.shape == S_HOLES else [4, 26] if r.name in WIDE else [15, 24, 6]
    rnd.shuffle(cands)
    for c in cands:
        if r.free(0, c, c + 1) and all(abs(o[2] - c * 4) > 14 for o in r.objs
                                       if o[1] == 0 and (o[0] in (O_FIRE, O_COBRA, O_FROG, O_TREAS) or (o[0] == O_LOG and not o[3]))):
            r.floor[0][c] = r.floor[0][c + 1] = LADTOP
            r.ladders.append((c, JUNGLE_FEET, TUNNEL_FEET))
            return True
    return False

def add_wall(r, side):
    """a brick wall in the tunnel on one side (-1 west, +1 east) of the ladder"""
    lad = r.ladders[0][0] if r.ladders else 15
    wc = lad + 5 if side > 0 else lad - 5
    if not 2 <= wc <= 28:
        wc = 29 if side > 0 else 1
    if abs(wc - lad) < 3 and r.ladders:
        return False
    if any(abs(wc - c) < 3 for c, l in r.walls):
        return False
    r.walls.append((wc, 1))
    return True

def build(seed):
    rnd = random.Random(seed)
    names = ['start']
    while len(names) < N_ROOMS:
        i = len(names)
        far = min(i, N_ROOMS - i) / (N_ROOMS / 2)       # 0 at the start .. 1 on the far side
        ws = {n: a + (b - a) * far for n, (a, b, _) in TEMPLATES.items()}
        if min(i, N_ROOMS - i) <= 3:                    # gentle either side of the start
            ws = {'logs1': 2, 'holes3': 2, 'water_vine': 2, 'logs_still': 1, 'fire': 1}
        nm = rnd.choices(list(ws), list(ws.values()))[0]
        if nm in names[-2:] or (nm in WIDE and names[-1] in WIDE and names[-2:][0] in WIDE):
            continue
        names.append(nm)
    ring = [make_jungle(rnd, i, n) for i, n in enumerate(names)]

    # regions: treasures in the first part, a through tunnel under the second
    size = N_ROOMS // REGIONS
    tre, through, reserved = [], [], set()
    for g in range(REGIONS):
        base = g * size + (2 if g == 0 else 0)
        k = rnd.choice([4, 5, 5, 6])                    # tunnel screens walked; 3k jungle screens skipped
        end = (g + 1) * size - rnd.randrange(0, 3)
        a = end - 3 * k
        through.append((a, end % N_ROOMS))
        rich = list(range(base + 1, a + 1))
        step = len(rich) / 4
        for j in range(4):
            lo, hi = int(j * step), max(int(j * step) + 1, int((j + 1) * step))
            tre.append(rnd.randrange(rich[lo], rich[0] + hi))
    for a, e in through:
        for i in (a, e):
            if not add_ladder(rnd, ring[i]):
                return None, None, None
        for j in range(a, a + 3 * ((e - a) % N_ROOMS // 3) + 1, 3):
            reserved.add(j % N_ROOMS)
    # treasures
    places = []
    for i in tre:
        r = ring[i]
        for x in rnd.sample([112, 100, 24, 12], 4):
            c = x // 4
            if r.free(0, c - 1, c + 2) and not any(abs(o[2] - x) < 16 and (o[0] != O_LOG or not o[3])
                                                   for o in r.objs if o[1] == 0 and o[0] != O_SHIFT):
                r.objs.append((O_TREAS, 0, x, len(places)))
                places.append((0, i, 0, x))
                break
        else:
            return None, None, None
    # other ladders, with a wall on one side or both: short cuts, dead ends
    for i, r in enumerate(ring):
        if r.shape == S_HOLES:
            add_ladder(rnd, r)
        elif i not in reserved and i and rnd.random() < 0.28:
            add_ladder(rnd, r)
        if r.ladders and i not in reserved and r.shape != S_HOLES:
            side = rnd.choice([-1, 1, 1, -1, 0])
            if side:
                add_wall(r, side)
        elif not r.ladders and i not in reserved and rnd.random() < 0.16:
            add_wall(r, 1)
    # the through tunnels lead one way on: shut behind at each end
    for a, e in through:
        if ring[a].shape != S_HOLES:
            add_wall(ring[a], -1)
        if ring[e].shape != S_HOLES:
            add_wall(ring[e], 1)
    # what lives in the tunnel
    for i, r in enumerate(ring):
        if i < 2 or r.walls or len(r.objs) > 4:
            continue
        if not r.ladders and rnd.random() < 0.55:
            r.objs.append((rnd.choice([O_SCORP, O_SCORP, O_SCORP, O_BAT]), 1, rnd.choice([40, 60, 80]), rnd.randrange(256)))
    # a few carvings in the tunnel
    for i in rnd.sample(range(1, N_ROOMS), 18):
        r = ring[i]
        m = rnd.choice(MURALS)
        wpx, h = MURAL_SIZE[m]
        for mx in rnd.sample([16, 40, 64, 88], 4):
            if mx + wpx <= 120 and not any(mx - 10 < c * 4 < mx + wpx + 2 for c in [l[0] for l in r.ladders] + [w[0] for w in r.walls]):
                r.mural = (MURALS.index(m) | (0 if rnd.random() < 0.7 else 3) << 4, mx, 46 + (14 - h) // 2)
                break
    decorate(rnd, ring)
    return [ring], places, through

def decorate(rnd, ring):
    for r in ring:
        for _ in range(rnd.choice([1, 2])):
            r.decor.append((DEC.index('roots'), rnd.randrange(2, 30), 45))
        if rnd.random() < 0.35 and not r.mural:
            for _t in range(10):
                c = rnd.randrange(2, 29)
                if big_ok(r, 1, c, TUNNEL_FEET):
                    k = rnd.choice(['glyph', 'face', 'urn', 'skeleton'])
                    r.decor.append((DEC.index(k), c, DEC_ROWS[DEC_KINDS.index(k)]))
                    break

def big_ok(r, lev, c, feet):
    """room for an 8x8 decoration at cell c on level lev: solid floor, nothing else there"""
    if not r.free(lev, c - 1, c + 2):
        return False
    if any(abs(lc - c) < 4 for (lc, _, _) in r.ladders):
        return False
    return not any(abs(dc - c) < 3 for (_, dc, dy) in r.decor)

# ---------------------------------------------------------------- signs and fruit
def leads_out(ring, i, d):
    """does the tunnel from screen i's ladder, going east (1) or west (-1), reach another ladder?"""
    n = len(ring)
    near, far = (0, 31) if d > 0 else (31, 0)
    if not tunnel_ok(ring[i], ring[i].ladders[0][0], far):
        return False
    j = (i + 3 * d) % n
    while j != i:
        b = ring[j]
        if b.ladders and tunnel_ok(b, near, b.ladders[0][0]):
            return True
        if not tunnel_ok(b, near, far):
            return False
        j = (j + 3 * d) % n
    return False

TRUNKS = [(3, 11, 19, 27), (1, 9, 22, 29), (5, 15, 25), (2, 13, 17, 28)]    # as trees_tab in room.asm
def off_trunk(r, c):
    return all(abs(t - c) >= 2 for t in TRUNKS[r.trees])

def clear_above(r, c):
    """cells c, c+1 of the path: firm, with nothing standing there"""
    return r.free(0, c, c + 1) and not any(
        o[1] == 0 and abs(o[2] - c * 4) < 12 and not (o[0] == O_LOG and o[3]) and o[0] != O_SHIFT for o in r.objs) \
        and not (r.name in SHIFTS and 8 <= c <= 23)

def add_signs(ring):
    """a signpost beside each ladder, unless its tunnel leads nowhere"""
    n = [0, 0, 0]
    for i, r in enumerate(ring):
        if not r.ladders:
            continue
        w, e = leads_out(ring, i, -1), leads_out(ring, i, 1)
        if not (w or e):
            n[1] += 1
            continue
        lad = r.ladders[0][0]
        cs = [c for c in (lad + 3, lad - 3, lad + 4, lad - 4, lad - 2, lad + 2, lad + 5, lad - 5) if 0 <= c <= 30]
        for c in [c for c in cs if off_trunk(r, c)] + cs:
            if clear_above(r, c):
                if len(r.decor) == 3:
                    r.decor.pop(0)
                r.decor.append((DEC.index('sign_lr' if w and e else 'sign_l' if w else 'sign_r'), c, 30))
                n[0] += 1
                break
        else:
            n[2] += 1
    return n

N_FRUIT = 36
def reachable(ring):
    """(screen, cell) parts of the tunnel you can walk to from a ladder"""
    n, seen = len(ring), set()
    todo = [(i, r.ladders[0][0]) for i, r in enumerate(ring) if r.ladders]
    while todo:
        i, c = todo.pop()
        if (i, c) in seen:
            continue
        seen.add((i, c))
        for d in (-1, 1):
            k = c + d
            if k < 0 or k > 31:
                todo.append(((i + 3 * d) % n, 31 if k < 0 else 0))
            elif tunnel_ok(ring[i], k, k):
                todo.append((i, k))
    return seen

def add_fruit(rnd, ring):
    """spread round the loop, more below than above; every third only in an easy game"""
    seen, out = reachable(ring), []
    n = len(ring)
    for k in range(N_FRUIT):
        lo, hi = max(3, k * n // N_FRUIT), (k + 1) * n // N_FRUIT
        below = k % 5 not in (1, 3)
        spots = []
        for i in range(lo, hi):
            r = ring[i]
            if len(r.objs) >= 6:
                continue
            for c in range(3, 28):
                if below:
                    ok = all((i, q) in seen for q in range(c - 1, c + 3)) and big_ok(r, 1, c, TUNNEL_FEET)
                    if r.mural:
                        m = MURAL_SIZE[MURALS[r.mural[0] & 15]][0]
                        ok = ok and not (r.mural[1] - 8 < c * 4 < r.mural[1] + m)
                else:
                    ok = clear_above(r, c) and off_trunk(r, c) and r.free(0, c - 1, c + 2) and not any(o[0] == O_TREAS for o in r.objs) \
                        and not any(dy == 30 and abs(dc - c) < 3 for _, dc, dy in r.decor)
                if ok:
                    spots.append((i, c))
        i, c = rnd.choice(sorted(spots))
        ring[i].objs.append((O_FRUIT, 1 if below else 0, c * 4, k | (0x80 if k % 3 == 2 else 0)))
        out.append((i, 'below' if below else 'above', 'easy' if k % 3 == 2 else 'both'))
    return out

# ---------------------------------------------------------------- how long does it take?
WALK, CLIMB = 124, 60

def tunnel_ok(r, frm, to):
    """can you walk the tunnel of r from frm to to (cells)?"""
    lo, hi = min(frm, to), max(frm, to)
    return not any(lo <= wc <= hi for wc, _ in r.walls)

def lap(ring, d, tunnels):
    """frames to go right round, every treasure screen crossed on the surface; d = +1 east, -1 west"""
    n = len(ring)
    tre = [any(o[0] == O_TREAS for o in r.objs) for r in ring]
    INF = 10 ** 9
    best = [INF] * (n + 1)
    best[0] = 0
    used = [None] * (n + 1)
    at = lambda k: ring[(k * d) % n]
    def surf(r):
        return WALK + (TEMPLATES[r.name][2] if r.name in TEMPLATES else 0)
    for k in range(n):
        if best[k] + surf(at(k)) < best[k + 1]:
            best[k + 1] = best[k] + surf(at(k)); used[k + 1] = (k, 's')
        a = at(k)
        if not tunnels or not a.ladders or not tunnel_ok(a, a.ladders[0][0], 31 if d > 0 else 0):
            continue
        t = best[k] + CLIMB + WALK // 2
        j = k
        while j + 3 <= n:
            if any(tre[(m * d) % n] for m in range(j + (0 if j == k else 0) + 1, j + 3)) or (j != k and tre[(j * d) % n]):
                break
            j += 3
            b = at(j)
            near, far = (0, 31) if d > 0 else (31, 0)
            if b.ladders and tunnel_ok(b, near, b.ladders[0][0]):
                if t + WALK // 2 + CLIMB < best[j]:
                    best[j] = t + WALK // 2 + CLIMB; used[j] = (k, 't')
            if not tunnel_ok(b, near, far):
                break
            t += WALK + (25 if any(o[1] == 1 for o in b.objs) else 0)
    path, k = [], n
    while k:
        p, how = used[k]
        if how == 't':
            path.append(((p * d) % n, (k * d) % n))
        k = p
    return best[n], path[::-1]

def validate(world, order):
    bad = []
    for col, r in enumerate(world[0]):
        if len(r.objs) > 6 or len(r.walls) > 3 or len(r.decor) > 3:
            bad.append(('limits', col))
        # whoever falls through a hole must be able to reach the ladder
        if r.shape == S_HOLES and (r.walls or not r.ladders):
            bad.append(('trap', col))
    return bad

def dump(world, order, path):
    out = []
    sym = {AIR: ' ', SOLID: '=', WATER: '~', TAR: '#', SWAMP: '%', LADTOP: 'H'}
    for col, r in enumerate(world[0]):
        out.append('--- room %d %s trees=%d vine=%d' % (col, r.name, r.trees, r.vine))
        for lev in range(2):
            line = [sym[c] for c in r.floor[lev]]
            for (wc, wl) in r.walls:
                if wl == lev:
                    line[wc] = line[wc + 1] = '|'
            out.append('  L%d %s' % (lev, ''.join(line)))
        out.append('  objs %s' % r.objs)
    open(path, 'w').write('\n'.join(out) + '\n')

def preview(world, order, path, through):
    """the trail as 8 strips of 32 screens"""
    from PIL import Image, ImageDraw
    SW, SH = 48, 62
    im = Image.new('RGB', (32 * SW + 30, 8 * SH + 6), (14, 14, 34))
    d = ImageDraw.Draw(im)
    pit = {S_WATER: (70, 110, 240), S_TAR: (30, 30, 30), S_SWAMP: (70, 150, 130)}
    for i, r in enumerate(world[0]):
        ox, oy = 28 + (i % 32) * SW, 4 + (i // 32) * SH
        if i % 32 == 0:
            d.text((4, oy + 12), str(i), fill=(220, 220, 220))
        d.rectangle([ox, oy, ox + SW - 2, oy + 24], fill=(30, 120, 30))
        d.rectangle([ox, oy + 25, ox + SW - 2, oy + 29], fill=(200, 170, 90))
        d.rectangle([ox, oy + 30, ox + SW - 2, oy + 48], fill=(50, 45, 100))
        sx = lambda px: ox + px * (SW - 2) // 128
        if r.shape in pit or r.name in SHIFTS:
            par = [o[3] >> 4 for o in r.objs if o[0] == O_SHIFT]
            cc = pit[r.shape] if r.shape in pit else pit[S_TAR if par[0] == TAR else S_SWAMP]
            d.rectangle([sx(40), oy + 25, sx(88), oy + (29 if r.shape in pit else 27)], fill=cc)
        if r.shape == S_HOLES:
            for c in (8, 22):
                d.rectangle([sx(c * 4), oy + 25, sx(c * 4 + 8), oy + 30], fill=(50, 45, 100))
        if r.vine:
            d.line([sx(64), oy, sx(76), oy + 14], fill=(240, 240, 120))
        for (c, _, _) in r.ladders:
            d.rectangle([sx(c * 4), oy + 25, sx(c * 4 + 8), oy + 48], outline=(240, 230, 60))
        for (wc, _) in r.walls:
            d.rectangle([sx(wc * 4), oy + 30, sx(wc * 4 + 8), oy + 48], fill=(210, 70, 50))
        for o in r.objs:
            if o[0] == O_SHIFT:
                continue
            y = oy + (19 if o[1] == 0 else 43)
            if o[0] == O_FRUIT:
                d.ellipse([sx(o[2]) - 2, y - 3, sx(o[2]) + 5, y + 4], fill=(255, 90, 160))
            elif o[0] == O_TREAS:
                d.ellipse([sx(o[2]) - 3, y - 4, sx(o[2]) + 5, y + 4], fill=(255, 225, 0))
            else:
                cc = {O_CROC: (20, 60, 20), O_LOG: (140, 80, 40), O_FIRE: (255, 120, 0)}.get(o[0], (255, 70, 70))
                d.rectangle([sx(o[2]) - 1, y, sx(o[2]) + 3, y + 4], fill=cc)
    for a, e in through:                # the through tunnels
        j = a
        while True:
            ox, oy = 28 + (j % 32) * SW, 4 + (j // 32) * SH
            d.line([ox, oy + 51, ox + SW - 2, oy + 51], fill=(255, 80, 220), width=2)
            if j == e:
                break
            j = (j + 3) % N_ROOMS
    im.save(path)

def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    pick = None
    for s in range(start, start + 400):
        world, order, through = build(s)
        if not world or len(order) != N_TREASURE or len(set(p[1] for p in order)) != N_TREASURE or validate(world, order):
            continue
        e0, _ = lap(world[0], 1, False)
        e1, pe = lap(world[0], 1, True)
        w1, pw = lap(world[0], -1, True)
        score = abs(e0 / 3000 - 17.5) + abs(min(e1, w1) / 3000 - 12.5) + 0.3 * abs(e1 - w1) / 3000
        if pick is None or score < pick[0]:
            pick = (score, s, world, order, through, e0, e1, w1, pe, pw)
    if not pick:
        print('no valid world found'); sys.exit(1)
    _, s, world, order, through, e0, e1, w1, pe, pw = pick
    mins = lambda f: '%d:%02d' % (f // 3000, f % 3000 // 50)
    print('world seed %d: %d screens, %d treasures. A lap takes about %s on the surface; with the tunnels %s east, %s west'
          % (s, N_ROOMS, len(order), mins(e0), mins(e1), mins(w1)))
    print('  tunnels east: %s' % pe)
    signs = add_signs(world[0])
    fruit = add_fruit(random.Random(s + 1000), world[0])
    assert not validate(world, order)
    print('signs: %d; ladders to nowhere, left unmarked: %d; no room for one: %d' % tuple(signs))
    print('fruit: %d (%d below, %d easy only)' % (len(fruit), sum(f[1] == 'below' for f in fruit), sum(f[2] == 'easy' for f in fruit)))
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build')
    dump(world, order, os.path.join(base, 'world.txt'))
    preview(world, order, os.path.join(base, 'preview_world.png'), through)
    out = ['; generated by tools/world.py (seed %d) - do not edit' % s]
    out.append('; %d screens; room numbers are a byte and wrap round' % N_ROOMS)
    out.append('TUNNEL_STEP equ %d' % TUNNEL_STEP)
    out.append('N_TREASURE equ %d' % len(order))
    out.append('; level 0 floors as type<<5 | (cells-1)')
    out.append('shape_tab:  dw .plain,.water,.tar,.swamp,.holes')
    out.append('.plain:     db $%02X' % (SOLID << 5 | 31))
    for nm, k in (('water', WATER), ('tar', TAR), ('swamp', SWAMP)):
        out.append('.%s:     db $%02X,$%02X,$%02X' % (nm, SOLID << 5 | 9, k << 5 | 11, SOLID << 5 | 9))
    out.append('.holes:     db $%02X,$%02X,$%02X,$%02X,$%02X' % (SOLID << 5 | 7, AIR << 5 | 1, SOLID << 5 | 11, AIR << 5 | 1, SOLID << 5 | 7))
    out.append('; decoration kinds: picture, row')
    out.append('dec_kinds:  db ' + ', '.join('%d,%d' % (DEC.index(k), y) for k, y in zip(DEC_KINDS, DEC_ROWS)))
    out.append('room_tab:')
    for k in range(0, N_ROOMS, 16):
        out.append('        dw ' + ','.join('room_%d' % c for c in range(k, k + 16)))
    total = 0
    for col, r in enumerate(world[0]):
        bs = r.encode()
        total += len(bs)
        out.append('room_%d: db %s' % (col, ','.join(str(b) for b in bs)))
    out.append('treas_room:')
    out.append('        db ' + ','.join(str(c) for (r, c, l, x) in order))
    open(os.path.join(base, 'gen', 'world.asm'), 'w').write('\n'.join(out) + '\n')
    print('world data: %d bytes' % total)

if __name__ == '__main__':
    main()
