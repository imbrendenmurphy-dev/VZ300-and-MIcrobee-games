"""The halberd guard at the end of the first gallery: how it goes for somebody who walks into it, who ducks when it draws back, who waits for the opening, who stands and slashes.   py tests/guard.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
def one(how):
    z = bot.VZ(); z.begin(); z.put(96 * 4 - 90, 120); at = bot.SYM['ents'] + 11 * 2; z('until controls 9'); [i != 2 and z('poke $%X 0' % (bot.SYM['ents'] + 11 * i)) for i in range(23)]; life = z.peek('hlife')[0]; hits = []; n = 0; shots = set(); lost = 0; cuts = 0; e = None; t0 = None
    while n < 750:
        z('until controls 9'); e = z.peek('$%X' % at, 11)
        if e[0] != 7: break
        gx = (e[1] | e[2] << 8) - z.ox; hx = z.word('hx'); d = gx - hx; s = e[9]; to, fro = ('R', 'L') if d > 0 else ('L', 'R'); face = (z.peek('hface')[0] == 0) == (d > 0); k = ''; t0 = n if t0 is None and s else t0
        if how == 'slashes': k = to if abs(d) > 20 or not face else 'F' * (n % 8 < 2)
        elif how == 'ducks': k = to if abs(d) > 22 or not face else 'D' + 'F' * (n % 8 < 2)
        elif how == 'waits': k = (fro if abs(d) < 40 else '') if 2 <= s < 24 else (to if abs(d) > 20 or not face else 'F' * (n % 8 < 2)) if s >= 24 and s < 58 else (to if abs(d) > 44 else '')
        elif how == 'walks': k = to if abs(d) > 14 else ''
        z.hold(k); z('until present 9'); n += 1; l = z.peek('hlife')[0]
        if l < life: hits.append((n, life - l))
        if l == 0: break
        life = l
        for nm, a, b in (('wind', 8, 9), ('shake', 14, 15), ('out', 19, 21), ('open', 30, 31), ('back', 50, 52)):
            if a <= s <= b and nm not in shots: shots.add(nm); z.shot('g_%s_%s' % (how, nm))
    err = z.peek('errors')[0]; z.p.kill(); return '%-8s %-5s after %4.1f s; hurt %d times (%s), life %d; errors %d' % (how, 'WON' if e[0] != 7 else 'lost' if life == 0 or hits and sum(h for _, h in hits) > 4 and l == 0 else 'still at it', n / 25, len(hits), ' '.join('%.1f:-%d' % (a / 25, b) for a, b in hits), l, err)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as p: print('\n'.join(p.map(one, ('slashes', 'ducks', 'waits', 'walks'))))
