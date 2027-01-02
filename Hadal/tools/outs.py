"""The three sound outputs' test screens: the machine, its speaker, and what hangs on its cassette socket.  552 pictures, round and round; what is heard is in
song.py (`test`), at the times in WHAT."""
from scene import *
import cine as C, song as V
WHAT = [(0, 'LOW'), (30, 'MIDDLE'), (60, 'HIGH'), (90, 'ALL THE WAY UP'), (135, 'THE GUN'), (165, 'SILENCE'), (195, 'MUSIC'), (300, 'VOICES')]
def box(a, x0, y0, x1, y1, tone, i=0): m = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1); rimmed(a, m, np.full((H, W), tone, np.float32), 0, 0); return m
def vz(a, x, y):
    """a VZ300 from above, 56 by 25 dots: the raised back with its name plate and vents, and the keys, four rows, each a little further to the right than the one over it, and the space bar"""
    a[y - 1:y + 26, x - 1:x + 57] = 2; a[y:y + 25, x:x + 56] = 1
    for r, c in ((0, 0), (0, 55), (24, 0), (24, 55)): a[y + r, x + c] = 2                      # its corners
    a[y + 1:y + 8, x + 3:x + 26] = 2; text(a, 'Z300', x + 10, y + 2, 1, 1, None)
    for r, (u, v) in enumerate(((0, 4), (0, 4), (1, 3), (1, 3), (2, 2))): a[y + 2 + r, [x + 4 + u, x + 4 + v]] = 1               # the plate
    for r in (2, 4, 6): a[y + r, x + 29:x + 53] = 0                                           # the vents
    a[y + 9, x + 1:x + 55] = 0                                                                # the step down to the keys
    for r in range(4):
        for c in range(12): u = x + 3 + 4 * c + r; a[y + 11 + 3 * r:y + 13 + 3 * r, u:u + 3] = 2
    a[y + 23, x + 14:x + 41] = 2; a[y + 24, x + 1:x + 55] = 0                                  # the space bar, and the front edge
def rings(a, cx, cy, i, on, way):
    e = np.hypot(X - cx, (Y - cy) * 1.5); k = (X - cx) * way > np.abs(Y - cy) * 1.1
    for q in range(3):
        r = 6 + (i * .7 + q * 6) % 18; a[k & (np.abs(e - r) < .9)] = 1 if r < 15 else 0
WIDE = False                                                                               # set by wide.py while it paints: only then is there recorded sound
def voices(a, k, t):
    """a meter for every part, and how many there are"""
    C.text(a, ('INTERNAL SPEAKER', 'CASSETTE OUT', 'SPEAKER + CASSETTE')[k], None, 8, 1); N = len(V.PARTS); n = min(N, 1 + t // V.BEAT)
    if not WIDE: C.text(a, 'ONE VOICE AT A TIME', None, 25, 1); C.text(a, 'THIS CARD IS TOO SLOW FOR MORE', None, 38, 0); return a.astype(np.uint8)
    for v in range(N):
        x = 32 + 26 * v; a[17:42, x - 1:x + 13] = 2; a[39, x:x + 12] = 0; h = int(round(20 * V.level(v, t)))
        if h: a[39 - h:39, x:x + 12] = 0; a[39 - h:41 - h, x:x + 12] = 1
        if v == n - 1 and t < N * V.BEAT and t % V.BEAT < 12: a[39:41, x:x + 12] = 1
    C.text(a, 'ALL TOGETHER' if t >= N * V.BEAT - 12 else V.PARTS[n - 1], None, 45, 1); return a.astype(np.uint8)
def out(k, i):
    """k: 0 the speaker, 1 the cassette socket, 2 both"""
    a = dark(); a[:] = ramp(np.clip(.05 + .1 * np.clip(np.sin((X + Y * .8) / 9 + i * 2 * np.pi / 276) - .5, 0, 1) - Y / 900, 0, 1), X, Y); s = [q for q in range(len(WHAT)) if i >= WHAT[q][0]][-1]; w = WHAT[s][1]; loud = s != 5 and (s != 4 or (i - 135) % 10 < 7)
    if s == 7: return voices(a, k, i - 300)
    C.text(a, ('INTERNAL SPEAKER', 'CASSETTE OUT', 'SPEAKER + CASSETTE')[k], None, 2, 1); x0 = 36 if k == 0 else 12 if k == 2 else 6; vz(a, x0, 18)
    if k != 1: loud and rings(a, x0 + (54 if k == 0 else 1), 29, i, 1, 1 if k == 0 else -1)
    if k == 0 and loud: rings(a, x0 + 1, 29, i, 1, -1)
    if k:
        t_ = np.linspace(0, 1, 160); P_ = np.array([(x0 + 48, 16), (x0 + 48, 8), (x0 + 65, 10), (x0 + 70, 23), (x0 + 73, 34), (91, 32)], float); L_ = [1, 5, 10, 10, 5, 1]      # the lead: out of the back of the machine, at the right, and round to the speaker
        xs, ys = (sum(c * (1 - t_) ** (5 - j) * t_ ** j * P_[j, q] for j, c in enumerate(L_)) for q in (0, 1)); w_ = list(dict.fromkeys((int(round(x)), int(round(y))) for x, y in zip(xs, ys)))
        for x, y in w_: a[y - 1:y + 2, x - 1:x + 2] = 2
        for n_, (x, y) in enumerate(w_): a[y, x] = 1 if loud and (n_ - i) % 9 < 3 else 0
        a[15:18, x0 + 47:x0 + 50] = 0                                                      # its plug
        box(a, 92, 21, 110, 40, .5); m = np.hypot(X - 101, (Y - 32) * 1.5); a[m < 8] = 2; a[(m < 7) & (m > 5.4)] = 0; a[m < (3.4 if loud and i % 4 < 2 else 2.4)] = 1; m = np.hypot(X - 101, (Y - 24) * 1.5); a[m < 3] = 2; a[m < 1.6] = 1; loud and rings(a, 109, 31, i, 1, 1)
    C.text(a, w, None, 48, 0 if s != 5 else 1)
    return a.astype(np.uint8)
