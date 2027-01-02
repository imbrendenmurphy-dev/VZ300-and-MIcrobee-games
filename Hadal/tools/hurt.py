"""The one at the end of each mile, hit: the same picture of the same film, but it is alight and knocked back two dots.  The game shows two of these at every hit (`ask` in src/game.asm)."""
import numpy as np
import mile1, mile2, mile3, mile4, mile5, mile6, film
from paint import grow
MODS = [mile1, mile2, mile3, mile4, mile5, mile6]; DRAWS = [(film, 'angler'), (mile2, 'hermit'), (mile3, 'worm'), (mile4, 'boss'), (mile5, 'engine'), (mile6, 'below')]
def one(m, c, i):
    M, n = DRAWS[m]; real = getattr(M, n); got = []
    def draw(a, *k, **q): b = a.copy(); r = real(a, *k, **q); got.append((b, r if m == 0 else r[0])); return r
    setattr(M, n, draw)
    try: a, s, css, _ = MODS[m].one(c, i / 2 if i % 2 else i // 2)
    finally: setattr(M, n, real)
    b, sol = got[0]; b = b.astype(np.uint8); a = a.astype(np.uint8); it = (np.asarray(sol, bool) | (a != b)); hot = np.array([[1, 1, 0, 3], [0, 0, 1, 3]][css], np.uint8)[a]; out = b.copy(); out[:, 2:][it[:, :-2]] = hot[:, :-2][it[:, :-2]]; rim = grow(it) & ~it; out[:, 2:][rim[:, :-2]] = 2; return out
if __name__ == '__main__':
    from paint import png
    fr = []; cs = []
    for m, M in enumerate(MODS):
        for c in '123'[:M.PHASES][-1:]:
            for i in (90, 130): a, _, k, _ = M.one(c, i // 2); fr += [a.astype(np.uint8), one(m, c, i)]; cs += [k, k]
    png(fr, cs, 'build/hurt.png', 4, 2)
