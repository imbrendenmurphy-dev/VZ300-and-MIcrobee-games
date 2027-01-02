"""Is what is shown, dot for dot, the film?  All drawings are switched off (their routines poked to RET), at places all through the strip."""
import subprocess, os, re, sys, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc, stages as St; from paint import pack
c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke mile0 1', 'poke reach 6', 'frames 30', 'tap SPACE 4', 'until picture 90'] + ['poke %s 0xC9' % n for n in ('foes_draw', 'shots_draw', 'me_draw', 'bulls_draw', 'booms_draw', 'pod_draw', 'ring_draw', 'hurt', 'shaken')]; at = [Sc.AT[m, k] + d for m, M in enumerate(St.MODS) for k, n in M.LENS for d in (n // 3, 2 * n // 3)] + [Sc.AT[m, 'w'] + d for m in (1, 4) for d in (100, 250)]
for i, p in enumerate(at): c += ['until forward 6', 'poke jump 0', 'poke jump+1 0', 'poke zone 0', 'poke zone+1 0', 'poke cu %d' % (p & 255), 'poke cu+1 %d' % (p >> 8), 'until blit_ret 9', 'until blit_ret 9', 'until blit_ret 9', 'peek cu 2', 'dumpvram build/t/b%d.bin' % i]
open('build/t/bytes.txt', 'w').write('\n'.join(c) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/bytes.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; cu = [int(a, 16) | int(b, 16) << 8 for a, b in re.findall(r'cu \w+: (\w\w) (\w\w)', o)]; im = np.concatenate([np.load('build/f_cine.npz')['img'], np.zeros((Sc.TN, 56, 128), np.uint8)] + [np.load('build/f_%s.npz' % n)['img'] for n in ['mile%d' % k for k in range(1, 7)] + ['road']]); im = pack(im).astype(np.uint8); bad = []
for i, p in enumerate(cu):
    v = np.fromfile('build/t/b%d.bin' % i, np.uint8)[:1792].reshape(56, 32)
    if Sc.T0 <= p - 2 < Sc.T0 + Sc.TN: continue             # (two screens high: tests/tall.py)
    if (v != im[p - 2]).any(): bad.append(Sc.WHERE[p - 2])   # (two pictures ahead of the screen)
print(len(cu), 'places from', min(cu), 'to', max(cu), ':', len(bad), 'wrong', bad[:9]); assert len(cu) == len(at)
