"""Where the time goes, in a room of the turned castle: T-states a picture, by routine.   py tests/prof.py x y"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
x, y = int(sys.argv[1]), int(sys.argv[2]); r = random.Random(4); z = bot.VZ(); z.begin(); z.put(600, 176); z('poke goto 1'); z('until play 400'); z('frames 120'); z.put(x, y); z('tmark nfields'); z('tbusy $%X $%X' % (bot.SYM['play'], bot.SYM['present'])); z('prof 1'); n = 0
for i in range(70):
    k = r.randint(3, 14); n += k; z.step(''.join(k for k, p in (('RL'[i // 12 % 2], .9), ('J', .4), ('F', .35)) if r.random() < p), k)
    if i % 12 == 0: z('poke hlife 12')
f = 'build/t/prof%d.txt' % x; z('profsave ' + f); print(x, y, z('tstats').splitlines()[0], '\n', z('tbusystats').strip()[:300], '\n', ''.join(open(f).readlines()[:26])); z.p.kill()
