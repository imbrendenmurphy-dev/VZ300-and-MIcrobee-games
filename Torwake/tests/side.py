"""The side tools and all they are for, with the keys: gifts, oaks, ropes, the bird, the dark, the houses of the later ages; 8 to 10 what one age leaves for the next, and the paint in the caves; 11 the rope across a charge.   py tests/side.py 1..11   pictures in build/t/sideN_*.png"""
import sys, time, numpy as np
sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools'); import bot as B, paint as P, rooms as Q
from bot import do, peek, keys, tap, shot, here, place
K = int(sys.argv[1]); B.name = 'side%d' % K; z = np.load('build/walk.npz'); E, F = z['e'], z['f']; B.wood = B.iron = F; H = P.H; T0 = time.time(); B.D = B.D + np.load('build/indoors.npz')['doors2'].tolist(); NL = len(P.OAKS)
def poke(**k): [do('poke %s %d' % kv) for kv in k.items()]
def begin():
    tap('SPACE', 8); do('frames 40')
    for _ in range(3): tap('SPACE', 8); do('frames 40')
    poke(quest=7, lifemax=8, hlife=8, ages=3, told=7); do('frames 20'); do('snowreset'); do('tmark nfields')
def turn(a):
    for _ in range(4):
        if peek('age') == a: return
        tap('RETURN', 8); do('frames 60')
    assert peek('age') == a, ('the glass does not get to', a, peek('age'), here())
def at(a, x, y):
    """as if we had walked to x, y in this age"""
    poke(inside=0); place(x, y)
def use(x, y, n=2): B.go((x, y), n); tap('SPACE', 8); do('frames 50')
def read(): shot(); tap('SPACE', 8); do('frames 40')
def leave():
    """down from a tower: the film up, cut short, closes in again; then we look about until SPACE"""
    assert peek('ovcur') == 7, 'not up'; tap('SPACE', 8)
    for _ in range(12):
        do('frames 40')
        if peek('ovcur') != 7: do('frames 40'); read(); return              # (and what is said below)
        tap('SPACE', 8)
    assert 0, 'cannot get down'
def readall():
    read()
    if bin(peek('pages', 2)).count('1') % 4 == 0: read()
def pages(): return [i for i in range(12) if peek('pages', 2) >> i & 1]
def goto(a, x, y):
    """by the poke, somewhere free, and then the glass"""
    place(1650, 700); poke(hlife=8); do('frames 60'); turn(a); f = F[a][max(0, y - 20):y + 21, x // 2 - 10:x // 2 + 11]; o = np.argwhere(f) - (min(y, 20), 10); q = o[(abs(o[:, 1]) * 2 + abs(o[:, 0])).argmin()]; place(x + int(q[1]) * 2, y + int(q[0])); poke(hlife=8); do('frames 60')
def link(i): return ([(p, q, 14) for p, q in P.OAKS] + P.ROPES)[i]
def cross(i, back=False):
    p, q, _ = link(i); p, q = (q, p) if back else (p, q); B.quiet = True; B.go(p, 1); B.quiet = False; tap('SPACE', 6); do('frames 14'); shot(); do('frames 150'); x, y = here(); assert abs(x - q[0]) < 26 and abs(y - q[1]) < 14, ('not across', i, back, here(), q); print('across', i, 'back' if back else '', 'in age', peek('age'))
def page(n, a):
    x, y, s, _ = [p for p in P.PAGES + Q.PAGES if p[3] == n][0]; y += H * (s > 6); b = pages(); poke(hlife=8); B.quiet = True; use(x, y + 5, 3); B.quiet = False; readall(); assert pages() == sorted(b + [n]), (n, b, pages(), here()); print('page', n, 'learnt', peek('lvl'))
begin()
if K == 1:                                                                              # who gives what, and what they say before and after
    who = lambda w, a: [(k, x, y) for b, k, x, y, _, q in Q.FOLK if q == w and b == a][0]
    for w, a, bit in (('hermit', 0, 0), ('fisher', 0, 2), ('eyes', 0, 3)):
        k, x, y = who(w, a); d = [i for i, v in enumerate(B.D) if v[4] == k][0]; goto(a, B.D[d][0], B.D[d][1] + 14); B.enter(d); B.quiet = True; B.go((k * 128 + x, y + H + 6), 4); B.quiet = False; assert not peek('got') >> bit & 1; tap('SPACE', 8); do('frames 50'); read(); assert peek('got') >> bit & 1, (w, peek('got')); tap('SPACE', 8); do('frames 50'); read(); B.leave(d); print(w, 'gave', peek('got'))
    x, y, _, _ = [q for q in P.OUTFOLK[2] if q[3] == 'miner'][0]; goto(2, x, y + 20); use(x, y + 7, 5); read(); assert peek('got') == 15, peek('got')
    x, y, _, _ = [q for q in P.OUTFOLK[2] if q[3] == 'plough'][0]; goto(2, x, y + 20); use(x, y + 7, 5); read(); assert pages() == []; poke(planted=15); use(x, y + 7, 5); read(); readall(); assert pages() == [10], pages()
    x, y, _, _ = [q for q in P.OUTFOLK[3] if q[3] == 'child3'][0]; goto(3, x, y + 20); use(x, y + 7, 5); read(); assert pages() == [10]; poke(notes=31); use(x, y + 7, 5); read(); readall(); assert pages() == [10, 11], pages()
    tap('W', 8); do('frames 60'); tap('SPACE', 8); do('frames 60'); shot(); tap('SPACE', 8); do('frames 40')
if K in (2, 3):                                                                         # oaks: soft earth, a sprout, and three ages with a way over the rock
    i = 0; (x, y), _ = P.OAKS[0]; goto(0, x + 14, y + 12); use(x, y); read(); assert peek('planted') == 0; poke(got=1)
    for i, ((x, y), _) in enumerate(P.OAKS): goto(0, x + 14, y + 12); use(x, y); read(); assert peek('planted') == (2 << i) - 1, peek('planted'); tap('SPACE', 8); do('frames 50'); read()
    if K == 2:
        for i, a, n in ((0, 1, 0), (1, 2, 1), (2, 3, 2)): p = P.OAKS[i][0]; goto(a, p[0] + 14, p[1] + 12); shot(); cross(i); page(n, a); cross(i, True)
    else:
        for a in (1, 2, 3): p = P.OAKS[3][0]; goto(a, p[0] + 14, p[1] + 12); cross(3); cross(3, True)
        x, y = P.OAKS[0][1]; p = P.OAKS[0][0]; goto(2, p[0], p[1] + 9); cross(0); turn(0); shot(); print('inside the ring in the Green Age, and out by the glass'); turn(1); page(0, 1); cross(0, True)
if K == 4:                                                                              # ropes
    p = P.ROPES[0][0]; goto(0, p[0] - 10, p[1] + 6); use(*p); read(); assert peek('planted') == 0; poke(got=4)
    for i, a, n in ((0, 0, 4), (1, 0, None), (3, 2, 3), (2, 3, 5)):
        p = P.ROPES[i][0]; goto(a, p[0] - 10, p[1] + 6); cross(i + NL); shot()
        if n is not None: page(n, a)
        cross(i + NL, True)
    for i, a in ((0, 2), (1, 2), (3, 0), (3, 1), (3, 3)): p = P.ROPES[i][0]; goto(a, p[0] - 10, p[1] + 6); cross(i + NL); cross(i + NL, True)
    p = P.ROPES[0][0]; goto(1, p[0] - 10, p[1] + 6); h = here(); tap('SPACE', 8); do('frames 100'); assert here() == h; assert peek('planted') == 0xF0, peek('planted')
if K == 5:                                                                              # the bird
    x, y = P.TOWERS[1][:2]; goto(2, x + 22, y + 13); tap('SPACE', 8); do('frames 60'); read(); assert peek('seen') == 0; h = here()
    for i, t in enumerate(P.TOWERS):                                                    # to rest at each
        goto((2, 3, 0, 1)[i], t[0], t[1] + 14); B.go((t[0], t[1] + 4), 2); keys(['Q']); do('frames 8'); keys([]); tap('SPACE', 8); do('frames 100'); leave(); do('frames 40'); assert peek('seen') == (2 << i) - 1, peek('seen')
    def fly(i, call):
        a = peek('age')
        if call: tap('W', 8); do('frames 60'); shot(); tap('RETURN', 8)
        else: tap('SPACE', 8)
        do('frames 60'); shot()
        for _ in range(4 - i): tap('Q', 6); do('frames 8')
        shot(); tap('SPACE', 8); do('frames 40'); shot(); do('frames 60'); shot(); do('frames 130'); shot(); x, y = here(); t = P.TOWERS[i]; assert abs(x - t[0]) < 14 and abs(y - t[1]) < 22 and peek('age') == a and peek('inside') == 0, (i, here(), t, peek('age')); print('flew to', i, 'in age', a, here())
    assert peek('honey') == 0; poke(lvl=2, hlife=8); goto(1, t[0], t[1] + 14); B.go((t[0], t[1] + 4), 2); keys(['Q']); do('frames 8'); keys([]); tap('SPACE', 8); do('frames 100'); leave(); assert peek('honey') == 1; print('bees')
    t = P.TOWERS[0]; goto(0, t[0] + 22, t[1] + 13); fly(3, 0); poke(got=8)
    for i, a in ((1, 0), (2, 1), (0, 2), (3, 3), (0, 3), (2, 0)): goto(a, 1650, 700); fly(i, 1)
    goto(0, 1650, 700); tap('W', 8); do('frames 60'); tap('RETURN', 8); do('frames 60'); h = here(); tap('SPACE', 8); do('frames 30'); h2 = here(); assert abs(h2[0] - h[0]) + abs(h2[1] - h[1]) < 40, (h, h2); keys(['A']); do('frames 30'); keys([]); assert here() != h2; print('stayed')
if K == 6:                                                                              # the dark
    for i, a, n in ((19, 2, 6), (21, 3, 7), (22, 3, 8)):
        d = [j for j, v in enumerate(B.D) if v[4] == {19: Q.NH + 1, 21: Q.NH + 2, 22: Q.NH + 3}[i]][0]
        goto(a, B.D[d][0], B.D[d][1] + 14); poke(got=0); B.enter(d); shot(); do('snowreset'); poke(got=2); do('frames 20'); shot(); page(n, a); shot(); poke(hlife=8); B.leave(d); print('in the dark of age', a, 'and out')
if K == 7:                                                                              # every door in the Crown Age and in the Gone, everybody indoors, the beds, the page in one's own old room
    for a in (2, 3):
        for d, (x, y, ix, iy, k) in enumerate(B.D):
            if k > Q.NH + 4 and a == 3 or Q.NH < k < Q.NH + 5: continue
            goto(a, x, y + 14); B.enter(d); shot()
            for b, k2, u, v, _, w in Q.FOLK:
                if b == a and k2 == k:
                    B.go((k * 128 + u, v + H + 6), 4); tap('SPACE', 8); do('frames 50'); read(); print('age', a, 'talked to', w, flush=True)
                    if w == 'bed': do('frames 40'); assert peek('restage') == a, peek('restage')
            if a == 3 and k == 2: page(9, 3)
            B.leave(d)
def quiet_use(): h = peek('opened', 24), peek('honey'), peek('got'); tap('SPACE', 8); do('frames 50'); return (peek('opened', 24), peek('honey'), peek('got')) != h
if K == 8:                                                                              # the spring, stopped in the Green Age; the dry bed in the Crown Age
    V = z['v']; bx, by = P.BROOCH[:2]; goto(2, 520, 945); shot(); assert F[2][by + 4 - 8:by + 4 + 9, bx // 2 - 6:bx // 2 + 7].any() == False; x0 = here()[0]; keys(['COMMA']); do('frames 90'); keys([]); assert here()[0] < 536, ('walked into the pond', here()); tap('SPACE', 8); do('frames 40'); assert peek('got') == 0; shot()
    goto(0, 528, 560); shot(); B.go((532, 552), 3); tap('SPACE', 8); do('frames 50'); assert peek('opened+20') == 1, here(); read(); shot(); tap('SPACE', 8); do('frames 50'); read(); print('the spring is stopped')
    turn(2); shot(); B.wood = B.iron = V; B.quiet = True; B.go((556, 600), 3); shot(); B.go((556, 735), 3); shot(); B.go((bx, by + 5), 3); shot(); tap('SPACE', 8); do('frames 50'); read(); assert peek('got') == 32, peek('got'); shot(); B.go((566, 1000), 3); B.quiet = False; print('along the bed, and the brooch')
    turn(1); turn(2); B.go((600, 990), 4); print('out of it on the far side', here())
    goto(0, 1300, 720)
    for g in (0, 32):                                                                   # how long one is safe after a blow
        top = 0; poke(got=g, coat=0)
        for i in range(240):
            if top > 20: break
            poke(hlife=8); place(*[(1160, 560), (1240, 520), (760, 300), (700, 560)][i % 4]) if i % 5 == 0 else None; do('frames 40'); do('until present 40'); q = [int(c, 16) for c in __import__('re').findall(r'\b[0-9A-F]{2}\b', do('peek awake 16').split(':', 1)[1])]; e = next((q[j] | q[j + 1] << 8 for j in range(0, 16, 2) if q[j + 1]), 0)
            if e: q = [int(c, 16) for c in __import__('re').findall(r'\b[0-9A-F]{2}\b', do('peek $%04X 5' % e).split(':', 1)[1])]; place(q[1] | q[2] << 8, q[3] | q[4] << 8); do('frames 8'); top = max(top, peek('hinv'))
        print('safe for', top, 'pictures with', g); assert (top > 28) == (g == 32) and top > 20
if K == 9:                                                                              # the house: shut, it falls in; open, and something has moved in
    x, y = P.late_door(P.LATEHOUSES[4]), P.LATEHOUSES[4][1] + 4
    for a in (1, 3): goto(a, x, y + 4); B.go((x, y + 1), 2); tap('SPACE', 8); do('frames 50'); read(); assert peek('honey') == 0 and peek('opened+21') == 0; shot()
    goto(2, x, y + 4); shot(); B.go((x, y + 1), 2); tap('SPACE', 8); do('frames 50'); read(); assert peek('opened+21') == 1; shot(); tap('SPACE', 8); do('frames 50'); read(); assert peek('honey') == 0
    for a in (1, 3): poke(honey=0); goto(a, x, y + 4); B.go((x, y + 1), 2); tap('SPACE', 8); do('frames 50'); read(); assert peek('honey') == 2, peek('honey'); shot(); tap('SPACE', 8); do('frames 50'); read(); assert peek('honey') == 2; print('bees in age', a)
    k, u, v = [(k, x, y) for a, k, x, y, _, w in Q.FOLK if w == 'honey' and a == 0][0]; d = [i for i, q in enumerate(B.D) if q[4] == k][0]; goto(0, B.D[d][0], B.D[d][1] + 14); B.enter(d); B.go((k * 128 + u, v + H + 6), 4); tap('SPACE', 8); do('frames 50'); read(); assert peek('honey') == 2, 'she took a jar away'; B.leave(d)
    poke(hlife=1, coat=0); place(1160, 560); left = 2
    for _ in range(90):
        do('frames 40'); do('until present 10'); n = peek('honey')
        if n < left: assert n == left - 1 and peek('hlife') > 1, (n, left); left = n; do('frames 40'); shot(); tap('SPACE', 8); do('frames 20'); poke(hlife=1)
        if not left: break
        q = [int(c, 16) for c in __import__('re').findall(r'\b[0-9A-F]{2}\b', do('peek awake 16').split(':', 1)[1])]; e = next((q[i] | q[i + 1] << 8 for i in range(0, 16, 2) if q[i + 1]), 0)
        if e: q = [int(c, 16) for c in __import__('re').findall(r'\b[0-9A-F]{2}\b', do('peek $%04X 5' % e).split(':', 1)[1])]; place(q[1] | q[2] << 8, q[3] | q[4] << 8)
        else: place(*[(1160, 560), (1240, 520), (760, 300), (700, 560)][_ % 4])
    assert left == 0, left; print('both jars used, one at a time')
if K == 10:                                                                             # paint by lamplight; the wall; the moths
    room_ = {0: Q.NH + 1, 1: Q.NH + 2, 2: Q.NH + 3, 3: Q.NH + 4}; V = z['v']
    def global_spot(x, y): global spot; spot = x, y; do('until present 40'); place(x, y)
    def there(a, i):
        x, y, _ = Q.MARKS[i]; d = [j for j, q in enumerate(B.D) if q[4] == room_[i]][0]; goto(a, B.D[d][0], B.D[d][1] + 14); B.enter(d); f = E[a][H:, x // 2]; y0 = min((v for v in range(y - 12, y + 12) if f[v]), key=lambda v: abs(v - y + 4)); global_spot(x, y0); poke(hlife=8); do('frames 40'); return d
    for a in (2, 3):
        for i in range(4):
            poke(got=0); d = there(a, i); poke(hlife=8); shot(); assert not quiet_use(); do('frames 40'); poke(got=2, hlife=8); [do('poke tagok+%d 0' % q) for q in range(16)]; place(*spot); do('frames 20'); shot(); tap('SPACE', 8); do('frames 50'); read(); print('mark', i, 'in age', a, 'wall', peek('opened+22'), flush=True); assert peek('opened+22') == (a == 3 and i >= 2); poke(hlife=8); B.leave(d)
    B.wood = B.iron = V; d = there(3, 2); shot(); B.quiet = True; B.go((Q.TIN[0], Q.TIN[1] + H + 5), 3); shot(); tap('SPACE', 8); do('frames 50'); read(); assert peek('got') == 18, peek('got'); shot(); B.go((903, 212 + H), 4); B.leave(d); B.quiet = False; print('the tin behind the wall')
    def bitten(g):
        """how much life do moths cost, in a while beside one"""
        d = there(3, 0); poke(got=g, hlife=8, coat=0); lost = 0
        byte = lambda s: [int(c, 16) for c in __import__('re').findall(r'\b[0-9A-F]{2}\b', do(s).split(':', 1)[1])]; at = peek('sh_ents', 2); f = E[3][H:]
        for n in range(48):                                                             # beside each moth there is, again and again
            do('until present 40'); e = [byte('peek $%04X 10' % (at + 10 * i)) for i in range(18)]; m = [w for w in e if w[0] & 127 == 5]; assert m, 'no moths'; w = m[n % len(m)]; q = np.argwhere(f) - (w[3], (w[1] | w[2] << 8) // 2); q = q[(q ** 2).sum(1).argmin()]
            do('until present 40'); place((w[1] | w[2] << 8) + 2 * int(q[1]) & ~1, w[3] + int(q[0])); do('frames 24'); lost += 8 - peek('hlife'); poke(hlife=8); do('until present 40')
            for i, w in enumerate(e):
                if w[0] & 127 not in (0, 5): do('poke $%04X 0' % (at + 10 * i))
        do('until present 40'); place(192, 114); poke(hlife=8); do('frames 20'); B.leave(d); return lost
    n = bitten(2); m = bitten(18); print('bites without the paint', n, 'with it', m); assert n > 0 and m == 0
if K == 11:                                                                             # the rope across a charge: with it, without it, and what it is good for
    W = lambda s: [int(c, 16) for c in __import__('re').findall(r'\b[0-9A-F]{2}\b', do(s).split(':', 1)[1])]
    def husks():
        q = W('peek awake 16'); o = []
        for j in range(0, 16, 2):
            if q[j + 1]:
                e = q[j] | q[j + 1] << 8; b = W('peek $%04X 10' % e)
                if b[0] & 127 == 2: o.append((e, b[1] | b[2] << 8, b[3] | b[4] << 8, b[6], b[9]))
        return o
    def look(e): b = W('peek $%04X 10' % e); return b[1] | b[2] << 8, b[3] | b[4] << 8, b[5], b[6], b[7], b[9]
    spots = [(x, y) for y in range(300, 1500, 70) for x in range(200, 1900, 90) if F[1][y - 24:y + 25, x // 2 - 20:x // 2 + 21].all()]; spots = spots[::2] + spots[1::2]
    judged = [0, 0]
    def charge(g, hitit=False):
        """somebody who charges, and we step out of its way: its state afterwards"""
        poke(got=g, coat=0); n = k = 0
        for x, y in spots:
            poke(hlife=8); place(x, y); do('frames 24'); do('until present 40'); hs = [h for h in husks() if abs(h[1] - x) < 90 and abs(h[2] - y) < 60]
            if not hs: continue
            e, hx, hy, life, st = hs[0]; s = 1 if hx < 960 else -1; place(max(20, hx + 40 * s), hy); st = 0
            for i in range(60):
                do('until present 40'); q = look(e)
                if q[5] == 1: st = 1; break
            if not st: continue
            up = q[4] < 2; keys(['COMMA' if up else 'A']); seen = [1]; l0 = q[3]
            for i in range(44):
                do('until present 40'); do('frames 1'); q = look(e); seen.append(q[5])
                if q[5] == 3 or q[5] == 0 and 2 in seen: break
            keys([]); n += 1; k += q[5] == 3
            if q[5] == 3:
                do('frames 6'); shot(); poke(hinv=0); place(q[0], q[1]); do('frames 20'); do('until present 40'); alone = not [h for h in husks() if h[0] != e and h[4] != 3 and abs(h[1] - q[0]) < 50 and abs(h[2] - q[1]) < 40]; judged[alone] += 1; assert peek('hlife') == 8 or not alone, 'it bites, lying down'   # (another one, on its feet, may)
                if hitit:
                    place(q[0], q[1] + 9); do('tap Q 2'); do('tap SPACE 8'); do('frames 12'); do('until present 40'); l1 = look(e); print('a blow: life', l0, '->', l1[3], 'kind', W('peek $%04X 1' % e)[0]); shot(); assert l1[3] <= l0 - 2 & 255 or l1[3] > 200 or W('peek $%04X 1' % e)[0] & 127 == 0; hitit = False
                else:
                    for i in range(80):
                        do('until present 40'); q = look(e)
                        if q[5] != 3: break
                    print('on its feet again after', i, 'pictures'); assert 30 < i < 70
            if n == 5: break
        print('with' if g & 4 else 'without', 'the rope: tripped', k, 'of', n, flush=True); return k, n
    turn(1); poke(lvl=0); k, n = charge(3); assert n and not k; spots = spots[len(spots) // 2:] + spots[:len(spots) // 2]; k, n = charge(4, True); assert n and k * 2 >= n; print('lying down it was touched with nobody else near', judged[1], 'times, with another near', judged[0]); assert judged[1]
for c in ('tstats', 'snow', 'sdhits', 'peek errors 1', 'stack $7EE2 $7FF0'): print(do(c)[:170])
print('SIDE %d DONE in %.0f s' % (K, time.time() - T0))
