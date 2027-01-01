"""Does the water move, and nothing but the water?  In each place that has any, somebody swims about; every picture is held against the painting before anybody is drawn on it.   py tests/water.py [place]
Whatever differs must lie in water, or be a crest just above a surface.  -> build/water.png"""
import sys, subprocess, random; sys.path.insert(0, 'tests'); from ride import *
from PIL import Image
S = [((0, 150, 86), 'R'), ((0, 40, 88), 'L'), ((1, 30, 92), 'R'), ((2, 104, 44), 'L'), ((2, 100, 66), 'R'), ((2, 164, 90), 'L'), ((2, 226, 44), 'R'), ((2, 12, 90), 'R'), ((4, 118, 90), 'R'), ((5, 210, 92), 'L')]
def one(n):
    (r, x, y), way = S[n]; z = VZ([], 'w%d' % n); q = REG[r]; z.begin((r, x, y), 1 << r, 1023, tuple((r, i) for i in range(len(q.walls))), (), tuple((r, i) for i in range(len(q.items)))); z.many(['poke ents+%d 0' % (i * 10) for i in range(24)]); R = random.Random(n)
    v = np.load('build/ark%d.npz' % r); t = v['img1'].copy(); c = v['cell1'].copy()
    for i in range(len(q.walls)):
        for a, k in ((t, 'img1'), (c, 'cell1')): m = v['%s_%d' % (k, i)] != v[k]; a[m] = v['%s_%d' % (k, i)][m]
    wet = np.kron(np.isin(c, (WATER, FLOWR, FLOWL)), np.ones((4, 4), bool)); ok = wet | np.vstack([wet[1:], wet[-1:]]); bad = moved = far = 0; seen = set(); z('tmark nfields')
    for t_ in range(90):
        z.pic({'L': L, 'R': R_}[way] * (t_ % 40 < 22) | J * (R.random() < .2) | U * (R.random() < .3)); z('until people 10'); m = np.array([int(a, 16) for a in z('peek $6000 1792').split(':', 1)[1].replace(':', ' ').split() if len(a) == 2], np.uint8).reshape(56, 32)
        a, b = z.peek('camx', 4)[::2], z.peek('camx', 4)[1::2]; X, Y = a[0] | b[0] << 8, a[1] | b[1] << 8; p = np.stack([m >> 6, m >> 4 & 3, m >> 2 & 3, m & 3], -1).reshape(56, 128); d = p != t[Y:Y + 56, X:X + 128]
        bad += int((d & ~ok[Y:Y + 56, X:X + 128]).sum()); moved += int(d.sum()); seen.add(d.tobytes())
        w_ = d & ~ok[Y:Y + 56, X:X + 128]; hx, hy = z.st['hx'] - X, z.st['hy'] - Y
        if w_.any(): far += int((w_ & ((np.abs(np.arange(128) - hx) > 24) | (np.abs(np.arange(56)[:, None] - hy + 7) > 8))).sum())
        if t_ in (30, 34, 38, 42, 46, 50): z('until pres 10'); z('until play.ctl 10'); z.shot(str(t_))
    print('%-13s at %3d, %2d: %5d dots changed, %3d different pictures, at the edge of our own rings %d, WRONG %d | %s | %s' % (NAMES[r], x, y, moved, len(seen), bad - far, far, z('tstats').splitlines()[0], z('sdhits').strip()[:60]))
if __name__ == '__main__':
    if len(sys.argv) > 1: one(int(sys.argv[1])); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(5) as ex: [print(o.stdout.strip()[-600:]) for o in ex.map(lambda i: subprocess.run([sys.executable, 'tests/water.py', str(i)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), range(len(S)))]
    G = [[Image.open('build/t/w%d_%d.png' % (n, k)).convert('RGB') for k in (30, 34, 38, 42, 46, 50) if os.path.exists('build/t/w%d_%d.png' % (n, k))] for n in range(len(S))]; w, h = G[0][0].size; w //= 2; h //= 2; o = Image.new('RGB', (w * 6, h * len(S)))
    for j, g in enumerate(G):
        for i, a in enumerate(g): o.paste(a.resize((w, h), 0), (i * w, j * h))
    o.save('build/water.png')
