"""How hard is the game, and where?  Reads what tests/whole.py's players went through (build/t/whole_*.json).     py tests/hard.py [seeds]"""
import json, sys, glob, os, collections, statistics as st; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = ['build/t/whole_%s.json' % s for s in sys.argv[1].split(',')] if len(sys.argv) > 1 else sorted(glob.glob('build/t/whole_*.json')); R = [json.load(open(f)) for f in F]; C = collections.defaultdict
print('%d games' % len(R))
for f, r in zip(F, R): e = r[-1]; print('  %-12s %5.0f min of play, level %d, life %d, %2d candles, %d deaths, %d blows taken, %s' % (os.path.basename(f)[6:-5], e['min'], e['level'], e['of'], e['candles'], e['deaths'], e['hits'], 'THE END' if any(q['kind'] == 'THE END' for q in r) else e['why']))
W = C(lambda: [0, 0, 0, 0, [], set()]); K = C(lambda: [0, 0])
for i, r in enumerate(R):
    for a, b in zip(r, r[1:]): W[a.get('wing', '?'), a['warm']][0] += max(0, b['min'] - a['min'])
    for e in r:
        w = W[e['wing'], e['warm']]; w[4].append(e['level']); w[5].add(i)
        if e['kind'] == 'hit': w[1] += 1; w[2] += e['took']; K[e['wing'], e['warm'], e['by']][0] += 1; K[e['wing'], e['warm'], e['by']][1] += e['took']
        w[3] += e['kind'] == 'DIED'
print('\nwing                       games   min  level        blows a min   life lost a min   deaths')
for (n, t), (m, h, l, d, lv, g) in sorted(W.items(), key=lambda q: min(q[1][4])): print('%-17s %-8s %4d %6.1f  %d to %d  %12.1f %14.1f %10d' % (n[4:], 'turned' if t else 'standing', len(g), m, min(lv), max(lv), h / max(m, .1), l / max(m, .1), d))
print('\nguardian      fought  lost  won at first   level (first time)   life lost when won (of)   seconds')
G = C(list)
for r in R:
    for e in r:
        if e['kind'] in ('WON', 'LOST'): G[e['who']].append(e)
for n, l in sorted(G.items(), key=lambda q: min(e['min'] for e in q[1])):
    f = [e for e in l if e['tries'] == 1]; w = [e for e in l if e['kind'] == 'WON']; print('%-12s %6d %5d %8d of %d   %-18s   %-22s   %s' % (n, len(l), len(l) - len(w), sum(e['kind'] == 'WON' for e in f), len(f), ' '.join(str(e['level']) for e in f), ' '.join('%d/%d' % (e['hurt'], e['of']) for e in w), ' '.join(str(e['secs']) for e in w)))
print('\nwho hurts most (kind: 1 floor, 2 air, 3 ceiling, 7, 8 as in the casts)'); [print('  %-17s %-8s %-6s %3d blows, %3d life' % (n[4:], 'turned' if t else 'standing', b, h, l)) for (n, t, b), (h, l) in sorted(K.items(), key=lambda q: -q[1][1])[:14]]
s = [(e['min'], e['wing'], e['warm'], e['why']) for r in R for e in r if e['kind'] == 'STUCK']; print('\nstuck: %d' % len(s)); [print('  ', *q) for q in s[:12]]
