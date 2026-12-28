"""Random keys on land (each place, tide, day and night) and at sea, two minutes each, side by side: does it crash, read wrongly, snow, hang?  And: beaten by the crabs, caught by the tide.   py tests/soak.py"""
import sys; sys.path.insert(0, 'tools'); sys.path.insert(0, 'tests')
import voyage as V
from concurrent.futures import ThreadPoolExecutor
S = V.S; EQ = {l.split()[0]: l.split()[2] for l in open('src/state.inc') if len(l.split()) > 2 and l.split()[1] == 'equ'}; at = lambda n: S + int(EQ[n].split('+')[1]) if '+' in EQ[n] else S; SA = at('s_area'); SG = at('s_go')
def start():
    r = V.Run.__new__(V.Run); r.kind = 'good'; r.start(); r.log = []; r.down = set(); r.t = 0; r.ev = []; r.shot = 0; r.joy = False         # (straight from the release, nothing is written: no copies)
    r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ')
    for i in range(400):
        if r.where() == 'land' and r.g('rest')[0] == 9: break
        r.run(5)
    r.totitle(); r.tap('FIRE', 20); r.run(60); r.tap('FIRE', 20); r.waitfor('land'); r.talk(); return r
def goto(r, area):
    """ashore on any island, by way of the chart"""
    r.do('poke $%X 1' % (S + 16)); r.hold(()); r.do('down C'); r.run(6); r.do('up C'); r.waitfor('extra'); r.run(30); r.do('poke $%X %d' % (SA, area), 'poke $%X 2' % SG); r.tap('FIRE'); r.waitfor('land'); r.run(20)
def soak(k):
    seed, flags, night, sea = k[:4]; area = k[4] if len(k) > 4 else 0; V.shutil.rmtree('build/t/sd_good', True) if False else None; r = start(); r.do('poke $%X %d' % (S + 11, flags), 'poke $%X %d' % (S + 10, night)); r.do('snowreset'); r.do('poke $%X 127' % (S + 16)) if area or seed > 7 else None; goto(r, area) if area else None
    if sea: r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea')
    seen = set()
    for i in range(12): r.do('rand 500 %d Q,A,M,COMMA,SPACE,SPACE,RETURN%s' % (seed * 100 + i, ',C' * (seed > 7))); w = r.where(); seen.add(w or 'between'); w == 'land' and seen.add(r.area())
    r.hold(()); alive = False
    for i in range(200):
        w = r.where()
        if w and r.ready(w): alive = True; break
        r.run(20)
    out = 'seed %d flags %d night %d sea %d area %d: %s  seen %s  hearts %d  errors %d  %s' % (seed, flags, night, sea, area, 'alive' if alive else '*** HANGS', ' '.join(sorted(seen)), r.peek(S + 12)[0], r.g('errors')[0], ' '.join(r.do('snow'))[-60:].strip()); r.p.kill(); return out
def beaten(_):
    r = start(); r.do('poke $%X 7' % (S + 11)); r.go('BOAT'); r.tap('FIRE'); r.sail(0); r.waitfor('land'); n = r.area(); r.do('poke $%X 1' % (S + 12)); a = []
    try: r.go((108, 192), 2, fight=False)
    except V.Lost: pass
    for i in range(400):
        a.append(r.peek(S + 12)[0])
        if r.g('tkon')[0]: r.hold(()); r.talk(); r.run(20); out = 'beaten: hearts %s, then %s with %d hearts' % (sorted(set(a)), r.area(), r.peek(S + 12)[0]); r.p.kill(); return out
        r.hold(['LEFT' if i & 2 else 'RIGHT']); r.run(5)         # standing still behind the shield nothing would ever happen
    r.do('screen build/t/beaten.png 2'); r.p.kill(); return '*** never beaten'
def tide(_):
    r = start(); r.do('poke $%X 3' % (S + 11)); r.go((100, 112), 4); r.conch(); r.go((64, 194), 12); r.do('screen build/t/tide0.png 2'); r.tap('CONCH', 8); r.run(300); r.talk(False); p = r.g('hx', 2); r.do('screen build/t/tide1.png 2'); a = r.area(); r.go((100, 112), 4); r.p.kill(); return 'caught by the tide: put at %s in %s, and can walk home' % (p, a)
def place(i):
    """random keys in place i, with everything one can have"""
    r = start(); r.do('poke $%X 31' % (S + 11), 'poke $%X 255' % (S + 16), *['poke $%X 255' % (S + 24 + k) for k in range(1)]); goto(r, i); r.do('snowreset'); seen = {r.area()}
    for k in range(6): r.do('rand 500 %d Q,A,M,COMMA,SPACE,SPACE,RETURN' % (i * 100 + k)); w = r.where(); w == 'land' and seen.add(r.area())
    r.hold(()); ok = False
    for k in range(200):
        w = r.where()
        if w and r.ready(w): ok = True; break
        r.run(20)
    e = r.g('errors')[0]; n = ' '.join(r.do('snow'))[-60:].strip(); r.p.kill(); return '%-10s %s  errors %d  %s  seen %s' % (AR.AREAS[i].key, 'alive' if ok else '*** HANGS', e, n if n.startswith('snow: 0') else '*** ' + n, ' '.join(sorted(seen)))
import areas as AR
if __name__ == '__main__':
    part = [q for q in sys.argv[1:] if '/' in q]                           # places 1/3: a third of all places
    jobs = [(place, i) for i in range(len(AR.AREAS))][int(part[0][0]) - 1::int(part[0][2])] if part else [(beaten, 0), (tide, 0)] if 'quick' in sys.argv else [(soak, (1, 1, 0, 0)), (soak, (2, 3, 0, 0)), (soak, (3, 7, 1, 0)), (soak, (4, 15, 1, 0)), (soak, (5, 7, 0, 1)), (soak, (6, 7, 1, 1)), (soak, (7, 15, 1, 1)), (soak, (8, 31, 0, 0, 3)), (soak, (9, 31, 1, 0, 4)), (soak, (10, 31, 0, 0, 5)), (soak, (11, 31, 1, 1)), (soak, (12, 31, 0, 1)), (beaten, 0), (tide, 0)]
    with ThreadPoolExecutor(4) as ex:
        F = [ex.submit(f, a) for f, a in jobs]; bad = 0
        for f in F:
            try: o = f.result()
            except Exception as e: o = '*** %s %s' % (type(e).__name__, str(e)[-300:])
            print(o, flush=True); bad |= '***' in o or 'CRASH' in o
    sys.exit(bad)
