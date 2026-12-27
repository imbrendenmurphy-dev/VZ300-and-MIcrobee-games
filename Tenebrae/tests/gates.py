"""What is new with the whole castle: every way from wing to wing, cracked walls, bars and smoke, great candles, the veil, the last candle, saving in another wing.   py tests/gates.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok
def zid(z): z('until controls 200'); return z.peek('z_id')[0]
def strong(z):
    """full of life, and nobody to disturb the test"""
    z('until controls 200'); z('poke lifemax 12'); z('poke hlife 12'); [z('poke $%X 0' % (0xF000 + 11 * i)) for i in range(23)]
def cross(w, ks):
    """through every way that leaves these wings to the right or downwards, and back: on foot, or by chain"""
    r = []; z = bot.VZ(); z.begin(); w and z.turn(); z('poke got 7')
    for k in ks:
        g = Q.W[k]; c = g.cells(w); cx, cy = Q.slot(k, w)
        for x0, y0, x1, y1 in g.ways:
            if w: y0, y1 = 96 - y1, 96 - y0
            if x1 == 256:                                                                   # to the right: walk
                y = y1
                while c[y, 252] != Q.ROCK: y += 1
                to = next(q for q in Q.W if Q.slot(q, w) == (cx + 1, cy)); low = y - y0 < 4; k == Q.THEATRE and z('poke broken+5 1'); z.at(k, w).put(252 * 4 + 2, y * 4); strong(z); z.step('L', 4); a = zid(z); n = 0
                while z.word('hx') < 1024 + 60 and n < 60: z('poke hinv 9'); z('poke hlife 12'); z.step('DR' if low else 'R'); n += 1
                if low:                                                                     # for the moth only
                    fl = y * 4 - 1; z('poke got 6'); z.put(240 * 4, (58 if w else 90) * 4); strong(z); z.step('J', 8); z.step('', 3); z.step('J', 4); n = 0
                    while z.word('hx') < 1024 + 60 and n < 160: z('poke hinv 9'); z('poke dust 75'); h = z.word('hy'); z.step('R' + ('U' if h > fl else 'D' if h < fl - 1 else '')); n += 1
                b = zid(z); x = z.word('hx'); z.shot('c%d_%d_%d' % (w, k, to)); n = 0
                while z.word('hx') > 1024 - 60 and n < 110: z('poke hinv 9'); z('poke hlife 12'); low and z('poke dust 75'); z.step('L' + 'J' * (not low and n % 14 < 7)); n += 1
                d = zid(z); r.append(ok((a, b) == (k, to) and (w or low or d == k), '%s, %s and %s: wings %d %d %d, she got to %d and back to %d' % (('standing', 'turned')[w], Q.NAMES[k], Q.NAMES[to], a, b, d, x, z.word('hx'))))
            if y1 == 96:                                                                    # down a chain
                to = next(q for q in Q.W if Q.slot(q, w) == (cx, cy + 1)); X = (x0 + x1) // 2 * 4
                if k in (Q.THR, Q.KEEP) and to in (Q.THR, Q.KEEP): z('poke candles 9')
                z.at(k, w); z.put(X + 32, 40)                                               # (the view goes along)
                y = y0 - 1
                while c[y, x0 - 2] != Q.ROCK or y < y0 - 1: y += 1
                z.put((x0 - 3) * 4, y0 * 4); strong(z); z('poke hinv 90'); z.goto((x0 - 2) * 4); a = zid(z); n = 0
                while abs(z.word('hx') - X) > 3 and n < 30: z('poke hinv 9'); z.step('R' if z.word('hx') < X else 'L', 1); n += 1
                n = 0
                while z.word('hy') < 384 + 40 and n < 120: z('poke hinv 9'); z('poke hlife 12'); z.step('D' if n % 3 else 'UD'[z.peek('hmode')[0] != 0 or 1]); n += 1
                b = zid(z); y = z.word('hy'); z.shot('c%d_%d_%d' % (w, k, to)); shut = k == Q.THR; r.append(ok((a, b) == (k, k if shut else to), '%s, %s down to %s: wings %d %d, she got to %d' % (('standing', 'turned')[w], Q.NAMES[k], Q.NAMES[to], a, b, y)))
    r.append(ok(z.peek('errors')[0] == 0, 'errors %d' % z.peek('errors')[0])); z.p.kill(); return r
def cross00(): return cross(0, [0, 1, 2, 4])
def cross01(): return cross(0, [5, 6, 7, 8, 9, 10])
def cross10(): return cross(1, [8, 9, 10, 4])
def cross11(): return cross(1, [5, 6, 7, 0, 1, 2])
def cracks():
    r = []; z = bot.VZ(); z.begin()
    for w in (0, 1):
        if w: z.turn()
        for k, g in Q.W.items():
            for b in g.bars:
                if b[0] != Q.CRACK: continue
                x = (b[1] + b[3]) * 2; y = (Q.CH - b[2] if w else b[4]) * 4; side = -1 if k == Q.GLASSES else 1; go, back = ('L', 'R') if side > 0 else ('R', 'L')
                for i in range(12): z('poke broken+%d 0' % i)
                z('poke arm 0'); z('poke arms 7'); z.at(k, w).put(x + 10 * side, y); z('poke hinv 90'); strong(z)
                for i in range(18): z('poke hinv 9'); z.step(go)
                s = z.word('hx'); z.shot('k%d_%d_0' % (w, k)); z.tap('F', 4, 30); still = z.peek('broken+%d' % k)[0]; z('poke arm 2'); z('poke goto 3'); z('frames 30'); z('poke hinv 90'); z.tap('F', 4, 40); broke = z.peek('broken+%d' % k)[0]; z.shot('k%d_%d_1' % (w, k))
                for i in range(22): z('poke hinv 9'); z.step(go)
                e = z.word('hx'); r.append(ok((s - x) * side > 0 and not still and broke == 1 and ((e - x) * side < 0 or x < 20 and zid(z) != k), '%s %s: the wall at %d stops her at %d, sabre %d, censer %d, then she is at %d' % (('standing', 'turned')[w], Q.NAMES[k], x, s, still, broke, e)))
    r.append(ok(not z.peek('errors')[0], 'no errors')); z.p.kill(); return r
def bars():
    r = []; z = bot.VZ(); z.begin()
    for w in (0, 1):
        if w: z.turn()
        for k, g in Q.W.items():
            for b in g.bars:
                if b[0] != Q.GRILLE or g.cells(w)[Q.CH - b[2] if w else b[4], b[1] - 2] != Q.ROCK: continue      # (the hound's bars are high up in the wall when the castle is turned)
                x = (b[1] + b[3]) * 2; y = (Q.CH - b[2] if w else b[4]) * 4; res = []
                for got in (0, 4):
                    z('poke got %d' % got); z.at(k, w).put(x - 12, y); z('poke hinv 90'); strong(z)
                    for i in range(8): z('poke hinv 9'); z.step('R')
                    if got: z.shot('b%d_%d' % (w, k))
                    for i in range(14): z('poke hinv 9'); z.step('R')
                    res.append(z.word('hx')); z.step('', 40); z.tap('F', 6, 40)               # (in the Keep the hound lies behind them)
                r.append(ok(res[0] < x < res[1], '%s %s: bars at %d, without smoke %d, with it %d' % (('standing', 'turned')[w], Q.NAMES[k], x, *res)))
    z.p.kill(); return r
def candles():
    r = []; z = bot.VZ(); z.begin(); n = 0
    for w in (0, 1):
        if w: z.turn()
        for k, g in Q.W.items():
            for i, (kd, x, y) in enumerate(g.items[w]):
                if kd not in (Q.CANDLE, Q.LAST): continue
                z('poke arm 0'); z('poke goto 3'); z.at(k, w).put(x * 4 + (-16 if g.cells(w)[y, x - 4] in (1, 2) and g.cells(w)[y - 1, x - 4] == 0 else 16), y * 4); strong(z); z('poke hinv 90'); h = z.word('hx') < x * 4; z.goto(x * 4 + (-20 if h else 20)); z.step('R' if h else 'L', 2); z.step('', 10); a = z.peek('candles')[0]; z('poke hinv 0'); z.shot('g%d_%d_0' % (w, k))
                for j in range(4):
                    z('poke hinv 90'); z.tap('F', 4, 26)
                    if z.peek('gnum')[0]:                                               # somebody guards it: over with it, quickly
                        z('frames 60'); z.tap('F', 6, 60); S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % ('organist', 'escapement', 'lastwaltz', 'prompter', 'gardener', 'ossuary', 'drowned', 'cook', 'gargoyle', 'lord', 'portrait', 'index')[z.peek('gnum')[0]]) if len(l.split()) == 2}; z('until controls 200'); g_ = z.peek('goto')[0]; z('poke $%X 3' % S['next']); z('until message 900'); z('frames 30')
                    if z.peek('candles')[0] > a: break
                b = z.peek('candles')[0]; z('frames 20'); z.shot('g%d_%d_1' % (w, k)); z.tap('F', 6, 40); z.shot('g%d_%d_2' % (w, k)); n += 1; s = zid(z); bit = z.peek('items_got+%d' % (k + 12 * w))[0] >> i & 1; r.append(ok(b == a + 1 == n and bit, '%s %s: a candle (%d), %d out, then %d; gate %s' % (('standing', 'turned')[w], Q.NAMES[k], kd, a, b, z.peek('gate', 4))))
    r.append(ok(n == 13, '%d candles; the Organist has the other' % n)); z.p.kill(); return r
def powers():
    """whatever else lies about: does walking into it give it?"""
    r = []; z = bot.VZ(); z.begin()
    for w in (0, 1):
        if w: z.turn()
        for k, g in Q.W.items():
            for i, (kd, x, y) in enumerate(g.items[w]):
                if kd in (Q.CANDLE, Q.LAST): continue
                st = lambda: (z.peek('lifemax')[0], z.word('wax'), z.peek('got')[0], z.peek('arms')[0], z.peek('have')[0], z.peek('whet')[0]); a = st(); z.at(k, w).put(x * 4, y * 4); n = z.peek('lifemax')[0]; strong(z); z('poke lifemax %d' % n); z.goto(x * 4); z('frames 30'); z.tap('F', 6, 30); b = st(); z.shot('i%d_%d_%d' % (w, k, i)); o = z.peek('items_got+%d' % (k + 12 * w))[0]; r.append(ok(a != b and o >> i & 1, '%s %s: kind %d, %s then %s' % (('standing', 'turned')[w], Q.NAMES[k], kd, a, b)))
    z.p.kill(); return r
def veil():
    r = []; z = bot.VZ(); z.begin(); z.turn(); X = 223 * 4 + 4; res = []
    for c in (8, 9):
        z('poke candles %d' % c); z.at(5, 1); z.put(X + 32, 200); z.put(228 * 4, 81 * 4); z('poke hinv 90'); n = 0
        while z.word('hy') < 384 + 50 and n < 130:
            z('poke hinv 9'); h = z.word('hx'); z.step('D' if abs(h - X) < 4 else 'R' if h < X else 'L'); n += 1
            if n == 60: z.shot('veil%d' % c)
        res.append(z.word('hy')); z.shot('veil%d_' % c)
    r.append(ok(res[0] < 384 < res[1], 'the veil: with eight candles out she gets to %d, with nine to %d' % tuple(res))); z.p.kill(); return r
def elsewhere():
    """saved in the Kitchens, gone on with there; turned from the other bells"""
    r = []; d = menus.card(5); z = menus.on(d); z.begin(); z.at(10).put(540, 160); z('poke candles 5'); z('poke broken+9 1'); z.goto(156 * 4); z('frames 60'); a = menus.state(z); menus.off(z); z = menus.on_title(d); z.at(10); z.tap('F', 6, 100); b = menus.state(z); r.append(ok(zid(z) == 10 and b['restx'] == 624 and z.peek('candles')[0] == 5 and z.peek('broken+9')[0] == 1, 'gone on with in the Kitchens at %d %d, %s' % (z.word('hx'), z.word('hy'), b))); z.shot('e_cont')
    for k, g in Q.W.items():
        if not g.bell: continue
        for w in (0, 1):
            z.at(k, w).put(g.bell[0] * 4 - 28, g.bell[1 + w] * 4); strong(z); z.goto(g.bell[0] * 4 - 14)
            for i in range(9):
                z('poke hinv 90'); z.step('R', 1); z.tap('F', 4, 24)
                if z.peek('hush')[0] or z.peek('ember')[0] == 0 and i > 1: break
            z('until play.frame 600'); z('frames 150'); z.at(k, 1 - w); z.shot('e%d_%d' % (w, k)); q = z.peek('warm')[0]; r.append(ok(q == 1 - w and zid(z) == k and z.word('resty') == g.bell[2 - w] * 4, 'the bell of %s from %s: castle %d, she stands at %d %d, wakes at %d %d' % (Q.NAMES[k], ('standing', 'turned')[w], q, z.word('hx'), z.word('hy'), z.word('restx'), z.word('resty'))))
            if q == w: z('poke goto 1'); z('frames 300')
    r.append(ok(not z.peek('errors')[0], 'no errors')); menus.off(z); return r
ALL = (cross00, cross01, cross10, cross11, cracks, bars, candles, powers, veil, elsewhere)
if __name__ == '__main__':
    T = [t for t in ALL if len(sys.argv) < 2 or t.__name__ in sys.argv]
    def run(t):
        try: return t()
        except BaseException: import traceback; return ['WRONG  ' + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for t, r in zip(T, p.map(run, T)): print('== ' + t.__name__); print('\n'.join(r), flush=True)
