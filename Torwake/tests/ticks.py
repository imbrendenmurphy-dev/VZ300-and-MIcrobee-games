"""How evenly is the speaker looked after?  py tests/ticks.py [poke lines...]: the T-states between ticks, by who called."""
import subprocess, re, sys, collections
x = sys.argv[1:]
s = ['sdsave off','sdspc 64','sd release','sym build/main.sym','sdlat 6000 500','sdspi 13','vz release/TORWAKE.VZ','until OV_TITLE 3000', 'poke muson 0','frames 60','tap SPACE 6','frames 60','tap SPACE 8','frames 40','tap SPACE 8','frames 60'] + x + ['down ,','frames 50','watch $6800 $7FF0','frames 24']
open('build/t/k.txt','w').write('\n'.join(s)+'\n'); o = subprocess.run(['../VZonPC/vzemu.exe','build/t/k.txt'],stdout=-1,stderr=-2,text=True).stdout
last = None; who = '?'; rows = []
for l in o.splitlines():
    m = re.match(r'write (\w+)=(\w+) pc=(\w+) (\S*) *frame (\d+) line (\d+) t (\d+)', l)
    if not m: continue
    a, v, pc, n, f, ln, t = m.groups(); a = int(a,16); T = int(f)*70680 + int(ln)*228 + int(t)
    if a < 0x7000:
        w = who if n.startswith('tick') else re.sub(r'\+.*','',n or 'GENBLIT')
        if last is not None: rows.append((T-last, w, int(f), int(ln)))
        last = T
    elif a >= 0x7F00 and not n.startswith(('tickpoll','tickcode','tickv','tickeven')): who = n or pc
d = collections.defaultdict(list)
for g, w, f, l in rows: d[w].append(g)
for w, g in sorted(d.items(), key=lambda q: -len(q[1])): g.sort(); print('%3d units  ' % round(g[len(g)//2]/128), end=''); print('mean %5d ' % (sum(g)/len(g)), end=''); print('%-28s %4d ticks  min %6d  median %6d  max %6d' % (w, len(g), g[0], g[len(g)//2], g[-1]))
al = sorted(r[0] for r in rows); tot = sum(al); print('ticks a second %.0f; time in gaps over 3000 T: %.1f%%, over 6000 T: %.1f%%' % (len(al)/tot*3.5469e6, 100*sum(g for g in al if g>3000)/tot, 100*sum(g for g in al if g>6000)/tot))
if '-v' in sys.argv or True:
    print('longest:', [(r[0], r[1], r[3]) for r in sorted(rows, reverse=True)[:14]])
