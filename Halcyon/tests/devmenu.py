"""The DEV menu: every line of it.  D in a film, the keys to the line, SPACE; is it the place, the hour and the water it says, with what one has by then?  Then C, D: the menu again.   py tests/devmenu.py [1/2]"""
import sys, re; sys.path[:0] = ['tools', 'tests']
import voyage as V, areas as AR, dev, story as ST, cine
from concurrent.futures import ThreadPoolExecutor
S = V.S; P = dev.pages([f[0] for f in cine.FILMS]); DEV = S + 62
def menu(r):
    for i in range(80):
        r.run(10)
        if r.where() == 'land' and r.peek(DEV)[0] & 1 and r.peek(S + 5)[0] == 0 and r.g('rest')[0] == 9: r.run(30); return
    raise V.Lost('no menu')
def chart(r):
    for i in range(4):          # (a crab may push us through a door just then)
        r.do('down C'); r.run(6); r.do('up C')
        for q in range(20):
            if r.where() == 'extra': r.run(60); return
            r.run(10)
    raise V.Lost('no chart')
def start():
    r = V.Run.__new__(V.Run); r.kind = 'good'; r.start(); r.log = []; r.down = set(); r.t = 0; r.ev = []; r.shot = 0; r.joy = False
    r.do('sdsave on' if 0 else 'sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ'); r.run(300); r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); menu(r); r.do('snowreset'); return r
def one(a):
    p, l = a; label, (k, n, lv, x, y, how) = P[p][1][l]; r = None
    try:
        r = start(); back = p > len(P) // 2
        for _ in range(len(P) - p if back else p): r.tap('LEFT' if back else 'RIGHT'); r.run(12)
        for _ in range(l): r.tap('DOWN'); r.run(12)
        assert r.peek(S + 63, 2) == [p, l], ('at line', r.peek(S + 63, 2))
        r.do('screen build/t/dev_p%02d.png 1' % p) if l == 0 else None
        if k == dev.OPT:
            r.tap('FIRE'); r.run(20); assert r.peek(DEV)[0] == 1 | n; r.do('screen build/t/dev_o%d.png 1' % l)
            if n == 2:                         # nothing hurts: among Gull Rock's crabs
                r.do('poke $%X 6' % (S + 63), 'poke $%X 1' % (S + 64)); r.tap('FIRE'); r.waitfor('land'); r.run(60); r.do('poke $%X 1' % (S + 12)); r.run(10); assert r.peek(S + 12)[0] == r.peek(S + 20)[0] > 1
            r.p.kill(); return label, 'good'
        r.tap('FIRE'); r.run(6)
        if k in (dev.FILM, dev.SOUND, dev.NEW):
            r.run(80); f = r.peek(S + 2)[0]; assert k == dev.SOUND and cine.FILMS[f][0] == 'sound0' or k == dev.NEW and cine.FILMS[f][0] == 'open' or f == n, ('film', f); r.do('screen build/t/dev_%02d_%d.png 1' % (p, l)); r.tap('CONCH')
            if k != dev.NEW: menu(r)
            else: r.waitfor('land'); r.talk(); assert r.area() == 'callow_day_high'
        else:
            w = {dev.SEA: 'sea', dev.LAMP: 'extra', dev.FISH: 'extra'}.get(k, 'land')
            for i in range(200):
                r.run(10)
                if r.where() == w and r.ready(w): break
            else: raise V.Lost('never there')
            here = r.peek(S + 8)[0]; r.run(150); r.g('tkon')[0] and w == 'land' and r.talk(); r.run(20); r.do('screen build/t/dev_%02d_%d.png 1' % (p, l)); q = r.peek(S, 65); have = {f for i, f in enumerate(ST.FLAGS) if (q[11:12] + q[16:17] + q[24:37])[i >> 3] >> (i & 7) & 1}
            if k == dev.AREA:
                assert here == n, ('area', here); assert how & 3 == 2 or q[9] == (how & 1) or how == 3, ('tide', q[9]); assert not how & 4 or q[10], 'day'; assert set(dev.LEVELS[lv]) <= have, set(dev.LEVELS[lv]) - have
                a = AR.AREAS[q[8]].painting(q[9]).cells(); hx, hy = r.g('hx', 2); assert all(a[(hy - 1) >> 2, c >> 2] != 1 for c in (hx - 4, hx + 3)), ('in a wall', hx, hy)
            elif k == dev.SEA: assert q[10] == how >> 2 & 1
            if k in (dev.AREA, dev.SEA):       # and back by the chart
                k == dev.AREA and chart(r); r.do('down D'); r.run(8); r.do('up D'); menu(r); assert r.peek(S + 63, 2) == [p, l]
        e = r.g('errors')[0]; sn = ' '.join(r.do('snow'))[-60:].strip(); assert e == 0 and 'snow: 0' in sn, (e, sn); r.p.kill(); return label, 'good'
    except Exception as e:
        o = '*** %s %s' % (type(e).__name__, str(e)[-200:])
        try: o += ' ' + ' '.join(r.do('screen build/t/lost_dev_%d_%d.png 1' % (p, l), 'regs'))[-200:]; r.p.kill()
        except Exception: pass
        return P[p][0] + ': ' + label, o
if __name__ == '__main__':
    J = [(p, l) for p in range(len(P)) for l in range(len(P[p][1]))]; q = sys.argv[1] if len(sys.argv) > 1 else '1/1'; J = J[int(q[0]) - 1::int(q[2])]; bad = 0
    with ThreadPoolExecutor(3) as ex:
        for n, o in ex.map(one, J): bad += o != 'good'; o != 'good' and print(n, o, flush=True)
    print('%d lines, %d wrong' % (len(J), bad)); sys.exit(bad > 0)
