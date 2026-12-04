"""Beam search for attract-demo recordings (see demosearch.py).
py tools/demosearch_run.py STAGE... [beam=5] [frames=420]
Keeps the runs that get on, collect stars, stomp things and dig, and do not get
hurt or stand about. The best of each step goes to shots/demo/stageN.txt"""
import sys, ast
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import demosearch as S
from demosearch import L, R, U, D, J

OPT = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
BEAM, FRAMES = int(OPT.get('beam', 5)), int(OPT.get('frames', 420))
WALK = [[(R, 8)], [(R, 16)], [(R | J, 4), (R, 8)], [(R | J, 9), (R, 8)], [(R | J, 14), (R, 6)], [(R | J, 14), (R, 14)],
        [(J, 14), (R, 8)], [(0, 10)], [(L, 8)], [(L | J, 12)], [(D, 5), (D | R, 9)]]
DIG = [[(R, 10)], [(D | R, 8)], [(U | R, 8)], [(D, 6)], [(R | J, 12), (R, 6)], [(J, 14)], [(R, 18)]]


def frames(seq):
    return sum(n for _, n in seq)


def value(seq, r, dug):
    return (r['x'] + 16 * r['stars'] + 0.5 * min(r['score'], 200) + (60 if dug else 0) - 300 * (3 - r['hp']) - 3000 * (3 - r['lives'])
            - 1.0 * frames(seq))


def search(stage):
    out = S.WORK / ('stage%d.txt' % stage)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('')
    first = [(0, 16), (R, 12)]
    beams = [(0, first, False, dict(st=0))]
    best = None
    with ThreadPoolExecutor(8) as ex:
        while True:
            cand = [(s + mv, dug) for _, s, dug, r in beams for mv in (DIG if r['st'] == 1 else WALK)]
            groups = [cand[i::8] for i in range(8) if cand[i::8]]
            res = list(ex.map(lambda g: S.play([(stage, s) for s, _ in g]), groups))
            scored = []
            for g, rs in zip(groups, res):
                for (s, dug), r in zip(g, rs):
                    if r['done'] or r['lives'] < 3:
                        continue
                    d2 = dug or r['st'] == 1
                    scored.append((value(s, r, d2), s, d2, r))
            scored.sort(key=lambda t: -t[0])
            beams, seen = [], set()
            for t in scored:
                k = (t[3]['x'] // 6, t[3]['y'] // 10, t[3]['st'])
                if k not in seen:
                    seen.add(k)
                    beams.append(t)
                    if len(beams) == BEAM:
                        break
            if not beams:
                break
            v, s, d2, r = beams[0]
            with out.open('a') as f:
                f.write('%d frames, %.0f, %s\n%r\n' % (frames(s), v, r, s))
            best = beams[0]
            if frames(s) >= FRAMES:
                break
    print('stage', stage, 'frames', frames(best[1]), best[3], flush=True)


for a in sys.argv[1:]:
    if '=' not in a:
        search(int(a))
