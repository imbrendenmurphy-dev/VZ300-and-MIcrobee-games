"""What is new in 0.12, each in a machine of its own, side by side: another three boats (from a mile's beginning, from the one at its end; refused; nobody there), the film
when one of them falls, what is hidden, the whales' road, and the film for all six lanterns.   py tests/again.py [card speed] -> build/again.png"""
import sys, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc, stages as S
CARD = sys.argv[1] if len(sys.argv) > 1 else '13'; A = Sc.AT
at = lambda p: ['until forward 6', 'poke cu %d' % (p & 255), 'poke cu+1 %d' % (p >> 8)]
go = lambda m: ['poke reach 6', 'poke mile0 %d' % (m - 1), 'tap SPACE 4', *(['frames 80', 'tap SPACE 4'] if m < 2 else []), 'until picture 200', 'frames 30']
lose = ['poke score+1 0x12', 'poke ships 1', 'poke shield 1', 'poke inv 0', 'until walls 6', 'poke px 0', 'poke inv 0', 'down A', 'untilmem overt 50 1500', 'up A', 'poke score+1 0x12']
LOOK = ['peek cu 2', 'peek mile 1', 'peek boss 1', 'peek ships 1', 'peek wpn 1', 'peek score 3', 'peek best 3', 'peek pod 1', 'peek lights 1', 'peek rapid+1 1', 'peek hid 1']
def hidden(m, clip): return next((t, k, y) for t, k, y in S.HIDE[m][clip] if k > 6)
def find(m, clip, how): t, k, y = hidden(m, clip); return [*go(m + 1), *at(A[m, clip] + t - 4), 'poke inv 250', 'frames 20', 'shot 0', *LOOK, 'frames 30', 'shot 1', *how, 'frames 6', 'shot 2', *LOOK]
C = dict(mile=[*go(3), *lose, 'frames 60', 'shot 0', 'until reel.shown 400', 'frames 160', 'shot 1', 'tap SPACE 4', 'until picture 300', 'frames 30', 'shot 2', *LOOK],
 boss=[*go(4), *at(A[3, '2'] + 5), 'poke boss 2', 'poke bosshp 9', *lose, 'until reel.shown 400', 'frames 60', 'shot 0', 'tap SPACE 4', 'until picture 300', 'frames 20', 'shot 1', *LOOK],
 stop=[*go(2), *lose, 'until reel.shown 400', 'frames 40', 'tap S 4', 'frames 90', 'shot 0', 'until naming 900', 'shot 1', *LOOK],
 alone=[*go(2), *lose, 'until reel.shown 400', 'frames 570', 'shot 0', 'until naming 900', 'frames 20', *LOOK],
 fall=[*go(1), *at(A[0, '2'] + 5), 'poke boss 2', 'poke inv 200', 'until picture 6', 'poke goclip 1', 'until reel.shown 300', 'frames 60', 'shot 0', 'frames 190', 'shot 1', 'frames 170', 'shot 2', 'until picture 500', 'frames 170', 'shot 3', *LOOK],
 lamp=find(0, 'n', ['tap S 4', 'frames 12']), lamp2=find(3, 'u', ['tap S 4']), road=find(1, 'h', ['tap S 4']) + ['frames 100', 'shot 3', 'frames 640', *LOOK, 'shot 4'], road5=find(4, 'e', ['tap S 4']) + ['frames 100', 'shot 3'],
 all=['poke lights 63', *go(6), *at(A[5, 'x'] + Sc.LEN[5, 'x'] - 12), 'until finale 900', 'until cine 60', 'until cine 3000', 'frames 200', 'shot 0', 'frames 500', 'shot 1'], gift=['poke lights 63', *go(2), *LOOK, 'shot 0'])
SH = {}
def run(n):
    c = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sdspi ' + CARD, 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'snowreset', 'frames 60', *C[n], 'peek errors', 'sdhits', 'snow']; c = [q.replace('reel.shown', 'cine.pic').replace('frames 640', 'frames 1030') if int(CARD) > 16 else q for q in c]; SH[n] = ['build/t/ag_%s%s.png' % (n, q.split()[1]) for q in c if q[:5] == 'shot ']; c = ['screen build/t/ag_%s%s.png 1' % (n, q.split()[1]) if q[:5] == 'shot ' else q for q in c]
    f = 'build/t/ag_%s.txt' % n; open(f, 'w').write('\n'.join(c) + '\n'); return subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
if __name__ == '__main__':
    N = [n for n in sys.argv[2:]] or [n for n in C if n != 'fall' or int(CARD) <= 16]            # (a card that slow has the old way instead of the film)
    with ThreadPoolExecutor(5) as ex: R = dict(zip(N, ex.map(run, N)))
    V = {n: {k: [[int(x, 16) for x in m.split()] for m in re.findall(r'(?m)^' + k + r'(?:\+1)? \w+: (.*)', o)] for k in 'cu mile boss ships wpn score best pod lights rapid hid errors'.split()} for n, o in R.items()}; cu = lambda n, i=-1: Sc.WHERE[V[n]['cu'][i][0] | V[n]['cu'][i][1] << 8]; bad = 0
    T = dict(mile=lambda v: (cu('mile')[:2] == (2, 'a') and cu('mile')[2] < 60, v['ships'] == [[3]], v['wpn'] == [[2]], v['score'] == [[0, 0, 0]], v['best'][0][1] >= 0x12), boss=lambda v: (cu('boss')[:2] == (3, '1'), v['boss'] == [[1]], v['ships'] == [[3]]), stop=lambda v: (v['score'][0][1] >= 0x12,), alone=lambda v: (v['score'][0][1] >= 0x12,), fall=lambda v: (cu('fall')[:2] == (0, 'x'), v['ships'] == [[3]]),
        lamp=lambda v: (v['hid'] == [[7], [0]], v['pod'][1] == [7]), lamp2=lambda v: (v['hid'] == [[7], [0]], v['pod'][1] == [7]), road=lambda v: (cu('road', 1)[1] == 'w', cu('road', 2)[1] == 'i'), road5=lambda v: (cu('road5', 1)[1] == 'w',), all=lambda v: (), gift=lambda v: (v['rapid'] == [[1]],))
    for n in N:
        try: ok = T[n](V[n])
        except (IndexError, KeyError) as e: ok = (repr(e), False)
        o = R[n]; ok = [*ok, all(x[0] == 0 for x in V[n]['errors']), 'NOT' not in o.replace('NOTHING', ''), 'multi-block read: 0' in o]; good = all(q is True for q in ok); bad += not good; print('%-6s %s %s' % (n, 'ok' if good else 'BAD %s' % ok, [cu(n, i) for i in range(len(V[n]['cu']))]), '' if good else o[-700:], ' '.join(l[:60] for l in o.splitlines() if 'snow:' in l))
    print('all well' if not bad else '%d BAD' % bad); subprocess.call([sys.executable, 'tests/sheet.py', 'build/again.png', '6', *[s for n in N for s in SH[n] if os.path.exists(s)]])
