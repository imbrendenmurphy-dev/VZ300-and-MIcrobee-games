"""Pictures of the new things, for looking at -> build/t/l_*.png and build/t/look.png   py tests/look.py"""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
def arms(z):
    z.put(60 * 4, 120)
    for a in (0, 1, 2):
        z('poke arm %d' % a); z('poke arms 7'); z('poke goto 3'); z('frames 20')
        for i in range(3):
            z('until play.frame'); z('poke atkt %d' % (z.peek(('AR_P1', 'AR_P2', 'AR_LO')[i])[0] + (i < 2))); z('poke hinv 0'); z('until present 9'); z('until play.frame 9'); z.shot('l_a%d%d' % (a, i))
def guard(z): z.put(84 * 4, 120); z.goto(352); z('poke hinv 200'); z.shot('l_g0'); [(z('frames 9'), z('poke hinv 0' if i % 2 else 'poke hinv 0'), z.shot('l_g%d' % (i + 1))) for i in range(5)]
def singer(z): z.put(640, 176); [(z('frames 30'), z('poke hinv 0'), z.shot('l_s%d' % i)) for i in range(6)]
def loft(z): z.put(600, 176); z('frames 20'); z.shot('l_o0'); z.tap('U', 6, 40); z.shot('l_o1'); [(z('frames 24'), z.shot('l_o%d' % (i + 2))) for i in range(4)]
def one(f): z = bot.VZ(); z.begin(); f(z); r = f.__name__, z.peek('errors'), z.peek('level'), z.peek('wax', 2); z.p.kill(); return r
if __name__ == '__main__':
    F = [arms, guard, singer, loft]
    with ThreadPoolExecutor(4) as p: [print(r) for r in p.map(one, F)]
    n = ['l_a%d%d' % (a, k) for a in range(3) for k in range(3)] + ['l_g%d' % i for i in range(6)] + ['l_s%d' % i for i in range(6)] + ['l_o%d' % i for i in range(6)]
    subprocess.check_call([sys.executable, 'tools/sheet.py', 'build/t/look.png', '6', *['build/t/%s.png' % i for i in n if os.path.exists('build/t/%s.png' % i)]])
