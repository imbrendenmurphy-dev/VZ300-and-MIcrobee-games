"""Her third shape, the hound: where it lies, how she changes, how fast, what it bites, the thorns, water, guardians, the bell; and the whole castle on one map.   py tests/hound.py [part ...]"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot
import castle as Q
from concurrent.futures import ThreadPoolExecutor
O = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_menu.sym') if len(l.split()) == 2}
def ok(c, t): return ('ok     ' if c else 'WRONG  ') + t
def alone(z): z('until controls 200'); [z('poke $%X 0' % (0xF000 + 11 * i)) for i in range(23)]
def jaws(z): z('until controls 200'); return z.peek('AR_T', 11)                              # (at other times the canvases may lie there)
def start(got=15, w=0, k=Q.KEEP):
    z = bot.VZ(); z.begin(); z('poke got %d' % got)
    if w: z.turn()
    return z.at(k, w)
def put(z, x, y): z.put(x * 4, y * 4); alone(z); z('poke hinv 0'); z('frames 6')
def change(z): z.step('D', 4); z.step('DJ', 4); z.step('', 6)
dog = lambda z: z.peek('hound')[0]
def end(z, r): e = z.peek('errors')[0]; r.append(ok(e == 0, 'no errors')); z.p.kill(); return r
def kennel():
    r = []; z = start(2 | 4)
    for got in (2, 6):
        put(z, 100, 46); z('poke items_got+5 0'); z('poke items_got+5 %d' % (1 << 4)); z('poke got %d' % got); z('poke gate+2 %d' % (got < 4)); z.goto(488, 60); z('frames 8'); z('frames 40'); z.shot('hd_ken%d' % got)
        r.append(ok(bool(z.peek('got')[0] & 8) == (got == 6), 'bars, %s smoke: powers %d, at %d' % ('with' if got == 6 else 'without', z.peek('got')[0], z.word('hx')))); z.tap('F', 6, 40)
    r.append(ok(z.peek('items_got+5')[0] & 128 != 0, 'it is taken for good')); z.shot('hd_empty'); change(z); r.append(ok(dog(z) == 1, 'and she is one')); return end(z, r)
def shape():
    r = []; z = start(7); put(z, 110, 68); W = jaws(z); change(z); r.append(ok(dog(z) == 0, 'without the power nothing happens')); z('poke got 15'); x = z.word('hx'); z.step('R', 40); she = z.word('hx') - x
    put(z, 110, 68); change(z); r.append(ok((dog(z), z.peek('hcurl')[0], z.peek('gate+4')[0]) == (1, 2, 0), 'down and jump: a hound')); x = z.word('hx'); z.step('R', 40); it = z.word('hx') - x; r.append(ok(it > 1.7 * she, 'in 40 fields she runs %d dots, the hound %d' % (she, it)))
    z.tap('W' if 0 else 'F', 4, 20); z('tap W 4'); z('frames 20'); r.append(ok(z.peek('arm')[0] == 0 and dog(z) == 1, 'W changes no jaws')); z.goto(520); z.tap('U', 4, 8); r.append(ok(dog(z) == 0 and z.peek('hcurl')[0] == 0 and jaws(z) == W, 'up: herself, and her weapon as it was: %d %d, %s, %s' % (z.word('hx'), dog(z), W, jaws(z))))
    change(z); change(z); r.append(ok(dog(z) == 0, 'down and jump again: herself')); put(z, 110, 68); change(z); x, y = z.word('hx'), z.word('hy'); z.step('R', 8); top = 999; n = 0; z.step('RJ', 2)
    while n < 40 and (n < 3 or z.peek('hmode')[0]): z.step('RJ' if n < 12 else 'R'); top = min(top, z.word('hy')); n += 1
    r.append(ok(y - top > 14 and z.word('hx') - x > 100, 'a leap: %d rows up, %d dots far' % (y - top, z.word('hx') - x))); put(z, 110, 68); change(z); z.step('J', 12); z.step('', 2); z.tap('J', 4, 2); r.append(ok(z.peek('hmode')[0] == 3 and dog(z) == 0, 'jump in mid-air: the moth')); z.tap('F', 4, 40)
    z('poke got 9'); put(z, 110, 68); change(z); z.step('J', 12); z.step('', 2); v = z.peek('twice')[0]; z.tap('J', 4, 2); r.append(ok(dog(z) == 1 and z.peek('twice')[0] == v, 'no moth: one leap only')); z('frames 40')
    put(z, 143, 60); y = z.word('hy'); z.step('D', 4); z.step('DJ', 4); z.step('', 30); r.append(ok(dog(z) == 0 and z.word('hy') > y, 'from a ledge it is still the way down: %d to %d' % (y, z.word('hy'))))
    put(z, 15, 68) if 0 else put(z, 22, 68); change(z); z.goto(62); z('poke hx %d' % (1084 & 255)); z('poke hx+1 %d' % (1084 >> 8)); z.step('U', 30); r.append(ok(dog(z) == 0 and z.peek('hmode')[0] == 2, 'up before a chain: she climbs')); return end(z, r)
def bites():
    r = []; z = start(8)
    z.put(440, 272); change(z)                                                               # (100, 68): bones walk here
    n = 0
    def bones(): return [i for i in range(23) if (lambda e: e[0] == 1 and e[1] | e[2] << 8 and abs((e[1] | e[2] << 8) - 1024 - z.word('hx')) < 200 and abs((e[3] | e[4] << 8) - 384 - z.word('hy')) < 12)(z.peek('$%X' % (0xF000 + 11 * i), 5))]
    b = bones(); r.append(ok(len(b) > 0, 'somebody is there: %s' % b)); i = b[0] if b else 0
    while n < 200 and z.peek('$%X' % (0xF000 + 11 * i))[0] == 1:
        e = z.peek('$%X' % (0xF000 + 11 * i), 5); d = (e[1] | e[2] << 8) - 1024 - z.word('hx'); z('poke hlife 6'); z.step('R' if d > 24 else 'L' if d < -24 else ('R' if d > 0 else 'L') + ('F' if n % 6 < 3 else ''), 2); n += 1
    r.append(ok(n < 200, 'bitten to pieces after %d pictures' % n)); z('poke hinv 0'); z('poke hlife 6'); z('poke $F000 7'); L = z.peek('hlife')[0]; put(z, 98, 90) if 0 else None; end_ = dog(z); r.append(ok(end_ == 1, 'still a hound')); return end(z, r)
def hurts():
    r = []; z = start(8); put(z, 88, 90); change(z); m = 0
    for i in range(24): z.step('R'); m = max(m, 6 - z.peek('hlife')[0])
    r.append(ok(m == 1 and dog(z) == 1, 'spikes hurt, and she stays what she is: %d' % m)); z.p.kill()
    z = start(8, k=Q.LAKE); put(z, 26, 57) if 0 else put(z, 190, 46); y0 = z.word('hy'); change(z); d = dog(z); wet = 0
    for i in range(200):
        z.step('L')
        if z.peek('hwet')[0]: wet = 1; break
    z.step('', 8); r.append(ok(d == 1 and wet == 1 and dog(z) == 0, 'in the water she is herself (%d %d %d)' % (d, wet, dog(z)))); z.shot('hd_wet'); return end(z, r)
NOOKS = [(k, t, b, [i for i, q in enumerate(Q.W[k].items[t]) if q[0] in (Q.LAMP, Q.HOARD) and min(abs(q[1] - b[1]), abs(q[1] - b[3])) < 6 and abs(q[2] - (Q.CH - b[2] if t else b[4])) < 1]) for k, w in Q.W.items() for b in w.bars if b[0] == Q.BRIAR for t in (0, 1)]; NOOKS = [q for q in NOOKS if q[3]]
def nook(q):
    k, t, (_, x0, y0, x1, y1), it = q; f = Q.CH - y0 if t else y1; bit = 1 << it[0]; n = 'items_got+%d' % (k + 12 * t); r = []; name = '%s %s: ' % (('standing', 'turned')[t], Q.NAMES[k]); z = start(15, t, k)
    def run(shape):
        put(z, x0 - 8, f); shape and shape()
        for i in range(24): z('poke hinv 9'); z.step('R')
        z.step('', 8); return z.word('hx')
    x = run(None); r.append(ok(x < x0 * 4 and not z.peek(n)[0] & bit, name + 'she stops at the thorns, %d < %d' % (x, x0 * 4))); put(z, x0 - 8, f); z.step('J', 8); z.step('', 3); z.step('J', 4)
    for i in range(40): z('poke hinv 9'); z('poke dust 60'); z.step('RD' if z.word('hy') < f * 4 - 1 else 'R')
    r.append(ok(z.word('hx') < x0 * 4 and not z.peek(n)[0] & bit, name + 'so does the moth, %d' % z.word('hx'))); z('frames 60'); z('poke wax 0'); L = z.peek('lifemax')[0]; run(lambda: change(z)); z.shot('hd_nook%d_%d' % (k, t)); r.append(ok(z.peek(n)[0] & bit, name + 'the hound is through, at %d: wax %d, life %d' % (z.word('hx'), z.word('wax'), z.peek('lifemax')[0] - L))); z.tap('F', 6, 40); h = z.ox + x1 * 4 + 8; z('poke hx %d' % (h & 255)); z('poke hx+1 %d' % (h >> 8)); z.tap('U', 4, 8); a = dog(z)
    z.goto(x1 * 4 + 8, 40); 
    if not dog(z): change(z)
    b = dog(z); h = z.ox + (x0 + x1) // 2 * 4; z('poke hx %d' % (h & 255)); z('poke hx+1 %d' % (h >> 8)); z.tap('U', 4, 6); r.append(ok(a == 0 and b == 1 and dog(z) == 1, name + 'behind it she can stand; under it she cannot (%d %d %d)' % (a, b, dog(z)))); z.goto((x0 - 7) * 4, 80); z.tap('U', 4, 8); r.append(ok(dog(z) == 0 and z.word('hx') < x0 * 4 - 12, name + 'and out again, at %d' % z.word('hx'))); return end(z, r)
def upside():
    """the same places in the castle where nothing lies: in, and out again"""
    r = []; k, t, (_, x0, y0, x1, y1), _i = NOOKS[0]; z = start(15, 1 - t, k); z.put((x1 + 2) * 4, (Q.CH - y0 + 3 if 0 else (y1 + 3) if t else (Q.CH - y0)) * 4); alone(z); x = z.word('hx'); change(z); d = dog(z)
    for i in range(80):
        z('poke hinv 9'); z.step('LJ' if i % 20 < 12 else 'L')
        if z.word('hx') < x0 * 4 - 12: break
    r.append(ok(d == 1 and z.word('hx') < x0 * 4 - 8, 'from the bottom of that place, %d, it leaps out: %d %d' % (x, z.word('hx'), z.word('hy')))); return end(z, r)
def guardian():
    r = []; z = start(8, k=Q.KEEP); W = jaws(z); put(z, 60, 19); z.goto(244); change(z) if 0 else None; z('poke hound 0'); put(z, 70, 30); change(z); d = dog(z); z('poke gnum 10'); z('poke gbit 64'); z('poke goto 4'); z('frames 60'); z.tap('F', 6, 60); [z('frames 10') for i in range(60) if not z.peek('guarded')[0]]; z('frames 60'); r.append(ok(d == 1 and dog(z) == 0 and z.peek('guarded')[0] == 1, 'before a guardian she is herself')); z('poke hinv 90'); z.step('', 30); z.step('D', 6); z.step('DJ', 6); z.step('', 6); r.append(ok(dog(z) == 0, 'and stays so')); z.shot('hd_fight')
    z('poke hinv 0'); z('poke hlife 1'); n = 0
    while z.peek('guarded')[0] and n < 300: z.step('', 10); n += 1
    [z.tap('F', 6, 60) for i in range(3)]; r.append(ok(n < 300 and z.peek('guarded')[0] == 0 and jaws(z) == W, 'afterwards she may again')); change(z); r.append(ok(dog(z) == 1, 'and does')); return end(z, r)
def bell():
    r = []; z = start(8); W = jaws(z); put(z, 159, 44); change(z); d = dog(z); z('poke goto 1'); z('until turnview 400'); z('until play.frame 600'); z('frames 90'); r.append(ok(d == 1 and dog(z) == 0 and z.peek('warm')[0] == 1 and jaws(z) == W, 'the bell: herself, in the other castle')); change(z); z.step('R', 10); z.shot('hd_turned'); r.append(ok(dog(z) == 1, 'and a hound there')); return end(z, r)
def whole():
    r = []; z = start(0); z('poke have 2'); [z('poke seen+%d 255' % i) for i in range(288) if i % 144 // 8 >= 6 or i % 8 > 1]; M = lambda: tuple(z.peek('$%X' % O[n])[0] for n in ('wing', 'shown', 'framed')); x = z.word('hx'); z('tap E 5'); z('frames 30'); z('tap W 5'); z('frames 80'); pic = lambda: bytes(z.peek('$6000', 42 * 32)); r.append(ok(M()[:2] == (5, 0), 'W: the whole castle')); z.shot('hd_whole'); W = []
    for k in 'URRDDLLLLUUU': z.tap(k, 5, 20); W.append(M()[0])
    r.append(ok(W == [1, 2, 3, 7, 11, 10, 9, 8, 8, 4, 0, 0], 'from wing to wing, not over the edge: %s' % W)); z('tap W 5'); z('frames 80'); r.append(ok(M()[0] == 0 and z('peek panwant 32') != '', 'a wing never seen does not open')); z.tap('F', 5, 90); r.append(ok(M()[:2] == (8, 1) and z.peek('css')[0] == 16, 'S: turned over')); z.shot('hd_whole1'); z.tap('U', 5, 30); z('tap W 5'); z('frames 40'); z.shot('hd_close'); z.tap('R', 5, 40); r.append(ok(M()[:2] == (5, 1), 'closer, and the wing beside it: %s' % (M(),))); z('tap W 5'); z('frames 40')
    def still():                                                                             # nothing the frame or the marks do may stay: two pictures with the same time are the same
        s = {}
        for i in range(70):
            z('until controls 50'); b = z.peek('blink')[0] & 15; p = pic()
            if s.setdefault(b, p) != p: return False
            z('frames 2')
        return len(s) > 6
    r.append(ok(still(), 'what blinks leaves no trace')); z('tap E 5'); z('frames 40'); z.step('R', 20); r.append(ok(z.word('hx') > x and z.peek('css')[0] == 0, 'E: back, and she runs on')); return end(z, r)
def fast(q):
    """a hound at full speed in every wing: how much of the time the picture keeps up"""
    k, w, seed = q; r = random.Random(seed); z = start(15, w, k); b = Q.W[k].beds[w][0]; put(z, *b); change(z); z('poke errors 0'); z('snowreset'); z('tmark nfields'); d = 'R'; m = 0; far = 0; was = z.word('hx'); same = 0
    for i in range(500):
        z('poke hinv 9'); z('poke hlife 6'); m += dog(z); z.step(d + ('J' if i % 40 < 14 and i % 80 > 40 else '')); x = z.word('hx'); same = same + 1 if x == was else 0; far += min(16, abs(x - was)); was = x
        if same > 4 or i % 160 == 159: d = 'L' if d == 'R' else 'R'; same = 0
        if z.peek('goto')[0] or not dog(z) and i % 20 == 0: z.step('', 6); z.step('D', 4); z.step('DJ', 4)
    s = z('tstats').splitlines()[0]; e = z.peek('errors')[0]; o = ok(e == 0, '%s %s: a hound %d%% of the time, %d dots, %s, errors %d' % (('standing', 'turned')[w], Q.NAMES[k], m / 5, far, s[:90], e)); z.p.kill(); return [o]
if __name__ == '__main__':
    A = dict(kennel=kennel, shape=shape, bites=bites, hurts=hurts, upside=upside, guardian=guardian, bell=bell, whole=whole); A.update({'nook%d' % i: (lambda q=q: nook(q)) for i, q in enumerate(NOOKS)}); A.update({'fast%d_%d' % (k, w): (lambda k=k, w=w: fast((k, w, k + w))) for k in Q.W for w in (0, 1)})
    T = [t for t in A if len(sys.argv) < 2 or any(t.startswith(a) for a in sys.argv[1:])]
    def run(t):
        try: return A[t]()
        except BaseException: import traceback; return ['WRONG  ' + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for t, r in zip(T, p.map(run, T)): print('== ' + t); print('\n'.join(r), flush=True)
