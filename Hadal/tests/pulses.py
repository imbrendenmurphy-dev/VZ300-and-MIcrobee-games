"""Is a look at the speaker made every 207 T, wherever the film player is?  Which places are early or late, and what they add up to in a picture.
py tests/pulses.py [seconds in] [how many places]      CARD='sdspc 64|sdlat 6000 500'"""
import subprocess, os, re, sys, bisect, collections, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
at = int(sys.argv[1]) if len(sys.argv) > 1 else 20; f = 'build/t/pulses_%d.txt' % at; N = 48
open(f, 'w').write('\n'.join(['sdsave off', *os.environ.get('CARD', 'sdspc 64|sdlat 6000 500').split('|'), 'sd release', 'sym build/main.sym', 'vz release/HADAL.VZ', 'until reel.shown 900', 'frames %d' % (at * 50), 'watch 0x6800 0x6FFF', 'frames %d' % N, 'watch off']) + '\n')
o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; W = [((int(c) * 310 + int(d)) * 228 + int(e), int(p, 16)) for p, c, d, e in re.findall(r'write 68\w\w=\w\w pc=(\w+) \S* frame (\d+) line (\d+) t (\d+)', o)]
SY = sorted((int(l.split()[0], 16), l.split()[1]) for l in open('build/main.sym') if len(l.split()) == 2 and int(l.split()[0], 16) >= 0x4000); A = [a for a, _ in SY]
near = lambda a: 'blit' if 0x8000 <= a < 0x9000 else 'read' if 0xEE00 <= a < 0xF100 else '%s+%d' % (lambda q: (q[1], a - q[0]))(SY[bisect.bisect_right(A, a) - 1])
K = []; i = 0
while i + 1 < len(W): K.append(W[i]); i += 2 if W[i + 1][0] - W[i][0] < 100 else 1
G = collections.defaultdict(list); [G[near(a[1]) + ' -> ' + near(b[1])].append(b[0] - a[0]) for a, b in zip(K, K[1:])]; d = np.diff([k[0] for k in K]); pics = N / 3
print('%d looks, one every %.2f T; %.1f%% within 8 T; shortest %d, longest %d' % (len(K), d.mean(), 100 * (abs(d - 207) <= 8).mean(), d.min(), d.max()))
for k, v in sorted(G.items(), key=lambda t: -abs(sum(x - 207 for x in t[1])))[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]: print('%+6.0f T a picture  %5.1f times  %3d..%3d T  %s' % (sum(x - 207 for x in v) / pics, len(v) / pics, min(v), max(v), k))
