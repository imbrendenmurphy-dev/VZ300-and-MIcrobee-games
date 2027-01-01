"""Films the game for the showcase.   py tests/promo.py 0 1 ... 10 | rec | scenes  -> build/promo/*.vid (+ .wav for rec)"""
import sys; sys.path[:0] = ['tools', 'tests/play']
import bot; from bot import *
def flight(k, seed=1):
    e = Emu(); e.start(k); e.do('video build/promo/f%d.vid' % k); o = play(e, 'expert', k, seed); e.do('videoend'); e.p.stdin.close(); print({a: b for a, b in o.items() if a != 'where'}, flush=True)
def cuts(k, pre):
    "the film after flight 5 or 8, MISSION COMPLETE's film first"
    e = Emu(); e.do('until reel 1500;frames 140;poke reached %d;tap SPACE 6;until menu 300;frames 60;tap SPACE 6' % k); e.do('until film 400;frames 60'); e.do('tap SPACE 6;until new_game 2500;frames 60;poke leave 1;frames 2;video build/promo/c%d.vid;frames 2600;videoend' % k); e.p.stdin.close()
def scenes():
    "the map of the flights, the options, the briefing of flight 5, the map in flight and the pause"
    e = Emu(); e.do('until reel 1500;frames 140;poke reached 10;tap SPACE 6;until menu 300;frames 60;video build/promo/s.vid;frames 40')
    t = lambda k, w: e.do('tap %s 4;frames %d' % (k, w))
    t('A', 60); t('A', 60); t('O', 60); t('P', 60); t('V', 60); t('SPACE', 60); t('V', 60); e.do('tap SPACE 6;frames 700;videoend'); e.p.stdin.close()
    from beta import go; e = go(4); [e.step(UP) for _ in range(90)]; e.do('joy 0 1F;joy 1 1F;video build/promo/m.vid;frames 20')
    for k in 'V SPACE J1RIGHT J1RIGHT SPACE V P'.split(): e.do('tap %s 4;frames 60' % k)
    e.do('videoend'); e.p.stdin.close()
if __name__ == '__main__': [scenes() if a == 'scenes' else cuts(int(a[3:]), 0) if a[:3] == 'cut' else flight(int(a)) for a in sys.argv[1:]]
