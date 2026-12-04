"""Glitch check for uBonPC logs: which screen writes land behind the beam.

Run ubemu with `watch $9422 $9423; watch F000 FFFF` (sstart and video RAM) and
save its output; then: py tools/ubtear.py LOG
A cell written after the beam has drawn it this field shows the old picture
for a field: a visible glitch. Writes to the PCG by blast/e_upload are not
cells and are skipped (they go to glyphs not on show)."""
import re, sys, collections
from pathlib import Path
B = Path(__file__).resolve().parent.parent / 'build'
syms = {}
for f in ('main.sym', 'map.sym'):
    syms[f] = sorted((int(m.group(2), 16), m.group(1)) for m in
                     (re.match(r'(\S+): equ 0x(\w+)', l) for l in open(B / f)) if m and '.' not in m.group(1))
def near(pc):
    lst = syms['map.sym' if pc < 0x8000 else 'main.sym']
    best = '?'
    for a, n in lst:
        if a <= pc: best = n
        else: break
    return best
ss = 0; bad = collections.Counter(); badf = set(); tot = 0
for l in open(sys.argv[1]):
    m = re.match(r'write (\w+)=(\w+) pc=(\w+)\s+.*field (\d+) line (\d+)', l)
    if not m: continue
    a, v, pc, f, ln = m.groups(); a = int(a, 16); ln = int(ln); f = int(f)
    if a == 0x9422: ss = (ss & 0xff00) | int(v, 16); continue
    if a == 0x9423: ss = (ss & 0xff) | (int(v, 16) << 8); continue
    r = near(int(pc, 16))
    if r in ('blast', 'e_upload', 'm_upload', 'm_snap') or a < 0xF000: continue
    tot += 1
    if not (32 <= ln < 282): continue
    row = (((a & 0x7ff) - ss) & 0x7ff) // 40
    if row < 25 and ln - 32 >= row * 10:
        bad[r] += 1; badf.add(f)
print('cell writes', tot, 'behind the beam', sum(bad.values()), dict(bad))
print('fields', sorted(badf))
