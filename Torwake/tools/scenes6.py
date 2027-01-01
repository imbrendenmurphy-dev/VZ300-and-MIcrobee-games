"""The four flights over the land, one in each age, shown between the films when nobody plays.  The camera is a real one over the painted land (build/land.npz): it looks at a place x, y (the land's own dots), from so far that
a dot of the screen there is s dots of the land, turned to heading h (degrees, 0 north) and tilted p (90 straight down, 20 along the ground).  The sky has the other set of colours: eight in all."""
from brush import *
import sprites as S, paint as P
FX = 230.
def curve(keys, f):
    """smoothly through the keys (picture, value ...)"""
    K = np.array(keys, float); t = K[:, 0]; Y_ = K[:, 1:].copy(); Y_[:, 2] = np.log(Y_[:, 2]); m = np.zeros_like(Y_); d = np.diff(Y_, axis=0) / np.diff(t)[:, None]; m[1:-1] = np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(abs(d[1:] + d[:-1]) < 1e-9, 1, d[1:] + d[:-1]), 0); m[1:-1, :2] = ((d[1:] + d[:-1]) / 2)[:, :2]
    i = int(np.clip(np.searchsorted(t, f, 'right') - 1, 0, len(t) - 2)); h = t[i + 1] - t[i]; u = clamp((f - t[i]) / h); v = Y_[i] * (2 * u ** 3 - 3 * u * u + 1) + m[i] * h * (u ** 3 - 2 * u * u + u) + Y_[i + 1] * (3 * u * u - 2 * u ** 3) + m[i + 1] * h * (u ** 3 - u * u); v[2] = math.exp(v[2]); return v
class Cam:
    def __init__(c, x, y, s, h, p):
        h, p = math.radians(h), math.radians(p); c.f = np.array([math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), -math.sin(p)]); c.r = np.array([math.cos(h), -math.sin(h), 0]); c.u = np.array([math.sin(h) * math.sin(p), math.cos(h) * math.sin(p), math.cos(p)]); c.o = np.array([x * 2., -y * 3., 0]) - c.f * s * FX
    def at(c, x, y, z=None):
        """a place of the land -> units on the screen, and how large a dot is there; None behind us"""
        import relief as RL; z = RL.at(c.a, x, y) * c.k if z is None else z; q = np.array([x * 2., -y * 3., z]) - c.o; w = q @ c.f; return None if w < 20 else (128 + q @ c.r / w * FX, 90 - q @ c.u / w * FX, w / FX)
AGE_OF = dict(green=0, grey=1, crown=2, gone=3); _way = {}
def upright(p): return ease((80 - p) / 24.)
def relief(p): return .22 + .78 * ease((84 - p) / 34.)
def way(name):
    """the camera for each picture of a flight, lifted wherever the land would come too near"""
    if name not in _way:
        import relief as RL; a = AGE_OF[name]; K = globals()[name.upper() + '_']; V_ = [curve(K, f) for f in range(480)]; C_ = [Cam(*v) for v in V_]; need = []
        for v, c in zip(V_, C_):
            q = [c.o[:2] + d * (c.f[:2] * math.cos(t) + c.r[:2] * math.sin(t)) for d in (0, 110, 220, 330) for t in ((-.5, 0, .5) if d else (0,))]; need.append(max(0, max(RL.at(a, x / 2, -y / 3) for x, y in q) * relief(v[4]) + 42 - c.o[2]))
        n = np.pad(np.array(need), 40, 'edge'); n = np.array([n[i:i + 41].max() for i in range(len(n) - 40)]); k = np.exp(-(np.arange(-20, 21) / 9.) ** 2); n = np.convolve(n, k / k.sum(), 'valid')
        for i, c in enumerate(C_):
            o = c.o + np.array([0, 0, n[i]]); x, y, s, h, p = V_[i]; c = C_[i] = Cam(x, y, s, h, p - 9 * ease((34 - p) / 14.)); c.o, c.a, c.k = o, a, relief(p)        # low over the land it looks up a little: more sky
        _way[name] = V_, C_
    return _way[name]
def ways(out='build/ink/way_%s.bin'):
    """for tools/easel/Flight.cs"""
    import relief as RL, os; RL.make(); os.makedirs('build/ink', exist_ok=True)
    for name in AGE_OF: V_, C_ = way(name); np.array([[*c.o, *c.f, *c.r, *c.u, c.k, upright(v[4]), v[3], v[4]] for v, c in zip(V_, C_)], '<f4').tofile(out % name)
def view(name, f):
    import easel; I, c, _ = easel.get('Fly' + name.capitalize(), f); return I, c, way(name)[1][f]
def spr(I, rows, x, y, flip=False, k=None):
    """a drawing by its middle"""
    art(I, rows, int(round(x)) - len(rows[0]) // 2, int(round(y)) - len(rows) // 2, k or dict(G=G, Y=Y, B=B, R=R), flip)
def shadow(I, x, y, r):
    m = (((X - x) / r) ** 2 + ((V - y) / (r * .45)) ** 2 < 1) & (((np.arange(W) + np.arange(H)[:, None]) & 1) == 0); I[m] = B
BIRD = [S.BIRD1, S.BIRD2, S.BIRD2, S.BIRD1]
WREN = dict(G=Y, Y=R, B=B, R=Y)                                                         # (yellow wings: over the green they show)
def bird(I, f, x, y, z=9., k=WREN):
    """the big bird with us on its back, seen from above; its shadow goes over the land"""
    shadow(I, x * 2 + z * 2.2, y * 3 + z * 3.2, 13); g = (f // 4) % 6; spr(I, S.BIRD2 if g in (1, 2) else S.BIRD1, x, y + (g in (1, 2)), k=k)
def flock(I, f, pts, c=B):
    for i, (x, y) in enumerate(pts):
        g = ((f + i * 3) // 4) % 2; [dot(I, x + dx, y + dy, c) for dx, dy in (((-3, -1), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -1)) if g else ((-3, 1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 1)))]
LOGO = S.logo()
def name(I, c, f, n, up=112):
    """the game's name for the first seconds and the last; and what to press.  The rows behind it keep the land's colours"""
    y = 4 - 26 * ease((f - up) / 22.) + 26 * ease((f - (n - 92)) / 22.)
    if y > -18:
        art(I, LOGO, 16, int(round(y)), dict(Y=Y, R=R, B=B))
def press(I, f, bg=B, c=Y):
    if f % 32 < 18: I[54:64, 38:90] = bg; s = 'PRESS FIRE'; [dot(I, 45 + 4 * i + k, 57 + j, c) for i, ch in enumerate(s) for j, d in enumerate(F[ch]) for k in range(3) if int(d) >> (2 - k) & 1]
def finish(I, c, f, n, words, at):
    name(I, c, f, n); (f < 112 or f > n - 92) and press(I, f, *((B, Y) if c[60] == 0 else (B, G)))
    if at <= f < at + 74: say(I, words, f - at, Y if c[60] == 0 else G, B)
    if f > n - 13:                                                                       # to dark blue, with the panel's line: what stands there while the next film is fetched
        J = np.full((H, W), B, np.uint8); J[56] = Y; I = np.where(TX < (f - n + 13) / 11., J, I)
        if f > n - 3: c = np.zeros(64, np.uint8)
    return I, c
def fade_in(I, f, c=B):
    if f < 9: I[TX > (f + 1) / 10.] = c
# ================================================================ the Green Age: from our own door, on the bird, to the face in the hills
GREEN_ = [(0, 206, 684, .5, 0, 90), (55, 210, 688, .62, 0, 88), (118, 240, 660, 3.4, 14, 66), (165, 420, 520, 2.0, 52, 26), (215, 720, 420, 1.5, 78, 13), (285, 1080, 372, 1.5, 84, 11), (335, 1370, 372, 2.2, 52, 20), (385, 1550, 344, 4.0, 6, 74), (430, 1560, 330, 3.4, 0, 90), (480, 1560, 318, 1.7, 0, 90)]
def green(f, n):
    I, c, cam = view('green', f); q = cam.at(212, 701)
    if q and f < 100:
        if q[2] < 1.5 and f < 62: spr(I, S.HERO[0 if f % 40 < 34 else 1], q[0] / 2, q[1] / 3 - 6)
    if f > 34: t = ease((f - 34) / 26.); u = ease((f - 62) / 40.); hx, hy = (q[0] / 2, q[1] / 3 - 8) if q and f < 100 else (64, 38); bird(I, f, lerp(lerp(140, hx, t), 64 + 9 * math.sin(f * .05), u), lerp(lerp(-6, hy, t), 40 + 3 * math.sin(f * .083), u), 2 + 9 * u)
    fade_in(I, f); return finish(I, c, f, n, 'THE GREEN AGE: IT SLEEPS.', 250)
# ================================================================ the Grey Age: low over the dead wood and the dry river, up the neck, and into its eye
GREY_ = [(0, 462, 722, .9, -24, 90), (50, 462, 716, 1.8, -8, 78), (115, 420, 600, 4.0, 20, 50), (160, 520, 440, 1.7, 58, 18), (215, 860, 410, 1.4, 86, 11), (275, 1230, 470, 1.6, 74, 13), (325, 1500, 480, 2.3, 22, 30), (375, 1560, 345, 3.6, 0, 80), (420, 1562, 330, 2.6, 0, 90), (446, 1600, 328, 1.5, 0, 90), (480, 1630, 327, .10, 0, 90)]
def grey(f, n):
    p = curve(GREY_, f)[4]; I, c, cam = view('grey', f)
    for i, e in enumerate(P.EYES):                                                       # the two of them follow us; in the end they have us
        q = cam.at(e[0] + 13 * math.cos(f * .06) * (1 - ease((f - 392) / 8.)), e[1] + 3 * (1 - ease((f - 392) / 8.)))
        if q and f > 285: r = 21 / q[2]; flat = max(.35, math.sin(math.radians(p))) * 1.05; k_ = disc(q[0], q[1], r, r * flat); I[k_] = B; I[disc(q[0] - r * .35, q[1] - r * .4 * flat, r * .26, r * .26 * flat) & k_] = G
    if 60 < f < 300: flock(I, f, [(64 + 40 * math.sin(f * .021 + i * 1.9) + 6 * i, 30 + 9 * math.sin(f * .034 + i * 2.4)) for i in range(5)])
    fade_in(I, f); return finish(I, c, f, n, 'THE GREY AGE: IT IS AWAKE.', 235)
# ================================================================ the Crown Age: once round the castle, down the king's road, over the bridges, and up until all of it is seen
CROWN_ = [(0, 1592, 800, .62, 0, 90), (45, 1592, 788, 1.1, 14, 66), (95, 1592, 776, 2.2, 38, 42), (140, 1580, 770, 2.0, -20, 34), (190, 1400, 760, 1.6, -84, 16), (240, 1130, 788, 1.3, -90, 11), (300, 760, 760, 1.4, -82, 12), (345, 440, 722, 1.6, -52, 18), (385, 330, 640, 2.6, -14, 44), (455, 1000, 508, 13.4, 0, 90), (480, 1016, 508, 14.2, 0, 90)]
def crown(f, n):
    I, c, cam = view('crown', f)
    if 120 < f < 420: u = ease((f - 120) / 30.); v = ease((f - 380) / 35.); bird(I, f, 64 + 16 * math.sin(f * .062) + 90 * v, 78 - 40 * u + 4 * math.sin(f * .1) - 60 * v)
    fade_in(I, f); return finish(I, c, f, n, "THE CROWN AGE: MEN DIG.", 235)
# ================================================================ the Gone Age: the new island; all of the shape it left; its hand; and the night, where the title begins
GONE_ = [(0, 1962, 988, .7, 10, 90), (50, 1950, 980, 1.0, 2, 82), (125, 1420, 590, 11., -10, 90), (190, 1420, 590, 10., 6, 88), (255, 1868, 850, 1.9, 26, 50), (310, 1868, 812, 1.4, 2, 30), (365, 1800, 640, 1.8, -20, 13), (430, 1650, 480, 2.4, -26, 5.5), (480, 1580, 400, 2.6, -18, 4.6)]
def gone(f, n):
    I, c, cam = view('gone', f)
    if f < 170: flock(I, f, [((f * (.8 + .1 * i) + i * 37) % 150 - 10, 26 + i * 7 + 3 * math.sin(f * .06 + i)) for i in range(4)])
    fade_in(I, f); return finish(I, c, f, n, 'THE GONE AGE: ONLY ITS SHAPE.', 235)
GREEN, GREY, CROWN, GONE = [(green, 480)], [(grey, 480)], [(crown, 480)], [(gone, 480)]
if __name__ == '__main__':
    import sys, time; from PIL import Image; from multiprocessing import Pool
    N = sys.argv[1].split(','); st = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    for nm in N:
        fn = globals()[nm]; fs = list(range(0, 480, st)); t0 = time.time()
        with Pool(6) as p_: o = p_.starmap(fn, [(f, 480) for f in fs])
        A = np.zeros((-(-len(fs) // 6) * 132, 6 * 134, 3), np.uint8)
        for i, (I, c) in enumerate(o): im = np.where(np.broadcast_to(np.asarray(c), 64)[:, None, None] == 1, P.PAL[1][I], P.PAL[0][I]); A[i // 6 * 132:i // 6 * 132 + 128, i % 6 * 134:i % 6 * 134 + 128] = np.repeat(im, 2, 0)
        Image.fromarray(np.repeat(np.repeat(A, 2, 0)[:, :], 3, 1)[::1]).resize((A.shape[1] * 2, int(A.shape[0] * 1.5)), Image.NEAREST).save('build/t/fly_%s.png' % nm); print(nm, '%.0f s' % (time.time() - t0))
