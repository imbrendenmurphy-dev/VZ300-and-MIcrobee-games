"""Plays a mile with the keys alone.  py tests/bot.py TAG good|hold|rand|idle MILE high|low [vzemu lines ...]
good: sees what is there (enemies, shots, and the film a little ahead), steers clear, collects pods, pings in the dark;  hold: only holds fire;  rand: any keys.  MILE 1-6; 0 = the whole game."""
import sys, os, subprocess, random, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import script as Sc, stages as St
tag, how, mile, low, extra = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] == 'low', sys.argv[5:]; SYM = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
z = np.load('build/world.npz'); box = z['box']; free = z['free']; back = z['low' if low else 'high']; room = z['room']; NEXT = [Sc.after(q, low) for q in range(Sc.N)]; TF, TB, TR = z['tfree'], z['tlow' if low else 'thigh'], z['troom']; tall = lambda q: Sc.T0 <= q < Sc.T0 + Sc.TN; F_ = lambda q: TF[q - Sc.T0] if tall(q) else free[q]; B_ = lambda q: TB[q - Sc.T0] if tall(q) else back[q]; R_ = lambda q: TR[q - Sc.T0] if tall(q) else room[q]
import threading
P = subprocess.Popen(['../VZonPC/vzemu.exe', '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
guard = threading.Timer(420 if mile else 3000, lambda: (print('TOOK TOO LONG'), P.kill(), os._exit(1))); guard.daemon = True; guard.start()
def do(*c):
    out = []
    for l in c:
        P.stdin.write(l + '\n'); P.stdin.flush(); o = ''
        while True:
            q = P.stdout.readline()
            if not q or q.strip() == '.': break
            o += q
        out.append(o)
        if not q: print('THE EMULATOR STOPPED\n' + o[-1500:]); sys.exit(1)
    return out
def peek(a, n): return [int(v, 16) for v in do('peek %d %d' % (SYM[a], n))[0].split(':')[1].split()]
do('sdsave off', 'sdstrict on', *(extra or ['sdspc 64', 'sdlat 6000 500', 'sdspi 13']), 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'poke reach 6', 'poke mile0 %d' % max(0, mile - 1), 'poke deep %d' % ('DEEP' in os.environ), 'frames 60', 'tap SPACE 4', *(['frames 80', 'tap SPACE 4'] if mile < 2 else []), 'until picture 100', 'tmark nfields', 'tbusy picture queue', 'snowreset')
N = SYM['varsend'] - SYM['vars']; o = lambda n: SYM[n] - SYM['vars']; KEYS = ('Q', 'A', 'M', ',', 'SPACE', 'S'); held = set(); r = random.Random(int(''.join(c for c in tag if c.isdigit()) or 1)); shots = []; last = None; hurt = []; when = {}; s8 = lambda v: v - 256 if v > 127 else v; pics = 0; keep = set(range(30, 40000, int(os.environ.get('EVERY', 47 if mile else 300))))
seen = set(); first = None; over = False
LT = []
while pics < ((7000 if not "DEEP" in os.environ else 11000) if mile else 40000):
    v = peek('vars', N); cu = peek('cu', 2); p = cu[0] | cu[1] << 8; px, py, inv, gone, boss = v[0], v[1], v[o('inv')], v[o('gone')], v[o('boss')]; h = v[o('hits')]
    if last is not None and h > last: hurt.append(p)
    if os.environ.get('LATE'): LT.append((Sc.WHERE[p][1], peek('nfields', 1)[0], sum(v[o('foes') + 8 * i] > 0 for i in range(8)), sum(v[o('bulls') + 9 * i] > 0 for i in range(10)), sum(v[o('booms') + 4 * i] > 0 for i in range(6)), int(v[o('rayhp')] > 0), v[o('ping')] > 0))
    last = h; m_ = v[o('mile')]; when.setdefault((m_ + 1, boss), pics); seen.add(p); first = m_ if first is None else first
    if v[o('overt')]: over = True; break
    if m_ == 6 or mile and m_ != first: break
    k = set()
    if how == 'rand': k = held if r.random() < .8 else {q for q in KEYS if r.random() < .4}
    elif how == 'hold': k = {'SPACE'}
    elif how == 'good':
        k = {'SPACE'}; dang = []; aim = []
        for i in range(12):
            f = v[o('foes') + 8 * i:o('foes') + 8 * i + 8]
            if f[0]: x, y = s8(f[1]) * 2 if f[1] != 64 else 128, s8(f[6]); dang.append((x, y, (18, 14)[f[0] - 1], (8, 11)[f[0] - 1], -2, 0)); aim += [(x, y + 3)] if x > px + 16 else []
        for i in range(10):
            b = v[o('bulls') + 9 * i:o('bulls') + 9 * i + 9]; w16 = lambda j: ((b[j] | b[j + 1] << 8) ^ 32768) - 32768
            if b[0]: dang.append((b[4], b[8], 5, 4, w16(1) / 256, w16(5) / 256))
        if v[o('rayhp')]:
            q = Sc.big(*Sc.WHERE[p])
            if q: dang.append((q[0], q[1] + 5, 38, 14, 0, 0)); aim.append((q[0], q[1] + 11))
        w = box[p]
        if boss in (1, 2, 3): aim = [(w[0], (int(w[1]) + int(w[3])) / 2)] if w[0] < 255 else [(90, 32)]; ty = 0
        if v[o('pod')]: aim = [(-1, s8(v[o('pody')]) + 3)]
        if v[o('zone')] | v[o('zone') + 1] and not v[o('lit')] and not v[o('wantlit')] and pics % 4 == 0 or boss in (1, 2, 3) and w[0] < 255 and v[o('pings')] and pics % 50 == 0: k.add('S')
        cam = v[o('cam')]; ny = 52 if tall(p) else 24; dang = [d for d in dang if -30 < d[1] - cam < 86]; aim = [q for q in aim if -4 < q[1] - cam < 58]
        ahead = [p]
        for t in range(22): ahead.append(min(NEXT[ahead[-1]], Sc.N - 1))
        since = pics - when.get((m_ + 1, boss), pics) if boss in (1, 2, 3) else 0; bold = 1 + min(4, max(0, since - 450) // 200)             # (as a player would: bolder, the longer it takes)
        aim.sort(); ty = min(2 * ny - 4, max(2, aim[0][1] - 4)) if aim else None; best = None
        for dx in (0, -2, 2):
            for dy in (0, -2, 2):
                x, y = px + dx, py + dy
                if not (0 <= x <= 104 and cam <= y <= cam + 46): continue
                c = 0 if B_(p)[min(52, x // 2), min(ny - 1, y // 2)] else 400
                for t in range(1, 22):
                    q = ahead[t]; X, Y = x + dx * min(t, 5), y + dy * min(t, 5); X, Y = min(104, max(0, X)), min(2 * ny - 2, max(0, Y))
                    g = F_(q)
                    if not g[min(52, X // 2), min(g.shape[1] - 1, max(0, Y - (cam if g.shape[1] < ny else 0)) // 2)]: c += 60 / t
                    for ex, ey, w_, h_, vx, vy in dang:
                        a, b = ex + vx * t, ey + vy * t
                        if a < X + 19 and a + w_ > X + 1 and b < Y + 9 and b + h_ > Y: c += 90 / t
                c += (5 - R_(p)[min(52, x // 2), min(ny - 1, y // 2)]) * 1.5 + abs(x - 18) * .05 + (abs(y - ty) * .35 * bold if ty is not None else abs(y - (56 + 34 * np.sin(p * .012) if tall(p) else 24)) * .1) + (abs(dx) + abs(dy)) * .02
                if best is None or c < best[0]: best = (c, dx, dy)
        _, dx, dy = best; k |= {'M'} if dx < 0 else {','} if dx else set(); k |= {'Q'} if dy < 0 else {'A'} if dy else set()
    if os.environ.get('TRACE') and boss in (1, 2, 3): print('T', boss, Sc.WHERE[p][2], 'at', px, py, 'aim', ty, 'box', [int(q) for q in box[p]], 'hp', v[o('bosshp')], 'inv', inv, 'keys', ''.join(sorted(k)), 'shots', [(v[o('shots') + 2 * i], v[o('shots') + 2 * i + 1]) for i in range(4) if v[o('shots') + 2 * i]])
    do(*['down ' + q for q in k - held], *['up ' + q for q in held - k], 'until move 40', 'until picture 2500'); held = set(k); pics += 1
    if pics in keep: f = 'build/t/%s_%04d.png' % (tag, pics); do('screen %s 1' % f); shots.append(f)
busy = ' '.join(do('tbusystats')[0].split())[:330]; st = ' '.join(' '.join(do('tstats', 'snow', 'peek errors', 'sdhits')).split()); sc = peek('score', 3); import re
late = {int(a): float(b) for a, b in re.findall(r'(\d+):([\d.]+)%', st)}; clips = [c for c in (Sc.WHERE[q][:2] for q in sorted(seen)) if c]; clips = [f'{m + 1}{c}' for m, c in dict.fromkeys(clips)]
print(tag, how, 'mile', mile, 'low' if low else 'high', extra, '|', 'GAME OVER' if over else 'cleared' if m_ == 6 or m_ != first else 'STUCK', '| pictures', pics, '| forms', {'%d/%d' % k: q for k, q in when.items()}, '| hurt', [(lambda w: '%d%s%d' % (w[0] + 1, w[1], w[2]))(Sc.WHERE[q]) for q in hurt], '| ships', v[o('ships')], 'gun', v[o('wpn')], '| score %02X%02X%02X0' % tuple(sc[::-1])); print('   on time %.1f%%' % late.get(2, 0), {k: q for k, q in late.items() if k > 2}, 'clips', ' '.join(clips), '|', st[st.find('snow'):][:200])
print('   work a picture:', busy)
if LT:
    np.save('build/t/lt_%s.npy' % tag, np.array([q[1:] for q in LT], float))
    import collections; c = collections.Counter(q[0] for q in LT if q[1] > 2); n = collections.Counter(q[0] for q in LT); print('late, by film:', {k: '%d of %d' % (c[k], n[k]) for k in n}); X = np.array([[1, *map(int, q[2:])] for q in LT], float); L = np.array([q[1] > 2 for q in LT]); print('foes, bulls, booms, big, ring: late', X[L, 1:].mean(0).round(1), 'on time', X[~L, 1:].mean(0).round(1)); print(collections.Counter(q[1:] for q in LT if q[1] > 2).most_common(12))
if shots: subprocess.call([sys.executable, 'tests/sheet.py', 'build/%s.png' % tag, '7', *shots])
