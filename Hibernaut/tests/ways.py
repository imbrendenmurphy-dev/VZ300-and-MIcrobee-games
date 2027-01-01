"""py tests/ways.py [way ...]    from switching on to playing: what fire does in each film, the menu, no saved game and one, a card too slow for films, no joystick interface.  Pictures in build/ways.png"""
import sys, os, subprocess; sys.path[:0] = ['tests', 'tools']; import films as Fi
from films import *
C = {n: i for i, n in enumerate(N)}; P_ = S('player')
class V:
    def __init__(s, tag, card=BASE, sd='release', saved=None):
        s.p = subprocess.Popen(['../VZonPC/vzemu.exe', '-i'], stdin=-1, stdout=-1, stderr=-2, text=True, bufsize=1); s.tag = tag; s.n = 0; s.log = []
        for l in ['sdsave off', 'sdstrict on', *card, 'sd ' + sd, 'sym build/main.sym', 'crash $7800', 'vz %s/HIBERNAU.VZ' % sd]: s(l)
    def __call__(s, l):
        s.p.stdin.write(l + '\n'); s.p.stdin.flush(); o = ''
        while True:
            q = s.p.stdout.readline()
            if not q or q.strip() == '.': break
            o += q
        if 'CRASH' in o or not q: s.log.append('CRASH ' + o[-300:])
        return o
    def peek(s, a): return int(s('peek %s' % (a if isinstance(a, str) else a)).split(':')[1].split()[0], 16)
    def clip(s): return N[s.peek(P_['clip'])] if s.peek('BUF_LIVE') else ''
    def tap(s, k, n=6): s('down ' + k); s('frames %d' % n); s('up ' + k)
    def shot(s, w): s('screen build/t/way_%s%d_%s.png 2' % (s.tag, s.n, w)); s.n += 1
    def film(s, w, after=30): s('frames %d' % after); s.shot(w); c = N[s.peek(P_['clip'])]; s.log.append('ok %s' % w if c == w else 'WRONG: %s, not %s' % (c, w))
    def playing(s, w='play'): s('frames 150'); s.shot(w); [(s.tap('S'), s('frames 50')) for _ in range(12)]; o = s('until play.ctl 200'); s.log.append('NOT PLAYING' if 'NOT' in o else 'plays')
def new(z, k='SPACE'):
    z('until films_go 3000'); z.film('intro', 700); z.tap(k); z.film('title'); z.tap(k); z.film('wake', 150); z.tap(k); z.playing()
def way(w):
    if w in ('SPACE', 'S', 'J1FIRE', 'J1ARM'): z = V(w, BASE + ['joyif split']); new(z, w)
    elif w in ('off', 'bus', 'noise', 'zeros'): z = V(w, BASE + ['joyif ' + w]); new(z)
    elif w == 'late': z = V(w, ['sdspc 64', 'sdspi 13', 'sdlat 45000 20000']); o = z('until OM_TITLE 4000'); o = z('until %d 6000' % S('ov_menu')['title.frame']); z('frames 60'); z.shot('old'); z.log.append('nofilm %d rmode %d %s' % (z.peek('nofilm'), z.peek('rmode'), o.strip()[-60:])); z.tap('S'); z('frames 200'); z.shot('oldfilm'); z.tap('S'); z.playing()
    elif w == 'loop':
        z = V(w); z('until films_go 3000'); z('sym build/player.sym'); seen = []
        for i in range(7): z('until arm 400'); seen.append(N[z.peek('clip')]); o = z('until cend 3200')
        z.log += ['%s' % seen]
    elif w == 'wakeend': z = V(w); z('until films_go 3000'); z('frames 50'); z.tap('S'); z('frames 40'); z.tap('S'); z('frames 100'); z.film('wake'); z('frames 700'); z.playing()
    else:                                                                                # a saved game: put on a copy of the card
        d = 'build/t/sdw_' + w; os.makedirs(d, exist_ok=True); import shutil; [shutil.copy('release/' + f, d) for f in ('HIBERNAU.VZ', 'HIBERNAU.DAT')]
        if not os.path.exists('build/t/save.bin'): return w + ': no build/t/save.bin (tests/saving.py makes it)'
        with open(d + '/HIBERNAU.DAT', 'r+b') as f: f.seek(18 * 2048); f.write(open('build/t/save.bin', 'rb').read())
        z = V(w, BASE + ['joyif split'], d); z('until films_go 3000'); z('frames 60'); z.tap('S'); z.film('title'); z.tap('S'); z.film('menu', 40)
        if w == 'goon': z.tap('A'); z('frames 20'); z.shot('down'); z.tap('Q'); z('frames 20'); z.shot('up'); z.tap('S'); z.playing()
        if w == 'new': z.tap('J1DOWN'); z('frames 20'); z.shot('down'); z.tap('J1FIRE'); z.film('wake', 100); z.tap('S'); z.playing()
    r = '%-8s %s   %s' % (w, '; '.join(z.log), z('sdhits').strip()); z.p.kill(); return r
WAYS = ['SPACE', 'S', 'J1FIRE', 'J1ARM', 'off', 'bus', 'noise', 'zeros', 'late', 'loop', 'wakeend', 'goon', 'new']
if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '-': print(way(sys.argv[2])); sys.exit()
    from concurrent.futures import ThreadPoolExecutor; import glob; [os.remove(f) for f in glob.glob('build/t/way_*.png')]; ws = sys.argv[1:] or WAYS
    with ThreadPoolExecutor(6) as ex: [print(o, flush=True) for o in ex.map(lambda c: subprocess.run([sys.executable, 'tests/ways.py', '-', c], stdout=-1, stderr=-2, text=True).stdout.strip()[-700:], ws)]
    subprocess.call([sys.executable, 'tests/sheet.py', 'build/ways.png', '8', *[f for w in ws for f in sorted(glob.glob('build/t/way_%s[0-9]*.png' % w))]])
