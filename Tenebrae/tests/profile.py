"""When does the films' player look at the speaker?  Every 184 T is right; here is what is not, and between which two places.   py tests/profile.py [slow | sc]"""
import sys, os, re, bisect, collections, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_show.sym') if len(l.split()) == 2}; NM = sorted((a, n) for n, a in SY.items() if a >= 0xE000 and n.split('.')[-1][:1].islower() | ('.' in n))
near = lambda a: '%04X' % a if not 0xE000 <= a < 0xF000 else (lambda q: '%s+%d' % (q[1], a - q[0]))(NM[bisect.bisect_right([v for v, _ in NM], a) - 1])
L = re.compile(r'write 68\w\w=(\w\w) pc=(\w+) \S* frame (\d+) line (\d+) t (\d+) BC=(\w+) DE=(\w+) HL=(\w+) ST=(\w+)')
CARD = dict(plain=[], slow=['sdlat 12000 900', 'joyif bus'], sc=['sdtype sc', 'joyif zeros'])
def one(at):
    z = bot.VZ(*CARD[KIND]); z('frames %d' % (at * 50 + 1)); z('watch 0x6800 0x6FFF regs'); o = z('frames 30'); z('watch off'); z.p.kill(); tk = SY['tk']; G = collections.Counter(); N = collections.Counter(); W = [((int(c) * 310 + int(d)) * 228 + int(e), int(p, 16), int(st, 16)) for _, p, c, d, e, _, _, _, st in L.findall(o)]
    who = lambda k: near(k[2]) + '*' if tk <= k[1] < tk + 12 else near(k[1]) if k[1] >= 0xE000 else 'read' if k[1] > 0xC000 else 'copy'
    for a, b in zip(W, W[1:]): q = who(a), who(b), b[0] - a[0]; G[q] += 1
    return len(W), G
KIND = (sys.argv[1:] or ['plain'])[0]
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, [2, 47, 85, 138]))
    A = sum((g for _, g in R), collections.Counter()); n = sum(q for q, _ in R); print('%d looks; %.1f T from one to the next; more than 12 T out: %.1f%%' % (n, sum(k[2] * v for k, v in A.items()) / n, 100 * sum(v for k, v in A.items() if abs(k[2] - 184) > 12) / n))
    for (a, b, d), v in sorted(A.items(), key=lambda t: -abs(t[0][2] - 184) * t[1])[:26]: print('%5d T  %4d x  %s -> %s' % (d, v, a, b))
