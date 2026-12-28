"""Calls at every place, at both tides, by day and by night; talks to everybody, opens every chest, stands on every spot.   py tests/isles.py [N of 5]   NAMES=pear,goat"""
import sys, os; sys.path.insert(0, 'tests')
import subprocess
if len(sys.argv) < 2 and not os.environ.get('NAMES'):
    ps = [subprocess.Popen([sys.executable, 'tests/isles.py', str(i)], stdout=open('build/t/i_%d.txt' % i, 'w'), stderr=subprocess.STDOUT) for i in range(5)]; r = [p.wait() for p in ps]; [print(open('build/t/i_%d.txt' % i).read()) for i in range(5)]; sys.exit(any(r))
import whole as W, voyage as V, areas as AR, world as WO, prove as P, story as ST
S = V.S; Lost = V.Lost; me = sys.argv[1] if len(sys.argv) > 1 else '9'; SEA = V.SY['sea']
names = os.environ['NAMES'].split(',') if os.environ.get('NAMES') else [p[0] for p in WO.PLACES][int(me)::5]
def warp(s, to):
    """to sea, and at once near that place"""
    if s.where() == 'land': s.stayday(); s.mark('tide %d' % s.peek(S + 9)[0]); s.peek(S + 9)[0] or s.blowconch(); s.mark('tide %d' % s.peek(S + 9)[0]); s.settle(); s.mark('tide %d' % s.peek(S + 9)[0]); s.way('BOAT'); s.peek(S + 9)[0] or (s.blowconch(), s.settle()); s.tap('FIRE')
    s.do('poke $%X %d' % (S + 42, WO.NO[to])); s.waitfor('sea', 30); x, y = WO.AT[WO.NO[to]]; y -= 700; x += 40
    for a, v in ((SEA['bx'], x), (SEA['bx'] + 3, y)): s.do('poke $%X 0' % a, 'poke $%X %d' % (a + 1, v & 255), 'poke $%X %d' % (a + 2, v >> 8))
    s.run(150); s.sail(0, WO.NO[to]); s.waitfor('land', 40); s.settle()
    assert s.key_() == to, (s.key_(), to)
def look(s, key):
    a = AR.BY[key]
    for tide in (1, 0):
        if s.peek(S + 9)[0] != tide:
            s.tap('CONCH', 6); s.run(12); s.tap('CONCH', 6); s.run(130); s.opt()
            if s.where() != 'land' or s.key_() != key: s.settle()
            if s.peek(S + 9)[0] != tide: s.mark('%s: the tide does not turn' % key); break
        s.mark('%s %s' % (key, 'high' if tide else 'low')); e = s.g('ent', 108); n = 0
        for i in range(0, 108, 9):
            w, x, y = e[i:i + 3]
            if not (0 < w < 14) or P.solve(key, tuple(s.g('hx', 2)), tide, (x, y + 8), s.tools()) is None: continue
            s.alive()
            try: s.meet(x, y); n += 1; s.mark('%s: %s' % (key, 'chest' if w >= 8 else a.people[w - 1][0]))
            except AssertionError: s.mark('%s: cannot stand by %d' % (key, w))
            s.opt(); s.settle()
            if s.key_() != key: return
def play(s):
    s.name = 'isle' + me; s.begin((13, 90), (16, 255), (12, 8), (20, 8), (8 + 43, 0)); s.set(*W.before(3), 'STILL', 'SUN'); s.stayday()
    for n in names:
        if n != 'callow':
            if n == 'quiet': s.do('poke $%X 1' % (S + 10))
            warp(s, n)
        s.do('poke $%X 90' % (S + 13)); look(s, n)
        if s.key_() == n and AR.BY[n].nights:                                            # and by the other light
            s.do('poke $%X %d' % (S + 18, 199)); s.run(60)
            for i in range(40):
                if s.g('tkon')[0]: s.talk()
                s.run(10)
            s.waitfor('land', 20); s.stayday(); s.mark('%s, night %d' % (n, s.peek(S + 10)[0])); look(s, n)
            if n != 'quiet': s.do('poke $%X 0' % (S + 10))
    s.ev.append('        hearts lost to spare %d, card errors %d; %s; %s' % (s.hurts, s.g('errors', 1, s.where())[0], ' '.join(s.do('snow'))[-70:], ' '.join(s.do('sdhits'))[-60:]))
W.part = lambda n: play
if __name__ == '__main__':
    n, ev, bad = W.one('isle' + me); print('== ' + ' '.join(names), *ev, bad or 'all of it done', sep='\n   '); sys.exit(bool(bad))
