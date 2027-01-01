"""The films with streamed music (src/reel.asm, tools/theme.py): a strike computer's screen.  128 x 64 dots, 25 pictures a second.
'open' the opening, 'story' how it began, 'won' after every flight.   py tools/scan.py NAME K N  paints the K-th of N shares; py tools/scan.py sheet NAME OUT.png"""
import numpy as np, sys, os
from PIL import Image, ImageDraw
from theme import SONGS, ST
G, Y, B, R = 0, 1, 2, 3; W, H = 128, 64; BAR = 48; rad = np.pi / 180
RGBS = np.array([[[46, 210, 0], [193, 229, 0], [60, 56, 180], [154, 50, 54]], [[191, 200, 173], [65, 175, 113], [200, 78, 240], [212, 127, 0]]], np.uint8)
BAY = np.tile((np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16, (16, 32)); yy, xx = np.mgrid[0:H, 0:W]
F = dict(zip("0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!", """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
CUES = {}; ease = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3; clamp = lambda u: float(np.clip(u, 0, 1))
class Pic:
    def __init__(s, a=None): s.im = Image.new('L', (W, H), B) if a is None else Image.fromarray(a.astype(np.uint8)); s.d = ImageDraw.Draw(s.im); s.css = 0
    def line(s, p, c=G, w=1): s.d.line([(float(x), float(y)) for x, y in p], fill=c, width=w)
    def arr(s): return np.array(s.im)
    def set(s, a): s.im = Image.fromarray(np.asarray(a).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def text(s, t, x, y, c=Y, n=None, bg=None):
        """n: so many letters typed so far"""
        t = t if n is None else t[:max(0, int(n))]
        if bg is not None and t: s.d.rectangle([x - 1, y - 1, x + 4 * len(t) - 1, y + 5], fill=bg)
        for i, ch in enumerate(t):
            for r, q in enumerate(F[ch]):
                for k in range(3):
                    if int(q) >> (2 - k) & 1 and 0 <= x + 4 * i + k < W and 0 <= y + r < H: s.im.putpixel((int(x + 4 * i + k), int(y + r)), c)
    def brackets(s, x0, y0, x1, y1, c=Y, n=4):
        for x, a in ((x0, 1), (x1, -1)):
            for y, b in ((y0, 1), (y1, -1)): s.line([(x + a * n, y), (x, y), (x, y + b * (n * 2 // 3))], c)
def frame(p, f=0, title=None):
    """the edge of the screen: corners, and a scale that runs"""
    p.brackets(1, 1, 126, 62, G, 7)
    for k in range(8): y = (k * 8 + f // 2) % 64; 8 < y < 55 and p.line([(1, y), (3 if k % 2 else 2, y)], G)
    if title: p.text(title, 12, 1, Y)
# ---------------------------------------------------------------- solids: faces with a colour; far ones first, so near ones hide them
def rot(yaw, pitch=0, roll=0):
    a, b, c = yaw * rad, pitch * rad, roll * rad; return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]).T @ np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]]) @ np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]])
def box(x0, x1, y0, y1, z0, z1, c=Y, taper=0.):
    t = taper; P = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + t, y0 + t, z1), (x1 - t, y0 + t, z1), (x1 - t, y1 - t, z1), (x0 + t, y1 - t, z1)], float); return [(P[list(i)], c, 0) for i in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
def loft(S, c):
    """S: (x, half width, bottom, top) -> an eight-sided body"""
    ring = [np.array([(x, a * w, lo + b * (hi - lo)) for a, b in ((-.55, 0), (.55, 0), (1, .3), (1, .65), (.5, 1), (-.5, 1), (-1, .65), (-1, .3))]) for x, w, lo, hi in S]; o = [(ring[0][::-1], c(S[0][0], 9), 0), (ring[-1], c(S[-1][0], 9), 0)]
    for k in range(len(S) - 1):
        for i in range(8): j = (i + 1) % 8; o.append((np.array([ring[k][i], ring[k][j], ring[k + 1][j], ring[k + 1][i]]), c((S[k][0] + S[k + 1][0]) / 2, i), 0))
    return o
def flat(pts, c): return [(np.array(pts, float), c, 1)]
def hx1():
    m = loft([(-17, .5, 1.1, 2.3), (-6, 1.3, .2, 3.1), (-3, 2.5, -2.3, 4.1), (2.5, 2.7, -2.8, 4.1), (6.5, 2.3, -2.6, 3.), (10.5, 1.5, -2., .9), (13.5, .5, -1.2, -.1)], lambda x, i: R if i == 4 and x < 3 or x < -6 else Y if x > 3 and x < 9 and i in (3, 4, 5) else B)
    m += box(-4.5, 3, 1., 3., 3.2, 5.4, R, .3) + box(-4.5, 3, -3., -1., 3.2, 5.4, R, .3) + flat([(-13, 0, 2), (-17, 0, 7.4), (-20, 0, 7.4), (-17.5, 0, 1.6)], R) + flat([(-13, -4.5, 2), (-13, 4.5, 2), (-15.5, 4.5, 2), (-15.5, -4.5, 2)], 4)
    for e in (-1, 1): m += flat([(-2, e * 2.4, .2), (2.2, e * 2.4, .2), (1, e * 8, -.6), (-2, e * 8, -.6)], 4) + box(-3, 4.5, e * 6.4 - .8, e * 6.4 + .8, -2.5, -.9, 4, .2)
    return m + box(8.5, 13, -.3, .3, -3.2, -2.6, 4)
def tank(): return box(-7, 7, -4.6, -2.6, 0, 2.4, Y, .5) + box(-7, 7, 2.6, 4.6, 0, 2.4, Y, .5) + box(-6.5, 6.5, -2.6, 2.6, .8, 3, Y, .3) + box(-3.5, 2.6, -2.5, 2.5, 3, 5.4, R, .8) + box(2, 10.5, -.4, .4, 3.8, 4.6, Y)
def gunship(): return loft([(-12, .6, 0, 1.4), (-5, 2, -1.4, 1.8), (4, 2.3, -1.6, 2), (9, 1.6, -1, 1.4), (11, .4, -.2, .8)], lambda x, i: Y) + flat([(-1, 1.5, .3), (3, 1.5, .3), (-3, 13, .9), (-6, 13, .9)], Y) + flat([(-1, -1.5, .3), (3, -1.5, .3), (-3, -13, .9), (-6, -13, .9)], Y) + flat([(-8, .4, 1), (-12, 3.6, 5), (-14, 3.6, 5), (-12, .4, 1)], R) + flat([(-8, -.4, 1), (-12, -3.6, 5), (-14, -3.6, 5), (-12, -.4, 1)], R) + box(5, 7.5, -.8, .8, -3, -1.4, R)
def boat(): return loft([(-12, 3.2, 0, 2.6), (4, 3.4, 0, 2.8), (10, 1.8, .6, 3.4), (14, .2, 2, 3.8)], lambda x, i: Y) + box(-7, 1, -2, 2, 2.8, 6, Y, .5) + box(-5, -3, -.5, .5, 6, 10, R) + box(4, 7, -1.2, 1.2, 3, 4.6, R, .3) + box(7, 11, -.3, .3, 3.6, 4.2, Y)
def fort():
    m = box(-9, 9, -5.5, 5.5, 2.5, 6, Y, 1) + box(-5, 5, -3.5, 3.5, 6, 9, R, 1) + box(-1.5, 1.5, -1.5, 1.5, 9, 12, Y, .5) + box(3, 13, -1.8, -.9, 7, 7.9, Y) + box(3, 13, .9, 1.8, 7, 7.9, Y)
    for x in (-9, 2):
        for y in (-8, 4.5): m += box(x, x + 7, y, y + 3.5, 0, 3, Y, .6)
    return m
SOL = {k: f() for k, f in dict(hx=hx1, tank=tank, gunship=gunship, boat=boat, fort=fort).items()}; SUN = np.array([-.45, -.5, .74])
RAMP = {Y: (G, Y, Y), R: (R, R, R), G: (B, B, G), B: (B, B), 4: (B, B)}
def see(q, cx, cy, f): return np.c_[cx + q[:, 0] * f / q[:, 1], cy - q[:, 2] * f / q[:, 1] / 1.5]
def solid(p, key, yaw, pitch=0, roll=0, at=(0, 60, 0), elev=16, cx=64, cy=32, f=170, cut=None, blades=None, wire=G, hot=None, edge=Y):
    """elev: seen from so many degrees above (below: negative).  yaw 0: the nose to the right, 90: away.  cut: the part with x above it is solid, the rest lines (None: all solid, 99: all lines)"""
    M = rot(yaw, pitch, roll); e = elev * rad; E = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]).T; MM = (E.T @ M).T; L = []
    for v, c, two in SOL[key]:
        q = v @ MM + np.array(at, float); n = np.cross(q[1] - q[0], q[2] - q[1]); n = n / (np.linalg.norm(n) + 1e-9); mid = q.mean(0)
        if q[:, 1].min() < 3: continue
        if n @ mid > 0: n = -n
        L.append((mid[1], see(q, cx, cy, f), c, n, v[:, 0].mean()))
    hub = np.array([0, 0, 6.6]); own = key == 'hx'; base = p; body = np.zeros((H, W), bool)
    if own: p = Pic(np.full((H, W), 9))
    for _, s, c, n, x in sorted(L, key=lambda a: -a[0]):
        pts = [tuple(a) for a in s]
        if cut is not None and x <= cut:
            p.d.polygon(pts, fill=B, outline=wire if c != R else (R if wire == G else wire))
            if own: m = Image.new('1', (W, H)); ImageDraw.Draw(m).polygon(pts, fill=1); body &= ~np.array(m)
        else:
            lit = clamp(.5 + .55 * float(n @ (np.array([-.45, -.62, .64])))); cs = RAMP[c] if hot is None else hot[c]; m = Image.new('1', (W, H)); ImageDraw.Draw(m).polygon(pts, fill=1); v = lit * (len(cs) - 1); i = np.minimum(int(v), len(cs) - 2); a = p.arr(); k = np.array(m); a[k] = np.where(v - i > BAY, cs[i + 1], cs[i])[k]; p.set(a)
            if own: body = (body & ~k) | (k if c in (B, 4) else False)
            if c == 4: p.line(pts + pts[:1], G); continue
            if c == B or own and s[:, 1].max() - s[:, 1].min() < 6: continue
            if abs(s[:, 0].max() - s[:, 0].min()) > 5: p.line(pts + pts[:1], B if hot is None else hot['edge'])
    if own: a = p.arr(); a[rim(body) & (a == 9)] = edge; b = base.arr(); k = a != 9; b[k] = a[k]; base.set(b); p = base
    if blades is not None:
        h = hub @ MM + np.array(at, float); p.line(see(np.array([h, np.array([0, 0, 5.]) @ MM + np.array(at, float)]), cx, cy, f), Y)
        for j in range(4):
            a = blades * 1.05 + j * np.pi / 2; t = np.array([np.cos(a) * 17, np.sin(a) * 17, 6.6]) @ MM + np.array(at, float)
            if t[1] > 3 and h[1] > 3: p.line(see(np.array([h, t]), cx, cy, f), Y if j % 2 else G)
    return lambda v: see((np.array([v], float) @ MM + np.array(at, float)), cx, cy, f)[0]
def hills(i, j): return 1.1 * np.sin(i * .9 + 1) * np.cos(j * .55) + .9 * np.sin(i * .37 + j * .8) + (1.9 * np.clip((abs(i) - 1.6) / 3, 0, 1)) * (1.3 + np.sin(j * 1.7 + i))
def land(p, z, x=0., eye=3.2, cy=26, roll=0., c=G, fill=B, n=13, near=2.1, fn=hills, cols=9):
    """wires over hills, the far ones hidden by the near ones"""
    j0 = int(np.floor(z)); f = 95; cr, sr = np.cos(roll), np.sin(roll); V = {}
    for j in range(j0 + 1, j0 + n + 2):
        for i in range(-cols, cols + 1): d = (j - z) * 1.6 + near - 1.6; d = max(d, .5); u, w = (i * 1.7 - x) * f / d, (eye - fn(i, j)) * f / d / 1.5; V[i, j] = (64 + cr * u + sr * w, cy - sr * u / 1.5 + cr * w)
    for j in range(j0 + n, j0, -1):
        for i in range(-cols, cols): p.d.polygon([V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]], fill=fill, outline=c)
def blast(p, x, y, r, f, seed=1, cols=(R, Y)):
    g = np.random.default_rng(seed); s = (.25 + f) * r; d = np.full((H, W), 9.); a = p.arr()
    for _ in range(14): q, z = g.random() * 6.28, .3 + .35 * g.random(); k = g.random() ** .5 * .8; d = np.minimum(d, np.hypot((xx - x) - np.cos(q) * k * s, (yy - y) * 1.5 - np.sin(q) * k * s + f * 8) / (z * s + .01))
    k = d + f * .7; a[d < 1] = B; a[(d < 1) & (k < .95)] = cols[0]; a[(d < 1) & (k < .62)] = cols[1]; p.set(a)
# ---------------------------------------------------------------- the letters: one even tube bent round wide corners, as the future looked in 1984.  10 wide, 12 high; (points, how round)
TUBE = dict(R=[([(0, 12), (0, 0), (10, 0), (10, 6.6), (2.6, 6.6)], 3), ([(5.4, 6.6), (10, 12)], 0)], E=[([(10, 0), (0, 0), (0, 12), (10, 12)], 3.6), ([(0, 6), (8.6, 6)], 0)], D=[([(0, 0), (0, 12)], 0), ([(0, 0), (10, 0), (10, 12), (0, 12)], 4.9)],
            B=[([(0, 0), (0, 12)], 0), ([(0, 0), (9, 0), (9, 5.8), (2.6, 5.8)], 2.9), ([(5, 5.8), (10, 5.8), (10, 12), (0, 12)], 3)], A=[([(0, 12), (0, 0), (10, 0), (10, 12)], 5), ([(3.4, 7.8), (10, 7.8)], 0)], C=[([(10, 0), (0, 0), (0, 12), (10, 12)], 3.6)],
            K=[([(0, 0), (0, 12)], 0), ([(10, 0), (4.2, 6), (10, 12)], 1), ([(0, 6), (4.2, 6)], 0)], H=[([(0, 0), (0, 12)], 0), ([(10, 0), (10, 12)], 0), ([(0, 6), (10, 6)], 0)], X=[([(0, 0), (10, 12)], 0), ([(10, 0), (0, 12)], 0)], J=[([(10, 0), (10, 12), (0, 12), (0, 8)], 4)],
            O=[([(5, 0), (10, 0), (10, 12), (0, 12), (0, 0), (5, 0)], 4)], N=[([(0, 12), (0, 0), (10, 0), (10, 12)], 5)])
TUBE['-'] = [([(1.5, 6), (8.5, 6)], 0)]; TUBE['1'] = [([(3, 2.4), (6.2, 0), (6.2, 12)], 0), ([(3, 12), (9.4, 12)], 0)]
def bend(q, r):
    """points along the line, its corners rounded"""
    q = [np.array(v, float) for v in q]; o = [q[0]]
    for a, b, c in zip(q, q[1:], q[2:]):
        u, v = (a - b), (c - b); k = min(r, np.linalg.norm(u) * .5 if r < 5 else r, np.linalg.norm(v) * .5 if r < 5 else r); e, g = b + u / np.linalg.norm(u) * k, b + v / np.linalg.norm(v) * k; o += [(1 - t) ** 2 * e + 2 * t * (1 - t) * b + t * t * g for t in np.linspace(0, 1, 9)]
    o.append(q[-1]); return [a + (b - a) * t for a, b in zip(o, o[1:]) for t in np.linspace(0, 1, 2 + int(np.linalg.norm(b - a) * 5))]
def plate(ch, x, y, sx, sy, lean=.16, turn=1., th=3.4):
    """how much of each dot the letter covers.  sx, sy: dots and rows to a unit; x, y its corner; turn: 1 from the front, 0 from the side; th: how thick, dots, for sx = 1.1"""
    K = 5; im = Image.new('L', (W * K, H * K)); d = ImageDraw.Draw(im); w = th * sx / 1.1 / 2; h = w / 1.5
    for q, r in TUBE[ch]:
        for a, b in bend(q, r): u, v = (x + w + 5 * sx + ((a - 5) * sx + (6 - b) * sy * 1.5 * lean) * turn) * K, (y + h + b * sy) * K; d.ellipse([u - w * K * max(turn, .35), v - h * K, u + w * K * max(turn, .35), v + h * K], fill=255)
    return np.array(im).reshape(H, K, W, K).mean((1, 3)) / 255
def rim(m): q = np.pad(m, 1); return (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~m
CUTS = (14, 17)
def speed(a, m, y0, c=R, run=None):
    """flat colour, cut by lines that come closer together, and light that runs along the cuts"""
    a[rim(m)] = B; a[m] = c
    for k, r in enumerate(CUTS):
        a[y0 + r][m[y0 + r]] = B; line = a[y0 + r]; line[m[y0 + r]] = B
        if run is not None: q = (np.arange(W) > run - 34 - 9 * k) & (np.arange(W) < run - 9 * k); line[q] = Y
def plain(a, m, c): a[rim(m)] = B; a[m] = c
NAME = [(ch, 3.5 + 17.5 * i) for i, ch in enumerate('REDBACK')]; SUB = [('H', 35), ('X', 50), ('-', 64), ('1', 77)]
def tube(p, u):
    """the screen comes on (u 0 to 1) or goes off"""
    a = p.arr(); h = max(.6, 32 * clamp((u - .35) / .65)); w = 64 * clamp(u / .35); k = (np.abs(yy + .5 - 32) > h) | (np.abs(xx + .5 - 64) > w); a[k] = B; a[(np.abs(yy + .5 - 32) <= h) & (np.abs(yy + .5 - 32) > h - 1) & ~k] = Y; p.set(a)
# ---------------------------------------------------------------- the opening, 25 bars
def globe(p, cx, cy, r, t, mark_=None):
    for lat in range(-60, 61, 30):
        q = [(np.cos(lat * rad) * np.sin(a * rad), np.sin(lat * rad), np.cos(lat * rad) * np.cos(a * rad)) for a in range(-90, 91, 12)]; p.line([(cx + x * r, cy - (y * .95 - z * .3) * r / 1.5) for x, y, z in q], G)
    for lon in range(0, 360, 30):
        a = (lon + t) % 360
        if a < 90 or a > 270: q = [(np.cos(b * rad) * np.sin(a * rad), np.sin(b * rad), np.cos(b * rad) * np.cos(a * rad)) for b in range(-80, 81, 16)]; p.line([(cx + x * r, cy - (y * .95 - z * .3) * r / 1.5) for x, y, z in q], G)
    p.d.ellipse([cx - r, cy - r / 1.5, cx + r, cy + r / 1.5], outline=Y)
def boot(f):
    p = Pic(); frame(p, f); rows = [('STRIKE COMPUTER', 14), ('CORE     OK', 30), ('RADAR    OK', 42), ('GUNS     OK', 54), ('ROTOR    OK', 66), ('CONTRACT OPEN', 78)]
    for k, (t, a) in enumerate(rows): n = (f - a) * 1.5; p.text(t, 8, 7 + 8 * k, Y if k == 0 else R if k == 5 and f // 4 % 2 else G, n); 0 < n < len(t) and p.d.rectangle([8 + 4 * int(n), 7 + 8 * k, 10 + 4 * int(n), 11 + 8 * k], fill=Y)
    if f > 22: r = 22 * ease((f - 22) / 14); globe(p, 98, 29, r, f * 4)
    if f > 60: x, y = 90, 24; k = max(4, 30 - (f - 60) * 2); p.brackets(x - k, y - k // 2, x + k, y + k // 2, R, 3)
    for j in range(24): j < (f - 20) / 3 and p.d.rectangle([8 + 5 * j, 57, 10 + 5 * j, 59], fill=Y if j < 18 else R)
    if f < 14: tube(p, f / 13)
    return p
BLIPS = [(30, 17, 1), (150, 21, 2), (210, 12, 3), (300, 23, 4), (330, 14, 5)]          # a turn is a bar, 30 degrees a step
def radar(f):
    p = Pic(); cx, cy, r = 38, 31, 34; a = p.arr(); d = np.hypot(xx + .5 - cx, (yy + .5 - cy) * 1.5); th = np.degrees(np.arctan2(xx + .5 - cx, -(yy + .5 - cy) * 1.5)) % 360; s = f * 7.5; lag = (s - th) % 360; coast = 20 + 7 * np.sin(th * rad * 3 + 1) + 4 * np.sin(th * rad * 7)
    inn = d < r; a[inn & (lag < 75) & (1 - lag / 75 > BAY * 1.1)] = G; a[inn & (abs(d - coast) < 1.1)] = G; a[inn & (lag < 110) & (abs(d - coast) < 1.1)] = Y; p.set(a)
    for k in (r, 23, 11): p.d.ellipse([cx - k, cy - k / 1.5, cx + k, cy + k / 1.5], outline=Y if k == r else G)
    p.line([(cx, cy), (cx + r * np.sin(s * rad), cy - r * np.cos(s * rad) / 1.5)], Y); p.line([(cx - r, cy), (cx - r + 4, cy)], Y); p.line([(cx + r - 4, cy), (cx + r, cy)], Y)
    for k, (b, q, n) in enumerate(BLIPS):
        if s > b: g = (s - b) % 360; x, y = cx + q * np.sin(b * rad), cy - q * np.cos(b * rad) / 1.5; p.d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=R, outline=R); g < 60 and p.d.rectangle([x - 2 - g // 12, y - 2 - g // 16, x + 2 + g // 12, y + 2 + g // 16], outline=Y)
    p.text('AIR SEARCH', 80, 4, Y); p.line([(79, 11), (124, 11)], G); m = sum(s > b for b, _, _ in BLIPS)
    for k in range(m): b, q, n = BLIPS[k]; p.text('T%d %03d %02d' % (n, b, q), 80, 14 + 7 * k, R if k == m - 1 and f // 3 % 2 else G)
    p.text('CONTACTS %d' % m, 80, 51, Y); [p.line([(80 + j, 61), (80 + j, 61 - abs(3 * np.sin(j * .7 + f * .6) * np.sin(j * .13 + f * .1)))], Y if j % 2 else G) for j in range(44)]
    if f > 84: k = (f - 84) * 4; p.brackets(64 - k, 32 - k // 2, 64 + k, 32 + k // 2, Y, 8)
    return p
def hud(p, f, hdg, alt, spd):
    for x, v, s in ((8, spd, 1), (119, alt, -1)):
        p.line([(x, 15), (x, 49)], G)
        for k in range(-3, 4): y = 32 + k * 6 + int(v) % 6; 15 < y < 49 and p.line([(x, y), (x + s * (4 if (k + int(v) // 6) % 2 else 2), y)], G)
        p.d.rectangle([x - 7, 29, x + 7, 35], fill=B, outline=Y); p.text('%03d' % (v % 1000), x - 5, 30, Y)
    p.d.rectangle([40, 0, 88, 7], fill=B); [0 <= (x := 64 + (k * 8 - hdg * 2 % 8)) and abs(x - 64) < 23 and p.line([(x, 1), (x, 2)], Y) for k in range(-4, 5)]; p.text('%03d' % (hdg % 360), 58, 3, Y)
def chase(f):
    """low over the hills, and something ahead"""
    p = Pic(); ro = .22 * np.sin(f / 21.); land(p, f * .16, 1.2 * np.sin(f / 26.), 3.3, 22 + 2 * np.sin(f / 17.), ro); hud(p, f, 47 + 20 * np.sin(f / 30.), 120 + 40 * np.sin(f / 17.), 260 + f % 7)
    if f < 88: p.line([(56, 32), (61, 32)], Y); p.line([(67, 32), (72, 32)], Y); p.line([(64, 28), (64, 30)], Y); f < 60 and p.text('TERRAIN SCAN', 40, 56, Y, f * .7, B)
    if f >= 72:
        g = f - 72; u = ease(g / 30.); tx, ty = 64 + (1 - u) * 90 * 1 + 20 * np.sin(g / 15.) * (g < 200), 20 + 5 * np.sin(g / 11.); hit = 96
        if g < hit:
            solid(p, 'gunship', 70 + 25 * np.sin(g / 12.), 0, 22 * np.sin(g / 14.), (0, 74 - g * .1, 0), 8, tx, ty, 125, cut=None if g > 46 else 99, wire=Y); k = max(0, 46 - g); lock = g > 46; p.brackets(tx - 17 - k, ty - 9 - k // 2, tx + 17 + k, ty + 9 + k // 2, R if lock else Y, 5)
            if lock: p.text('LOCKED', 52, 50, R if f // 3 % 2 else Y, bg=B)
            p.text('RNG %02d' % max(0, 48 - g // 2), 100, 56, Y, bg=B)
            if g > 76:
                u = (g - 76) / 20.; [p.line([(x + (tx - x) * u, 63 + (ty - 63) * u), (x + (tx - x) * max(0, u - .25), 63 + (ty - 63) * max(0, u - .25))], R, 2) for x in (20, 108)]
        else: g < hit + 22 and blast(p, tx, ty, 34, (g - hit) / 22., 3)
        if g >= hit + 2: p.text('KILL', 56, 50, R, bg=B)
    return p
PARTS = [('ROTOR', (0, 0, 6.6), 4, 8, 48), ('TURBINES', (-2, -2, 5), 92, 8, 60), ('CANNON', (12, 0, -3), 4, 46, 96), ('ROCKETS', (2, -6.4, -1.8), 88, 50, 108), ('STEALTH HULL', (-10, 0, 2), 4, 55, 144)]
def machine(f):
    """the HX-1: wires, then the scanner makes it whole"""
    p = Pic()
    for r in (44, 30): p.d.ellipse([64 - r, 50 - r * .28, 64 + r, 50 + r * .28], outline=G)
    for k in range(24): a = (k * 15 + f * 1.9) * rad; r = 50 if k % 6 == 0 else 47; p.line([(64 + 44 * np.cos(a), 50 + 12.3 * np.sin(a)), (64 + r * np.cos(a), 50 + .28 * r * np.sin(a))], Y if k % 6 == 0 else G)
    cut = 99 if f < 60 else 22 - (f - 60) * .55; q = solid(p, 'hx', f * 1.9 + 200, 0, 0, (0, 54 - 6 * ease(f / 40.), 0), 20, 64, 31, 150, cut=cut, blades=f)
    if 58 < f < 136: c = [q((cut, y, z)) for y, z in ((-9, -4), (-9, 8), (9, 8), (9, -4), (-9, -4))]; p.line(c, Y)
    for t, v, x, y, s in PARTS:
        if f > s: e = q(v); n = (f - s) * .8; w = 4 * len(t); left = x < 50; p.line([e, (x + w + 1 if left else x - 2, y + 2)], R if f - s < 10 else Y); p.text(t, x, y, Y, n, B)
    p.text('HX-1', 56, 1, R if f // 6 % 2 else Y); p.brackets(1, 1, 126, 62, G, 7)
    return p
HOT = {Y: (R, R, G), R: (G, G, G), G: (R, R, G), 'edge': B}
def heat(f):
    """by night, by heat: the other four colours (0 white, 1 blue-green, 2 violet, 3 orange)"""
    p = Pic(); p.css = 1; z = f * .25; land(p, z, .4 * np.sin(f / 15.), 4.6, 12, 0, Y, B, 9, 2.6, lambda i, j: .25 * np.sin(i * 1.3 + j), 8); ts = [(-5, 0, 24), (7, 24, 24), (0, 50, 34)]          # they go up on the beat (h1, h2 in theme.py)
    for k, (x, a, n) in enumerate(ts):
        g = f - a; d = 62 - g * .5
        if 0 <= g and d > 30:
            X = 64 + x * 190 / d; Yy = 12 + 4.6 * 95 / (d * .2) / 1.5
            if g < n: solid(p, 'tank', 215 + 20 * k, 0, 0, (x, d, 0), 24, 64, Yy, 190, hot=HOT); r = max(0, 14 - g); p.brackets(X - 22 - r, Yy - 17 - r, X + 22 + r, Yy + 7 + r, G, 4)
            elif g < n + 20: blast(p, X, Yy - 5, 34, (g - n) / 20., k + 4, (R, G))
    p.line([(64, 20), (64, 28)], G); p.line([(64, 36), (64, 44)], G); p.line([(50, 32), (60, 32)], G); p.line([(68, 32), (78, 32)], G); p.text('INFRA RED', 4, 3, G, bg=B); p.text('RNG %04d' % (2400 - f * 17), 92, 3, G, bg=B); f // 5 % 2 and p.text('GUN CAMERA', 4, 57, G, bg=B); return p
FOES = [('tank', 'BATTLE TANK', 'ARMOUR', .5, .6), ('boat', 'GUNBOAT', 'RANGE', .7, .4), ('gunship', 'DRONE', 'SPEED', .95, .5), ('fort', 'IRON GENERAL', 'CLASS', 1., 1.)]
def foe(f):
    k = f // 24; g = f % 24; n, t, w, a, b = FOES[k % 4]; p = Pic(); frame(p, f); big = n == 'fort'
    for x in range(8, 76, 11): p.line([(x, 10), (x, 52)], G)
    for y in range(10, 53, 7): p.line([(8, y), (74, y)], G)
    q = p.arr(); q[(xx % 3 > 0) & (yy % 2 > 0) & (xx < 76) & (yy > 9) & (yy < 53)] = B; p.set(q); solid(p, n, 205 + f * 3.2, 0, 0, (0, 60 if big else 52, -5 if big else -2), 20, 41, 31, 110, cut=99 if g < 6 else 16 - (g - 6) * 2.6)
    g < 20 and p.line([(8, 10 + g * 2.2), (74, 10 + g * 2.2)], Y); p.text(t, 80 - (4 if len(t) > 11 else 0), 10, Y, g * 1.6, B)
    for j, v in enumerate((a, b, .5 + .4 * np.sin(k * 2.))): x = 80 + 44 * v * ease((g - 3 * j) / 10.); p.d.rectangle([80, 19 + 7 * j, 124, 22 + 7 * j], outline=G); p.d.rectangle([80, 19 + 7 * j, x, 22 + 7 * j], fill=R if v > .8 else Y)
    p.text('CREW 0', 80, 41, G, (g - 6) * 1.5); g > 11 and (g // 2 % 2 or g > 17) and p.text('HOSTILE', 84, 49, R); g > 11 and p.d.rectangle([80, 47, 114, 55], outline=R); return p
def dusk(p, hz, sx, r, t):
    v = yy / hz; a = np.where(np.clip((v - .25) * 1.1, 0, 1) > BAY * .9 + .08, Y, B); d = np.hypot(xx + .5 - sx, (yy + .5 - hz + 5) * 1.5); m = (d < r) & (yy < hz); a[m] = R; a[m & ((hz - yy) % 4 == 1) & (yy > hz - 13)] = Y; a[yy >= hz] = B; p.set(a)
def flyby(f):
    """out of the sun, straight at us, and over"""
    p = Pic(); dusk(p, 34, 64, 26, f); land(p, f * .22, 0, 2.6, 34, 0, G, B, 11, 2.1, lambda i, j: .5 * hills(i, j) - .2, 9); u = f / 95.; d = 260 * (1 - ease(u * .93)) + 17; w = np.sin(f / 11.); solid(p, 'hx', 270 + 32 * w * (1 - u * .5), -7, 16 * w, (9 * np.sin(f / 15.) * (1 - u), d, 3 + max(0, u - .8) * 42), 4, 64, 30, 130, blades=f)
    return p
def logo(f):
    """f from bar 18 on: letters fall into place, the scanner fills them, the type number locks on"""
    p = Pic(); z = f * .11
    for k in range(-14, 15): p.line([(64 + k * 7, 50), (64 + k * 26, 64)], G)
    for k in range(9): d = (k + 1 - z % 1) * .5 + .12; y = 50 + 3. / d; 51 < y < 64 and p.line([(0, y), (127, y)], G)
    p.line([(0, 50), (127, 50)], Y); a = p.arr()
    wire = np.zeros((H, W), bool); full = wire.copy(); beam = -10 + (f - 46) * 4.2; y0, h = 5, 24
    for k, (ch, X) in enumerate(NAME):
        g = f - 4 * k + 5                                   # one lands on every drum
        if g < 0: continue
        u = ease(g / 9.); s = 1 + 2.6 * (1 - u); m = plate(ch, X - (s - 1) * 6.8 + (1 - u) * (64 - X) * .0, y0 - (s - 1) * 12 + 0, 1.06 * s, 1.68 * s, .14, max(.08, abs(np.cos((1 - u) * 4.5))), 4.3) > .5; (full if g >= 9 else wire)[m] = True
    hole = full | wire; a[rim(hole) | rim(np.roll(hole, 1, 0))] = B; e = (hole & ~(np.pad(hole, 1)[:-2, 1:-1] & np.pad(hole, 1)[2:, 1:-1] & np.pad(hole, 1)[1:-1, :-2] & np.pad(hole, 1)[1:-1, 2:])); a[hole] = B; a[e] = G; m = full & (xx + yy * .5 < beam)
    gl = (f - 90) * 6 if 90 <= f < 124 else (f - 240) * 6 if 240 <= f < 274 else None
    if m.any(): speed(a, m, y0, R, gl)
    if 0 < beam < 150: k = np.abs(xx + yy * .5 - beam) < 1; a[k & (yy < 33)] = Y
    if f >= 96:
        g = f - 96; n = np.zeros((H, W), bool)
        for j, (ch, X) in enumerate(SUB):
            if g >= 6 * j: n |= plate(ch, X, 33, .9, .98, .14, 1., 3.4) > .5
        a[rim(n) | rim(rim(n) | n)] = B; a[n] = Y
    p.set(a)
    if f >= 110:                                            # stripes run out to both sides
        u = ease((f - 110) / 16.)
        for j, c in enumerate((R, Y, G)): n = (24 - 5 * j) * u; p.d.rectangle([24 - n, 35 + 4 * j, 24, 36 + 4 * j], fill=c); p.d.rectangle([102, 35 + 4 * j, 102 + n, 36 + 4 * j], fill=c)
    if f >= 96: g = f - 96; r = max(0, 26 - g) * 2; p.brackets(27 - r, 31 - r // 2, 98 + r, 48 + r // 2, R, 6)
    if f >= 144: f // 12 % 3 and p.text('PRESS FIRE', 44, 55, Y, bg=B)
    if f >= 322: tube(p, 1 - (f - 321) / 15.)
    return p
def opening(f):
    for a, b, fn in ((0, 2, boot), (2, 4, radar), (4, 8, chase), (8, 12, machine), (12, 14, heat), (14, 16, foe), (16, 18, flyby), (18, 99, logo)):
        if f < b * BAR: return fn(f - a * BAR)
PENTA = (587.3, 698.5, 784., 880., 1046.5); ROWS_ = ((15, 14), (11, 30), (11, 42), (11, 54), (11, 66), (13, 78))
CUES['open'] = [(a + 2 * k, 'type', PENTA[(k * 3 + i) % 5] / (2 if i % 2 else 1)) for i, (t, a) in enumerate(ROWS_) for k in range(int(t / 3.2))] + [(96 + int(b / 7.5), 'ping', f) for (b, _, _), f in zip(BLIPS, (587.3, 880., 698.5, 1046.5, 880.))] + [(144 + int(b / 7.5), 'ping', f) for (b, _, _), f in zip(BLIPS[:3], (587.3, 880., 698.5))]      # the tune has room for them there
# ---------------------------------------------------------------- how it began: 16 bars, 8 pages of two
def caption(p, t, f): p.d.rectangle([0, 56, 127, 63], fill=B); p.line([(0, 55), (127, 55)], G); p.text(t, (128 - 4 * len(t)) // 2, 58, Y, f * 1.3)
LINES = [('THE WAR ENDED.',), ('VULCAN ARMS KEPT BUILDING.',), ('AN ARMY THAT NEEDS NO SOLDIERS.',), ('AN ARMY THAT TAKES NO ORDERS.',), ('TODAY IT TOOK THE COAST.',), ('THE ARMY WOULD NOT GO IN.',), ('SO THEY HIRED SOMEONE WHO WOULD.',), ('REDBACK, IN THE PROTOTYPE HX-1.', 'HALF NOW. HALF WHEN IT IS DONE.')]
MAP = None
def coast():
    global MAP
    if MAP is None:
        import films; MAP = films.thumb_(np.load('build/w1.npz')['art'], 84, 48)
    return MAP
def story(f):
    k = f // 96; g = f % 96; p = Pic(); frame(p, f); rng = np.random.default_rng(5)
    if k == 0:                                              # the map: one light after another goes out
        globe(p, 64, 27, 36, f * 1.5)
        for j in range(18): x, y = 64 + rng.uniform(-26, 26), 27 + rng.uniform(-15, 15); g < 10 + j * 4 and (g + j * 3) // 4 % 3 and p.d.rectangle([x - 1, y, x + 1, y + 1], fill=R)
        p.text('CEASE FIRE', 84, 4, Y, (g - 30) * .8, B)
    if k == 1:                                              # the line in the works
        [p.line([(0, 44 + j), (127, 44 + j)], G) for j in (0, 6)]; [p.line([((x * 9 - g * 1.5) % 135, 44), ((x * 9 - g * 1.5) % 135 - 4, 50)], G) for x in range(15)]
        for j in range(5): X = 190 - g * 1.5 + (j - 2) * 46; -20 < X < 148 and solid(p, 'tank', 205, 0, 0, (0, 52, 0), 16, X, 38, 100, cut=99 if X > 64 else None)
        p.line([(64, 9), (64, 50)], Y); p.line([(62, 9), (66, 9)], Y); p.text('UNITS %04d' % (417 + g * 3), 80, 4, Y, bg=B)
    if k == 2: solid(p, 'gunship', 200 + g * 2.4, 0, 8 * np.sin(g / 9.), (0, 47, 0), 20, 52, 28, 150, cut=14 - g * .5); p.text('CREW     0', 84, 12, Y, g); p.text('SLEEP    0', 84, 20, Y, g - 12); p.text('FEAR     0', 84, 28, R, g - 24)
    if k == 3:                                              # the line to it goes dead
        q = [(x, 27 + (11 * np.sin(x * .33 + g * .8) * np.sin(x * .07) * (1 if x > (g - 24) * 2.6 else 0))) for x in range(6, 122)]; [p.line([(x, 12), (x, 42)], G) for x in range(6, 123, 29)]; p.line(q, Y if g < 72 else R); p.text('COMMAND LINK', 8, 4, Y, g); g > 60 and g // 5 % 2 and p.text('NO REPLY', 48, 45, R, bg=B)
    if k in (4, 5):
        m = coast(); a = p.arr(); a[4:52, 4:88] = m; t = clamp(g / 80.) if k == 4 else 1.; d = np.hypot(xx - 8, (yy - 24) * 1.5) + 5 * np.sin(yy * .6) + 3 * np.sin(xx * .5); z = (xx >= 4) & (xx < 88) & (yy >= 4) & (yy < 52) & (d < 82 * t); a[z & ((xx + yy + f // 4) % 3 == 0)] = R; p.set(a); p.d.rectangle([3, 3, 88, 52], outline=Y)
        if k == 4: p.text('OCCUPIED', 92, 8, Y, g); p.text('%d%%' % (t * 100), 92, 16, R)
        else:
            p.text('FORECAST', 92, 6, Y, g); [p.d.rectangle([93 + 8 * j, 48 - min(h * ease((g - 8 * j) / 20.), 99), 98 + 8 * j, 48], fill=R if j == 3 else G) for j, h in enumerate((8, 14, 21, 32)) if g > 8 * j]; g > 48 and g // 5 % 2 and p.text('REFUSED', 30, 25, R, bg=B)
    if k == 6:                                              # a file is opened
        import films; a = p.arr(); q = films.portrait(f, 0)[2:52, 34:94]; n = int(clamp(g / 40.) * 50); a[3:3 + n, 6:66] = q[:n]; p.set(a); p.d.rectangle([5, 2, 66, 53], outline=G); n < 50 and p.line([(5, 3 + n), (66, 3 + n)], Y); [p.text(t, 72, 6 + 9 * j, c, (g - 14 * j) * .9) for j, (t, c) in enumerate((('REDBACK', R), ('PILOT', Y), ('FLAG   NONE', Y), ('PRICE  HIGH', Y), ('ALIVE  YES', Y)))]
    if k == 7:
        p = Pic(); dusk(p, 40, 92, 18, f); u = ease(g / 70.); land(p, f * .2, 0, 2.4, 40, 0, G, B, 9, 2.1, lambda i, j: .4 * hills(i, j) - .4, 9); solid(p, 'hx', 330 + 30 * u, -5, 0, (-26 * (1 - u) + 50 * max(0, (g - 70) / 26.) ** 2, 62 - 14 * u, 2), 8, 60, 24, 140, blades=f)
    L = LINES[k]; j = 0 if len(L) == 1 or g < 48 else 1; caption(p, L[j], g - 48 * j); f < 10 and tube(p, f / 9.); f > 756 and tube(p, (767 - f) / 11.); return p
CUES['story'] = []
def won(f):
    p = Pic(); n = SONGS['won'][1]
    for k in range(20): a = k * 18 * rad + f * .02; p.line([(64, 26), (64 + 90 * np.cos(a), 26 + 60 * np.sin(a))], G)
    a = p.arr(); a[(xx + yy) % 2 == 0] = B; p.set(a); solid(p, 'hx', f * 5 + 180, 0, 0, (0, 50, 1), 18, 64, 21, 120, cut=14 - f * .7, blades=f); a = p.arr()
    for k, (ch, X) in enumerate(zip('JOB DONE', range(6, 200, 15))):
        g = f - 24 - 3 * k
        if ch != ' ' and g >= 0: s = 1 + 1.6 * (1 - ease(g / 7.)); m = plate(ch, X - 6 * (s - 1), 37 - 8 * (s - 1), .88 * s, .98 * s, .14, 1., 3.5) > .5; plain(a, m, Y)
    p.set(a); frame(p, f); p.text('FEE PAID %06d' % min(250000, max(0, f - 40) * 4750), 34, 55, Y, (f - 36) * 1.5, B); f < 9 and tube(p, f / 8.); return p
CUES['won'] = []
# ---------------------------------------------------------------- between the worlds: after the temple, and after the city
REEL = {}
def said(im, t): p = Pic(np.vstack([im, np.full((8, W), B)])); caption(p, t, 99); return p
def strait(f):
    import films as M
    if f < 48:                                              # the last bunker, from above
        if 'j' not in REEL: REEL['j'] = np.load('build/w1.npz')['art']
        im = M.crop(REEL['j'], 1560 - 64 + (f // 2 % 3 - 1 if f < 40 else 0), 372 - 34); [M.burst(im, 64 + a, 30 + b, c, (f - d) / 30., d + 1) for a, b, c, d in ((0, 0, 26, 0), (-26, 6, 15, 12), (24, -8, 17, 24)) if 0 <= f - d < 30]; return said(im, 'THE LAST BUNKER BURNS.')
    g = f - 48; im = M.dusk(38, (96, 30, 14), 1, g * .25); M.skyline(im, 38, 4, -60 + g * .33); p = said(im, ('THE COAST IS QUIET. JOB DONE.', 'BUT THE SIGNAL STILL CALLS.', 'AND THE PRICE HAS DOUBLED.')[g // 48]); solid(p, 'hx', 14, -6, 0, (0, 50, 0), 10, 42, 19 + 2 * np.sin(g / 14), 105, blades=f); return p
def foundry(f):
    import films as M
    if f < 90:
        if 'c' not in REEL: z = np.load('build/w2.npz'); REEL['c'] = M.flyover(z['art'], z['top'], [(560, 470), (690, 470), (800, 452)], 90)
        return said(REEL['c'][f], 'THE CITY CAN SLEEP NOW.')
    g = f - 90; im = M.ramp(np.clip(M.yy / 60. + .1, 0, 1), [B, B, Y]); M.ridge(im, 44, 4, 7, B, g * .25)
    for j, x in enumerate(range(70 - g // 4, 128 - g // 4, 12)):
        if 0 <= x < 123: im[16 + j * 5 % 9:46, x:x + 5] = B; (g + 9 * j) // 12 % 3 == 0 and im.__setitem__((slice(14 + j * 5 % 9, 16 + j * 5 % 9), slice(x + 1, x + 4)), R)
    p = said(im, 'AHEAD, THE FOUNDRY OF VULCAN.'); solid(p, 'hx', 14, -6, 0, (0, 50, 0), 10, 36, 22 + np.sin(g / 11), 100, blades=f); return p
CUES['strait'] = CUES['foundry'] = []
def loading():
    """the picture while the game loads: the HX-1 on its pad"""
    p = Pic()
    for k in range(-14, 15): p.line([(62 + k * 9, 50), (62 + k * 30, 64)], G)
    for y in (52, 55, 60): p.line([(0, y), (127, y)], G)
    p.line([(0, 50), (127, 50)], Y); p.d.ellipse([20, 48, 104, 60], fill=B, outline=Y); [p.d.rectangle([x, y, x + 1, y], fill=R) for x, y in ((20, 54), (30, 50), (92, 50), (103, 54), (30, 58), (92, 58), (61, 60))]
    solid(p, 'hx', 20, 0, 0, (0, 50, 0), 12, 64, 44, 138); [p.line(l, Y, w) for l, w in (([(64, 27), (64, 31)], 2), ([(18, 29), (64, 27), (112, 25)], 1), ([(38, 24), (64, 27), (88, 31)], 1))]; a = p.arr(); m = np.zeros((H, W), bool)
    for ch, X in NAME: m |= plate(ch, X, 1, 1.06, 1.34, .14, 1., 4.2) > .5
    plain(a, m, R); p.set(a); p.text('LOADING', 99, 57, Y, bg=B); return p.arr()
FILMS = dict(open=opening, story=story, won=won, strait=strait, foundry=foundry)
def picture(n, f): p = FILMS[n](f); a = p.arr(); assert a.shape == (H, W) and a.max() < 4; return a, p.css
if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        n = sys.argv[2]; fs = [int(v) for v in sys.argv[4:]] or list(range(5, SONGS[n][1], SONGS[n][1] // 48)); c = 6; o = Image.new('RGB', (c * 260, -(-len(fs) // c) * 196))
        for i, f in enumerate(fs): a, s = picture(n, f); o.paste(Image.fromarray(RGBS[s][a]).resize((256, 192), 0), (i % c * 260, i // c * 196))
        o.save(sys.argv[3])
    else:
        n, k, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); N = SONGS[n][1]; q = [picture(n, f) for f in range(N * k // m, N * (k + 1) // m)]; np.savez_compressed('build/scan_%s_%d.npz' % (n, k), a=np.array([x for x, _ in q], np.uint8), css=np.array([s for _, s in q], np.uint8))
