"""From the start to the bell with keys alone, no help, then the first steps in the turned castle.  Takes the pictures for CONCEPT.md   py tests/walk.py"""
import bot
for go in range(4):                                                                         # (she runs blind, and some runs end on a lance)
    z = bot.VZ(); z.shot('w0'); z.begin(); z('frames %d' % (1 + 9 * go)); n = 0; seen = set()
    while z.word('hx') < 628 and n < 900 and z.peek('hlife')[0]:
        near = n % 9 < 2; z.step('RF' if near else 'R'); n += 1; x = z.word('hx') // 64
        if x not in seen: seen.add(x); z.shot('w1_%d' % x)
    if z.word('hx') >= 628: break
    print('she died at', z.word('hx')); go < 3 and z.p.kill()
print('at the bell' if z.word('hx') >= 628 else 'NOT THERE', z.word('hx'), z.word('hy'), 'after %.1f s' % (n * 2 / 50), 'life', z.peek('hlife')); z.step('', 10)
for i in range(3): z.tap('F', 4, 26)
z.step('', 240); print('castle', z.peek('warm'), 'at', z.word('hx'), z.word('hy')); n = 0
while z.word('hx') > 460 and n < 500: z.step('L' + 'J' * (n % 24 < 12) + 'F' * (n % 9 < 2)); n += 1
print('then', z.word('hx'), z.word('hy')); z.shot('w3')
for w, l in ((1, [('t_gal', 330, 360), ('t_lib', 440, 184), ('t_wall', 150, 232)]), (0, [('gal', 300, 120), ('wall', 150, 272), ('clock', 926, 212), ('crypt', 260, 360), ('chap', 640, 176)])):
    if z.peek('warm') != [w]: z.put(600, 360); z('poke goto 1'); z('until play 400'); z('frames 130')
    for name, x, y in l: z.put(x, y); z('poke hinv 0'); z.step('R', 8); z.step('F', 5); z.step('', 1); z('until present 20'); z('poke hinv 0'); z('frames 2'); z.shot('p_' + name)
