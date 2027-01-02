"""Is every shot heard?  Flies with fire held, at each strength of the gun and with rapid fire, and counts shots fired against cracks sounded; lists what sounded instead"""
import subprocess, re, os, collections
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def one(a):
    w, q = a; f = 'build/t/gun%d%d.txt' % a; c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 2', 'frames 30', 'tap SPACE 4', 'frames 300', 'poke wpn %d' % w, 'poke wext %d' % (2 * w - 2), 'poke rapid %d' % q, 'down SPACE', 'frames 60', 'wav %s.wav' % f[:-4]]
    for i in range(120): c += ['poke inv 250', 'poke wpn %d' % w, 'poke wext %d' % (2 * w - 2), 'poke rapid %d' % q, 'until present 60', 'peek cool', 'peek sfxpri', 'peek sfxp 2', 'until snd 60']
    open(f, 'w').write('\n'.join(c + ['wavend']) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
    v = lambda n: [int(x.split()[0], 16) for x in re.findall(r'(?m)^%s \w+: (.*)' % n, o)]; cool, pri = v('cool'), v('sfxpri'); s = [i for i in range(1, len(cool)) if cool[i] > cool[i - 1]]
    return 'gun %d%s: %d shots, every %.1f pictures; what is to sound then: %s' % (w, ' rapid' if q else '', len(s), (s[-1] - s[0]) / max(1, len(s) - 1), dict(collections.Counter('the gun' if pri[i] == 1 else 'effect %d' % pri[i] for i in s)))
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(one, [(w, q) for q in (0, 1) for w in (1, 2, 3)])))
