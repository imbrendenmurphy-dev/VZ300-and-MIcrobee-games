"""The films as they are shown with recorded sound (src/reel.asm): the whole screen, a picture every three fields.  They are painted again for those moments
(tools/cine.py, intro.py).   py tools/wide.py [CLIP] [STEP] -> build/wide.png"""
import numpy as np, os, sys, zlib
import cine as C, outs
N = {c: (2 * n + 1) // 3 for c, n in C.CLIPS}                                              # how many pictures
def one(a):
    outs.WIDE = True
    try: return _one(a)
    finally: outs.WIDE = False
def _one(a):
    c, j = a; t = 1.5 * j; L = dict(C.CLIPS)[c] - 1; t = int(t) if c == 'intro' and t >= 799 else t
    if c[:4] in ('demo', 'gone'): r = C.one(c, min(L, int(t)))
    else:
        try: r = C.one(c, min(float(L), t))
        except (TypeError, IndexError): r = C.one(c, min(L, int(t)))
    return r[0], r[2]
def films():
    from concurrent.futures import ProcessPoolExecutor
    f = 'build/f_wide.npz'; src = [q + '.py' for q in 'paint scene cine film ours foes intro reel wide outs story song coast'.split()] + ['demo.npz'] + ['%s%d.py' % (q, k) for q in ('mile', 'more') for k in range(1, 7)]; now = '%08x' % zlib.crc32(b''.join(open('tools/' + q, 'rb').read() for q in src))
    if not os.path.exists(f) or not os.path.exists(f + '.crc') or open(f + '.crc').read() != now:
        with ProcessPoolExecutor(6) as ex: r = list(ex.map(one, [(c, j) for c, _ in C.CLIPS for j in range(N[c])], chunksize=16))
        np.savez_compressed(f, img=np.stack([q[0] for q in r]).astype(np.uint8), css=np.array([q[1] for q in r], np.uint8)); open(f + '.crc', 'w').write(now); print('filmed wide', len(r))
    z = np.load(f); img, css = z['img'], z['css']; out = {}; p = 0
    for c, _ in C.CLIPS: out[c] = img[p:p + N[c]], css[p:p + N[c]]; p += N[c]
    return out
if __name__ == '__main__':
    from PIL import Image
    z = films(); P = [[(0, 210, 0), (200, 200, 0), (70, 50, 180), (160, 40, 40)], [(200, 200, 180), (60, 180, 120), (200, 80, 240), (220, 120, 0)]]; st = int(sys.argv[2]) if len(sys.argv) > 2 else 40; fr = [(z[c][0][j], z[c][1][j]) for c in ([sys.argv[1]] if len(sys.argv) > 1 else N) for j in range(st // 2, N[c], st)]
    S = Image.new('RGB', (8 * 260, (len(fr) + 7) // 8 * 172))
    for i, (a, k) in enumerate(fr): S.paste(Image.fromarray(np.array(P[1 if k else 0], np.uint8)[a]).resize((256, 168), 0), (i % 8 * 260, i // 8 * 172))
    S.save('build/wide.png'); print(S.size, len(fr))
