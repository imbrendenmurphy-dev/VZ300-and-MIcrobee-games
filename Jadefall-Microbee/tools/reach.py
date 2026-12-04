"""reach.py - can the whole JADEFALL world be played through?

A deliberately generous model of Kit's movement on the 4x4-pixel cell grid:
walk, jump (up to 3 cells, across up to 9, further when dropping), fall, climb
ladders and vines, swim, catch ropes/vines (and grapnel rings once the grapnel
is held), stand on crocodiles, pass gates whose lever (or the Sun Dial) has
been reached, and walk through room exits.  It repeats until nothing new is
reachable, then reports rooms, items and the ending that could not be reached.
Because the model is generous, "unreachable" here is a real problem; "reachable"
still needs playing to confirm the timing is fair.

  py tools/reach.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rooms as world

SOLID = set('#CD')
STAND = set('#=4C')          # tops you can stand on
CLIMB = set('H4|')
DEADLY = set('^%L')


class R:
    pass


def load():
    wd = os.path.join(os.path.dirname(HERE), 'data', 'world')
    regs = [world.parse(os.path.join(wd, f)) for f in sorted(os.listdir(wd)) if f.endswith('.txt')]
    rooms = {}
    for reg in regs:
        for r in reg['rooms']:
            rooms[r.id] = r
    return rooms


def objs(r, kind):
    out = []
    for o in r.objs:
        if o[0] != kind: continue
        a = o[1:]
        flag = 0
        if 'flag' in a:
            i = a.index('flag'); flag = int(a[i + 1]); a = a[:i] + a[i + 2:]
        out.append((a, flag))
    return out


def grid(r, flags):
    g = [list(row) for row in r.map]
    for a, flag in objs(r, 'gate'):
        x, y, h = int(a[0]), int(a[1]), int(a[2])
        if flag not in flags:
            for k in range(h):
                g[y // 4 + k][x // 4] = '#'
    return g


def cell(g, r, cx, cy):
    if cx < 0: return '.' if r.exits[0] else '#'
    if cx > 31: return '.' if r.exits[1] else '#'
    if cy < 0: return '.' if r.exits[2] else '#'
    if cy > 13: return '.'
    return g[cy][cx]


def standable(g, r, cx, cy):
    """Kit's feet in cell row cy (standing on row cy+1)."""
    if not (0 <= cx < 32 and 0 <= cy < 14): return False
    for k in range(3):
        c = cell(g, r, cx, cy - k)
        if c in SOLID or c in DEADLY: return False
    below = cell(g, r, cx, cy + 1) if cy + 1 < 14 else ('#' if not r.exits[3] else '.')
    return below in STAND


def clear_line(g, r, a, b):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
        if cell(g, r, x, y) in SOLID: return False
    return True


_NB = {}
_ST = {}


def neighbours(rooms, rid, pos, flags, have):
    key = (rid, pos, frozenset(flags), 'grapnel' in have)
    if key not in _NB:
        _NB[key] = _neighbours(rooms, rid, pos, flags, have)
    return _NB[key]


def _neighbours(rooms, rid, pos, flags, have):
    r = rooms[rid]; g = grid(r, flags)
    stset = _ST.get((rid, frozenset(flags)))
    if stset is None:
        stset = {(x, y) for x in range(32) for y in range(14) if standable(g, r, x, y)}
        _ST[(rid, frozenset(flags))] = stset
    out = set()
    kind = pos[0]
    if kind == 's':
        _, cx, cy = pos
        # jumps, falls, walks
        for ty in range(max(0, cy - 3), 14):
            for tx in range(32):
                dx = abs(tx - cx); dy = cy - ty
                lim = 9 if dy >= 0 else 9 + 2 * (-dy)
                if dx > lim or (tx, ty) not in stset: continue
                apex = min(cy, ty) - 1
                if not clear_line(g, r, (cx, cy - 1), (tx, ty - 1)): continue
                if dy > 0 and not clear_line(g, r, (cx, cy - 1), (cx, cy - 1 - dy)): continue
                out.add((rid, ('s', tx, ty)))
        # ladders: on or just below
        for yy in (cy, cy + 1, cy - 1, cy - 2):
            if 0 <= yy < 14 and g[yy][cx] in CLIMB:
                out.add((rid, ('l', cx, yy)))
        # water next to us
        for xx in range(cx - 3, cx + 4):
            for yy in range(cy - 2, cy + 4):
                if 0 <= xx < 32 and 0 <= yy < 14 and g[yy][xx] == '~':
                    out.add((rid, ('w', xx, yy)))
        # ropes, vines, rings
        for i, (a, flag) in enumerate(objs(r, 'rope') + objs(r, 'vine') + [(o, f) for o, f in objs(r, 'hook') if 'grapnel' in have]):
            ax, ay = int(a[0]) // 4, int(a[1]) // 4
            ln = int(a[2]) // 4 if len(a) > 2 and int(a[2]) else 6
            if abs(ax - cx) <= 12 and ay - 2 <= cy and cy - 3 <= ay + ln + 2:
                out.add((rid, ('r', i)))
        # moving platforms and mine carts: anywhere along their run
        for i, (a, flag) in enumerate(objs(r, 'platform') + objs(r, 'cart')):
            x0 = int(a[0]) // 4; x1 = (int(a[0]) + int(a[2]) + 12) // 4; py = int(a[1]) // 4
            if x0 - 9 <= cx <= x1 + 9 and -3 <= cy - py <= 4:
                out.add((rid, ('p', i)))
        # crocodiles' backs
        for a, flag in objs(r, 'croc'):
            x, y = int(a[0]) // 4, (int(a[1]) - 6) // 4
            if abs(x - cx) <= 10 and abs(y - cy) <= 4:
                out.add((rid, ('c', x, y)))
        # exits
        if cx == 0 and r.exits[0]: out.add(('exit', 0, cy))
        if cx == 31 and r.exits[1]: out.add(('exit', 1, cy))
        # falling out of the bottom
        if r.exits[3]:
            for tx in range(max(0, cx - 4), min(32, cx + 5)):
                if all(cell(g, r, tx, yy) not in SOLID for yy in range(cy, 14)):
                    out.add(('exit', 3, tx))
    elif kind == 'l':
        _, cx, cy = pos
        y = cy
        while y > 0 and (g[y - 1][cx] in CLIMB or (g[y - 1][cx] == '=' and y > 1 and g[y - 2][cx] in CLIMB)): y -= 1
        top = y
        y = cy
        while y < 13 and (g[y + 1][cx] in CLIMB or (g[y + 1][cx] == '=' and y < 12 and g[y + 2][cx] in CLIMB)): y += 1
        bot = y
        for yy in range(top - 1, bot + 1):
            for xx in (cx - 1, cx, cx + 1):
                if standable(g, r, xx, yy) and clear_line(g, r, (cx, yy - 1), (xx, yy - 1)):
                    out.add((rid, ('s', xx, yy)))
            for xx in range(cx - 8, cx + 9):           # jump off sideways (not through walls)
                for d in range(0, 4):
                    if standable(g, r, xx, yy + d) and clear_line(g, r, (cx, yy - 1), (xx, yy + d - 1)) \
                            and clear_line(g, r, (cx, yy - 2), (xx, yy + d - 2)):
                        out.add((rid, ('s', xx, yy + d)))
        if top == 0 and r.exits[2]: out.add(('exit', 2, cx))
        if bot == 13 and r.exits[3]: out.add(('exit', 3, cx))
    elif kind == 'w':
        seen = set(); todo = [(pos[1], pos[2])]
        while todo:
            x, y = todo.pop()
            if (x, y) in seen: continue
            seen.add((x, y))
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < 32 and 0 <= ny < 14 and g[ny][nx] == '~': todo.append((nx, ny))
        for x, y in seen:
            for xx in range(x - 2, x + 3):
                for yy in range(y - 4, y + 1):
                    if standable(g, r, xx, yy): out.add((rid, ('s', xx, yy)))
            if x == 0 and r.exits[0]: out.add(('exit', 0, y))
            if x == 31 and r.exits[1]: out.add(('exit', 1, y))
    elif kind == 'r':
        lst = objs(r, 'rope') + objs(r, 'vine') + [(o, f) for o, f in objs(r, 'hook') if 'grapnel' in have]
        a, flag = lst[pos[1]]
        ax, ay = int(a[0]) // 4, int(a[1]) // 4
        ln = int(a[2]) // 4 if len(a) > 2 and int(a[2]) else 6
        reachx = (ln * 3) // 2 + 9
        for tx in range(32):
            for ty in range(14):
                if abs(tx - ax) <= reachx and ay <= ty + 2 and ty <= ay + ln + 6 and standable(g, r, tx, ty):
                    out.add((rid, ('s', tx, ty)))
        for i2, (b, f2) in enumerate(lst):         # rope to rope
            bx = int(b[0]) // 4
            if abs(bx - ax) <= reachx + 4: out.add((rid, ('r', i2)))
        if r.exits[1] and ax + reachx >= 31: out.add(('exit', 1, ay + ln // 2))
        if r.exits[0] and ax - reachx <= 0: out.add(('exit', 0, ay + ln // 2))
    elif kind == 'p':
        a, flag = (objs(r, 'platform') + objs(r, 'cart'))[pos[1]]
        x0 = int(a[0]) // 4; x1 = (int(a[0]) + int(a[2]) + 12) // 4; py = int(a[1]) // 4
        for tx in range(32):
            for ty in range(14):
                if x0 - 9 <= tx <= x1 + 9 and py - 4 <= ty <= py + 6 and standable(g, r, tx, ty):
                    out.add((rid, ('s', tx, ty)))
    elif kind == 'c':
        _, x, y = pos
        for tx in range(x - 10, x + 14):
            for ty in range(y - 3, y + 4):
                if standable(g, r, tx, ty): out.add((rid, ('s', tx, ty)))
        for a, flag in objs(r, 'croc'):
            x2 = int(a[0]) // 4
            if abs(x2 - x) <= 12: out.add((rid, ('c', x2, (int(a[1]) - 6) // 4)))
    return out


def enter(rooms, rid, d, v, flags):
    """exit d from room rid at row/col v -> positions in the next room"""
    r = rooms[rid]; nid = r.exits[d]; n = rooms[nid]; g = grid(n, flags)
    res = set()
    if d in (0, 1):
        tx = 31 if d == 0 else 0
        for ty in range(max(0, v - 3), min(14, v + 4)):
            for xx in (tx, tx + (-1 if d == 0 else 1), tx + (-2 if d == 0 else 2)):
                if standable(g, n, xx, ty): res.add((nid, ('s', xx, ty)))
        # fall in from the edge
        for ty in range(v, 14):
            if standable(g, n, tx, ty): res.add((nid, ('s', tx, ty))); break
    elif d == 2:
        if g[13][v] in CLIMB: res.add((nid, ('l', v, 13)))
    else:
        if g[0][v] in CLIMB: res.add((nid, ('l', v, 0)))
        for ty in range(14):
            if standable(g, n, v, ty): res.add((nid, ('s', v, ty))); break
            if g[ty][v] in SOLID: break
            if g[ty][v] == '~': res.add((nid, ('w', v, ty))); break
    return res


def touches(pos, ox, oy):
    """is an object at pixel (ox, oy-ish) within reach of this position?"""
    if pos[0] not in ('s', 'l', 'w'): return False
    cx, cy = pos[1], pos[2]
    return abs(ox // 4 - cx) <= 1 and -2 <= cy - (oy - 1) // 4 <= 3


def run(start=(1, ('s', 7, 11))):
    rooms = load()
    flags = set(); have = set(); stones = 0
    got_items = set()
    while True:
        seen = {start}; todo = [start]
        while todo:
            rid, pos = todo.pop()
            for nb in neighbours(rooms, rid, pos, flags, have):
                if nb[0] == 'exit':
                    for e in enter(rooms, rid, nb[1], nb[2], flags):
                        if e not in seen: seen.add(e); todo.append(e)
                elif nb not in seen:
                    seen.add(nb); todo.append(nb)
        changed = False
        byroom = {}
        for rid, pos in seen: byroom.setdefault(rid, []).append(pos)
        for rid, poss in byroom.items():
            r = rooms[rid]
            for o in r.objs:
                k = o[0]
                if k not in ('item', 'lever', 'engine', 'trigger'): continue
                a = o[1:]
                if k == 'item': x, y = int(a[1]), int(a[2])
                else: x, y = int(a[0]), int(a[1])
                if k == 'trigger': y += 10
                if not any(touches(p, x, y) for p in poss): continue
                key = (rid, k, x, y)
                if key in got_items: continue
                if k == 'engine' and stones < 3: continue
                got_items.add(key); changed = True
                fl = int(a[a.index('flag') + 1]) if 'flag' in a else 0
                if k == 'item':
                    have.add(a[0])
                    if a[0] == 'stone': stones += 1
                elif k == 'lever':
                    flags.add(fl)
                elif k == 'engine':
                    flags.add(fl)
        if not changed:
            break
    reached = set(byroom)
    print('rooms reached: %d of %d' % (len(reached), len(rooms)))
    for rid in sorted(rooms):
        if rid not in reached: print('  NOT REACHED: room %d %s' % (rid, rooms[rid].name))
    total = 0
    for rid, r in sorted(rooms.items()):
        for o in r.objs:
            if o[0] != 'item': continue
            total += 1
            key = (rid, 'item', int(o[2]), int(o[3]))
            if key not in got_items:
                print('  ITEM NOT REACHED: room %d %s: %s at %s,%s' % (rid, r.name, o[1], o[2], o[3]))
    print('items reached: %d of %d; sun stones %d; equipment: %s' %
          (len([k for k in got_items if k[1] == 'item']), total, stones,
           ', '.join(sorted(h for h in have if h in ('lantern', 'grapnel')))))
    ending = any(k[1] == 'trigger' for k in got_items)
    print('ENDING REACHABLE' if ending else 'ENDING NOT REACHABLE')
    return ending


if __name__ == '__main__':
    ok = run()
    sys.exit(0 if ok else 1)
