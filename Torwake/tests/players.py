"""What the playtesters (player.py) met with, from their logs.   py tests/players.py [b|1|land]"""
import sys, glob, json, collections
W = sys.argv[1] if len(sys.argv) > 1 else 'b'; T = collections.defaultdict(list)
for f in glob.glob('build/t/pl_*.log'):
    l = [v for v in open(f, encoding='utf8', errors='replace').read().splitlines() if v]; p = f.replace('\\', '/').split('pl_')[1][:-4].split('_')
    if not (p[0].startswith('b') if W == 'b' else p[0].isdigit() if W == '1' else p[0] == 'land') or len(p) != 3 or p[1] not in ('new', 'fair', 'good'): continue
    try: r = json.loads(l[-1])
    except Exception: r = dict(how='NOT FINISHED: ' + (next((v[:90] for v in reversed(l) if ' min ' in v), l[-1][:90] if l else 'nothing')), minutes=0, falls=-1, marks={}, hurts={})
    T[p[0], p[1]].append((p[2], r))
for (w, k), v in sorted(T.items(), key=lambda q: (q[0][0], 'new fair good'.split().index(q[0][1]))):
    print('%-5s %-5s' % (w, k), ' | '.join('%s: %s, %s min, falls %d, hearts lost %d%s' % (s, r['how'], r['minutes'], r['falls'], sum(r['hurts'].values()), ''.join(', blows %d useful %d' % tuple(m['blows']) for m in r['marks'].values() if isinstance(m, dict) and W == 'b')) for s, r in sorted(v)))
