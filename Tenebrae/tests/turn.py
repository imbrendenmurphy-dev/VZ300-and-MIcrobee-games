"""Rings the bell, falls onto the ceiling, rings it again.   py tests/turn.py"""
import bot
z = bot.VZ(); z.begin(); z.put(600, 176); z('poke hinv 250'); z.shot('d0'); print('at', z.goto(636)); z.shot('d1')
def ring(n):
    for i in range(3): z.tap('F', 4, 4); i == 0 and z.shot(n); z('frames 24')
    print(z('until turnview 200').strip()[-60:])
ring('d2'); z.shot('d3'); z('frames 16'); z.shot('d4'); z('frames 14'); z.shot('d5'); z('frames 18'); z.shot('d6'); print(z('until play 300').strip()); z('frames 4'); z.shot('d7'); print('falls from', z.word('hy')); z('frames 24'); z.shot('d8'); z('frames 80'); z.shot('d9'); print('stands at', z.word('hx'), z.word('hy'), 'warm', z.peek('warm'), 'mode', z.peek('hmode'))
z.goto(690); z.step('L', 2); z('poke hinv 100'); ring('e0'); z('until play 300'); z('frames 140'); z.shot('e1'); print('back at', z.word('hx'), z.word('hy'), 'warm', z.peek('warm'), 'errors', z.peek('errors'), z('sdhits').strip())
