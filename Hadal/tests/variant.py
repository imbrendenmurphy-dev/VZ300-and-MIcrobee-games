"""py tests/variant.py  -> all at once.  Each kind of machine: does it start, do keys (or the stick) steer, does the pause hold, does dying lead to the title and to a new game, is the card talked to properly?"""
import subprocess, sys, re, os
sys.path.insert(0, 'tools'); import script as Sc; M2 = Sc.AT[1, 'a']
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); N = ['sdspc 64', 'sdlat 6000 500', 'sdspi 13']
V = dict(off=['joyif off', *N], bus=['joyif bus', *N], noise=['joyif noise', *N], zeros=['joyif zeros', *N], split=['joyif split', *N], cross=['joyif cross', *N], vz200=['machine vz200', 'fieldt 70650', *N], fat16=['sdfat 16', *N], sc=['sdtype sc', 'sdspc 8', 'sdlat 6000 500'], slow=['sdlat 12000 900', 'sdfrag 16', 'sdspc 64', 'fieldt 71364'], far=['sdspc 32', 'sdfileat 0x1C0000', 'sdlat 6000 500'], ram=['RAND', *N])
def one(n):
    env = dict(os.environ); a = V[n]
    if 'RAND' in a: env['RANDRAM'] = '77'; a = a[1:]
    joy = n in ('split', 'cross'); up, dn, rt, fire, son = ('J1UP', 'J1DOWN', 'J1RIGHT', 'J1FIRE', 'J1ARM') if joy else ('Q', 'A', ',', 'SPACE', 'S')
    c = ['sdsave off', 'sdstrict on', *a, 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 2', 'poke mile0 1', 'frames 80', 'tap %s 6' % fire, 'until picture 100', 'frames 10', 'peek px 2', 'down ' + rt, 'frames 24', 'up ' + rt, 'down ' + dn, 'frames 10', 'up ' + dn, 'frames 4', 'peek px 2', 'down ' + up, 'frames 16', 'up ' + up, 'frames 4', 'peek px 2', 'peek pings 1', 'tap %s 4' % son, 'frames 8', 'peek pings 1', 'tap P 4', 'frames 20', 'peek cu 2', 'frames 100', 'peek cu 2', 'tap P 4', 'frames 60', 'peek cu 2', 'poke ships 1', 'poke shield 1', 'poke inv 0', 'down ' + dn, 'untilmem overt 50 3000', 'up ' + dn, 'until reel.shown 1500', 'frames 60', 'tap %s 6' % fire, 'until picture 100', 'frames 100', 'peek ships 1', 'peek cu 2', 'peek errors', 'snow', 'sdhits', 'screen build/t/v_%s.png 1' % n]
    f = 'build/t/v_%s.txt' % n; open(f, 'w').write('\n'.join(c) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env).stdout
    g = lambda k: [[int(x, 16) for x in m.split()] for m in re.findall(k + r' \w+: (.*)', o)]; p, cu = g('px'), [v[0] | v[1] << 8 for v in g('cu')]; ok = {}
    try: ok = {'right': p[1][0] - p[0][0] >= 16, 'down': p[1][1] > p[0][1], 'up': p[2][1] < p[1][1], 'pause': cu[1] == cu[0], 'on': cu[2] > cu[1] + 20, 'again': g('ships')[0][0] == 3 and M2 < cu[3] < M2 + 70, 'sonar': g('pings')[1][0] == g('pings')[0][0] - 1, 'read': g('errors')[0][0] == 0, 'strict': 'multi-block read: 0' in o, 'reached': 'NOT' not in o, 'crash': 'crash' not in o.lower().replace('crash.txt', 'crash')}
    except IndexError: ok = {'ran': False}
    bad = [k for k, v in ok.items() if not v]; return '%-6s %s %s' % (n, 'ok' if not bad else 'BAD: ' + ' '.join(bad), '' if not bad else str((p, cu)) + o[-300:])
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(5) as ex: print('\n'.join(ex.map(one, sys.argv[1:] or V)))
