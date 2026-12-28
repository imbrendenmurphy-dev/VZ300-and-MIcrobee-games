"""The whole game in one go, on one save, from A NEW GAME to both endings, with the keys only: nothing is poked.  The bird leads; the power is cut at every new island; whoever has no hearts left really is beaten.
py tests/journey.py      LOG=1 as it goes   (build/t/journey.txt)"""
import sys, os; os.environ.setdefault('MOST', '20000'); sys.path[:0] = ['tools', 'tests']
import whole as W, voyage as V, letters as LT, areas as AR, world as WO, story as ST
S = V.S; Lost = V.Lost
class Run(W.Run):
    nopoke = True; name = 'journey'; low = 99; dead = 0; last = 9; stops = 0
    def do(s, *c):
        assert not any(q.startswith('poke') for q in c), c; return super().do(*c)
    def run(s, n):
        super().run(n); h = s.peek(S + 12)[0]
        if s.live and s.where() == 'land':
            if h == 0 and s.last: s.dead += 1; s.mark('*beaten* in ' + s.key_())
            if h < s.last and h <= 30: s.hits = getattr(s, 'hits', 0) + 1
            s.last = h
    live = False
    def alive(s): pass
    def stayday(s, night=0): pass
    def begin(s, *a): pass
    def set(s, *a): pass
    def ask(s): s.tap('FIRE'); s.talk(); s.run(20); s.talk(False)
    def meet(s, x, y, near=6): W.Run.meet(s, x, y, near); s.opt()
    def flags(s): q = s.peek(S, 48); return [f for i, f in enumerate(ST.FLAGS) if (q[11:12] + q[16:17] + q[24:37])[i >> 3] >> (i & 7) & 1]
    def state(s): q = s.peek(S, 48); return q[8:10] + q[11:18] + q[20:41]
    def power(s):
        """off, and on again: is all as it was?"""
        s.settle(); s.tap_c(); s.waitfor('extra'); s.run(40); s.tap('CONCH', 6); s.waitfor('land'); s.run(20); a = s.state()                    # (the chart writes the game down)
        s.live = False; s.p.stdin.write('quit\n'); s.p.stdin.close(); s.p.wait(); s.start(); s.on(); s.down = set(); s.totitle(); s.run(60); s.tap('FIRE', 20); s.waitfor('land', 20); s.settle(); b = s.state(); s.stops += 1
        assert a == b, ('not as it was', [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]); s.live = True
    def to(s, key):
        """to sea, where the bird leads: it must be there"""
        if s.key_() == key: return
        if AR.AREAS[s.peek(S + 8)[0]].inside: s.song('DOWN'); s.settle(); assert s.key_() == 'callow', s.key_(); s.mark('home by the song')
        if s.key_() == key: return
        for i in range(4):
            s.way('BOAT')
            if s.peek(S + 9)[0]: break
            s.blowconch(); s.run(60)                                         # (she lies dry)
        for i in range(4):
            s.tap('FIRE'); s.run(150)
            if s.where() != 'land': break
        s.sail(0, WO.NO[key]); s.waitfor('land', 60); s.settle(); assert s.key_() == key, ('the bird led to', s.key_(), 'not', key); s.mark('== %s   hearts %d of %d, pearls %d, beaten %d times' % (key, s.peek(S + 12)[0], s.peek(S + 20)[0], s.peek(S + 13)[0], s.dead)); s.power()
    def blowconch(s): s.opt(); s.opt(); super().blowconch()
    def song(s, k): s.hold(()); s.run(6); s.tap('CONCH', 6); s.run(12); s.tap(k, 6); s.run(170)
    def wait(s, night):
        for i in range(500):
            if s.peek(S + 10)[0] == night: s.run(60); return
            s.run(50)
        raise Lost('it stays day' if night else 'it stays night')
    def need(s, *f): m = set(f) - set(s.flags()); assert not m, ('has not', m)
def first(s):
    V.Run.play(s); s.live = True; s.need('CONCH', 'SWORD', 'LENS', 'LIT'); s.mark('THE FIRST VOYAGE IS OVER')
def letter(s):
    s.meet(184, 124); s.need('ROD'); s.mark('has the rod')
    s.meet(158, 126); s.need('TUPSAID'); s.mark('has met Tuppence'); s.meet(100, 106); s.need('MAP'); s.mark('has the map')
    s.to('post'); s.meet(118, 92); s.need('ASKED'); s.to('brothers'); s.meet(84, 92); s.way((80, 140)); s.blowconch(); s.meet(176, 92); s.need('HOB', 'NOB'); s.mark('Nob wants soup'); s.wait(1); s.mark('night')
    for i in range(6):
        if s.peek(S + 21)[0] & 1: break
        s.wait(1); s.peek(S + 9)[0] or (s.way((80, 140)), s.blowconch()); s.way('FISH'); s.tap('FIRE')
        try: got = s.fish(lambda k: k == 3 or not s.peek(S + 10)[0]); s.mark('caught %s' % got)
        except Lost: s.hold(()); s.run(20); s.tap('CONCH', 6)
        s.waitfor('land', 20); s.settle()
    assert s.peek(S + 21)[0] & 1, 'no soupfish'; s.peek(S + 9)[0] and (s.way((80, 140)), s.blowconch()); s.meet(176, 92); s.need('PEN'); s.mark('has the pen')
def tom(s):
    s.to('post'); s.meet(118, 92); s.need('LETTER'); s.mark('has the letter'); s.meet(118, 92); s.mark('the stamp: %s' % ('STAMP' in s.flags()))
    s.to('tom')
    for i in range(3):                             # (dawn may come just as we blow: then the next night)
        s.wait(1); s.way((112, 116)); s.tap('CONCH', 8); s.run(200); s.waitfor('land', 150); s.settle()
        if 'TOM' in s.flags(): break
        s.mark('it was day already'); s.wait(0)
    s.need('TOM'); s.mark('OLD TOM IS AWAKE')
def knot(i):
    def f(s):
            s.to(W.OUT[i]); W.chapter(s, i); s.settle(); s.need('M%d' % (i + 1)); s.mark('KNOT %d IS TIED, in %s; hearts %d of %d, beaten %d times, hit %d times' % (i + 1, s.key_(), *[s.peek(S + k)[0] for k in (12, 20)], s.dead, getattr(s, 'hits', 0))); s.power()
    return f
def last(s):
    s.to('callow') if s.key_() != 'callow' else None
    s.live = True; s.peek(S + 9)[0] or s.blowconch(); snap = {}
    old = s.way
    def way(goal, name=None):                      # just before the last guardian: the card is copied, for the other ending
        r = old(goal)
        if s.where() == 'land' and s.key_() == 'cellar2' and not snap: s.settle(); s.power(); snap['dat'] = open(s.sd + '/HALCYON.DAT', 'rb').read(); s.mark('(the card is copied)')
        return r
    s.way = way; W.ebb(s, 'tie'); s.mark('THE END: tied.  hearts %d of %d, beaten %d times, hit %d times' % (*[s.peek(S + k)[0] for k in (12, 20)], s.dead, getattr(s, 'hits', 0))); s.way = old
    s.p.kill(); s.p.wait(); open(s.sd + '/HALCYON.DAT', 'wb').write(snap['dat']); s.live = False; s.start(); s.on(); s.down = set(); s.totitle(); s.run(60); s.tap('FIRE', 20); s.waitfor('land', 20); s.settle(); s.live = True; assert s.key_() == 'cellar2', s.key_(); s.mark('back before the last ring')
    s.fight(6); s.go('S1'); s.tap('FIRE'); W.film(s); s.need('ENDED'); s.mark('THE END: let go.  %s' % s.key_())
    s.ev.append('        power cut %d times; card errors %d; %s' % (s.stops, s.g('errors')[0], ' '.join(s.do('snow'))[-60:]))
STEPS = [first, letter, tom, *map(knot, range(5)), last]
KEEP = 'journey'
def play(s):
    n = int(os.environ.get('FROM', 0))                                      # FROM=3: from what was kept before step 3 (to look for a fault; the proof is the run without it)
    if n: s.p.kill(); s.p.wait(); V.shutil.copyfile('build/t/%s_%d.dat' % (KEEP, n), s.sd + '/HALCYON.DAT'); s.start(); s.on(); s.totitle(); s.run(60); s.tap('FIRE', 20); s.waitfor('land', 20); s.settle(); s.live = True
    for i, f in enumerate(STEPS):
        if i >= n:
            if i: s.settle(); s.power(); V.shutil.copyfile(s.sd + '/HALCYON.DAT', 'build/t/%s_%d.dat' % (KEEP, i)); s.mark('-- step %d' % i)
            f(s)
if __name__ == '__main__':
    r = Run('good'); bad = 0
    try: play(r); print('ALL OF IT, IN ONE GO: %.0f minutes, beaten %d times' % (r.t / 3000, r.dead))
    except (Lost, AssertionError, OSError, StopIteration) as e:
        bad = 1; print('*** %s %s' % (type(e).__name__, e)); print(r.key_(), r.g('hx', 2), 'tide, night', r.peek(S + 9, 2), r.flags(), *r.do('regs', 'screen build/t/lost_journey.png 2'))
    print(*r.ev[-3:], sep='\n'); r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True); sys.exit(bad)
