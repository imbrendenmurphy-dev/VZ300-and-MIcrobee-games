"""Packed drawings (the big creatures, the swimmers) at the edges of the screen: every byte where it belongs.   py tests/edges.py MILE PICTURES [old]
It draws each picture's creatures again from what is in memory, and compares.  old: build/keep_0.20, which drew what the right edge cuts eight rows too high"""
import subprocess, sys, os, collections, numpy as np
M, N, OLD = int(sys.argv[1]), int(sys.argv[2]), len(sys.argv) > 3; T = 'build/t/edge%d%s' % (M, 'o' * OLD); os.makedirs(T, exist_ok=True)
SD, SYM = ('build/keep_0.20', 'build/keep_0.20/main.sym') if OLD else ('release', 'build/main.sym'); SY = {l.split()[1]: int(l.split()[0], 16) for l in open(SYM) if len(l.split()) == 2}
L = ['sdsave off', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd ' + SD, 'sym ' + SYM, 'crash', 'vz %s/HADAL.VZ' % SD, 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % (M - 1), 'frames 60', 'tap SPACE 4', 'until foes_draw 3000']
for i in range(N): L += ['poke inv 200', 'poke shield 4', 'until foes_draw 60', 'dump %s/a%d.bin' % (T, i), 'until foes_draw.small 60', 'dump %s/b%d.bin' % (T, i), 'until foes_draw.f 1', 'until foes_draw.last 1', 'dump %s/c%d.bin' % (T, i)]
open(T + '.txt', 'w').write('\n'.join(L) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', T + '.txt'], capture_output=True, text=True); C = collections.Counter(); bad = []
s8 = lambda v: (int(v) & 255) - 256 if int(v) & 128 else int(v) & 255
def put(a, q, t, x, y, kind):
    """One drawing of the table at t, left x dots, top y, on to q"""
    art, w, h = int(a[t]) | int(a[t + 1]) << 8, int(a[t + 2]), int(a[t + 3]); y = s8(y + int(a[t + 7]) - int(a[SY['cam']])); x = (x & ~3) // 4
    if not w: return
    for r in range(h):
        for c in range(w):
            if 0 <= y + r < 56 and 0 <= x + c < 32: v = int(a[art + r * w + c]); q[y + r, x + c] = q[y + r, x + c] & a[SY['KEYMASK'] + v] | (a[SY['KEYDOTS'] + v] if a[SY['css']] else v)
    if 0 <= x < 32 and x + w >= 32: C[kind + ', right edge'] += 1
    if x < 0 < x + w: C[kind + ', left edge'] += 1
    C[kind] += 1
for i in range(N):
    a, b, c = (np.fromfile('%s/%s%d.bin' % (T, k, i), np.uint8) for k in 'abc'); P = int(a[SY['bufhi']]) << 8; pic = lambda d: d[P:P + 1792].reshape(56, 32)
    if a[SY['rayhp']] and -32 <= s8(a[SY['M_RAY']]) < 64:
        q = pic(a).copy(); put(a, q, SY['M_TYPES'] + 16, s8(a[SY['M_RAY']]) * 2, int(a[SY['M_RAY'] + 1]), 'big')
        if (q != pic(b)).any(): bad.append((i, 'big', int((q != pic(b)).sum())))
    if b[SY['M_KEYED']] and b[SY['nfoes']] and c[SY['left']] == 0 and c[SY['nfoes']] == b[SY['nfoes']]:
        q = pic(b).copy()
        for k in range(12):
            f = b[SY['foes'] + k * 8:][:8]
            if f[0] and -64 <= s8(f[1]) < 64: put(b, q, SY['M_TYPES'] + 8 * (int(f[0]) - 1), s8(f[1]) * 2, int(f[6]), 'small')
        if (q != pic(c)).any(): bad.append((i, 'small', int((q != pic(c)).sum())))
for f in os.listdir(T): os.remove(T + '/' + f)
print('mile', M, 'CRASH' if 'CRASH' in r.stdout else '', dict(C)); print('all well' if C['big, right edge'] + C['small, right edge'] > 9 and not bad and 'CRASH' not in r.stdout else 'WRONG %d %s' % (len(bad), bad[:6]))
