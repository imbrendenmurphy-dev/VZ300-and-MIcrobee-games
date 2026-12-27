"""Can every attack of every guardian be dodged?   py tests/dodge.py [who,..]
Not by trying, but by looking at every way there is: from each place on the floor she sees an attack begin, does nothing for LATE pictures (0.28 s), and then runs, jumps or ducks as well as anybody could; the boxes that hurt, the ledges, and what draws her nearer are read from the finished release/TENEBRAE.DAT.  (Under water she moves otherwise: where it rises, that is said.)
-> for each attack: from how much of the floor there is a way without a scratch; how much of it standing still is; and the longest anybody has to move to be safe"""
import sys, os, numpy as np; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LATE = 7
JUMP = [-6, -10, -14, -18, -20, -23, -24, -25, -26, -25, -25, -23, -21, -19, -15, -12, -7, -2]      # how high she is, picture by picture
def clip(T, late=LATE, pull=None, ledges=((2, 9, 8), (24, 9, 30)), every=None):
    """T = the boxes of each picture.  -> the places (dots) from which there is a way, those where nothing need be done.  Backwards: safe[j][x] = whoever is at x, on her feet (j 0), ducked (1) or so far into a jump (2..), can still get through"""
    X = np.arange(8, 121, 2); n = len(X); J = len(JUMP); H = {}; UP = ledges[0][1] * 4 - 52; shelf = np.any([(X >= a * 4) & (X <= b * 4) for a, _, b in ledges], axis=0); ON = next(k for k in range(9, len(JUMP)) if JUMP[k] >= UP)      # the two ledges, which one can stand on, and fall or jump off
    def hits(B, dy, duck):
        k = tuple(B), dy, duck
        if k not in H:
            e = 51 + dy; d = e - (6 if duck else 12); H[k] = np.zeros(n, bool)
            for b in B:
                if b[1] <= e and b[3] >= d: H[k] |= (b[0] <= X + 3) & (b[2] >= X - 3)
        return H[k]
    near = lambda a: a | np.r_[a[2:], a[-1:], a[-1:]] | np.r_[a[:1], a[:1], a[:-2]]; A = 4 + J      # 0 stands, 1 ducks, 2 and 3 the same up there, 4.. jumps from the floor, A.. from up there
    safe = np.ones((4 + 2 * J, n), bool)
    for t in range(len(T) - 1, -1, -1):
        B = T[t]; dys = [(0, 0), (0, 1), (UP, 0), (UP, 1)] + [(q, 0) for q in JUMP] + [(UP + q, 0) for q in JUMP]; at = [safe[i] & ~hits(B, *d) for i, d in enumerate(dys)]; P = pull and pull[t]
        if P: at = [a[np.clip(np.where(abs(X - P) < 3, np.arange(n), np.arange(n) + np.sign(P - X)), 0, n - 1)] for a in at]
        new = np.empty_like(safe)
        if t < late: new[0] = new[1] = at[0]; new[2] = new[3] = at[2]; new[4:] = True
        else:
            new[0] = near(at[0]) | at[1] | near(at[4]); new[1] = new[0]; walk = np.where(shelf, at[2], at[4 + ON]); new[2] = near(walk) | at[3] | near(at[A]); new[3] = new[2]
            for k in range(J):
                new[4 + k] = near(np.where(shelf, at[2], at[4 + k + 1]) if k == ON - 1 else at[4 + k + 1] if k + 1 < J else at[0]); new[A + k] = near(at[A + k + 1] if k + 1 < J else np.where(shelf, at[2], at[4 + min(J - 1, ON + 1)]))
        safe = new
        if every is not None: every.append(safe)                                             # (from the last picture to the first)
    still = ~np.any([hits(B, 0, 0) for B in T], axis=0); return [int(x) for x in X[safe[0]]], [int(x) for x in X[still]], n
def films():
    """{who: (ledges, [the pictures of each clip: (boxes, sound, shake, water, pull)])}"""
    D = open('release/TENEBRAE.DAT', 'rb'); o = {}
    def unit(u, n=1): D.seek(u * 2048); return D.read(2048 * n)
    for i, w in enumerate(open('build/fights.txt').read().split()):
        S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % w) if len(l.split()) == 2}; b = unit(168 + 2 * (i - 1) if i else 52, 2); c = S['CLIPS'] - 0xE000; g = S['LEDGES'] - 0xE000; L = []; C = []
        while b[g] != 255: L.append(tuple(b[g:g + 3])); g += 3
        for k in range(9):
            q = []
            for u in range(b[c + 3 * k + 2]): e = unit((b[c + 3 * k] | b[c + 3 * k + 1] << 8) + u)[1792:]; q.append(([tuple(e[5 + 4 * h:9 + 4 * h]) for h in range(e[0])], e[40], e[41], e[42], e[43]))
            C.append(q)
        o[w] = L, C
    return o
def judge(q):
    w, a, C, L = q; T = [p[0] for p in C]; pull = [p[4] for p in C]; f = lambda late: clip(T, late, pull, L)
    if not any(T): return 1, 'WRONG  %-11s attack %d hurts nobody' % (w, a)
    ok, still, n = f(LATE); lo, hi = LATE, 40
    while len(ok) == n and hi - lo > 1:
        m = (lo + hi) // 2; lo, hi = (m, hi) if len(f(m)[0]) == n else (lo, m)
    return len(ok) < n, '%-6s %-11s attack %d: first hurts after %.2f s; a way out from %3d%% of the floor%s; safe without moving on %3d%%%s' % ('ok' if len(ok) == n else 'WRONG', w, a, next(i for i, b in enumerate(T) if b) / 25, 100 * len(ok) // n, ', even for who reacts after %.2f s' % (lo / 25) if len(ok) == n else ', none from ' + ' '.join(str(x) for x in range(8, 121, 2) if x not in ok), 100 * len(still) // n, '; water' * any(p[3] for p in C))
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as p: R = list(p.map(judge, [(w, a - 3, C[a], L) for w, (L, C) in films().items() if w in (sys.argv[1:] or [w]) for a in range(4, 9)]))
    print('\n'.join(r[1] for r in R)); print('%d of %d attacks cannot always be dodged' % (sum(r[0] for r in R), len(R))); sys.exit(any(r[0] for r in R))
