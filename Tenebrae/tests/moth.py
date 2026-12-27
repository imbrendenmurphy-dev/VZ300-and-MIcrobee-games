"""How fast is it while she flies about, in both castles?  And the menus with a slow card, noisy ports.   py tests/moth.py"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
P = [(0, 600, 176), (0, 200, 272), (0, 900, 360), (1, 640, 360), (1, 900, 360), (1, 440, 184)]
def fly(q):
    w, x, y = q; r = random.Random(x + w); z = bot.VZ(); z.begin()
    if w: z('poke goto 1'); z('until turnview 400'); z('until play.frame 400'); z('frames 60')
    z('poke got 3'); z.put(x, y); z('poke errors 0'); z('snowreset'); z('tmark nfields'); k = 'R'; m = 0
    for i in range(700):
        z('poke hinv 9'); z('poke hlife 6'); mode = z.peek('hmode')[0]; m += mode == 3
        if i % 25 == 0: k = r.choice('LR'); v = r.choice(['U', 'U', '', 'D'])
        if mode == 3: z('poke dust 75'); z.step(k + v)
        else: z.step(k + ('J' if i % 6 < 3 else ''))
    s = z('tstats').splitlines()[0]; o = 'castle %d at %d %d: %s moth %d%% errors %d %s %s' % (w, x, y, s, m / 7, z.peek('errors')[0], z('sdhits').strip().split(':')[-1], z('snow').strip()[:40]); z.p.kill(); return o
def slow(extra):
    z = bot.VZ(*extra); z.begin(); z('frames 60'); z.tap('F', 6, 60); z('sdwbusy 900000'); z.put(700, 176); z('frames 60'); z.tap('F', 6, 60); z.goto(736); n = 0
    while not z.peek('noticet')[0] and n < 200: z('frames 2'); n += 1
    z('frames 30'); z('tap E 4'); m = 0
    t = z('until controls 200').strip(); z('frames 60'); z.shot('slow%d' % len(extra) + extra[-1][-4:].strip()); z('tap E 4'); z('frames 60'); x = z.word('hx'); z.step('R', 16); o = '%s: coffin %d fields, wax %d, she runs on %s, errors %d' % (extra, n * 2, z.word('wax'), z.word('hx') > x, z.peek('errors')[0]); z.p.kill(); return o
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as p:
        a = [p.submit(fly, q) for q in P] + [p.submit(slow, e) for e in (('sdlat 12000 900', 'sdfrag 5', 'joyif noise'), ('sdlat 6000 500', 'joyif bus'), ('sdtype sc', 'sdspc 8', 'joyif zeros'))]
        for q in a: r = q.result(); bad = 'errors 0' not in r or 'runs on False' in r; print('WRONG ' if bad else 'ok    ', r, flush=True)
    n = os.path.getsize('release/TENEBRAE.DAT'); print('ok     the file could lie in %d pieces of 96K; there is room for 341' % (n // 98304 + 1) if n / 98304 < 330 else 'ok     %.1f MB: in pieces of 192K or more it always fits the list of 341' % (n / 1e6) if n / 196608 < 341 else 'WRONG  no room left in the list of pieces (boot.asm, MAXEXT)')
    z = bot.VZ('sdlat 6000 500', 'sdfrag 1'); z('frames 200'); z.shot('scraps'); s = bytes(z.peek('$7000+288', 32)); z.p.kill()      # 32K scraps: too many, and it must say so
    t = ''.join(chr((c & 63) + (64 if c & 63 < 32 else 0)) for c in s); print('ok    ' if 'COPY IT AGAIN' in t else 'WRONG ', 'in 32K scraps it says:', t)
