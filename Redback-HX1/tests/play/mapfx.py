"""The map and the particles.  py tests/play/mapfx.py PART ...   pictures to build/t/m_*.png"""
import sys; sys.path[:0] = ['tools', 'tests/play']
from beta import *
XS = {l.split()[1]: int(l.split()[0], 16) for l in open('build/extra.sym') if len(l.split()) > 1}
def shot(e, n): e.do('screen build/t/m_%s.png 2' % n)
def tap(e, k, w=16): e.do('tap %s 4;frames %d' % (k, w))
def v(e, n, w=1): return int.from_bytes(e.mem(SYM[n], w), 'little')
def free(e): e.do('joy 0 1F;joy 1 1F')
def m_flight():
    "V in flight: three views, everything as it was afterwards"
    for k, n in ((0, 'a'), (10, 'b'), (2, 'c'), (4, 'd')):
        e = go(k); [e.step(UP) for _ in range(70)]; s = e.step(0); free(e); code = dumpc(e)
        tap(e, 'V', 30); ents = e.mem(0x7C00, 768); shot(e, n + '1'); tap(e, 'SPACE', 30); shot(e, n + '2'); tap(e, 'J1RIGHT', 30); shot(e, n + '3'); tap(e, 'SPACE', 40); shot(e, n + '4'); c0 = v(e, 'camx', 2), v(e, 'camy', 2)
        e.do('down A;down ,;frames 50;up A;up ,;frames 10'); shot(e, n + '5'); c1 = v(e, 'camx', 2), v(e, 'camy', 2); e.do('down Q;down M;frames 500;up Q;up M'); c2 = v(e, 'camx', 2), v(e, 'camy', 2); e.do('down A;down ,;frames 500;up A;up ,'); c3 = v(e, 'camx', 2), v(e, 'camy', 2)
        tap(e, 'SPACE', 20); tap(e, 'SPACE', 20); nm = ''
        for q in range(9): tap(e, 'J1LEFT', 16); nm += '%d ' % e.mem(XS['m_sel'], 1)[0]; q == 3 and shot(e, n + '7')
        same_ = e.mem(0x7C00, 768) == ents; tap(e, 'V', 12); t = e.step(0); shot(e, n + '6'); d = same(code, dumpc(e)); print('flight', k + 1, 'look', c0, c1, c2, c3, 'things untouched', same_, 'moved', t.px - s.px, t.py - s.py, 'fuel', s.fuel, t.fuel, 'errors', v(e, 'errors'), 'changed', d[:8], 'blades off', v(e, 'quietly'), 'chosen', nm, flush=True); [e.step(0) for _ in range(20)]; e.p.stdin.close()
def m_menu():
    "the campaign's map: V, and by the options with a joystick alone; pause -> map"
    e = Emu(); e.do('until reel 1500;frames 140;poke reached 5;tap SPACE 6;until menu 300;frames 60'); print('silent there: blades off', v(e, 'quietly')); shot(e, 'menu1'); e.do('frames 130'); shot(e, 'menu2'); tap(e, 'V', 60); shot(e, 'menu3'); tap(e, 'V', 60); shot(e, 'menu4')
    tap(e, 'J1ARM', 50); shot(e, 'opt'); [tap(e, 'J1DOWN') for _ in range(5)]; tap(e, 'J1FIRE', 60); shot(e, 'menu5'); tap(e, 'J1FIRE', 40); tap(e, 'J1FIRE', 40); shot(e, 'menu6'); tap(e, 'J1ARM', 50); shot(e, 'menu7'); tap(e, 'SPACE', 60); print('flight begins', e.do('until new_game 1500') if e.do('tap SPACE 6') is not None else 0); e.p.stdin.close()
    e = go(0); [e.step(UP) for _ in range(40)]; free(e); tap(e, 'P', 40); shot(e, 'pause'); tap(e, 'J1DOWN'); tap(e, 'J1FIRE', 40); shot(e, 'pmap'); tap(e, 'J1ARM', 20); s = e.step(0); print('pause, map, and on: leave', s.leave, 'rockets', s.rockets); tap(e, 'P', 40); [tap(e, 'A') for _ in range(4)]; tap(e, 'SPACE'); tap(e, 'Q'); [tap(e, 'Q') for _ in range(3)]; tap(e, 'SPACE', 20); e.step(0); print('rotor off by the menu:', v(e, 'rotoff'), v(e, 'quietly')); free(e); tap(e, 'T'); print('T again:', v(e, 'rotoff'), v(e, 'quietly')); e.p.stdin.close()
def m_fx():
    "each kind of particle"
    e = go(0); e.step(0); at(e, 560, 318); pk(e, 'hd8', 0); [e.step(0) for _ in range(12)]; n = 0
    e.do('poke $7C01 6')
    for i in range(60):
        pk(e, 'armour', 24); e.step(ROCK if i < 3 else GUNB)
        if i in (2, 5, 8, 11, 14, 18, 22, 26, 31, 40, 48, 58): shot(e, 'x%02d' % n); n += 1
    at(e, 700, 560); pk(e, 'armour', 4)
    for i in range(40): e.step(UP)
    shot(e, 'x12'); e.do('restore go'); [e.step(UP) for _ in range(12)]; shot(e, 'x13'); e.p.stdin.close()
def sheet(names, out, cols=4):
    from PIL import Image; o = Image.new('RGB', (cols * 388, -(-len(names) // cols) * 294))
    for i, n in enumerate(names): o.paste(Image.open('build/t/m_%s.png' % n).convert('RGB').resize((384, 290)), (i % cols * 388, i // cols * 294))
    o.save(out)
if __name__ == '__main__':
    for n in sys.argv[1:]: globals()['m_' + n]()
