"""Filming the stages.  A stage is a module s1.py ... s7.py with SEGS, a list of Seg; this turns them into pictures and sheets.

A picture is 2,048 bytes, one read from the card:
  0     1664  rows 0-51 of the screen
  1664  9     flags (1 this place crashes here, bits 4-5 warning: 1 go right, 2 go left), message, engine note, 2 x (who fires, x, y)
  1673        what can be shot, farthest first: id, middle x, y, half width, half height, pairs of bytes that follow;
              rows, first address, then for each row: bytes on, n, and   n < 128: n bytes of 4 dots, where colour 3 is clear (0 in a segment with red=True)
                                                                          n >= 128: a byte like that, n - 128 without any clear, and another
              an id of 0 ends the list
The enemies are not in the picture: each is drawn alone, hidden where the scenery hides it, and sent beside it.

  py fox5/tools/stagelib.py                 films whatever is out of date
  py fox5/tools/stagelib.py s3              a contact sheet of stage 3 -> fox5/build/s3.png      s3 deck 40 80 ...: those moments"""
import os, sys, math, hashlib, importlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FOX5 = os.path.dirname(HERE); ROOT = os.path.dirname(FOX5); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
from r3d import *
import shots, hud
import models as M
from shots import card, facing, STAR, SHR, ROOK, TAL, TUR, FOX, CAR, CON, ROCKS, LEGS, ease, lerp
ROWS, BUF = 52, 0xB000
sm = lambda u: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, u)))
soft = lambda x, a: a * math.tanh(x / a)                      # never more than a, and no corner on the way there
wob = lambda k, p, a=0.: math.sin(k * 2 * math.pi / p + a)
JOIN = 64                                                     # a segment that ends when its job is done goes on to a multiple of this (play.asm: update)
# no enemy may have colour 3 (red, orange): it means clear.   Set 0: green and yellow.  Set 1: cyan and buff
# In a segment with red=True (set 0) green means clear instead: red and yellow, where the scenery is green and yellow
LIVR = {'BRY': 'RRRY', 'BR': 'R', 'RY': 'RYY', 'Y': 'Y', 'G': 'B', 'R': 'R', 'RYY': 'RYY', 'CCW': 'RRY', 'W': 'Y', 'GY': 'RY'}
# The colour that stands out most (tools/contrast.py) belongs to what can be shot, and to nothing else: green in set 0, cyan in set 1, red
# in stage 1.  So no scenery, dust, stars or friends in it.  Yellow or buff is only for an enemy's trim and eyes: hulls
# are one flat colour, since most of their faces are half lit and any shading turned them the colour of the scenery.
LIV0 = {'BRY': 'G', 'BR': 'G', 'RY': 'GGY', 'Y': 'Y', 'G': 'B', 'R': 'G', 'RYY': 'GGY', 'CCW': 'G', 'W': 'Y'}
LIV1 = {'BRY': 'C', 'BR': 'C', 'RY': 'CCW', 'Y': 'W', 'G': 'M', 'R': 'C', 'RYY': 'CCW', 'CCW': 'C', 'W': 'W', 'MOW': 'C', 'MCW': 'MCCCC', 'CW': 'CCW', 'MO': 'C', 'O': 'W'}


class T:
    """a target: from picture k0 to k1; at(k) its place, face(k) its attitude; shots = the pictures it fires in; job: it must go; rim: a line of colour 1 all round it, so that its inside may be shaded"""
    def __init__(t, kind, mesh, at, k0, k1, size, hp, pts, face, shots=(), near=14, group=None, job=False, liv=None, far=190, amb=.34, flat=16, rim=False): t.__dict__.update(locals()); del t.__dict__['t']
class Seg:
    """n pictures from nv places side by side.  frame: a Rail or something like it (cam(k, v), G(k, x, y, d), R(k), yc)
    back(p, c, k): the sky, dots; scene(q, c, k): meshes; post(p, k, v): dots over everything; block(k, v) -> crashes, warning"""
    def __init__(s, name, n, frame, targets=(), nv=1, css=0, back=None, scene=None, post=None, block=None, radio=None, next=None, alt=None, flags=0, need=None, boss=None, chk=None, note=None, title=None, cuts=(), red=False):
        s.__dict__.update(locals()); del s.__dict__['s']; s.targets = list(targets); s.radio = radio or {}
        assert len(s.targets) <= 250, (name, len(s.targets)); g = {}
        for i, t in enumerate(s.targets):
            t.id = i + 1
            if t.group is not None: g.setdefault(t.group, []).append(t)
        s.groups = [0] * 32
        for i, L in enumerate([L for L in g.values() if len(L) > 2]):
            assert i < 31; s.groups[i + 1] = len(L)
            for t in L: t.gno = i + 1
        assert not (s.flags & 1 and s.next) or (n % JOIN == 0 and not s.cuts), name
        s.says = sorted(set(s.radio.values()))


class Rail:
    """a flight through open space.  pos(k), look(k) -> yaw, pitch, roll in degrees.  Offsets are from the way we look, never tilted"""
    yc = 0.
    def __init__(r, pos, look, step=0., nv=1, fov=74, cy=26): r.pos, r.look, r.step, r.nv, r.fov, r.cy = pos, look, step, nv, fov, cy
    def R(r, k): y, p, _ = r.look(k); return rot(y, p, 0)
    def cam(r, k, v): y, p, q = r.look(k); return Cam(np.asarray(r.pos(k), float) + r.R(k) @ np.array((r.step * (v - r.nv // 2), 0, 0)), yaw=y, pitch=p, roll=q, cy=r.cy(k) if callable(r.cy) else r.cy, fov=r.fov)
    def G(r, k, x, y, d): return np.asarray(r.pos(k), float) + r.R(k) @ np.array((x, y, d))


# ================================================================ one flight, never a jump.  tools/joins.py measures it
# A stage is one long way through one world: the next segment goes on where the one before ends, with the same scenery in sight.
# A segment that ends when its job is done, or is flown again, is calm: every JOIN pictures it is back where it began, at rest.
def later(r, k0): return Rail(lambda k: r.pos(k + k0), lambda k: r.look(k + k0), r.step, r.nv, r.fov, r.cy)
def meet(a, n, b, over=110):
    """the way a, that has become the way b of the next segment when it ends at picture n"""
    return lambda k: b(k - n) if k >= n else lerp(np.asarray(a(k), float), np.asarray(b(k - n), float), sm((k - n + over) / over))
def into(r, n, g, over=110): return Rail(meet(r.pos, n, g.pos, over), meet(r.look, n, g.look, over), r.step, r.nv, r.fov, r.cy)
def calm(p0, v, yaw=0., pitch=2., a=(10, 4, 14)):
    """it swings out to one side and back, then to another"""
    def look(k): i = math.floor(k / JOIN); s = math.sin(math.pi * k / JOIN) ** 2; return yaw + a[0] * (1, -1)[i % 2] * s, pitch + a[1] * (1, 1, -1, -1)[i % 4] * s, a[2] * (1, -1)[i % 2] * s
    return Rail(lambda k: (p0[0], p0[1], p0[2] + k * v), look)
def away(u, n, near, a=75, b=60):
    """a leader comes from far off and goes there again, so that nobody sees it arrive -> how far, how much of its weaving"""
    e = min(1, 1 - sm(u / a) + sm((u - n + b) / b) ** 2); return near + 150 * e, 1 - e
BAY = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]), (ROWS // 4, 32))
def glare(p, a, c='Y'): p.a[:ROWS][BAY < 16 * a] = IDX[c]


# ================================================================ ways to attack.  f = the frame, k0 = when
def flier(f, kind, path, k0, n, bias, size, hp, pts, shots=(), bank=26., **kw):
    """path(u) -> x, y, d from the frame.  It faces where it goes; bias: + it flies with us, - it comes at us"""
    P = lambda u: np.array(path(u), float)
    def at(k): x, y, d = P(k - k0); return f.G(k, x, y, d)
    def face(k):
        u = k - k0; v = (P(u + 1) - P(u - 1)) / 2; a = P(u + 3) + P(u - 3) - 2 * P(u); s = 1 if bias > 0 else -1
        return f.R(k) @ facing((v[0], v[1], v[2] * .5 + bias), max(-62, min(62, bank * s * (v[0] * 1.6 + a[0] * .5))))
    mesh = dict(starling=STAR, shrike=SHR, rook=ROOK, talon=TAL)[kind]; return T(kind, mesh, at, k0, k0 + n, size, hp, pts, face, tuple(k0 + s for s in shots), **kw)
NG = [0]
def newgroup(): NG[0] += 1; return 'g%d' % NG[0]
def vee(f, k0, amp=4., ph=0., n=5, y=0., w=3.7, size=1.7, n_=80):
    """a V that comes straight at us"""
    g = newgroup(); L = []
    for j in range(n):
        s = j - (n - 1) / 2.
        def path(u, s=s): d = 108 - u * 1.12; return amp * math.sin(u * .07 + ph) + s * w * min(1, d / 32), f.yc + y + 2.6 * math.sin(u * .055 + ph + s * .5) + abs(s) * .7, d
        L.append(flier(f, 'starling', path, int(k0 + abs(s) * 6), n_, -1.1, size, 1, 2, (52,) if j in (1, n - 1) else (), group=g))
    return L
def wheel(f, k0, amp=5.5, ph=0., n=5, y=0., n_=150, size=1.15):
    """a wheel that turns in front of us"""
    g = newgroup(); L = []
    for j in range(n):
        s = j * 2 * math.pi / n
        def path(u, s=s): d = 90 - 62 * sm(u / 45.) - 15 * sm((u - n_ + 38) / 38.); t = u * .075 + s + ph; r = 1 - .75 * sm((u - n_ + 40) / 30.); return 1.25 * amp * r * math.sin(t) + 3 * math.sin(u * .03), f.yc + y + .9 * amp * r * math.cos(t), d
        L.append(flier(f, 'starling', path, k0, n_, -1.0, size, 1, 2, (52,) if j in (1, 3) else (88,) if j == 2 else (), group=g))
    return L
def over(f, k0, amp=4., n=5, y=0., size=1.25, w=4.3, n_=135):
    """over our heads from behind, and away"""
    g = newgroup(); L = []
    for j in range(n):
        s = j - (n - 1) / 2.
        def path(u, s=s): d = 13 + 17 * sm(u / 30.) + 70 * sm((u - n_ + 50) / 50.) ** 2; return s * w * (1 - .3 * math.sin(u * .06)) + .5 * amp * math.sin(u * .05), f.yc + y + 6 - 6 * sm(u / 32.) + 2 * math.sin(u * .08 + s), d
        L.append(flier(f, 'starling', path, int(k0 + abs(s) * 5), n_, 1.2, size, 1, 2, (88,) if j in (1, n - 1) else (), group=g))
    return L
def snake(f, k0, side=1, n=6, gap=9, y=0., n_=130, size=1.35, r=11.):
    """a chain: in from the side, a loop in front of us, out over the other side"""
    g = newgroup(); L = []
    for j in range(n):
        def path(u):
            q = u / n_; a = q * 2 * math.pi * 1.35 - 1.2; return side * (-30 + 60 * q + r * math.sin(a * 1.0) * (1 - abs(2 * q - 1) ** 3)), f.yc + y + 6.0 * math.sin(a) * (1 - .4 * q), 46 - 24 * math.sin(math.pi * min(1, q * 1.05)) + 4 * q
        L.append(flier(f, 'starling', path, k0 + j * gap, n_, .35, size, 1, 2, (66,) if j % 2 else (), group=g))
    return L
def burst(f, k0, n=6, d0=80., y=0., size=1.5, n_=95, turn=1.):
    """a tight knot that bursts open like a flower as it reaches us"""
    g = newgroup(); L = []
    for j in range(n):
        a = j * 2 * math.pi / n + .4
        def path(u, a=a): q = sm((u - 26) / 50.); r = 1.8 + 12 * q; t = a + turn * u * .035; return r * 1.3 * math.cos(t), f.yc + y + r * .75 * math.sin(t), d0 - (d0 - 17) * sm(u / 85.)
        L.append(flier(f, 'starling', path, k0, n_, -1.0, size, 1, 2, (60,) if j % 3 == 0 else (), group=g))
    return L
def chase(f, k0, side=1, n=160, size=1.7, y=0., d=29., w=5.4, shots=(60, 105), hp=2, group=None):
    """a shrike comes past from behind, weaves ahead of us, and runs"""
    def path(u): q = sm(u / 30.); return side * (12 * (1 - q) + w * q * math.sin(u * .062 + 1.2)), f.yc + y + 4 * (q - 1) + 2.4 * math.sin(u * .09 + side), 14 + (d - 14) * sm(u / 26.) + 5 * math.sin(u * .06) + 90 * sm((u - n + 30) / 34.) ** 2
    return [flier(f, 'shrike', path, k0, n, 1.1, size, hp, 3, shots, group=group)]
def cross(f, k0, side=1, y=0., d=30., n=70, size=1.6, slope=0., shots=(30,), group=None, kind='shrike', hp=1):
    """straight across, banked over"""
    def path(u): q = u / n; return side * (-1.05 + 2.1 * q) * d, f.yc + y + slope * (q - .5) + 1.5 * math.sin(q * 6), d + 10 * (q - .5) * side
    return [flier(f, kind, path, k0, n, .25, size, hp, 3, shots, group=group)]
def pair(f, k0, d=30., y=0., gap=7):
    g = newgroup(); return cross(f, k0, 1, y + 2.5, d, group=g) + cross(f, k0 + gap, -1, y - 2.5, d + 5, group=g) + cross(f, k0 + 2 * gap, 1, y, d + 10, group=g)
def strafe(f, k0, side=1, size=1.8, y=0., n=105, hp=2):
    """a shrike dives at us from far off, fires, and breaks away close by"""
    def path(u): q = u / n; d = 120 - 104 * sm(u / (n * .84)); b = sm((q - .62) / .38); return side * (-9 * (1 - q) + 4 * math.sin(u * .06) + 17 * b), f.yc + y + 5 * (1 - q) + 7 * b * (1 if y < 1 else -1), d
    return [flier(f, 'shrike', path, k0, n, -1.6, size, hp, 3, (38, 58, 74), bank=16)]
def rook(f, k0, n=200, x=5., y=1.5, d=30., hp=5, size=1.6, every=34, turn=0., job=False, w=.034, pts=6, near=18):
    """a bomber: slow, armoured"""
    def path(u): return x * math.sin(u * w + 1) + turn * u, f.yc + y + 2 * math.sin(u * .05), 120 - (120 - d) * sm(u / 55.) + 100 * sm((u - n + 34) / 34.) ** 2
    t = flier(f, 'rook', path, k0, n, 2.2, size, hp, pts, tuple(range(58, n - 30, every)), bank=9, near=near, job=job); return [t]


# ================================================================ flying along something: PLACES places side by side, things to fly round
SPEED, PLACES, STEP = 1.75, 9, 2.1
SDK = np.array([-.6, .7, -.4])
class Deck:
    """along its back.  hx(k) sideways, hy(k) up"""
    def __init__(f, hx, hy, z0=0., yc=8., cy=24): f.hx, f.hy, f.z0, f.yc, f.cy = hx, hy, z0, yc, cy
    def z(f, k): return f.z0 + k * SPEED
    def look(f, k): d = f.hx(k + 14) - f.hx(k); c = f.hx(k + 24) + f.hx(k) - 2 * f.hx(k + 12); return math.degrees(math.atan2(d, 14 * SPEED)) * .8, -7 + soft(1.2 * (f.hy(k + 10) - f.hy(k)), 10), soft(c * 9, 28)
    def R(f, k): return rot(f.look(k)[0], 0, 0)
    def cam(f, k, v): y, p, r = f.look(k); return Cam((f.hx(k) + (v - PLACES // 2) * STEP, f.hy(k), f.z(k)), yaw=y, pitch=p, roll=r, cy=f.cy(k) if callable(f.cy) else f.cy)
    def G(f, k, x, y, d): a = min(d, 60) / SPEED; return np.array((lerp(f.hx(k), f.hx(k + a), .8) + x, y, f.z(k) + d))
class Blocks:
    """what can be flown into: (k reached, x0, x1, height, colour, kind)"""
    def __init__(b, f, L, body='BRY', edge='Y'):
        b.f, b.L, b.m = f, L, []
        for k, x0, x1, h in L:
            z = f.z(k); m = Mesh(); X = f.hx(k); m.box(X + x0, 0, z, X + x1, h, z + 6, body, .15, edge, 'bf')
            for s, e in ((1, x0), (-1, x1)): m.face([(X + e, 0, z - .05), (X + e + s * .9, 0, z - .05), (X + e + s * .9, h, z - .05), (X + e, h, z - .05)], edge, 1)
            for y in np.arange(2, h - 1, 3.5): m.face([(X + (x0 + x1) / 2 - 1.2, y, z - .06), (X + (x0 + x1) / 2 + 1.2, y, z - .06), (X + (x0 + x1) / 2, y + 1.6, z - .06)], edge, 1)
            b.m.append((z, m.build()))
    def hits(b, i, v): k, x0, x1, h = b.L[i]; x = (v - PLACES // 2) * STEP; return b.f.hy(k) < h + 1 and x0 - 1.8 < x < x1 + 1.8
    def __call__(b, k, v):
        for i, o in enumerate(b.L):
            if o[0] - 44 <= k <= o[0] and b.hits(i, v):
                if k >= o[0] - 1: return True, 0
                free = [w for w in range(PLACES) if not b.hits(i, w)]; assert free, o; w = min(free, key=lambda w: abs(w - v) + .01 * w); return False, 1 if w > v else 2
        return False, 0
    def draw(b, q, c):
        for z, m in b.m:
            if -8 < z - c.p[2] < 170: q.draw(m, sun=SDK, fog=(90, 260), amb=.22)
def guns(f, L, hp=1):
    """turrets: (k passed, x from the way we fly)"""
    o = []
    for i, (k, x) in enumerate(L): w = np.array((f.hx(k) + x, 0, f.z(k))); o.append(T('gun', TUR, lambda k, w=w: w, max(0, k - 66), k, 2.5, hp, 1, lambda k: EYE3, (k - 44,) + ((k - 28,) if i % 3 == 0 else ()), 12))
    return o
EYE3 = np.eye(3)


def cells(a, m, clear=3):
    """the dots m of picture a -> the sprite's bytes.  Colour 3 stands for clear (or `clear`), so an enemy cannot have any"""
    fill = clear * 85
    w = np.array((64, 16, 4, 1)); assert not (a[m] == clear).any(); v = (np.where(m, a, clear)[:ROWS].reshape(ROWS, 32, 4) * w).sum(2); full = m[:ROWS].reshape(ROWS, 32, 4).all(2); o = bytearray(); at = None; rows = 0; first = 0
    for y in np.nonzero((v != fill).any(1))[0]:
        c = np.nonzero(v[y] != fill)[0]; a0, a1 = int(c[0]), int(c[-1]); st = BUF + int(y) * 32 + a0
        if at is None: first = st; at = st
        if st < at: a0 += at - st; st = at                       # (full width, slanting: a cell or two less)
        if a0 > a1: continue
        while st - at > 255: o += bytes((254, 1, fill)); at += 255; rows += 1
        n = a1 - a0 + 1; o.append(st - at); o.append(126 + n if n > 2 and full[y, a0 + 1:a1].all() else n); o += bytes(map(int, v[y, a0:a1 + 1])); at = st + n; rows += 1
    return bytes((rows, first & 255, first >> 8)) + bytes(o)


SUN0 = np.array([-.75, .62, -.25])
def plan(job, s, k, v):
    p = Pic('M' if s.css else 'B', s.css); p.y1 = ROWS; c = s.frame.cam(k, v)
    if s.back: s.back(p, c, k)
    q = job.picture(c, p.a, ROWS)
    if s.scene: s.scene(q, c, k)
    L = []; liv = LIVR if s.red else LIV1 if s.css else LIV0
    for t in s.targets:
        if not t.k0 <= k < t.k1: continue
        w = t.at(k); d = c.to(w)[2]
        if t.near <= d <= t.far: q.draw(t.mesh(k) if callable(t.mesh) else t.mesh, w, t.face(k), t.size, amb=t.amb, flat=t.flat * t.size, swap=t.liv or liv, sprite=True); L.append((d, t))
    return L


def finish(s, k, v, dots, sprites, L, sheet=False):
    p = Pic('B', s.css); p.a = dots; p.y1 = ROWS
    if s.title and k < 53: card(p, k, s.title[0], s.title[1], s.css)
    if s.post: s.post(p, k, v)
    fl = 0
    if s.block: cr, warn = s.block(k, v); fl = int(bool(cr)) | warn << 4
    objs = []; fire = []; out = 0
    for (d, t), e in zip(L, sprites):
        if e is None or (e[2] != 255).sum() < 9: continue
        x, y, e = e; h, w = e.shape; a = np.zeros((H, W), np.uint8); m = np.zeros((H, W), bool); m[y:y + h, x:x + w] = e != 255; a[y:y + h, x:x + w] = np.where(e == 255, 0, e); m[ROWS:] = False
        if not m.any(): continue
        if t.rim:
            n = np.pad(m, 1); i = n[:-2, 1:-1] & n[2:, 1:-1] & n[1:-1, :-2] & n[1:-1, 2:]; n = np.pad(i, 1); a[i & ~(n[:-2, 1:-1] & n[2:, 1:-1] & n[1:-1, :-2] & n[1:-1, 2:])] = 1
        b = cells(a, m, 0 if s.red else 3); b += bytes(len(b) & 1); objs.append((d, t, bytes((t.id, min(127, (2 * x + w) // 2), (2 * y + h) // 2, w // 2 + 1, h // 2 + 1)), b, a, m))
        if k in t.shots and len(fire) < 2 and d > t.near + 6: fire.append(bytes((t.id, min(127, (2 * x + w) // 2), (2 * y + h) // 2)))
    objs.sort(key=lambda o: (not o[1].job, o[0])); room = 384 - 9 - 1; keep = []
    for o in objs:                                             # the job first, then the nearest: what does not fit waits
        n = 6 + len(o[3])
        if n > room: out += 1; continue
        room -= n; keep.append(o)
    keep.sort(key=lambda o: o[0]); note = s.note(k) if s.note else 40 + 10 * math.sin(k * .05)
    ex = bytearray((fl, s.says.index(s.radio[k]) + 1 if k in s.radio else 0, int(note))) + b''.join(fire).ljust(6, b'\0')
    for d, t, h, b, a, m in keep[::-1]:
        ex += h + bytes((len(b) // 2,)) + b
        if sheet: p.a[m] = a[m]
    ex += b'\0'; assert len(ex) <= 384
    if sheet: return p, out, len(ex)
    return pack(p.a[:ROWS]) + bytes(ex).ljust(384, b'\0'), out


def moments(s, at, sheet=False):
    import fast
    j = fast.Job(); L = [plan(j, s, k, v) for k, v in at]; return [finish(s, k, v, d, e, l, sheet) for (k, v), l, (d, e) in zip(at, L, j.run())]
def stage(m): return importlib.import_module(m)
def work(a): m, i, ks = a; s = stage(m).SEGS[i]; r = moments(s, [(k, v) for k in ks for v in range(s.nv)]); return b''.join(x[0] for x in r), sum(x[1] for x in r)
STAGES = ('s1', 's2', 's3', 's4', 's5', 's6', 's7')
def key(m): return hashlib.md5(b''.join(open(f, 'rb').read() for f in [os.path.abspath(__file__), os.path.join(HERE, m + '.py')] + [os.path.join(ROOT, 'tools', n) for n in ('r3d.py', 'models.py', 'shots.py', 'hud.py', 'fast.py', 'Rast.cs')])).hexdigest()
def binfile(m): return os.path.join(FOX5, 'build', m + '.bin')
def film(names=STAGES):
    """-> the stages' files, filming those that are out of date"""
    todo = [m for m in names if not (os.path.exists(binfile(m)) and os.path.exists(binfile(m) + '.key') and open(binfile(m) + '.key').read() == key(m))]
    if todo:
        from multiprocessing import Pool
        import fast, time
        fast.exe(); os.environ['RAST_THREADS'] = '1'
        with Pool(max(1, (os.cpu_count() or 2) - 2)) as P:
            for m in todo:
                t0 = time.time(); jobs = []; S = stage(m).SEGS; lost = {}
                for i, s in enumerate(S): c = max(1, 200 // s.nv); jobs += [(m, i, range(a, min(s.n, a + c))) for a in range(0, s.n, c)]
                with open(binfile(m), 'wb') as f:
                    for j, (b, n) in zip(jobs, P.imap(work, jobs)): f.write(b); lost[S[j[1]].name] = lost.get(S[j[1]].name, 0) + n
                open(binfile(m) + '.key', 'w').write(key(m)); print('  %s: %d pictures, %.0f s; left out for want of room: %s' % (m, sum(s.n * s.nv for s in S), time.time() - t0, lost), flush=True)
    return [binfile(m) for m in names]


def contact(m, seg=None, ks=None, cols=8):
    from PIL import Image
    S = [s for s in stage(m).SEGS if seg in (None, s.name)]; at = [(s, k) for s in S for k in (ks or range(30, s.n, max(1, sum(x.n for x in S) // 48)))]; R = []
    for s in S: R += moments(s, [(k, (k // 40 * 3 + s.nv // 2) % s.nv) for q, k in at if q is s], True)
    I = Image.new('RGB', (cols * 258, -(-len(at) // cols) * 158))
    for i, (p, ov, n) in enumerate(R): I.paste(Image.fromarray(rgb(p.a, p.css, 1)[:156]), (i % cols * 258, i // cols * 158))
    I.save(os.path.join(FOX5, 'build', m + '.png')); print(' '.join('%s:%d%s' % (s.name, k, '(-%d)' % r[1] if r[1] else '') for (s, k), r in zip(at, R)))


if __name__ == '__main__':
    import stagelib
    a = sys.argv[1:]
    if a and a[0] in STAGES: stagelib.contact(a[0], a[1] if len(a) > 1 else None, [int(x) for x in a[2:]] or None)
    else: stagelib.film([m for m in STAGES if os.path.exists(os.path.join(HERE, m + '.py'))])
