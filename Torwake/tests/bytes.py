"""Is the view, dot for dot, the piece of the painting that it should be?  Walks the camera about, on all eleven sheets.  py tests/bytes.py [all: with everything changed that can be]"""
import subprocess, random, re, sys, numpy as np
z = np.load('build/land.npz')['img']; r = random.Random(4); ALL = 'all' in sys.argv; c = ['sdsave off', 'sdspc 64', 'sdstrict on', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'crash $7800', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 30']; N = 200
sheets = [z[0], z[1], *np.load('build/indoors.npz')['img'][:2], *np.load('build/dungeons.npz')['img'], z[2], z[3], *np.load('build/indoors.npz')['img'][2:]]; first = [0, 1024, 2048, 2304, 2560, 2816, 3072, 3328, 4352, 5376, 5632]; k = 0; h = 1024
EX = np.load('build/extra.npz')
def other(sheets):
    """the same sheets with all done that can be, and a lamp"""
    out = [s.copy() for s in sheets]; at = {1: 1, 4: 7, 5: 8, 11: 9, 12: 10}
    for k in sorted((k for k in EX.files if '_0_' in k), key=lambda k: k[:5] == 'niche'):
        a = at[int(k.split('_')[2])]; new = EX[k]; m = new != sheets[a]; out[a][m] = new[m]
        if k[:5] == 'niche': u = EX[k.replace('_0_', '_2_')]; q = u != sheets[a]; out[a][q] = new[q]
    return out
if ALL: sheets = other(sheets)
two = lambda n, v: ['poke %s %d' % (n, v & 255), 'poke %s+1 %d' % (n, v >> 8)]
SHEET = [0, 1, 2, 3, 6, 8, 10, 4, 5, 11, 12]                                              # (what the game calls them)
SPOT = [(7, 556, 930), (1, 56, 690), (8, 56, 690), (7, 56, 690), (9, 192, 100), (10, 192, 100), (9, 518, 160), (10, 518, 160), (9, 903, 190), (10, 903, 170), (9, 1402, 90), (10, 1402, 90), (7, 556, 545)] if ALL else []       # (where the changes are)
if ALL: c += ['poke got 2', 'poke opened+20 1', 'poke opened+21 1', 'poke opened+22 1']
for i in range(N):                                                                     # the title's own tour, sent to and fro, on each of the sheets
    if i % 15 == 8 and not ALL:
        k = (k + 1) % 11; h = len(sheets[k]); c += two('sh_piece', first[k]) + two('sh_last', h - 1) + ['poke sheet %d' % SHEET[k]] + ['poke tagok+%d 0' % q for q in range(16)] + two('camx', r.randrange(0, 1920, 2)) + two('camy', r.randrange(0, h - 56))
    if SPOT and i % 5 == 0:
        k, x, y = SPOT[i // 5 % len(SPOT)]; h = len(sheets[k]); x, y = min(max(0, x - 64 + r.randrange(-30, 30)), 1918) & ~1, min(max(0, y - 28 + r.randrange(-12, 12)), h - 57)
        c += two('sh_piece', first[k]) + two('sh_last', h - 1) + ['poke sheet %d' % SHEET[k]] + ['poke tagok+%d 0' % q for q in range(16)] + two('camx', x) + two('camy', y) + two('tourx', min(1918, x + 200)) + two('toury', max(0, y - 20 + i % 3 * 20))
    elif not ALL and (i % 6 == 0 or i % 15 == 8): c += two('tourx', r.randrange(0, 1920, 2)) + two('toury', r.randrange(0, h - 56))
    c += ['frames %d' % r.randint(3, 30), 'until view 20', 'until sprite 20', 'peek camx 4', 'peek sheet 1', 'dump build/t/b%d_%d.bin' % (ALL, i)]
open('build/t/bytes%d.txt' % ALL, 'w').write('\n'.join(c) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/bytes%d.txt' % ALL], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
cam = [[int(x, 16) for x in m.split()] for m in re.findall(r'camx \w+: (.*)', o)]; age = [int(m, 16) for m in re.findall(r'sheet \w+: (\w+)', o)]; age = [SHEET.index(a) for a in age]; plain = [z[0], z[1], *np.load('build/indoors.npz')['img'][:2], *np.load('build/dungeons.npz')['img'], z[2], z[3], *np.load('build/indoors.npz')['img'][2:]]; changed = 0; bad = 0; assert len(cam) == N, o[-500:]
import os
for i, (q, a) in enumerate(zip(cam, age)):
    x, y = q[0] | q[1] << 8, q[2] | q[3] << 8; d = np.fromfile('build/t/b%d_%d.bin' % (ALL, i), np.uint8)[0x6000:0x6000 + 1792].reshape(56, 32); os.remove('build/t/b%d_%d.bin' % (ALL, i))
    v = np.stack([d >> 6, d >> 4 & 3, d >> 2 & 3, d & 3], -1).reshape(56, 128); w = sheets[a][y:y + 56, x:x + 128]
    if ALL and '-v' in sys.argv: print(i, a, x, y, (w != plain[a][y:y + 56, x:x + 128]).sum())
    changed += bool((w != plain[a][y:y + 56, x:x + 128]).any())
    if (v != w).any(): bad += 1; print('WRONG at', x, y, 'sheet', a, (v != w).sum(), 'dots')
print(N, 'views,', bad, 'wrong,', changed, 'of them where something has changed; sheets seen', set(age), 'shifts', {q[0] & 2 for q in cam})
