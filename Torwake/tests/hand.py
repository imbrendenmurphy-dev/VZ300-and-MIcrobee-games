"""The Hand: does a finger press every plate, wherever on it we stand, and does it show; is there nothing like a plate in its last room; and is somebody who does not strike the finger told to?   py tests/hand.py   picture: build/t/hand_all.png"""
import subprocess, re, sys, numpy as np; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
sys.path[:0] = ['tools']; import dungeon as U
d = U.D[3]; fl = U.flags(d); HEAD = ['sdsave off', 'sdstrict on', 'sym build/main.sym', 'sym build/ov_hand.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'crash $7800', 'sd release', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 60'] + ['tap SPACE 8', 'frames 60'] * 4 + ['poke quest 7', 'poke ages 3', 'poke lifemax 8', 'poke hlife 8', 'poke goto 4', 'frames 150']
def put(x, y): x = int(1024 + x); y = int(y); return ['until play.frame 20', 'poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % (y & 255), 'poke hy+1 0', 'poke hinv 0']
def run(n, c): f = 'build/t/hand_%s.txt' % n; open(f, 'w').write('\n'.join(HEAD + c) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=-1, stderr=-2, text=True).stdout; assert 'CRASH' not in r, r[-400:]; return r
def plate(j):
    t, dx, dy = j; k = fl.index(t[3]); n = '%s_%d_%d' % (t[3], dx, dy); P = put(t[1] * 16 + dx, t[2] * 8 + dy); c = list(P) + ['frames 20']
    for i in range(14): c += ['poke hlife 8', 'frames 20']
    r = run(n, c + ['peek dbits+12 4', 'screen build/t/hand_%s.png 3' % n]); v = [int(x, 16) for x in re.findall(r'^dbits\S* \w+: (.*)', r, re.M)[-1].split()]; return n, bool(v[k // 8] & 128 >> k % 8)
J = [(t, dx, dy) for t in d['things'] if t[0] == 'heavy' for dx, dy in ((0, 0), (-9, -3), (9, 2))]
def boss(_):
    b = d['boss']; c = put((b[0] + b[2]) * 8 + 40, 60) + ['frames 40', 'screen build/t/hand_b0.png 3', 'poke TXB 255']
    for i in range(28): c += ['poke hlife 8', 'down ' + ('M' if i & 1 else 'COMMA'), 'frames 12', 'up ' + ('M' if i & 1 else 'COMMA'), 'frames 38'] + ['screen build/t/hand_b%d.png 3' % (i // 4 + 1)] * (i % 4 == 3)
    return run('boss', c + ['peek bon', 'peek nag', 'peek bhp'])
with ThreadPoolExecutor(5) as e: B = e.submit(boss, 0); o = list(e.map(plate, J)); r = B.result()
for n, ok in o: print(n, 'OK' if ok else 'BAD')
print('told to strike', 'OK' if re.search(r'^nag \w+: 05', r, re.M) else 'BAD ' + r[-300:])
W = ['p1_0_0', 'p2_0_0', 'p3_0_0', 'p4_0_0', *('b%d' % i for i in range(5))]; q = [Image.open('build/t/hand_%s.png' % w).convert('RGB').resize((388, 292)) for w in W]; a = Image.new('RGB', (5 * 392, 2 * 296)); [a.paste(p, (i % 5 * 392, i // 5 * 296)) for i, p in enumerate(q)]; a.save('build/t/hand_all.png')
