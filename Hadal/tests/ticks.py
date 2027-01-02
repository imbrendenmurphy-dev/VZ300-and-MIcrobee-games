"""Where is the speaker left alone too long?  A tick is due every 512 T.  Plays a mile with fire held, logs every speaker write with who made it, and
lists the gaps over 900 T by the two calls at their ends, with how much of all time they take; and how well the count of time agrees with the sync.
py tests/ticks.py [miles, as 0,2,3] [pictures at each of 5 places]"""
import subprocess, re, os, sys, bisect, collections, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ms = [int(c) for c in (sys.argv[1] if len(sys.argv) > 1 else '0,2,3,5').split(',')]; fr = int(sys.argv[2]) if len(sys.argv) > 2 else 50
S = sorted((int(l.split()[0], 16), l.split()[1]) for l in open('build/main.sym') if len(l.split()) == 2 and int(l.split()[0], 16) >= 0x4000); A = [a for a, _ in S]; SY = {n: a for a, n in S}; near = lambda a: (lambda q: '%s+%d' % (q[1], a - q[0]))(S[bisect.bisect_right(A, a) - 1])
LINE = re.compile(r'write 68\w\w=(\w\w) pc=(\w+) \S* frame (\d+) line (\d+) t (\d+) BC=(\w+) DE=(\w+) HL=(\w+) ST=(\w+) (\w+)')
SDK = os.environ.get('CARD', 'sdspc 64|sdlat 6000 500').split('|')
def one(m):
    f = 'build/t/k_%d.txt' % m; c = ['sdsave off', 'sdstrict on', *SDK, 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % m, 'frames 30', 'tap SPACE 4', 'frames 80', 'tap SPACE 4', 'frames 60', 'down SPACE']
    for i in range(5): c += ['poke inv 250', 'frames 220', 'poke inv 250', 'frames 220', 'poke inv 250', 'watch 0x6800 0x6FFF regs', 'frames %d' % (2 * fr), 'watch off']
    open(f, 'w').write('\n'.join(c) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
    if 'crash' in o.lower(): print('CRASH?', [l for l in o.splitlines() if 'crash' in l.lower()][:3])
    return [(int(a, 16), int(b, 16), (int(c_) * 310 + int(d)) * 228 + int(e), int(g, 16), int(h, 16), int(i, 16), int(j, 16)) for a, b, c_, d, e, _, g, h, i, j in LINE.findall(o)]
def who(w):
    pc, st, s2 = w[1], w[5], w[6]; a = pc if not (SY['tickcode'] <= pc < SY['tickv'] + 40) else st; return ('blit' if a >= 0x8000 and a < 0x9000 else 'read' if 0x7BD0 <= a < 0x7F00 else near(a))
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, ms))
    for m, L in zip(ms, R):
        g = collections.Counter(); n = collections.Counter(); tot = bad = 0; h = []; syn = []; last = None
        for x, y in zip(L, L[1:]):
            d = y[2] - x[2]
            if not 0 < d < 80000: continue
            tot += d; h.append(d)
            if SY['flip.on'] <= y[1] < SY['blit_ret'] and x[3] == y[3] and y[3]: q = (y[4] - x[4] - x[3] * d / 512 + 32768) % 65536 - 32768; syn.append(q / y[3])
            if d > 900: k = who(x) + ' -> ' + who(y); g[k] += d; n[k] += 1; bad += d - 512
        h = np.array(h); print('mile %d: %d looks, one every %.0f T; alone over 900 T %.1f%% of the time; longest %d' % (m + 1, len(h), h.mean(), 100 * bad / tot, h.max())); q = np.array(syn); print('   at the sync the count was put right by %.1f ticks (middle), %.1f typically' % (np.median(q), np.median(abs(q - np.median(q)))) if len(q) else '')
        for k, v in g.most_common(16): print('   %5.2f%%  %4d x %5d  %s' % (100 * v / tot, n[k], v // n[k], k))
