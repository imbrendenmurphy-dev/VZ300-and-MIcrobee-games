"""The craft: three hulls as small 3D models, drawn at any size and angle in the game's four colours.
py tools/craft.py   makes build/craft_sheet.png to look at."""
import math, sys
import numpy as np
# x right, y up, z forward; about 2 units wide.  A part is a loft: sections (z, x, y, half width, half height), and
# the materials of its top, sides, underside and back.  H hull, D second colour, O dark, E engine, W window
def loft(secs, top='H', side='D', under='O', back='O', cut=.45, mirror=False):
    F = []
    def ring(s):
        z, x, y, w, h = s; c = cut
        return [(x - w, y - h * c, z), (x - w, y + h * c, z), (x - w * (1 - c), y + h, z), (x + w * (1 - c), y + h, z),
                (x + w, y + h * c, z), (x + w, y - h * c, z), (x + w * (1 - c), y - h, z), (x - w * (1 - c), y - h, z)]
    m = [side, top, top, top, side, under, under, under]
    for a, b in zip(secs, secs[1:]):
        A, B = ring(a), ring(b)
        for i in range(8): F.append(([A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]], m[i]))
    F.append((ring(secs[0]), back)); F.append((ring(secs[-1]), side))
    if mirror: F += [([(-x, y, z) for x, y, z in p], k) for p, k in F]
    return F
def jet(x, y, z, w, h, mirror=False):
    """an engine's mouth: glow, bright in the middle"""
    e = lambda f, d, m: ([(x + w * f * math.cos(a * math.pi / 5), y + h * f * math.sin(a * math.pi / 5), z - d) for a in range(10)], m)
    F = [e(.98, .02, 'E'), e(.52, .04, 'C')]
    return F + ([([(-a, b, c) for a, b, c in p], k) for p, k in F] if mirror else [])
def plate(pts, m, mirror=True):
    F = [(pts, m)]
    return F + [([(-x, y, z) for x, y, z in pts], m)] if mirror else F

def nomad():
    """JINX, KITE: a needle nose between two outriggers"""
    F = loft([(-.95, 0, .10, .30, .20), (-.5, 0, .14, .34, .25), (.3, 0, .08, .24, .19), (1.9, 0, -.02, .06, .05)], back='O') + jet(0, .08, -.95, .24, .15)
    F += loft([(-.45, 0, .34, .14, .10), (-.1, 0, .40, .15, .13), (.45, 0, .22, .09, .07)], top='W', side='W', back='D')
    F += loft([(-1.05, .82, -.02, .14, .18), (-.3, .84, 0, .16, .19), (.95, .82, -.06, .05, .06)], side='H', back='O', mirror=True) + jet(.82, -.02, -1.05, .10, .13, True)
    F += plate([(.25, .14, -.75), (.75, .04, -.85), (.75, .06, -.25), (.25, .18, .15)], 'D')
    F += plate([(.98, .10, -1.0), (1.04, .55, -1.15), (1.04, .50, -.85), (.98, .10, -.35)], 'D')
    return F
def vulcan():
    """VEGA, MOSS: two heavy hulls and a bridge"""
    F = loft([(-1.0, .66, .08, .31, .27), (-.3, .66, .10, .33, .30), (.6, .62, .02, .24, .20), (1.5, .54, -.08, .07, .06)], back='O', mirror=True) + jet(.66, .06, -1.0, .24, .20, True)
    F += loft([(-.55, 0, .10, .40, .10), (.35, 0, .06, .40, .09)], top='D', back='O')
    F += loft([(-.6, 0, .26, .17, .13), (-.1, 0, .30, .18, .15), (.6, 0, .12, .10, .06)], top='W', side='H', back='D')
    F += plate([(.62, .34, -.55), (.66, .74, -1.05), (.66, .74, -.80), (.62, .34, .05)], 'D')
    return F
def halo():
    """ROOK, JUNO: a broad arrowhead with a tall tail"""
    F = plate([(0, .10, 1.45), (1.06, -.06, -.85), (.72, .04, -1.0), (0, .16, -.80)], 'H')
    F += plate([(1.06, -.06, -.85), (1.06, -.14, -.85), (0, .0, 1.45), (0, .10, 1.45)], 'D')
    F += plate([(1.06, -.05, -.86), (.72, .05, -1.0), (.72, -.08, -1.0), (1.06, -.14, -.86)], 'D')
    F += plate([(.62, .07, -.60), (.98, -.03, -.82), (.74, .05, -.95), (.50, .12, -.85)], 'D')
    F += plate([(.10, .20, .95), (.20, .19, .70), (.80, .06, -.55), (.62, .10, -.55)], 'D')
    F += loft([(-1.05, 0, .12, .36, .20), (-.4, 0, .18, .32, .22), (.5, 0, .14, .16, .10), (1.1, 0, .08, .06, .04)], back='O') + jet(0, .11, -1.05, .28, .15)
    F += loft([(-.35, 0, .36, .15, .11), (0, 0, .40, .17, .13), (.55, 0, .24, .09, .06)], top='W', side='W', back='D')
    F += loft([(-1.0, 0, .62, .06, .34), (-.45, 0, .42, .05, .12)], top='D', side='D', under='D', back='D')
    F += plate([(.30, .72, -1.05), (0, .84, -1.0), (0, .80, -.75), (.30, .70, -.85)], 'H')
    return F
HULLS = [vulcan(), halo(), nomad()]
FLAPS = [plate([(.36, .38, -.75), (.94, .38, -.75), (.94, .62, -.95), (.36, .62, -.95)], 'E'),
         plate([(.42, .10, -.75), (.86, .02, -.8), (.86, .34, -1.0), (.42, .44, -.95)], 'E'),
         plate([(.34, .16, -.65), (.70, .10, -.7), (.70, .40, -.9), (.34, .46, -.9)], 'E')]

def rot(roll, yaw, pitch):
    r, y, p = (math.radians(v) for v in (roll, yaw, pitch))
    R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    P = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    return Y @ P @ R
IDS = '.HDOEWC'
WEIGHT = np.array([.80, 1, 1.15, .85, 1.2, 1.25, 1.5])
def draw(faces, w, h, scale, roll=0, yaw=0, pitch=0, cx=None, cy=None, ss=8, down=27, dist=6.5, outline=True, shade=True):
    """-> rows of IDS letters, w x h.  scale: dots a unit; down: how steeply the camera looks down"""
    W, H = w * ss, h * ss; zb = np.full((H, W), 1e9); im = np.zeros((H, W), np.uint8)
    cx = w / 2 if cx is None else cx; cy = h * .60 if cy is None else cy
    M = rot(0, 0, 0); C = math.cos(math.radians(down)); S = math.sin(math.radians(down)); R = rot(roll, yaw, pitch)
    L = np.array([-.45, .85, -.3]); L = L / np.linalg.norm(L)
    for pts, m in faces:
        p = np.array(pts) @ R.T; n = np.cross(p[1] - p[0], p[2] - p[0]); nn = np.linalg.norm(n)
        if nn < 1e-9: continue
        q = np.stack([p[:, 0], p[:, 1] * C + p[:, 2] * S, p[:, 2] * C - p[:, 1] * S + dist], 1)
        X = (cx + q[:, 0] * scale * dist / q[:, 2]) * ss; Y = (cy - q[:, 1] * scale * dist / q[:, 2]) * ss
        nq = np.cross(q[1] - q[0], q[2] - q[0]); n = n / nn * (1 if nq @ q[0] < 0 else -1); lit = n @ L
        k = m
        if shade and m == 'H' and lit < -.05: k = 'D'
        for i in range(1, len(pts) - 1):
            T = [0, i, i + 1]; x, y, z = X[T], Y[T], q[T, 2]
            x0, x1, y0, y1 = max(0, int(x.min())), min(W - 1, int(x.max()) + 1), max(0, int(y.min())), min(H - 1, int(y.max()) + 1)
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
            gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + .5
            a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d; b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d; c = 1 - a - b
            zz = a * z[0] + b * z[1] + c * z[2]; ok = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6); sl = np.s_[y0:y1 + 1, x0:x1 + 1]
            ok &= zz < zb[sl]; zb[sl][ok] = zz[ok]; im[sl][ok] = IDS.index(k)
    a = im.reshape(h, ss, w, ss).transpose(0, 2, 1, 3).reshape(h, w, ss * ss)
    cnt = np.stack([(a == k).sum(2) for k in range(7)], 2) * WEIGHT; g = cnt.argmax(2)
    if outline:
        s = g > 0; e = np.zeros_like(s); e[1:] |= s[:-1]; e[:-1] |= s[1:]; e[:, 1:] |= s[:, :-1]; e[:, :-1] |= s[:, 1:]
        g[e & ~s] = 3
    return [''.join(IDS[v] for v in r) for r in g]

PILOTS = ['JINX', 'VEGA', 'ROOK', 'KITE', 'JUNO', 'MOSS']
TEAM = [2, 0, 1, 2, 1, 0]
# liveries, in the first colour set's letters: hull, second colour, outline, engine, window.  Never G, the road
LIVERY = [dict(H='Y', D='R', O='B', E='R', C='Y', W='B'), dict(H='R', D='Y', O='B', E='Y', C='R', W='B'), dict(H='B', D='R', O='Y', E='R', C='Y', W='Y'),
          dict(H='Y', D='B', O='B', E='R', C='Y', W='R'), dict(H='B', D='Y', O='Y', E='R', C='Y', W='R'), dict(H='R', D='B', O='B', E='Y', C='R', W='Y')]
def colours(pilot, swap=False):
    d = {k: v for k, v in LIVERY[pilot].items()}
    return {k: ('G' if v == 'Y' else v) if swap else v for k, v in d.items()}
def paint(rows, col): return [''.join(col.get(c, '.') for c in r) for r in rows]
SCALE = 9.7
# poses: roll, yaw, pitch
POSES = [(0, 0, 0), (9, -7, 0), (20, -15, 0), (-9, 7, 0), (-20, 15, 0), (0, 0, -9), (0, 0, 7)]
def pose(pilot, k, w=25, h=15):
    t = TEAM[pilot]; f = HULLS[t] + (FLAPS[t] if k == 5 else [])
    r, y, p = POSES[k]; s = SCALE
    while 1:                                                               # turned, it may stick out: smaller, and moved to fit
        a = draw(f, w + 20, h, s, r, y, p, cy=8.6); on = [x for x in range(w + 20) if any(l[x] != '.' for l in a)]
        if on[-1] - on[0] < w: break
        s *= .98
    x = min(max(10, on[-1] - w + 1), on[0]); return [l[x:x + w] for l in a]
# far away: by hand
TINY = {2: (['HH'],) * 3, 3: (['H.H', 'HDH'], ['.H.', 'HDH'], ['HWH', 'DHD']), 4: (['H..H', 'HDDH'], ['.HH.', 'HDDH'], ['.WW.', 'HDDH']),
        5: (['.H.H.', 'HHWHH', 'HEDEH'], ['..H..', '.HDH.', 'HHEHH'], ['..H..', 'H.W.H', 'DHEHD'])}
def rival(team, w): return TINY[w][team] if w in TINY else draw(HULLS[team], w, round(w * .52), SCALE * w / 25, cy=round(w * .52) * .58, outline=w >= 9)

RGB = {'.': (90, 190, 60), 'G': (0x30, 0xD2, 0), 'Y': (0xC1, 0xE5, 0), 'B': (0x4C, 0x3A, 0xB4), 'R': (0x9A, 0x32, 0x36)}
if __name__ == '__main__':
    from PIL import Image
    rows = [[paint(pose(p, k), colours(p)) for k in range(7)] for p in range(6)]
    im = Image.new('RGB', (7 * 28, 6 * 17 + 3 * 16), RGB['G'])
    def put(r, x, y):
        for j, l in enumerate(r):
            for i, c in enumerate(l):
                if c != '.': im.putpixel((x + i, y + j), RGB[c])
    for p, r in enumerate(rows):
        for k, s in enumerate(r): put(s, k * 28 + 1, p * 17 + 1)
    for t, p in ((0, 1), (1, 2), (2, 3)):
        x = 1
        for w in (24, 20, 17, 14, 12, 10, 8, 7, 6, 5, 4, 3, 2): put(paint(rival(t, w), colours(p)), x, 6 * 17 + t * 16 + 1); x += w + 2
    im.resize((im.width * 8, im.height * 7), 0).save('build/craft_sheet.png')
