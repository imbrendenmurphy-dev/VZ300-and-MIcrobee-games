"""One flight without a cut.  The miles paint scenes; here they are run at half speed (two pictures for each step of theirs: a dot a picture) and joined:
the next scene comes in from the right behind a narrows, and the scenery never stops.  At a fork both ways can be seen, one above a ledge and one below it;
the film splits only when the whole screen is beside the ledge, where the two films are still the same picture, and then the ledge slides out of sight.
FLOW: (scene, from step, to step).  The first 64 steps of a scene are its coming in, and are at the end of the film of the scene before."""
import scene as Z
from scene import *
import mile1, mile2, mile3, mile4, mile5, mile6, film as F
MODS = [mile1, mile2, mile3, mile4, mile5, mile6]; IN = 64; PE = mile3.PE
FLOW = [                                                                                   # (joined where nothing is cut in two: tests/seams.py looks)
 [('a', 0, 252), ('e', -12, 332), ('fork', 'm', 'n', -64, 232), ('t', 120, 832), ('h', 12, 232), ('b', 0, 200)],
 [('a', 0, 300), ('fork', 'u', 'l', -64, 240), ('e', 16, 292), ('dark', 'd', 12, 280), ('h', 16, 292), ('i', 4, 300), ('b', 0, 200)],
 [('a', 0, 280), ('f', -64, PE + 64), ('fork', 'u', 'l', -64, 220), ('e', 28, 288), ('h', 0, 260), ('i', 28, 272), ('b', 0, 200)],
 [('a', 0, 328), ('fork', 'u', 'l', -64, 232), ('e', 0, 324), ('h', 24, 324), ('i', 4, 308), ('b', 0, 280)],
 [('a', 0, 308), ('dark', 'd', 12, 280), ('fork', 'u', 'l', -64, 240), ('e', 8, 292), ('h', 16, 300), ('i', 28, 288), ('b', 0, 200)],
 [('a', 0, 292), ('fork', 'u', 'l', -64, 220), ('h', 24, 276), ('g', 28, 268), ('i', 4, 264), ('e', 36, 284), ('b', 0, 280)]]
WAYS = [('THE NAVE', 'THE AQUEDUCT'), ('THE DECKS', 'THE HOLD'), ('THE GALLERY', 'THE FIRE'), ('THE MIRROR', 'THE GEODE'), ('THE HAMMERS', 'THE FURNACE'), ('THE VEIL', 'THE THROAT')]
WIN = []; NEXT = []; FORK = []; SEGS = []                                                  # scene -> its steps; what follows it; which of the two ways it is; the strip's order, in pictures
for L in FLOW:
    w, nx, fk, sg, prev = {}, {}, {}, [], []
    for k, q in enumerate(L):
        *n, s0, s1 = q; n = n[1:] if n[0] in ('fork', 'dark') else n; ln = 2 * (s1 - s0 - (IN if k else 0)); assert ln % 8 == 0 and s1 - s0 >= 2 * IN, q
        for c in n: w[c] = (s0, s1)
        for c in prev: nx[c] = n
        if len(n) == 2: fk[n[0]], fk[n[1]] = (0, n[1]), (1, n[0])
        prev = n; sg.append((*q[:-2], ln))
    WIN.append(w); NEXT.append(nx); FORK.append(fk); SEGS.append(sg)
def step(m, c, i):
    """picture i of a film -> the scene's own step"""
    c = c[0]; s0, _ = WIN[m][c]; return s0 + (0 if c == FLOW[m][0][0] else IN) + i / 2
def at(m, c, p): return int(round(2 * (p - step(m, c, 0))))
def raw(m, c, p):
    """a scene by itself -> picture, solid, colours, its words"""
    Z.CAP = []; q = p if p % 1 else int(p); sh = 0
    if m == 2 and c == 'f': q = min(max(p, 0), PE); sh = int(-2 * p if p < 0 else -2 * (p - PE) if p > PE else 0); q = q if q % 1 else int(q)
    a, s, css, _ = MODS[m].one(c, q); t, Z.CAP = Z.CAP, None
    if sh: b, z = dark(), nosol(); u = slice(max(0, sh), min(W, W + sh)); v = slice(max(0, -sh), min(W, W - sh)); b[:, u], z[:, u] = a[:, v], s[:, v]; a, s = b, z
    return a.copy(), s.copy(), css, [q for q in t if not str(q[2][0]).startswith(('UP:', 'DOWN:'))]
def rock(a, s, m, tone, xb, css): rimmed(a, m, np.clip(tone, .08, 1), -int(xb), 0, (2, 1, 0) if css else (2, 0, 1)); return s | m
def ledge(a, s, xb, cy, css):
    """what parts the two ways: its nose is at xb"""
    u = X - xb - 4; th = 2.6 * np.clip(u / 26, 0, 1) ** .6 + 1.1 * noise(u / 6 + 90, 3) * np.clip(u / 26, 0, 1); m = (u > 0) & (np.abs(Y - cy) < th); return rock(a, s, m, .45 + .55 * (Y - cy < -th + 1.2) + .5 * (fbm(u / 6 + 70, Y / 4) - .5), xb, css)
def narrows(a, s, xb, css, k=1.):
    u = X - xb; g = np.exp(-(u / 15) ** 2) * k; n = fbm(u / 7 + 40, 8) - .5; f = 57.5 - 11 * g - 5 * n * g; c = -1.5 + 7 * g + 6 * n * g; m = ((Y > f) | (Y < c)) & (g > .03); d = np.where(Y > 28, Y - f, c - Y); return rock(a, s, m, .5 + .5 * (d < 1.1) - .03 * d + .7 * (fbm(u / 6 + 50, Y / 4) - .5), xb, css)
def cy(p, low): return 27 + (-38 if low else 38) * float(smooth(4, 48, p))
def both(up, lo, p, k=0):
    """the two ways at once, the ledge at row cy"""
    c = cy(p, k); q = Y < c; return np.where(q, up[0], lo[0]), np.where(q, up[1], lo[1]), c
def one(m, c, i):
    M = MODS[m]
    if c not in '123x': return dark().astype(np.uint8), nosol(), 0, NONE           # (the flights are two screens high: tall.py)
    if c in '123': return M.one(c, i / 2 if i % 2 else i // 2)
    if c == 'x': return M.one(c, i)
    p = step(m, c, i); a, s, css, words = raw(m, c, p); c = c[0]; s1 = WIN[m][c][1]; nx = NEXT[m].get(c)
    if c in FORK[m] and p < 48:
        k, sib = FORK[m][c]; o = raw(m, sib, p); a, s, h = both((a, s), o, p, k) if k == 0 else both(o, (a, s), p, k); s = ledge(a, s, -2 * p, h, css)
    if nx:
        q = p - (s1 - IN); xb = W - 2 * q
        if q >= 0:
            if len(nx) == 2:
                u, l = (raw(m, n, WIN[m][n][0] + q) for n in nx); b, z, h = both(u, l, -1); words += [w for w in u[3] + l[3]]; s_ = z
            else: b, z, _, w = raw(m, nx[0], WIN[m][nx[0]][0] + q); words += w
            hard = X >= xb; near = grow(grow(s | z)); new = np.where(near, hard, (X - xb) / 26 + .5 > bayer(X - int(xb), Y)); a = np.where(new, b, a); s = np.where(hard, z, s); s = narrows(a, s, xb, css, .3 if len(nx) == 2 else 1.)
            if len(nx) == 2: s = ledge(a, s, xb, 27, css)
        if len(nx) == 2 and -46 < q < 26: text(a, 'UP: ' + WAYS[m][0], None, 9, 0 if css else 1); text(a, 'DOWN: ' + WAYS[m][1], None, 38, 0 if css else 1)
    for pp, n, lines, cold in words:
        for j, t in enumerate(lines): text(a, t, None, 16 + 9 * j, 0 if j or cold else 1)
    if c == FLOW[m][0][0] and i < 20: fade(a, 1 - (i + 1) / 21, i)
    return a.astype(np.uint8), s, css, NONE
