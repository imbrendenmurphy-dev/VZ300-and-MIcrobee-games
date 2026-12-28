"""Plays what is new in 0.2 with the keys, from the morning after the lamp: Brann's rod, the Last Post, the brothers, the soupfish by night, the letter, Old Tom.
py tests/letters.py [KIND ...]   as tests/voyage.py;  FILM=1: pictures build/t/y_*.png"""
import sys, os; sys.path.insert(0, 'tools'); sys.path.insert(0, 'tests')
import voyage as V
S = V.S; Lost = V.Lost
class Run(V.Run):
    def begin(s, *pokes):
        for i in range(400):
            if s.where() == 'land' and s.g('rest')[0] == 9: break
            s.run(5)
        s.totitle(); s.tap('FIRE', 20); s.run(60); s.tap('FIRE', 20); s.waitfor('land', 150); s.talk(); s.do('snowreset')
        s.do('poke $%X 31' % (S + 11)); i = V.ST.FLAGS.index('MAP'); s.do('poke $%X %d' % (S + 8 + 16 + i // 8 - 2, 1 << (i & 7))); [s.do('poke $%X %d' % (S + a, v)) for a, v in pokes]
    def ask(s): s.tap('FIRE'); s.talk(); s.run(20); s.talk(False)
    def meet(s, x, y, near=6): s.go((x, y + 9), near); s.face(x, y); s.ask()
    def stayday(s, night=0):
        """so that the clock does not turn while we test something else"""
        s.do('poke $%X 0' % (S + 18))
    def fish(s, until, most=240):
        """by the rules: keep the lure moving, strike when it bites, hold unless it pulls.  until(kind) -> enough"""
        s.waitfor('extra'); s.mark('fishing'); g = lambda n, k=1: s.g(n, k, 'extra'); t0 = s.t; got = []; last = None; a = SY['extra']; s.do('tmark $%04X' % a['nfields'])
        while s.t - t0 < most * 50:
            d = g('doing')[0]; b = s.peek(S + 17)[0]
            if d == 0:
                ly = g('lurd')[0]; want = 32; s.hold(['DOWN'] if ly < want else ['UP'] if (s.t // 20) % 2 else ['DOWN']) ; s.run(4)
            elif d == 1: s.hold(()); s.run(2)
            elif d == 2: s.mark('it bites') if last != 2 else None; s.hold(['FIRE']); s.run(4)
            else:
                if last != 3: s.mark('on the hook')
                s.hold(() if g('runs')[0] else ['FIRE']); s.run(2)
            last = d
            if d == 3 and g('doing')[0] == 0 and s.g('msgt', 1, 'extra')[0] == 0:
                s.hold(()); s.run(40); k = g('got')[0]; got.append(k); s.mark('caught kind %d' % k); s.run(30)
                for i in range(20):
                    s.tap('FIRE', 4); s.run(6)
                    if g('got')[0] == 255: break
                if until(k): break
        else: raise Lost('no luck: %s' % got)
        s.ev += ['        fishing: ' + l.strip()[:150] for l in s.do('tstats') if 'per frame' in l]; s.hold(()); s.run(10); s.tap('CONCH', 6); return got
SY = V.SY
def play(s):
    f2 = lambda: s.peek(S + 16)[0]; s.begin((13, 25)); s.meet(184, 124); assert f2() & 1, 'no rod'; s.mark('has the rod')
    s.tap_c(); s.waitfor('extra'); s.run(20); s.mark('the chart'); s.tap_c(); s.run(20); s.mark('the book'); s.tap('FIRE'); s.waitfor('land', 9); s.mark('back')
    s.go('BOAT'); s.tap('FIRE'); s.sail(0, 3); s.waitfor('land', 40); assert s.area() == 'post_day_high', s.area(); s.mark('the Last Post'); s.stayday(); s.meet(118, 92); assert f2() & 2, 'not asked'
    s.meet(138, 106); s.go((150, 140), 5); s.conch(); s.go((84, 196), 8); s.face(84, 204); s.ask(); s.mark('the chest'); assert True; s.go((150, 140), 5); s.conch(); s.go('BOAT'); s.stayday(); s.tap('FIRE'); s.sail(0, 4); s.waitfor('land', 40)
    assert s.area() == 'brothers_day_high', s.area(); s.mark('the brothers'); s.stayday(); s.meet(84, 92); s.go((80, 140), 5); s.conch(); s.meet(176, 92); assert f2() & 12 == 12, f2(); s.mark('Nob'); s.do('poke $%X 198' % (S + 18))
    for i in range(80):
        if s.peek(S + 10)[0]: break
        s.run(10)
    else: raise Lost('it never gets dark')
    s.run(60); s.mark('night'); s.go((80, 140), 5); s.conch(); s.go('FISH'); s.tap('FIRE'); got = s.fish(lambda k: k == 3); assert s.peek(S + 21)[0] == 1; s.waitfor('land', 9); s.mark('has the soupfish, %s' % got); s.stayday(); s.go((80, 140), 5); s.conch(); s.meet(176, 92); assert f2() & 16, 'no pen'; s.run(20); s.mark('soup'); s.meet(160, 92)
    s.go((80, 140), 5); s.conch(); s.go('BOAT'); s.tap('FIRE'); s.stayday(); s.sail(0, 3); s.waitfor('land', 40); s.mark('the post by night'); s.meet(118, 92); assert f2() & 32, 'no letter'; s.mark('the letter'); s.meet(118, 92); assert f2() & 128 and s.peek(S + 12)[0] == 5, 'no stamp'; s.mark('the stamp')
    s.go('BOAT'); s.tap('FIRE'); s.waitfor('sea'); s.run(100); s.do('poke $%X 149' % (S + 18)); s.run(150); s.mark('the sun comes up')
    for i in range(80):
        if s.where() == 'sea' and s.peek(S + 10)[0] == 0: break
        s.run(10)
    else: raise Lost('it never gets light')
    s.waitfor('sea'); s.run(30); s.mark('day at sea'); s.tap('CONCH', 6); got = s.fish(lambda k: True); s.waitfor('sea', 9); s.mark('back at sea'); s.do('poke $%X 199' % (S + 18)); s.sail(0, 2); s.waitfor('land', 40)
    while not s.peek(S + 10)[0]: s.run(50)
    s.mark('Old Tom, ' + s.area()); s.meet(214, 110, 8); s.go((112, 116), 6); s.tap('CONCH', 8); s.run(200); s.mark('film')
    for q in range(6): s.run(100); s.mark('film')
    s.waitfor('land', 150); s.talk(); assert f2() & 64, 'he sleeps on'; s.mark('Old Tom is awake'); s.meet(214, 110, 8); s.mark('his eye')
    s.ev.append('        hearts %d pearls %d fish %02X, card errors %d; %s' % (*s.peek(S + 12, 2), s.peek(S + 17)[0], s.g('errors')[0], ' '.join(s.do('snow'))[-70:]))
Run.play = play
def tap_c(s): s.hold(()); s.run(4); s.do('down C'); s.run(6); s.do('up C'); s.run(4)
Run.tap_c = tap_c
if __name__ == '__main__': V.Run = Run; sys.exit(V.main())
