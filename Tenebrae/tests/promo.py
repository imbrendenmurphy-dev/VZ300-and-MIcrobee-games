"""For tools/promo.py: films what tests/whole.py's player never does.  build/promo/more.vid: the map, the whole castle, travelling to the other one by coffin, the hound, the moth   py tests/promo.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, travel as T
z = T.begin(got=15); T.lie(z, T.A); T.all_used(z); [z('poke seen+%d 255' % i) for i in range(288)]; z('poke have 2'); z('poke level 6'); z('poke wax 212'); z.put(T.A[2] - z.ox - 90, T.A[3] - z.oy)
z('video build/promo/more.vid'); z.step('R', 60); z.step('', 30); z('tap E 5'); z('frames 90'); z('tap W 5'); z('frames 150'); z('tap E 5'); z('frames 50')
if not z.peek('atbed')[0]: z.goto(T.A[2] - z.ox); z.step('', 30)
z.tap('U', 5, 70)
i = (T.BD.index(T.C) - T.BD.index(T.A)) % len(T.BD) - 1; k = 'R' if i < 23 else 'L'
for _ in range(min(i, 44 - i + 1)): z.tap(k, 4, 26)
z('frames 40'); print('chosen', T.SHOWN(z), T.C[0]); z.tap('F', 5, 0); print(T.fly(z, 900), T.near(z, T.C)); z('frames 200'); z('videoend')
z.p.kill()
z = T.begin(got=15); z('poke level 6'); z('poke arm 1'); z('poke arms 7'); z.put(440, 272); z('poke hlife 12'); z('video build/promo/shape.vid'); z.step('', 10); z.step('D', 4); z.step('DJ', 4); z.step('', 6); print('hound', z.peek('hound'))
for n in range(60): z.step('L' if n < 60 else 'R', 2)
z.tap('U', 4, 10); z('videoend'); z.put(700, 272); z('video build/promo/moth.vid'); z.step('', 20); z.step('J', 8); z.step('', 3); z.tap('J', 4, 0); print('moth', z.peek('hmode')); [z.step('UL' if n % 40 < 25 else 'UR', 2) for n in range(70)]; z.step('', 40); z('videoend'); z.p.kill()
