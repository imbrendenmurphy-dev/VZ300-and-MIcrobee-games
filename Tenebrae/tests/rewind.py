"""She falls: the way back to the coffin, near and far, both ways up, and after a guardian.  How long, how smooth, whether it ends where it should.   py tests/rewind.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, re
from concurrent.futures import ThreadPoolExecutor
def one(q):
    nm, x, y, cx, cy, warm, skip = q; z = bot.VZ(); z.begin()
    if warm: z.turn()
    z.ox = z.oy = 0; z.put(x, y); x, y = z.word('hx'), z.word('hy')
    for n, v in (('restx', cx), ('resty', cy)): z('poke %s $%X' % (n, v & 255)); z('poke %s+1 $%X' % (n, v >> 8))
    z('poke errors 0'); z('poke hinv 0'); z('tmark nfields'); f0 = int(re.findall(r'\d+', z('until play.frame 9') or '0')[-1]); z('poke goto 2'); n = 0; z('until died 60')
    for i in range(12 if not skip else 3): z('frames 16'); nm in ('far', 'turned') and z('until controls 9') and z.shot('rw_%s%d' % (nm, i))
    if skip: z.tap('F', 4, 0)
    o = z('until play.frame 900'); f1 = int(re.findall(r'frame (\d+)', o)[-1]); st = z('tstats').strip().splitlines()[0]; z('frames 10'); z.shot('rw_%s_end' % nm); z('until controls 9')
    r = 'ok   ' if 'reached' in o and abs(z.word('hx') - cx) < 8 and abs(z.word('hy') - cy) < 14 and z.peek('errors')[0] == 0 and z.peek('hlife') == z.peek('lifemax') else 'WRONG'; e = z.peek('errors')[0]; at = z.word('hx'), z.word('hy'); z.p.kill(); return '%s %-7s from %s to %s: %.1f s; there %s; errors %d; pictures: %s' % (r, nm, (x, y), (cx, cy), (f1 - f0) / 50, at, e, st)
if __name__ == '__main__':
    J = [('near', 1300, 504, 1060, 504, 0, 0), ('far', 1924, 744, 1060, 504, 0, 0), ('across', 3000, 744, 1060, 504, 0, 0), ('turned', 1300, 744, 1760, 472, 1, 0), ('skipped', 1924, 744, 1060, 504, 0, 1), ('here', 1080, 504, 1060, 504, 0, 0)]
    with ThreadPoolExecutor(4) as p: print('\n'.join(p.map(one, J)))
