"""Films, wandering, books, the opening, the game: does everything lead where it should, whatever is pressed?   py tests/attract.py"""
import subprocess, re, sys
from concurrent.futures import ThreadPoolExecutor
H = ['sdsave off', 'sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'crash $7800', 'sd release']; B = ['vz release/TORWAKE.VZ', 'until OV_TITLE 3000']; ALL = ['peek fclip', 'peek fret', 'peek muson', 'peek ovcur', 'peek tunecur', 'peek errors', 'sdhits', 'snow']
film = {l.split()[1]: int(l.split()[0], 16) for l in open('build/film.sym') if len(l.split()) == 2}; ov = {l.split()[1]: l.split()[0] for l in open('build/ov_title.sym') if len(l.split()) == 2}; F = 'until $%s 1100' % ov['go_film'] + '\nuntil $%X 100' % film['arm']; G = 'until $%X 300' % film['arm']; E = 'until resume 2500'; b = lambda n: ['screen build/t/f/at_%s.png' % n]
T = dict(
    loop=(['joyif split'], [x for i in range(9) for x in ('snowreset', F, 'peek fclip', E, 'snow') + (tuple(b('loop')) if i == 1 else ())] + ALL),
    flight=(['joyif split'], [F, E, F, 'frames 300', 'tap SPACE 6', 'until OV_TITLE 200', 'frames 60'] + b('flight') + ['down W', 'until OV_TITLE 400', 'up W', 'frames 300', 'peek tourn', 'peek tunecur'] + ALL + [F, 'peek fclip']),
    skip=(['joyif split'], [F, 'frames 200', 'tap SPACE 6', 'until OV_TITLE 200', 'frames 60'] + b('skip') + ALL),
    joy=(['joyif split'], [F, 'frames 200', 'tap J1FIRE 6', 'until OV_TITLE 200', 'frames 60'] + b('joy') + ALL),
    arm=(['joyif split'], [F, 'frames 100', 'tap J1ARM 6', 'frames 100', 'tap J1UP 6', 'frames 100', 'until OV_TITLE 60'] + b('arm') + ALL),
    held=(['joyif split'], ['down SPACE', F, 'frames 300', 'until OV_TITLE 60', 'up SPACE', 'frames 60', 'tap SPACE 6', 'until OV_TITLE 200', 'frames 60'] + b('held') + ALL),
    nojoy=(['joyif zeros'], [F, 'frames 300', 'until OV_TITLE 100'] + b('nojoy') + ALL), noise=(['joyif noise'], [F, 'frames 300', 'until OV_TITLE 100', 'tap SPACE 6', 'until OV_TITLE 200', 'frames 60'] + b('noise') + ALL),
    mute=(['joyif split'], ['poke muson 0', 'frames 1500'] + b('mute') + ['peek $8000 3'] + ALL),
    new=(['joyif split'], [F, 'frames 100', 'tap SPACE 6', 'until OV_TITLE 200', 'frames 60', 'tap A 6', 'frames 20', 'tap SPACE 6', G, 'frames 700', 'peek fclip', E, 'until game 300', 'frames 200', 'peek slot'] + b('new') + ALL + ['peek hlife', 'tap SPACE 6', 'frames 60', 'down M', 'frames 40', 'up M', 'peek hx 2']),
    new2=(['joyif split'], [F, 'frames 100', 'tap SPACE 6', 'until OV_TITLE 200', 'frames 60', 'tap SPACE 6', G, 'frames 50', 'tap SPACE 6', 'until game 300', 'frames 200', 'peek slot'] + b('new2') + ALL + ['tap SPACE 6', 'frames 60', 'down M', 'frames 40', 'up M', 'peek hx 2']))
def run(n):
    h, s = T[n]; p = 'build/t/f/at_%s.txt' % n; open(p, 'w').write('\n'.join(H + h + B + s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', p], stdout=-1, stderr=-2, text=True).stdout; return n, [l for l in r.split('\n') if not re.match('loaded|DOS|SD card|done', l)][1:], 'CRASH' in r
w = sys.argv[1:] or list(T)
with ThreadPoolExecutor(5) as e:
    for n, r, c in e.map(run, w): print('== %s%s\n  ' % (n, '  CRASH' if c else '') + ' | '.join(re.sub(r'until (\S+): reached at frame', r'\1 @', re.sub(r' [0-9A-F]{4}:', '', l)).replace('commands ignored during a multi-block read', 'ignored').replace(' video accesses during the picture', '') for l in r if l))
