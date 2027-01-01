"""How long does a picture take in each of the four ages, walking about by the castle, or from X, Y?   py tests/ages.py [X Y]"""
import subprocess, sys
X, Y = map(int, sys.argv[1:3]) if len(sys.argv) > 2 else (1560, 664)
HEAD = ['sdsave off', 'sdspc 64', 'sd release', 'sym build/main.sym', 'sdlat 6000 500', 'sdspi 13', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 40', 'tap SPACE 6', 'frames 60', 'tap SPACE 8', 'frames 40', 'tap SPACE 8', 'frames 40', 'tap SPACE 8', 'frames 40', 'poke quest 7', 'poke lifemax 8', 'poke hlife 8', 'poke ages 3', 'poke hx %d' % (X & 255), 'poke hx+1 %d' % (X >> 8), 'poke hy %d' % (Y & 255), 'poke hy+1 %d' % (Y >> 8), 'frames 60']
TAIL = ['peek age', 'tmark nfields', 'tbusy play.frame present', 'down A', 'frames 100', 'up A', 'down COMMA', 'frames 80', 'up COMMA', 'tstats', 'tbusystats']
P = []
for n, a in enumerate((0, 2, 1, 3)):
    f = 'build/t/age%d.txt' % a; open(f, 'w').write('\n'.join(HEAD + ['tap RETURN 8', 'frames 60'] * n + TAIL) + '\n'); P.append(subprocess.Popen(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
for p in P: print('\n'.join(l[:200] for l in p.communicate(timeout=100)[0].splitlines()[-9:]), '\n')
