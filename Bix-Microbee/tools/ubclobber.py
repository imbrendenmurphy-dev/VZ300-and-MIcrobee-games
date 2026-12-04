"""Content check for uBonPC logs (`watch F000 FFFF`): a sprite cell's bank
(14 or 15, written by do_flips) overwritten afterwards in the same field by
the fill (push_run/fill_run) shows a scenery glyph where the sprite should
be. Usage: py tools/ubclobber.py LOG [map.sym]"""
import re, sys
from pathlib import Path
B = Path(__file__).resolve().parent.parent / 'build'
sym = sorted((int(m.group(2), 16), m.group(1)) for m in
             (re.match(r'(\S+): equ 0x(\w+)', l) for l in open(sys.argv[2] if len(sys.argv) > 2 else B / 'map.sym'))
             if m and '.' not in m.group(1))
def near(pc):
    best = '?'
    for a, n in sym:
        if a <= pc: best = n
        else: break
    return best
spr = {}; bad = 0; badf = set(); last = None
for l in open(sys.argv[1]):
    m = re.match(r'write (\w+)=(\w+) pc=(\w+)\s+.*field (\d+) line (\d+)', l)
    if not m: continue
    a, v, pc, f, ln = m.groups(); a = int(a, 16); v = int(v, 16); f = int(f); ln = int(ln)
    if a >= 0xF800 or int(pc, 16) >= 0x8000: continue
    show = (f, 0) if ln < 200 else (f + 1, 0)       # one blanking: end of field f .. start of f+1
    if show != last: spr = {}; last = show
    r = near(int(pc, 16))
    if v in (14, 15) and r == 'do_flips': spr[a] = 1
    elif v < 12 and r in ('push_run', 'fill_run') and a in spr:
        bad += 1; badf.add(f); del spr[a]
print('sprite banks overwritten by the fill:', bad, 'fields', sorted(badf)[:30])
