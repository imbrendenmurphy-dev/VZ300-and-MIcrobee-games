"""Mile one, THE DROWNED QUARTER: the first slice, whose film is film.py's, cut in three (CUT), and more1.py's between."""
import film as F
from scene import NONE, nosol, fade, joint
TITLE = 'THE DROWNED QUARTER'
CUT = dict(a=(0, 360), t=(360, 760), b=(1120, 200))
SEGS = [('a', 360), ('e', 480), ('fork', 'm', 'n', 400), ('t', 760), ('h', 440), ('b', 200)]; PHASES, DEATH = 2, 172
def one(c, i):
    if c in 'emnh': import more1; return more1.one(c, i)
    if c in CUT: o, n = CUT[c]; a, *r = F.flight(o + i); a = a.astype('uint8').copy(); joint(a, i, n, c != 'a', c != 'b'); return a, *r
    if c in '12': return F.boss(i, c == '1')
    a, s, k = F.ending(min(i, 169)); a = a.copy(); fade(a, (i - 160) / 11, i); return a, s, k, NONE
