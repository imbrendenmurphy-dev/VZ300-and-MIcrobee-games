"""0.9.18: can everything in the game ever happen?  (1) the story: from a new game, which flags can be had, and is there anything said or given that waits for one that cannot;  (2) the ground: every chest, person, spot and door of every place, from where one comes in, with all tools.   py tests/story.py"""
import sys, re, glob; sys.path[:0] = ['tools']
import areas as AR, story as ST, prove as P, dungeon, ebb
rs = []                                                          # (where, conditions, what it does)
for a in AR.AREAS:
    for kind in ('people', 'chests', 'spots'):
        for n, r in getattr(a, kind): rs += [('%s %s' % (a.key, n), c, d) for c, t, d in r]
    for kind in ('conch', 'come'): rs += [('%s %s' % (a.key, kind), c, d) for c, t, d in getattr(a, kind)]
asm = {f: open(f, encoding='utf8', errors='replace').read() for f in glob.glob('src/*.asm') + glob.glob('tools/*.py') + glob.glob('build/*.inc')}
gives = lambda d: {f for q in d.split(';') for w in [q.split()] if w for f in (w[1:] if w[0] == 'set' else w[1:2] if w[0] == 'gift' else [])}
need = lambda c: {q for q in c.split() if q[0] != '!' and q not in ST.COND and not (q[0] == 'P' and q[1:].isdigit())}
code = {'G%d' % i for i in range(1, 7)}; have = set(code)
while True:
    n = len(have); [have.update(gives(d)) for w, c, d in rs if need(c) <= have]
    if len(have) == n: break
lost = [(w, c, sorted(need(c) - have)) for w, c, d in rs if not need(c) <= have]
print(len(ST.FLAGS), 'flags;', len(have), 'can be had by the rules; by the program alone, or never:', sorted(set(ST.FLAGS) - have)); [print('   waits for', *l) for l in lost]
bad = 0
for a in AR.AREAS:
    if (a.equ or {}).get('KIND'): continue                       # (tools/prove.py)
    out = []; cells = [a.painting(s).cells() for s in (0, 1)]
    names = [k for k, z in P.Z.items() if any((c == z).any() for c in cells)]
    for g in names + [('who', q) for q in sorted({w[:3] for s in (0, 1) for n in (0, 1) for w in a.whos(s, n) if 0 < w[0] < 14})]:
        gs = [g] if isinstance(g, str) else [(g[1][1], g[1][2] + 8), g[1][1:3], (g[1][1] - 8, g[1][2])]
        if not any(P.solve(a.key, a.put(s), s, q, P.TOOLS) for s in (0, 1) for q in gs): out.append(g)
    if a.key == 'door': out = [g for g in out if g not in ('D1', ('who', (8, 196, 124)))]                  # (behind its own doors: areas.py proves it)
    if out: bad += 1; print('   %-9s cannot get to %s' % (a.key, out))
for a in AR.AREAS:                                               # SPACE takes the first in the list that is near (land.asm, facing): a post or a thorn must not come before a chest or a person close to it
    for s in (0, 1):
        for n in (0, 1):
            w = a.whos(s, n)
            for i, p in enumerate(w):
                for q in w[i + 1:]:
                    if p[0] in (14, 15) and 0 < q[0] < 14 and abs(p[1] - q[1]) < 28 and abs(p[2] - q[2]) < 24: bad += 1; print('   %-9s %s stands in the way of %s' % (a.key, p[:3], q[:3]))
print('places with something out of reach:', bad); sys.exit(bool(bad or lost or set(ST.FLAGS) - have - {'GULL', 'SAWLIGHT', '_5', '_6', '_7'}))
