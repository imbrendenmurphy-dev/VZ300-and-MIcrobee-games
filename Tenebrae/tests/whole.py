"""The whole game, played from NEW GAME to an ending with keys alone, by somebody of middling skill: how hard is it, and where?     py tests/whole.py [seeds, 1,2,3,4] [minutes of play at most, 240]
She learns, finds, buys, dies and wakes as anybody does; nothing is poked.  What the player knows: where the way goes (the game's own jumps, tools/pilot/Pilot.cs), that a coffin heals, that a guard's shield is cut low.
What the player lacks: they see everything LATE pictures late, forget to strike now and then, and do not know what a creature is about to do.  They always go to whatever is nearest.
Seeds 1 to 4 are such players; 5 to 8 are poor ones: a third of a second late, half their blows forgotten, no thought of a coffin until one life is left, and nobody has told them about the shield.
-> build/t/whole_SEED.txt, each line as it happens, and .json for tests/hard.py, which reads them all and says where it is too hard"""
import sys, os, random, json, time, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import faulthandler, bot, numpy as np, castle as Q, prove as V
SYM = bot.SYM; EXE = os.path.abspath('build/pilot.exe'); U, D, L, R, F, J = 1, 2, 4, 8, 16, 32; W_ = 64; KEYS = {W_: 'W', U: 'Q', D: 'A', L: 'M', R: 'COMMA', F: 'S', J: 'SPACE'}
LATE = 5; LAPSE = .2; ESIZE = 11; NENT = 23; WHO = ['organist', 'escapement', 'lastwaltz', 'prompter', 'gardener', 'ossuary', 'drowned', 'cook', 'gargoyle', 'lord', 'portrait', 'index']
SY = {w: {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % w) if len(l.split()) == 2} for w in WHO}
ARMS = [(16, -9, 17, 12), (25, -9, 18, 8), (17, -13, 19, 18)]; LIB = (1024 + 600, 384 + 272); ORGAN = (1024 + 600, 384 + 176); START = (1024 + 88, 384 + 120)      # a blade's middle, dots ahead and rows from her feet; how near it cuts, dots, rows
GIVEUP = 4                                                                                  # after so many defeats in a row somebody goes elsewhere first
def build():
    if not os.path.exists(EXE) or os.path.getmtime(EXE) < os.path.getmtime('tools/pilot/Pilot.cs'): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-nowarn:675', '-optimize+', '-out:build\\pilot.exe', 'tools\\pilot\\Pilot.cs'])
class Pilot:
    def __init__(s): s.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1); s.w = None
    def ask(s, l): s.p.stdin.write(l + '\n'); s.p.stdin.flush(); return s.p.stdout.readline().strip()
    def world(s, t, pw):
        if s.w == (t, pw): return
        f = 'build/reach/w%d_%d.bin' % (t, pw); c, a, b = V.CACHE[t, pw]
        if not os.path.exists(f):
            with open(f + '.%d' % os.getpid(), 'wb') as o: o.write(V.grid(t, pw).astype(np.uint8).tobytes() + c.astype(np.int16).tobytes() + np.array([int(c.max()) + 1, len(a)], np.int32).tobytes() + a.astype(np.int16).tobytes() + b.astype(np.int16).tobytes())
            os.path.exists(f) or os.replace(f + '.%d' % os.getpid(), f)
        assert s.ask('world ' + f) == 'ok'; s.w = (t, pw)
class Stuck(Exception): pass
class Player:
    def __init__(s, seed, minutes):
        s.r = random.Random(seed); s.seed = seed; s.poor = seed > 4; s.late, s.lapse = (9, .5) if s.poor else (LATE, LAPSE); s.z = bot.VZ('sdlat 6000 500', 'joyif off'); os.environ.get('FILM') and s.z('video ' + os.environ['FILM']); s.pilot = Pilot(); s.held = 0; s.t = 0; s.most = minutes * 60 * 25; s.log = open('build/t/whole_%d.txt' % seed, 'w'); s.ev = []; s.seen = []; s.hits = 0; s.deaths = 0; s.fights = {}; s.goal = None; s.wait = 0; s.skip = {}; s.busy = {}; s.patience = 0; s.at_t = {}; s.lost = {}; s.graph = {}
        s.z.begin(); s.z('until play.frame 600'); s.read()
    def say(s, kind, **k):
        v = s.v; k = dict(kind=kind, min=round(s.t / 1500, 2), wing=s.wing(), warm=v['warm'], level=v['level'] + 1, life=v['hlife'], of=v['lifemax'], wax=v['wax'], whet=v['whet'], candles=v['candles'], deaths=s.deaths, hits=s.hits, **k); s.ev.append(k)
        s.log.write('%6.1f min  %-16s %s lv %d life %d/%d wax %3d candles %2d deaths %2d hits %3d  %-9s %s\n' % (k['min'], k['wing'][4:], 'TURNED  ' if k['warm'] else 'standing', k['level'], k['life'], k['of'], k['wax'], k['candles'], s.deaths, s.hits, kind, ' '.join('%s=%s' % (a, b) for a, b in k.items() if a not in ('kind', 'min', 'wing', 'warm', 'level', 'life', 'of', 'wax', 'whet', 'candles', 'deaths', 'hits')))); s.log.flush()
    def slot(s): return s.v['hx'] // 1024 % 4, min(2, max(0, (s.v['hy'] - 1) // 384))
    def wing(s): c, r = s.slot(); return Q.NAMES.get((2 - r if s.warm else r) * 4 + c, 'THE ROCK')
    @property
    def warm(s): return s.v['warm']
    # ---- what is so
    WORDS = 'hx hy hvy wax learnt need restx resty'.split(); BYTES = 'lifemax svwarm got beaten arm arms level candles have whet hlife hinv hmode hcurl hface hyf hvx twice dust hwet atkt goto_ hknock guarded held warm hound jbuf'.split()
    def block(s, a, n): o = s.z('peek $%X %d' % (a, n)); return bytes(int(q, 16) for l in o.splitlines() if ':' in l for q in l.split(':', 1)[1].split())
    def read(s):
        a = min(SYM['goto'], SYM['hound'], SYM['guarded']); e = SYM['hcool'] + 1; b = s.block(a, e - a); v = {}
        for n in s.WORDS: i = SYM[n] - a; v[n] = b[i] | b[i + 1] << 8
        for n in s.BYTES:
            i = SYM[n.rstrip('_')] - a
            if 0 <= i < len(b): v[n] = b[i]
            else: v[n] = s.z.peek(n.rstrip('_'))[0]
        for n in ('hvy',): v[n] -= (v[n] > 32767) * 65536
        for n in ('hvx',): v[n] -= (v[n] > 127) * 256
        i = SYM['items_got'] - a; v['items'] = b[i:i + 24]; i = SYM['broken'] - a; v['broken'] = b[i:i + 12]; s.v = v; return v
    def folk(s):
        b = s.block(0xF000, ESIZE * NENT); o = []
        for i in range(NENT):
            e = b[ESIZE * i:ESIZE * i + ESIZE]
            if e[0] and e[10]: o.append((e[0], e[1] | e[2] << 8, e[3] | e[4] << 8, e[5], e[6], e[7], e[9], e[8], i))
        return o
    # ---- one picture
    def press(s, h):
        for k, n in KEYS.items():
            if (h ^ s.held) & k: s.z(('down ' if h & k else 'up ') + n)
        s.held = h
    def tick(s, h):
        """one picture with these keys.  Whatever wants reading is read, and she who has died is brought home"""
        faulthandler.dump_traceback_later(40, file=s.log); s.trail = getattr(s, 'trail', [])[-40:] + [h]; s.press(h); was = s.v; o = s.z('until play.frame 40'); s.t += 1; n = 0
        while not s.here(o):
            n += 1
            if s.z.peek('guarded')[0]: s.press(0); s.fight(); o = ''; continue
            s.press(0); s.z('frames 3'); s.z('tap S 4'); s.t += 4; o = s.z('until play.frame 60')
            if n > 150: s.z.shot('whole_stuck%d' % s.seed); raise Stuck('no picture any more')
        v = s.read()
        if v['hlife'] < was['hlife'] and v['warm'] == was['warm']: s.hurt(was, v)
        if v['level'] > was['level']: s.say('LEVEL')
        if n: s.seen = []
        s.seen.append((v, s.folk())); s.seen = s.seen[-s.late - 1:]
        if s.t > s.most: raise Stuck('time is up')
        return n
    def here(s, o): return s.z.peek('$0', 1) is not None and 'pc' not in o.lower() and s.pc() == SYM['play.frame']
    def pc(s):
        import re; m = re.search(r'PC[ =:]+\$?([0-9A-Fa-f]{4})', s.z('regs'), re.I); return int(m.group(1), 16) if m else -1
    def hurt(s, was, v):
        s.hits += 1; f = s.seen[-1][1] if s.seen else []; near = min(f, key=lambda e: abs(e[1] - v['hx']) + abs(e[2] - v['hy']), default=None); by = '%d' % near[0] if near and abs(near[1] - v['hx']) + abs(near[2] - v['hy']) < 70 else 'place'
        s.ev.append(dict(kind='hit', by=by, took=was['hlife'] - v['hlife'], wing=s.wing(), warm=v['warm'], level=v['level'] + 1, min=round(s.t / 1500, 2), x=v['hx'], y=v['hy'])); s.log.write('            hit by %s at %d %d, life %d, mode %d, arm %d\n' % (by, v['hx'], v['hy'], v['hlife'], v['hmode'], v['arm']))
        if v['hlife'] == 0: s.deaths += 1; s.say('DIED', by=by)
    # ---- a guardian (tests/fight.py's player of middling skill)
    def fight(s):
        z = s.z; g = z.peek('gnum')[0]; who = WHO[g]; S = SY[who]; P = lambda n: z.peek('$%X' % S[n])[0]; r = s.r; v = s.v; lv, life = v['level'] + 1, v['hlife']; t0 = s.t
        for i in range(60):
            z('frames 24'); s.t += 12
            if P('now') == 1: break
            z('tap S 4'); z('frames 4')
        n = 0; l = life; hits = 0; past = []
        while n < 6000:
            now, cn = P('now'), P('cn'); a = s.block(SYM['hx'], 4); hx = (a[0] | a[1] << 8); B = z.peek('$6700', 29); past.append(([B[5 + 4 * i:9 + 4 * i] for i in range(min(5, B[0]))], B[1:5])); past = past[-s.late - 1:]; box, weak = past[0]; k = 0      # (as late as everything else)
            danger = [b for b in box if b[0] - 14 < hx < b[2] + 14]; reach = z.peek('AR_X')[0]
            if danger: b = danger[0]; k = J if b[1] > 36 else (L if hx < (b[0] + b[2]) / 2 else R)
            elif weak[2]:
                d = (weak[0] + weak[2]) / 2 - hx; k = R if d > reach + 9 else L if d < -reach - 9 else 0
                if not k: k = (R if d > 0 else L) if z.peek('hface')[0] != (d < 0) else 0; k |= (F if n % 3 == 0 else 0) | (J if weak[3] < 34 and n % 8 < 5 else 0)
            if r.random() < (.35 if s.poor else .12): k = 0
            s.press(k); z('frames 2'); n += 1; s.t += 1; q = z.peek('hlife')[0]
            if q < l: hits += l - q
            l = q
            if now == 3 and cn < 40 or l == 0: break
        s.press(0); won = l > 0; f = s.lost.setdefault(who, [0, 0]); f[1] += 1; f[0] = 0 if won else f[0] + 1
        if not won: s.deaths += 1
        s.v = dict(s.v, hlife=l); s.say('WON' if won else 'LOST', who=who, tries=f[1], came=life, hurt=hits, secs=n // 25, lv=lv, arm=v['arm']); s.patience = 0
        for i in range(400):                                                                 # what it says at the end, or the way back to the coffin
            z('frames 6'); z('tap S 4'); s.t += 5
            if not z.peek('guarded')[0] and s.here(z('until play.frame 30')): break
        else: raise Stuck('after the fight')
        s.read(); s.v['hlife'] = s.v['hlife']
    # ---- the way
    @property
    def pw(s): v = s.v; return v['got'] & 3 | (4 if v['arms'] & 4 else 0) | (8 if v['got'] & 4 else 0) | (16 if v['candles'] >= 9 else 0)
    def chart(s):
        pw = s.pw
        if pw not in s.graph:
            V.solve([(t, pw) for t in (0, 1)]); c, n0, n, a, b, bells = V.whole(pw); same = (a < n0) == (b < n0); s.graph = {pw: (c, n0, n, a[same], b[same], a[~same], b[~same])}
        return s.graph[pw]
    def spread(s, start, back=False, bell=True):
        """how many leaps from (to: back) these platforms; a bell counts as eight"""
        c, n0, n, a, b, ba, bb = s.chart(); d = np.full(n, 9999); d[list(start)] = 0; a, b, ba, bb = (b, a, bb, ba) if back else (a, b, ba, bb)
        for k in range(400):
            m = d[a] == k; w = b[m]; w = w[d[w] > k + 1]; d[w] = k + 1
            if bell: m = d[ba] == k; w = bb[m]; w = w[d[w] > k + 8]; d[w] = k + 8
            if not (d[d < 9999] > k).any(): break
        return d
    def plats(s, t, X, Y, r=3, up=4): c, n0, *_ = s.chart(); return {i + n0 * t for i in V.at(c[t], X // 4, Y // 4, r, up)}
    def stand(s):
        v = s.v; t = v['warm']; c, n0, *_ = s.chart()
        for q in range(0, 200):
            i = int(c[t][min(1151, v['hy'] + q), (v['hx'] + 2) // 4]); i = i if i >= 0 else int(c[t][min(1151, v['hy'] + q), v['hx'] // 4])
            if i >= 0: return {i + n0 * t}
        return set()
    def goals(s):
        """everything she could want: (what, castle, x, y, how near)"""
        v = s.v; o = []
        for k, w in Q.W.items():
            for t in (0, 1):
                cx, cy = Q.slot(k, t)
                for i, (kd, x, y) in enumerate(w.items[t]):
                    if not v['items'][k + 12 * t] >> i & 1: o.append(((k, t, i, kd), t, cx * 1024 + x * 4, cy * 384 + y * 4))
        if not v['beaten']: o.append((('organ',), 0, *ORGAN))
        if v['candles'] >= 14: o.append((('last',), 0, *s.lastat())) if False else o.append((('last',), 0, 1024 + 0, 0))
        return o
    def walk(s, name, t, X, Y, rx=8, ry=4, most=6000):
        """there, whatever is in the way.  -> True; False if something else has become more urgent"""
        began = s.t; d0 = s.deaths; c, n0, n, a, b, ba, bb = s.chart(); none = 0
        while True:
            v = s.v
            if s.deaths > d0: return False
            if s.t - began > most: raise Stuck('%s takes too long: %s' % (name, s.last()))
            if name[0] not in ('coffin', 'bell') and v['hlife'] <= s.low() and s.patience <= 0 and s.rest(8): return False
            if s.pw not in s.graph: return False
            w = v['warm']; here = s.stand(); T = s.plats(t, X, Y, max(3, rx // 4)); D = s.spread(T, True)
            if w == t and abs(v['hx'] - X) <= rx and abs(v['hy'] - Y) <= ry and v['hmode'] in (0, 2): return True
            near = s.spread(here, bell=False); direct = min([int(near[i]) for i in T], default=9999) if w == t else 9999; rung = near[ba] + 8 + D[bb]; i = int(np.argmin(rung)) if len(rung) else -1
            if i >= 0 and rung[i] < direct:                                                  # by way of a bell
                best = None
                for k, g in Q.W.items():
                    if g.bell:
                        x, y = V.glob(k, w, g.bell[0], g.bell[1 + w])
                        if int(ba[i]) in {q + n0 * w for q in V.at(c[w], x, y, 4)}: best = k, x * 4, y * 4
                assert best, 'which bell?'
                if not s.go(('bell', best[0]), best[1], best[2], 6, 4, began, most): return False
                if not s.ring(best): return False
                continue
            if direct >= 9999:
                none += 1; s.tick(0)
                if none > 60: raise Stuck('no way to %s from %d %d' % (name, v['hx'], v['hy']))
                continue
            if s.go(name, X, Y, rx, ry, began, most) is False: return False
    def go(s, name, X, Y, rx, ry, began, most):
        """in this castle, picture by picture"""
        pl = s.pilot; w = s.v['warm']; pl.world(w, s.pw); pl.ask('goal %d %d %d %d' % (X, Y, rx, ry)); d0 = s.deaths; path = []; none = 0; pw = s.pw
        while True:
            v = s.v
            if s.deaths > d0 or v['warm'] != w or s.pw != pw: return False
            if s.t - began > most: raise Stuck('%s takes too long: %s' % (name, s.last()))
            if abs(v['hx'] - X) <= rx and abs(v['hy'] - Y) <= ry and v['hmode'] in (0, 2): return True
            if name[0] not in ('coffin', 'bell') and v['hlife'] <= s.low() and s.t > s.patience and s.rest(8): return False
            h = s.fence(path)
            if h is not None: s.tick(h); path = []; continue
            if not path:
                o = pl.ask('path %d %d %d %d %d %d %d %d %d %d %d %d' % (*(v[k] for k in 'hx hy hvx hvy hyf hmode hcurl twice dust'.split()), s.held & J, v['hwet'], v['got'] & 3))
                if o[:4] != 'path':
                    none += 1; [s.tick(0) for _ in range(12)]
                    if none > 2: raise Stuck('no path to %s from %d %d mode %d: %s' % (name, v['hx'], v['hy'], v['hmode'], o))
                    continue
                path = [tuple(map(int, q.split(','))) for q in o.split()[1:]]
            k, x, y, m = path.pop(0); k |= s.slash(k); s.tick(k); v = s.v
            if (v['hx'], v['hy'], v['hmode']) != (x, y, m): path = []; s.off = getattr(s, 'off', 0) + 1
    # ---- those in the way
    def threats(s):
        """as she sees them: a fifth of a second late, but anybody can tell which way a thing is going"""
        if len(s.seen) < 2: return []
        a, b = s.seen[0][1], {e[8]: e for e in s.seen[1][1]}; o = []; n = len(s.seen) - 1
        for e in a:
            q = b.get(e[8])
            if e[0] in (1, 2, 3, 7, 8) and q and q[0] == e[0] and s.busy.get(e[8], (0, 0))[0] < 110: f = lambda i: max(-6, min(6, q[i] - e[i])) * n; o.append((e[0], e[1] + f(1), e[2] + f(2), e[6], e[4], e[8]))
        return o
    def cuts(s, e, face):
        X, Y, dx, dy = ARMS[s.v['arm']]; v = s.v; a = (e[1] - v['hx']) * (-1 if face else 1); return 0 <= a <= X + dx - 1 and abs(v['hy'] + Y + (4 if v['hcurl'] else 0) - (e[2] - 7)) < dy - 2
    def slash(s, k):
        """in the air: strike in passing"""
        v = s.v
        if v['hmode'] != 1 or v['atkt'] or k & U or s.held & F or v['hound']: return 0
        return F if any(s.cuts(e, v['hface']) for e in s.threats()) and s.r.random() > .5 else 0
    def fence(s, path):
        """on the ground: None = go on, or the keys"""
        v = s.v; cr = s.crack()
        if cr is not None: return cr
        for i in list(s.busy):
            n, t = s.busy[i]
            if s.t - t > 150: del s.busy[i]
        if v['hmode'] != 0 or v['hknock']: return None
        if v['atkt']: return D if v['hcurl'] else 0
        T = [e for e in s.threats() if abs(e[2] - v['hy']) < 24 and abs(e[1] - v['hx']) < 52]
        if not T: return None
        e = min(T, key=lambda e: abs(e[1] - v['hx'])); a = abs(e[1] - v['hx']); left = e[1] < v['hx']; X, _, dx, _ = ARMS[v['arm']]; far = X + dx; n = s.busy.get(e[5], (0, 0))[0]; s.busy[e[5]] = n + 1, s.t; lapse = s.r.random() < s.lapse; guard = e[0] == 7 and s.cast() == 0 and not s.poor
        if guard:
            low = 0 if 24 <= e[3] < 58 else D
            if a > 60 or a > far + 12 and not 2 <= e[3] < 24: return None
            if left != bool(v['hface']) and not v['hcurl']: return L if left else R
            return low | (F if a < far - 1 and not s.held & F and not lapse else 0)
        if not s.cuts(e, v['hface']):
            if a < far and left != bool(v['hface']): return (L if left else R) if a > 2 else None
            toward = path and any(q[1] < v['hx'] - 4 if left else q[1] > v['hx'] + 4 for q in path[:12]); return 0 if toward and a < far + 16 and n < 30 and abs(e[2] - v['hy']) < 16 else None
        return 0 if lapse or s.held & F else F
    def low(s): return 1 if s.poor else max(2, s.v['lifemax'] // 3)
    def cast(s): c, r = s.slot(); k = (2 - r if s.warm else r) * 4 + c; return {Q.KEEP: 0}.get(k, 1)
    def arm(s, n):
        while s.v['arm'] != n and s.v['arms'] >> n & 1:
            if s.v['hmode'] or s.v['atkt']: s.tick(0); continue
            s.tick(W_); s.tick(0); s.tick(0)
    def crack(s):
        v = s.v
        if not v['arms'] & 4 or v['hmode'] == 2: return None
        for k, g in Q.W.items():
            for b in g.bars:
                if b[0] == Q.CRACK and not v['broken'][k]:
                    c, r = Q.slot(k, v['warm']); x = c * 1024 + (b[1] + b[3]) * 2; y = r * 384 + (Q.CH - b[2] if v['warm'] else b[4]) * 4
                    if abs(v['hx'] - x) < 28 and abs(v['hy'] - y) < 20:
                        if v['hmode'] == 3: s.fold = s.t; return 0 if s.held & J else J            # (down on her feet first)
                        if v['hmode']: return 0 if s.t - getattr(s, 'fold', -99) < 25 else None
                        if v['atkt'] or s.held & F: return 0
                        if v['arm'] != 2: return 0 if s.held & W_ else W_
                        if (x < v['hx']) != bool(v['hface']): return L if x < v['hx'] else R
                        return F
        if not v['hmode'] and v['arm'] != s.like(): return 0 if s.held & W_ else W_
        return None
    def like(s): a = s.v['arms']; return [q for q in ([0, 1, 2], [1, 2, 0], [2, 1, 0])[s.seed % 3] if a >> q & 1][0]
    def last(s): v = s.v; return 'at %d %d mode %d curl %d arm %d, keys %s, near %s, busy %s' % (v['hx'], v['hy'], v['hmode'], v['hcurl'], v['arm'], ' '.join(map(str, s.trail[-24:])), [(e[0], e[1] - v['hx'], e[2] - v['hy']) for e in s.threats() if abs(e[1] - v['hx']) < 60 and abs(e[2] - v['hy']) < 40], list(s.busy.values()))
    # ---- things to do
    def ring(s, bell):
        w = s.v['warm']; d0 = s.deaths; k, x, y = bell; away = 0
        for i in range(90):
            v = s.v
            if v['warm'] != w: s.say('BELL'); return True
            if s.deaths > d0 or abs(v['hx'] - x) > 44 or abs(v['hy'] - y) > 12: return True
            if v['hmode'] or v['atkt'] or s.held & F: s.tick(0); continue
            d = v['hx'] - x
            X_, _, dx, _ = ARMS[v['arm']]
            if abs(d) < X_ - dx + 3: away = 8
            if away > 0: away = 0 if abs(d) > X_ + 2 else away - 1; s.tick(R if d >= 0 else L); continue                               # (right under it a blade goes past it)
            if (d > 0) != bool(v['hface']) or abs(d) > X_ + dx - 3: s.tick(L if d > 0 else R); continue
            s.tick(F)
        raise Stuck('the bell does not ring: she %d %d %d, bell %d %d, arm %d mode %d curl %d atkt %d, struck %d' % (v['hx'], v['hy'], v['hface'], x, y, v['arm'], v['hmode'], v['hcurl'], v['atkt'], s.z.peek('ember')[0]))
    def rest(s, most):
        """to a coffin, if one is near"""
        v = s.v; here = s.stand(); d = s.spread(here); best = None
        for k, g in Q.W.items():
            t = v['warm']
            for x, y in g.beds[t]:
                X, Y = (q * 4 for q in V.glob(k, t, x, y)); q = min([int(d[i]) for i in s.plats(t, X, Y)], default=9999)
                if q <= most and (best is None or q < best[0]): best = q, t, X, Y
        if not best: s.patience = s.t + 250; return False
        s.patience = s.t + 100000
        try:
            if s.walk(('coffin',), *best[1:], 6, 4, 2500):
                for i in range(30):
                    if s.v['hlife'] == s.v['lifemax']: break
                    s.tick(0)
                s.say('RESTED')
        finally: s.patience = s.t + 250
        return True
    def shop(s):
        v = s.v; h = v['have']; w = v['whet']; price = [(50, 1)] * (not h & 1) + [(20 * (w + 1), 0)] * (w < 3) + [(30, 3)] * (not h & 4 and v['got'] >> 1 & 1) + [(15, 2)] * (not h & 2 and v['candles'] > 8)
        if not price or v['wax'] < min(price)[0]: return False
        if not s.walk(('shop',), 0, *LIB, 10, 4): return True
        z = s.z; s.tick(0); s.tick(0); s.press(U); z('frames 5'); s.press(0); z('frames 120'); z.shot('whole_shop'); row = 0
        while price and s.v['wax'] >= min(price)[0]:
            c, q = min(price); price.remove((c, q))
            while row < q: z('tap A 4'); z('frames 14'); row += 1
            z('tap S 4'); z('frames 14'); s.v['wax'] -= c
            if q == 0 and s.v['whet'] < 2: s.v['whet'] += 1; price.append((20 * (s.v['whet'] + 1), 0)); z('frames 4')
            while row: z('tap Q 4'); z('frames 14'); row -= 1
        z('tap E 4'); z('frames 40'); s.t += 200; s.tick(0); s.say('SHOPPED', have=s.v['have']); return True
    def play(s):
        s.say('BEGIN')
        while True:
            v = s.v
            if v['candles'] >= 14 and v['beaten']: return s.end()
            here = s.stand(); d = s.spread(here); g = []
            for what, t, X, Y in s.goals():
                if what[0] == 'last' or s.skip.get(what, 0) > s.t: continue
                q = min([int(d[i]) for i in s.plats(t, X, Y)], default=9999)
                if q < 9999: g.append((q, what, t, X, Y))
            sh = min([int(d[i]) for i in s.plats(0, *LIB)], default=9999)
            if sh < 14 and s.t > s.skip.get('shop', 0):
                s.skip['shop'] = s.t + 3000
                if s.shop(): continue
            if not g:
                if not s.skip: raise Stuck('nothing left to do')
                s.skip = {}; s.empty = getattr(s, 'empty', 0) + 1
                if s.empty > 2: raise Stuck('nothing left to do')
                continue
            q, what, t, X, Y = min(g, key=lambda q: (q[0], str(q[1]))); candle = what[0] == 'organ' or what[3] in (Q.CANDLE, Q.LAST); s.say('GOAL', to=(Q.NAMES[what[0]][4:] + ' ' + V_NAMES[what[3]] + (' turned' if t else '')) .replace(' ', '_') if what[0] != 'organ' else 'the_organ', leaps=q); t0 = s.t; n0 = {k: f[1] for k, f in s.lost.items()}
            try:
                if candle and v['hlife'] < v['lifemax'] * (.99 if any(f[0] for f in s.lost.values()) else .6): s.rest(14)
                if not s.walk(what, t, X, Y, 14 if candle and what[0] != 'organ' else 8, 4):
                    s.sent = getattr(s, 'sent', {}); s.sent[what] = s.sent.get(what, 0) + 1      # sent back to a coffin twice on the same way: something else first
                    if s.sent[what] > 2: s.sent[what] = 0; s.skip[what] = s.t + 9000; s.say('LATER', way=str(what).replace(' ', ''))
                    s.retry(what); continue
                s.take(what, X, Y)
            except Stuck as e:
                if s.t > s.most or 'picture' in str(e): raise
                s.say('STUCK', why=str(e)); s.skip[what] = s.t + 9000; s.z.shot('whole_%d_stuck' % s.seed)
                for k in [s.r.choice((L, R))] * 40 + [0] * 25: s.tick(k)                       # (the pilot can go round in circles at the edge of a ledge: a few steps to one side, as anybody would)
                continue
            s.retry(what)
    def retry(s, what):
        for k, f in s.lost.items():
            if f[0] >= GIVEUP: f[0] = 0; s.skip[what] = s.t + 7500; s.say('LATER', who=k)
    def take(s, what, X, Y):
        d0 = s.deaths; n = sum(f[1] for f in s.lost.values()); s.tick(0)
        for i in range(60):
            v = s.v
            if s.deaths > d0 or sum(f[1] for f in s.lost.values()) > n: return
            if what[0] == 'organ':
                s.tick(U if i % 6 == 3 else 0); continue
            if v['items'][what[0] + 12 * what[1]] >> what[2] & 1: s.say('TOOK', what=V_NAMES[what[3]]); return
            if what[3] in (Q.CANDLE, Q.LAST) and not v['atkt'] and not s.held & F and not v['hmode']: s.tick(F)
            else: s.tick(0)
            if abs(s.v['hx'] - X) > 20: return
        s.skip[what] = s.t + 1500
    def end(s):
        x, y = LASTAT; s.walk(('last',), 0, x, y, 14, 4) or s.walk(('last',), 0, x, y, 14, 4) or s.walk(('last',), 0, x, y, 14, 4); s.press(0); s.z('frames 6'); s.z('tap S 4'); s.z('frames 150'); s.z.shot('whole_%d_last' % s.seed); s.z('tap S 4'); s.z('frames 250'); s.z.shot('whole_%d_end' % s.seed); s.say('THE END'); return True
V_NAMES = {Q.LAMP: 'LAMP', Q.PIKE: 'PIKE', Q.CENSER: 'CENSER', Q.RING: 'RING', Q.MOTH: 'MOTH', Q.HOARD: 'WAX', Q.SMOKE: 'SMOKE', Q.HOUND: 'HOUND', Q.CANDLE: 'CANDLE', Q.LAST: 'LAST_CANDLE'}

LASTAT = (1128, 504)      # build.py's LASTX, LASTY
def one(q):
    seed, minutes = q; p = None; t = time.time()
    try: p = Player(seed, minutes); p.play(); o = 'finished'
    except Stuck as e: o = str(e)
    except SystemExit as e: o = 'CRASH ' + str(e)[-300:]
    if p:
        try: p.say('STOP', why=o.replace(' ', '_'), secs=int(time.time() - t), off=getattr(p, 'off', 0), errors=p.z.peek('errors')[0])
        except Exception as e: o += repr(e)
        json.dump(p.ev, open('build/t/whole_%d.json' % seed, 'w')); p.pilot.p.kill(); p.z.p.kill()
    return 'seed %d: %s after %.0f minutes of play, %d deaths, %d candles, level %d (%.0f s)' % (seed, o, p.t / 1500, p.deaths, p.v['candles'], p.v['level'] + 1, time.time() - t)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    build(); V.build(); seeds = [int(q) for q in (sys.argv[1] if len(sys.argv) > 1 else '1,2,3,4').split(',')]; mins = int(sys.argv[2]) if len(sys.argv) > 2 else 240
    with ProcessPoolExecutor(min(5, len(seeds))) as p:
        for o in p.map(one, [(s, mins) for s in seeds]): print(o, flush=True)
