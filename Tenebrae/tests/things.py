"""Can she run past something without taking it?  Each thing that lies on open floor, both ways, at eight moments of the blink   py tests/things.py"""
import sys; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot, menus, castle as Q
from concurrent.futures import ThreadPoolExecutor
def runs():
    for k, g in Q.W.items():
        for w in (0, 1):
            c = g.cells(w)
            for i, (kd, x, y) in enumerate(g.items[w]):
                if kd in (Q.CANDLE, Q.LAST): continue
                for d in (-1, 1):
                    a, b = sorted((x - 16 * d, x + 12 * d))
                    if a > 1 and b < Q.CW - 2 and (c[y, a - 2:b + 3] == 1).all() and (c[y - 5:y, a - 2:b + 3] == 0).all(): yield k, w, i, x, y, d
def one(q):
    k, w, i, x, y, d = q; z = bot.VZ(); z.begin(); w and z.turn(); miss = stuck = 0; n = 0; L = 'items_got+%d' % (k + 12 * w)
    for t in range(8):
        z('until controls 200'); z('poke %s 0' % L); z.at(k, w)
        for _ in range(4):                                                                  # (what was found may still be told: then she is not there yet)
            if _ % 2: z.tap('F', 4, 40)
            else: z.put((x - 16 * d) * 4, y * 4)
            z('until controls 200')
            if (z.word('hx'), z.word('hy')) == ((x - 16 * d) * 4, y * 4): break
        menus.alone(z); z('until controls 200'); z('poke %s 0' % L); z('poke blink %d' % t); z.hold('R' if d > 0 else 'L')
        for j in range(60):
            z('poke hinv 9'); z('frames 2'); z('until controls 200')
            if (z.word('hx') - x * 4) * d > 26: break
        z('until controls 200'); n += 1; miss += not z.peek(L)[0] >> i & 1; stuck += not z.peek(L)[0] >> i & 1 and (z.word('hx') - x * 4) * d < 14; z.hold(''); z.tap('F', 4, 20)
    z.p.kill(); return '%s %s, thing %d at %d %d, running %s: missed %d of %d, %d of them without getting there' % ('WRONG ' if miss else 'ok    ', Q.NAMES[k] + (', turned' if w else ''), i, x * 4, y * 4, 'right' if d > 0 else 'left', miss, n, stuck)
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as p:
        for r in p.map(one, list(runs())): print(r, flush=True)
