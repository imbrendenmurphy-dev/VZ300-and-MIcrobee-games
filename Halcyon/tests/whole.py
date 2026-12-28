"""Plays the second half with the keys: the world from the lamp, the five moorings, the Long Ebb, the last ring, both ends.
py tests/whole.py [PART ...]   PART: lamp stair pipes works hold kiln ebb tie go (side by side; each begins with what one has by then);  FILM=1 pictures build/t/w_PART_*.png  LOG=1  CARDKIND=slow"""
import sys, os; sys.path.insert(0, 'tools'); sys.path.insert(0, 'tests')
import voyage as V, letters as LT, areas as AR, story as ST, prove as P, world as WO
from concurrent.futures import ThreadPoolExecutor
S = V.S; Lost = V.Lost; Z = V.L.Z
ORDER = ['stair', 'pipes', 'works', 'hold', 'kiln']; OUT = ['tamber', 'whistle', 'gloam', 'perpetua', 'cinder']; GOT = ['HOOK', 'SAIL', 'LANTERN', 'ANCHOR', 'STILL']; CK = os.environ.get('CARDKIND', 'good')
class Run(LT.Run):
    name = ''; hurts = 0
    def mark(s, t):
        s.ev.append('%5.1f s  %s' % (s.t / 50, t)); V.LOG and print(s.name, s.ev[-1], flush=True)
        if V.FILM: s.do('screen build/t/w_%s_%02d.png 2' % (s.name, s.shot)); s.shot += 1
    def addr(s, n): i = ST.FLAGS.index(n); return (S + 11 if i < 8 else S + 16 if i < 16 else S + 24 + (i - 16) // 8), 1 << (i & 7)
    def has(s, n): a, b = s.addr(n); return bool(s.peek(a)[0] & b)
    def set(s, *n):
        for q in n: a, b = s.addr(q); s.do('poke $%X %d' % (a, s.peek(a)[0] | b))
    def tools(s): t = [q for q in P.TOOLS if s.has(q)]; s.heavy = 'ANCHOR' in t; s.burn = 'LANTERN' in t; return t
    def alive(s):
        h = s.peek(S + 12)[0]
        if h <= 2 or h > 20: s.hurts += 3; s.do('poke $%X 6' % (S + 12))
    def key_(s): return AR.AREAS[s.peek(S + 8)[0]].key
    def settle(s): s.hold(()); s.run(10); s.waitfor('land', 30); s.run(16); s.g('tkon')[0] and s.talk()
    def blowconch(s):
        t = s.peek(S + 9)[0]; s.hold(()); s.run(6)
        for i in range(8):
            s.tap('CONCH', 6)
            if s.has('HOME'): s.run(12); s.tap('CONCH', 6)
            for i in range(30):
                if s.peek(S + 9)[0] != t or s.where() != 'land': s.run(24); return
                s.run(5)
        raise Lost('the conch does nothing in ' + s.key_())
    def said(s, tries=0):
        """0.9.18: the panel says SPACE: HOOK just when SPACE does take us over, whether or not the post is in sight"""
        sys.path.insert(0, '.'); import build as BU
        want = [BU.GL.index(c) for c in 'SPACE: HOOK']; s.hold(()); s.run(12)
        for i in range(60):
            if s.g('msgt', 2) == [0, 0]: break
            s.run(5)
        s.run(8); q = s.g('panwant', 32); says = any(q[j:j + len(want)] == want for j in range(22)); h = 0
        if says: s.run(60); s.do('screen build/t/hook_%s.png 2' % s.key_())
        s.hold(['FIRE'])
        for i in range(8): s.run(1); h |= s.g('hooked')[0]
        s.hold(()); at = s.g('hx', 2)
        if says and not h and tries < 8:                                     # a crab or a gull has come within reach of the blade meanwhile: SPACE was for that, and only then
            e = s.g('ent', 108); f = [e[i:i + 3] for i in range(0, 108, 9)]
            if any(q[0] in (16, 17, 20) and abs(q[1] - at[0]) < 50 and abs(q[2] - at[1]) < 40 for q in f): s.run(40); return s.said(tries + 1)
        if says != bool(h): raise Lost('the panel says %s and the hook does %s in %s at %s' % (says, h, s.key_(), at))
        if says: s.mark('SPACE: HOOK, and over we go, in ' + s.key_())
    def way(s, goal, name=None):
        """there, by whatever it takes (tools/prove.py)"""
        k0 = s.key_(); a = AR.BY[k0]; kind = (a.equ or {}).get('KIND', 0 if a.inside else 1); did = []; bad = 0
        for i in range(90):
            if s.key_() != k0 or s.where() != 'land': return did
            s.alive(); x, y = s.g('hx', 2); st = s.peek(S + 9)[0]; w = P.solve(k0, (x, y), st, goal, s.tools())
            if w is None:
                bad += 1
                if bad > 30: raise Lost('no way in %s from %s, %d to %s' % (k0, (x, y), st, goal))
                s.run(20); continue
            j = next((j for j, q in enumerate(w) if q[3] not in ('go', '')), None)
            if j is None:
                ar = s.area(); s.go(goal, 8 if not isinstance(goal, str) else 0)
                if s.key_() == k0 and s.where() == 'land' and s.area() != ar and s.peek(S + 9)[0] == st: s.run(60); continue        # (night fell on the way, or day broke: go stops for that)
                if s.key_() != k0 or s.peek(S + 9)[0] == st: return did
                continue
            p = w[j - 1]; act = w[j][3]
            if act == 'fly': s.go('VENT') if P.moves(P.solve(k0, (x, y), st, 'VENT', s.tools()) or [(0, 0, 0, 'x')]) == [] and 0 else s.go(p[:2], -1)
            elif act == 'turn' and kind in (2, 3, 5): s.go(p[:2], -1)
            else: s.go(p[:2], -1)
            if s.key_() != k0: return did
            if s.peek(S + 9)[0] != st: continue
            did.append(act)
            if act == 'turn':
                if kind in (1, 6): s.blowconch()
                elif kind == 4:
                    for q in range(80):
                        if s.peek(S + 9)[0] != st: break
                        s.run(5)
                    s.run(20)
                else: s.tap('FIRE'); s.run(30)
            elif act == 'hook': s.face(*w[j][:2]); s.said(); s.run(70)
            else:
                for q in range(100):
                    s.run(4)
                    if not s.g('fly')[0]: break
            s.run(4)
        raise Lost('it takes for ever in ' + k0)
    def own(s): e = s.g('ent', 108); return next((e[i:i + 9] for i in range(0, 108, 9) if e[i] == TOWN), None)
    def fight(s, k):
        s.mark('the guardian'); t0 = s.t; a = AR.BY[s.key_()]; kind = a.equ['KIND']; g = 'G%d' % kind; hits = 0; was = side = -1; near = 12; Szone = [z for z in ('S0',)]
        while not s.has(g):
            if s.t == was: s.run(5); near = max(0, near - 4)       # nothing came of it: a little later, and closer
            was = s.t
            if s.t - t0 > 50 * 150: raise Lost('it does not give up, %s %s' % (g, s.own()))
            if s.g('tkon')[0]: s.talk(); continue                        # (beaten, and told so)
            s.alive(); e = s.own()
            if e is None: s.run(10); continue
            x, y = s.g('hx', 2); st = s.peek(S + 9)[0]; dx, dy = e[1] - x, e[2] - y
            if os.environ.get('TRACE') and kind == int(os.environ['TRACE']): print('   T', s.t, 'me', (x, y), 'st', st, 'hearts', s.peek(S + 12)[0], 'hurt', s.g('hurt')[0], 'it', e, 'hp', s.g('ghp')[0] if 'ghp' in V.SY['land'] else '', flush=True)
            if e[5] & 127:
                if V.FILM and hits == 0: hits = 1; s.mark('dazed')
                if abs(dx) < 17 and abs(dy) < 8 or abs(dy) < 14 and abs(dx) < 9: s.face(e[1], e[2]); s.tap('FIRE', 4); s.run(8)
                else:
                    try: s.go((e[1], e[2]), near, False)
                    except AssertionError: s.run(6)
            elif kind in (1, 6): s.blowconch() if stand(s, x, y, 1 - st) else s.way((128, 178))
            elif kind == 5 and st and (abs(x - 80) > 8 or abs(y - 68) > 8): s.go('S0')              # off the lava before it is hot again
            elif kind == 4 or kind == 5 and st:                                    # nothing to be done yet: stand still, look at it, the shield is up
                w = (dx > 0) if abs(dx) > abs(dy) else (dy > 0) + 2
                if w != side: s.face(e[1], e[2]); side = w
                s.run(4)
            else:
                s.go('S0')
                if s.own() and not s.own()[5] & 127: s.tap('FIRE'); s.run(4)
        s.hold(()); s.mark('it is beaten, after %d s' % ((s.t - t0) // 50)); s.run(60)
    def meet(s, x, y, near=6):
        s.way((x, y + 9)); s.go((x, y + 9), near); s.face(x, y); s.tap('FIRE')
        try: s.talk()
        except V.Lost: s.mark('(stood askew: once more, closer)'); s.go((x, y + 9), 2); s.face(x, y); s.tap('FIRE'); s.talk()
    def opt(s): s.run(20); s.g('tkon')[0] and s.talk()
def stand(s, x, y, st):
    c = AR.BY[s.key_()].painting(st).cells(); return all((lambda v: v == 0 or v >= 16)(c[(y - 1) >> 2, q >> 2]) for q in (x - 4, x + 3))
TOWN = next(int(l.split()[2]) if l.split()[2].isdigit() else 0 for f in ('src/land.asm', 'build/const.inc', 'src/pack.asm') for l in open(f) if l.startswith('T_OWN') or l.split()[:1] == ['T_OWN'])
GLYPHS = 6 + max(int(l.split()[2]) for l in open('build/const.inc') if len(l.split()) > 2 and l.split()[0] == 'G_NOHEART')
def film(s):
    """a film runs; till it is over"""
    for i in range(3): s.run(40); s.mark('film')
    s.waitfor('land', 60)
    for i in range(12):                                                    # (1.0: words of the room before the film were read after it, from where they no longer were)
        w = s.g('panwant', 32); assert max(w) < GLYPHS, ('no letters in the panel after a film', w); s.run(4)
    s.opt()
def chapter(s, i):
    k = ORDER[i]; s.stayday()
    if s.key_() != OUT[i]: s.way('BOAT'); s.tap('FIRE'); s.sail(0, WO.NO[OUT[i]]); s.waitfor('land', 40); s.settle()
    assert s.key_() == OUT[i], s.key_(); s.mark(OUT[i]); s.stayday()
    who = AR.BY[OUT[i]].whos(1, 0); s.meet(*who[0][1:3]); s.mark('talks'); s.way('D0'); s.settle(); assert s.key_() == k + '1', s.key_(); s.mark(k + '1')
    r = AR.BY[k + '1']; c = [w for w in r.whos(0, 0) if w[0] == 8]
    s.way('D1'); s.settle(); assert s.key_() == k + '2', s.key_(); s.mark(k + '2'); c = next(w for w in AR.BY[k + '2'].whos(0, 0) if w[0] == 8)
    for q in range(6):
        s.mark(' '.join(s.way((c[1], c[2] + 9)))); s.face(c[1], c[2]); s.tap('FIRE'); s.talk(False)
        if s.has(GOT[i]): break
    assert s.has(GOT[i]), 'no ' + GOT[i]; s.mark('has the ' + GOT[i]); s.stayday()
    if i == 4: s.hold(()); s.run(300); s.tap('CONCH', 6); s.run(12); s.tap("RIGHT", 6); s.run(170); s.mark("stillness")
    s.mark(' '.join(s.way('D1'))); s.settle(); assert s.key_() == k + '3', s.key_(); s.fight(i + 1)
    ring = next(w for w in AR.BY[k + '3'].whos(0, 0) if w[0] == 1); s.way((ring[1], ring[2] + 9)); s.go((ring[1], ring[2] + 9), 6)
    for near in (6, 3, 1, 0):                                              # (not close enough, no SPACE in the panel: a step nearer)
        s.go((ring[1], ring[2] + 9), near); s.face(*ring[1:3]); s.tap('FIRE'); film(s)
        if s.has('M%d' % (i + 1)): break
    assert s.has('M%d' % (i + 1)), 'not tied'; s.mark('tied')
def before(i):
    """what one has when chapter i begins"""
    f = [q for j in range(i) for q in ('G%d' % (j + 1), 'M%d' % (j + 1), GOT[j])]; return f + (['HOME'] if i else []) + ['HOMETOLD'][:i]
def clouds(s, night):
    """the world from the lamp, dot by dot: the sheet with its clouds, and nothing else but the mark over the place chosen"""
    import lookout as LO, numpy as np
    a = V.SY['extra']; most = 0; s.run(8); seen = int.from_bytes(bytes(s.peek(S + 37, 4)), 'little'); T = LO.stamp(LO.everything()[2 + night], night, [k for k in range(25) if seen >> k & 1])
    for keys in ((), ('DOWN', 'RIGHT'), ('UP',), ('LEFT',), ('DOWN',)):
        s.hold(list(keys)); s.run(110 if keys else 2); s.hold(()); s.run(12); vx, vy = s.peek(a['vx'])[0], s.peek(a['vy'])[0]
        b = np.frombuffer(bytes(s.peek(0x7000, 56 * 32)), np.uint8).reshape(56, 32); I = np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], 2).reshape(56, 128); w = T[vy:vy + 56, vx * 4:vx * 4 + 128]
        most = max(most, int((I != w).sum()))
    s.ev.append('        clouds, night %d: %d dots of a view are not the painted ones (the marks are up to 110)' % (night, most)); assert most <= 120, most
def lamp(s):
    s.begin((13, 40), (16, 255), (12, 5), (20, 5)); s.stayday(); s.set('LAMPSEEN'); s.go('LAMP'); s.hold(()); s.tap('FIRE', 4)
    for i in range(6): s.run(14); s.mark('up')
    s.waitfor('extra'); s.run(60); s.mark('the world'); a = V.SY['extra']; s.do('tmark $%04X' % a['nfields'])
    for k in ('RIGHT', 'UP', 'LEFT', 'DOWN'): s.hold([k]); s.run(90); s.hold(()); s.mark('panned ' + k)
    s.ev += ['        world: ' + l.strip()[:150] for l in s.do('tstats') if 'per frame' in l]; s.tap('FIRE', 6); s.mark('chosen'); s.waitfor('land', 20); s.settle(); s.mark('down again, course %d' % s.peek(S + 42)[0]); assert s.peek(S + 42)[0] < 25
    s.go('LAMP'); s.tap('FIRE', 4); s.waitfor('extra'); s.run(150); clouds(s, 0); s.tap('CONCH', 6); s.waitfor('land', 20); s.settle(); s.mark('and once more')
    s.do('poke $%X 1' % (S + 10)); s.go('LAMP'); s.tap('FIRE', 4); s.waitfor('extra'); s.run(150); s.mark('by night'); clouds(s, 1); s.tap('CONCH', 6); s.waitfor('land', 20)
def ebb(s, end):
    s.begin((13, 40), (16, 255), (12, 8), (20, 8)); s.set(*before(5)); s.stayday(); s.go((100, 112), 4); s.tap('CONCH', 6); s.run(12); s.tap('CONCH', 6); s.run(150); film(s); assert s.has('EBB'); s.mark('the sea is out'); s.way('D0'); s.settle()
    for i in range(6):
        assert s.key_() == 'ebb%d' % (i + 1), s.key_(); s.mark(s.key_()); a = AR.BY[s.key_()]
        for w in a.whos(0, 0):
            if w[0] < 9: s.meet(w[1], w[2]) if w[0] < 8 or 1 else None; s.mark('looks'); s.opt()
        s.way('D1'); s.settle()
    s.mark('under Callow'); s.way('D1'); s.settle(); s.mark('the last ring'); s.fight(6); s.go('S0' if end == 'tie' else 'S1'); s.tap('FIRE'); film(s); assert s.has('ENDED') and s.key_() == 'callow', s.key_(); s.mark('at home again, ' + s.area())
    s.meet(100, 106); s.opt(); s.mark('Nan'); s.way('BOAT'); s.tap('FIRE'); s.waitfor('sea', 20); s.run(200); s.mark('and to sea')
def part(n):
    def play(s):
        s.name = n
        if n == 'lamp': lamp(s)
        elif n in ('tie', 'go'): ebb(s, n)
        else: i = ORDER.index(n); s.begin((13, 40), (16, 255), (12, 5 + i), (20, 5 + i)); s.set(*before(i)); chapter(s, i)
        s.ev.append('        hearts lost to spare %d, card errors %d; %s; %s' % (s.hurts, s.g('errors', 1, s.where())[0], ' '.join(s.do('snow'))[-70:], ' '.join(s.do('sdhits'))[-60:]))
    return play
def one(n):
    R = type('R', (Run,), dict(play=part(n), name=n)); old = V.Run; r = R(CK); r.name = n; bad = ''
    try: r.play()
    except (Lost, AssertionError, OSError) as e:
        bad = '*** %s %s' % (type(e).__name__, e)
        try: bad += ' ' + str(r.key_()) + str(r.g('hx', 2)) + str({n: r.g(n)[0] for n in ('tkon', 'tkfull', 'fly', 'hooked', 'hurt', 'stillt', 'clock', 'held', 'moving', 'swing')}) + ' tide %d ' % r.peek(S + 9)[0] + ' '.join(r.do('regs', 'screen build/t/lost_%s.png 2' % n))
        except Exception: pass
    try: r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True)
    except Exception: pass
    return n, r.ev, bad
if __name__ == '__main__':
    ok = True
    if len(sys.argv) != 2:                                                               # each in a process of its own
        import subprocess
        ps = [(n, subprocess.Popen([sys.executable, 'tests/whole.py', n], stdout=open('build/t/w_%s.txt' % n, 'w'), stderr=subprocess.STDOUT)) for n in sys.argv[1:] or ['lamp'] + ORDER + ['tie', 'go']]
        for n, p in ps: ok &= p.wait() == 0; print(open('build/t/w_%s.txt' % n).read())
        sys.exit(not ok)
    with ThreadPoolExecutor(6) as ex:
        for n, ev, bad in ex.map(one, sys.argv[1:] or ['lamp'] + ORDER + ['tie', 'go']): print('== ' + n, *ev, bad or 'all of it done', sep='\n   '); ok &= not bad
    sys.exit(not ok)
