"""The painted world: 2048 x 1024 dots in the VZ's green / yellow / blue / red, seen from the south at about 49 degrees.
One picture, no tiles.  Ground axes run 2 dots across for 1 row down.  A dot is 2 x 3 square pixels.
world() -> (uint8 array [H, W] of colours 0-3, how high the ground or roof is at every ground place, in rows).   World 1; world2.py has the rest
RED is never scenery: it means an enemy, a target or danger."""
import numpy as np, sys, os
from PIL import Image, ImageDraw
W, H = 2048, 1024
G, Y, B, R = 0, 1, 2, 3
RGB = np.array([(7, 224, 27), (240, 240, 40), (34, 34, 220), (204, 20, 30)], np.uint8)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16

# ---------------------------------------------------------------- what stands where (the game's own things are placed by game.py)
CARRIER = (150, 560)
RADARS = [(560, 300), (1010, 760), (1666, 612)]        # the three targets: ground middle
ROADS = [[(330, 300), (470, 330), (560, 350), (700, 420), (760, 560), (760, 690)], [(700, 420), (880, 330), (1000, 300)], [(760, 560), (930, 600), (1100, 600), (1290, 560), (1420, 600), (1560, 640), (1660, 640)],
         [(560, 350), (520, 500), (470, 640), (480, 800)], [(1420, 600), (1500, 760), (1620, 860), (1800, 880)], [(1000, 300), (1150, 330), (1270, 330)]]
RIVER = [(1330, -20), (1310, 90), (1370, 190), (1300, 320), (1330, 450), (1290, 560), (1360, 690), (1300, 820), (1370, 930), (1350, 1050)]


def noise(rng, cx, cy):
    """smooth noise, 0-1, a new value every cx dots and cy rows"""
    nx, ny = int(W / cx) + 3, int(H / cy) + 3; g = rng.random((ny, nx)); x = np.arange(W) / cx; y = np.arange(H) / cy
    ix, iy = x.astype(int), y.astype(int); fx, fy = x - ix, y - iy; fx = fx * fx * (3 - 2 * fx); fy = (fy * fy * (3 - 2 * fy))[:, None]
    a = g[iy][:, ix] * (1 - fx) + g[iy][:, ix + 1] * fx; b = g[iy + 1][:, ix] * (1 - fx) + g[iy + 1][:, ix + 1] * fx
    return a * (1 - fy) + b * fy
def fbm(rng, c, n=4, asp=.5):
    t = 0; k = 1; s = 0
    for _ in range(n): t = t + k * noise(rng, c, c * asp); s += k; k *= .5; c /= 2
    return t / s
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curve(pts, n=24):
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float); o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + [p[-1:]])
def setsize(w, h):
    global W, H, YY, XX
    W, H = w, h; YY, XX = np.mgrid[0:H, 0:W].astype(float)
setsize(W, H)
def dist(pts):
    """how far every dot is from a line, in dots across (a row counts two)"""
    p = curve(pts); d = np.full((H, W), 1e9)
    for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
        m = 90; a, b = int(max(0, min(x0, x1) - m)), int(min(W, max(x0, x1) + m)); c, e = int(max(0, min(y0, y1) - m / 2)), int(min(H, max(y0, y1) + m / 2))
        if a >= b or c >= e: continue
        x, y = XX[c:e, a:b], YY[c:e, a:b]; dx, dy = x1 - x0, (y1 - y0) * 2; t = np.clip(((x - x0) * dx + (y - y0) * 2 * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        d[c:e, a:b] = np.minimum(d[c:e, a:b], np.hypot(x - x0 - t * dx, (y - y0) * 2 - t * dy))
    return d
def blob(x, y, r): return np.hypot(XX - x, (YY - y) * 2) / r      # < 1 inside

# a colour a dot, from how light it is: between two neighbours of a ramp by ordered dither
RAMPS = dict(sand=[B, Y, Y], rock=[B, B, Y, Y], cliff=[B, B, Y], green=[B, G, G, Y], jungle=[B, B, G, G], water=[B, B, B, G], shallow=[B, G], foam=[Y, Y], dirt=[G, Y], tar=[B, B], grey=[B, Y], field=[B, G, Y], black=[B, B], lava=[B, Y])
NAMES = list(RAMPS); ID = {n: k for k, n in enumerate(NAMES)}
def colour(mat, light):
    o = np.zeros(mat.shape, np.uint8); h, w = mat.shape; t = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    for n, r in RAMPS.items():
        m = mat == ID[n]
        if m.any(): v = np.clip(light[m], 0, .9999) * (len(r) - 1); i = v.astype(int); o[m] = np.array(r)[i + (v - i > t[m])]
    return o


def terrain():
    rng = np.random.default_rng(1991); n1 = fbm(rng, 180); n2 = fbm(rng, 60); n3 = fbm(rng, 16, 2); warp = (fbm(rng, 90) - .5) * 60
    mat = np.full((H, W), ID['sand'], np.uint8); hgt = np.zeros((H, W)); flat = np.zeros((H, W))
    river = dist(RIVER) + (n2 - .5) * 14; road = np.min([dist(r) for r in ROADS], 0)
    for x, y, r in [(760, 780, 170), (1040, 230, 150), (1700, 620, 80), (560, 300, 60), (1010, 760, 60), (400, 270, 80), (500, 720, 90), (1560, 330, 90), (1800, 880, 80)]: flat = np.maximum(flat, 1 - smooth(.75, 1.1, blob(x, y, r)))
    flat = np.maximum(flat, 1 - smooth(10, 26, road)); flat = np.maximum(flat, 1 - smooth(20, 50, river))
    land = 1 - smooth(1290, 1420, XX + (n1 - .5) * 260)          # 1 desert, 0 jungle
    # dunes: long ridges, steep on their lee side
    ph = (XX * .55 + YY * 1.5 + warp * 1.6) / 34; f = ph - np.floor(ph); ridge = np.where(f < .72, f / .72, (1 - f) / .28); dunes = smooth(.42, .62, n1) * land * (1 - flat); hgt += ridge * 5 * dunes
    # mesas and canyons
    m = fbm(np.random.default_rng(7), 110, 4) + .5 * np.exp(-blob(1130, 800, 260) ** 2) + .32 * np.exp(-blob(860, 90, 260) ** 2) + .25 * np.exp(-blob(640, 960, 200) ** 2); m = m * (1 - .8 * flat); mesa = smooth(.80, .825, m) * land; mesa2 = smooth(.93, .95, m) * land; hgt += (mesa * 13 + mesa2 * 12); hgt -= ridge * 5 * dunes * mesa
    # the volcano and the hills of the jungle
    v = blob(1840, 230, 190) + (n2 - .5) * .12; cone = np.clip(1 - v, 0, 1); hv = 62 * cone ** 1.25; crater = cone > .80; hv = np.where(crater, 62 * .8 ** 1.25 - (cone - .8) * 60, hv); hgt += hv
    hills = smooth(.5, .75, n1) * (1 - land) * (1 - flat) * (1 - smooth(.0, .1, cone)); hgt += hills * 12 * n2 * 1.6
    # light: from the left and a little from behind
    s = np.gradient(hgt, axis=1) * 1.0 - np.gradient(hgt, axis=0) * .15; light = np.clip(.93 + .42 * s, .12, 1) - (n3 > .69) * .30
    light = np.where((dunes > .3) & (f > .78), .36, light)
    j = land < .5; mat[j] = ID['green']; light = np.where(j, .60 + .30 * s + (n3 - .5) * .9, light)
    edge = (land > .3) & (land < .62) & (n3 < .5); mat[edge] = ID['green']; light = np.where(edge, .5, light)
    mat[(mesa > .5)] = ID['rock']; light = np.where(mesa > .5, .86 + .5 * s - (n3 > .62) * .25, light)
    # oases, fields
    for x, y, r in [(500, 720, 60), (905, 470, 34)]:
        b = blob(x, y, r) + (n2 - .5) * .9; mat[b < 1] = ID['green']; light[b < 1] = (.55 + (n3 - .5))[b < 1]; mat[b < .42] = ID['water']; light[b < .42] = .3
    # farmland beside the river: strips along the ground's axes
    a1 = (XX / 2 + YY) / 2; a2 = (YY - XX / 2) / 2; far = (river > 24) & (river < 74 + 20 * n2) & (hgt < 3); cell = (np.floor(a1 / 15) * 7 + np.floor(a2 / 10) * 13) % 5; ed = ((a1 % 15) < 1) | ((a2 % 10) < 1)
    ff = far & (np.abs(YY - 560) > 40) & (fbm(rng, 70, 2) > .42); mat[ff] = ID['field']; light = np.where(ff, np.choose(cell.astype(int), [.5, np.where(np.floor(a1 * 1.0) % 2 > 0, .5, 1.), .95, np.where(np.floor(a2) % 2 > 0, .5, .02), .55]), light); light = np.where(ff & ed, .02, light)
    # burnt ground round the oil fires
    for x, y, r in [(1090, 420, 40), (1130, 445, 30)]:
        b = blob(x, y, r) + (n2 - .5) * 1.1; mat[b < 1] = ID['grey']; light[b < 1] = np.clip(b * .8, 0, 1)[b < 1]
    v2 = cone > 0; mat[(cone > .12)] = ID['rock']; light = np.where(cone > .12, .52 + .33 * s + (n3 - .5) * .5, light); mat[crater] = ID['lava']; light = np.where(crater, np.where(cone > .87, .95, .0), light)
    # roads: grey on sand, yellow earth in the green
    rd = road < 5.2; jr = rd & (mat != ID['sand']) & (mat != ID['rock']); mat[rd] = ID['grey']; light = np.where(rd, .5, light); light = np.where(rd & (road > 3.6), .05, light); mat[jr] = ID['dirt']; light = np.where(jr, .97, light); hgt = np.where(road < 9, np.minimum(hgt, 1), hgt)
    # water
    w = river < 20; mat[w] = ID['water']; light[w] = np.where(np.sin(YY * 1.3 + 2 * np.sin(XX / 9 + n2 * 9)) + n3 * 1.5 > 1.72, 1., .1)[w]; bank = (river >= 20) & (river < 23); mat[bank] = ID['foam']; hgt = np.where(river < 26, 0, hgt)
    coast = XX - (290 + 70 * np.sin(YY / 150) + (n1 - .5) * 150 + (n2 - .5) * 40); sea = coast < 0
    bay = blob(330, 235, 74) < 1; sea |= bay
    mat[sea] = ID['water']; hgt = np.where(coast < 16, 0, hgt); wave = np.sin(YY * 1.1 + 2.5 * np.sin(XX / 17 + n2 * 9)) + n3 * 1.6
    light = np.where(sea, np.where(wave > 1.72, 1., .1), light); shal = sea & (coast > -26 - n3 * 14) & ~bay; mat[shal] = ID['shallow']; light = np.where(shal, .45, light); fo = (np.abs(coast) < 2.2) & ~bay; mat[fo] = ID['foam']
    # paddies on the far side
    p = (blob(1960, 640, 120) < 1); st = np.floor((YY + 5 * np.sin(XX / 21) + 3 * np.sin(XX / 9)) / 6) % 2; ln = ((YY + 5 * np.sin(XX / 21) + 3 * np.sin(XX / 9)) % 6) < 1; mat[p] = np.where(st > 0, ID['water'], ID['green'])[p]; light = np.where(p, np.where(ln, 1, np.where(st > 0, .1, .55)), light); mat[p & ln] = ID['foam']; hgt = np.where(p, 0, hgt)
    return mat, light, hgt, dict(river=river, road=road, land=land, sea=sea, mesa=mesa, cone=cone, n1=n1, n2=n2, paddy=p, far=ff)


def raise_up(mat, light, hgt):
    """lift the ground by its height: from the back to the front, with a cliff under every step down"""
    M = mat.copy(); L = light.copy(); cols = np.arange(W); hr = hgt; nxt = np.vstack([hr[1:], hr[-1:]])
    for y in range(H):
        h = hr[y]
        if h.max() < .5 and hr[max(0, y - 1)].max() < .5: M[y] = mat[y]; L[y] = light[y]; continue
        top = np.round(y - h).astype(int); drop = np.clip(np.round(h - nxt[y]).astype(int), 0, 40)
        for k in range(drop.max() + 2):
            on = k <= drop; r = top + k; on &= (r >= 0) & (r < H); c = cols[on]; rr = r[on]
            if k == 0: M[rr, c] = mat[y][on]; L[rr, c] = light[y][on]
            else:
                steep = drop[on] > 2; M[rr, c] = np.where(steep, ID['cliff'], mat[y][on]); wob = np.sin(c * .9) * .8 + np.sin(c * .37) * 1.2
                L[rr, c] = np.where(steep, np.where((k + wob) % 5 < 1.4, .8, .42 - .2 * np.sin(c * .22)), light[y][on])
    return colour(M, L)


class Scene:
    """things standing on the ground, drawn from the back to the front"""
    def __init__(s, img, hgt): s.im = Image.fromarray(img); s.d = ImageDraw.Draw(s.im); s.q = []; s.hgt = hgt; s.top = hgt.copy()
    def add(s, y, f, *a): s.q.append((y, len(s.q), f, a))
    def flush(s):
        for _, _, f, a in sorted(s.q, key=lambda t: t[:2]): f(s, *a)
        return np.array(s.im)
    def roof(s, p, h):                                       # the ground under the outline p is covered up to h rows
        xs = [q[0] for q in p]; ys = [q[1] for q in p]; x0, y0, x1, y1 = int(max(0, min(xs))), int(max(0, min(ys))), int(min(W, max(xs) + 1)), int(min(H, max(ys) + 1))
        if x1 <= x0 or y1 <= y0: return
        m = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in p], fill=255); m = np.array(m) > 0; t = s.top[y0:y1, x0:x1]; t[m] = np.maximum(t[m], h)
    def z(s, x, y): return int(round(s.hgt[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]))
    def poly(s, p, c, dith=None):
        if dith is None: s.d.polygon(p, fill=c); return
        xs = [q[0] for q in p]; ys = [q[1] for q in p]; x0, y0, x1, y1 = int(min(xs)) - 1, int(min(ys)) - 1, int(max(xs)) + 2, int(max(ys)) + 2; m = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in p], fill=255)
        yy, xx = np.mgrid[y0:y1, x0:x1]; t = Image.fromarray(np.where((xx + yy) % 2 if dith[1] == 2 else (yy % 2) if dith[1] == 1 else ((xx + 2 * yy) % 4 == 0), dith[0], c).astype(np.uint8)); s.im.paste(t, (x0, y0), m)
    def line(s, p, c): s.d.line(p, fill=c)

def box(s, x, y, w, d, h, top=Y, left=B, right=Y, rd=None, ld=None, line=B, base=0, windows=0):
    """x, y: the back corner on the ground; w units along (2, 1), d along (-2, 1), h rows high"""
    s.roof([(x, y), (x + 2 * w, y + w), (x + 2 * w - 2 * d, y + w + d), (x - 2 * d, y + d)], h + base); y = y - base; N, E, S_, W_ = (x, y), (x + 2 * w, y + w), (x + 2 * w - 2 * d, y + w + d), (x - 2 * d, y + d); up = lambda p: (p[0], p[1] - h)
    s.poly([W_, S_, up(S_), up(W_)], left, ld); s.poly([E, S_, up(S_), up(E)], right, rd); s.poly([up(N), up(E), up(S_), up(W_)], top)
    if windows:
        for k in range(1, w, windows):
            for r in range(2, h - 1, 3): s.d.point((E[0] - 2 * k, E[1] + k - r), fill=B if right != B else Y)
        for k in range(1, d, windows):
            for r in range(2, h - 1, 3): s.d.point((W_[0] + 2 * k, W_[1] + k - r), fill=Y if left == B else B)
    if line is not None: s.line([up(N), up(E), up(S_), up(W_), up(N)], line); s.line([S_, up(S_)], line); s.line([E, up(E)], line)
def shadow(s, x, y, w, d, h):       # cast to the right
    k = h; s.poly([(x + 2 * w, y + w), (x + 2 * w + k, y + w + k // 4), (x + 2 * w - 2 * d + k, y + w + d + k // 4), (x + 2 * w - 2 * d, y + w + d)], B, None)
def house(s, x, y, w, d, h, dome=0, win=3):
    shadow(s, x, y, w, d, h // 2 + 1); box(s, x, y, w, d, h, windows=win, ld=(G, 1)); cx, cy = x + w - d, y + (w + d) / 2 - h
    if dome: s.d.ellipse([cx - 4, cy - 4, cx + 4, cy + 2], fill=G, outline=B); s.line([(cx - 2, cy - 2), (cx - 1, cy - 3)], Y); s.line([(cx, cy - 4), (cx, cy - 6)], B)
    elif w > 4: s.line([(cx - 2, cy), (cx + 2, cy)], B)
def tower(s, x, y, h):
    s.d.rectangle([x - 1, y - h, x + 2, y], fill=Y, outline=None); s.line([(x - 2, y - h), (x - 2, y)], B); s.line([(x + 2, y - h), (x + 2, y)], B); s.d.rectangle([x - 3, y - h, x + 3, y - h + 1], fill=B); s.d.ellipse([x - 2, y - h - 4, x + 2, y - h - 1], fill=G, outline=B); s.line([(x, y - h - 6), (x, y - h - 4)], B)
def palm(s, x, y):
    y -= s.z(x, y); s.line([(x + 1, y), (x + 4, y + 1)], B); s.line([(x, y), (x, y - 4)], B); s.line([(x - 3, y - 4), (x, y - 6), (x + 3, y - 4)], G); s.line([(x - 2, y - 6), (x + 2, y - 6)], G); s.d.point([(x - 3, y - 5), (x + 3, y - 5), (x, y - 5)], fill=B)
def tree(s, x, y, k):
    y -= s.z(x, y); r = 3 + k % 3; h = 3 + k % 2; s.d.ellipse([x - r, y - 2 * h + 1, x + r + 1, y + 1], fill=B); s.d.ellipse([x - r, y - 2 * h, x + r - 1, y - 1], fill=G); s.d.point([(x - r + 2, y - 2 * h + 1), (x - r + 3, y - 2 * h + 1), (x - r + 1, y - 2 * h + 2)], fill=Y)
    if k % 3 == 0: s.d.point([(x, y - h), (x + 1, y - h + 1)], fill=B)
def rock(s, x, y, k): y -= s.z(x, y); s.d.polygon([(x - 2 - k, y), (x - 1, y - 2 - k // 2), (x + 2, y - 1), (x + 3 + k, y + 1)], fill=B); s.line([(x - 1 - k, y - 1), (x - 1, y - 2 - k // 2)], Y)
def tank(s, x, y, r, h):            # a storage tank
    s.roof([(x - r, y), (x, y - r // 2), (x + r, y), (x, y + r // 2)], h); ry = max(1, r // 2); s.d.ellipse([x - r + 3, y - ry, x + r + 5, y + ry], fill=B); s.d.rectangle([x - r, y - h, x + r, y], fill=Y); s.d.ellipse([x - r, y - ry, x + r, y + ry], fill=Y); s.poly([(x + 1, y - h), (x + r, y - h), (x + r, y), (x + 1, y + ry)], Y, (B, 2)); s.d.rectangle([x + r - 1, y - h, x + r, y], fill=B); s.line([(x - r, y - h), (x - r, y)], B); s.d.arc([x - r, y - ry, x + r, y + ry], 0, 180, fill=B); s.d.ellipse([x - r, y - h - ry, x + r, y - h + ry], fill=G, outline=B); s.line([(x - r + 2, y - h // 2), (x - 1, y - h // 2)], B)
def derrick(s, x, y): 
    for a in (-3, 3): s.line([(x + a, y), (x, y - 13)], B)
    s.line([(x - 2, y - 4), (x + 2, y - 4)], B); s.line([(x - 1, y - 8), (x + 1, y - 8)], B); s.line([(x - 3, y), (x + 2, y - 4)], B); s.d.rectangle([x - 5, y, x + 5, y + 1], fill=B); s.d.point((x, y - 14), fill=Y)
def chimney(s, x, y, h): s.d.rectangle([x - 1, y - h, x + 1, y], fill=Y); s.line([(x + 1, y - h), (x + 1, y)], B); s.line([(x - 2, y - h), (x - 2, y)], B); s.line([(x - 2, y - h), (x + 1, y - h)], B); s.line([(x - 1, y - h // 2), (x, y - h // 2)], B)
def pipes(s, x, y, n, d): 
    for k in range(3): a = (x + 3 * k, y - k); b = (a[0] + 2 * n * d, a[1] + n); s.line([a, b], (Y, G, Y)[k]); s.line([(a[0], a[1] + 1), (b[0], b[1] + 1)], B)
def pylon(s, x, y, x2, y2): 
    y -= s.z(x, y); s.line([(x - 2, y), (x, y - 12), (x + 2, y)], B); s.line([(x - 3, y - 10), (x + 3, y - 10)], B); s.line([(x - 2, y - 7), (x + 2, y - 7)], B)
def plane(s, x, y): s.poly([(x - 9, y + 3), (x - 1, y - 2), (x + 4, y + 1), (x - 1, y + 2)], B); s.line([(x - 9, y - 5), (x + 9, y + 4)], Y); s.line([(x - 8, y - 5), (x + 9, y + 3)], Y); s.line([(x - 1, y), (x + 7, y - 4)], Y); s.line([(x, y), (x - 8, y + 4)], Y); s.line([(x - 9, y - 5), (x - 9, y - 8)], Y); s.line([(x + 1, y), (x + 8, y - 4)], B)
def tent(s, x, y): s.poly([(x - 6, y), (x, y - 5), (x + 3, y + 2)], Y); s.poly([(x, y - 5), (x + 3, y + 2), (x + 8, y - 1), (x + 4, y - 6)], B, (G, 1)); s.line([(x - 6, y), (x, y - 5), (x + 3, y + 2), (x - 6, y)], B); s.line([(x, y - 5), (x + 4, y - 6)], B)
def wall(s, x, y, n, d, h=3):
    b = (x + 2 * n * d, y + n); s.poly([(x, y), b, (b[0], b[1] - h), (x, y - h)], Y if d < 0 else B); s.line([(x, y - h), (b[0], b[1] - h)], B if d < 0 else Y); s.line([(x, y), b], B)
def crane(s, x, y): 
    for a in (0, 9): s.line([(x + a, y + a // 3), (x + a, y + a // 3 - 17)], B); s.line([(x + a + 1, y + a // 3), (x + a + 1, y + a // 3 - 17)], Y)
    s.line([(x - 18, y - 21), (x + 14, y - 10)], B); s.line([(x - 18, y - 22), (x + 14, y - 11)], Y); s.line([(x - 12, y - 19), (x - 12, y - 11)], B); s.line([(x - 18, y - 22), (x + 5, y - 24), (x + 14, y - 11)], B)
def ship(s, x, y, n, deck=1):       # a freighter along (2, 1)
    b = 5; s.poly([(x, y), (x + 2 * n, y + n), (x + 2 * n + 9, y + n + 1), (x + 2 * n - 2 * b, y + n + b), (x - 2 * b, y + b)], Y); s.poly([(x - 2 * b, y + b), (x + 2 * n - 2 * b, y + n + b), (x + 2 * n + 9, y + n + 1), (x + 2 * n + 6, y + n + 5), (x + 2 * n - 2 * b, y + n + b + 5), (x - 2 * b, y + b + 5)], G); s.line([(x - 2 * b, y + b + 5), (x + 2 * n - 2 * b, y + n + b + 5), (x + 2 * n + 6, y + n + 5)], Y); s.line([(x - 2 * b, y + b), (x + 2 * n - 2 * b, y + n + b), (x + 2 * n + 9, y + n + 1)], B)
    box(s, x + 1, y + 1, 5, 3, 8, windows=2); chimney(s, x + 5, y + 1, 10)
    for k in range(9, n - 4, 6): box(s, x + 2 * k, y + k, 4, 3, 3 + k % 3, top=(G, Y, Y)[k % 3], left=B, right=G)
def carrier(s, x, y):               # home: a flat deck, along (2, 1), its landing ring at x, y
    n, b, h = 58, 15, 6; x0, y0 = x - 2 * n + 34 + b, y - n - b // 2 + 17 + 8; P = [(x0, y0), (x0 + 2 * n, y0 + n), (x0 + 2 * n + 16, y0 + n + 14), (x0 + 2 * n - 2 * b + 2, y0 + n + b), (x0 - 2 * b, y0 + b)]
    s.poly([P[4], P[3], (P[3][0], P[3][1] + h), (P[4][0], P[4][1] + h)], G); s.poly([P[3], P[2], (P[2][0] - 7, P[2][1] + h - 1), (P[3][0], P[3][1] + h)], G, (B, 2)); s.poly(P, Y, (G, 1)); s.line(P + P[:1], Y); s.line([(P[4][0], P[4][1] + 1), (P[3][0], P[3][1] + 1), (P[2][0], P[2][1] + 1)], B); s.line([(P[4][0], P[4][1] + h + 1), (P[3][0], P[3][1] + h + 1), (P[2][0] - 7, P[2][1] + h)], Y)
    for k in range(4, n + 4, 5): s.line([(x0 - b + 2 * k, y0 + b // 2 + k), (x0 - b + 2 * k + 5, y0 + b // 2 + k + 2)], B)
    s.d.ellipse([x - 14, y - 7, x + 14, y + 7], fill=B, outline=Y); s.line([(x - 4, y - 3), (x - 4, y + 3)], Y); s.line([(x + 4, y - 3), (x + 4, y + 3)], Y); s.line([(x - 4, y), (x + 4, y)], Y)
    box(s, x0 + 44, y0 + 20, 11, 4, 9, windows=2, top=G); box(s, x0 + 50, y0 + 14, 5, 3, 7, windows=2, top=G); s.line([(x0 + 52, y0 + 6), (x0 + 52, y0 - 6)], Y); s.line([(x0 + 48, y0 - 2), (x0 + 56, y0 - 2)], Y)
    for k in (2, 9): plane(s, x0 - 8 + 2 * k, y0 + 8 + k)
def pad(s, x, y):                   # a place to land, on the ground
    s.d.ellipse([x - 17, y - 9, x + 17, y + 9], fill=Y); s.d.ellipse([x - 15, y - 8, x + 15, y + 8], fill=B); s.d.ellipse([x - 12, y - 6, x + 12, y + 6], outline=G); s.line([(x - 4, y - 3), (x - 4, y + 3)], Y); s.line([(x + 4, y - 3), (x + 4, y + 3)], Y); s.line([(x - 4, y), (x + 4, y)], Y)
def pyramid(s, x, y, n, steps=0):
    if not steps:
        for k in range(n): s.roof([(x - 2 * (n - k), y), (x, y - (n - k)), (x + 2 * (n - k), y), (x, y + n - k)], k * 4 // 3)
    if not steps: s.poly([(x - 2 * n, y), (x, y + n), (x, y - n - n // 3)], Y); s.poly([(x, y + n), (x + 2 * n, y), (x, y - n - n // 3)], B, (Y, 0)); s.line([(x - 2 * n, y), (x, y - n - n // 3), (x + 2 * n, y), (x, y + n), (x - 2 * n, y)], B); s.line([(x, y - n - n // 3), (x, y + n)], B); [s.line([(x - 2 * n + 2 * k, y + k - 0), (x - 2 * n + 2 * k + 2, y + k - 1)], B) for k in range(3, n, 4)]; return
    for k in range(steps): m = n - k * (n // (steps + 1)); box(s, x, y - m, m, m, 5, top=G if k % 2 else Y, left=B, right=G if k % 2 else Y, base=5 * k)
    m = max(2, n // 4); box(s, x, y - m, m, m, 6, base=5 * steps, windows=2)
    for r in range(n // 2 + 5 * steps - 4): s.line([(x + n - 3 - r // 2 * 1 + 0, y + n // 2 - r), (x + n + 1 - r // 2, y + n // 2 - r)], Y if r % 2 else B)
def bridge(s, x, y, n):
    s.poly([(x - n, y - 3), (x + n, y + 3), (x + n, y + 8), (x - n, y + 2)], B); s.poly([(x - n, y - 8), (x + n, y - 2), (x + n - 6, y + 3), (x - n - 6, y - 3)], Y); s.line([(x - n, y - 9), (x + n, y - 3)], B); s.line([(x - n - 6, y - 4), (x + n - 6, y + 2)], B)
    for k in range(-n + 4, n, 10): s.line([(x + k, y + k * 3 // n + 4), (x + k, y + k * 3 // n + 8)], Y); s.line([(x + k, y - 6 + k * 3 // n), (x + k + 4, y - 5 + k * 3 // n)], B)
def dam(s, x, y): 
    for k in range(-34, 35): c = int(6 * (1 - (k / 34) ** 2)); s.line([(x + k, y + c - 12), (x + k, y + c + 6)], Y if k % 9 else B); s.d.point([(x + k, y + c - 13), (x + k, y + c - 10)], fill=B)
    for k in (-14, 0, 14): s.d.rectangle([x + k - 3, y - 2, x + k + 3, y + 14], fill=G); s.line([(x + k - 1, y), (x + k - 1, y + 14)], Y); s.line([(x + k + 2, y + 2), (x + k + 2, y + 13)], Y)


PAD1 = (1452, 846)
def world(only_ground=False):
    mat, light, hgt, T = terrain(); s = Scene(raise_up(mat, light, hgt), hgt); rng = np.random.default_rng(42)
    if only_ground: return np.array(s.im), s.top
    taken = [];
    def free(x, y, r): return all(abs(x - a) > r + c or abs(y - b) * 2 > r + c for a, b, c in taken)
    def keep(x, y, r): taken.append((x, y, r))
    at = lambda k, x, y: T[k][int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]
    s.add(0, carrier, *CARRIER); keep(*CARRIER, 130)
    for x, y in RADARS: keep(x, y, 26)
    s.add(0, pad, *PAD1); keep(*PAD1, 60)
    # the harbour town
    for x, y, n in [(262, 196, 34), (205, 330, 26)]: s.add(y + n, ship, x, y, n)
    s.d.polygon([(352, 180), (440, 224), (380, 254), (296, 212)], fill=B); s.d.polygon([(352, 178), (440, 222), (380, 252), (296, 210)], fill=Y); s.line([(352, 178), (440, 222), (380, 252), (296, 210), (352, 178)], B)
    for x, y in [(318, 206), (342, 218), (366, 230)]: s.add(y + 3, crane, x, y)
    for k in range(16): x = 356 + (k % 4) * 14 - (k // 4) * 10; y = 192 + (k % 4) * 7 + (k // 4) * 5; s.add(y + 6, box, x, y, 4, 2, 3 + 3 * (k * 7 % 3 > 0), (G, Y)[k % 2], B, G)
    keep(360, 215, 90)
    def village(cx, cy, r, n, towers=1, big=8):
        for _ in range(towers): x, y = cx + rng.integers(-r // 3, r // 3), cy + rng.integers(-r // 6, r // 6); s.add(y, tower, x, y, 17); keep(x, y, 6)
        for _ in range(n * 6):
            if n == 0: break
            a, q = rng.random() * 6.28, r * rng.random() ** .6; x, y = cx + q * np.cos(a), cy + q * np.sin(a) / 2; w, d, h = rng.integers(4, big), rng.integers(3, big - 1), rng.integers(5, 9)
            if free(x, y + 4, 2.0 * max(w, d)) and at('road', x, y + 4) > 15 and at('river', x, y) > 34 and not at('sea', x - 12, y) and at('mesa', x, y) < .1 and np.hypot(x - 500, 2 * (y + 5) - 1440) > 46 and np.hypot(x - 905, 2 * (y + 5) - 940) > 30: s.add(y + w + d, house, int(x), int(y), int(w), int(d), int(h), rng.random() < .3); keep(x, y + 4, 2.0 * max(w, d)); n -= 1
    village(440, 330, 90, 26, 2); village(500, 720, 110, 24, 2); village(1210, 330, 60, 12); village(1470, 590, 70, 14, 0); village(905, 470, 60, 8, 1)
    # the oil field
    for i in range(3):
        for j in range(3): x, y = 985 + 30 * i - 22 * j, 180 + 14 * i + 13 * j; s.add(y + 5, tank, x, y, 10, 8); keep(x, y, 14)
    for k, (x, y) in enumerate([(1090, 200), (1112, 211), (1134, 222), (1068, 211)]): s.add(y, chimney, x, y, 20 + 3 * k); keep(x, y, 8)
    for x, y, w, d, h in [(1096, 214, 14, 6, 9), (1060, 232, 10, 8, 7), (1130, 246, 9, 9, 12)]: s.add(y + w + d, house, x, y, w, d, h, 0, 2); keep(x, y + 8, 26)
    for x, y, n, d in [(1010, 236, 26, 1), (1080, 262, 30, -1), (1020, 292, 22, 1)]: s.add(y - 5, pipes, x, y, n, d)
    for x, y in [(1150, 160), (1180, 190), (930, 200), (905, 240), (940, 270), (1090, 415), (1130, 440), (1170, 250), (1200, 225)]: s.add(y, derrick, x, y); keep(x, y, 10)
    # the air base: a runway along (2, 1), hangars, planes, tents
    def strip(x, y, n, d, c, f=None): s.poly([(x, y), (x + 2 * n, y + n), (x + 2 * n - 2 * d, y + n + d), (x - 2 * d, y + d)], c, f)
    strip(690, 706, 96, 13, B); strip(800, 742, 14, 40, B); s.line([(690, 706), (882, 802)], Y); s.line([(664, 719), (856, 815)], Y)
    for k in range(5, 92, 7): s.line([(677 + 2 * k, 712 + k), (677 + 2 * k + 6, 715 + k)], Y)
    for k in range(4): s.line([(676 + 5 * k, 714 + 3 - k * 0 + k - 2), (682 + 5 * k, 717 + 3 + k - 2)], Y)
    for x, y in [(838, 728), (866, 742), (894, 756)]:
        s.add(y + 14, box, x, y, 9, 7, 6, Y, B, Y); s.add(y + 14.5, lambda s, x, y: (s.d.ellipse([x - 9, y - 6, x + 13, y + 8], fill=G, outline=B), s.d.rectangle([x - 6, y + 6, x + 4, y + 11], fill=B)), x, y); keep(x, y + 8, 24)
    for x, y in [(792, 770), (770, 782), (748, 794), (810, 760)]: s.add(y, plane, x, y); keep(x, y, 12)
    for k in range(6): x, y = 640 + 20 * (k % 3) - 14 * (k // 3), 790 + 10 * (k % 3) + 11 * (k // 3); s.add(y, tent, x, y); keep(x, y, 12)
    s.add(748, tower, 700, 762, 15); keep(760, 760, 120)
    # ruins, pyramids, walls, the temple, the clearing
    for x, y, n in [(620, 180, 26), (676, 206, 17), (580, 214, 12)]: s.add(y + n, pyramid, x, y, n); keep(x, y, 2 * n)
    s.add(330 + 30, pyramid, 1560, 330, 30, 4); keep(1560, 330, 64)
    for x, y, n, d in [(1660, 590, 26, 1), (1660, 590, 18, -1), (1712, 616, 18, -1), (1624, 608, 20, 1)]: s.add(y + n, wall, x, y, n, d, 4)
    for x, y in [(1722, 594), (1700, 636)]: s.add(y + 12, house, x, y, 7, 5, 6, 0); keep(x, y + 6, 16)
    for x, y in [(1770, 868), (1800, 852), (1832, 872), (1790, 896), (1840, 900)]: s.add(y + 9, house, x, y, 5, 4, 5, 0); keep(x, y + 4, 14)
    keep(1690, 616, 70); keep(1960, 640, 118)
    s.add(560, bridge, 1292, 562, 34); keep(1292, 560, 44); s.add(100, dam, 1312, 92); keep(1312, 92, 44); s.add(330, bridge, 1300, 328, 30); keep(1300, 328, 40)
    for k in range(9): x, y = 1180 - 34 * k, 372 + 12 * k; s.add(y, pylon, x, y, 0, 0); keep(x, y, 5)
    # what grows
    for x, y in rng.integers((0, 6), (W, H - 4), (16000, 2)):
        if at('sea', x, y) or at('river', x, y) < 25 or at('road', x, y) < 9 or at('mesa', x, y) > .02: continue
        green = at('land', x, y) < .5; oasis = min(np.hypot(x - 500, 2 * y - 1440) / 62, np.hypot(x - 905, 2 * y - 940) / 36)
        if green and at('cone', x, y) < .14 and not at('far', x, y):
            if at('n2', x, y) > .47 - .1 * at('n1', x, y) and free(x, y, 3): s.add(y, tree, int(x), int(y), int(rng.integers(9)))
        elif not green and .45 < oasis < 1.15 and free(x, y, 1): s.add(y, palm, int(x), int(y)); keep(x, y, 2)
        elif not green and rng.random() < .035 and free(x, y, 4): s.add(y, *((palm, int(x), int(y)) if rng.random() < .3 else (rock, int(x), int(y), int(rng.integers(3)))))
        elif at('far', x, y) and rng.random() < .05: s.add(y, palm, int(x), int(y))
    return s.flush(), s.top
def rgb(a, k=1): return Image.fromarray(np.repeat(np.repeat(RGB[a], 3 * k, 0), 2 * k, 1))
