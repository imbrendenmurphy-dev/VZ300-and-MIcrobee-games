"""0.9.19: every guardian, fought by players who are NOT told how: they see what is on the picture (late), read what is on the panel (sometimes), and learn from it.   py tests/skill.py [bosses 1-6] [seeds]   (HP=4 hearts)
skilled: sees 0.1 s late, understands a hint at once, holds the shield up.   middling: 0.25 s, one deed in six forgotten.   beginner: 0.5 s, more than one in three forgotten, runs at it with the sword, needs to be told a few times, tarries when it is down.   lost: never understands a hint, tries things
-> for each: how long, how often beaten (out of hearts: the fight begins anew), how many hearts it cost, how many blows glanced off, how often it was down and got up again unhurt"""
import sys, os, random, pickle, statistics as st; sys.path[:0] = ['tools', 'tests']
import devboss as B, devmenu as T, whole as W, voyage as V, land as LN; from concurrent.futures import ProcessPoolExecutor
S = V.S; L = V.SY['land']; TRIES = S + 44; HP = int(os.environ.get('HP', 4)); LIMIT = 50 * 300
P = dict(skilled=dict(late=1, lapse=.04, read=.9, told=1, shield=1, wary=.8, tarry=0), middling=dict(late=3, lapse=.16, read=.5, told=.9, shield=.5, wary=.5, tarry=8), beginner=dict(late=6, lapse=.36, read=.22, told=.55, shield=0, wary=.2, tarry=20), lost=dict(late=6, lapse=.36, read=0, told=0, shield=0, wary=.2, tarry=20))
SPOT = {k: [(72, 63), (184, 63)] for k in (2, 3, 5)}
def boot(i):
    r = B.Run(); r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ'); r.run(300); r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); T.menu(r); r.tap('RIGHT')
    for _ in range(i - 1): r.tap('DOWN'); r.run(12)
    r.tap('FIRE'); r.waitfor('land'); r.settle(); assert not r.peek(S + 62)[0] & 2; return r
FREE = {}
def field(key, tide, gx, gy):
    """how far it is to (gx, gy) from everywhere, in squares of four: people find their way round a wall"""
    k = key, tide, gx >> 3, gy >> 3
    if k in FREE: return FREE[k]
    if (key, tide) not in FREE: c = W.AR.BY[key].painting(tide).cells(); f = (c == 0) | (c >= 16); FREE[key, tide] = [[x > 0 and bool(f[y][x - 1] and f[y][x]) for x in range(64)] for y in range(56)]
    f = FREE[key, tide]; g = min(((x, y) for y in range(56) for x in range(64) if f[y][x]), key=lambda p: abs(p[0] * 4 - gx) + abs(p[1] * 4 + 3 - gy)); d = {g: 0}; q = [g]
    for p in q:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = p[0] + a, p[1] + b
            if n not in d and 0 <= n[0] < 64 and 0 <= n[1] < 56 and f[n[1]][n[0]]: d[n] = d[p] + 1; q.append(n)
    FREE[k] = d; return d
def fight(r, kind, who, seed, fresh=True):
    q = P[who]; R = random.Random('%d %s %d' % (kind, who, seed)); T0 = 0 if fresh else r.t; fresh and (r.do('restore start', 'poke $%X %d' % (S + 12, HP), 'poke $%X %d' % (S + 20, HP), 'poke $%X 0' % TRIES, 'poke $%X 0' % (TRIES + 1), 'poke $%X 3' % r.sym('ghp')), setattr(r, 't', 0)); r.down = set(); r.run(2 + 2 * R.randrange(12))
    o = dict(t=0, beaten=0, lost=0, clank=0, wasted=0, knew=None); seen = []; hearts = r.peek(S + 12)[0]; knows = False; hit0 = 3; down = False; plan = None; wait = tarry = 0; shows = False; flee = 0; stuck = 0; pos = None; tide0 = None; tries = 0
    m = {n: r.sym(n) for n in ('m_no', 'm_no2', 'm_daze', 'ghp')}
    while r.t - T0 < LIMIT * (1 if fresh else 4):
        if r.where() != 'land': r.run(10); continue
        if r.g('tkon')[0]:
            r.hold(()); r.run(40); n = 0
            while r.g('tkon')[0] and n < 12: r.tap('FIRE'); r.run(25); n += 1
            if not knows and R.random() < (q['told'] if r.peek(TRIES)[0] else q['read']): knows = True; o['knew'] = r.t / 50
            continue
        e = r.own(); h = r.peek(S + 12)[0]; x, y = r.g('hx', 2); tide = r.peek(S + 9)[0]
        if h == 0 or h > hearts and hearts <= 1: o['beaten'] += 1; r.hold(()); hearts = h or 9; r.run(60); r.settle() if r.where() == 'land' else 0; down = False; seen = []; continue
        if h < hearts: o['lost'] += hearts - h; flee = R.randrange(4, 14)
        hearts = h
        if r.has('G%d' % kind): break
        if e is None: r.run(6); continue
        dz = bool(e[5] & 127); gp = r.peek(m['ghp'])[0]
        if down and not dz and gp == hit0: o['wasted'] += 1
        if dz and not down: tarry = R.randrange(q['tarry'] + 1)
        down = dz; hit0 = gp; seen.append((e[1], e[2], dz, tide)); seen = seen[-12:]; bx, by, bd, bt = seen[max(0, len(seen) - 1 - q['late'])]
        msg = r.g('msgp', 2); msg = msg[0] | msg[1] << 8; on = r.g('msgt', 2) != [0, 0]
        on = on and msg in (m['m_no'], m['m_no2'])
        if on and not shows:
            o['clank'] += 1
            if not knows and R.random() < q['read']: knows = True; o['knew'] = r.t / 50
        shows = on
        def steer(tx, ty, near=3):
            nonlocal stuck, pos
            a, b = tx - x, ty - y; ks = []
            if abs(a) > near: ks.append('RIGHT' if a > 0 else 'LEFT')
            if abs(b) > near: ks.append('DOWN' if b > 0 else 'UP')
            stuck = stuck + 1 if pos == (x, y) else 0; pos = (x, y)
            if ks and (abs(a) + abs(b) > 24 or stuck > 1):
                d = field(r.key_(), tide, tx, ty); cx, cy = (x + 2) >> 2, (y - 1) >> 2; o4 = {k: d.get((cx + u, cy + v), 9999) for k, u, v in (('LEFT', -1, 0), ('RIGHT', 1, 0), ('UP', 0, -1), ('DOWN', 0, 1))}; k = min(o4, key=o4.get)
                if o4[k] < 9999: ks = [k]
            if stuck > 3 and ks: ks = [R.choice(['UP', 'DOWN', 'LEFT', 'RIGHT'])]
            r.hold(ks[:1] if len(ks) > 1 and abs(a) > 2 * abs(b) else ks); return not ks
        def strike():
            a, b = bx - x, by - y
            if abs(a) < 25 and abs(b) < 9 or abs(b) < 20 and abs(a) < 10:
                r.hold(['RIGHT' if a > 0 else 'LEFT'] if abs(a) > abs(b) else ['DOWN' if b > 0 else 'UP']); r.run(3); r.hold(['FIRE']); r.run(4); r.hold(()); r.run(8 + (q['late'] * 2)); return
            steer(bx - 14 if bx > x else bx + 14, by)
        if R.random() < q['lapse']: r.hold(()) if R.random() < .5 else 0; r.run(6); continue
        if bd:
            if tarry > 0: tarry -= 1; r.hold(()); r.run(4); continue
            strike(); r.run(4); continue
        if flee > 0 and not (plan is not None and R.random() < .5): flee -= 1; steer(2 * x - bx if 30 < x < 226 else 128, 2 * y - by if 50 < y < 170 else 110); r.run(6); continue
        close = abs(bx - x) < 26 and abs(by - y) < 20; act = knows
        if not act and R.random() < (.012 if who == 'lost' else .006): act = True; tries += 1                     # just tries something
        if plan is None and act: plan = R.randrange(2) if kind in (1, 6) or R.random() < .3 else int(x > 128)
        if plan is not None and kind != 4:
            if kind in (1, 6):
                r.hold(()); r.tap('CONCH', 6)
                if r.has('HOME'): r.run(16); r.tap('UP', 6)
                r.run(40 + 4 * q['late']); plan = None if not knows or not tide else 0; continue
            sx, sy = SPOT[kind][plan]
            if steer(sx, sy) or r.g('zone')[0] >= r.zspot: r.hold(()); r.run(4); r.tap('FIRE'); r.run(10); plan = None
            r.run(4); continue
        if close and plan is None and R.random() < q['shield'] * (.6 if knows else .4):                                                                 # look at it, stand: the shield
            a, b = bx - x, by - y; r.hold(['RIGHT' if a > 0 else 'LEFT'] if abs(a) > abs(b) else ['DOWN' if b > 0 else 'UP']); r.run(2); r.hold(()); r.run(8); continue
        if (kind == 4 and knows or close) and R.random() < q['wary']: steer(2 * x - bx, 2 * y - by if abs(by - y) > 3 else 130); r.run(6); continue
        strike() if not (kind == 4 and knows) else r.hold(()); r.run(4)
    else: o['beaten'] = max(o['beaten'], 0); o['never'] = 1
    r.hold(()); o['t'] = (r.t - T0) / 50; return o
def boss(a):
    kind, seeds = a; r = None
    try:
        r = boot(kind); ps = pickle.load(open('build/packs.sym', 'rb'))[r.key_()]; r.sym = lambda n: ps[n]; r.zspot = LN.Z['S0']; r.do('snap start'); return kind, [(w, s, fight(r, kind, w, s)) for w in (os.environ.get('WHO') or 'skilled middling beginner lost').split() for s in seeds]
    except Exception as e: import traceback; return kind, traceback.format_exc()[-900:]
    finally: r and r.p.kill()
NAMES = ['', 'Bailiff', 'Bellows', 'Snuffer', 'Bosun', 'Keeper', 'Loose End']
if __name__ == '__main__':
    ks = [int(c) for c in (sys.argv[1] if len(sys.argv) > 1 else '123456')]; seeds = range(1, 1 + int(sys.argv[2] if len(sys.argv) > 2 else 3)); bad = 0
    with ProcessPoolExecutor(4) as ex:
        for kind, o in ex.map(boss, [(k, seeds) for k in ks]):
            if isinstance(o, str): print(NAMES[kind], o, flush=True); bad = 1; continue
            for w in dict.fromkeys(q[0] for q in o):
                v = [q[2] for q in o if q[0] == w]; f = lambda n: '/'.join('%d' % q[n] for q in v); print('%-9s %-9s seconds %-15s out of hearts %-8s hearts lost %-10s hints seen %-8s got up unhurt %-8s understood at %s%s' % (NAMES[kind], w, f('t'), f('beaten'), f('lost'), f('clank'), f('wasted'), '/'.join('-' if q['knew'] is None else '%d' % q['knew'] for q in v), '   NOT WON in 5 min: %d' % sum(q.get('never', 0) for q in v) if any('never' in q for q in v) else ''), flush=True)
    sys.exit(bad)
