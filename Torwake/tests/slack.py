"""How much of each picture is left over at its end, in ms (40 is a whole picture), walking and standing, in many places.   py tests/slack.py"""
import subprocess, re, sys, numpy as np; sys.path.insert(0, 'tests'); from concurrent.futures import ThreadPoolExecutor
import music as Q
W = [('home', 210, 700, 0, 0), ('village', 330, 640, 0, 0), ('moor', 900, 130, 0, 0), ('marsh', 660, 640, 1, 0), ('crown', 1500, 760, 2, 0), ('gone', 300, 720, 3, 0), ('ear', 0, 0, 0, 1), ('lung', 0, 0, 0, 2), ('hand', 0, 0, 0, 4)]
def run(k):
    n, x, y, a, d = k; o = {}
    s = Q.B + ['poke muson 0'] + Q.LAND + ['poke quest 7', 'poke ages 3', 'poke lifemax 8', 'poke hlife 8'] + (['poke goto %d' % d] if d else ['poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % (y & 255), 'poke hy+1 %d' % (y >> 8)]) + ['frames 60'] + (['tap RETURN 8', 'frames 60'] * [0, 2, 1, 3][a])
    for w in ('stand', 'walk'):
        s += ['print ' + w, 'tmark nfields', 'tbusy play.frame pres.wait'] + (['down COMMA', 'frames 110', 'up COMMA', 'down M', 'frames 110', 'up M'] if w == 'walk' else ['frames 220']) + ['tstats', 'tbusystats']
    p = 'build/t/sl_%s.txt' % n; open(p, 'w').write('\n'.join(s) + '\n'); t = subprocess.run(['../VZonPC/vzemu.exe', p], stdout=-1, stderr=-2, text=True).stdout; w = None
    return n, [l[:170] for l in t.splitlines() if l.strip() in ('stand', 'walk') or 'work' in l or 'per frame' in l]
with ThreadPoolExecutor(6) as ex:
    for n, o in ex.map(run, W): print(n); print('\n'.join('   ' + l for l in o))
