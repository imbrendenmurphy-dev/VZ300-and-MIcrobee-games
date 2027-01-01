"""The HX-1 shot down.  py tests/play/crash.py PLACE ...   film strips to build/t/crash_*.png, how long it takes, and whether all is as it was afterwards"""
import sys; sys.path[:0] = ['tools', 'tests/play']
from mapfx import *
from PIL import Image
PL = dict(sand=(0, 700, 600, 12), jungle=(4, 1560, 436, 12), sea=(0, 60, 500, 12), stage=(2, 0, 0, 0), top=(0, 900, 27, 12), edge=(4, 1900, 990, 12), town=(9, 1010, 760, 12), last=(0, 700, 600, 12))
def one(n):
    k, x, y, h = PL[n]; e = go(k); e.step(0)
    if h: at(e, x, y, h)
    for i in range(30): pk(e, 'armour', 24); e.step(UP)
    c0 = dumpc(e); s = e.step(UP); L = s.lives
    if n == 'last': pk(e, 'lives', 1); L = 1
    pk(e, 'armour', 1); shot_on(e, s); fr = []; path = []; f0 = None; hit = None; late = 0; p = s
    for i in range(260):
        s = e.step(UP); late += s.frame - p.frame > 3; p = s
        if s.dead_t and f0 is None: f0 = s.frame; i0 = i
        if f0 is None: continue
        if s.dead_t == 255: path.append((s.px, s.py, s.alt, s.gh))
        elif hit is None: hit = s.frame; ih = i
        if (i - i0) % 5 == 0 and len(fr) < 28: e.do('screen build/t/cr_%s_%d.png 2' % (n, len(fr))); fr.append(len(fr))
        if not s.dead_t or s.leave: break
    out = 0; n_ = i - i0
    for i in range(0 if s.leave else 30): q = e.step(UP); out += bool(q.dead_t)
    d = same(c0, dumpc(e)); print('%-6s falls %.1f s (%d pictures), all %.1f s (%d); lives %d -> %d leave %d; drifted %d, %d; fell from %d to %d; water %d; pictures over 3 fields %d; read errors %d; dead again %d; changed %s' % (n, (hit - f0) / 50, ih - i0, (s.frame - f0) / 50, n_, L, s.lives, s.leave, path[-1][0] - path[0][0], path[-1][1] - path[0][1], path[0][2], path[-1][2], e.mem(CS['water'], 1)[0], late, v(e, 'errors'), out, [a for a in d if not a.startswith('0x64') and not a.startswith('0x65')][:8]), flush=True); e.p.stdin.close()
    W = 7; o = Image.new('RGB', (W * 260, -(-len(fr) // W) * 198))
    for i in fr: o.paste(Image.open('build/t/cr_%s_%d.png' % (n, i)).convert('RGB').resize((256, 194), 0), (i % W * 260, i // W * 198))
    o.save('build/t/crash_%s.png' % n)
CS = {l.split()[1]: int(l.split()[0], 16) for l in open('build/crash.sym') if len(l.split()) > 1}
def skip():
    "fire pressed anew at the wreck goes on at once; fire held all the time does not"
    for how in ('held', 'pressed'):
        e = go(0); e.step(0); at(e, 700, 600); s = e.step(0); pk(e, 'armour', 1); shot_on(e, s); n = m = 0
        for i in range(260):
            s = e.step(GUNB if how == 'held' or i % 6 < 3 else 0); n += s.dead_t == 255; m += 0 < s.dead_t < 255
            if n and not s.dead_t: break
        print('fire', how, ': falls', n, 'pictures, lies', m); e.p.stdin.close()
if __name__ == '__main__':
    for n in sys.argv[1:]: skip() if n == 'skip' else one(n)
