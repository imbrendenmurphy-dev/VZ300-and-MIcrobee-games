"""0.9.19: the crabs and gulls of the places, each hunted down by players of four kinds (see tests/skill.py): seconds and hearts for each foe, and how often out of hearts.   py tests/foes.py [places, with commas] [seeds]"""
import sys, random, os; sys.path[:0] = ['tools', 'tests']
import voyage as V, areas as AR, devboss as B, devmenu as T, skill as K; from concurrent.futures import ThreadPoolExecutor
S = V.S; L = V.SY['land']; PLACES = (sys.argv[1:] + ['cave,tamber,salt,whistle,stair1,pipes1,works1,kiln1,ebb2'])[0].split(','); N = int((sys.argv[2:] + ['2'])[0]); WHO = (os.environ.get('WHO') or 'skilled middling beginner lost').split()
def hunt(r, key, who, seed):
    q = K.P[who]; R = random.Random('%s %s %d' % (key, who, seed)); r.do('restore start', 'poke $%X 4' % (S + 12), 'poke $%X 4' % (S + 20)); r.down = set(); r.t = 0; r.run(2 + R.randrange(20))
    foes = lambda: [e[i:i + 9] for e in [r.g('ent', 108)] for i in range(0, 108, 9) if e[i] in (16, 17)]
    o = dict(foes=len(foes()), slain=0, lost=0, beaten=0); h0 = 4; n0 = o['foes']; stuck = 0; pos = None; late = []; flee = 0
    while r.t < 50 * 25 * max(1, o['foes']):
        if r.where() != 'land': r.run(10); continue
        if r.key_() != key: o['left'] = 1; break
        if r.g('tkon')[0]: r.settle(); continue
        h = r.peek(S + 12)[0]; F = foes()
        if h > h0 and h0 <= 1 and h == 4: o['beaten'] += 1; n0 = len(F); h0 = h; continue
        if h < h0: o['lost'] += h0 - h; flee = R.randrange(2, 8) if who != 'skilled' else 0
        h0 = h; o['slain'] += max(0, n0 - len(F)); n0 = len(F)
        if h == 0: r.run(10); continue
        if not F: break
        x, y = r.g('hx', 2); late.append(F); F = late[max(0, len(late) - 1 - q['late'])] or F; f = min(F, key=lambda f: abs(f[1] - x) + abs(f[2] - y)); a, b = f[1] - x, f[2] - y
        if R.random() < q['lapse']: r.hold(()); r.run(6); continue
        if flee: flee -= 1; r.hold(['LEFT' if a > 0 else 'RIGHT']); r.run(4); continue
        if abs(a) < 25 and abs(b) < 9 or abs(b) < 20 and abs(a) < 10: r.hold(['RIGHT' if a > 0 else 'LEFT'] if abs(a) > abs(b) else ['DOWN' if b > 0 else 'UP']); r.run(3); r.hold(['FIRE']); r.run(4); r.hold(()); r.run(8 + 2 * q['late']); continue
        d = K.field(key, r.peek(S + 9)[0], f[1], f[2]); cx, cy = (x + 2) >> 2, (y - 1) >> 2; w = {k: d.get((cx + u, cy + v), 9999) for k, u, v in (('LEFT', -1, 0), ('RIGHT', 1, 0), ('UP', 0, -1), ('DOWN', 0, 1))}; k = min(w, key=w.get)
        stuck = stuck + 1 if pos == (x, y) else 0; pos = (x, y); r.hold([R.choice(list(w)) if stuck > 3 else k]); r.run(4)
    r.hold(()); o['t'] = r.t / 50; return o
def one(key):
    r = B.Run(); out = []
    try:
        r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ'); r.run(300); r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); T.menu(r)
        pg, ln = next((p, l) for p, (_, ls) in enumerate(T.P) for l, (_, b) in enumerate(ls) if b[:2] == (T.dev.AREA, AR.BY[key].no))
        for _ in range(pg): r.tap('RIGHT'); r.run(12)
        for _ in range(ln): r.tap('DOWN'); r.run(12)
        r.tap('FIRE'); r.waitfor('land'); r.settle(); r.set('SWORD'); r.do('snap start')
        for w in WHO:
            os_ = [hunt(r, key, w, s) for s in range(N)]; f = sum(o['foes'] for o in os_); out.append((w, f, sum(o['slain'] for o in os_), sum(o['lost'] for o in os_), sum(o['beaten'] for o in os_), sum(o['t'] for o in os_)))
        return key, out
    except Exception as e: return key, '*** %s %s' % (type(e).__name__, str(e)[-300:])
    finally: r.p.kill()
if __name__ == '__main__':
    tot = {w: [0] * 5 for w in WHO}; bad = 0
    with ThreadPoolExecutor(2) as ex:
        for k, out in ex.map(one, PLACES):
            if isinstance(out, str): print(k, out); bad = 1; continue
            for w, *v in out: tot[w] = [a + b for a, b in zip(tot[w], v)]; print('%-9s %-9s foes %2d  slain %2d  hearts lost %2d  out of hearts %d  %4.0f s' % (k, w, *v), flush=True)
    for w, (f, s, l, b, t) in tot.items(): print('ALL %-9s slain %d of %d, %.2f hearts and %.1f s for each, out of hearts %d' % (w, s, f, l / max(1, s), t / max(1, s), b))
    sys.exit(bad)
