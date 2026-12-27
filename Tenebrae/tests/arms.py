"""Joystick, changing weapons, things to pick up, levels, the second jump, and which attacks the Organist uses.   py tests/arms.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
def button(joyif, k):
    z = bot.VZ('sdlat 6000 500', 'joyif ' + joyif); z.begin(); z.put(240, 120); z('down ' + k); a = j = 0
    for i in range(12): z('frames 1'); a |= z.peek('atkt')[0] > 0; j |= z.peek('hmode')[0] == 1
    z('up ' + k); z.p.kill(); return 'joyif %-6s %-7s strikes %d jumps %d' % (joyif, k, a, j)
def change():
    z = bot.VZ(); z.begin(); z.put(240, 120); z('poke arms 7'); o = [z.peek('arm')[0]]
    for i in range(3): z('tap W 5'); z('frames 30'); o.append(z.peek('arm')[0])
    for i in range(3): z.step('U', 3); z.step('UF', 5); z.step('', 40); o.append(z.peek('arm')[0])
    e = z.peek('errors'); z.p.kill(); return 'W three times, then up+strike three times: weapon %s errors %s' % (o, e)
def pick(w, x, y):
    z = bot.VZ(); z.begin()
    if w: z('poke goto 1'); z('frames 200'); z.tap('F', 6, 60)
    z.put(x, y); o = ['arms before %d' % z.peek('arms')[0]]
    for i in range(50): z('poke hinv 9'); z.step('R' if i < 25 else 'L', 2)
    z.shot('p%d' % w); o.append('after %d, weapon %d, castle %d, at %d %d' % (z.peek('arms')[0], z.peek('arm')[0], z.peek('warm')[0], z.word('hx'), z.word('hy'))); z.p.kill(); return 'pickup: ' + ', '.join(o)
def levels():
    z = bot.VZ(); z.begin(); z.put(240, 120); z('poke learnt 8'); o = []; seen = z.peek('level')[0]
    for i in range(1100):
        if i % 8 == 0:
            z('poke hlife 6'); n = z.word('nearp') - bot.SYM['nearl']; q = z.peek('nearl', max(n, 1)); x = z.word('hx'); near = []
            for k in range(0, n, 2): e = z.peek('$%X' % (q[k] | q[k + 1] << 8), 4); near.append((e[0], (e[1] | e[2] << 8) - x))
            near = [v for v in near if v[0] in (1, 3, 7, 8, 5, 6)]; d = min(near, key=lambda v: abs(v[1]))[1] if near else 99; go = 'R' if d > 0 else 'L'
        z.step((go if abs(d) > 16 or z.peek('hface')[0] != (d < 0) else '') + 'F' * (i % 7 < 2) + 'J' * (i % 60 < 5) + 'D' * (i % 60 in range(20, 40))); l = z.peek('level')[0]
        if l != seen: o.append('level %d after %d s (learnt %d)' % (l + 1, i / 25, z.word('learnt'))); seen = l; z('frames 4'); z.shot('lv%d' % l)
    o.append('learnt %d need %d wax %s errors %s' % (z.word('learnt'), z.word('need'), z.peek('wax', 2), z.peek('errors'))); z.p.kill(); return 'levels: ' + '; '.join(o)
def jump(got):
    z = bot.VZ(); z.begin(); z.put(240, 120); z('poke got %d' % got); y0 = z.word('hy'); z.step('J', 12); z.step('', 6); top = z.word('hy'); z.step('J', 4)
    for i in range(20): z('frames 2'); top = min(top, z.word('hy'))
    z.p.kill(); return 'jump twice, power %d: %d rows up' % (got, y0 - top)
def attacks(seed):
    S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_organist.sym') if len(l.split()) == 2}; z = bot.VZ(); z.begin(); z.put(600, 176); z('frames %d' % (seed * 7)); z.tap('U', 6, 60); c = Counter(); last = 1
    for i in range(60):
        z('frames 24')
        if z.peek('$%X' % S['now'])[0] == 1: break
        z.tap('F', 4, 4)
    for i in range(1000):
        z('frames 4'); z('poke hlife 6'); n = z.peek('$%X' % S['now'])[0]
        if n != last: last = n; c[('awake', 'idle', 'hurt', 'dead', 'slam', 'sweep', 'chords', 'notes', 'bite')[n] if n < 9 else n] += 1
        if n == 8 and i % 3 == 0: z.shot('bite%d' % seed)
        if n == 6 and i % 3 == 0: z.shot('chords%d' % seed)
    e = z.peek('errors'); z.p.kill(); return 'attacks in 80 s: %s errors %s' % (dict(c), e)
if __name__ == '__main__':
    T = [(button, j, k) for j in ('split', 'noise', 'cross') for k in ('J1ARM', 'J1FIRE', 'SPACE')] + [(change,), (pick, 0, 412, 60), (pick, 1, 396, 360), (levels,), (jump, 0), (jump, 1), (attacks, 1), (attacks, 2)]
    with ThreadPoolExecutor(6) as p:
        for o in p.map(lambda t: t[0](*t[1:]), T): print(o, flush=True)
