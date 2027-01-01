"""In the Ear the melody must be silent, and the clock go on, while the drum or a chime sounds and three seconds after; and come back.   py tests/hush.py"""
import sys, re, subprocess; sys.path[:0] = ['tools', 'tests']; import tunes as T, paint as P, dungeon as U
Q = {}; exec(open('tests/blips.py', encoding='utf8').read().split('def script(')[0].split('"""', 2)[2], Q)
W = T.const()['T_WIDTH']; th = U.D[0]['things']; drum = next(t for t in th if t[0] == 'drum'); ch = next(t for t in th if t[0] == 'chime')
def at(t): x, y = int(t[1] * 16), P.H * HY + int(t[2] * 8) + 12; return ['poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % (y & 255), 'poke hy+1 %d' % (y >> 8), 'frames 40', 'down Q', 'frames 4', 'up Q', 'frames 10', 'peek $%04X' % W, 'down SPACE', 'frames 6', 'up SPACE']
def look(n): return ['frames 25', 'peek $%04X' % W, 'peek playing' if 0 else 'peek hlife'] * n
HY = 0                                                                                 # (indoors the rows count from the top of the sheet)
s = Q['HEAD'] + ['poke quest 7', 'poke ages 3', 'poke lifemax 8', 'poke hlife 8', 'poke goto 1', 'frames 200', 'poke muson 1', 'until TUNESEQ 60', 'frames 30', 'peek hy 2'] + at(drum) + look(28) + ['screen build/t/hush.png'] + at(ch) + look(12) + ['peek errors', 'snow']
open('build/t/hush.txt', 'w').write('\n'.join(s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/hush.txt'], stdout=-1, stderr=-2, text=True).stdout; open('build/t/hush.log', 'w').write(r)
v = [int(m, 16) for m in re.findall(r'^\$?%04X(?: \d+ ->)? [0-9A-F]{4}: (\w\w)' % W, r, re.M | re.I)]; a, b = v[:29], v[29:]; w = T.TUNES['ear'][2]
print('drum ', ' '.join('-' if x else '.' for x in a)); print('chime', ' '.join('-' if x else '.' for x in b)); print(r[-300:] if len(v) != 42 else '')
q = [a[1:].count(0) / 2, b[1:].count(0) / 2]; print('silent for %.1f s after the drum, %.1f s after a chime' % tuple(q)); ok = a[0] == b[0] == a[-1] == b[-1] == w and set(v) == {0, w} and 4 < q[0] < 9 and 2.5 <= q[1] <= 4; print('OK' if ok else 'BAD'); sys.exit(not ok)
