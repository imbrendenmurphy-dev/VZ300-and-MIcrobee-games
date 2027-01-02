"""Films the game for the showcase (tools/promo.py picks from it).   py tests/promo.py [JOB ...]  -> build/promo/JOB.vid and .wav, with the VZ's borders and its speaker
rec: from switching on, untouched, the whole round of the title and into a game;  m1 ... m6: a mile each, to its end, by the test pilot (tests/bot.py) with the keys alone;  outs: the sound test screens;
w1 ... w6: the same miles by the other way;  l1 ... l6: the six lost lanterns, found by the sonar and taken (begun a little before)"""
import sys, os, subprocess; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = 'build/promo/'; os.makedirs(P, exist_ok=True)
JOBS = ['rec', 'outs', *(k + str(m) for k in 'mwl' for m in range(1, 7))]; WAY = dict(m1='low', m2='low', m3='high', m4='high', m5='low', m6='low'); WAY.update({'w' + k[1]: dict(high='low', low='high')[v] for k, v in WAY.items()})
def lamp(m, roll):
    sys.path[:0] = ['tests', 'tools']; import lamps, script as Sc; c, t, y = lamps.AT[m]; j = Sc.AT[m, c] + t - 12
    a = ['until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % m, 'frames 60', 'tap SPACE 4', 'until foes_draw 3000', 'poke jump %d' % (j & 255), 'poke jump+1 %d' % (j >> 8)]
    for i in range(190): a += (roll if i == 12 else []) + (['down S'] if i == 62 else ['up S'] if i == 66 else []) + (['poke py %d' % (y - 2 & ~1)] if i < 100 else []) + (['down ,'] if i == 70 else ['up ,'] if i == 100 else []) + (['down SPACE'] if i % 40 == 2 else ['up SPACE'] if i % 40 == 30 else []) + ['until shaken 60']
    return a
def job(n):
    roll = ['wav %s%s.wav' % (P, n), 'video %s%s.vid border' % (P, n)]
    if n in WAY:
        s = open('tests/bot.py').read(); q = "    if last is not None and h > last: hurt.append(p)\n"; assert s.count(q) == 1 and s.count("busy = ' '.join(do('tbusystats')") == 1
        s = s.replace(q, "    if pics == 0: do(*ROLL)\n    " + q.strip() + "\n").replace("busy = ' '.join(do('tbusystats')", "do('frames 260', 'videoend', 'wavend'); busy = ' '.join(do('tbusystats')")
        sys.argv = ['tests/bot.py', 'P' + n, 'good', n[1], WAY[n]]; os.environ['EVERY'] = '99999'; exec(compile(s, 'bot', 'exec'), dict(__name__='bot', __file__=os.path.abspath('tests/bot.py'), ROLL=roll, FL=[])); return
    a = ['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', *([] if n[0] == 'l' else roll)]
    a += ['frames 17600', 'tap SPACE 6', 'frames 500', 'tap SPACE 6', 'frames 400'] if n == 'rec' else lamp(int(n[1]) - 1, roll) if n[0] == 'l' else ['until reel.shown 9000', 'frames 60', 'tap T 6', 'frames 900', 'tap A 6', 'frames 900', 'tap A 6', 'frames 900']
    open(P + n + '.txt', 'w').write('\n'.join(a + ['videoend', 'wavend', 'sdhits']) + '\n'); print(subprocess.run(['../VZonPC/vzemu.exe', P + n + '.txt'], capture_output=True, text=True).stdout[-300:])
if __name__ == '__main__':
    if sys.argv[1:2] == ['-']: job(sys.argv[2]); sys.exit()
    from concurrent.futures import ThreadPoolExecutor; J = sys.argv[1:] or JOBS
    with ThreadPoolExecutor(4) as ex:
        for n, o in zip(J, ex.map(lambda n: subprocess.run([sys.executable, 'tests/promo.py', '-', n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout, J)): print('==', n, o[-700:], flush=True)
