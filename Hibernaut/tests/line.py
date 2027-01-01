"""The line, and the tops of the vines: the way across the slag in the Foundry by rings alone; every vine climbed and walked off to both sides that have a floor, and climbed down again from there.   py tests/line.py [n]
Every picture is held against tests/Pilot.cs; whatever differs is a mistake in one of them."""
import sys, os, subprocess; sys.path.insert(0, 'tests'); from ride import *
VINES = [(r, x0, y0, x1, y1) for r, q in enumerate(REG) for k, x0, y0, x1, y1 in q.warm if k == VINE]; N = 5
def vines(n):
    z = VZ([], 'vine%d' % n); first = True; bad = 0
    for r, x0, y0, x1, y1 in VINES[n::N]:
        c = REG[r].cells(1, range(9)); d = z.begin((r, x0 + 1, y0), 255 & ~128 | (128 if r == 7 else 0), 1023 & ~(1 << WIND) & ~(1 << LINE), tuple((r, i) for i in range(len(REG[r].walls))), tuple(a for a in range(8) if REG[a].boss), tuple((r, i) for i in range(len(REG[r].items)))) if first else d; first = False
        z.poke(restx=x0 * 4 + 6, resty=y0 * 4, restr=r, goto=2, warms=127 | (128 if r == 7 else 0)); z('frames 30'); [z.tap(F) or z('frames 20') for _ in range(3)]; d = z.on(); ok = []
        if (d['hy'], d['hmode']) != (y0 * 4, 0): print('  NOT STANDING ON', NAMES[r], x0, y0, d['hy'], d['hmode']); bad += 1; z.shot('bad'); continue
        def again(): z.poke(restx=x0 * 4 + 6, resty=y0 * 4, restr=r, goto=2); z('frames 30'); [z.tap(F) or z('frames 20') for _ in range(3)]; z.on(); z.many(['poke ents+%d 0' % (i * 10) for i in range(24)]); return z.on()
        for side, a, b in (('left', x0 - 2, x0 - 1), ('right', x1, x1 + 1)):
            if c[y0, a if side == 'left' else b] not in (1, 2) or np.isin(c[y0 - 4:y0, a:b + 1], SOLID).any(): continue
            d = again(); k = L if side == 'left' else R_; back = R_ if side == 'left' else L
            for _ in range(4): d = z.on(k)
            ok.append(side if d['hy'] == y0 * 4 and d['hmode'] == 0 else side + ' FELL')                                                  # walked off, on the level
            for _ in range(20):
                if x0 * 4 <= d['hx'] < x1 * 4: break
                d = z.on(back)
            d = z.stop()
            for _ in range(24): d = z.on(D)
            low = d['hy']; mode = d['hmode']
            for _ in range(60):
                d = z.on(U)
                if d['hmode'] == 0 and d['hy'] == y0 * 4: break
            ok.append('down %d and up again%s' % (low - y0 * 4, '' if d['hy'] == y0 * 4 and d['hmode'] == 0 and low > y0 * 4 + 11 else ' FAILED (%d, %d, mode %d, curl %d)' % (d['hx'] - x0 * 4, d['hy'], d['hmode'], d['hcurl'])))
        good = ok and not any(w.isupper() for q in ok for w in q.split()); bad += not good; print('%-13s vine at %3d, top %2d: %s' % (NAMES[r], x0, y0, ', '.join(ok) or 'NO FLOOR BESIDE IT'), flush=True)
    print('vines: %d wrong' % bad); print(z.end()); z.p.kill(); return bad
def slag():
    """over the river by keys alone: Q looks up, S goes; and hanging there , chooses the next one and S goes"""
    z = VZ([], 'line'); d = z.begin((3, 96, 30), 0, 0b101111, (), (), ((3, 0),)); d = z.on(R_); n = 0
    for _ in range(3): d = z.on(R_)
    for _ in range(8): d = z.on(U)
    z.shot('aim'); d = z.on(U | F); rings = []
    for _ in range(300):
        d = z.on()
        if d['hmode'] == 5 and (not rings or rings[-1] != d['hx']): rings.append(d['hx']); z.shot('r%d' % len(rings)); [z.on() for _ in range(3)]; z.on(R_); z.on(); z.shot('s%d' % len(rings)); z.on(F); n = 0
        n += 1
        if n > 40: break
    print('rings, one after another:', rings); d = z.on(F | R_); print('hurt:', z.hits); assert rings[:3] == [434, 498, 562] and len(rings) >= 3, rings; print(z.end())
    # then across the whole of it by a plan, every picture compared
    z.off = 0; z.poke(restx=96 * 4, resty=120, goto=2); z('frames 30'); [z.tap(F) or z('frames 20') for _ in range(3)]; d = z.on(); d = z.to(150 * 4 + 4, 156 * 4, 120, 121, 1, most=6000000); d = z.to(228 * 4 + 8, 236 * 4, 112, 113, 1, most=6000000); print('across the slag: %d pictures, off the plan %d times, hurt %d times' % (z.pics, z.off, z.hits)); z.p.kill(); assert z.off == 0; return 0
if __name__ == '__main__':
    if len(sys.argv) > 1: sys.exit(bool(slag() if sys.argv[1] == 'line' else vines(int(sys.argv[1]))))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: rs = list(ex.map(lambda a: subprocess.run([sys.executable, 'tests/line.py', str(a)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), ['line', *range(N)]))
    for r in rs: print(r.stdout)
    sys.exit(any(r.returncode for r in rs))
