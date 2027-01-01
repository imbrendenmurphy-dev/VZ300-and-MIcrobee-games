"""The map and what hangs on it: travelling, what we carry, the first sight of the guardians.   py tests/travel.py  (all at once, half a minute); or py tests/travel.py CASE
Every cradle in the cold and in the warm: do we get there, stand there, and is nobody hurt?"""
import sys, subprocess; sys.path.insert(0, 'tests'); from ride import *
M = {q[1]: int(q[0], 16) for q in (l.split() for l in open('build/ov_map.sym')) if len(q) > 1}; CR = [(r, i, x, y) for r, q in enumerate(REG) for i, (x, y) in enumerate(q.cradles)]
def ov(z, n, k=1): return z.peek('$%04X' % M[n], k)
def book(z, rs): z.many(['poke rested+%d %d' % (r, sum(1 << i for a, i, *_ in rs if a == r)) for r in range(8)])
def open_(z): z.on(); z.on(); z.tap(64); z('frames 25')
def travel(z): z.tap(16); z('frames 25'); return ov(z, 'trav')[0], ov(z, 'trn')[0]
def want(a, b, what): print('   %-60s %s' % (what, 'ok' if a == b else 'WRONG: %s, not %s' % (a, b))); return a == b
def rules():
    z = VZ([], 'tr'); z.begin((1, *REG[1].cradles[0]), 0, 7); z.poke(shown_g=255); ok = []; here = [c for c in CR if c[0] == 1]; there = [c for c in CR if c[0] == 0]; z.on(); z.poke(goto=0)
    book(z, there); open_(z); ok.append(want(travel(z)[0], 2, 'no hearth lit, rested only elsewhere: nowhere to go')); z.shot('none'); z.tap(64); z('frames 30')
    book(z, here[:2] + there); open_(z); ok.append(want(travel(z), (1, 2), 'no hearth lit: only the cradles of this place')); z.shot('near'); z.tap(64); z('frames 20'); ok.append(want(ov(z, 'trav')[0], 0, 'W: no')); z.tap(64); z('frames 30')
    z.poke(warms=2); open_(z); ok.append(want(travel(z), (1, 2 + len(there)), 'a hearth lit: all where we have rested')); z.tap(64); z('frames 10'); z.tap(64); z('frames 30')
    book(z, []); c, x, y = here[1][1:]; z('poke visited+%d %d' % (0, 0)); a = SYM['visited'] + 6; z.many(['poke %d 255' % (a + i) for i in range(6)]); open_(z); t = travel(z); ok.append(want(t, (1, len(here) + 1), 'an old saved game: the cradles where we have been, and the first')); z.shot('old'); z.tap(64); z('frames 10'); z.tap(64); z('frames 30')
    z.p.kill(); z.pilot.p.kill(); z = VZ([], 'tr3'); z.begin((0, 22, 19), 0, 0); z.poke(shown_g=255, goto=0); book(z, []); d = z.on(); print('   begins at', d['hx'] / 4); open_(z); ok.append(want((travel(z), ov(z, 'tri')[0]), ((1, 1), 0), 'a new game: the cradle we woke in, though we never went back to it')); z.shot('first'); z.tap(16); z('frames 50'); d = z.on(); ok.append(want((d['hx'], d['hy']), (36, 76), '   and we get there')); z.p.kill(); z.pilot.p.kill(); z = VZ([], 'tr2'); z.begin((7, *REG[7].cradles[0]), 255, 1023, beat=(0, 1, 2, 3, 4, 6)); z.poke(shown_g=255); book(z, CR); open_(z); t = travel(z)[0]; z.shot('race'); ok.append(want(t, 3, 'in the race out of the Heart: not now')); return z, ok
def tour(warm):
    z = VZ([], 'to%d' % warm); z.begin((0, *REG[0].cradles[0]), 255 * warm & 127, 1023, beat=(0, 1, 2, 3, 4, 6), taken=[(r, i) for r in range(8) for i in range(len(REG[r].items))]); z.poke(shown_g=255); book(z, CR); bad = []
    for n, (r, i, x, y) in enumerate(CR):
        open_(z); t, m = travel(z); assert (t, m) == (1, len(CR)), (t, m, z.shot('odd'))
        while ov(z, 'tri')[0] != n: z.tap(8, 4); z('frames 8')
        z.tap(16); z('frames 50'); d = z.on(); l = d['lifemax']; low = 99
        for _ in range(50): d = z.on(); low = min(low, d['hlife'])
        if (d['region'], d['hmode'], d['restr']) != (r, 0, r) or abs(d['hx'] - x * 4) > 6 or abs(d['hy'] - y * 4) > 2 or low < l: bad.append((NAMES[r], x, y, 'warm' if warm else 'cold', d['region'], d['hx'] / 4, d['hy'] / 4, d['hmode'], low, l)); z.shot('bad%d' % n)
    return z, [want(bad, [], '%d cradles, %s: we stand there, unhurt, and rest' % (len(CR), 'warm' if warm else 'cold'))]
def carry():
    z = VZ([], 'ca'); z.begin((0, *REG[0].cradles[0]), 1, 0); z.poke(shown_g=255); ok = []
    for pw in (0, 0b0001001011, 1023):
        z.many(['poke got+%d %d' % (i, pw >> i & 1) for i in range(10)]); open_(z); z.tap(D); z('frames 30'); see = [ov(z, 'pagen')[0]]
        for _ in range(14):
            z.tap(R_, 4); z('frames 12'); p = ov(z, 'pagen')[0]
            if p == see[0]: break
            see.append(p)
        ok.append(want(see, [0] + [i + 1 for i in range(10) if pw >> i & 1] + [11], 'what we carry: %d of ten' % bin(pw).count('1'))); z.tap(L); z('frames 12'); ok.append(want(ov(z, 'pagen')[0], 11, '   and back round')); z.tap(U); z('frames 30'); z.tap(64); z('frames 40')
    d = z.on(); ok.append(want((d['region'], d['hmode']), (0, 0), 'back in the game')); return z, ok
def sight():
    z = VZ([], 'si'); z.begin((0, *REG[0].cradles[0]), 0, 1023); ok = []
    for r in (0, 1, 2, 3, 4, 6):
        z.poke(shown_g=0); x, y = REG[r].cradles[0]; seen = []
        for _ in range(2):
            z.on(); z.poke(tor=r); z.many(['poke %s %d' % (n + e, v >> s & 255) for n, v in (('tox', x * 4), ('toy', y * 4)) for e, s in (('', 0), ('+1', 8))]); z.poke(goto=4); seen.append('NOT' not in z('until jaunt.say 500')); z.on()
        ok.append(want((seen, z.peek('shown_g')[0] >> r & 1), ([True, False], 1), '%s: its guardian is shown the first time only' % NAMES[r]))
    return z, ok
CASES = dict(rules=rules, cold=lambda: tour(0), warm=lambda: tour(1), carry=carry, sight=sight)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        z, ok = CASES[sys.argv[1]](); e = z.peek('errors')[0]; print('   errors off the card: %d' % e); z.p.kill(); z.pilot.p.kill(); z.shots and subprocess.call([sys.executable, 'tests/sheet.py', 'build/travel_%s.png' % sys.argv[1], '4', *z.shots]); sys.exit(not all(ok) or e > 0)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(5) as ex: rs = list(ex.map(lambda c: subprocess.run([sys.executable, 'tests/travel.py', c], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), CASES))
    for c, q in zip(CASES, rs): print('%s\n%s' % (c, q.stdout.rstrip()[-1800:]))
    print('ALL RIGHT' if not any(q.returncode for q in rs) else 'NOT ALL RIGHT')
