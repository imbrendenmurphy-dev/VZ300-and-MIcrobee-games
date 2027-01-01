"""The six guardians, fought with the keys: py tests/fights.py  -> all of them, once with the gun and once without; or py tests/fights.py N gun|calm [vzemu lines]
The bot sees LOOK pictures ahead (25 a second) where it will hurt, as somebody does who knows the attack, and keeps away. How often was it hurt all the same? How long did it take?"""
import sys, os, subprocess; sys.path.insert(0, 'tests'); from ride import *
import guards
LOOK = int(os.environ.get('LOOK', 24)); WHERE = [0, 1, 2, 3, 4, 6]
AIMS = [(6, -7, 8, 0), (6, -10, 6, -4), (0, -13, 0, -6), (6, -4, 6, 4), (0, 0, 0, 6)]
def fight(n, how, extra):
    r = WHERE[n]; q = REG[r].boss; g = guards.GUARDS[n]; Z = np.load('build/guard%d.npz' % n); C = [Z[str(k)] for k in Z['names']]; z = VZ(extra, 'f%d%s' % (n, how[0])); d = z.begin((r, (q[1] + q[3]) // 2, REG[r].boss[4]), 0 if n == 5 else 1 << r, 1023 if n else 1, (), (), (), 6 + n)
    for _ in range(20):                                                                   # let the hall take us
        if z.peek('ovl')[0] == 1: break
        z.hold(0); z('frames 5')
    z.many(['sym build/ov_fight.sym', 'until picture 200']); m = np.zeros((14, 32), np.uint8); m[13] = 1; m[:, 0] = m[:, 31] = 1
    for x0, y, x1 in g.ledges: m[y, x0:x1] = 2
    f = 'build/t/%s' % z.tag; m.tofile(f + '.cells'); P = z.pilot; P('sky'); P('map 32 14 %s.cells' % f); P('rings'); P('avoid'); P('got ' + ' '.join('1' if n or not i else '0' for i in range(10)))
    V = SYM['vars']; hurt = []; life = None; plan = []; pics = 0; shot = {40, 200, 330, 500}; last = -1; fast = 0; end = None; none = {}
    while pics < 6000:
        o = z.many(['peek vars %d' % (SYM['varsend'] - V), 'peek held 1', 'peek under 1', 'peek blink 1', 'peek now 1', 'peek cn 1', 'peek hp 1', 'peek lived 1']); b = [[int(v, 16) for v in w.split(':')[1].split()] for w in o]; v = b[0]; G = lambda k, w=1: v[SYM[k] - V] | (v[SYM[k] - V + 1] << 8 if w > 1 else 0)
        now, i = b[4][0], len(C[b[4][0]]) - b[5][0]; clip = C[now]; d = {k: G(k, 2 if k in WORDS else 1) for k in ('hx', 'hy', 'hyf', 'hvx', 'hvy', 'hmode', 'hface', 'hside', 'hcurl', 'hwet', 'hknock', 'hdrop', 'hcoy', 'jbuf', 'hwind', 'hrun', 'hdash', 'hmant')}; d.update(held=b[1][0], under=b[2][0], blink=b[3][0], ringx=0, ringy=0, zt=0, zx=0, zy=0, sel=0, selx=0, sely=0); d['hy'] -= 65536 * (d['hy'] > 32767)
        if life is not None and G('hlife') < life: hurt.append((now, i)); plan = []
        life = G('hlife')
        if life <= 2 and how != 'idle': z.poke(hlife=G('lifemax')); life = G('lifemax'); fast += 1
        fr = clip[min(i, len(clip) - 1)]; wk = fr[1793:1797]; w = clip[min(i + 6, len(clip) - 1)][1793:1797]
        if now != last: plan = []; last = now
        if not plan:
            a = np.concatenate([np.zeros((1, 2048), np.uint8), clip[i:i + LOOK + 4]]); a.tofile(f + '.boxes'); P('boxes %s.boxes %d' % (f, len(a))); z.tell(d); tx = (int(w[0]) + int(w[2])) // 2 if w[1] or w[3] else 64
            if how == 'calm': tx = 26 if d['hx'] < 64 else 100
            elif w[3] and w[1] > 30: tx = max(12, tx - 40) if d['hx'] < tx else min(114, tx + 40)     # low: from the side
            p = P('live %d %d 6000' % (LOOK, tx)).split(); plan = list(bytes.fromhex(p[2] if len(p) > 2 else '')) [:9] or [0]
            if p[0] == 'none': none[now, i] = none.get((now, i), 0) + 1
        k = plan.pop(0) if how != 'idle' else 0
        if how == 'gun' and (wk[1] or wk[3]) and not d['hcurl'] and now in (1, 5, 6, 7, 8, 9):
            for up in (0, 1):
                s = -1 if (k & 4 or not k & 12 and d['hface']) else 1; am = 0 if not up else 1 if k & 12 else 2; ox, oy, vx, vy = AIMS[am]; hit = any(wk[0] - 2 <= d['hx'] + s * (ox + vx * t) <= wk[2] + 2 and wk[1] - 1 <= d['hy'] + oy + vy * t <= wk[3] + 1 for t in range(1, 12))
                if hit: k |= F | up; break
            else:
                if not k & 0x2E and d['hmode'] == 0 and wk[1] <= d['hy'] - 7 <= wk[3]: k |= R_ if d['hx'] < wk[0] else L     # turn round
            if k & F and pics % 4 == 3: k &= ~F
        c = z.press(k); z.keys = k; o = z.many(c + ['frames 0', 'until picture 20']); pics += 1
        if pics in shot: z.shot('%d' % pics)
        if 'NOT' in o[-1]:
            if z.peek('ovl')[0] != 1: break
            z.many(['until picture 60']) if 0 else None; z.hold(0); z('frames 24'); z.tap(F); o = z('until picture 40')
            if 'NOT' in o:
                z.talk()
                for _ in range(20):
                    if z.peek('ovl')[0] != 1: break
                    z.talk()
                break
            plan = []
    z.many(['sym build/main.sym']); b, s = z.peek('beaten')[0], z.peek('spared')[0]; z.on(); z.shot('after'); names = [str(q) for q in Z['names']]
    print('%-14s %-4s %s in %5.1f s, hurt %d times: %s; no way out %d times%s | %s' % (g.name, how, 'WON' if b and (s and 1) == (how != 'gun') else 'NOT AS MEANT beaten %d spared %d' % (b, s), pics / 25, len(hurt), ' '.join('%s@%d' % (names[c], i) for c, i in hurt[:12]), sum(none.values()), ' ' + ' '.join('%s@%d' % (names[c], i) for c, i in list(none)[:8]), ' '.join(z.end().split('\n')[:3])), flush=True); subprocess.call([sys.executable, 'tests/sheet.py', 'build/%s.png' % z.tag, '5', *z.shots])
if __name__ == '__main__':
    if len(sys.argv) > 2: fight(int(sys.argv[1]), sys.argv[2], sys.argv[3:]); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: [print('\n'.join(o.strip().split('\n')[-6:])) for o in ex.map(lambda a: subprocess.run([sys.executable, 'tests/fights.py', *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout, [(str(n), h) for h in os.environ.get('HOW', 'gun calm').split() for n in range(6)])]
