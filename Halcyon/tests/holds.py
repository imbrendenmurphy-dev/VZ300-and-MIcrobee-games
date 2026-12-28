"""0.9.19: the hook never puts one into a wall or the water: from many places of every room with posts, looking every way, SPACE is pressed, and one ends on ground.   py tests/holds.py [places per room]"""
import sys, random; sys.path[:0] = ['tools', 'tests']
import voyage as V, whole as W, areas as AR, devboss as B, devmenu as T; from concurrent.futures import ThreadPoolExecutor
S = V.S; L = V.SY['land']; N = int((sys.argv[1:] + ['60'])[0])
def one(key):
    r = B.Run(); R = random.Random(key); bad = []; n = 0
    try:
        r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ'); r.run(300); r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); T.menu(r); no = AR.BY[key].no; pg, ln = next((p, l) for p, (_, ls) in enumerate(T.P) for l, (_, b) in enumerate(ls) if b[:2] == (T.dev.AREA, no))
        for _ in range(pg): r.tap('RIGHT'); r.run(12)
        for _ in range(ln): r.tap('DOWN'); r.run(12)
        r.tap('FIRE'); r.waitfor('land'); r.settle(); assert r.key_() == key, r.key_(); r.set('HOOK')
        for st in (0, 1):
            a = AR.BY[key]; c = a.painting(st).cells(); f = (c == 0) | (c >= 16); ok = lambda x, y: 4 <= x < 252 and bool(f[(y - 1) >> 2, (x - 4) >> 2] and f[(y - 1) >> 2, (x + 3) >> 2]); posts = [w[1:3] for w in a.whos(st, 0) if w[0] == 15]
            if r.peek(S + 9)[0] != st:                           # (out of hearts: one begins the room anew, in the state we want)
                r.do('poke $%X %d' % (S + 9, st), 'poke $%X 0' % (S + 12)); r.run(30); r.talk(); r.run(100); r.settle(); assert (r.key_(), r.peek(S + 9)[0]) == (key, st), (r.key_(), st)
            r.do('snap a')
            P = [(x, y, w) for x in range(8, 248, 2) for y in range(6, 222) if ok(x, y) and c[(y - 1) >> 2, x >> 2] == 0 for w in range(4) for q in posts if (abs(q[0] - x) < 18 and 8 < abs(q[1] - y) < 74 and w < 2 and (w == 0) == (q[1] > y)) or (abs(q[1] - y) < 18 and 12 < abs(q[0] - x) < 100 and w > 1 and (w == 3) == (q[0] > x))]
            for x, y, w in R.sample(P, min(N, len(P))):
                r.do('restore a', 'poke $%X %d' % (L['hx'], x), 'poke $%X %d' % (L['hy'], y), 'poke $%X %d' % (L['way'], w), 'poke $%X 9' % (S + 12)); r.down = set(); r.run(2); r.do('down ' + r.key('FIRE')); h = 0
                for i in range(6): r.run(2); h |= r.g('hooked')[0]
                r.do('up ' + r.key('FIRE'))
                for i in range(40):
                    if not r.g('hooked')[0]: break
                    r.run(4)
                if h:
                    n += 1; p = r.g('hx', 2)
                    if not ok(*p): bad.append((st, (x, y), w, p))
        return key, n, bad[:4]
    except Exception as e: return key, n, '*** %s %s' % (type(e).__name__, str(e)[-300:])
    finally: r.p.kill()
if __name__ == '__main__':
    keys = [a.key for a in AR.AREAS if any(w[0] == 15 for w in a.whos(0, 0))]; wrong = 0
    with ThreadPoolExecutor(4) as ex:
        for k, n, b in ex.map(one, keys): wrong += bool(b); print('%-9s %3d times over: %s' % (k, n, b or 'always on ground'), flush=True)
    sys.exit(wrong > 0)
