"""py tests/play/sum.py: what build/play/log.jsonl says"""
import sys, json, collections as C, statistics as S
L = [json.loads(l) for l in open('build/play/%s.jsonl' % (sys.argv[1:] or ['log'])[0])]; SK = 'novice casual regular expert rusher explorer'.split(); G = C.defaultdict(list); [G[o['skill'], o['flight']].append(o) for o in L]
print('goes:', len(L)); print('passed on a go / goes, machines lost a go, seconds of a won go'); print('flight ' + ' '.join('%-18s' % s for s in SK))
for f in range(11):
    r = []
    for s in SK: q = G[s, f]; w = [o for o in q if o['res'] == 'done']; r.append('%d/%d %.1f %4s %s' % (len(w), len(q), S.mean(len(o['deaths']) for o in q), round(S.median(o['secs'] for o in w)) if w else '-', ''.join(sorted({o['res'][0:5] for o in q if o['res'] not in ('done', 'lost')}))) if q else '-')
    print('%4d   ' % (f + 1) + ' '.join('%-18s' % x for x in r))
for s in SK:
    q = [o for o in L if o['skill'] == s]; h = C.Counter(); d = C.Counter(); [h.update(o['hurt']) for o in q]; [d.update(x[0] for x in o['deaths']) for o in q]; print(s, 'hits by', dict(h.most_common()), ' lost to', dict(d.most_common()))
for f in range(11):
    q = [o for o in L if o['flight'] == f]; d = C.Counter(); [d.update((x[0], x[2] // 64 * 64, x[3] // 64 * 64) for x in o['deaths']) for o in q]; print(f + 1, 'lost at', [(k, n) for k, n in d.most_common(5)], 'lowest fuel', min((o['lowfuel'] for o in q), default='-'), 'home to mend', sum(o['healed'] > 10 for o in q))
