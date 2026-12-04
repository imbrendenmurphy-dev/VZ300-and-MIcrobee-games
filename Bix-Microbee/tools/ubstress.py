"""Every stage, deaths and respawns at ten places in it, random play between,
the whole screen checked (tools/ubcheck.py) all along.
    py tools/ubstress.py DISK SYMDIR [seconds to the title] [stages...]
A line per stage: checks made, checks with wrong cells (by kind), hangs."""
import sys, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ubcheck as U
import data

disk, sd = sys.argv[1], sys.argv[2]
title = sys.argv[3] if len(sys.argv) > 3 else '52'
stages = [int(a) for a in sys.argv[4:]] or list(range(20))
S = U.symbols(sd)
ST = data.stages()
import os
KEYS = 'RIGHT,SPACE,LEFT,DOWN,A'
SEED = int(os.environ.get('SEED', '0'))         # another number: other random play
NW, NC = 10, 7


def poke(v, n):
    return 'pokeb 4 $%04X %d' % (S[v], n)


def one(st):
    w = ST[st]['W']
    # (the title lasts one tune: wait for it, not for a time)
    wait = ['until $%04X 6000' % S['tp_play'], 'fields 100'] if 'tp_play' in S else ['seconds ' + title]
    steps = ['typeat A> BIX\\r'] + wait + [poke('startstg', st), 'tap SPACE 3', 'seconds 7', '@']
    for k in range(NW):
        x = 4 + (w - 12) * k // (NW - 1)
        steps += [poke('chkx', x & 255), 'pokeb 4 $%04X %d' % (S['chkx'] + 1, x >> 8), poke('chky', 3 + k % 8), poke('lives', 4),
                  poke('pstate', 2), poke('statet', 3), 'fields 70', '@']
        for c in range(NC - 1):
            steps += [poke('health', 3), 'rand 24 %d %s' % (SEED * 100000 + st * 1000 + k * 10 + c, KEYS), '@']
    res, r = U.check(disk, sd, steps, 'stress%d' % st)
    kinds = collections.Counter()
    nbad, ex = 0, None
    for i, d in enumerate(res):
        if d['bad']:
            nbad += 1
            kinds.update(d['bad'])
            if ex is None or sum(d['bad'].values()) > sum(ex[1].values()):
                ex = (i, d['bad'], d['cam'], d['where'][:4])
    hang = r.stderr.count('NOT reached')
    return st, len(res), nbad, dict(kinds), hang, max(d['nflip'] for d in res), max(d.get('nmend', 0) for d in res), max(d['ovf_count'] for d in res), max(d['miss_count'] for d in res), ex


with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one, stages):
        print('stage %2d: %d checks, %d wrong %s, hangs %d, flips<=%d, redraws %d, no slot %d, no quad %d  worst %s' % r, flush=True)
