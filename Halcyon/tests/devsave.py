"""Does the DEV menu leave the game on the card alone?  A game is begun and written; then jumps and walks by the menu: not a byte of HALCYON.DAT may change.  Then the game goes on from the title.   py tests/devsave.py"""
import sys, hashlib; sys.path[:0] = ['tools', 'tests']
import voyage as V, whole as W, letters as LT, dev as D; S = V.S; sys.argv = ['x']
import importlib.util as u; sp = u.spec_from_file_location('td', 'tests/devmenu.py'); T = u.module_from_spec(sp); sp.loader.exec_module(T)
r = LT.Run('good'); f = r.sd + '/HALCYON.DAT'; h = lambda: hashlib.md5(open(f, 'rb').read()).hexdigest(); h0 = h()
r.begin((13, 77)); r.hold(['LEFT']); r.run(20); r.hold(()); r.do('down C'); r.run(6); r.do('up C'); r.waitfor('extra'); r.run(60); r.p.stdin.write('quit\n'); r.p.kill(); r.p.wait(); h1 = h(); assert h1 != h0, 'the game itself was not written'
def on(k):
    r.start(); r.log = []; r.down = set(); r.on(); r.run(300)
    if k == 'dev': r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); T.menu(r)
for line in (0, 3):
    on('dev'); r.do('poke $%X 1' % (S + 63), 'poke $%X %d' % (S + 64, line)); r.tap('FIRE'); r.waitfor('land'); W.Run.settle(r); r.run(100); r.do('down C'); r.run(6); r.do('up C'); r.waitfor('extra'); r.run(60); r.p.kill(); r.p.wait(); assert h() == h1, 'the DEV menu has written'
on('dev'); r.tap('CONCH', 8); r.run(120); r.tap('FIRE', 20); r.waitfor('land'); r.run(100); p = r.peek(S + 13)[0]; d = r.peek(S + 62)[0]; r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True)
assert p == 77 and d == 0, (p, d); print('nothing written by the menu; RETURN, SPACE, and the game goes on with its 77 pearls')
