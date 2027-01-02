"""How the time of a picture is spent, in T, by routine (main labels), at a place of a mile with the gun held.  py tests/prof.py MILE PICTURE [n]"""
import subprocess, os, sys, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m, p = int(sys.argv[1]), int(sys.argv[2]); n = 200; f = 'build/t/prof%d_%d' % (m, p)
open(f + '.txt', 'w').write('\n'.join(['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'sym build/main.sym', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % (m - 1), 'frames 60', 'tap SPACE 4', *(['frames 80', 'tap SPACE 4'] if m == 1 else []), 'until picture 100', *([] if '-q' in sys.argv else ['down SPACE']), *(['poke inv 250', *(['poke drone 1'] if '-d' in sys.argv else []), 'frames 100'] * (p // 50)), 'poke inv 240', 'prof 1', 'peek cu 2', 'frames %d' % (2 * n), 'peek cu 2', 'profsave ' + f + '.prof']) + '\n')
o = subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; c = [int(b + a, 16) for a, b in re.findall(r'(?m)^cu \w+: (\w\w) (\w\w)', o)]; n = c[1] - c[0] if 100 < c[1] - c[0] <= 200 else n; t = {}
for l in open(f + '.prof'):
    q = l.split()
    try: v, nm = [w for w in q if w.replace(',', '').isdigit()][0], [w for w in q if re.match(r'^[A-Za-z_][\w.]*$', w)][0]
    except IndexError: continue
    b = nm if nm in ('flush.wait', 'flush.pad') else nm.split('.')[0]; t[b] = t.get(b, 0) + int(v.replace(',', ''))
w = sum(t.pop(k, 0) for k in ('flush.wait', 'flush.pad')) / n
print('mile %d at %d: %d pictures in 400 fields | T a picture (141360 there are), waiting %d:' % (m, p, n, w), '  '.join('%s %d' % (k, v / n) for k, v in sorted(t.items(), key=lambda q: -q[1])[:48]))
