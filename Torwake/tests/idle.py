"""Left alone, what does he do?  A picture every eighth of a second of his own corner (build/t/idle.png): with the glass, and before he has it.
And: does he stop at once when a key goes down, is the picture still on time, no snow?   py tests/idle.py"""
import sys, re; sys.argv = ['x', '0']; sys.path[:0] = ['tests', 'tools']; import bot as B, paint as P
from PIL import Image
E = B.E
def q(c):
    E.stdin.write(c + '\n'); E.stdin.flush(); o = []
    while True:
        l = E.stdout.readline().rstrip()
        if l.endswith('.') and l[:-1].strip() == '': return ' '.join(o)
        o.append(l)
B.begin(0, *P.START); rows = []; peek = lambda n: int(re.search(r': (\w\w)', q('peek ' + n))[1], 16); bad = []
for quest in (7, 0):
    for n, v in dict(quest=quest, lifemax=8, hlife=8, ages=3 if quest else 0).items(): q('poke %s %d' % (n, v))
    q('down COMMA'); q('frames 12'); q('up COMMA'); q('frames 4'); q('poke idle 60'); q('snowreset'); q('tmark nfields'); im = []; seen = set()
    while len(im) < 72:
        q('until blit_ret 60'); q('until blit_ret 60'); q('screen build/t/_id.png 1'); im.append(Image.open('build/t/_id.png').convert('RGB').crop((100, 52, 148, 96)).copy()); seen.add(peek('pastimes'))
    print('glass' if quest else 'no glass', '| drawings', sorted(seen), '|', q('tstats')[:300], '|', q('snow'), '| errors', peek('errors')); rows.append(im)
    q('down A' if 0 else 'down COMMA'); q('frames 6'); i = peek('idle'); q('up COMMA'); i > 3 and bad.append('goes on while we walk: %d' % i)
    len(seen) < 6 and bad.append('not all drawings seen')
w, h = rows[0][0].size; S = Image.new('RGB', (w * 18, h * 8))
for r, im in enumerate(rows):
    for k, x in enumerate(im): S.paste(x, (k % 18 * w, (r * 4 + k // 18) * h))
S.resize((S.width * 2, S.height * 2), 0).save('build/t/idle.png'); print('BAD ' + '; '.join(bad) if bad else 'OK')
