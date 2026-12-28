"""The whole world from the top of the lamp: a sheet of 384 x 208 dots with every island on it, six times smaller than one walks on them, by day and by night;
and the way up: 40 pictures, from the lamp on Callow until all of it is there.   py tools/lookout.py -> build/look_world.png"""
import numpy as np, os, sys, random, math, pickle, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land as L, areas as AR, world as WO
from land import G, Y, B, R
SW, SH, CUT, ZN, K = 384, 208, 170, 40, 6               # CUT: so many rows are in the second upper bank
SPOT = [(round((x - WO.MID) / 1200 * 70 + SW / 2) // 4 * 4, round(SH / 2 - (y - WO.MID) / 1200 * 37)) for x, y in WO.AT]      # the middle of each on it
CENT = (128, 112)
def small(I, land, k=K, dark=False):
    """k times smaller: what there is most of, but thin red and yellow things count for more"""
    h, w = I.shape[0] // k * k, I.shape[1] // k * k; f = lambda m: m[:h, :w].reshape(h // k, k, w // k, k).mean((1, 3)); m = f(land) > .45; q = np.stack([f((I == c) & land) * v for c, v in ((G, 1.), (Y, 1.05), (B, .8), (R, 1.35))]); return np.where(m, q.argmax(0), 255).astype(np.uint8)
def cloud():
    """48 x 36: what lies over a place nobody has found (255 clear)"""
    x, y = np.meshgrid(np.arange(48), np.arange(36)); a = np.full((36, 48), 255, np.uint8); m = np.zeros(a.shape, bool); C = ((12, 12, 11), (26, 9, 12), (37, 14, 10), (14, 24, 12), (30, 24, 13), (40, 23, 8))
    for cx, cy, r in C: m |= ((x - cx) / r) ** 2 + ((y - cy) / (r * .8)) ** 2 < 1
    a[m] = Y
    for cx, cy, r in C: d = np.hypot(x - cx, (y - cy) * 1.25); a[m & (np.abs(d - r * .6) < .7) & (y > cy + 1)] = B
    e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a[e] = B; return a
def isle(k): p = AR.BY[WO.PLACES[k][0]].painting(1); return p, small(p.I, ~p.deep)
def sheet(isles):
    """-> the sheet by day, by night, and where on it there is land"""
    r = random.Random(3); S = np.full((SH, SW), B, np.uint8); land = np.zeros((SH, SW), bool)
    for i in range(620): x, y, q = r.randint(0, SW - 6), r.randint(0, SH - 1), r.randint(1, 4); S[y, x:x + q] = G if i % 6 else Y
    N = np.where(S == Y, G, S).astype(np.uint8); X, YY = np.meshgrid(np.arange(SW), np.arange(SH)); N[(N == G) & ((X + YY) % 2 == 0)] = B
    for k, a in enumerate(isles):
        h, w = a.shape; x, y = SPOT[k][0] - CENT[0] // K, SPOT[k][1] - CENT[1] // K; m = a != 255; pad = np.zeros((h + 4, w + 4), bool); pad[2:-2, 2:-2] = m; out = np.zeros_like(pad)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)): out |= np.roll(np.roll(pad, dx, 1), dy, 0)
        out &= ~pad; t = slice(max(0, y - 2), y + h + 2), slice(x - 2, x + w + 2); c = slice(max(0, 2 - y), None); S[t][out[c][:S[t].shape[0]]] = G; N[t][out[c][:S[t].shape[0]] & ((np.indices(S[t].shape).sum(0)) % 2 == 0)] = G
        yy, xx = np.nonzero(m); v = a[yy, xx]; ok = (yy + y >= 0) & (yy + y < SH) & (xx + x < SW); yy, xx, v = yy[ok] + y, xx[ok] + x, v[ok]; S[yy, xx] = v; N[yy, xx] = np.where((yy + xx) % 2 == 0, B, v); land[yy, xx] = True
    return S, N, land
def home():
    """where the view stands when one is up: its left, its top"""
    x, y = SPOT[0]; return min(max(0, x - 64) // 4 * 4, SW - 128), min(max(0, y - 28) // 2 * 2, SH - 56)
def stamp(S, dark, keep=(0,)):
    S = S.copy(); c = cloud()
    for k, (x, y) in enumerate(SPOT):
        if k in keep: continue
        t = S[max(0, y - 18):y + 18, x - 24:x + 24]; q = c[max(0, 18 - y):][:t.shape[0]]; t[q != 255] = q[q != 255]
    return S
def zoom(S, p, dark):
    """-> ZN pictures of 128 x 56"""
    hx, hy = home(); I = (L.night(p) if dark else p).I; land = ~p.deep; T = stamp(S, dark); ox, oy = SPOT[0][0] - CENT[0] / K, SPOT[0][1] - CENT[1] / K; c0 = np.array([ox + 146 / K, oy + 34 / K]); c1 = np.array([hx + 64, hy + 28.]); out = []
    for f in range(ZN):
        t = f / (ZN - 1); t = t * t * (3 - 2 * t); s = K ** t; c = c0 + (c1 - c0) * (s - 1) / (K - 1); V = np.zeros((4, 56, 128)); n = 4
        for a in range(n):
            for b in range(n):
                j, i = np.meshgrid(np.arange(56), np.arange(128), indexing='ij'); x = c[0] + (i - 64 + (a + .5) / n) * s / K; y = c[1] + (j - 28 + (b + .5) / n) * s / K; u = np.floor((x - ox) * K).astype(int); v = np.floor((y - oy) * K).astype(int); ok = (u >= 0) & (u < 256) & (v >= 0) & (v < 224); q = np.where(ok, I[v.clip(0, 223), u.clip(0, 255)], 9); on = ok & land[v.clip(0, 223), u.clip(0, 255)]; far = T[np.floor(y).astype(int).clip(0, SH - 1), np.floor(x).astype(int).clip(0, SW - 1)]
                q = np.where(on | (ok & (s < 1.8)), q, far)
                for col, w in ((G, 1.), (Y, 1.05), (B, .9), (R, 1.35)): V[col] += (q == col) * w
        out.append(T[hy:hy + 56, hx:hx + 128].copy() if f == ZN - 1 else V.argmax(0).astype(np.uint8))
    return out
def everything():
    """-> (sheets day and night: 20K each as the card has them, 80 zoom pictures of 2K).  Kept as long as the paintings stay the same"""
    got = [isle(k) for k in range(len(WO.PLACES))]; key = zlib.crc32(open(os.path.abspath(__file__), 'rb').read() + repr(SPOT).encode() + b''.join(a.tobytes() for _, a in got) + got[0][0].I.tobytes())
    try: q, r = pickle.load(open('build/world.pkl', 'rb')); assert q == key; return r
    except Exception: pass
    S, N, _ = sheet([a for _, a in got]); pack = lambda I: L.A.pack(I).tobytes(); sh = b''.join(pack(q[:CUT]).ljust(16384, b'\0') + pack(q[CUT:]).ljust(4096, b'\0') for q in (S, N)); z = b''.join(pack(i).ljust(2048, b'\0') for q, d in ((S, False), (N, True)) for i in zoom(q, got[0][0], d)); r = sh, z, S, N; pickle.dump((key, r), open('build/world.pkl', 'wb')); return r
if __name__ == '__main__':
    from PIL import Image
    sh, z, S, N = everything(); Image.fromarray(np.concatenate([L.sheet(stamp(S, False, range(0, 25, 2))), L.sheet(N)])).save('build/look_world.png')
    zz = zoom(S, isle(0)[0], False); Image.fromarray(np.concatenate([np.concatenate([L.sheet(zz[i]) for i in r], 1) for r in ((0, 8, 14, 18), (22, 26, 32, 39))])).save('build/look_zoom.png')
