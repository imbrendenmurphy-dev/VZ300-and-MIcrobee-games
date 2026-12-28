"""What 0.9.7 brought: the first sight of Callow's light from the sea (once: the music stops, a word), ticks on the map, and the DEV menu only by CTRL and D.   py tests/polish.py [light|dev|map|paper|pick|pickw|lamp|soup|beams|by|on|to|home|leave|leap|barrel]"""
import sys, subprocess; sys.path[:0] = ['tools', 'tests']
import voyage as V, whole as W, letters as LT, areas as AR
S = V.S; F = V.ST.FLAGS; flag = lambda r, n: (lambda i: r.peek(S + 24 + i // 8 - 2)[0] >> (i & 7) & 1)(F.index(n))
def end(r): r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True)
def light():
    r = LT.Run('good'); r.begin((13, 25), (16, 255)); r.do('poke $%X 1' % (S + 10), 'poke $%X 0' % (S + 18)); r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea'); a = V.SY['sea']; r.run(150); assert not flag(r, 'SAWLIGHT')
    for n, v in (('bx', 2948), ('by', 2820)): r.do('poke $%X %d' % (a[n] + 1, v & 255), 'poke $%X %d' % (a[n] + 2, v >> 8))
    r.hold(['RIGHT', 'FIRE']); r.run(30); ang = lambda: (lambda b: (b[0] | b[1] << 8) - 65536 * (b[1] > 127))(r.peek(a['lampang'], 2))
    for i in range(300):
        if abs(ang()) < 25: break
        r.run(4)
    r.hold(()); m = []
    for i in range(300):
        r.run(4); m.append((flag(r, 'SAWLIGHT'), r.peek(a['momt'])[0], r.peek(a['hush'])[0]))
        if m[-1][0] and not m[-1][1] and len([1 for q in m if q[1]]) > 5: break
    q = [x for x in m if x[1]]; assert len(q) > 60 and all(x[2] == 2 for x in q[1:]), ('no quiet', len(q)); r.run(900); assert r.peek(a['momt'])[0] == 0; print('light: seen, quiet for %d fields, once' % (len(q) * 4)); end(r)
def dev():
    for keys, want in ((['D'], 0), (['CTRL', 'D'], 1)):
        r = V.Run.__new__(V.Run); r.kind = 'good'; r.log = []; r.start(); r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ')
        for q in ['frames 300'] + [x for k in keys for x in ('down ' + k, 'frames 4')] + ['frames 8'] + ['up ' + k for k in keys[::-1]] + ['frames 800']: r.do(q)
        got = r.peek(S + 62)[0] & 1; assert got == want, (keys, got); print('dev: %s %s' % ('+'.join(keys), 'opens it' if got else 'does not')); r.p.kill(); r.p.wait()
def map_():
    r = W.Run('good'); r.begin((13, 40), (16, 255), (12, 5), (20, 5)); r.stayday(); r.set('MAP', *[F[i] for i in AR.found()[2]]); [r.do('poke $%X 255' % (S + 37 + j)) for j in range(3)]; r.run(10); r.tap_c(); r.waitfor('extra'); r.run(60)
    import chart as CH, world as WO; got = []
    b = r.peek(0x7000, 56 * 32); dot = lambda x, y: b[y * 32 + x // 4] >> (6 - 2 * (x & 3)) & 3; have = lambda fl: all((lambda q: q[0] >> (i & 7) & 1)(r.peek(S + (11 if i < 8 else 16 if i < 16 else 24 + i // 8 - 2))) for i in fl)
    for k, (x, y) in enumerate(CH.SPOT): got.append((any(all((dot(x + e + i, y - 5 + j) == 1) == ((i, j) in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2))) for j in range(3) for i in range(3)) for e in (8, 9)), have(AR.found()[k])))      # (drawings stand on even dots)
    no = [WO.PLACES[k][0] for k, (g, w) in enumerate(got) if g and not w]; hid = [WO.PLACES[k][0] for k, (g, w) in enumerate(got) if w and not g]
    r.do('screen build/t/po_map.png 2'); print('map: %d stars, %s without reason, not to be seen %s (the frame, the sail and the bird lie over up to three)' % (sum(g for g, _ in got), no, hid)); assert not no and len(hid) <= 3 and sum(g for g, _ in got) >= 2; end(r)
def paper():
    """0.9.14: the map is sea where one has been and paper where not, dot for dot, by day and by night"""
    import chart as CH, numpy as np
    for night, known in ((0, (0, 1, 2, 3, 15, 24)), (1, range(25)), (1, (0,))):
        r = W.Run('good'); r.begin((13, 40), (16, 255), (12, 5), (20, 5), (11, 31), (10, night)); r.stayday(); r.set('MAP'); [r.do('poke $%X %d' % (S + 37 + j, sum(1 << (k & 7) for k in known if k >> 3 == j))) for j in range(4)]; r.run(10); r.tap_c(); r.waitfor('extra'); r.run(60)
        b = np.array(r.peek(0xC000, 1), np.uint8); b = np.array(r.peek(0x7000, 56 * 32), np.uint8).reshape(56, 32); I = (b[:, :, None] >> np.array([6, 4, 2, 0]) & 3).reshape(56, 128); want = CH.seen(known); d = I != want
        x, y = CH.SPOT[0]; d[y - 16:y + 6, x - 16:x + 16] = False                                    # (the frame, the sail)
        for k in known: x, y = CH.SPOT[k]; d[max(0, y - 7):y + 3, x + 3:x + 13] = False               # (stars, the bird)
        for k in range(25): x, y = CH.SPOT[k]; d[max(0, y - 7):y + 3, x + 3:x + 13] &= k in known or d[max(0, y - 7):y + 3, x + 3:x + 13].sum() > 45
        print('paper: night %d, %d known, %d dots wrong' % (night, len(known), d.sum())); r.do('screen build/t/po_paper%d_%d.png 2' % (night, len(known))); assert not d.any(), np.argwhere(d)[:8]; end(r)
def put(r, x, y, h):
    a = V.SY['sea']
    for n, v in (('bx', int(x)), ('by', int(y))): r.do('poke $%X %d' % (a[n] + 1, v & 255), 'poke $%X %d' % (a[n] + 2, v >> 8))
    r.do('poke $%X %d' % (a['hd'] + 1, int(h) & 255))
def land(what):
    """0.9.8: one lands where one steers, and sails by where one does not; and every landing is seen"""
    import world as WO, math, cine
    CL = [n for n, _ in cine.clips()]; at = lambda k: WO.AT[WO.NO[k]]; brg = lambda p, q: math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) * 256 / 360; a = V.SY['sea']
    for k, off, night in dict(by=[('bazaar', 85, 0), ('bazaar', -85, 0)], on=[('bazaar', 0, 0), ('cinder', 40, 1)], to=[('post', None, 0)], home=[('callow', 0, 1)])[what]:
        r = W.Run('good'); r.begin((13, 25), (16, 255), (11, 31)); r.do('poke $%X %d' % (S + 10, night), 'poke $%X 0' % (S + 18)); r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea'); r.run(150); x, y = at(k); want = 'brothers' if k == 'post' else k
        if k == 'post': P = at('brothers'); h = brg((x, y), P); put(r, x + 300 * math.sin(h * math.pi / 128), y + 300 * math.cos(h * math.pi / 128), h)
        else: P = (x + off, y + 900 if abs(off) > 80 else y); put(r, x + off, y - (420 if abs(off) > 80 else 600), 0)
        path = []; f = None
        for n in range(1500):
            b = r.peek(a['bx'], 6); p = (b[1] | b[2] << 8, b[4] | b[5] << 8); w = (brg(p, P) - r.peek(a['hd'] + 1)[0] + 128) % 256 - 128; path.append(p)
            if r.peek(0x8000, 2) == [0xC3, 0x06]: f = CL[r.peek(S + 2)[0]]; break
            if r.where() != 'sea' or k != 'post' and p[1] > y + 260: break
            r.hold({'FIRE'} | ({'RIGHT'} if w > 3 else {'LEFT'} if w < -3 else set())); r.run(4)
        near = round(min(math.dist(p, at(want)) for p in path)); t0 = r.t
        if f:
            for i in range(60):
                if i == 14: r.do('screen build/t/po_%s.png 2' % want)
                if r.where() == 'land': break
                if what == 'home' and i == 8: r.hold(()); r.run(4); r.tap('CONCH', 6)     # RETURN does cut it short
                elif what != 'home': r.hold(['FIRE'] if i & 1 else ())                  # SPACE pressed over and over, or held, does not
                r.run(10)
            r.hold(()); r.settle(); assert r.key_() == want, r.key_(); assert (r.t - t0 > 230) == (what != 'home'), ('how long', r.t - t0)
        print('%-8s %4s beside: %s, nearest %d' % (want, off, 'film %s' % f if f else 'sailed by', near)); assert f == (None if off and abs(off) > 80 else 'n_home' if what == 'home' else ('n_' if night else 'd_') + want), f; end(r)
def leave():
    """0.9.14: one leaves an island 285 units from its middle, looking away; and whoever turns right round, or a quarter, and sails on does not land there again"""
    import world as WO, math
    from concurrent.futures import ThreadPoolExecutor
    a = V.SY['sea']; A = WO.AT[0]
    def one(j):
        sail, turn, key = j; r = W.Run('good'); r.begin((13, 25), (16, 255), (11, 31), (20, 63)); r.do('poke $%X 0' % (S + 10), 'poke $%X 0' % (S + 18)); r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea')
        def far(): b = r.peek(a['bx'], 6); return math.dist((b[1] | b[2] << 8, b[4] | b[5] << 8), A)
        for i in range(400):
            r.run(1)
            if 1 < far() < 1000: r.run(2); break
        d0 = near = far(); h = r.peek(a['hd'] + 1)[0]; tot = 0; t0 = r.t; got = None
        while r.t - t0 < 1000:
            n = r.peek(a['hd'] + 1)[0]; tot += abs((n - h + 128) % 256 - 128); h = n; r.hold(({key} if tot < turn else set()) | ({'FIRE'} if sail else set())); r.run(6)
            if r.where() != 'sea': got = (r.t - t0) / 50; break
            near = min(near, far())
        end(r); return j, round(d0), round(near), got
    with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, [(s, t, k) for s in (0, 1) for t, k in ((256, 'LEFT'), (256, 'RIGHT'), (64, 'LEFT'), (128, 'RIGHT'))]))
    for (s, t, k), d, n, g in out: print('leave: %s, turned %d to the %s: begins %d out, never nearer than %d, %s' % ('sail trimmed' if s else 'loose', t * 360 // 256, k.lower(), d, n, 'lands after %.1f s' % g if g else 'not back in 20 s'))
    assert all(abs(d - 285) < 9 for _, d, _, _ in out) and not any(g for (_, t, _), _, _, g in out if t != 128) and all(g is None or g > 3 for _, _, _, g in out)
def leap():
    """0.9.15: let go of the sail as a swell comes and one leaps: also half a second early, or a little late; not long before, not after, and not with the sail held in"""
    from concurrent.futures import ThreadPoolExecutor
    a = V.SY['sea']
    def one(ds):
        out = []; r = W.Run('good'); r.begin((13, 25), (16, 255), (11, 31)); r.do('poke $%X 0' % (S + 10), 'poke $%X 0' % (S + 18)); r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea'); r.run(150)
        for d in ds:
            put(r, 2600, 2000, 20); r.do('poke $%X 28' % a['wd'], 'poke $%X 28' % a['wto']); r.hold(['FIRE']); r.run(200); r.do('poke $%X 150' % a['swd']); t = n = 0; up = False
            while t < 400 and not 0 < r.peek(a['swd'])[0] <= max(d, 1): r.run(1); t += 1
            got = r.peek(a['swd'])[0]; r.hold(['FIRE'] if d < 0 else ())
            for i in range(110):
                r.run(1); h = 0 < r.peek(a['jz'] + 1)[0] < 128; n += h and not up; up = h
            out.append((d if d < 0 else got, n))
        end(r); return out
    L = [110, 100, 60, 56, 50, 44, 38, 32, 26, 20, 14, 10, 3, -1]
    with ThreadPoolExecutor(4) as ex: q = sorted(sum(ex.map(one, [L[i::4] for i in range(4)]), []), reverse=True)
    print('leap: let go so far from the swell, leaps:', q); assert all(n == (10 <= d <= 45) for d, n in q if not (45 < d < 90 or 3 < d < 10)), q
def barrel():
    """0.9.17: a barrel sailed over splashes, gives three pearls (99 at most) and says how many that makes"""
    import math
    a = V.SY['sea']; r = W.Run('good'); r.begin((13, 25), (16, 255), (11, 31)); r.do('poke $%X 0' % (S + 10), 'poke $%X 0' % (S + 18)); r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea'); r.run(150); h = 20 * math.pi / 128
    for have, want in ((7, 10), (98, 99), (99, 99)):
        put(r, 2600, 2000, 20); x, y = round(2600 + 90 * math.sin(h)), round(2000 + 90 * math.cos(h)); r.do('poke $%X %d' % (S + 13, have), *['poke $%X %d' % (a['BARREL'] + i, v) for i, v in ((0, x & 255), (1, x >> 8), (2, y & 255), (3, y >> 8), (8, 1))], 'poke $%X 0' % (a['BARREL'] + 18)); splash = 0
        for i in range(120):
            r.run(3)
            if r.peek(S + 13)[0] != have or not r.peek(a['BARREL'] + 8)[0]: splash = r.peek(a['splasht'])[0]; break
        got = r.peek(S + 13)[0]; r.run(6); r.do('screen build/t/po_barrel0.png 2'); r.run(50); words = r.peek(a['panwant'], 32); i = 26; r.do('screen build/t/po_barrel.png 2'); n = V.ST.SEA['m_pearl'].index('00'); print('barrel: %d pearls, then %d; splash %d; it says %s' % (have, got, splash, words[n:n + 2])); assert got == want and splash > 3 and words[n:n + 2] == [want // 10, want % 10]; r.run(130)
    end(r)
def lamp():
    """0.9.8: whoever comes up to the lamp the first time sees it lit (from the DEV menu too, where it burns already); after that, the world from there"""
    import cine
    r = W.Run('good'); r.begin((13, 25), (16, 255), (12, 5)); r.go('LAMP'); r.tap('FIRE'); r.run(150); f = cine.clips()[r.peek(S + 2)[0]][0]; assert f == 'lamp' and r.peek(0x8000, 2) == [0xC3, 0x06], f; r.waitfor('land', 60); r.run(700); r.do('screen build/t/po_lamp.png 2'); r.settle(); r.opt() if hasattr(r, 'opt') else None; assert flag(r, 'LAMPSEEN') and r.peek(S + 10)[0] == 1, 'it is night then (0.9.13)'
    r.tap('FIRE'); r.waitfor('extra'); r.run(100); r.do('screen build/t/po_lamp2.png 2'); print('lamp: film, words, and the second time the world'); end(r)
def pick(how):
    """0.9.14: every one of the 25 can be reached with the keys and chosen, found or not; and the pointer is all there each time"""
    import chart as CH, world as WO, lookout as LO, fish as FI, numpy as np
    x = V.SY['extra']; bad = []; at = {(p[2], p[3]): k for k, p in enumerate(WO.PLACES)}
    def one(cells):
        for c, w in cells:
            r = W.Run('good'); r.begin((13, 40), (16, 255), (12, 5), (20, 5), (11, 31)); r.stayday(); r.set('MAP', 'LAMPSEEN'); [r.do('poke $%X %d' % (S + 37 + j, 1 if j == 0 else 0)) for j in range(4)]; r.do('poke $%X 255' % (S + 42)); k = at[c, w]
            if how == 'map':
                r.run(10); r.tap_c(); r.waitfor('extra'); r.run(60)
                for key, n in (('RIGHT' if c > 1 else 'LEFT', abs(c - 1)), ('UP' if w > 1 else 'DOWN', abs(w - 1))):
                    for i in range(n): r.tap(key, 6); r.run(12)
            else:
                r.go('LAMP'); r.tap('FIRE', 4); r.waitfor('extra'); r.run(260); u, v = LO.SPOT[k]; tx, ty = min(max(0, u - 64), 256) // 4, min(max(0, v - 28), 152) // 2 * 2
                for i in range(200):
                    q = r.peek(x['vx'], 2); h = ({'RIGHT'} if q[0] < tx else {'LEFT'} if q[0] > tx else set()) | ({'UP'} if q[1] > ty else {'DOWN'} if q[1] < ty else set())
                    if not h: break
                    r.hold(h); r.run(2)
                r.hold(()); r.run(12)
            got = r.peek(x['chosen'])[0]; seen = 0
            for z in range(4):                                            # the pointer: all of its dots, at one moment or another
                r.run(9); b = np.array(r.peek(0x7000, 56 * 32), np.uint8).reshape(56, 32); I = np.full((90, 160), 9, np.uint8); I[16:72, 16:144] = (b[:, :, None] >> np.array([6, 4, 2, 0]) & 3).reshape(56, 128)
                if how == 'map': shapes = [(np.array([1, 0, 2, 3, 255])[np.minimum(CH.frame(i), 4)], CH.SPOT[k][0] - 12, CH.SPOT[k][1] - 6, 1) for i in (0, 1)]
                else: q = r.peek(x['vx'], 2); shapes = [(np.array([1, 0, 2, 3, 255])[np.minimum(FI.HERE, 4)], LO.SPOT[k][0] - q[0] * 4 - 5, LO.SPOT[k][1] - q[1] - 18, 2)]
                for a, X, Y, s in shapes:
                    for e in range(-s, s + 1): t = I[16 + Y:16 + Y + a.shape[0], 16 + X + e:16 + X + e + a.shape[1]]; seen = max(seen, ((t == a) | (a == 255)).mean())
            if (c, w) in ((0, 4), (4, 4), (1, 4), (4, 0)): r.do('screen build/t/po_pick_%s%d.png 2' % (how, k))
            r.tap('FIRE', 6); r.waitfor('land'); r.settle(); to = r.peek(S + 42)[0]
            if got != k or to != k or seen < .97: bad.append((WO.PLACES[k][0], got, to, round(seen, 2)))
            end(r)
    from concurrent.futures import ThreadPoolExecutor
    cells = sorted(at)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, [cells[i::4] for i in range(4)]))
    print('%s: 25 places, not to be chosen or the pointer not whole: %s' % (how, bad)); assert not bad
def soup():
    """0.9.8: with Nob waiting, by day no soupfish comes and the panel says why; by night they come, and it says nothing"""
    X = V.SY['extra']; r = W.Run('good'); r.begin((13, 40), (12, 5), (20, 5), (16, 15)); r.stayday()
    for night in (0, 1):
        r.do('poke $%X %d' % (S + 10, night), 'poke $%X 0' % (S + 18)); r.go('FISH'); r.tap('FIRE'); r.waitfor('extra'); r.run(20); kinds = set(); words = set()
        for n in range(170):
            b = r.peek(X['fish'], 27); kinds |= {b[j] for j in (0, 9, 18) if b[j] != 255}; r.run(20); words.add(tuple(r.peek(X['panwant'], 32)))
        want = tuple(r.peek(X['p_dark'], 32)); assert (want in words) == (not night), 'the word'; assert (3 in kinds) == bool(night), kinds; r.do('screen build/t/po_soup%d.png 2' % night); r.tap('CONCH', 6); r.waitfor('land'); r.settle()
    print('soup: only by night, and by day it says so'); end(r)
def beams():
    """0.9.9: Callow's light sweeps the island by night once it is lit, and not before, nor by day; and the game keeps its pace"""
    r = W.Run('good'); r.begin((13, 40), (12, 5), (20, 5), (11, 23), (10, 1)); r.stayday(); r.go('LAMP'); L = V.SY['land']; r.settle(); lim = {}
    def swing():
        """how many different pictures in one turn of the light, and how many pictures in 128"""
        c = r.g('clock')[0]; t0 = r.t; seen = set()
        for i in range(64): seen.add(tuple(r.peek(0x7000, 20 * 32))); r.run(4)
        return len(seen), (r.g('clock')[0] - c) % 256 * 256 / (r.t - t0)
    out = swing(); r.do('poke $%X 31' % (S + 11)); lit = [swing()]
    for goal in ((100, 115), (170, 132)): r.way(goal); r.hold(()); r.stayday(); r.run(30); lit.append(swing())
    r.do('poke $%X 0' % (S + 10)); day = swing(); print('beams: lamp out %s, lit %s, by day %s (different pictures, pictures of 128)' % (out, lit, day))
    assert out[0] < 4 and day[0] < 4 and all(a >= 12 and b > 120 for a, b in lit); end(r)
if __name__ == '__main__': dict(light=light, dev=dev, map=map_, lamp=lamp, soup=soup, beams=beams, paper=paper, leave=leave, leap=leap, barrel=barrel, pick=lambda: pick('map'), pickw=lambda: pick('world'), **{k: (lambda k=k: land(k)) for k in ('by', 'on', 'to', 'home')})[sys.argv[1]](); print('all of it done')
