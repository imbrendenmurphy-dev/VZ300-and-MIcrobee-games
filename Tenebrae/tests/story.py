"""The films before the title and before a game, the title left alone, the fifteenth candle and its three endings, the last page, films in the test room.   py tests/story.py [part ...]"""
import sys, os, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q
from concurrent.futures import ThreadPoolExecutor
O = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_tale.sym') if len(l.split()) == 2}; T = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_test.sym') if len(l.split()) == 2}
ALL = [sum(1 << i for i in range(len(Q.W[k].items[w]))) if k in Q.W else 0 for w in (0, 1) for k in range(12)]; N = sum(bin(v).count('1') for v in ALL)
def ok(c, t): return ('ok     ' if c else 'WRONG  ') + t
def end(z, r): r.append(ok(z.peek('errors')[0] == 0, 'errors %d' % z.peek('errors')[0])); z.p.kill(); return r
A = lambda n: '$%X' % O[n]
def ov(z, n): z('until controls 100'); return z.peek(A(n))[0]                          # (at other times the canvases may lie there)
UN = lambda z, n: z.show(n, 2)[0] + 256 * z.show(n, 2)[1]
STRIP = lambda i: struct.unpack('<4H2B', open('build/ov_show.bin', 'rb').read()[bot.SHOW['STRIPS'] - 0xE000 + 16 * i:][:10])      # first unit, how many, where it goes on, how many from there, what kind, colours
TITLE = lambda z: 'reached' in z('until $%X 9' % bot.SHOW['asked_']) and z.show('rkind')[0] == 1 and z.show('rmsg')[0] == 0
def film(z, i): f = STRIP(i); return 'reached' in z('until $%X 200' % bot.SHOW['asked_']) and f[0] <= UN(z, 'ru') <= f[0] + f[1] and z.show('rkind')[0] == f[4]
def late(z): return 'late pictures %d, errors %d, snow %s' % (z.show('rlate')[0], z.peek('errors')[0], z('snow').split()[1])
fine = lambda s: s == 'late pictures 0, errors 0, snow 0'
def boot():
    r = []; z = bot.VZ(); r.append(ok(film(z, 0), 'switched on: the opening')); z('snowreset'); n = 0
    while not TITLE(z) and n < 60: z('frames 48'); n += 1
    a = late(z); z('frames 40'); z.shot('s_boot'); r.append(ok(38 < n < 48 and fine(a), 'after %d s the title: %s' % (n, a))); return end(z, r)
def skip():
    r = []; z = bot.VZ(); z.hold('F'); z('frames 90'); r.append(ok(TITLE(z), 'a key ends the opening; held down it does not begin a game as well')); z.step('', 10); z('poke saved 0'); z.tap('F', 6, 60)
    r.append(ok(film(z, 3), 'how it began')); z.tap('J', 6, 90); z.shot('s_skip'); r.append(ok(z.peek('hlife')[0] == 6 and z.peek('level')[0] == 0, 'skipped: the game')); return end(z, r)
def alone():
    r = []; z = bot.VZ(); z.title(); z('frames 860'); r.append(ok(not TITLE(z) and film(z, 1), 'nobody touches the title: it goes on by itself')); z.shot('s_alone'); z.tap('F', 6, 40); r.append(ok(TITLE(z) and z.peek('hlife')[0] == 0, 'a key: the title, not a game')); z('frames 860'); z.tap('R', 6, 40); r.append(ok(TITLE(z), 'any key'))
    z('poke saved 1'); z.tap('L', 4, 60); a = z.peek('choice')[0]; z.shot('s_two_'); z.tap('R', 4, 60); r.append(ok((a, z.peek('choice')[0]) == (1, 0), 'a saved game: the choice goes to and fro')); return end(z, r)
def prologue():
    r = []; z = bot.VZ(); z.title(); z('poke saved 0'); z.tap('F', 4, 10); f = film(z, 3); z('snowreset'); n = 0
    while n < 60 and UN(z, 'cn') > 30: z('frames 40'); n += .8
    a = late(z); z('frames 150'); r.append(ok(f and 40 < n < 50 and fine(a) and z.peek('hlife')[0] == 6, 'how it began, %.0f s to its end: %s' % (n, a))); z.shot('s_begin'); return end(z, r)
def at(z, all_=0, x=92):
    z('poke candles 14'); all_ and [z('poke items_got+%d %d' % (i, v)) for i, v in enumerate(ALL)]; z.at(Q.KEEP).put(x, 120); z('until controls 200'); [z('poke $%X 0' % (0xF000 + 11 * i)) for i in range(23)]; z('poke hinv 0'); z('frames 10')
def strike(z): z.hold(''); z.step('F', 4); z.step('', 40)
def there(z): z('until controls 100'); return bytes(z.peek('$E000', 9)) == open('build/ov_tale.bin', 'rb').read()[:9]
def lit():
    r = []; z = bot.VZ(); z.begin(); at(z); z.shot('s_lit'); z('poke candles 13'); z('frames 4'); strike(z); r.append(ok(not there(z), 'thirteen out: it is not there yet')); z.shot('s_not'); z('poke candles 14'); z('frames 6'); strike(z); r.append(ok(there(z) and ov(z, 'many') == 2, 'fourteen out: two ways')); z.shot('s_two')
    z.tap('D', 4, 8); a = ov(z, 'row'); z.tap('D', 4, 8); b = ov(z, 'row'); z.tap('U', 4, 8); c = ov(z, 'row'); r.append(ok((a, b, c) == (1, 0, 1), 'up and down: %s' % ((a, b, c),))); z('tap E 5'); z('frames 60'); r.append(ok(z.peek('goto')[0] == 0 and 'NOT' not in z('until play.frame 30'), 'E: not yet, and it is not asked again')); x = z.word('hx'); z.step('R', 20); z.step('', 6); r.append(ok(z.word('hx') > x + 20 and z.peek('css')[0] == 0, 'she runs on'))
    z.shot('s_back'); z.put(180 * 4, 44 * 4); z.turn(); z.at(Q.KEEP, 1); r.append(ok(1, 'turned over: nothing in the way')); return end(z, r)
M = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
def fourteenth():
    r = []; z = bot.VZ(); z.begin(); z.turn(); z('poke candles 13'); z.at(Q.TOMBS, 1).put(153 * 4, 34 * 4); z('until controls 200'); [z('poke $%X 0' % (0xF000 + 11 * i)) for i in range(23)]; z('poke hinv 0'); z.step('F', 4); z.step('', 50); z.shot('s_14'); r.append(ok(z.peek('candles')[0] == 14, 'the fourteenth, a candle nobody guards')); return end(z, r)
def owl():
    """what the Librarian says once nine, and once fourteen are out"""
    r = []
    for i, (c, last, all_, want) in enumerate(((9, 0, 0, 'g_end'), (12, 1, 0, 'g_rest'), (14, 1, 0, 'g_last'), (14, 1, 1, 'g_all'))):
        z = bot.VZ(); z.begin(); z('poke got 15'); z('poke arms 7'); z('poke have 15'); z('poke candles %d' % c); all_ and [z('poke items_got+%d %d' % (j, v)) for j, v in enumerate(ALL)]; last and z('poke items_got+%d %d' % (O['LASTAT'], O['LASTBIT'] if not all_ else ALL[O['LASTAT']]))
        z.at(5).put(600, 272); z.tap('U', 4, 60); z.tap('U', 4, 10); z.tap('F', 4, 20); z.shot('s_owl%d' % i); z('until controls 100'); a = z.word(A('says')); r.append(ok(a == O[want], '%d candles%s: %s' % (c, ', and everything' if all_ else '', want))); end(z, r)
    return r
def finish(i, all_):
    r = []; z = bot.VZ(); z.begin(); z('poke level 6'); at(z, all_); strike(z); m = ov(z, 'many'); r.append(ok(m == 2 + all_, '%d ways' % m)); all_ and z.shot('s_three'); [z.tap('D', 4, 8) for _ in range(i)]; z.tap('F', 4, 0); r.append(ok(film(z, 4 + i), 'its film')); z('snowreset'); n = 0
    while n < 60 and not z.show('cinef')[0]: z('frames 20'); n += .4
    z('frames 60'); z.shot('s_end%d' % i); a = late(z); r.append(ok(fine(a), 'after %.0f s the last page: %s' % (n, a))); r.append(ok(z.peek('css')[0] == (0 if i == 1 else 16), 'in its colours')); z('frames 1000'); z.shot('s_endb%d' % i); r.append(ok(z.show('cinef')[0] == 1 and fine(late(z)), 'it stays: %s' % late(z))); z.tap('F', 6, 90); r.append(ok(TITLE(z), 'and the title')); z.shot('s_after%d' % i); return end(z, r)
def room():
    r = []; z = bot.VZ(); z.title(); z.door(); z.tap('L', 4, 8); r.append(ok(z.peek('t_mode')[0] == 2, 'the test room: films')); z.tap('D', 4, 8); z.shot('s_room')
    for i in range(5):
        z.tap('F', 4, 60); a = film(z, 2 + i); z.tap('F', 4, 80)
        if i > 1: z.tap('F', 4, 90)
        r.append(ok(a and z.peek('t_mode')[0] == 2 and z.peek('testing')[0] == 0, 'film %d runs, and back' % i)); z.tap('R', 4, 8)
    z.shot('s_room2'); return end(z, r)
def scraps():
    """the same on a slow card, the file in many pieces"""
    r = []; z = bot.VZ('sdlat 12000 900', 'sdfrag 5', 'joyif noise'); z.begin(); at(z); strike(z); z.tap('F', 4, 0); f = film(z, 4); z('snowreset'); z('frames 900'); a = late(z); n = z.show('rlate')[0]; r.append(ok(f and n < 5 and a.endswith('errors 0, snow 0'), 'a slow card in scraps, a break every 160K (a few pictures late are allowed): %s' % a)); return end(z, r)
PARTS = dict(boot=boot, skip=skip, alone=alone, prologue=prologue, lit=lit, fourteenth=fourteenth, owl=owl, out=lambda: finish(0, 0), burn=lambda: finish(1, 0), carry=lambda: finish(2, 1), room=room, scraps=scraps)
def run(n):
    try: return n, PARTS[n]()
    except BaseException as e: import traceback; return n, ['WRONG  ' + traceback.format_exc()[-500:]]
if __name__ == '__main__':
    P = [p for p in PARTS if not sys.argv[1:] or p in sys.argv[1:]]
    with ThreadPoolExecutor(5) as p:
        for n, r in p.map(run, P): print('== ' + n); print('\n'.join(r), flush=True)
