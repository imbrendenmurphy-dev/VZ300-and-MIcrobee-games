"""The choirboys (they drift through walls): how it goes for somebody who stands and slashes, turns to it, runs off and turns round, ducks, waits.   py tests/ghost.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
def one(a):
    how, side, arm = a; z = bot.VZ(); z.begin(); z.put(230, 120); z('poke arms 7'); z('poke arm %d' % arm); z('poke goto 3'); z('frames 30'); z('until controls 9'); E = bot.SYM['ents']
    es = [z.peek('$%X' % (E + 11 * i), 11) for i in range(23)]; g = [i for i in range(23) if es[i][0] == 8]
    if not g: z.p.kill(); return how, 'no singer', es
    me = z.word('hx'); g = min(g, key=lambda i: abs((es[i][1] | es[i][2] << 8) - z.ox - me)); [i != g and z('poke $%X 0' % (E + 11 * i)) for i in range(23)]; q = E + 11 * g
    x = me + side * 50 + z.ox; y = z.word('hy') + z.oy; [z('poke $%X $%X' % (q + k, v)) for k, v in ((1, x & 255), (2, x >> 8), (3, y & 255), (4, y >> 8), (5, 0))]; full = z.peek('$%X' % q, 11)[6]
    z('poke hlife 12'); z('poke lifemax 12'); z('poke hinv 0'); life = 12; hurt = cuts = over = solid = 0; was = full; n = 0
    while n < 700:
        z('until controls 9'); e = z.peek('$%X' % q, 11)
        if e[0] != 8: break
        d = (e[1] | e[2] << 8) - z.ox - z.word('hx'); s = e[5] & 63; to, fro = ('R', 'L') if d > 0 else ('L', 'R'); face = (z.peek('hface')[0] == 0) == (d > 0); hit = 'F' * (n % 4 < 2); k = ''; solid += s >= 38; over += s >= 38 and abs(d) < 6
        if e[6] < was: cuts += 1; was = e[6]
        if how == 'stands': k = hit
        elif how == 'turns': k = hit if face else to
        elif how == 'ducks': k = 'D' + hit
        elif how == 'runs': k = fro if s < 32 or abs(d) < 14 else hit if face else to
        elif how == 'backs': k = fro if abs(d) < 26 and s < 34 else hit if face else to          # keeps away while it is faint, strikes as it comes
        elif how == 'leaves': k = hit if face and 14 < abs(d) < 34 and s >= 36 else fro if abs(d) < 30 else '' if face else to          # and goes before it is on her
        z.hold(k); z('until present 9'); n += 1; l = z.peek('hlife')[0]; hurt += l < life; life = l
        if not l: break
    r = '%-7s %+d arm %d  %-5s after %4.1f s, cut it %d (it has %d), hurt %d; solid %3d pictures, on top of her %3d; errors %d' % (how, side, arm, 'WON' if e[0] != 8 else 'lost' if not life else 'no', n / 25, cuts + (e[0] != 8), full, hurt, solid, over, z.peek('errors')[0]); z.p.kill(); return r
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as p: [print(r) for r in p.map(one, [(h, s, a) for h in ('stands', 'turns', 'ducks', 'runs', 'backs', 'leaves') for s, a in ((1, 0), (-1, 0), (1, 1), (1, 2))])]
