"""Posed scenes for tools/promo.py: the bird in all four ages, one place turned through the ages, Wren left alone.   py tests/promo.py"""
import subprocess, sys; sys.path[:0] = ['tools', 'tests']
from concurrent.futures import ThreadPoolExecutor
import cuts as Q, paint as P
O = 'build/promo/'; ORDER = (0, 2, 1, 3)
GOT = ['poke quest 7', 'poke got 15', 'poke lifemax 8', 'poke hlife 8', 'poke ages 3', 'poke seen 15', 'frames 20']
S = {}
for a, i, j in ((0, 0, 3), (1, 2, 3), (2, 0, 1), (3, 1, 2)):
    t = P.TOWERS[i]; s = Q.start('plain') + [Q.TOP] + GOT + Q.at(330, 384) + ['frames 30'] + ['tap RETURN 6', 'frames 120'] * ORDER.index(a)
    S['ride%d' % a] = s + ['poke muson 1', Q.TOP, 'poke hlife 8', *Q.at(t[0] + 8 - 16 * (i & 1), t[1] + 14), 'frames 60', Q.TOP, 'poke hlife 8', 'video %sride%d.vid' % (O, a), 'frames 25', 'poke goto 100', 'frames 30'] + ['tap Q 6', 'frames 8'] * (4 - j) + ['frames 15', 'down SPACE', 'frames 6', 'up SPACE', 'until $%X 400' % Q.film['arm'], 'until $%X 400' % Q.film['cend'], 'until play.frame 500', 'frames 50', 'videoend']
for n, (x, y) in dict(home=(P.START[0], P.START[1]), wood=(330, 384), moor=(560, 470), river=(1240, 700), castle=(1500, 600)).items():
    S['ages_' + n] = Q.start('plain') + [Q.TOP] + GOT + ['tap SPACE 6', 'frames 20', Q.TOP, *Q.at(x, y), 'frames 60', 'poke hlife 8', 'video %sages_%s.vid' % (O, n), 'frames 50'] + ['tap RETURN 6', 'poke hlife 8', 'frames 94'] * 4 + ['frames 300' if n == 'home' else 'frames 2', 'videoend']
def run(n):
    f = O + n + '.txt'; open(f, 'w').write('\n'.join(S[n]) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=-1, stderr=-2, text=True).stdout; return n, [l for l in r.split('\n') if 'NOT' in l or 'CRASH' in l or l.startswith('done')]
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as e:
        for o in e.map(run, sys.argv[1:] or S): print(*o)
