"""Does the tone keep time inside a picture?  py tests/ticktime.py title|stand|walk|cave [pictures]
At every tick the wave's own place (HL') is set against the time that really went by: units of 1 T, + when the tone is behind.  Prints who falls behind or runs ahead, and one picture in full."""
import subprocess, re, sys, collections
sc = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
s = ['sdsave off', 'sdspc 64', 'sd release', 'sym build/main.sym', 'sdlat 6000 500', 'sdspi 13', 'joyif split', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 60']
if sc != 'title': s += ['tap SPACE 8', 'frames 60'] * 4 + ['poke quest 7', 'poke lifemax 8', 'poke ages 3', 'poke hlife 8']
if sc == 'cave': s += ['poke hx 134', 'poke hx+1 0', 'poke hy 186', 'poke hy+1 0', 'frames 60', 'down Q', 'frames 60', 'up Q']
if sc != 'title': s += ['frames 150']
if sc == 'walk': s += ['down COMMA', 'frames 30']
s += ['until present 60', 'watch $6800 $6800 regs', 'watch $7F00 $7FF0', 'frames %d' % (2 * n)]; open('build/t/tt_%s.txt' % sc, 'w').write('\n'.join(s) + '\n')
o = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/tt_%s.txt' % sc], stdout=-1, stderr=-2, text=True).stdout
who = '?'; last = None; d = collections.defaultdict(list); pics = [[]]; whole = 0; cur = 0
for l in o.splitlines():
    m = re.match(r'write (\w+)=(\w+) pc=(\w+) (\S*) *frame (\d+) line (\d+) t (\d+)(?: BC=(\w+) DE=(\w+) HL=(\w+))?', l)
    if not m: continue
    T = int(m[5]) * 70680 + int(m[6]) * 228 + int(m[7]); nm = m[4]
    if not m[10]:
        if not nm.startswith(('tick', 'poll')): who = nm
        continue
    h, st = int(m[10], 16), int(m[9], 16); w = who if nm.startswith('tickv') else re.sub(r'\+.*', '', nm) or 'GENBLIT end'
    if nm.startswith('present'): pics.append([])
    if last is not None and full:
        dt = T - last[0]; want = full * dt / 1000; got = (h - last[1]) & 65535; e = (want - got + 32768) % 65536 - 32768; e = e * 1000 / full; d[w].append((e, dt)); pics[-1].append((e, dt, w, int(m[6])))
    if w == 'GENREAD' or nm.startswith('tickv'): full = st
    elif last is None: full = 0
    last = T, h
np = max(1, len(pics))
for w, g in sorted(d.items(), key=lambda q: -abs(sum(x[0] for x in q[1])))[:16]: k = sorted(x[0] for x in g); print('%-24s %5d ticks, behind by %+6d T (%+d to %+d), %+6d a picture; %5d T apart' % (w, len(g), k[len(k) // 2], k[0], k[-1], sum(k) / np, sum(x[1] for x in g) / len(g)))
print('a picture:', ' '.join('%+d' % sum(x[0] for x in p) for p in pics[1:16]))
p = pics[len(pics) // 2]; c = 0; out = []
for e, dt, w, ln in p:
    c += e
    if abs(e) > 500: out.append('%s@%d %+d=%+d' % (w, ln, e, c))
print('one in full:', ' | '.join(out))
