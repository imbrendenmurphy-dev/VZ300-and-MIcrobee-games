"""Films the whole-game player (tests/journey.py) for the showcase, a step of the game at a time, from what journey.py kept before that step.   py tests/promo.py [STEP ...] -> build/promo/gNa.vid, gNb.vid ... (0 the first voyage ... 8 the end)"""
import sys, os; sys.path[:0] = ['tools', 'tests']
import journey as J, voyage as V, whole as W; from concurrent.futures import ThreadPoolExecutor
class Run(J.Run):
    reel = 0; n = 0; film = False
    def on(s):
        super().on()
        if s.film: s.reel += 1; s.do('video build/promo/g%d%s.vid' % (s.n, 'abcdefghijklmnopqrstuvwxyz'[s.reel - 1]))                  # (a new reel whenever the power has been off)
    def power(s): s.settle(); s.do('videoend'); super().power()
def one(n):
    r = Run('good'); r.name = 'promo%d' % n; r.n = n; bad = ''
    try:
        if n: r.p.kill(); r.p.wait(); V.shutil.copyfile('build/t/journey_%d.dat' % n, r.sd + '/HALCYON.DAT'); r.live = True
        r.film = True; r.p.kill(); r.p.wait(); r.start(); r.on(); n and (r.totitle(), r.run(60), r.tap('FIRE', 20), r.waitfor('land', 20), r.settle()); J.STEPS[n](r)
    except Exception as e: bad = '*** %s %s' % (type(e).__name__, str(e)[-300:])
    try: r.do('videoend')
    except Exception as e: bad += ' ' + str(e)[-100:]
    r.p.kill(); r.p.wait(); V.shutil.rmtree(r.sd, True); return '%d: %.0f s of play, beaten %d times %s' % (n, r.t / 50, r.dead, bad)
if __name__ == '__main__':
    with ThreadPoolExecutor(int(os.environ.get('AT', 4))) as ex:
        for s in ex.map(one, [int(a) for a in sys.argv[1:]] or range(9)): print(s, flush=True)
