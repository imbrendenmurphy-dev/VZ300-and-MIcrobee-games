"""Jumps to each guardian by the DEV menu, and beats it with what the menu gives.   py tests/devboss.py"""
import sys; sys.path[:0] = ['tools', 'tests']
import devmenu as T, whole as W, voyage as V; from concurrent.futures import ThreadPoolExecutor
S = V.S
class Run(W.Run):
    def __init__(r): r.kind = 'good'; r.start(); r.log = []; r.down = set(); r.t = 0; r.ev = []; r.shot = 0; r.joy = False; r.name = 'boss'
def one(i):
    r = Run()
    try:
        r.do('sdsave off', 'sdstrict on', 'sdspi 13', *V.KINDS['good'], 'sd release', 'crash $7800', 'vz release/HALCYON.VZ'); r.run(300); r.do('down CTRL'); r.run(4); r.do('down D'); r.run(8); r.do('up D'); r.run(4); r.do('up CTRL'); T.menu(r); r.tap('RIGHT'); r.run(12)
        for _ in range(i): r.tap('DOWN'); r.run(12)
        r.tap('FIRE'); r.waitfor('land'); r.settle(); r.tools(); r.fight(i + 1); o = r.ev[-1]
        if i < 5: q = next(w for w in W.AR.BY[r.key_()].whos(0, 0) if w[0] == 1); r.way((q[1], q[2] + 9)); r.go((q[1], q[2] + 9), 6); r.face(*q[1:3]); r.tap('FIRE'); W.film(r); assert r.has('M%d' % (i + 1)); o += ', and the knot is tied'
        return T.P[1][1][i][0], o
    except Exception as e: return T.P[1][1][i][0], '*** %s %s' % (type(e).__name__, str(e)[-200:])
    finally: r.p.kill()
if __name__ == '__main__':
    bad = 0
    with ThreadPoolExecutor(6) as ex:
        for n, o in ex.map(one, range(6)): print(n, o, flush=True); bad |= '***' in o
    sys.exit(bad)
