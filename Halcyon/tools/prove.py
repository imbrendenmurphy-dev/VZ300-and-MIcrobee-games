"""Can every room under the water be done, with what one has by then?  Looks through all one can do in it (walk, turn what turns, hook, fly, fight nobody) and gives the way.   py tools/prove.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import areas as AR, land as L
from collections import deque
Z = L.Z; CELLS = {}
def solve(key, start, st, goal, tools=(), burnt=False, every=False):
    """goal: a zone's name or (x, y) to stand near (as one speaks to somebody).  -> [(x, y, state, what one did)] or None"""
    a = AR.BY[key]; C = CELLS.get(key)
    if C is None: C = CELLS[key] = [a.painting(s).cells().tolist() for s in (0, 1)]
    who = a.whos(0, 0); kind = (a.equ or {}).get('KIND', 0 if a.inside and key != 'cave' else 1); posts = [(x, y) for w, x, y, c in who if w == 15]; stuff = [(x, y) for w, x, y, c in who if w < 16 and not (w == 14 and 'LANTERN' in tools)]
    fr = lambda c: c == 0 or c >= 16 or c == 3 and 'ANCHOR' in tools; cell = lambda s, x, y: C[s][(y - 1) >> 2][x >> 2] if 1 <= y < 224 and 0 <= x < 256 else 1; stand = lambda s, x, y: fr(cell(s, x - 4, y)) and fr(cell(s, x + 3, y)); block = {(x, y) for q, r in stuff for x in range(q - 10, q + 11) for y in range(r - 5, r + 6)}; free = lambda s, x, y: (x, y) not in block and stand(s, x, y)
    at = (lambda s, x, y: cell(s, x, y) in (Z['D0'], Z['D1'])) if goal == 'OUT' else (lambda s, x, y: cell(s, x, y) == Z[goal]) if isinstance(goal, str) else (lambda s, x, y: abs(x - goal[0]) < 13 and abs(y - goal[1]) < 12); n0 = (start[0], start[1], st); back = {n0: None}; todo = deque([n0]); rev = {}
    while todo:
        n = x, y, s = todo.popleft()
        if every and at(s, x, y): rev.setdefault(None, []).append(n); continue
        if at(s, x, y):
            o = []
            while n: o.append((*n, back[n][1] if back[n] else '')); n = back[n][0] if back[n] else None
            return o[::-1]
        nx = [((x + dx, y + dy, s), 'go') for dx, dy in ((-2, 0), (2, 0), (0, -1), (0, 1)) if 6 <= x + dx < 250 and 4 <= y + dy < 220 and free(s, x + dx, y + dy)]; z = cell(s, x, y)
        if (kind in (1, 4, 6) or kind in (2, 3, 5) and z == Z['S0']) and stand(1 - s, x, y): nx.append(((x, y, 1 - s), 'turn'))
        if 'HOOK' in tools and not (kind in (2, 3, 5) and z == Z['S0']):              # (at a vane, a lever, a bell, SPACE is for that)
            for q, r in posts:
                if abs(q - x) < 13 and 14 <= abs(r - y) < 68: nx.append(((q, r + 7 if y > r else r - 7, s), 'hook'))
                if abs(r - y) < 12 and 18 <= abs(q - x) < 94: nx.append(((q + 12 if x > q else q - 12, r, s), 'hook'))
        if z == Z['VENT'] and 'SAIL' in tools:
            dx, dy = (v - 256 if v > 127 else v for v in a.wind[s * 2:s * 2 + 2])
            if dx or dy:
                u, v, k = x, y, 0
                while k < 90:
                    k += 1; u += dx; v += dy
                    if cell(s, u, v) == 1: break
                    if k >= 5 and cell(s, u, v) != Z['VENT'] and stand(s, u, v): nx.append(((u & ~1, v, s), 'fly')); break
        if every and kind in (1, 4, 5, 6) and (kind != 5 or s): nx.append(((x, y, 1 - s) if stand(1 - s, x, y) else n0, 'turn'))           # it turns by itself, or one turns it where one should not
        if every: [rev.setdefault(m, []).append(n) for m, w in nx if w == 'go' or stand(m[2], m[0], m[1])]
        for m, w in nx:
            if m not in back and (w == 'go' or stand(m[2], m[0], m[1])): back[m] = n, w; todo.append(m)
    if every:                                                                            # from where can one never get to it?
        ok = set(rev.get(None, [])); todo = list(ok)
        while todo:
            for m in rev.get(todo.pop(), ()): m in ok or (ok.add(m), todo.append(m))
        return sorted(set(back) - ok)
    return None
def moves(w): return [q[3] for q in w if q[3] not in ('go', '')]
TOOLS = ['SWORD', 'HOOK', 'SAIL', 'LANTERN', 'ANCHOR', 'STILL']; ORDER = ['stair', 'pipes', 'works', 'hold', 'kiln']
def main():
    bad = 0
    def say(k, *a):
        nonlocal bad
        w = solve(k, *a); bad += w is None; print('%-9s to %-10s %s' % (k, a[2], 'NO WAY' if w is None else '%d steps, %s' % (len(w), ' '.join(moves(w)))))
        return w
    import dungeon as D
    for i, k in enumerate(ORDER):
        had = TOOLS[:i + 1]; got = TOOLS[:i + 2]; at = lambda r: AR.BY[r].put(0); c = lambda r: next(((x, y) for w, x, y, _ in AR.BY[r].whos(0, 0) if w == 8), None)
        say(k + '1', at(k + '1'), 0, 'D1', had); c(k + '1') and say(k + '1', at(k + '1'), 0, c(k + '1'), got)
        say(k + '2', at(k + '2'), 0, c(k + '2'), had); w = solve(k + '2', at(k + '2'), 0, 'D1', had); print('          (without what is in it: %s)' % ('there is a way too' if w else 'no way')); say(k + '2', at(k + '2'), 0, 'D1', got); say(k + '3', at(k + '3'), 0, next((x, y) for w, x, y, _ in AR.BY[k + '3'].whos(0, 0) if w == 1), got)
    for a in AR.AREAS:                                                                   # and nowhere is one shut in: wherever one can get to, one can get out again
        if a.equ:
            i = ORDER.index(a.key[:-1]) if a.key[:-1] in ORDER else 5
            for had in {tuple(TOOLS[:i + 1]), tuple(TOOLS[:i + 2])}:
                for goal in ('OUT',):
                    w = solve(a.key, a.put(0), 0, goal, had, every=True)
                    if len(w) > 20: bad += 1; print('%-9s SHUT IN on the way to %s: %d places, such as %s' % (a.key, goal, len(w), w[:: max(1, len(w) // 4)][:5]))
    for i, k in enumerate(ORDER + ['cellar']):                                           # 0.9.19: one who turns back at any door gets out of the place on foot, too
        ms = D.maps(k)
        for r, m in enumerate(ms):
            key = k + str(r + 1); up = [(i2 * 16 + 8, j * 16 + 28) for i2, j in D.find(m, '>')]; t = TOOLS[:min(i, 5) + (2 if r >= len(ms) - 2 else 1)]
            for p in [AR.BY[key].put(0)] + up:
                if solve(key, p, 0, 'D0', t) is None: bad += 1; print('%-9s from %s: NO WAY OUT AGAIN' % (key, p))
    say('cellar1', AR.BY['cellar1'].put(0), 0, 'D1', TOOLS); [say('cellar2', AR.BY['cellar2'].put(0), 0, g, TOOLS) for g in ('S0', 'S1')]
    for a in AR.AREAS:                                                                   # 0.9.18: on every island all chests and people can be got to with all one can have, and one gets back to the boat from there
        if a.inside or 'BOAT' not in a.proof[0] or a.key == 'door': continue          # (the Door's chest is behind its own door: areas.py proves it)
        for n in (0, 1):
            for w, x, y, _ in {q for st in (0, 1) for q in a.whos(st, n)}:
                if not 0 < w < 14 or w == 14: continue
                got = []
                for st in (0, 1):
                    if not any(q[:3] == (w, x, y) for q in a.whos(st, n)): continue
                    v = next((v for g in ((x, y + 8), (x, y), (x - 8, y)) for v in [solve(a.key, a.put(st), st, g, TOOLS)] if v), None)
                    if v: got.append(solve(a.key, v[-1][:2], v[-1][2], 'BOAT', TOOLS) is not None)
                if not got or not any(got): bad += 1; print('%-9s night %d: %s %d, %d %s' % (a.key, n, 'chest' if w >= 8 else a.people[w - 1][0], x, y, 'NO WAY BACK' if got else 'NO WAY'))
    return bad
if __name__ == '__main__': sys.exit(main())
