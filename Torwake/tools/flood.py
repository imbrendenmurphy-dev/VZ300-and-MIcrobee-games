"""Where one gets to: used by paint.py, by several processes at once."""
import numpy as np
W = 2048


NUDGE = [(4, 0), (-4, 0), (0, 3), (0, -3), (4, 3), (-4, 3), (4, -3), (-4, -3), (8, 0), (-8, 0), (0, 6), (0, -6), (8, 6), (-8, 6), (8, -6), (-8, -6), (12, 0), (-12, 0), (0, 9), (0, -9)]
def shift(m, dx, dy):
    o = np.zeros_like(m); h, w = m.shape; o[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]; return o
def flood(rooms, start, glass=False, links=()):
    """rooms: one for each age.  links: two places one can go between, and in which ages.  -> where one gets to in each, with the glass or without"""
    N = len(rooms); ok = np.zeros((N,) + rooms[0].shape, bool); a0, x, y = start; HH = ok.shape[1]; assert rooms[a0][y, x // 2], ('start is blocked', start)
    def spread(a, st):
        o = ok[a]; f = rooms[a]
        for y, u in st: o[y, u] = True
        while st:                                                                       # whole runs at a time
            y, u = st.pop(); l = u
            while l > 0 and f[y, l - 1] and not o[y, l - 1]: l -= 1; o[y, l] = True
            q = u
            while q < W // 2 - 1 and f[y, q + 1] and not o[y, q + 1]: q += 1; o[y, q] = True
            for yy_ in (y - 1, y + 1):
                if 0 <= yy_ < HH:
                    m = f[yy_, l:q + 1] & ~o[yy_, l:q + 1]; k = np.flatnonzero(m)
                    if len(k): first = k[np.r_[True, np.diff(k) > 1]]; o[yy_, l + first] = True; st.extend((yy_, l + int(i)) for i in first)
    for a in range(N):
        for p, q, m in links:
            if m >> a & 1: assert rooms[a][p] and rooms[a][q], ('no room at an end', a, (p[1] * 2, p[0]), rooms[a][p], (q[1] * 2, q[0]), rooms[a][q])
    spread(a0, [(y, x // 2)])
    while True:
        n = 0
        for a in range(N):
            for p, q, m in links:
                if m >> a & 1 and ok[a][p] != ok[a][q]: spread(a, [q if ok[a][p] else p]); n += 1
            if glass:
                new = (left := np.logical_or.reduce([ok[b] for b in range(N) if b != a])) & rooms[a]; left &= ~rooms[a]
                for dx, dy in NUDGE:                                                    # no room there: the glass looks for some a step away (NUDGE in tools.asm)
                    m = shift(left, dx // 2, dy) & rooms[a]; new |= m; left &= ~shift(rooms[a], -dx // 2, -dy)
                for y, u in np.argwhere(new & ~ok[a]):
                    if not ok[a][y, u]: spread(a, [(int(y), int(u))]); n += 1
        if not n: return ok
def many(jobs):
    """a list of what to call flood() with -> the answers, worked out side by side"""
    import concurrent.futures as F
    with F.ProcessPoolExecutor(min(6, len(jobs))) as ex: return [q.result() for q in [ex.submit(flood, *j) for j in jobs]]
