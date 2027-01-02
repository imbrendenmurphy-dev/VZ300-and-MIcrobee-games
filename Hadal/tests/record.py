"""Films the game itself for the pieces shown at the title: the bot flies, and every picture shown is kept.
py tests/record.py fly MILE [high|low]  -> build/fly_M.npz, all of a mile;   py tests/record.py cut  -> tools/demo.npz, the pieces chosen in CUTS.  Then build again."""
import sys, os, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
CUTS = [(1, 'e', 60), (2, '1', 70), (3, 'e', 60), (4, 'h', 60), (5, 'i', 60), (6, 'h', 60)]  # mile, film, its picture the piece begins with
if sys.argv[1] == 'fly':
    m = int(sys.argv[2]); way = sys.argv[3] if len(sys.argv) > 3 else 'high'; src = open('tests/bot.py').read(); K = []; f = 'build/t/fly%d.bin' % m
    def filmed(do, SYM, p, v, o):
        do('until queue 60', 'dump ' + f); d = open(f, 'rb').read(); a = d[SYM['bufat']] | d[SYM['bufat'] + 1] << 8; b = np.frombuffer(d[a:a + 1792], np.uint8).reshape(56, 32); img = np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], -1).reshape(56, 128); K.append((img, p, d[SYM['css']] >> 4, bytes(d[SYM['score']:SYM['score'] + 3]), d[SYM['bhit']], d[SYM['hits']], d[SYM['cool']]))
    src = src.replace("    do(*['down ' + q for q in k - held], *['up ' + q for q in held - k], 'until move 40', 'until picture 2500')", "    do(*['down ' + q for q in k - held], *['up ' + q for q in held - k], 'until move 40'); filmed(do, SYM, p, v, o); do('until picture 2500')"); assert 'filmed(do, SYM' in src
    sys.argv = ['tests/bot.py', 'R%d' % m, 'good', str(m), way]; os.environ['EVERY'] = '9999'; exec(compile(src.replace("os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))", 'pass'), 'bot', 'exec'), dict(globals(), __file__=os.path.abspath('tests/bot.py')))
    np.savez_compressed('build/fly_%d.npz' % m, img=np.stack([k[0] for k in K]).astype(np.uint8), cu=np.array([k[1] for k in K]), css=np.array([k[2] for k in K]), score=np.array([int(k[3][::-1].hex()) for k in K]), bhit=np.array([k[4] for k in K]), hits=np.array([k[5] for k in K]), cool=np.array([k[6] for k in K])); print('kept', len(K))
else:
    import script as Sc, cine; out = {}; fx = 'SHOT HIT GONE HURT BOOM SPIT SNAP WARN START GLANCE BEAT POD PING BHIT'.split(); P = cine.DEMOP
    for n in (1, 2, 3):
        I, C, S, X = [], [], [], []
        for m, c, t in CUTS[2 * n - 2:2 * n]:
            z = np.load('build/fly_%d.npz' % m); at = np.nonzero(z['cu'] == Sc.AT[m - 1, c] + t)[0][0]; r = slice(at, at + P); assert len(z['cu'][r]) == P; I.append(z['img'][r]); C.append(z['css'][r]); S += ['%d|%s|%d' % Sc.WHERE[q] for q in z['cu'][r]]
            sc, h, b = z['score'][r], z['hits'][r], z['bhit'][r]; w = z['cool'][r]; X += [0] + [fx.index('HURT') + 1 if h[i] > h[i - 1] else fx.index('BHIT') + 1 if b[i] > b[i - 1] else fx.index('GONE') + 1 if sc[i] > sc[i - 1] else fx.index('SHOT') + 1 if w[i] > w[i - 1] else 0 for i in range(1, P)]
        out.update({'img%d' % n: np.concatenate(I), 'css%d' % n: np.concatenate(C), 'src%d' % n: np.array(S), 'sfx%d' % n: np.array(X, np.uint8)})
    np.savez_compressed('tools/demo.npz', **out); print('tools/demo.npz', {k: v.shape for k, v in out.items()})
