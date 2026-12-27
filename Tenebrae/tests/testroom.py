"""The test room: the secret keys, every place of every wing both ways up, every guardian, R from anywhere, and the saved game left alone.   py tests/testroom.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; WS = list(Q.W); NG = int(next(l.split()[2] for l in open('build/test.inc') if l.startswith('NBOSS')))
T = {n: i for i, n in enumerate(('t_mode', 't_wing', 't_warm', 't_place', 't_level', 't_arm', 't_pow', 't_safe', 't_boss', 't_row', 't_res'))}; G = lambda z: dict(zip(T, z.peek('t_mode', 11)))
def key(z, k): z('until controls 100'); z.tap(k, 4, 8)
def door(z, first=1): first and z.title(); z.door()
def back(z): z('tap R 5'); z('frames 60')
def go(z): z.tap('F', 5, 8); z('until play.frame 600'); z('frames 30')
def places(k, w): g = Q.W[k]; return [(x, y, 'coffin') for x, y in g.beds[w]] + ([(g.bell[0] - 8, g.bell[1 + w], 'bell')] if g.bell else []) + [(x, y, 'thing') for _, x, y in g.items[w]]
def rooms(js):
    r = []; z = bot.VZ(); door(z)
    for k, w in js:
        i = WS.index(k); P = places(k, w); bad = []; z.at(k, w)
        for n, (x, y, t) in enumerate(P):
            for a, v in dict(t_mode=0, t_wing=i, t_warm=w, t_place=n).items(): z('poke %s %d' % (a, v))
            go(z); hx, hy = z.word('hx'), z.word('hy'); good = abs(hx - x * 4) <= 26 and abs(hy - y * 4) <= 2 and z.peek('warm')[0] == w and z.peek('hlife')[0] >= 10 and z.peek('testing')[0] == 1
            if not good: bad.append((t, x * 4, y * 4, 'she', hx, hy, 'warm', z.peek('warm')[0], 'mode', z.peek('hmode')[0], 'life', z.peek('hlife')[0]))
            if n == 0 and k == Q.THEATRE: z.shot('tr_wing%d' % w)
            back(z)
        r.append(ok(not bad, '%s %s: %d places %s' % (Q.NAMES[k], ('standing', 'turned')[w], len(P), bad)))
    r.append(ok(not z.peek('errors')[0], 'errors %d' % z.peek('errors')[0])); z.p.kill(); return r
def keys(_):
    r = []; z = bot.VZ(); T_ = lambda: 'reached' in z('until $%X 6' % bot.SHOW['asked_']); z.title(); [z.tap(k, 4, 8) for k in 'LRLL']; z('tap E 5'); z('frames 40'); r.append(ok(T_() and z.show('rmsg')[0] == 0, 'the wrong keys: still the title')); door(z, 0); u = z.show('ru'); z('frames 20'); r.append(ok(z.show('ru') == u, 'the right ones: the test room, and the film stands')); z.shot('tr_first')
    seen = []
    for i in range(len(WS) + 1): seen.append(G(z)['t_wing']); i == 0 and key(z, 'D'); key(z, 'R')
    r.append(ok(seen == [*range(len(WS)), 0], 'round all wings: %s' % seen)); key(z, 'L'); key(z, 'L'); r.append(ok(G(z)['t_wing'] == len(WS) - 1, 'and back round: %d' % G(z)['t_wing'])); key(z, 'D'); key(z, 'R'); key(z, 'D'); key(z, 'L'); a = G(z); n = len(places(WS[-1], 1)); r.append(ok(a['t_warm'] == 1 and a['t_place'] == n - 1, 'turned, the last of %d places: %s' % (n, a))); [key(z, k) for k in 'DRRRDR']; key(z, 'D'); key(z, 'R'); key(z, 'D'); key(z, 'R'); z.shot('tr_set'); a = G(z); r.append(ok((a['t_level'], a['t_arm'], a['t_pow'], a['t_safe']) == (3, 1, 0, 1), 'level, weapon, powers, blows: %s' % a))
    go(z); q = [z.peek(n)[0] for n in ('level', 'arm', 'arms', 'got', 'lifemax', 'need')]; r.append(ok(q == [3, 1, 3, 0, 6, 100], 'so she is: %s' % q)); z('poke hinv 0'); z('frames 2'); l = z.peek('hlife')[0]; back(z); r.append(ok(G(z) == a, 'R: here again, and everything as it was')); z.tap('J', 5, 60); r.append(ok(T_() and z.show('rmsg')[0] == 0 and z.peek('testing')[0] == 0, 'SPACE: the title')); z.shot('tr_title'); z('poke saved 0'); z.tap('F', 6, 90); z.tap('F', 6, 120); z.tap('F', 6, 60); z.tap('F', 6, 60); r.append(ok(z.peek('testing')[0] == 0 and z.word('hx') < 100 and z.peek('got')[0] == 0 and z.peek('level')[0] == 0, 'a new game is a real one')); x = z.word('hx'); z('tap R 5'); z('frames 30'); r.append(ok(z.word('hx') == x and z.peek('testing')[0] == 0, 'R does nothing there')); z.p.kill(); return r
def fights(gs):
    r = []; z = bot.VZ(); door(z)
    for g in gs:
        for end in ('won', 'lost', 'left'):
            for a, v in dict(t_mode=1, t_boss=g, t_safe=0).items(): z('poke %s %d' % (a, v))
            z.tap('L', 4, 10); z.tap('R', 4, 10) if G(z)['t_row'] == 9 else None; z('poke t_mode 1'); z('poke t_boss %d' % g); z.tap('F', 5, 8); S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % open('build/fights.txt').read().split()[g]) if len(l.split()) == 2}; P = lambda n: z.peek('$%X' % S[n])[0]; z('frames 100')
            for i in range(80):
                z('frames 24')
                if P('now') == 1: break
                z.tap('F', 4, 4)
            began = P('now') == 1 and z.peek('gnum')[0] == g
            if end == 'left': z.shot('tr_boss%d' % g); back(z); a = G(z); r.append(ok(began and a['t_res'] == 0 and z.peek('testing')[0] == 0, 'guardian %d left with R: %s' % (g, a))); continue
            if end == 'lost':
                for i in range(1500):
                    z('poke hlife 1'); z.step('', 2)
                    if z.peek('t_res')[0]: break
            else:
                z('poke $%X 1' % S['hp'])
                for i in range(900):
                    W = z.peek('$6700', 5); m = (W[1] + W[3]) / 2; hx = z.word('hx'); z('poke hlife 6'); z.step(('R' if m > hx else 'L') + ('F' if i % 3 == 0 else '') + ('J' if i % 8 < 5 else ''), 2)
                    if P('now') == 3: break
                z.step('', 2); z('frames 400')
            z.step('', 60); z.hold(''); z.shot('tr_%s%d' % (end, g)); a = G(z); r.append(ok(began and a['t_res'] == dict(won=1, lost=2)[end] and z.peek('testing')[0] == 0, 'guardian %d %s: result %d' % (g, end, a['t_res'])))
    r.append(ok(not z.peek('errors')[0], 'errors %d' % z.peek('errors')[0])); z.p.kill(); return r
def saved(_):
    r = []; d = menus.card(7); z = menus.on(d); door(z)
    for a, v in dict(t_mode=0, t_wing=WS.index(Q.KEEP), t_warm=0, t_place=1, t_safe=1).items(): z('poke %s %d' % (a, v))
    z('sdwrites'); go(z); z.at(5); z.goto(690); z.goto(736); z('frames 60'); z.shot('tr_nosave'); w = z('sdwrites'); r.append(ok('DAT' not in w, 'a coffin in the test room writes nothing: ' + w.strip()[:80])); l = z.peek('hlife')[0]
    for i in range(400):
        z('poke hinv 0'); z.step('LR'[i // 20 % 2])
    r.append(ok(z.peek('hlife')[0] == l, 'blows do nothing: life %d' % z.peek('hlife')[0])); b = z.peek('hinv')[0]; z.put(400, 176)
    menus.off(z); z = menus.on(d); r.append(ok(z.peek('saved')[0] == 0, 'and the card has no game')); menus.off(z); return r
if __name__ == '__main__':
    A = [(k, w) for w in (0, 1) for k in WS]; J = [(keys, 0), (saved, 0), *[(rooms, A[i::4]) for i in range(4)], *[(fights, [g]) for g in range(NG)]]
    def run(q):
        try: return q[0](q[1])
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for r in p.map(run, J): print('\n'.join(r), flush=True)
