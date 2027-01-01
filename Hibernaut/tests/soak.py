"""Somebody hammers at random on all the keys, in every region, cold and warm.  py tests/soak.py  -> 16 of them, six at a time;  py tests/soak.py seed [vzemu lines]"""
import sys, random, os, subprocess; sys.path.insert(0, 'tests')
if len(sys.argv) < 2:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: [print(o.stdout.strip()[-330:]) for o in ex.map(lambda i: subprocess.run([sys.executable, 'tests/soak.py', str(i)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), range(int(os.environ.get('FROM', 0)), int(os.environ.get('FROM', 0)) + 16))]
    sys.exit()
from ride import *
seed = int(sys.argv[1]); r = random.Random(seed); z = VZ(sys.argv[2:], 'soak%d' % seed); reg = seed % 8; w = seed >> 3 & 1; q = REG[reg]; pl = q.cradles + [(x, y) for _, x, y in q.items]; x, y = r.choice(pl)
z.begin((reg, x, y), (w and 255 & ~(1 << HULL)) | (r.randrange(256) & ~(1 << HULL) & ~(1 << reg)), 1023 if seed & 16 or r.random() < .7 else r.randrange(1024), tuple((a, i) for a in range(8) for i in range(len(REG[a].walls)) if r.random() < .5), tuple(a for a in range(8) if REG[a].boss and r.random() < .5)); z('snowreset'); z('tmark nfields'); d_ = R_; far = set(); ov = 0
for i in range(700):
    if r.random() < .08: d_ = L if d_ == R_ else R_
    z.hold(sum(k for k, p in ((d_, .85), (J, .4), (F, .4), (U, .3), (D, .15), (64, .01)) if r.random() < p)); z('frames %d' % r.randint(3, 14))
    if i % 7 == 0 and z.peek('ovl')[0] == 0:
        q = z.pic(z.keys)
        if q: far.add((q['region'], q['hx'] // 128, q['hy'] // 56)); assert q['hx'] < 1024 and (q['hy'] <= 384 or q['hy'] > 65500) and q['hlife'] <= q['lifemax'] <= 12, q
    elif i % 7 == 0: ov += 1
z.shot('end'); print('soak', seed, 'from', NAMES[reg], 'warm' if w else 'cold', 'screens', len(far), 'regions', len({f[0] for f in far}), 'fights and maps', ov, z('tstats').splitlines()[0][18:60], '|', ' | '.join(z(c).strip()[:70] for c in ('peek errors', 'sdhits', 'snow')))
