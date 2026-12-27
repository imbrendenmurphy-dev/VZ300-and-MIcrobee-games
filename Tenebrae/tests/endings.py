"""Films the three endings as the VZ shows them, from the test room, to the last page and half way round again -> build/promo/end_NAME.vid, .wav   py tests/endings.py
(then: py tools/promo.py index end_out 60)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
def one(i):
    n = ('out', 'burn', 'carry')[i]; z = bot.VZ(); z.title(); z.door(); z.tap('L', 4, 8); z.tap('D', 4, 8); [z.tap('R', 4, 8) for _ in range(2 + i)]; z.tap('F', 4, 0); z('video build/promo/end_%s.vid border' % n); z('wav build/promo/end_%s.wav' % n); z('snowreset'); f = 0
    while f < 4000 and not z.show('cinef')[0]: z('frames 10'); f += 10
    z('frames 1150'); r = '%s: the last page after %d fields, late pictures %d, errors %d, %s' % (n, f, z.show('rlate')[0], z.peek('errors')[0], z('snow').strip()[:40]); z('wavend'); z('videoend'); z.p.kill(); return r
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as e: [print(q) for q in e.map(one, range(3))]
