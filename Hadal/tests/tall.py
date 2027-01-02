"""py tests/tall.py [mile]   Places two screens high: is what is read off the card the film, dot for dot, wherever the camera is, and what belongs to it too?  Goes up and down through the mile, stops at 150 pictures just read, both buffers."""
import subprocess, os, sys, re, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc
from paint import pack
if __name__ == '__main__':
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 1; im = pack(np.load('build/f_tall%d.npz' % M)['img']).astype(np.uint8); BASE = Sc.AT[M - 1, Sc.S.MODS[M - 1].SEGS[0][0]]; L = ['sdsave off', 'sdstrict on', *os.environ.get('CARD', 'sdspc 64|sdlat 6000 500|sdspi 13').split('|'), 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % (M - 1), 'frames 60', 'tap SPACE 4', *(['frames 80', 'tap SPACE 4'] if M < 2 else []), 'until picture 3000']; n = 150
    for i in range(n):
        if i % 20 == 0: L += ['up A', 'down Q'] if i % 40 else ['up Q', 'down A']
        L += ['poke inv 200'] + ['until move 40', 'step 1'] * (1 + i % 3) + ['until move 40', 'dump build/t/tall%d_%d.bin' % (M, i)]
    open('build/t/tall%d.txt' % M, 'w').write('\n'.join(L + ['snow', 'peek errors 1', 'screen build/t/tall%d.png 2' % M]) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/tall%d.txt' % M], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; bad = []; cams = {}; bufs = set()
    for i in range(n):
        d = np.fromfile('build/t/tall%d_%d.bin' % (M, i), np.uint8); w = lambda s: int(d[SY[s]]) | int(d[SY[s] + 1]) << 8; p = w('cu') - BASE; cam = int(d[SY['cam']]); b = int(d[SY['bufhi']]) << 8; bufs.add(b)
        if not 0 <= p < len(im): bad.append((i, 'elsewhere', p)); continue
        cams[cam] = cams.get(cam, 0) + 1; q = d[b:b + 1792].reshape(56, 32); e = (q != im[p, cam:cam + 56]).sum(1); meta = d[0x6700:0x6800]
        if e.any() or int(meta[143]) not in (0, 32, 56): bad.append((i, p, 'cam', cam, 'buf %X' % b, 'rows', np.nonzero(e)[0].tolist()[:8]))
    print('%d pictures, camera at %s, buffers %s, wrong: %d %s' % (n, sorted(cams), ['%X' % b for b in bufs], len(bad), bad[:6])); print(re.findall('snow: .*|errors.*', o)); print('all well' if not bad and len(cams) > 15 else 'BAD\n' + o[-600:])
