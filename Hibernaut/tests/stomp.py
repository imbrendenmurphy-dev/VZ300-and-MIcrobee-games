"""Down on a creature's back: we bounce unhurt and it is dazed; from the side it still hurts; and it comes round.   py tests/stomp.py   -> build/stomp.png
Every kind, cold and warm, from several heights and sides, with the jump button held and not."""
import sys, subprocess, os; sys.path[:0] = ['tests', 'tools']; from ride import *
from PIL import Image
DAZED = 50
def one(kind, warm):
    z = VZ([], 'st%d%d' % (kind, warm)); r, X, Y = ORCHARD, 58, 14; bad = []; n = 0; tops = []
    X, Y = PLACE; z.begin((0, X, Y), warm); z.poke(restr=7); d = z.on(); [z.on() for _ in range(6)]; ent = lambda: z.peek('ents', 10)
    def put(x, y, way=0, life=9): z.many(['poke ents+%d 0' % (i * 10) for i in range(24)] + ['poke ents+%d %d' % (i, v) for i, v in enumerate((kind, x & 255, x >> 8, y & 255, y >> 8, 0, life, way, 0, 0))])
    def hero(x, y, vy=0, mode=1): z.poke(hx=x, hy=y, hvy=vy, hyf=0, hvx=0, hmode=mode, hinv=0, hknock=0, hlife=6, hbnc=0, hcurl=0, hcoy=0, jbuf=0)
    x0, y0 = X * 4, Y * 4; ey = y0 - (8 if kind == 2 else 0)
    for keys in (0, J):
        for dx in (-6, 0, 6):
            for h in (10, 16, 24):
                put(x0 + dx, ey); hero(x0, ey - h); top = None; tr = []; daze = 0; low = 0; w = 'drop %d from %d keys %d' % (dx, h, keys)
                for t in range(26):
                    if not daze and kind == 1: e = ent(); X_ = (e[1] | e[2] << 8) - dx; z.poke(hx=X_)
                    d = z.on(keys); e = ent(); t < 26 and tr.append((d['hx'], e[1] | e[2] << 8, d['hbnc'], d['hinv'], d['hy'], d['hvy'], d['hmode'], e[3], e[9], d['hlife']))
                    if e[9] & 128 and not daze: daze = t + 1; low = d['hy']; top = low; v0 = d['hvy'] - 65536 if d['hvy'] > 32767 else d['hvy']; (dx, h, keys) == (0, 24, 0) and z.shot('a')
                    if daze and t < daze + 8: top = min(top, d['hy'])
                    if daze and t == daze + 4 and (dx, h, keys) == (0, 24, 0): z.shot('b')
                if (dx, h) == (0, 24):                                                   # do nothing and we come down past it; hold jump and we go on, but not on a flit
                    m = 0; b = d['hbnc']
                    for t in range(44): d = z.on(keys); m += d['hbnc'] == 8
                    if (m > 0) != (keys == J and kind != 2) or d['hlife'] != 6 and m: bad.append(('again', keys, m, d['hmode'], d['hlife']))
                n += 1
                if not daze or tr[-1][-1] != 6: bad.append((w, 'daze', daze, 'life', d['hlife'], tr[:9]))
                else:
                    tops.append(ey - top)
                    if ey - top > (28 if kind != 2 else h): bad.append((w, 'too high', ey - top))
    for side in (-1, 1):                                                                 # walked into
        put(x0, ey, side < 0); hero(x0 + side * 20, y0, 0, 0)
        for t in range(12): d = z.on(R_ if side < 0 else L)
        n += 1
        if d['hlife'] != 5: bad.append(('side %d' % side, d['hlife'], ent()))
    put(x0, ey); hero(x0, ey - 4, -0x400); d = z.on(); d = z.on(); n += 1                 # jumped into from below or within
    if d['hlife'] != 5: bad.append(('upwards', d['hlife']))
    [z.on() for _ in range(30)]; put(x0, ey); hero(x0, ey - 9); t = 0                                                # and it comes round
    while not ent()[9] & 128 and t < 20: z.on(); t += 1
    p = ent()[1:3]; z.many(['poke hx %d' % ((x0 - 40) & 255), 'poke hx+1 %d' % ((x0 - 40) >> 8)]); t = 0; still = True
    while ent()[9] & 128 and t < 90: z.on(); t += 1; still &= ent()[1:3] == p or not ent()[9] & 128; t in (20, 44) and z.shot('c%d' % t)
    n += 1
    if not 44 <= t <= DAZED + 1 or not still: bad.append(('comes round', t, still, ent(), {k: d[k] for k in ('hx', 'hy', 'hmode', 'hlife')}))
    put(x0, ey, 0, 1); hero(x0, ey - 9); t = 0                                          # dazed, it can be shot
    while not ent()[9] & 128 and t < 20: z.on(); t += 1
    hero(x0 - 24, y0, 0, 0); z.poke(hface=0)
    for t in range(30): z.on((F if t % 6 < 3 else 0) | (U | R_ if 0 else 0))
    n += 1
    if ent()[0] == kind and kind != 2: bad.append(('not shot', ent()))
    print('%s %s: %d cases, WRONG %d, highest %s | %s | %s' % ({1: 'crawler', 2: 'flit', 6: 'spitter'}[kind], 'warm' if warm else 'cold', n, len(bad), max(tops, default=0), z('sdhits').strip(), z('peek errors').strip()), *bad[:8], sep='\n   ')
def place():
    c = REG[0].cells(0, ()); w = REG[0].cells(1, ())                                     # a wide flat floor with air above it, the same cold and warm
    for y in range(12, CH - 2):
        for x in range(20, CW - 20):
            if (c[y, x - 18:x + 6] == 1).all() and (c[y - 12:y, x - 18:x + 6] == 0).all() and (w[y - 12:y + 1, x - 18:x + 6] == c[y - 12:y + 1, x - 18:x + 6]).all() and not any(z[1] < x + 20 and z[3] > x - 20 and z[2] <= y and z[4] >= y - 12 for z in REG[0].zones): return x, y
PLACE = place()
if __name__ == '__main__':
    if len(sys.argv) > 1: one(int(sys.argv[1]), int(sys.argv[2])); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: [print(o.stdout.strip()[-1500:]) for o in ex.map(lambda a: subprocess.run([sys.executable, 'tests/stomp.py', *map(str, a)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), [(k, w) for k in (1, 2, 6) for w in (0, 1)])]
    G = [[Image.open('build/t/st%d%d_%s.png' % (k, w, n)).convert('RGB') for n in ('a', 'b', 'c20', 'c44') if os.path.exists('build/t/st%d%d_%s.png' % (k, w, n))] for k in (1, 2, 6) for w in (0, 1)]; w, h = G[0][0].size; o = Image.new('RGB', (w * 2, h * 3))
    for j, g in enumerate(G):
        for i, a in enumerate(g): o.paste(a.resize((w // 4, h // 2), 0) if 0 else a.resize((w // 2, h // 2), 0), (i * w // 2, j * h // 2))
    o.save('build/stomp.png')
