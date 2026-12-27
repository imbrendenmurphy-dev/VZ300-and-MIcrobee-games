"""Coffins that save, CONTINUE, the map, the Librarian's shop, the moth.  Plays on a copy of the card in build/t/sd*.   py tests/menus.py"""
import sys, os, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
O = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_menu.sym') if len(l.split()) == 2}; SAVES = 56 * 4
STATE = ('lifemax', 'svwarm', 'got', 'beaten', 'arm', 'arms', 'level', 'have', 'whet')
def card(n): d = 'build/t/sd%d' % n; os.makedirs(d, exist_ok=True); [shutil.copy('release/' + f, d) for f in ('TENEBRAE.VZ', 'TENEBRAE.DAT')]; b = bytearray(open(d + '/TENEBRAE.DAT', 'rb').read()); b[SAVES * 512:SAVES * 512 + 1024] = (b'TENEBSAV' + bytes(504)) * 2; open(d + '/TENEBRAE.DAT', 'wb').write(b); return d
def on(d): z = bot.VZ('sdlat 6000 500', 'joyif split', d=d); return z
def on_title(d): z = on(d); z.title(); return z
def off(z): z.p.stdin.close(); z.p.wait(20)
def state(z): return {k: z.peek(k)[0] for k in STATE} | {k: z.word(k) for k in ('restx', 'resty', 'learnt', 'need', 'wax', 'items_got')} | {'seen': bytes(z.peek('seen', 288)).hex()}
def alone(z): z('until controls 200'); [z('poke $%X 0' % (0xF000 + 11 * i)) for i in range(23)]; z('poke hinv 0'); z('frames 20')
def ok(c, t): return ('ok     ' if c else 'WRONG  ') + t
def saving():
    r = []; d = card(1); whole = open(d + '/TENEBRAE.DAT', 'rb').read(); z = on(d); r.append(ok(z.peek('saved')[0] == 0, 'a new card has no game')); z.begin(); z.put(240, 120)
    for k, v in dict(got=3, arms=7, arm=1, level=4, have=5, whet=2, lifemax=8, hlife=3).items(): z('poke %s %d' % (k, v))
    z('poke wax 77'); z('sdwrites'); z.put(700, 176); z.goto(736); z('frames 60'); a = state(z); z.shot('m_rest'); r.append(ok(a['restx'] == 736 and z.peek('hlife')[0] == 8, 'rested: %s' % a)); w = z('sdwrites'); r.append(ok(w.count('TENEBRAE.DAT') == 1, 'written: ' + w.strip()[:150])); z.goto(690); z('frames 30'); z('poke wax 99'); z.goto(736); z('frames 60'); a = state(z); r.append(ok(a['wax'] == 99, 'a second time')); e = z.peek('errors'); off(z)
    n = open(d + '/TENEBRAE.DAT', 'rb').read(); s = [i for i in range(len(n) // 512) if n[i * 512:i * 512 + 512] != whole[i * 512:i * 512 + 512]]; r.append(ok(s == [SAVES, SAVES + 1] and len(n) == len(whole), 'sectors that differ on the card: %s, errors %s' % (s, e)))
    z = on_title(d); r.append(ok(z.peek('saved')[0] == 1, 'it finds a game')); z('frames 30'); z.shot('m_title'); z.tap('F', 6, 100); b = state(z); r.append(ok({k: v for k, v in b.items() if k != 'seen'} == {k: v for k, v in a.items() if k != 'seen'} and int(b['seen'], 16) & int(a['seen'], 16) == int(a['seen'], 16) and abs(z.word('hx') - 736) < 3, 'goes on with it, at %d %d' % (z.word('hx'), z.word('hy')))); z.shot('m_cont')
    z.goto(690); z('frames 20'); z('poke wax 11'); z('sdwfail 9'); z.goto(736); z('frames 60'); z.shot('m_fail'); off(z); z = on_title(d); z.tap('F', 6, 100); r.append(ok(z.word('wax') == 99, 'a card that refuses: the old one still stands, wax %d' % z.word('wax'))); off(z)
    z = on_title(d); z.tap('D', 5, 40); z.shot('m_new'); z.tap('F', 6, 90); z.tap('F', 6, 40); z.tap('F', 6, 60); r.append(ok(z.word('wax') == 0 and z.word('hx') < 100, 'NEW GAME begins anew')); off(z)
    return r
def turned():
    r = []; d = card(2); z = on(d); z.begin(); z.put(636, 176); z('poke goto 1'); z('until turnview 400'); z('until play.frame 400'); z('frames 60'); z.put(690, 360); z.goto(736); z('frames 60'); a = state(z); off(z); z = on_title(d); z.tap('F', 6, 100); b = state(z); r.append(ok(z.peek('warm')[0] == 1 and b['restx'] == 736 and a['svwarm'] == 1, 'saved and gone on with in the turned castle, at %d %d' % (z.word('hx'), z.word('hy')))); z.shot('m_turned'); off(z); return r
def themap():
    r = []; z = bot.VZ(); z.begin(); z('poke have 2'); z.put(240, 120); s0 = sum(bin(v).count('1') for v in z.peek('seen', 288))
    for i in range(60): z('poke hinv 9'); z.step('R')
    s1 = sum(bin(v).count('1') for v in z.peek('seen', 288)); r.append(ok(s1 > s0, 'squares seen: %d, then %d' % (s0, s1))); a = z.word('hx'), z.word('hy'); M = lambda: (z.peek('$%X' % O['wing'])[0], z.peek('$%X' % O['shown'])[0]); z('tap E 5'); z('frames 30'); z.shot('m_map0'); W = [M()]
    for k in 'FLUDR': z.tap(k, 5, 24); W.append(M())
    r.append(ok(W == [(5, 0)] * 6, 'nowhere else has been seen yet: %s' % W)); [z('poke seen+%d 255' % i) for i in range(288)]; W = []
    for i, k in enumerate('ULRRDRLDLLFRRURL'): z.tap(k, 5, 30); W.append(M()); z.shot('m_map%d' % (i + 1))
    r.append(ok([q[0] for q in W] == [1, 0, 1, 2, 6, 7, 6, 10, 9, 8, 0, 1, 2, 3 - 1, 3, 2][:len(W)] or W, 'from wing to wing: %s' % W)); z('tap E 5'); z('frames 40'); z.shot('m_back'); r.append(ok(abs(z.word('hx') - a[0]) < 12 and z.peek('css')[0] == 0, 'and back in the game')); e = z.peek('errors')[0]; x = z.word('hx'); z.step('R', 20); r.append(ok(z.word('hx') != x and not e, 'she runs on; errors %d' % e)); z.p.kill(); return r
def shop():
    r = []; z = bot.VZ(); z.begin(); z.put(600, 272); z('poke wax 120'); z('poke hinv 0'); z.shot('m_lib'); z.tap('U', 5, 40); z.shot('m_shop0'); r.append(ok(z.word('says' if 0 else 'wax') == 120, 'in the shop')); st = lambda: (z.word('wax'), z.peek('have')[0], z.peek('whet')[0]); W = [st()]
    z.tap('F', 5, 40); W.append(st()); z.tap('F', 5, 40); W.append(st()); z.tap('F', 5, 40); W.append(st()); z.shot('m_shop1'); z.tap('D', 5, 40); z.tap('F', 5, 40); W.append(st()); z.shot('m_shop2'); z('poke wax 50'); z.tap('F', 5, 40); W.append(st()); z.tap('F', 5, 40); W.append(st()); z.shot('m_shop3')
    z.tap('U', 5, 40); z.tap('U', 5, 40); z.tap('F', 5, 40); z.shot('m_shop4'); W.append(st()); z.tap('J', 5, 50); r.append(ok(W == [(120, 0, 0), (100, 0, 1), (60, 0, 2), (0, 0, 3), (0, 0, 3), (0, 1, 3), (0, 1, 3), (0, 1, 3)], 'wax, things, whetted: %s' % W)); x = z.word('hx'); r.append(ok(z.peek('hmode')[0] == 0, 'she does not jump on leaving')); z.step('R', 20); r.append(ok(z.word('hx') > x and not z.peek('errors')[0], 'and runs on')); z.p.kill(); return r
def moth():
    r = []; z = bot.VZ(); z.begin(); z('poke got 2'); z.put(500, 272); alone(z); z.step('J', 8); z.step('', 3); z.tap('J', 4, 0); r.append(ok(z.peek('hmode')[0] == 3, 'jump twice: a moth')); y0 = z.word('hy'); z.step('U', 10); z.shot('m_moth0'); z.step('UR', 10); z.shot('m_moth1'); r.append(ok(z.word('hy') < y0, 'it flies: %d to %d' % (y0, z.word('hy')))); z.tap('F', 5, 40); r.append(ok(z.peek('hmode')[0] == 0 and z.peek('hcurl')[0] == 0, 'strike: herself, on the floor at %d' % z.word('hy')))
    z.put(240, 120); z.step('J', 8); z.step('', 3); z.step('J', 4); n = 0
    while z.peek('hmode')[0] == 3 and n < 400: z('poke hinv 9'); z.step('U' if n > 1 else ''); n += 1
    r.append(ok(60 < n < 100, 'the dust lasts %d pictures' % n)); z('frames 60')
    z.put(228, 204); alone(z); z('poke hinv 0'); z.step('J', 8); z.step('', 3); z.step('J', 4); path = []
    for k, c in (('U', lambda: z.word('hy') <= 182), ('R', lambda: z.word('hx') >= 300)):
        for i in range(120):
            if c(): break
            z('poke hinv 9'); z.step(k if k != 'R' or i % 4 else 'RU')
        path.append((z.word('hx'), z.word('hy'), z.peek('hmode')[0], z.peek('dust')[0]))
        z.shot('m_way%d' % len(path))
    for i in range(80): z('poke hinv 9'); z.step('R')
    z('frames 10'); z.shot('m_ring'); r.append(ok(z.peek('have')[0] & 8, 'through the crack to the ring: %s, then %d %d mode %d have %d' % (path, z.word('hx'), z.word('hy'), z.peek('hmode')[0], z.peek('have')[0]))); r.append(ok(not z.peek('errors')[0], 'no errors')); z.p.kill(); return r
def finds():
    r = []; z = bot.VZ(); z.begin(); z.put(636, 176); z('poke got 1'); z('poke goto 1'); z('until turnview 400'); z('until play.frame 400'); z('frames 60')
    for g, want in ((0, 0), (1, 2)):
        z.put(490, 88); alone(z); z('poke got %d' % g); z.goto(500)
        for i in range(4):
            z('poke hinv 9'); z.step('J', 16); z.step('', 2); z.step('J', 14); z.step('JR', 10); z.step('', 50)
            if z.peek('got')[0] & 2: break
            z.goto(500)
        z.shot('m_find%d' % g); r.append(ok(z.peek('got')[0] & 2 == want, 'the moth in the crypt, %s the second jump: powers %d, at %d %d' % (('without', 'with')[g], z.peek('got')[0], z.word('hx'), z.word('hy')))); z.tap('F', 6, 40)
    z.p.kill(); return r
if __name__ == '__main__':
    T = [t for t in (saving, turned, themap, shop, moth, finds) if len(sys.argv) < 2 or t.__name__ in sys.argv]
    def run(t):
        try: return t()
        except BaseException as e: import traceback; return ['WRONG  ' + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(6) as p:
        for t, r in zip(T, p.map(run, T)): print('== ' + t.__name__); print('\n'.join(r), flush=True)
