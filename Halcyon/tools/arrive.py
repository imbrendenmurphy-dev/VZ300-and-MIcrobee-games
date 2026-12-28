"""Coming in to an island: a short film for each of the 25, by day and by night, from the south, out of the same maps of heights as the views from the sea (isles.py); here with the ground in its proper
perspective, so that the beach comes down to meet us.   py tools/arrive.py [KEY ...] -> build/look_arrive.png"""
import numpy as np, math, random, functools
import scenes as S, isles as IS, world as WO
from scenes import A, M, ell, rim, line, xx, yy, TX, CHK, dot, G, Y, B, R, ease, put, sheet
WEST = (); FAR = dict(whistle=60, perpetua=70, cinder=60, tooth=50, salt=30, whale=60, tamber=20, sieve=60)
N = 80; HZ, CAM = 25, 6.; FROM = 235.          # pictures; the horizon; how high the eye is; how far from the middle of the island at first
@functools.lru_cache(4)
def land(k):
    h, mat, lights = IS.ISLES[k][1]()
    if WO.PLACES[k][0] not in WEST: h, mat, lights = np.rot90(h).copy(), np.rot90(mat).copy(), [(y, -x, t, w) for x, y, t, w in lights]      # from the south
    dy, dx = np.gradient(h, IS.SPAN * 2 / IS.N); ln = np.sqrt(dx * dx + dy * dy + 1); shore = (h > .8).any(0); x0 = IS.gx[0][shore.argmax()]
    return h, mat, (-dx * IS.LIGHT[0] - dy * IS.LIGHT[1] + IS.LIGHT[2]) / ln, lights, x0
def island(k, d):
    """dots (255: nothing of it) of island k d from its middle"""
    h, mat, lum, lights, x0 = land(k); I = np.full((64, 128), 255, np.uint8); c = np.arange(128); todo = sorted(lights, key=lambda l: -l[0])
    for x in np.arange(IS.SPAN - 1, -IS.SPAN, -.8):                                    # from the far side to this one
        D = d + x
        if D < 14: break
        while todo and todo[0][0] > x:                                                  # a lighthouse
            lx, ly, top, w = todo.pop(0); D2 = d + lx; sx = 64 - ly * IS.FX / D2; y1 = HZ + IS.FY * CAM / D2; y0 = HZ + IS.FY * (CAM - top) / D2; w2 = max(1.5, w * IS.FX / D2); m = (np.abs(xx - sx) < w2 * (.7 + .3 * (yy - y0) / max(1, y1 - y0))) & (yy >= y0) & (yy <= y1); f = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
            I[m] = np.where((f * 7).astype(int) % 2 == 1, 3, 0)[m]; I[m & (xx > sx + w2 * .35)] = 2; I[m & (f < .1)] = 2; I[m & (f < .1) & (np.abs(xx - sx) < 1.1)] = 0
        i = min(IS.N - 1, int((x / IS.SPAN + 1) * IS.N / 2)); wy = -(c + .5 - 64) * D / IS.FX; j = np.floor((wy / IS.SPAN + 1) * IS.N / 2).astype(int); ok = (j >= 0) & (j < IS.N); j = j.clip(0, IS.N - 1); H = np.where(ok, h[j, i], 0); hit = H > .8
        if not hit.any(): continue
        y0 = HZ + IS.FY * (CAM - H) / D; y1 = HZ + IS.FY * CAM / D; m = hit[None] & (yy >= np.floor(y0)[None]) & (yy <= y1); T = TX; q = mat[j, i]; l = lum[j, i][None]; q = np.broadcast_to(q, (64, 128)); lit = (l > .42) | (l > .10) & (T < .3); col = np.where(lit, 1, 2)
        col = np.where((q == IS.ROCK) & (l > .72), 0, col); col = np.where((q == IS.GRASS) & (l > .80) & (T < .35), 0, col); col = np.where((q == IS.TREE) & (l > .75), 0, col); col = np.where(q == IS.SAND, 3, col); col = np.where((q == IS.WHITE) | (q == IS.WALL), np.where(lit, 0, 2), col); col = np.where(q == IS.ROOF, 3, col); I[m] = col[m]
    m = I != 255; e = rim(m) & (yy < 63); up = e & ~(np.roll(m, -1, 0) & False) & (np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)); foot = np.roll(m, 1, 0) & ~m & (yy > HZ); foot2 = np.roll(foot, 1, 0) & ~m; I[up] = 2; I[foot] = 0; I[foot2 & CHK] = 0; return I
def film(k, night, lit, f, n):
    t = ease(.12 + .88 * f / 66) if f < 66 else 1; t = (t - ease(.12)) / (1 - ease(.12)); x0 = land(k)[4]; end = max(-x0 + 74, 140) + FAR.get(WO.PLACES[k][0], 0); d0 = max(FROM, end + 55); d = d0 + (end - d0) * t; I = np.zeros((64, 128), np.uint8); I[:HZ] = S._sky(night)[:, 40:168]; W = 1; I[HZ:] = W; r = random.Random(3 + k)
    for i in range(34):                                                                 # the sea comes towards us, slower and slower
        v = (r.random() + t * 1.1 + f * .002) % 1; j = HZ + 2 + v * v * 31; x = 64 + r.uniform(-90, 90) * (.4 + v); w = 2 + v * 9; line(I, x, j, x + w, j, 0); v > .3 and line(I, x + 2, j + 1, x + w * .8, j + 1, 2)
    if night: I = np.where(yy < HZ, I, np.array([0, 2, 2, 3], np.uint8)[I]); put(I, A.moon(), 100 if k else 8, 3)
    q = island(k, d); m = q != 255; land_ = q
    if night: q = np.where(m, np.array([1, 0, 2, 3], np.uint8)[q.clip(0, 3)], q); q = np.where((q == 0) & (yy >= HZ) & (land_ == 0) , 1, q)
    I[m] = q[m]
    if lit:                                                                             # Callow's own, going round
        for lx, ly, top, w in land(k)[3]: D = d + lx; a = f * .11 + 2.2; [S.beam(I, 64 - ly * IS.FX / D, HZ + IS.FY * (CAM - top * .97) / D, a + z, 120, .12) for z in (0, math.pi)]
    for i in range(4):                                                                  # gulls; by night they sleep
        if not night: a = f * (.05 + i * .006) + i * 2.1 + k; x, y = 64 + math.cos(a) * (22 + i * 9), 8 + math.sin(a) * 4 + i % 3; M.art(I, "2...2 02.20 ..2.." if math.sin(f * .6 + i) > 0 else "..2.. 02.20 2...2", x, y, {'2': 2, '0': 0})
    g = f - 60; dy = int(round(1.2 * math.sin(f * .3)))
    for L in ((A.wake(f >> 1 & 1),) if f < 62 else ()) + ((A.sail(0, 0, f < 30),) if g < 0 else ()) + (A.hull(0),): sheet(I, L, night, dy)
    if g >= 0: c = S.NP if night else np.arange(4); line(I, 65, 20, 65, 39, int(c[2]), 2); M.art(I, "33333333 .333333.", 62, 36 + min(4, g // 2), {'3': int(c[0])})      # the sail comes down
    I[56] = Y if night else 0; I[57:] = 2; s = WO.PLACES[k][1]; f > 14 and M.say(I, s[:(f - 14) // 2], 64 - len(s) * 2, 58, Y if night else 0); return I, 0 if night else 1
P = [p[0] for p in WO.PLACES]
FILMS = [(v + p, functools.partial(film, k, v == 'n_', False), N) for v in ('d_', 'n_') for k, p in enumerate(P)] + [('n_home', functools.partial(film, 0, True, True), N)]
if __name__ == '__main__':
    import sys; from PIL import Image
    D = {n: f for n, f, _ in FILMS}; ns = sys.argv[1:] or ['d_' + p for p in P]; PAL = {0: [(58, 214, 0), (190, 225, 0), (75, 55, 180), (150, 50, 50)], 1: [(195, 200, 175), (65, 173, 115), (200, 75, 240), (212, 127, 0)]}; fs = (0, 36, 79); per = 2 if len(ns) > 6 else 1
    o = Image.new('RGB', (per * 3 * 260, -(-len(ns) // per) * 196))
    for i, n in enumerate(ns):
        for j, f in enumerate(fs): I, c = D[n](f, N); o.paste(Image.fromarray(np.array(PAL[c], np.uint8)[I]).resize((256, 192), 0), ((i % per * 3 + j) * 260, i // per * 196))
    o.save('build/look_arrive.png')
