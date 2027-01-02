"""Do the creatures speak, and only while one of their kind is there?  Flies through a mile without firing, and looks at every picture: which voice begins, and who is alive.
py tests/voices.py [mile] [pictures: 1500; a whole flight is 3100]"""
import subprocess, os, sys, collections, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import score as S, script as Sc, foes
if __name__ == '__main__':
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 1; N = int(sys.argv[2]) if len(sys.argv) > 2 else 1500; os.makedirs('build/t/vo%d' % M, exist_ok=True); SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
    L = ['sdsave off', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % (M - 1), 'frames 30', 'tap SPACE 4', 'until foes_draw 3000']
    for i in range(N): L += ['poke inv 200', 'poke shield 4', 'until foes_draw 60', 'dump build/t/vo%d/%d.bin' % (M, i), 'step 1']
    open('build/t/vo%d.txt' % M, 'w').write('\n'.join(L) + '\n'); subprocess.run(['../VZonPC/vzemu.exe', 'build/t/vo%d.txt' % M], capture_output=True); z = np.load('build/world.npz'); Sc.make(z['sol'], z['tsol']); NAMES = [n for v in S.VOICE for n in v]; last = 0; C = collections.Counter(); there = collections.Counter(); bad = []; seen = set()
    for i in range(N):
        d = np.fromfile('build/t/vo%d/%d.bin' % (M, i), np.uint8); w = lambda s: int(d[SY[s]]) | int(d[SY[s] + 1]) << 8; p = Sc.WHERE[w('cu')]; now = w('sfxp'); pri = int(d[SY['sfxpri']]); kinds = {int(d[SY['foes'] + 8 * k]) for k in range(12)} - {0}; kid = Sc.KID[w('cu')]
        if d[SY['rayhp']]: there[list(S.VOICE[2])[M - 1]] += 1
        for k in kinds: there[(foes.QUICK, foes.SLOW)[k - 1][M - 1][kid[k - 1]].__name__] += 1
        if now >> 8 and pri == S.FXORDER.index('VOICE') + 2 and (p[1], p[2] // 12) not in seen and d[0x6700 + 113] & 96 and d[SY['alive'] + (int(d[0x6700 + 113]) >> 5 & 3) - 1 if d[0x6700 + 113] & 96 < 96 else SY['rayhp']]:
            seen.add((p[1], p[2] // 12)); v = int(d[0x6700 + 113]) & 127; n = NAMES[S.VBASE[v // 32 - 1] + v % 32]; C[n] += 1; g = next(k for k in range(3) if n in S.VOICE[k]) + 1
            if g < 3 and n != (foes.QUICK, foes.SLOW)[g - 1][M - 1][kid[g - 1]].__name__ or g == 3 and (not d[SY['rayhp']] or n != list(S.VOICE[2])[M - 1]): bad.append((i, p, n, kinds))
    print('pictures with each creature there, and how often it spoke:', {n: (there[n], C[n]) for n in sorted(there)}); mute = [n for n in there if there[n] > 150 and not C[n]]; print('all well' if not bad and not mute and C else 'WRONG %s mute %s' % (bad[:8], mute))
