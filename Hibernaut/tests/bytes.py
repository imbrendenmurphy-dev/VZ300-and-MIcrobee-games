"""Is the view, dot for dot, the piece of the painting that it should be?   py tests/bytes.py  -> six machines at once;  py tests/bytes.py seed [vzemu lines]
The title's own camera is sent about, slow and fast, through all regions, cold and warm, with walls whole and gone."""
import subprocess, random, re, sys, os, numpy as np; sys.path.insert(0, 'tools'); from world import REG
if len(sys.argv) < 2:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: [print(o.stdout.strip()) for o in ex.map(lambda i: subprocess.run([sys.executable, 'tests/bytes.py', str(i)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), range(1, 13))]
    sys.exit()
seed = int(sys.argv[1]); r = random.Random(seed); N = 64; T = 'build/t/y%d' % seed; SYM = {l.split()[1]: int(l.split()[0], 16) for n in ('main', 'ov_menu') for l in open('build/%s.sym' % n) if len(l.split()) == 2}
c = ['sdsave off', 'sdstrict on', *(sys.argv[2:] or ['sdspc 64', 'sdlat 6000 500', 'sdspi 13']), 'sd release', 'sym build/main.sym', 'crash $7800', 'vz release/HIBERNAU.VZ', 'until OM_TITLE 3000', 'poke nofilm 1', 'poke wcalm 1']; two = lambda a, v: ['poke %d %d' % (a, v & 255), 'poke %d %d' % (a + 1, v >> 8)]
P = lambda: (r.randrange(0, 1024 - 128, 2), r.randrange(0, 384 - 56)); walls = [(q, i) for q in range(8) for i in range(len(REG[q].walls))]; tours = []
for i in range(10):
    k = (seed * 10 + i) % 16; q, w = k >> 1, k & 1; a, b = P(), P()
    if REG[q].walls and r.random() < .7: v = r.choice(REG[q].walls); b = tuple(max(0, min(m, (p + r.randint(-60, 0)) // 2 * 2)) for p, m in ((v[1] * 4, 894), (v[2] * 4, 326)))
    tours.append((q, w)); t = SYM['TOUR'] + 10 * i; c += ['poke %d %d' % (t, q), 'poke %d %d' % (t + 1, w)] + sum([two(t + 2 + 2 * j, v) for j, v in enumerate((*a, *b))], [])
for i in range(N):
    if i % 6 == 0: c += ['poke tour_move+1 %d' % r.choice((2, 4, 4, 8)), 'poke tour_move+3 %d' % r.choice((1, 2, 3, 6))]
    if i % 5 == 4: c += ['until tour_move 40', 'poke broken %d' % r.randrange(4)] + ['poke tagok+%d 0' % q for q in range(16)] + ['poke p_half 0', 'poke asked 0']
    c += ['frames %d' % r.randint(2, 30), 'until view 40', 'until sprite 40', 'peek camx 4', 'peek warm 1', 'peek region 1', 'peek broken 1', 'dump %s_%d.bin' % (T, i)]
c += ['peek errors', 'sdhits']; open(T + '.txt', 'w').write('\n'.join(c) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', T + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
get = lambda n: [[int(x, 16) for x in m.split()] for m in re.findall(n + r' \w+: (.*)', o)]; cam, warm, reg, brk = (get(n) for n in ('camx', 'warm', 'region', 'broken')); assert len(cam) == N, o[-900:]; bad = 0; seen = set(); ch = 0; Z = {}
for i in range(N):
    x, y, w, q, b = cam[i][0] | cam[i][1] << 8, cam[i][2] | cam[i][3] << 8, warm[i][0], reg[i][0], brk[i][0]; m = np.fromfile('%s_%d.bin' % (T, i), np.uint8); os.remove('%s_%d.bin' % (T, i)); d = m[0x6000:0x6000 + 1792].reshape(56, 32); v = np.stack([d >> 6, d >> 4 & 3, d >> 2 & 3, d & 3], -1).reshape(56, 128)
    if q not in Z: z = np.load('build/ark%d.npz' % q); Z[q] = {k: z[k] for k in z.files if k.startswith('img')}
    t = Z[q]['img%d' % w].copy(); u = t[y:y + 56, x:x + 128].copy()
    for j in range(len(REG[q].walls)):
        if b >> j & 1: a = Z[q]['img%d_%d' % (w, j)]; k = a != Z[q]['img%d' % w]; t[k] = a[k]
    t = t[y:y + 56, x:x + 128]; ch += (t != u).any(); seen.add((q, w))
    if (v != t).any(): bad += 1; print('WRONG at', x, y, 'region', q, 'ark', w, 'walls', b, (v != t).sum(), 'dots')
print('seed', seed, ':', N, 'views,', bad, 'wrong; in', len(seen), 'of 16 places,', ch, 'with a wall gone;', ' '.join(o.splitlines()[-2:]))
