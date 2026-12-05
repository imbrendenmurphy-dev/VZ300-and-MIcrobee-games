"""Zig-zag play: run one way, turn, run back, hop and dig, over and over, as a
person does (ubstress's random keys hardly ever turn back and forth), and the
whole screen checked (tools/ubcheck.py) as it goes.
    py tools/ubzig.py DISK SYMDIR [stages...]        (SEED=n: other play)
Also the most cells that one slot had on show (its count must hold over 255),
and the fewest free slots seen."""
import sys, os, random, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ubcheck as U
import data

disk, sd = sys.argv[1], sys.argv[2]
stages = [int(a) for a in sys.argv[3:]] or list(range(20))
S = U.symbols(sd)
ST = data.stages()
SEED = int(os.environ.get('SEED', '0'))
NW, NZ = 10, 14


def poke(v, n):
    return 'pokeb 4 $%04X %d' % (S[v], n)


def one(st):
    R = random.Random(SEED * 1000 + st)
    w = ST[st]['W']
    steps = ['typeat A> BIX' + chr(92) + 'r', 'until $%04X 6000' % S['tp_play'], 'fields 100',
             poke('startstg', st), 'tap SPACE 3', 'seconds 7', '@']
    for k in range(NW):
        x = 4 + (w - 12) * k // (NW - 1)
        steps += [poke('chkx', x & 255), 'pokeb 4 $%04X %d' % (S['chkx'] + 1, x >> 8), poke('chky', 3 + k % 8),
                  poke('lives', 4), poke('pstate', 2), poke('statet', 3), 'fields 70', '@']
        for z in range(NZ):
            d = ('RIGHT', 'LEFT')[z & 1]
            steps += [poke('health', 3), 'down ' + d]
            n = R.choice((8, 14, 22, 34, 50, 70))
            if R.random() < .5:
                steps += ['fields %d' % (n // 2), 'tap %s %d' % (R.choice(('SPACE', 'SPACE', 'DOWN', 'A')), R.choice((4, 10, 16)))]
            steps += ['fields %d' % n, 'up ' + d, '@']
    res, r = U.check(disk, sd, steps, 'zig%d' % st)
    kinds, nbad, ex = collections.Counter(), 0, None
    for i, d in enumerate(res):
        if d['bad']:
            nbad += 1
            kinds.update(d['bad'])
            if ex is None or sum(d['bad'].values()) > sum(ex[1].values()):
                ex = (i, d['bad'], d['cam'], d['where'][:3])
    return (st, len(res), nbad, dict(kinds), r.stderr.count('NOT reached'), max(d['most'] for d in res),
            min(d['free'] for d in res), max(d['ovf_count'] for d in res), ex)


with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one, stages):
        print('stage %2d: %d checks, %d wrong %s, hangs %d, most cells a slot %d, fewest free %d, no slot %d  worst %s' % r, flush=True)
