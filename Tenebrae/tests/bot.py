"""Plays the game through vzemu, with keys.  Used by turn.py, speed.py"""
import subprocess, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('build/t', exist_ok=True)
SYM = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
SHOW = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_show.sym') if len(l.split()) == 2}
KEYS = dict(L='M', R='COMMA', J='SPACE', F='S', U='Q', D='A')
class VZ:
    def __init__(s, *extra, d='release'):
        s.p = subprocess.Popen(['../VZonPC/vzemu.exe', '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1); s.held = set(); s.ox, s.oy = 1024, 384
        for l in ['sdsave ' + ('off' if d == 'release' else 'on'), 'sdspc 64', 'sdstrict on', 'sd ' + d, 'sym build/main.sym', *(extra or ['sdlat 6000 500', 'joyif split']), 'sdspi 13', 'crash $7800', 'vz %s/TENEBRAE.VZ' % d, 'until film 3000', 'frames 60']: s(l)
    def __call__(s, l):
        s.p.stdin.write(l + '\n'); s.p.stdin.flush(); o = []
        while True:
            q = s.p.stdout.readline()
            if not q: raise SystemExit('vzemu ended: ' + ''.join(o) + l)
            if q.strip() == '.': return ''.join(o)
            o.append(q)
    def peek(s, n, k=1): return [int(v, 16) for v in s('peek %s %d' % (n, k)).split(':')[1].split()]
    def word(s, n):
        """places are told in the dots of one wing: the Keep's, or at()'s"""
        a = s.peek(n, 2); v = a[0] | a[1] << 8; return v - (s.ox if n in ('hx', 'restx') else s.oy if n in ('hy', 'resty') else 0)
    def at(s, k, warm=0): s.ox, s.oy = k % 4 * 1024, (2 - k // 4 if warm else k // 4) * 384; return s
    def hold(s, ks=''):
        for k in set(KEYS): (k in ks) != (k in s.held) and s(('down ' if k in ks else 'up ') + KEYS[k])
        s.held = set(ks)
    def step(s, ks='', n=2): s.hold(ks); s('frames %d' % n)
    def tap(s, k, n=4, after=6): s.step(k, n); s.step('', after)
    def shot(s, n): s('screen build/t/%s.png 2' % n)
    def title(s): s.tap('F', 6, 60)                                                          # from the opening, with a key: the title
    def door(s): [s.tap(k, 4, 8) for k in 'LRLR']; s('tap E 5'); s('frames 40')              # from the title: the test room
    def show(s, n, k=1): return s.peek('$%X' % SHOW[n], k)                                   # what the player of the films (src/ov_show.asm) keeps
    def begin(s): s('poke saved 0'); s.tap('F', 6, 40); s('poke saved 0'); s.tap('F', 6, 70); s.tap('F', 6, 120); s.tap('F', 6, 60); s.tap('F', 6, 60)      # the opening, the title, how it began, two messages
    def put(s, x, y):
        """stands her at x, y (dots, rows): by way of waking up there"""
        for n, v in (('restx', x + s.ox), ('resty', y + s.oy)): s('poke %s $%X' % (n, v & 255)); s('poke %s+1 $%X' % (n, v >> 8))
        s.hold(''); s('poke goto 2'); s('frames 46'); s.peek('rwv')[0] and s.tap('F', 6, 0); s('until play.frame 600'); s('frames 30')
    def turn(s):
        """turns the castle over, from where the Keep's bell is"""
        w = s.peek('warm')[0]; s.at(5, w).put(636, 360 if w else 176); s('poke goto 1'); s('until turnview 400'); s('until play.frame 600'); s('frames 90'); assert s.peek('warm')[0] == 1 - w; return s.at(5, 1 - w)
    def goto(s, x, most=400):
        for i in range(most):
            h = s.word('hx')
            if abs(h - x) < 5: break
            s.step('R' if h < x else 'L')
        s.step('', 8); return s.word('hx')
