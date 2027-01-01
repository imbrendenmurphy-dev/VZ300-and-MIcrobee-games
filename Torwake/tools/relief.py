"""The land in the round, for the flights: how high each place is (the sleeper as tools/paint.py has it, the woods, the cliffs, the rolling of the ground), its colours near and from afar, and the way the camera goes.
   -> build/relief.npz (heights, in units), build/relief_A.bin (for tools/easel/Flight.cs)"""
import numpy as np, os, hashlib, functools
FILE = 'build/relief.npz'
def key(): return hashlib.md5(b''.join(open(f, 'rb').read() for f in ('build/land.npz', 'tools/paint.py', 'tools/relief.py'))).hexdigest()
def blur(q, r, n=2):
    for _ in range(n):
        for ax in (0, 1): c = np.cumsum(np.pad(q, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], 'edge'), ax); n_ = q.shape[ax]; q = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n_), ax) - np.take(c, np.arange(0, n_), ax)) / (2 * r + 1)).astype(np.float32)
    return q
def make():
    if os.path.exists(FILE) and str(np.load(FILE)['key']) == key(): return
    import paint as P; z = np.load('build/land.npz'); H = []
    for a in range(4):
        P.AGE = a; on, q = P.sleeper(a & 1); q = np.clip(q, 0, None) * on; img, sol = z['img'][a], np.repeat(np.repeat(z['sol'][a], 4, 0), 4, 1); wet = blur((img == (2 if a in (0, 2) else 1)).astype(np.float32), 5) > .55; cl, up = P.cliffs(); reg = P.region()
        roll = np.zeros((P.H, P.W), np.float32)
        for s, k in ((150, 34), (64, 14)): roll += k * P.noise(s, s * .66, 500 + s)
        roll += blur((reg == 5).astype(np.float32), 30) * 90 * (.3 + P.noise(70, 46, 511)); roll *= 1 - blur(blur(wet.astype(np.float32), 9) > .08, 14); body = blur(on.astype(np.float32), 9)
        h = roll * (1 - body); g = blur(q.astype(np.float32), 2) * 4.3
        h = h + (g if a < 3 else -.55 * g); wood = blur((sol & ~wet & ~cl).astype(np.float32), 3, 1) * (26 if a in (0, 2) else 12) * (.6 + .8 * P.noise(5, 4, 512)); s_ = blur(h.astype(np.float32), 5, 1); h += wood + blur(cl.astype(np.float32), 2, 1) * 42; h[wet & (h < 40)] = 0; H.append(h.astype(np.float32))
        one = lambda c: np.eye(4, dtype=np.uint8)[c] * np.uint8(255); i, f = one(img), one(z['far'][a]); half = lambda c: (c.reshape(c.shape[0] // 2, 2, c.shape[1] // 2, 2, 4).astype(np.uint16).sum((1, 3)) // 4).astype(np.uint8); o = [h.astype('<f4').tobytes(), s_.astype('<f4').tobytes(), i.tobytes()]        # the second: without the trees, for the light on what is far away
        for k in range(1, 7): i, f = half(i), half(f); w = (0, .1, .5, 1, 1, 1, 1)[k]; o.append((i * (1 - w) + f * w).astype(np.uint8).tobytes())
        open('build/relief_%d.bin' % a, 'wb').write(b''.join(o))
    open(FILE + '.key', 'w').write(key()); np.savez_compressed(FILE, h=np.array([h[::2, ::2] for h in H]).astype(np.float16), key=key()); print('relief made', flush=True)
@functools.lru_cache(4)
def heights(a): return np.load(FILE)['h'][a].astype(np.float32)
def at(a, x, y): h = heights(a); return float(h[int(np.clip(y / 2, 0, 511)), int(np.clip(x / 2, 0, 1023))])
