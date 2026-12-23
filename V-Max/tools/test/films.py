"""py tools/test/films.py   every film to its end on several machines and cards, a key in the middle, a race afterwards, and the title page left alone for a whole round."""
import re, subprocess, sys
from boot import BOOT
from concurrent.futures import ThreadPoolExecutor
V = '../../VZonPC/vzemu.exe'; PICS = {0: 1344, 1: 1216, 2: 1008}
HEAD = ['sdsave off', 'sd release', 'sym build/crew.sym', 'sym build/extra.sym', 'sym build/fe.sym', 'sym build/film.sym', 'sym build/glide.sym']
def go(name, L):
    fn = 'build/films_%s.txt' % name; open(fn, 'w').write('\n'.join(L) + '\n'); r = subprocess.run([V, fn], capture_output=True, text=True); return r.stdout + r.stderr, r.returncode
def case(a):
    name, extra = a; L = ['sdlat 6000 500'] + extra + HEAD + ['crash', 'vz release/VMAX.VZ', *BOOT, 'frames 60']
    for i, f in enumerate((0, 2, 4)): L += ['poke idles %d' % f, 'poke idlebars 15', 'until c_film 600', 'until ktail 600', 'until film_end 6000', 'peek nextk 2', 'until title_page 300', 'frames 100']
    L += ['poke idles 0', 'poke idlebars 15', 'until ktail 900', 'frames 300', 'joy 0 EF' if 'joyif split' in extra else 'down RETURN', 'until film_end 20', 'until title_page 300', 'frames 30', 'joy 0 FF' if 'joyif split' in extra else 'up RETURN', 'frames 60',
          'screen build/films_%s_t.png 1' % name, 'tap RETURN 6', 'frames 90', 'tap RETURN 6', 'frames 90', 'tap RETURN 6', 'frames 330', 'down Q', 'frames 400', 'screen build/films_%s.png 1' % name, 'peek errors', 'peek state', 'peek pspd 2', 'sdhits'] + (['banks200 report'] if 'vz200' in name else [])
    out, rc = go(name, L); t = [int(x) for x in re.findall(r'until (?:ktail): reached at frame (\d+)', out)]; e = [int(x) for x in re.findall(r'until (?:film_end): reached at frame (\d+)', out)]
    lens = [b - a for a, b in zip(t, e)]; lens = lens[1:]; late = [lens[i] - 2 * PICS[i] + 1 for i in range(min(3, len(lens)))]
    tail = [l.strip() for l in out.split('\n') if 'NOT' in l or re.match(r'(errors|state|pspd|crash|sdhits)', l.strip(), re.I)]
    return '%-10s rc %d  film lengths %s (fields late %s), stopped by a key after %s | %s' % (name, rc, lens[:3], late, lens[3:], ' | '.join(tail))
def idle(_):
    film = ['until c_film 2500', 'until ktail 300', 'until film_end 3000', 'until title_page 300']     # (its code lies where the title's was: wait for the end first)
    L = ['sdlat 6000 500'] + HEAD + ['crash', 'vz release/VMAX.VZ', 'until bootfilm 4000', 'until ktail 300', 'frames 60', 'screen build/films_boot.png 1', 'until film_end 3500', 'until title_page 300'] + ['until demo_race 2500', 'frames 200', 'screen build/films_demo.png 1', 'until title_page 9000'] + film + ['until recs_for 2500', 'frames 60', 'screen build/films_recs.png 1',
         'until title_page 2500'] + film + film + ['until demo_race 2500', 'until title_page 9000', 'until c_film 2500', 'until ktail 200', 'frames 100', 'screen build/films_again.png 1', 'peek errors']
    out, rc = go('idle', L); return 'left alone: rc %d ' % rc + ', '.join('%s %s' % (a, 'NOT' if b else c) for a, b, c in re.findall(r'until (\w+): (NOT )?reached at frame (\d+)', out))
def slow(n):
    out, rc = go('slow%d' % n, ['sdlat 6000 500', 'sdspi %d' % n] + HEAD + ['crash', 'vz release/VMAX.VZ', *BOOT, 'frames 60'] + ['until demo_race 4000', 'frames 100', 'until title_page 9000'] + ['until recs_for 9000'] + ['peek rmode', 'peek errors'])
    return 'card interface of %d T: rc %d %s | %s' % (n, rc, ', '.join('%s %s' % (a, 'NOT' if b else c) for a, b, c in re.findall(r'until (\w+): (NOT )?reached at frame (\d+)', out)), ' | '.join(l for l in out.split('\n') if l.startswith(('rmode', 'errors'))))
CASES = [('plain', []), ('pieces', ['sdfrag 80']), ('standard', ['sdtype sc']), ('slowcard', ['sdlat 20000 1000']), ('vz200', ['machine vz200']), ('field312', ['fieldt 71136', 'joyif split']), ('slowspi', ['sdspi 13']), ('nojoy', ['joyif off']), ('strict', ['sdstrict on']), ('joybus', ['joyif bus']), ('joynoise', ['joyif noise']), ('joyzeros', ['joyif zeros'])]
with ThreadPoolExecutor(6) as ex:
    r = [ex.submit(case, c) for c in CASES if 'idle' not in sys.argv] + [ex.submit(idle, 0)] + [ex.submit(slow, n) for n in (14, 20)]
    for x in r: print(x.result(), flush=True)
