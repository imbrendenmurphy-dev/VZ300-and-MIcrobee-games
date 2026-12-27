"""Reads what tests/fair.py measured (build/t/fair_*.json) and says which creatures are unfair, and which are asleep.   py tests/fairsum.py [tag]
The yardstick, for one creature met alone:
  UNFAIR   none of the three can beat it without losing more than KNOWN lives; or there is a weapon it cannot be beaten with (and it hurts her meanwhile: a creature that only keeps away is not unfair); or somebody wary loses more than WARY
  CRUEL    a masher loses more than MASH lives
  TAME     a masher is never hurt by it"""
import json, glob, sys, collections, os
KNOWN, WARY, MASH = 1.0, 2.0, 4.0
def table(R):
    G = collections.defaultdict(list); o = ['%-11s %-8s %s   verdict' % ('', '', ' | '.join('%-28s' % (w + ': won, lives lost, s') for w in ('masher', 'wary', 'knows')))]
    for r in R: G[r['cast'], r['name'], r['warm']].append(r)
    n = 0
    for (c, nm, w), l in G.items():
        cells = []; bad = []; best = {}; tot = []
        for who in ('masher', 'wary', 'knows'):
            m = [r for r in l if r['who'] == who and r['end'] != 'left']
            if not m: cells.append('%-28s' % '-'); continue
            by = []; al = []
            for arm in (0, 1, 2):
                q = [r for r in m if r['arm'] == arm]
                if not q: continue
                win = sum(r['end'] in ('WON', 'PAST') for r in q) / len(q); lost = sum(sum(h[1] for h in r['hurts']) for r in q) / len(q); t = sum(r['n'] for r in q) / len(q) / 25; by.append('%3.0f%% %3.1f %2.0f' % (win * 100, lost, t)); al.append((win, lost, 'sabre pike censer'.split()[arm], max(sum(1 for h in r['hurts'] if a <= h[0] < a + 100) for r in q for a in [h[0] for h in r['hurts']] or [0])))
            cells.append('%-28s' % ' '.join(by)); L = sum(a[1] for a in al) / len(al); W = sum(a[0] for a in al) / len(al)
            for q in al: best.setdefault(q[2], []).append(q)
            tot.append((W, L))
            if who == 'wary': bad += ['UNFAIR to a newcomer: loses %.1f, wins %d%%' % (L, W * 100)] * (L > WARY)
            if who == 'masher': bad += ['CRUEL to a masher: %.1f' % L] * (L > MASH) + ['TAME'] * (L == 0)
        if tot and min(L for W, L in tot if W >= .6 or L < .4 or W == max(t[0] for t in tot)) > KNOWN: bad.append('UNFAIR to all: nobody loses less than %.1f' % min(t[1] for t in tot))
        bad += ['UNFAIR with the ' + a for a, q in best.items() if max(t[0] for t in q) < .6 and min(t[1] for t in q) > .4]
        n += any('UNFAIR' in b or 'CRUEL' in b for b in bad); o.append('%-11s %-8s %s   %s' % (nm, 'turned' if w else 'standing', ' | '.join(cells), '; '.join(bad) or 'fair'))
    return '\n'.join(o + ['%d of %d want looking at' % (n, len(G))])
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); tag = sys.argv[1] if len(sys.argv) > 1 else 'fair'
    print(table([r for c in 'dead bones cook ball clock glass wall stage lake court'.split() if os.path.exists('build/t/%s_%s.json' % (tag, c)) for r in json.load(open('build/t/%s_%s.json' % (tag, c)))]))
