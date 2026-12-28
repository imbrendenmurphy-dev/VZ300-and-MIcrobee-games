"""py tools/look.py [NAME ...] -> build/look_NAME.png: every place at both tides (or whatever changes there), and whether its proof holds.  LOOK=cells: what is solid, too"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import areas as AA, land as L
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for a in AA.AREAS:
    if len(sys.argv) > 1 and not any(a.key.startswith(q) for q in sys.argv[1:]): continue
    im = []
    for st in (0, 1):
        p = a.painting(st); I = p.I.copy(); bad = ''
        for w, x, y, c in a.whos(st, 0):
            f = {16: 'CRAB0', 17: 'GULL0', 14: 'BRAM', 15: 'POST'}.get(w) or (w < 8 and a.people[w - 1][0]) or (w < 16 and w >= 8 and 'CHEST') or None
            if f: q = L.FIG[f]; t = I[y - q.shape[0]:y, x - q.shape[1] // 2:x - q.shape[1] // 2 + q.shape[1]]; m = q != 255; m = m[:t.shape[0], :t.shape[1]]; t[m] = q[:t.shape[0], :t.shape[1]][m]
        try: AA.check(a, st, p)
        except AssertionError as e: print(a.key, st, 'NOT RIGHT:', e)
        im.append(L.sheet(I))
        c = p.cells().astype(int); pal = np.array([[60, 60, 60], [200, 200, 200], [40, 60, 200], [40, 160, 200]] + [[0, 0, 0]] * 12 + [[255, 140, 0]] * 40, np.uint8); im.append(np.repeat(np.repeat(pal[c], 12, 0), 8, 1)) if 'cells' in os.environ.get('LOOK', '') else None
    Image.fromarray(np.concatenate(im, 1)).save('build/look_%s.png' % a.key)
