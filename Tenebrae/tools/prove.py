"""Can the game be finished whatever is taken first, and is there nowhere to be trapped?   py tools/prove.py [-v]     build/plan.png then shows where she can stand with everything (brown)
Every set of powers she can have is tried, in whatever order.  For each, from the first coffin: everything she can reach, through the bells, in both castles; and from every such place there must be a way back to a bell.
At the end every candle, lamp and hoard must be in reach.  (Spikes count as no way at all, and her jumps as a little weaker than they are.)"""
import numpy as np, os, subprocess, sys, hashlib
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from castle import *
EXE = 'build/prove.exe'; J, M, C, S, V, H, LONG = 1, 2, 4, 8, 16, 32, 64; NEED = 9; CACHE = {}; R4 = CH * 4
def build():
    if not os.path.exists(EXE) or os.path.getmtime(EXE) < os.path.getmtime('tools/prover/Prove.cs'): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:build\\prove.exe', 'tools\\prover\\Prove.cs'])
def grid(t, pw):
    c = world(t)
    for p, k in ((C, CRACK), (S, GRILLE), (V if t else 0, VEIL), (H, BRIAR)):
        if pw & p: c[c == k] = AIR
    return c
def kept(f): z = np.load(f); return tuple(z[k].astype(np.int32) for k in ('comp', 'a', 'b'))
def solve(sets):
    """for each (castle, powers): platforms (rows x cells), who reaches whom.  Kept in build/reach from run to run"""
    os.makedirs('build/reach', exist_ok=True); todo = []; src = open('tools/prover/Prove.cs', 'rb').read()
    for t, pw in sets:
        if (t, pw) in CACHE: continue
        c = grid(t, pw); assert not pw & H or pw & M, 'the hound without the moth: Prove.cs knows her only as something as low as the moth'; moves = pw & 3 if not pw & M else M | (4 if pw & LONG else 0)                                   # (she who flies needs no second jump)
        f = 'build/reach/%s.npz' % hashlib.md5(c.tobytes() + bytes([moves]) + src).hexdigest()
        if os.path.exists(f): CACHE[t, pw] = kept(f)
        else: same = f in [q[3] for q in todo]; todo.append((t, pw, c, f, moves, same))
    if not todo: return
    late = [q for q in todo if q[5]]; todo = [q for q in todo if not q[5]]
    with open('build/worlds.bin', 'wb') as o:
        o.write(np.array([CW * COLS, CH * ROWS, len(todo)], np.int32).tobytes())
        for t, pw, c, f, moves, _ in todo: o.write(np.array([moves], np.int32).tobytes() + c.tobytes())
    subprocess.check_call(['build\\prove.exe', 'build/worlds.bin', 'build/reach.bin']); d = np.fromfile('build/reach.bin', np.int32); p = 0; N = CW * COLS * R4 * ROWS
    for t, pw, c, f, *_ in todo:
        n = d[p]; p += 1; comp = d[p:p + N].reshape(-1, CW * COLS); p += N; a, b = [], []
        for i in range(n): k = d[p]; a += [i] * k; b.append(d[p + 1:p + 1 + k]); p += 1 + k
        a = np.array(a, np.int32); b = np.concatenate(b); np.savez(f, comp=comp.astype(np.int16), a=a.astype(np.int16), b=b.astype(np.int16)); CACHE[t, pw] = comp, a, b
    for t, pw, c, f, *_ in late: CACHE[t, pw] = kept(f)
def glob(k, t, x, y): c, r = slot(k, t); return c * CW + x, r * CH + y
def at(comp, x, y, r=3, up=4): q = comp[max(0, y * 4 - up):y * 4 + 1, max(0, x - r):x + r + 1]; return set(np.unique(q[q >= 0]).tolist())
def flood(n, a, b, start):
    m = np.zeros(n, bool); m[list(start)] = True; k = -1
    while m.sum() != k: k = m.sum(); m[b[m[a]]] = True
    return m
def whole(pw):
    """both castles and the bells between them.  The turned castle's platforms are numbered after the standing one's -> platforms, n0, n, from, to, each bell's"""
    c = [CACHE[t, pw][0] for t in (0, 1)]; n0 = int(c[0].max()) + 1; n = n0 + int(c[1].max()) + 1; a = [CACHE[t, pw][1] + n0 * t for t in (0, 1)]; b = [CACHE[t, pw][2] + n0 * t for t in (0, 1)]; bells = set()
    for k, w in W.items():
        for t in (0, 1) if w.bell else ():
            x, y = glob(k, t, w.bell[0], w.bell[1 + t])
            for i in at(c[t], x, y, 4):
                bells.add(i + n0 * t); ys, xs = np.nonzero(c[t] == i)
                for X, Y in set(zip(xs[abs(xs - x) <= 5].tolist(), ys[abs(xs - x) <= 5].tolist())):      # rung: she falls from where she stood, in the other castle
                    q = c[1 - t][R4 * ROWS + 16 - Y:, X]; f = np.nonzero(q >= 0)[0]
                    if len(f): a.append(np.array([i + n0 * t])); b.append(np.array([int(q[f[0]]) + n0 * (1 - t)]))
    return c, n0, n, np.concatenate(a), np.concatenate(b), bells
def main():
    build(); v = '-v' in sys.argv; todo = [0]; seen = set(); bad = 0; end = None
    while todo:
        solve([(t, pw) for pw in todo for t in (0, 1)]); nxt = set()
        for pw in todo:
            seen.add(pw); c, n0, n, a, b, bells = whole(pw); m = flood(n, a, b, at(c[0], *glob(KEEP, 0, 22, 30))); near = lambda k, t, x, y: any(m[i + n0 * t] for i in at(c[t], *glob(k, t, x, y))); stands = [np.isin(c[t], np.nonzero(m[n0:] if t else m[:n0])[0]).reshape(CH * ROWS, 4, -1).any(1) for t in (0, 1)]
            things = {(k, t, i): (kd, near(k, t, x, y)) for k, w in W.items() for t in (0, 1) for i, (kd, x, y) in enumerate(w.items[t])}; organ = near(KEEP, 0, 150, 44); candles = sum(kd == CANDLE and r for kd, r in things.values()) + organ
            wings = [k for k in W if any(stands[t][slot(k, t)[1] * CH:slot(k, t)[1] * CH + CH, slot(k, t)[0] * CW:slot(k, t)[0] * CW + CW].any() for t in (0, 1))]; trap = m & ~flood(n, b, a, [i for i in bells if m[i]])
            if v: print('powers %-5s wings %2d candles %2d things %d of %d  platforms %d%s' % (''.join(l for i, l in enumerate('JMCSVH') if pw >> i & 1), len(wings), candles, sum(r for _, r in things.values()), len(things), m.sum(), '  NO WAY BACK from %d' % trap.sum() if trap.any() else ''), flush=True)
            told = {}
            for i in np.nonzero(trap)[0]:
                t = int(i >= n0); ys, xs = np.nonzero(c[t] == i - n0 * t); r = ys[0] // R4; k = xs[0] // CW + 4 * (2 - r if t else r); bad += 1; told.setdefault((NAMES[k], 'turned' if t else 'standing'), []).append((int(xs.min()) % CW, int(xs.max()) % CW, int(ys.min()) % R4 // 4))
            for q, l in told.items(): print('   trapped with %d: %s %s, %d places: x, x, y' % (pw, *q, len(l)), sorted(l, key=lambda q: q[2])[:: max(1, len(l) // 6)][:7])
            more = {pw | {MOTH: M, CENSER: C, SMOKE: S, HOUND: H}.get(kd, 0) for kd, r in things.values() if r} | ({pw | J} if organ else set()) | ({pw | V} if candles >= NEED else set()); nxt |= more
            if pw == 63: end = things, wings, candles, len(bells); picture(stands)
            elif more <= {pw}: print('STUCK with powers %d: %d candles' % (pw, candles)); bad += 1; picture(stands)
        todo = sorted(nxt - seen)
    if not end: raise SystemExit('the end is never reached')
    long = [pw | LONG for pw in seen if pw & H]; solve([(t, pw) for pw in long for t in (0, 1)])           # the hound leaps further than she does, and may take wing from there: does that lead anywhere new?
    for pw in long: c, n0, n, a, b, _ = whole(pw); f = [int(flood(q[2], q[3], q[4], at(q[0][0], *glob(KEEP, 0, 22, 30))).sum()) for q in (whole(pw & ~LONG), (c, n0, n, a, b))]; f[0] == f[1] or print('THE HOUND GETS FURTHER with powers %d: %s' % (pw & 63, f)); bad += f[0] != f[1]
    miss = [(NAMES[k], 'turned' if t else 'standing', *W[k].items[t][i]) for (k, t, i), (_, r) in end[0].items() if not r] + [(NAMES[k], 'never entered') for k in W if k not in end[1]]
    for q in miss: print('OUT OF REACH', q)
    if bad or miss: raise SystemExit('not proved: %d' % (bad + len(miss)))
    print('proved: %d sets of powers, all ten wings, %d candles and the last one, all %d things in reach, and a way back from everywhere' % (len(seen), end[2], len(end[0])))
if __name__ == '__main__': main()
