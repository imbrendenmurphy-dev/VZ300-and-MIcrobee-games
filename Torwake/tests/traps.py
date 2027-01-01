"""Can anybody be shut in?  From everywhere one can get to, in every stage of the game, is there a way back to where one began?   py tests/traps.py
The land: every pocket of ground in every age, the doors, oaks and ropes, and the hourglass as the game turns it (the next age with room, or a step away, and it may not lead back).
The dungeons: every room, every order of keys and gates, plates that let go again, whichever way the beat or the dream stands."""
import sys, re, itertools, numpy as np
sys.path.insert(0, 'tools')
def label(f):
    """numbers for the pieces of ground: 0 none"""
    h, w = f.shape; g = np.pad(f, ((0, 0), (1, 1))).astype(np.int8); e = np.diff(g, axis=1); ys, s = np.nonzero(e == 1); t = np.nonzero(e == -1)[1]; n = len(s); up = list(range(n))
    def find(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    row = np.searchsorted(ys, np.arange(h + 1)); S, T = s.tolist(), t.tolist()
    for y in range(1, h):
        i, j = row[y - 1], row[y]; i1, j1 = row[y], row[y + 1]
        while i < i1 and j < j1:
            if S[i] < T[j] and S[j] < T[i]:
                a, b = find(int(i)), find(int(j)); up[max(a, b)] = min(a, b)
            if T[i] < T[j]: i += 1
            else: j += 1
    num = np.array([find(i) for i in range(n)]); d = np.zeros((h, w + 1), np.int32); np.add.at(d, (ys, s), num + 1); np.add.at(d, (ys, t), -(num + 1)); return d.cumsum(1)[:, :w]
from flood import shift
def back(edges, home):
    """what can get home"""
    inv = {}
    for a, b in edges: inv.setdefault(b, set()).add(a)
    seen = {home}; todo = [home]
    while todo:
        for q in inv.get(todo.pop(), ()):
            if q not in seen: seen.add(q); todo.append(q)
    return seen
def forth(edges, home): return back([(b, a) for a, b in edges], home)
def land(stage):
    import paint as P, rooms as I
    txt = open('src/tools.asm', encoding='utf8').read(); nud = [int(v) for v in re.findall(r'-?\d+', re.sub(r';.*', '', txt[txt.index('NUDGE:') + 6:].split('127')[0]))]; NUD = [(nud[i], nud[i + 1]) for i in range(0, len(nud) - 1, 2)]
    c = np.load('build/land.npz')['sol']; z = np.load('build/indoors.npz'); inn = z['sol']; L, L2 = z['doors'].tolist(), z['doors2'].tolist(); e = np.load('build/extra.npz'); both = [np.vstack([c[a], inn[a]]) for a in range(4)]; vs = [b.copy() for b in both]; H = P.H
    for k in e.files:
        if '_0_' in k:
            sh = int(k.split('_')[2]); a = {4: 2, 5: 3, 11: 2, 12: 3}.get(sh, 1); s = e[k.replace('_0_', '_1_')]; w = slice(0, H // 4) if sh < 6 else slice(H // 4, None); b = c[a] if sh < 6 else inn[a]; m = s != b; vs[a][w][m] = s[m]
    w1 = P.ways(L); w2 = w1 + P.ways(L2, 4); T = P.tools(); bad = 0
    stages = [('before the blade', [P.room(b, P.BOULDERS) for b in both[:2]], (0, 1), w1), ('with the blade', [P.room(b) for b in both[:2]], (0, 1), w1), ('oaks and ropes', [P.room(b) for b in both[:2]], (0, 1), w1 + T),
              ('Crown Age', [P.room(b) for b in both[:3]], (0, 1, 2), w2 + T), ('all ages', [P.room(b) for b in both], (0, 1, 2, 3), w2 + T), ('all ages, no tools', [P.room(b) for b in both], (0, 1, 2, 3), w2), ('all done', [P.room(b) for b in vs], (0, 1, 2, 3), w2 + T)]
    after = [int(v) for v in re.search(r'AFTER:\s+db ([\d,]+)', txt)[1].split(',')]
    for name, R, ages, links in stages[stage:stage + 1]:
        lab = [label(f) for f in R]; E = set(); home = (0, int(lab[0][P.START[1], P.START[0] // 2]))
        for a in ages:
            for p, q, m in links:
                if m >> a & 1 and lab[a][p] and lab[a][q]: u, v = (a, int(lab[a][p])), (a, int(lab[a][q])); E |= {(u, v), (v, u)}
            left = R[a].copy(); b = a                                                     # the glass, for every spot of this age at once
            for _ in ages[1:]:
                b = after[b]
                while b not in ages: b = after[b]
                for dx, dy in NUD:
                    dst = shift(lab[b], -dx // 2 if dx % 4 == 0 else -(dx // 2), -dy); m = left & (dst > 0)
                    if m.any(): E |= {((a, int(i)), (b, int(j))) for i, j in np.unique(np.stack([lab[a][m], dst[m]]), axis=1).T}
                    left &= ~m
        go, ret = forth(E, home), back(E, home); lost = sorted(go - ret); bad += len(lost); print('%-20s pieces of ground one can stand on %3d, no way back from %d' % (name, len(go), len(lost)))
        for a, i in lost: ys, xs = np.nonzero(lab[a] == i); print('   SHUT IN: age %d at %d,%d, %d spots' % (a, xs[0] * 2, ys[0], len(ys)))
    return bad
def dungeons(plant=False):
    import dungeon as U; bad = 0
    if plant: h = U.D[2]; h['things'] = [('gate', *t[1:3], 'never', 0) if t[0] == 'valve' and t[1] == 40 else t for t in h['things']]      # the way out from behind the gate that shuts again: walled up
    for n, d in enumerate(U.D):
        room = lambda x, y: next((k for k, r in d['rooms'].items() if k != 'K' and r[0] <= x <= r[2] + 1 and r[1] <= y <= r[3] + 1.01), None) or 'K'; T = d['things']; link = []
        for w in d['ways']:
            e = [(w[2] - 1, w[1] + .5), (w[3] + 1.5, w[1] + .5)] if w[0] == 'h' else [(w[1] + .5, w[2] - 1), (w[1] + .5, w[3] + 1.5)]; link.append([k for q in e for k, r in d['rooms'].items() if r[0] <= q[0] <= r[2] + 1 and r[1] <= q[1] <= r[3] + 1])
        shut = {i: [t for t in T if t[0] in ('gate', 'lock', 'valve') and U.gate_way(d, t) == i] for i in range(len(link))}; timed = {t[3] for t in T if t[0] in ('plate', 'heavy') and t[4]}; home = room(*d['start'])
        def steps(s):
            r, F, ph = s; yield r, F, 1 - ph                                              # the beat, or the glass; and what holds only for a time lets go
            for f in timed & F: yield r, F - {f}, ph
            keys = sum(t[0] == 'chest' and t[4] == 0 and t[3] in F for t in T) - sum(t[0] == 'lock' and t[3] in F for t in T)
            for t in T:
                if t[0] in ('chest', 'clear', 'plate', 'heavy', 'drum') and t[3] not in ('', 'note') and t[3] not in F and room(t[1], t[2]) == r: yield r, F | {t[3]}, ph
            for i, l in enumerate(link):
                if r in l:
                    for t in shut[i]:
                        if t[0] == 'lock' and t[3] not in F and keys > 0: yield r, F | {t[3]}, ph
                    if all(t[4] != ph if t[0] == 'valve' else t[3] in F for t in shut[i]): yield l[1 - l.index(r)], F, ph
        first = (home, frozenset(), 0); seen = {first}; todo = [first]; E = []
        while todo:
            s = todo.pop()
            for q in steps(s):
                E.append((s, q))
                if q not in seen: seen.add(q); todo.append(q)
        note = room(*next(t for t in T if t[3] == 'note')[1:3])
        for what, goal in (('back to the door', lambda s: s[0] == home), ('on to the lullaby', lambda s: s[0] == note)):
            ok = back(E + [(s, 'goal') for s in seen if goal(s)], 'goal'); lost = [s for s in seen if s not in ok]; bad += len(lost); print('%-6s %6d ways it can stand, no way %s from %d' % (d['name'], len(seen), what, len(lost)), *sorted({s[0] for s in lost}))
    return bad
if __name__ == '__main__':
    import concurrent.futures as F
    with F.ProcessPoolExecutor(4) as ex: q = [ex.submit(land, k) for k in range(7)]; b = sum(v.result() for v in q)
    b += dungeons(); print('--- and with a trap planted in the Heart:'); assert dungeons(True) > 0, 'the search does not see a trap'
    print('nobody can be shut in: OK' if not b else 'BAD: %d' % b)
