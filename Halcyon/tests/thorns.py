"""Can every bramble be hit without somebody beginning to talk?  From some spot one can stand on: blade in reach, nobody within talking distance (src/land.asm: facing).   py tests/thorns.py"""
import sys; sys.path[:0] = ['tools']
import areas as AR, dungeon, ebb, isles_a, isles_b, land as L
bad = 0; n = 0
for a in AR.AREAS:
    for st in (0, 1):
        for nt in (0, 1):
            try: W = a.whos(st, nt)
            except Exception: continue
            br = [w for w in W if w[0] == 14]; ppl = [w for w in W if 0 < w[0] < 14]
            if not br: continue
            c = a.painting(st).cells(); ok = lambda x, y: all((lambda v: v == 0 or v >= 16)(c[(y - 1) >> 2, q >> 2]) for q in (x - 4, x + 3)); open_ = {w[1:3] for w in br}
            for b in br:
                n += 1; near = [(x, y) for x in range(b[1] - 16, b[1] + 17, 2) for y in range(b[2] - 12, b[2] + 13) if 6 < x < 250 and 4 < y < 220 and ok(x, y) and (abs(x - b[1]) in range(9, 15) and abs(y - b[2]) < 5 or abs(x - b[1]) < 5 and abs(y - b[2]) in range(6, 12))]
                free = [p for p in near if not any(abs(p[0] - o[1]) < 15 and abs(p[1] - o[2]) < 13 for o in ppl)]
                if near and len(free) * 2 < len(near): bad += 1; print('%s, tide %d, night %d: bramble at %s: %d places to stand, %d where nobody talks' % (a.key, st, nt, b[1:3], len(near), len(free)))
print('%d brambles looked at, %d wrong' % (n, bad)); sys.exit(bad > 0)
