"""Films THE SPILLWAY for the game: the same flight from 9 places side by side, one picture of each for every moment.

A picture is 2,048 bytes, one read from the card:
  0     1664  rows 0-51 of the screen
  1664  9     flags (1 this place crashes here, 4 the end), radio message, engine note, 2 x (who fires, x, y)
  1673        what can be shot, farthest first: id, middle x, y, half width, half height, length of the rest;
              rows, first address, then for each row: bytes on, n, and   n < 128: n bytes of 4 dots, where red is clear
                                                                          n >= 128: a byte like that, n - 128 without any clear, and another
              an id of 0 ends the list
The enemies are not in the picture: each is drawn alone, hidden where the canyon hides it, and sent beside it.
  py game/tools/canyon.py            films everything -> game/build/canyon.bin   (about 1 minute)
  py game/tools/canyon.py sheet      a contact sheet -> game/build/sheet.png"""
import os, sys, math, pickle, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
from r3d import *
from shots import cx, cy, seg, STAR, SHR, ROOK, TAL, TUR, facing, card
import models as M
NP, NV, STEP, SPEED, ROWS, BUF = 1500, 9, 1.75, 2.35, 52, 0xB000
z_ = lambda k: 20 + k * SPEED
k_at = lambda z: (z - 20) / SPEED
ZEND = z_(NP) + 6
G = lambda x, y, z: np.array((cx(z) + x, cy(z) + y, z))


def cam(k, v):
    z = z_(k); i = z / 9.; h = 7.5
    for j in range(int(i) - 1, int(i) + 5):                  # duck under or climb over the bridges
        if j % 11 == 7: zz = j * 9 + 2; h += math.exp(-((z - zz + 5) / 15.) ** 2) * ((4.6 if j % 2 else 12.5) - 7.5)
    la = z + 30; cur = cx(z + 40) - 2 * cx(z + 20) + cx(z); yaw = math.degrees(math.atan2(cx(la) - cx(z), 30))
    return Cam((cx(z) + (v - NV // 2) * STEP, cy(z) + h, z), yaw=yaw, pitch=math.degrees(math.atan2(cy(la) + 7.2 - cy(z) - h, 30)), roll=max(-24, min(24, cur * 5)), cy=26, fov=82)


# ---------------------------------------------------------------- pylons: (picture it is reached, which part of the canyon it fills)
PYLONS = [(330, 'L'), (430, 'R'), (545, 'M'), (660, 'R'), (735, 'L'), (850, 'S'), (960, 'M'), (1060, 'L'), (1130, 'R'), (1290, 'M')]
FILL = {'L': [(-11, 0)], 'R': [(0, 11)], 'M': [(-3.4, 3.4)], 'S': [(-11, -4), (4, 11)]}
def pylon(k, kind):
    z = z_(k); m = Mesh(); ox, oy = cx(z), cy(z)
    for a, b in FILL[kind]:
        m.box(ox + a, oy, z, ox + b, oy + 16, z + 5, 'BRY', .12, 'Y', 'f')
        for e, s in ((a, 1), (b, -1)):
            if abs(e) < 11: m.face([(ox + e, oy, z - .05), (ox + e + s * 1.1, oy, z - .05), (ox + e + s * 1.1, oy + 16, z - .05), (ox + e, oy + 16, z - .05)], 'Y', 1)
        n = 5
        for j in range(n):                                    # chevrons pointing at the way past
            for e, s in ((a, 1), (b, -1)):
                if abs(e) < 11: y = oy + 1.5 + j * 3; x = ox + e + s * 2.2; m.face([(x, y, z - .06), (x + s * 1.5, y - 1, z - .06), (x + s * 1.5, y, z - .06), (x + s * .4, y + .7, z - .06), (x + s * 1.5, y + 1.4, z - .06), (x + s * 1.5, y + 2.4, z - .06)][:3], 'RY', 1).face([(x, y, z - .06), (x + s * 1.5, y + 1, z - .06), (x + s * 1.5, y, z - .06)], 'RY', 1)
    return m.build()
PYL = [(k, kind, pylon(k, kind)) for k, kind in PYLONS]
def crashes(kind, v): x = (v - NV // 2) * STEP; return any(a - 1.7 < x < b + 1.7 for a, b in FILL[kind])
def way(kind, v):
    """0 safe, 1 go right, 2 go left"""
    if not crashes(kind, v): return 0
    s = [w for w in range(NV) if not crashes(kind, w)]; w = min(s, key=lambda w: abs(w - v) + .01 * w); return 1 if w > v else 2


# ---------------------------------------------------------------- the enemies
class T:
    """a target: from picture k0 to k1; at(k) its place; face(k) its attitude; shots = pictures it fires in"""
    def __init__(t, kind, mesh, at, k0, k1, size, hp, pts, face, shots=(), near=15): t.kind, t.mesh, t.at, t.k0, t.k1, t.size, t.hp, t.pts, t.face, t.shots, t.near = kind, mesh, at, k0, k1, size, hp, pts, face, shots, near
def targets():
    L = []; sm = lambda u: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, u)))
    # guns along the floor and on the walls
    for i, (kp, x, y) in enumerate([(150, -7.4, 0), (205, 7.4, 0), (262, -7.4, 0), (300, 9.6, 8), (385, -7.4, 0), (400, 7.2, 0), (470, -9.6, 8), (500, 7.4, 0), (590, -7.4, 0), (612, 7.4, 0), (700, -9.6, 8), (720, 7.4, 0),
                                    (790, -7.4, 0), (806, 7.4, 0), (905, 9.6, 8), (925, -7.4, 0), (1015, 7.4, 0), (1025, -7.4, 0), (1095, 7.4, 0), (1185, -7.4, 0), (1200, 7.4, 0), (1250, -9.6, 8), (1345, 7.4, 0), (1360, -7.4, 0)]):
        z = z_(kp); q = G(x, y, z); R = rot(0, 0, 0) if y == 0 else rot(0, 0, 90 if x < 0 else -90)
        L.append(T('gun', TUR, lambda k, q=q: q, max(0, kp - 62), kp, 2.6, 1, 1, lambda k, R=R: R, (kp - 40,) if i % 3 != 1 else (kp - 46,), 13))
    # murmurations: five drones that fly as one.  0 a V coming at us, 1 a wheel turning in front of us, 2 over our heads from behind
    for k0, style, amp, ph in ((95, 0, 4, 0), (200, 1, 5.5, 2), (300, 2, 3, 1), (400, 0, 5, 2), (475, 1, 5, 0), (585, 2, 4, 4), (745, 0, 4.5, 4), (815, 1, 6, 1), (925, 0, 5, 5), (985, 2, 4, 2), (1105, 1, 5.5, 3), (1200, 0, 5, 3)):
        for j in range(5):
            s = j - 2
            if style == 0:
                a, n = k0 + abs(s) * 6, 80
                def at(k, k0=a, s=s, amp=amp, ph=ph): u = k - k0; d = 108 - u * 1.12; return G(amp * math.sin(u * .07 + ph) + s * 3.7 * min(1, d / 32), 8.5 + 2.6 * math.sin(u * .055 + ph + s * .5) + abs(s) * .7, z_(k) + d)
                fc = lambda k, ph=ph: rot(180 + 14 * math.sin(k * .07 + ph), -38, 34 * math.sin(k * .07 + ph + 1.5))
            elif style == 1:
                a, n = k0, 150
                def at(k, k0=a, s=s, amp=amp, ph=ph): u = k - k0; d = 90 - 62 * sm(u / 45.) - 15 * sm((u - 112) / 38.); t = u * .075 + s * 1.257 + ph; r = 1 - .75 * sm((u - 110) / 30.); return G(1.25 * amp * r * math.sin(t) + 3 * math.sin(u * .03), 9 + 5 * r * math.cos(t), z_(k) + d)
                fc = lambda k, k0=a, s=s, ph=ph: rot(180, -38, 40 * math.cos((k - k0) * .075 + s * 1.257 + ph))
            else:
                a, n = k0 + abs(s) * 5, 135
                def at(k, k0=a, s=s, amp=amp, ph=ph): u = k - k0; d = 13 + 17 * sm(u / 30.) + 70 * sm((u - 85) / 50.) ** 2; return G(s * 4.3 * (1 - .3 * math.sin(u * .06)) + .5 * amp * math.sin(u * .05), 14 - 6 * sm(u / 32.) + 2 * math.sin(u * .08 + s), z_(k) + d)
                fc = lambda k, k0=a, amp=amp: rot(12 * math.cos((k - k0) * .05), 30, 30 * math.cos((k - k0) * .05))
            L.append(T('starling', STAR, at, a, a + n, (1.7, 1.15, 1.25)[style], 1, 2, fc, (a + 52,) if s in (-1, 2) else (a + 88,) if style and s == 1 else (), 14))
    # shrikes come past from behind and lead us on
    for k0, n, sgn in ((335, 160, 1), (350, 165, -1), (590, 160, -1), (870, 165, 1), (888, 160, -1), (1110, 165, 1), (1325, 150, -1), (1340, 150, 1)):
        def at(k, k0=k0, n=n, sgn=sgn): u = k - k0; d = 14 + 15 * sm(u / 26.) + 5 * math.sin(u * .06) + 90 * sm((u - n + 30) / 34.) ** 2; w = sm(u / 30.); return G(sgn * (9 * (1 - w) + 5.4 * w * math.sin(u * .062 + 1.2)), 5 + 5.5 * w + 2.4 * math.sin(u * .09 + sgn), z_(k) + d)
        L.append(T('shrike', SHR, at, k0, k0 + n, 1.7, 2, 3, lambda k, k0=k0, sgn=sgn: rot(16 * sgn * math.cos((k - k0) * .062 + 1.2), 3, 40 * sgn * math.cos((k - k0) * .062 + 1.2)), (k0 + 60, k0 + 105), 13))
    # a rook: slow, armoured
    for k0, n in ((640, 200), (1030, 190)):
        def at(k, k0=k0, n=n): u = k - k0; d = 120 - 90 * sm(u / 55.) + 100 * sm((u - n + 34) / 34.) ** 2; return G(5 * math.sin(u * .034 + 1), 10 + 2 * math.sin(u * .05), z_(k) + d)
        L.append(T('rook', ROOK, at, k0, k0 + n, 1.6, 5, 6, lambda k, k0=k0: rot(8 * math.cos((k - k0) * .034 + 1), 0, 14 * math.cos((k - k0) * .034 + 1)), tuple(range(k0 + 58, k0 + n - 30, 34)), 20))
    # the Talon
    k0 = 1300
    def at(k): u = k - k0; d = 13 + 14 * sm(u / 30.) + 5 * math.sin(u * .05) + 60 * sm((u - 150) / 30.); return G(6.2 * math.sin(u * .058), 10 * sm(u / 25.) + 3 * math.sin(u * .083), z_(k) + d)
    L.append(T('talon', TAL, at, k0, k0 + 178, 1.5, 10, 20, lambda k: rot(12 * math.cos(k * .058), 0, k * 5.), tuple(range(k0 + 34, k0 + 150, 24)), 14))
    for i, t in enumerate(L): t.id = i + 1
    return L
LIVERY = {'BRY': 'GGGY', 'BR': 'G', 'RY': 'GGY', 'Y': 'Y', 'G': 'B', 'R': 'G', 'RYY': 'GYY'}      # green and yellow, never red: the canyon is blue, red and yellow
TARGETS = targets(); KINDS = ('gun', 'starling', 'shrike', 'rook', 'talon')
RADIO = {12: 1, 285: 2, 575: 3, 1296: 4}


def cells(a, m):
    """the dots m of picture a -> the sprite's bytes.  Red (3) stands for clear, so an enemy cannot have any"""
    w = np.array((64, 16, 4, 1)); assert not (a[m] == 3).any(); v = (np.where(m, a, 3)[:ROWS].reshape(ROWS, 32, 4) * w).sum(2); full = m[:ROWS].reshape(ROWS, 32, 4).all(2); o = bytearray(); at = None; rows = 0; first = 0
    for y in range(ROWS):
        c = np.nonzero(v[y] != 255)[0]
        if not len(c): continue
        a0, a1 = int(c[0]), int(c[-1]); st = BUF + y * 32 + a0
        if at is None: first = st; at = st
        if st < at: a0 += at - st; st = at                       # (full width, slanting: a cell or two less)
        if a0 > a1: continue
        while st - at > 255: o += bytes((254, 1, 255)); at += 255; rows += 1
        n = a1 - a0 + 1; o.append(st - at); o.append(126 + n if n > 2 and full[y, a0 + 1:a1].all() else n); o += bytes(map(int, v[y, a0:a1 + 1])); at = st + n; rows += 1
    return bytes((rows, first & 255, first >> 8)) + bytes(o)


FAR = {'Y': 'R', 'RY': 'BR'}                                  # detail far off is only noise
def ring():
    """the way in to the core: rings of light in the end wall"""
    m = Mesh(); a = G(0, 0, ZEND); m.face([a + (-45, -5, 0), a + (45, -5, 0), a + (45, 40, 0), a + (-45, 40, 0)], 'BR', .1); o = G(0, 8, ZEND)
    for i, (r, c) in enumerate(((11.5, 'B'), (10.5, 'G'), (8, 'Y'))): P = [o + (r * math.cos(t), r * math.sin(t), -.1 - .1 * i) for t in np.arange(12) * math.pi / 6]; m.face(P, c, 1)
    return m.build()
RING = ring()


def plan(job, k, v):
    """asks for the picture, and for each enemy in sight"""
    p = Pic('B', 0); p.y1 = ROWS; c = cam(k, v); stars(p, c); i0 = int(c.p[2] // 9); sun = np.array([-.75, .62, -.25]); q = job.picture(c, p.a, ROWS)
    for i in range(i0 - 1, i0 + 20):
        if i * 9 < ZEND: q.draw(seg(i), sun=sun, fog=(60, 200), amb=.12, swap=FAR if i * 9 - c.p[2] > 88 else None)
    for kp, kind, m in PYL:
        if -8 < z_(kp) - c.p[2] < 170: q.draw(m, sun=sun, fog=(90, 260), amb=.2)
    if ZEND - c.p[2] < 190: q.draw(RING, sun=sun, amb=.3)
    L = []
    for t in TARGETS:
        if not t.k0 <= k < t.k1: continue
        w = t.at(k); d = c.to(w)[2]
        if t.near <= d <= 190: q.draw(t.mesh, w, t.face(k), t.size, amb=.34, flat=16 * t.size, swap=LIVERY, sprite=True); L.append((d, t))
    return L


def finish(k, v, dots, sprites, L, sheet=False):
    p = Pic('B', 0); p.a = dots
    if k >= NP - 9: p.a[:ROWS] = IDX['Y']
    if k < 53: card(p, k, 7, 'THE SPILLWAY')
    fl = 0; warn = 0
    for kp, kind in PYLONS:
        if kp - 1 <= k <= kp and crashes(kind, v): fl |= 1
        if kp - 48 <= k < kp - 1: warn = way(kind, v)
    fl |= warn << 4
    if k == NP - 1: fl |= 4
    objs = []; fire = []; over = 0
    for (d, t), s in zip(L, sprites):
        if s is None or (s[2] != 255).sum() < 9: continue
        x, y, e = s; h, w = e.shape; a = np.zeros((H, W), np.uint8); m = np.zeros((H, W), bool); m[y:y + h, x:x + w] = e != 255; a[y:y + h, x:x + w] = np.where(e == 255, 0, e)
        objs.append((d, t, bytes((t.id, (2 * x + w) // 2, (2 * y + h) // 2, w // 2 + 1, h // 2 + 1)), cells(a, m), a, m))
        if k in t.shots and len(fire) < 2 and d > t.near + 6: fire.append(bytes((t.id, (2 * x + w) // 2, (2 * y + h) // 2)))
    objs.sort(key=lambda o: o[0]); room = 384 - 9 - 1; keep = []
    for o in objs:                                             # nearest first: what does not fit waits
        n = 6 + len(o[3])
        if len(o[3]) > 255 or n > room: over += 1; continue
        room -= n; keep.append(o)
    ex = bytearray((fl, RADIO.get(k, 0), 40 + int(10 * math.sin(k * .05)))) + b''.join(fire).ljust(6, b'\0')
    for d, t, h, b, a, m in keep[::-1]:
        ex += h + bytes((len(b),)) + b
        if sheet: p.a[m] = a[m]
    ex += b'\0'; assert len(ex) <= 384
    if sheet: return p, over, len(ex)
    return pack(p.a[:ROWS]) + bytes(ex).ljust(384, b'\0'), over


def moments(ks, vs, sheet=False):
    import fast
    j = fast.Job(); at = [(k, v) for k in ks for v in vs]; L = [plan(j, k, v) for k, v in at]; return [finish(k, v, d, s, l, sheet) for (k, v), l, (d, s) in zip(at, L, j.run())]
def work(ks): r = moments(ks, range(NV)); return b''.join(x[0] for x in r), sum(x[1] for x in r)
def sources(): return hashlib.md5(b''.join(open(f, 'rb').read() for f in [os.path.abspath(__file__)] + [os.path.join(ROOT, 'tools', n + '.py') for n in ('r3d', 'models', 'shots', 'hud', 'fast')])).hexdigest()
def film(procs=None):
    fn = os.path.join(ROOT, 'game/build/canyon.bin'); key = sources()
    if os.path.exists(fn) and os.path.exists(fn + '.key') and open(fn + '.key').read() == key: return open(fn, 'rb').read()
    from multiprocessing import Pool
    import fast
    fast.exe(); os.environ['RAST_THREADS'] = '1'; over = 0; o = []
    with Pool(procs or max(1, (os.cpu_count() or 2) - 2)) as P:
        for b, n in P.imap(work, [range(i, min(NP, i + 25)) for i in range(0, NP, 25)]): o.append(b); over += n
    b = b''.join(o); open(fn, 'wb').write(b); open(fn + '.key', 'w').write(key); print('  enemies left out for want of room: %d in %d pictures' % (over, NP * NV)); return b


if __name__ == '__main__':
    if sys.argv[1:2] == ['sheet']:
        from PIL import Image
        ks = [int(a) for a in sys.argv[2:]] or list(range(24, 1500, 48)); S = Image.new('RGB', (6 * 260, -(-len(ks) // 6) * 160)); R = [moments([k], [(4, 6, 2)[i % 3]], True)[0] for i, k in enumerate(ks)]
        for i, (p, ov, n) in enumerate(R): S.paste(Image.fromarray(rgb(p.a, p.css, 1)[:156]), (i % 6 * 260, i // 6 * 160)); print(ks[i], 'left out', ov, 'bytes', n)
        S.save(os.path.join(ROOT, 'game/build/sheet.png'))
    else: film()
