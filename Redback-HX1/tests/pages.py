"""The pages: the map's line, the options, pause, both ways of steering, what is saved.  py tests/pages.py PART ...   pictures to build/t/p_*.png"""
import sys; sys.path[:0] = ['tools', 'tests/play']
from bot import *
def v(e, n): return e.mem(SYM[n], 1)[0]
def shot(e, n): e.do('screen build/t/p_%s.png 2' % n)
def tap(e, k, w=12): e.do('tap %s 4;frames %d' % (k, w))
def menu():
    e = Emu(); e.do('until reel 1500;frames 140;tap SPACE 6;until menu 300;frames 60'); return e
def t_options():
    e = menu(); shot(e, 'map'); tap(e, 'O', 40); shot(e, 'options'); tap(e, 'RETURN'); a = v(e, 'level'); shot(e, 'hard'); tap(e, 'A'); tap(e, ','); b = v(e, 'smode'); shot(e, 'direct'); tap(e, 'A'); tap(e, 'SPACE'); c = v(e, 'outp'); tap(e, 'A'); tap(e, 'SPACE'); d = v(e, 'rotoff'); tap(e, 'A'); tap(e, 'SPACE', 40); shot(e, 'help1'); tap(e, 'SPACE', 40); shot(e, 'help2'); tap(e, 'SPACE', 40); tap(e, 'A'); tap(e, 'A'); tap(e, 'SPACE', 60); shot(e, 'map2')
    print('level', a, 'steering', b, 'sound', c, 'rotor off', d, '(2 1 1 1 wanted); errors', v(e, 'errors')); e.p.stdin.close()
def t_joystick():
    e = menu(); tap(e, 'J1ARM', 40); shot(e, 'joy'); tap(e, 'J1RIGHT'); a = v(e, 'level'); tap(e, 'J1DOWN'); tap(e, 'J1LEFT'); print('joystick: level', a, 'steering', v(e, 'smode'), '(2 1 wanted)'); e.p.stdin.close()
def t_saved():
    "is it there after switching off and on?  (written to a copy of the card)"
    import shutil; shutil.rmtree('build/t/card', ignore_errors=True); os.makedirs('build/t/card')
    for f in ('REDBACK.VZ', 'REDBACK.DAT'): shutil.copy('release/' + f, 'build/t/card')
    r = []
    for k in (0, 1):
        e = Emu(('sd build/t/card', 'sdsave on', 'vz build/t/card/REDBACK.VZ')); e.do('until reel 1500;frames 140;tap SPACE 6;until menu 300;frames 60')
        if k == 0: tap(e, 'O', 40); tap(e, 'SPACE'); tap(e, 'A'); tap(e, 'SPACE'); tap(e, 'A'); tap(e, 'A'); tap(e, 'SPACE'); [tap(e, 'A') for _ in range(3)]; tap(e, 'SPACE', 60)
        r.append((v(e, 'level'), v(e, 'smode'), v(e, 'rotoff'))); e.do('frames 50'); e.p.stdin.close(); e.p.wait()
    print('level, steering, rotor off: set', r[0], 'after starting again', r[1]); shutil.rmtree('build/t/card')
def t_pause():
    e = Emu(); e.start(0); [e.step(UP) for _ in range(80)]; s = e.step(0); shot(e, 'fly'); e.do('joy 0 1F;joy 1 1F'); a = s; tap(e, 'P', 200); shot(e, 'pause'); tap(e, 'A'); tap(e, 'A'); tap(e, 'SPACE'); m = v(e, 'smode'); tap(e, 'P', 30); s = e.step(0); shot(e, 'again')
    print('pause: moved', (s.px - a.px, s.py - a.py), 'fuel', a.fuel, s.fuel, 'steering', m, 'leave', s.leave); [e.step(0) for _ in range(20)]; e.do('joy 0 1F'); tap(e, 'P', 50); tap(e, 'Q'); e.do('tap SPACE 4'); print('left for the map:', e.do('until menu 100')); e.do('frames 60'); shot(e, 'left'); e.p.stdin.close()
def t_direct():
    os.environ['STEER'] = '1'; e = Emu(); e.start(0); [e.step(UP) for _ in range(60)]; r = []
    for n, k in (('up', UP), ('right', RIGHT), ('down', DOWN), ('left', LEFT), ('up right', UP | RIGHT), ('down left', DOWN | LEFT), ('down right', DOWN | RIGHT), ('up left', UP | LEFT)):
        a = e.step(0); t = None
        for i in range(50): s = e.step(k); t = i if t is None and s.hd8 == (dict(up=0, right=8, down=16, left=24).get(n) if ' ' not in n else {'up right': 4, 'down left': 20, 'down right': 12, 'up left': 28}[n]) * 8 else t
        r.append('%s: nose %d after %s, moved %d,%d' % (n, s.hd8 // 8, t, s.px - a.px, s.py - a.py))
    print('; '.join(r)); q = [e.step(0) for _ in range(60)][-1]; print('let go: speed', q.vx, q.vy, 'nose', q.hd8); e.p.stdin.close()
if __name__ == '__main__':
    for n in sys.argv[1:]: globals()['t_' + n]()
