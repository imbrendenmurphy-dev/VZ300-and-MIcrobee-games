"""Does each thing on the joystick do its own job and nobody else's?  Three ways an interface may be wired.   py tests/joy.py [folder with the game]"""
import subprocess, sys, re; D = sys.argv[1] if len(sys.argv) > 1 else 'release'; bad = 0
N = {'J1UP': 1, 'J1DOWN': 2, 'J1LEFT': 4, 'J1RIGHT': 8, 'J1FIRE': 16, 'SPACE': 16, 'J1ARM': 0, 'J1ARM hold': 64, 'J1ARM tap': 32, 'J2FIRE': 0, 'J2ARM': 0, 'J2UP': 0}
for w in ('', 'joyif split', 'joyif cross'):
    s = [w, 'sdsave off', 'sd ' + D, 'sym build/main.sym', 'vz %s/TORWAKE.VZ' % D, 'until OV_TITLE 3000', 'poke muson 0', 'frames 60'] + ['tap SPACE 8', 'frames 60'] * 4 + ['poke quest 0', 'frames 30']; A = []
    for k in N:
        q = k.split()[0]; A.append(k); s += ['poke pressed 0', 'down ' + q]
        if k.endswith('tap'): s += ['frames 8', 'up ' + q, 'watch_', 'frames 0']
        s += ['until controls.k8 3', 'until controls.k8 3', 'print @' + k, 'regs', 'up ' + q, 'frames 40'] if ' ' not in k else ['print @' + k, 'watch pressed pressed', 'frames 40', 'watch off', 'up ' + q, 'frames 60']
    open('build/t/joy.txt', 'w').write('\n'.join(l for l in s if l and l not in ('watch_', 'frames 0')) + '\n'); t = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/joy.txt'], stdout=-1, stderr=-2, text=True).stdout
    for p in t.split('@')[1:]:
        k = p.split('\n')[0].strip()
        if ' ' in k: g = 0; [g := g | int(v, 16) for v in re.findall(r'write \w+=(\w+)', p)]
        else: g = int(re.search(r'DE=\w\w(\w\w)', p)[1], 16)
        ok = g == N[k]; bad += not ok; print('%-12s %-10s %3d%s' % (w or 'plain', k, g, '' if ok else '   WRONG, should be %d' % N[k]))
print('JOY', 'WRONG %d' % bad if bad else 'DONE')
