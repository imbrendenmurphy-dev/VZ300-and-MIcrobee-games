"""People of three kinds play the whole game: a beginner, an average and a good player.  They know only what has been on their screen, look for the way themselves, press keys a little early or late,
see creatures and attacks a moment after they happen, learn an attack by being in it, get hurt and die.  Nothing is filled up and nobody is taken out.
py tests/players.py run LEVEL SEED [minutes of play]  -> build/players/LEVEL_SEED.json, .txt        py tests/players.py all [seeds] [minutes]        py tests/players.py report
py tests/players.py bosses [tries]    every guardian, with the life one has by then, by each kind of player"""
import sys, os, json, random, time, subprocess; T0 = time.time(); sys.path[:0] = ['tests', 'tools']
if len(sys.argv) > 1 and sys.argv[1] in ('run', 'boss', 'late'): os.environ['LIMIT'] = '1000000'
from ride import *
import guards
H = CH * 4
# react: pictures until something seen is acted on; sig: how early or late a key is, in pictures; gross: how often a press goes quite wrong; think: a pause before each new plan; noise: how crooked the choice of the way is
# aim: how often a creature ahead is dealt with; know: how likely an attack is understood each time it is seen; look: how far ahead it is then dodged; travel: how often travelling is thought of; rest: life at which one looks for a cradle; read: seconds for a message
LEVELS = dict(beginner=dict(react=12, sig=2.4, gross=.04, think=25, noise=1., aim=.55, know=.25, look=10, travel=.3, rest=1, read=7), average=dict(react=8, sig=1.4, gross=.015, think=12, noise=.5, aim=.8, know=.45, look=16, travel=.7, rest=2, read=5), good=dict(react=5, sig=.8, gross=.005, think=6, noise=.25, aim=.95, know=.7, look=22, travel=1., rest=3, read=3.5))
WHERE = [0, 1, 2, 3, 4, 6]; AIMS = [(6, -7, 8, 0), (6, -10, 6, -4), (0, -13, 0, -6), (6, -4, 6, 4), (0, 0, 0, 6)]; KIND = {1: 'crawler', 2: 'flit', 3: 'icicle', 6: 'spitter', 7: 'spit'}; POWER = 'curl arc lamp picks fins line coat second-wind breaker damper'.split(); WALL = {CRACK: 'crack', PLATE: 'plate', GATE: 'gate'}
class Died(Exception): pass
class Fail(Exception): pass
class Over(Exception): pass
class Fake: pass
TIMES = {}
class Pilot2(Pilot):
    def __init__(s, z): super().__init__(); s.z = z; s.log = []
    def __call__(s, l):
        s.log = s.log[-6:] + [l[:300]]; t = time.time()
        try: a = super().__call__(l)
        except OSError: a = ''
        if s.p.poll() is not None or a.startswith('Unhandled') or not a and l[:3] != 'sim': raise SystemExit('PILOT: %s | %s | %s' % (a, s.p.stdout.read()[:900], s.log))
        TIMES['plan'] = TIMES.get('plan', 0) + time.time() - t; return a
class Player(VZ):
    def __init__(s, level, seed, minutes=240):
        s.lv = LEVELS[level]; s.level = level; s.rnd = random.Random('%s%s' % (level, seed)); s.seen = {}; s.hist = []; s.last = None; s.ev = []; s.deaths = []; s.hurts = {}; s.words = 0; s.fightp = 0; s.menu = 0; s.fseen = {}; s.fights = []; s.zones = set(); s.inzone = 0; s.most = minutes * 60; s.fails = 0; s.route = None; s.roll = {}; s.busy = 0; s.eng = None; s.died = False; s.bad = {}; s.given = {}; s.done = {}; s.travels = 0; s.hints = 0; s.spent = {}; s.what = 'start'; s.full = 0; s.quiet = 0; s.slept = {}; s.angry = None; s.cold = set(); s.tried = set(); s.far = 0
        super().__init__([], 'pl_%s%s' % (level[0], seed)); s.alone = False; s.pilot = Pilot2(s); s.file = 'build/players/%s_%s' % (level, seed)
    # ---- time: pictures at 25 a second, messages read, fights, the map
    def t(s): return (s.pics + s.fightp) / 25 + s.words * s.lv['read'] + s.menu
    def note(s, t):
        d = s.last or {}; s.ev.append((round(s.t()), t)); print('%6.1f min  %-14s life %s  %s' % (s.t() / 60, NAMES[d.get('region', 0)][4:], d.get('hlife'), t), flush=True)
    def save(s, end=''): json.dump(dict(level=s.level, end=end, secs=s.t(), pics=s.pics, deaths=s.deaths, hurts=s.hurts, fights=s.fights, events=s.ev, travels=s.travels, hints=s.hints, spent=s.spent), open(s.file + '.json', 'w'))
    def talk(s): s.words += 1; super().talk()
    # ---- one picture, and what we have seen of it
    def pic(s, h):
        q = super().pic(h)
        if q is None: return None
        e, cx, cy = [[int(v, 16) for v in l.split(':', 1)[1].replace(':', ' ').split() if len(v) == 2] for l in s.many(['peek ents 240', 'peek camx 2', 'peek camy 2'])]; q['camx'], q['camy'] = cx[0] | cx[1] << 8, cy[0] | cy[1] << 8
        if q['hy'] > 32767: q['hy'] -= 65536
        r = q['region']; w = q['warms'] >> r & 1; m = s.mask(r, w); x, y = q['camx'] >> 2, q['camy'] >> 2; dark = q['zone'] == 1 and not q['got_'][LAMP]
        if dark: x0, y0 = q['hx'] >> 2, q['hy'] >> 2; m[max(0, y0 - 5):y0 + 2, max(0, x0 - 4):x0 + 5] = True
        else: m[y:y + 14, x:x + 32] = True
        q['ents'] = [(e[i], e[i + 1] | e[i + 2] << 8, e[i + 3] | e[i + 4] << 8, e[i + 9], i // 10) for i in range(0, 240, 10) if e[i] in KIND]; s.hist.append(q); s.hist = s.hist[-20:]; p, s.last = s.last, q
        s.spent[NAMES[r]] = s.spent.get(NAMES[r], 0) + 1
        if p:
            jumped = p['region'] != r or abs(p['hx'] - q['hx']) + abs(p['hy'] - q['hy']) > 40
            if p['hlife'] <= 1 and q['hlife'] == q['lifemax'] and jumped and not s.infight(): s.dead(p, s.cause(p))
            elif q['hlife'] < p['hlife'] and not jumped: c = s.cause(q); s.hurts[c] = s.hurts.get(c, 0) + p['hlife'] - q['hlife']
        z = q['zone']; s.inzone = s.inzone + 1 if z and z not in s.zones and not q['got_'][{DARK: LAMP, DEEP: COAT}.get(z, 0)] else 0
        if s.inzone > 30: s.zones.add(z); s.inzone = 0; s.note('learns: the %s is not for us yet' % {DARK: 'dark', DEEP: 'deep cold and heat'}[z]); raise Fail('zone')
        if s.pics % 2000 == 0: s.save('playing')
        if s.t() > s.most: raise Over('time')
        if time.time() - T0 > float(os.environ.get('WALL', 1e9)): raise Over('stopped')
        return q
    def infight(s): return False
    def cause(s, d):
        n = [(abs(x - d['hx']) + abs(y - d['hy']), k) for k, x, y, _, _ in d['ents'] if abs(x - d['hx']) < 22 and abs(y - d['hy']) < 22]
        if n: return KIND[min(n)[1]]
        c = REG[d['region']].cells(d['warms'] >> d['region'] & 1); x, y = d['hx'] >> 2, d['hy'] >> 2
        if (c[max(0, y - 4):y + 5, max(0, x - 5):x + 6] == HARM).any(): return 'slag and spikes'
        return {1: 'the dark', 2: 'deep cold or heat'}.get(d['zone'], 'something else')
    def dead(s, d, c): s.deaths.append(dict(t=s.t(), region=NAMES[d['region']], x=d['hx'] // 4, y=d['hy'] // 4, cause=c, doing=s.what)); s.note('DIES of %s at %d, %d (on the way to: %s)' % (c, d['hx'] // 4, d['hy'] // 4, s.what)); s.died = True; s.route = None
    # ---- the land as we know it: rock where we have not been
    def mask(s, r, w):
        if (r, w) not in s.seen:
            m = np.zeros((CH, CW), bool); o = s.seen.get((r, 1 - w))
            if o is not None: m |= o & (REG[r].cells(0) == REG[r].cells(1))
            s.seen[r, w] = m
        return s.seen[r, w]
    def known(s, d): r = d['region']; w = d['warms'] >> r & 1; return np.where(s.mask(r, w), REG[r].cells(w, s.op(d)), ROCK).astype(np.uint8)
    def op(s, d): r = d['region']; return tuple(i for i in range(len(REG[r].walls)) if d['opened_'][r] >> i & 1)
    def world(s, d, goal=()):
        r = d['region']; w = d['warms'] >> r & 1; q = REG[r]; c = s.known(d); key = (c.tobytes(), tuple(d['got_']), tuple(goal), len(s.zones), d['beaten'])
        if key == s.pilot.map: return
        f = 'build/t/%s_%d.cells' % (s.tag, os.getpid()); f in CELLF or (CELLF.append(f), atexit.register(lambda: os.path.exists(f) and os.remove(f))); c.tofile(f); P = s.pilot; P('map %d %d %s' % (CW, CH, f)); P('rings ' + ' '.join('%d %d' % (x * 4 + 2, y * 4 + 2) for y, x in zip(*np.nonzero(c == RING)))); P('got ' + ' '.join(map(str, d['got_'])))
        av = [(x0 * 4 - 4, x1 * 4 + 4, y0 * 4, y1 * 4 + 1) for x0, y0, x1, y1, *_ in q.doors]
        if q.boss and not d['beaten'] >> q.boss[0] & 1 and (w or q.boss[0] == 5): _, x0, y0, x1, y1 = q.boss; av.append((x0 * 4, x1 * 4, y0 * 4, y1 * 4 + 1))
        av += [(x0 * 4, x1 * 4, y0 * 4, y1 * 4 + 1) for k, x0, y0, x1, y1 in q.zones if k in s.zones and not d['got_'][{DARK: LAMP, DEEP: COAT}[k]]]
        P('avoid ' + ' '.join(str(v) for a in av if a not in goal for v in a)); s.pilot.map = key
    def reach(s, d, wide=0, crop=True):
        """where we can get to on the land as we know it (prove.reach, on no more of the map than has been seen)"""
        r = d['region']; q = REG[r]; k = Fake(); k.__dict__.update(q.__dict__); c = s.known(d); x, y = d['hx'] >> 2, max(1, min(CH - 1, d['hy'] + 3 >> 2)); m = s.mask(r, d['warms'] >> r & 1); t = time.time(); a0, b0, a1, b1 = 0, 0, CW, CH
        if crop: X = np.nonzero(m.any(0))[0]; Y = np.nonzero(m.any(1))[0]; a0, a1, b0, b1 = max(0, min(X[0], x) - 3), min(CW, max(X[-1], x) + 4), max(0, min(Y[0], y) - 3), min(CH, max(Y[-1], y) + 4)
        c = c[b0:b1, a0:a1]; h, w = c.shape; cx = lambda v: max(0, min(w, v - a0)); cy = lambda v: max(0, min(h, v - b0)); k.cells = lambda *a: c; k.zones = [(z[0], cx(z[1]), cy(z[2]), cx(z[3]), cy(z[4])) for z in q.zones if z[0] in s.zones]; k.boss = (q.boss[0], cx(q.boss[1]), cy(q.boss[2]), cx(q.boss[3]), cy(q.boss[4]), *q.boss[5:]) if q.boss else q.boss
        st = [(max(0, min(w - 1, x + a - a0)), max(1, min(h - 1, y + b - b0))) for a in ((0,) if not wide else (0, -1, 1, 2, -2)) for b in ((0,) if not wide else (0, 1, -1, 2))]; was = Pv.H, Pv.CW, Pv.CH; REG[r] = k; Pv.H, Pv.CW, Pv.CH = h * 4, w, h
        try: o = Pv.reach(r, d['warms'] >> r & 1, sum(b << i for i, b in enumerate(d['got_'])), s.op(d), st, bool(q.boss) and d['beaten'] >> q.boss[0] & 1 == 1)
        finally: REG[r] = q; Pv.H, Pv.CW, Pv.CH = was; TIMES['reach'] = TIMES.get('reach', 0) + time.time() - t
        S = np.zeros((H, CW), bool); S[b0 * 4:b1 * 4, a0:a1] = o; return S
    # ---- hands
    def human(s, keys):
        """the keys as a person presses them: each change a little early or late, now and then quite wrong"""
        o = []; i = 0; sg = s.lv['sig'] * max(.4, .88 ** s.fails)
        while i < len(keys):
            j = i
            while j < len(keys) and keys[j] == keys[i]: j += 1
            n = j - i
            if j < len(keys): n = max(1, n + round(s.rnd.gauss(.15 * sg, sg) + (s.rnd.gauss(0, 8) if s.rnd.random() < s.lv['gross'] else 0)))
            o += [keys[i]] * n; i = j
        return o
    def skill(s, kind):
        """how surely we deal with one of these: better each time one of them has been the death of us"""
        n = sum(1 for q in s.deaths if q['cause'] == KIND[kind]); return 1 - (1 - s.lv['aim']) * (.5 + .5 * .8 ** n)
    def creature(s, d, k):
        """what we do about somebody in the way; None: go on"""
        if len(s.hist) <= s.lv['react'] or d['hmode'] != 0 or d['hcurl'] or d['region'] != s.hist[-1 - s.lv['react']]['region']: s.eng = None; return None
        o = s.hist[-1 - s.lv['react']]; way = -1 if k & 4 else 1 if k & 8 else -1 if d['hface'] else 1
        if s.eng:
            n, t = s.eng; e = [e for e in o['ents'] if e[4] == n]
            if not e or t > 70 or abs(e[0][1] - d['hx']) > 75: s.eng = None; s.roll[n] = (s.pics, False); return None
        else:
            e = [e for e in o['ents'] if e[0] in (1, 2, 6) and not e[3] & 128 and 0 < (e[1] - d['hx']) * way < (62 if e[0] != 2 else 48) and abs(e[2] - d['hy']) < (12 if e[0] != 2 else 40)]
            if s.angry and s.pics - s.angry > 60: s.angry = None
            if s.angry: e = [e for e in o['ents'] if e[0] in (1, 2, 6) and not e[3] & 128 and abs(e[1] - d['hx']) < 45 and abs(e[2] - d['hy']) < 34]
            if not e: return None
            e = [min(e, key=lambda e: abs(e[1] - d['hx']))]; n = e[0][4]
            if s.angry: s.roll[n] = (s.pics, s.rnd.random() < .5 + s.skill(e[0][0]) / 2); s.angry = None
            if n not in s.roll or s.pics - s.roll[n][0] > 200: s.roll[n] = (s.pics, s.rnd.random() < s.skill(e[0][0]))
            if not s.roll[n][1]: return None
            s.eng = (n, 0)
        n, t = s.eng; s.eng = (n, t + 1); kind, x, y, *_ = e[0]; dx = x - d['hx']; dy = y - (4 if kind != 2 else 3) - (d['hy'] - 7); k = 0
        if abs(dx) > 6 and (dx < 0) != bool(d['hface']): return L if dx < 0 else R_                                         # turn to it
        if kind == 2 and dy < -10: k = U | (0 if abs(dx) < 10 else L if dx < 0 else R_)                                    # it comes from above
        elif abs(dy) > 9 and kind != 2: return 0
        return k | (F if t % 8 < 5 else 0)
    # ---- to a place, as we know the land.  Raises Fail or Died
    def to(s, x0, x1, y0, y1, how=1, tag='', goal=(), until=None, tries=0, most=0):
        d = s.last if s.last and s.quiet == s.pics else s.on(); here = d['region']; t0 = s.pics; none = far = 0; s.route = None; s.died = False
        while True:
            s.check(d, here, until); 
            if until and until(d) or not until and x0 <= d['hx'] < x1 and y0 <= d['hy'] < y1 and (not how & 1 or d['hmode'] == 0) and (not how & 2 or d['hcurl']) and (not how & 4 or not d['hcurl']) and (not how & 8 or d['hvx'] == 0): return d
            if d['region'] != here: raise Fail('elsewhere')
            if s.pics - t0 > 25 * 60: raise Fail('a minute and no nearer')
            if s.inslag(d): d = s.out(d); s.route = None; continue
            s.world(d, goal); s.tell(d); a = None; keys = []
            if s.route:
                i = min(range(len(s.route)), key=lambda i: abs(s.route[i][0] - d['hx']) + abs(s.route[i][1] - d['hy'])); g = s.route[i]
                if abs(g[0] - d['hx']) + abs(g[1] - d['hy']) < 48 and i + 50 < len(s.route):
                    c = [j for j in range(i + 30, min(i + 110, len(s.route))) if s.route[j][2] != 1]
                    if c: j = min(c, key=lambda j: abs(j - i - 55)); g = s.route[j]; a = s.pilot('plan %d %d %d %d 16 30000' % (g[0] - 4, g[0] + 5, g[1] - 1, g[1] + 2)).split()
                if a and a[0] == 'ok' and len(a) > 2: keys = list(bytes.fromhex(a[2]))
            if not keys:
                a = s.pilot('plan %d %d %d %d %d 250000' % (x0, x1, y0, y1, how)).split()
                if a[0] == 'none' and int(a[1]) >= 250000 and (tag != 'looking round' or abs(x0 - d['hx']) + abs(y0 - d['hy']) > 320) and far < 3: far += 1; a = s.pilot('plan %d %d %d %d %d 3000000' % (x0, x1, y0, y1, how)).split()      # (a long way: think harder)
                if a[0] == 'ok' and len(a) > 2: keys = list(bytes.fromhex(a[2])); s.route = [(int(w[0]), int(w[1]), int(w[5])) for w in (w.split() for w in s.pilot('sim ' + a[2]).split(';')) if w]
                elif a[0] == 'ok':
                    q = s.step(d, 0); d = q or s.on(); none += 1
                    if none > 20: raise Fail('there, and it is not so')
                    continue
            if not keys and a and a[0] == 'none' and int(a[1]) < 400 and d['hmode'] == 1:                          # falling into the slag, and nothing to be done about it: land, then out()
                s.route = None; d = s.step(d, 0) or s.on(); continue
            if not keys:
                none += 1; s.route = None
                if none > (3 if how == 16 and tag == 'looking round' else 6): raise Fail('no way')
                k = s.rnd.choice((0, L, R_, L | J, R_ | J)); k &= ~12 if any(abs((q[0] + q[2]) * 2 - d['hx']) < 90 and abs(q[3] * 4 - d['hy']) < 50 for q in REG[here].doors) else 63
                for _ in range(s.rnd.randint(4, 14)): d = s.step(d, k) or s.on(); s.check(d, here, until)
                continue
            if len(keys) < 4 and x0 <= d['hx'] < x1 and y0 <= d['hy'] < y1:
                none += 1
                if none > 20: raise Fail('there, and it is not so')
            for k in s.human(keys):
                h0 = d['hlife']; c = s.creature(d, k); q = s.step(d, k if c is None else c)
                if q is None: d = s.on(); break
                d = q; s.check(d, here, until)
                if until and until(d) or d['region'] != here: break
                if d['hlife'] < h0:
                    s.angry = s.pics; s.eng = None
                if d['hlife'] < h0:                                                                                       # hurt: a moment of not knowing what to do
                    for _ in range(s.lv['react']): d = s.step(d, 0) or s.on(); s.check(d, here, until)
                    break
                if c is not None and s.eng is None: break
    def step(s, d, k): return s.pic(k)
    def inslag(s, d): c = REG[d['region']].cells(d['warms'] >> d['region'] & 1, s.op(d)); y = max(0, min(CH - 1, d['hy'] - 1 >> 2)); return any(c[y, max(0, min(CW - 1, x))] == HARM for x in (d['hx'] - 4 >> 2, d['hx'] >> 2, d['hx'] + 3 >> 2))
    def out(s, d):
        """in the slag: out of it, with a leap"""
        r = d['region']; w = d['warms'] >> r & 1; c = REG[r].cells(w, s.op(d)); y = d['hy'] - 1 >> 2; x = d['hx'] >> 2; a = b = 0
        while x - a > 0 and c[y, x - a] == HARM: a += 1
        while x + b < CW - 1 and c[y, x + b] == HARM: b += 1
        m = s.mask(r, w); L_ = []                                                          # is there a ledge above us to be seen?  Then up there
        for yy in range(max(0, y - 9), y):
            xx = max(0, x - 16)
            while xx < min(CW, x + 17):
                if c[yy, xx] == LEDGE and m[yy, xx]:
                    e = xx
                    while e < CW and c[yy, e] == LEDGE: e += 1
                    L_.append(((y - yy) * 2 + max(0, xx - x, x - e), xx, e, yy)); xx = e
                xx += 1
        if L_ and s.rnd.random() < .5 + s.lv['aim'] / 2:
            _, x0, x1, yy = min(L_); g = np.where(s.known(d) == HARM, AIR, s.known(d)).astype(np.uint8); f = 'build/t/%s_%d.pool' % (s.tag, os.getpid()); g.tofile(f); P = s.pilot; P('map %d %d %s' % (CW, CH, f)); os.remove(f); P('got ' + ' '.join(map(str, d['got_']))); P('avoid '); s.pilot.map = None
            for _ in range(s.lv['react'] // 2): d = s.pic(0) or s.on()
            if s.died or d['region'] != r: return d
            s.tell(d); q = P('plan %d %d %d %d 1 60000' % (x0 * 4, x1 * 4, yy * 4, yy * 4 + 1)).split()
            if q[0] == 'ok' and len(q) > 2:
                s.angry = None; h = d['hlife']
                for k in s.human(list(bytes.fromhex(q[2]))):
                    d = s.pic(k) or s.on()
                    if s.died or d['region'] != r: return d
                    if d['hlife'] < h: break                                                 # thrown off: look again
                return d
        k = L if a < b or a == b and s.rnd.random() < .5 else R_; k = k ^ 12 if s.rnd.random() < .2 else k; n = s.rnd.randint(9, 14); s.angry = None
        for i in range(s.lv['react'] // 2 + n + 10):
            j = i - s.lv['react'] // 2; q = s.pic(0 if j < 0 else J | k if j < n else k if j < n + 6 else 0); d = q or s.on()
            if s.died or d['region'] != r: return d
        return d
    def check(s, d, here, until):
        if s.died: s.died = False; raise Died()
    # ---- a guardian
    def infight(s): return s.busy
    def guardian(s):
        s.busy = 1
        try: s.fight()
        finally: s.busy = 0; s.many(['sym build/main.sym']); s.hist = []; s.last = None; s.eng = None; s.pilot.map = None
    def fight(s):
        z = s; lv = s.lv; z('frames 40'); n = z.peek(str(OVF['who']))[0]; g = guards.GUARDS[n]; Z = np.load('build/guard%d.npz' % n); C = [Z[str(k)] for k in Z['names']]; names = [str(q) for q in Z['names']]; got = z.peek('got', 10); was = z.peek('beaten')[0]; r = z.peek('region')[0]
        z.many(['sym build/ov_fight.sym', 'until picture 200']); m = np.zeros((14, 32), np.uint8); m[13] = 1; m[:, 0] = m[:, 31] = 1
        for x0, y, x1 in g.ledges: m[y, x0:x1] = 2
        P = Pilot(); f = 'build/t/%s_%d' % (z.tag, os.getpid()); m.tofile(f + '.fc'); P('sky'); P('map 32 14 %s.fc' % f); P('rings'); P('avoid'); P('got ' + ' '.join(map(str, got))); V = SYM['vars']; plan = []; old = []; pics = 0; last = -1; sure = False; since = 0; hurt = {}; life = None; hp0 = hp = None; tired = 0
        while pics < 9000:
            o = z.many(['peek vars %d' % (SYM['varsend'] - V), 'peek held 1', 'peek under 1', 'peek blink 1', 'peek now 1', 'peek cn 1', 'peek hp 1']); b = [[int(v, 16) for v in w.split(':')[1].split()] for w in o]; v = b[0]; G = lambda k, w=1: v[SYM[k] - V] | (v[SYM[k] - V + 1] << 8 if w > 1 else 0)
            now = b[4][0]
            if now >= len(C): break
            clip = C[now]; i = max(0, len(clip) - b[5][0]); hp = b[6][0]; hp0 = hp0 or hp; d = {k: G(k, 2 if k in WORDS else 1) for k in ('hx', 'hy', 'hyf', 'hvx', 'hvy', 'hmode', 'hface', 'hside', 'hcurl', 'hwet', 'hknock', 'hdrop', 'hcoy', 'jbuf', 'hwind', 'hrun', 'hdash', 'hmant')}; d.update(held=b[1][0], under=b[2][0], blink=b[3][0], ringx=0, ringy=0, zt=0, zx=0, zy=0, sel=0, selx=0, sely=0); d['hy'] -= 65536 * (d['hy'] > 32767)
            if life is not None and G('hlife') < life: hurt[names[now]] = hurt.get(names[now], 0) + 1; plan = []
            life = G('hlife')
            if now != last or i < since: k_ = (n, now); s.fseen[k_] = s.fseen.get(k_, 0) + 1; sure = s.rnd.random() < 1 - (1 - lv['know']) ** (s.fseen[k_] - 1) if s.fseen[k_] > 1 else s.rnd.random() < lv['know'] / 3; last = now; new = True
            else: new = False
            since = i
            if i == lv['react']: plan = []
            if not plan:
                j = max(0, i - lv['react']) if not sure else i
                if sure: a = clip[i:i + lv['look'] + 4]; n_ = lv['look']
                else: a = np.repeat(clip[min(j, len(clip) - 1)][None], 10, 0); n_ = 9                                        # what we saw a moment ago; it might stay there
                w = clip[min(j, len(clip) - 1)][1793:1797]; a = np.concatenate([np.zeros((1, 2048), np.uint8), a]); a.tofile(f + '.boxes'); P('boxes %s.boxes %d' % (f, len(a))); p_, s.pilot = s.pilot, P; z.tell(d); s.pilot = p_
                tx = (int(w[0]) + int(w[2])) // 2 if w[1] or w[3] else 64
                if w[3] and w[1] > 30: tx = max(12, tx - 40) if d['hx'] < tx else min(114, tx + 40)
                p = P('live %d %d 3000' % (n_, tx)).split(); plan = s.human(list(bytes.fromhex(p[2] if len(p) > 2 else ''))[:9] + [0])[:12] or [0]
            k = plan.pop(0); wk = clip[min(max(0, i - lv['react'] // 2), len(clip) - 1)][1793:1797]
            if (wk[1] or wk[3]) and not d['hcurl'] and now in (1, 5, 6, 7, 8, 9) and s.rnd.random() < .5 + lv['aim'] / 2:
                for up in (0, 1):
                    q = -1 if (k & 4 or not k & 12 and d['hface']) else 1; am = 0 if not up else 1 if k & 12 else 2; ox, oy, vx, vy = AIMS[am]
                    if any(wk[0] - 2 <= d['hx'] + q * (ox + vx * t) <= wk[2] + 2 and wk[1] - 1 <= d['hy'] + oy + vy * t <= wk[3] + 1 for t in range(1, 12)): k |= F | up; break
                else:
                    if not k & 0x2E and d['hmode'] == 0 and wk[1] <= d['hy'] - 7 <= wk[3]: k |= R_ if d['hx'] < wk[0] else L
                if k & F and pics % 4 == 3: k &= ~F
            c = z.press(k); z.keys = k; o = z.many(c + ['frames 0', 'until picture 20']); pics += 1
            if 'NOT' in o[-1]:
                if z.peek('ovl')[0] != 1: break
                z.talk(); o = z('until picture 40')
                if 'NOT' in o:
                    z.talk()
                    for _ in range(20):
                        if z.peek('ovl')[0] != 1: break
                        z.talk()
                    break
                plan = []
        P.p.kill(); z.many(['sym build/main.sym']); s.fightp += pics; z.hold(0); won = z.peek('beaten')[0] != was; [os.path.exists(f + e) and os.remove(f + e) for e in ('.fc', '.boxes')]
        s.fights.append(dict(who=g.name, won=won, secs=pics / 25, hurt=hurt, left=life, hp=hp, hp0=hp0)); s.note('%s %s in %.0f s; hit by %s; it had %s of %s left' % (g.name, 'BEATEN' if won else 'BEATS US', pics / 25, hurt, hp, hp0))
        if not won: s.deaths.append(dict(t=s.t(), region=NAMES[r], x=0, y=0, cause=g.name, doing='the guardian')); s.died = True
    # ---- what to do next
    def think(s):
        for _ in range(int(s.lv['think'] * s.rnd.uniform(.5, 1.6))): s.pic(0) or s.on()
    def sig(s, d): return (tuple(d['got_']), d['warms'], d['beaten'], tuple(d['opened_']), len(s.zones))
    def cost(s, d, x, y, f=1.): return (abs(x * 4 - d['hx']) + 1.5 * abs(y * 4 - d['hy']) + 20) * f * 2 ** s.rnd.gauss(0, s.lv['noise'])
    def options(s, d, S):
        r = d['region']; w = d['warms'] >> r & 1; q = REG[r]; m = s.mask(r, w); o = []; got = d['got_']; add = lambda c, *g: o.append((c * (1 + 1.5 * s.bad.get(g[:3], 0)), g)) if s.bad.get(g[:3], 0) < (12 if g[0] == 'guard' else 5) else None
        for i, (k, x, y) in enumerate(q.items):
            if m[y - 2, x] and not d['items_'][r] >> i & 1 and Pv.at(S, x, y): add(s.cost(d, x, y, .4), 'item', r, i)
        if q.hearth and not w and r not in s.cold and m[q.hearth[1] - 3, q.hearth[0]] and Pv.at(S, *q.hearth, 9): add(s.cost(d, *q.hearth, .7), 'hearth', r, 0)
        if q.boss and (w or q.boss[0] == 5) and not d['beaten'] >> q.boss[0] & 1 and m[q.boss[4] - 1, q.boss[1]] and Pv.in_(S, q.boss[1] - 3, q.boss[2], q.boss[3] + 4, q.boss[4]) and (d['hlife'] > d['lifemax'] * .6 or s.level == 'beginner' and not [f for f in s.fights if f['who'] == guards.GUARDS[q.boss[0]].name]): add(s.cost(d, q.boss[1], q.boss[4], .8), 'guard', r, 0)
        for i, (k, x0, y0, x1, y1, *sw) in enumerate(q.walls):
            if d['opened_'][r] >> i & 1: continue
            if k == GATE: ok = got[ARC] and m[sw[1] - 2, sw[0]] and Pv.in_(S, sw[0] - 5, sw[1], sw[0] + 6, sw[1] + 4)
            else: ok = got[CURL if k == CRACK else BREAKER] and (m[y1 - 1, x0] or m[y1 - 1, x1 - 1]) and (Pv.in_(S, x0 - 3, y1 - 1, x0 + 1, y1) or Pv.in_(S, x1, y1 - 1, x1 + 4, y1))
            if ok: add(s.cost(d, x0, y1, .6), 'wall', r, i)
        c = s.known(d); air = m & ~np.isin(c, SOLID); un = ~m; fr = un & (np.roll(air, 1, 0) | np.roll(air, -1, 0) | np.roll(air, 1, 1) | np.roll(air, -1, 1)); G = s.given.setdefault((r, w), np.zeros((CH, CW), np.uint8)); fr &= G < 2
        ys, xs = np.nonzero(fr); cells = list(zip(ys.tolist(), xs.tolist())); s.rnd.shuffle(cells); SS = S.reshape(CH, 4, CW).any(1); fl = m & (np.isin(c, SOLID) | (c == LEDGE)); fl |= np.roll(fl, 1, 1); wet = m & np.isin(c, (VINE, WATER, FLOWL, FLOWR, RING)); ice = m & (c == ICE); wet |= np.roll(ice, 2, 1) | np.roll(ice, -2, 1); wet |= np.roll(wet, 1, 0) | np.roll(wet, 2, 0); TT = S[::4] & fl | SS & wet; done = np.zeros((CH, CW), bool); n = 0
        for y, x in cells:
            if done[y, x]: continue
            done[max(0, y - 6):y + 7, max(0, x - 6):x + 7] = True; y0, y1, x0, x1 = max(0, y - 3), min(CH, y + 9 + s.far), max(0, x - 21), min(CW, x + 22); b = TT[y0:y1, x0:x1].copy(); b[:max(0, y - y0 + 1)] |= SS[y0:y + 1, x0:x1]
            if not b.any(): continue
            p = np.argwhere(b) + (y0, x0); e = np.abs(p[:, 1] - x) + 2 * np.abs(p[:, 0] - y - 2) + np.abs(p[:, 1] * 4 - d['hx']) / 24; j = p[int(e.argmin())]; rows = np.nonzero(S[j[0] * 4:j[0] * 4 + 4, j[1]])[0]; add(s.cost(d, x, y), 'look', r, (int(y), int(x)), int(j[1]) * 4, int(j[0]) * 4 + int(rows[0])); n += 1
            if n > 24: break
        for i, (x0, y0, x1, y1, t, x, y) in enumerate(q.doors):
            if m[y1 - 2, x0] and Pv.in_(S, x0 - 1, y0, x1 + 1, y1) and not any(a == t for a, _ in s.seen): add(s.cost(d, x0, y1, 1.3), 'door', r, i)
        return o
    def doors(s, d, S):
        """the known doors we can get to from here"""
        r = d['region']; m = s.mask(r, d['warms'] >> r & 1); return [i for i, (x0, y0, x1, y1, *_ ) in enumerate(REG[r].doors) if m[y1 - 2, x0] and Pv.in_(S, x0 - 1, y0, x1 + 1, y1)]
    def journey(s, d, goals):
        """by the map: to a cradle of another place, if we think of it.  -> we are there"""
        if not (d['warms'] or d['got_'][DAMPER]) or s.rnd.random() > s.lv['travel']: return False
        z = s; z.on(); z.on(); z.tap(64); z('frames 30'); z.tap(16); z('frames 25'); M_ = MAP; pk = lambda n: z.peek('$%04X' % M_[n])[0]; s.menu += 8
        if pk('trav') == 1:
            n = pk('trn')
            for _ in range(n):
                if pk('shown') in goals: s.travels += 1; to = pk('shown'); z.tap(16); z('frames 60'); s.last = None; s.hist = []; z.on(); s.note('travels to %s' % NAMES[to]); return True
                z.tap(8, 4); z('frames 10'); s.menu += 1.5
            z.tap(64); z('frames 15')
        z.tap(64); z('frames 40'); s.last = None; z.on(); return False
    def turn(s):
        """one thing"""
        d = s.on(); s.quiet = s.pics; r = d['region']
        if r == HEART and d['warms'] >> HEART & 1 and d['raceleft']: return s.race(d)
        for _ in range(50):                                                               # come to rest first
            if d['hmode'] in (0, 2, 3, 5) and not d['hvx'] or d['hwet']: break
            d = s.pic(0) or s.on()
        if d['region'] != r: return
        for _ in range(12):
            if not s.inslag(d): break
            d = s.out(d)
            if s.died: s.died = False; return
        if d['region'] != r: return
        s.quiet = s.pics; S = s.reach(d)
        if S.sum() < 300: S = s.reach(d, 1)
        q = REG[r]; m = s.mask(r, d['warms'] >> r & 1)
        cr = [(abs(x * 4 - d['hx']) + abs(y * 4 - d['hy']), x, y) for x, y in q.cradles if m[y - 1, x] and Pv.at(S, x, y)]
        if d['hlife'] <= s.lv['rest'] and d['hlife'] < d['lifemax'] and cr and s.bad.get(('rest', r, 0), 0) < 3: _, x, y = min(cr); return s.do(d, ('rest', r, (x, y)))
        near = [c for c in cr if c[0] < (60 if s.level == 'beginner' else 160) and s.bad.get(('rest', r, c[1:]), 0) < 2 and ((r, *c[1:]) not in s.slept or d['hlife'] < d['lifemax'] * .7 and s.pics - s.slept[(r, *c[1:])] > 250)]
        if near: return s.do(d, ('rest', r, near[0][1:]))
        o = s.options(d, S)
        if o: return s.do(d, min(o)[1])
        if os.environ.get('V') == '2': c = s.known(d); air = s.mask(r, d['warms'] >> r & 1) & ~np.isin(c, SOLID); un = ~s.mask(r, d['warms'] >> r & 1); fr = un & (np.roll(air, 1, 0) | np.roll(air, -1, 0) | np.roll(air, 1, 1) | np.roll(air, -1, 1)); ys, xs = np.nonzero(fr); s.note('  nothing at %d %d, reach %d, bad %s; unseen by air: %s' % (d['hx'] // 4, d['hy'] // 4, S.sum(), {k: v for k, v in s.bad.items() if k[0] != 'look'}, list(zip(xs.tolist(), ys.tolist()))[::4][:30]))
        if cr and d['hlife'] < d['lifemax'] * .7 and s.bad.get(('rest', r, 0), 0) < 3: _, x, y = min(cr); h = d['hlife']; s.do(d, ('rest', r, (x, y))); s.on()['hlife'] > h or s.bad.__setitem__(('rest', r, 0), s.bad.get(('rest', r, 0), 0) + 1); return      # out of ideas, and hurt: sleep on it
        s.done[r] = s.sig(d); D_ = s.doors(d, S); pend = {t for t, _ in s.seen if s.done.get(t) != s.sig(d) and t != r}
        if pend:
            k = {t: d2 for t, d2 in pend and [(t, 0) for t in pend]}
            if s.full < 40 and s.journey(d, pend): s.full += 1; return
            ways = []                                                                     # through which door: the one nearest to anything still to be looked at
            for i in D_:
                a = {r: 0, REG[r].doors[i][4]: 1}; todo = [REG[r].doors[i][4]]
                while todo:
                    b = todo.pop(0)
                    for dd in REG[b].doors:
                        if dd[4] not in a and any(k_ == dd[4] for k_, _ in s.seen): a[dd[4]] = a[b] + 1; todo.append(dd[4])
                h = [a[t] for t in pend if t in a and t != r]
                if h and s.bad.get(('door', r, i), 0) < 4: ways.append((min(h) + s.rnd.random() * .5 + s.bad.get(('door', r, i), 0), i))
            if ways: return s.do(d, ('door', r, min(ways)[1]))
        # nothing left that we know of: another age, then?
        if d['got_'][DAMPER]:
            al = {t for t, _ in s.seen if REG[t].hearth and t != HEART}                    # each place once in its other age, in whatever order comes to mind
            if al <= s.tried: s.tried = set(); s.cold = set(); s.given = {}; s.bad = {}; s.done = {}; s.far = 3      # been everywhere in both ages: look afresh, also where we had given up, and for what is a little further up
            if r in al - s.tried and m[q.hearth[1] - 3, q.hearth[0]] and Pv.at(S, *q.hearth, 9): s.note('nothing left: tries the other age here'); return s.do(d, ('hearth', r, 1))
            if al - s.tried - {r} and s.journey(d, al - s.tried - {r}) : s.full = 0; return s.other()
            if D_: s.full = 0; return s.do(d, ('door', r, s.rnd.choice(D_)))
        s.lost(d)
    def other(s):
        d = s.on(); r = d['region']; S = s.reach(d)
        if REG[r].hearth and r not in s.tried and Pv.at(S, *REG[r].hearth, 9): s.note('tries the other age here'); s.do(d, ('hearth', r, 1))
    def lost(s, d):
        """at the end of our wits.  First everything once more; then we ask somebody: ten minutes gone, and we are told where there is more to see"""
        if d['hmode'] == 1 or s.reach(d, 1).sum() < 12:                                    # not lost at all: in a pit, or in mid-air
            for _ in range(s.rnd.randint(8, 20)): s.pic(s.rnd.choice((L, R_)) | J) or s.on()
            s.pic(0) or s.on(); s.stuck = getattr(s, 'stuck', 0) + 1
            if s.stuck % 60: return
        s.bad = {}; s.given = {}; s.done = {}; s.full = 0; s.hints += 1; s.menu += 180 if s.hints % 2 else 600
        if s.hints % 2: s.note('LOST: knows nothing more, tries everything again (at %d, %d; mode %d curled %d; in reach %d)' % (d['hx'] // 4, d['hy'] // 4, d['hmode'], d['hcurl'], s.reach(d).sum()))
        else:
            pw = sum(b << i for i, b in enumerate(d['got_'])); op = frozenset((a, i) for a in range(8) for i in range(8) if d['opened_'][a] >> i & 1); bt = frozenset(a for a in range(8) if REG[a].boss and d['beaten'] >> REG[a].boss[0] & 1); Pv.explore((d['region'], d['hx'] >> 2, max(1, d['hy'] + 3 >> 2)), d['warms'], pw, op, bt, frozenset()); s.note('ASKS SOMEBODY the way; there is more in %s' % ', '.join(NAMES[r] for r in Pv.ENT))
            for r in Pv.ENT: w = d['warms'] >> r & 1; s.mask(r, w)[:] = True
        if s.hints > 24: raise Over('gives up')
    def do(s, d, g):
        os.environ.get('V') == '2' and s.note('  .. %s' % (g,)); what, r, i, *x = g; name = {'look': 'looking round', 'item': 'an item', 'hearth': 'the hearth', 'guard': 'the guardian', 'rest': 'a cradle', 'door': 'a door', 'wall': 'a wall'}[what]; s.what = name; s.think(); s.fails = s.bad.get(g[:3], 0); h0 = len(s.deaths)
        try:
            if what == 'look':
                y_, x_ = i; w = d['warms'] >> r & 1; m = s.mask(r, w); err = None
                try: s.to(x[0] - 3, x[0] + 4, x[1] - 1, x[1] + 2, 16, name, until=lambda q: m[y_, x_]) if not m[y_, x_] else None
                except Fail as e: err = e
                q = s.last
                if not m[y_, x_] and q and q['region'] == r and abs(q['hx'] - x[0]) < 24 and abs(q['hy'] - x[1]) < 24 and q['hmode'] in (0, 2, 3):      # not to be seen from here: a hop towards it
                    for _ in range(2):
                        k = R_ if x_ * 4 > q['hx'] else L
                        for j in range(26):
                            q = s.pic(k if j < 3 else k | J if j < 14 else k ^ 12 if j < 22 else 0) or s.on(); s.check(q, r, None)
                            if q['region'] != r: return
                        if m[y_, x_]: break
                        q = s.to(x[0] - 3, x[0] + 4, x[1] - 1, x[1] + 2, 16, name)
                if not m[y_, x_]: raise err or Fail('still not to be seen')
            elif what == 'rest':
                X, Y = i; s.to(X * 4 - 4, X * 4 + 5, Y * 4 - 2, Y * 4 + 2, 9, name)
                for _ in range(8): s.on()
                s.slept[r, X, Y] = s.pics
            elif what == 'guard': q = REG[r].boss; a = (q[1] * 4, q[3] * 4, q[2] * 4, q[4] * 4 + 1); s.to(*a, 16, name, goal=[a], until=lambda e: e['beaten'] >> q[0] & 1); s.note('is past %s' % s.fights[-1]['who'] if s.fights else '')
            elif what == 'door': t = REG[r].doors[i][4]; new = not any(a == t for a, _ in s.seen); s.door(r, i); s.note('goes through to %s%s' % (NAMES[t], ' for the first time' if new else ''))
            elif what == 'item': s.item(r, i); k = REG[r].items[i][0]; s.note('FINDS %s' % (POWER[k] if k < 10 else 'a heat cell' if k == CELL else 'a log'))
            elif what == 'wall': s.wall(r, i); s.note('opens the %s' % WALL[REG[r].walls[i][0]])
            elif what == 'hearth':
                if r == HEART: s.what = 'the last hearth'
                s.hearth(r); lit = s.on()['warms'] >> r & 1; s.note('LIGHTS' if lit else 'PUTS OUT'); s.full = 0; s.bad = {}; (s.cold.discard if lit else s.cold.add)(r); lit or s.tried.add(r)      # (put out on purpose: look round in the cold before lighting it again)
        except Died: s.bad[g[:3]] = s.bad.get(g[:3], 0) + .5
        except (Fail, Lost, AssertionError) as e:
            s.bad[g[:3]] = s.bad.get(g[:3], 0) + 1
            if what == 'look': y_, x_ = i; G = s.given.get((r, d['warms'] >> r & 1)); G is not None and G.__setitem__((slice(max(0, y_ - 3), y_ + 4), slice(max(0, x_ - 3), x_ + 4)), G[max(0, y_ - 3):y_ + 4, max(0, x_ - 3):x_ + 4] + 1)
            if os.environ.get('V'): s.note('   cannot: %s %s %s from %s: %s' % (what, i, [v // 4 for v in x], s.last and (s.last['hx'] // 4, s.last['hy'] // 4, s.last['hmode']), str(e)[:90]))
    def race(s, d):
        s.mask(HEART, 1)[:] = True; s.what = 'the race'; s.fails = 2; x = 212; t = d['raceleft']
        try: s.to(x * 4 - 8, x * 4 + 9, 95, 98, 9, 'the bridge', until=lambda q: q['raceleft'] == 0 or q['region'] != HEART or q['hy'] in (95, 96, 97) and abs(q['hx'] - x * 4) < 9 and q['hmode'] == 0)
        except (Died, Fail, Lost): return
        q = s.last
        if q['raceleft'] and q['region'] == HEART: s.note('ON THE BRIDGE with %d s left' % q['raceleft']); raise Over('finished')
MAP = {q[1]: int(q[0], 16) for q in (l.split() for l in open('build/ov_map.sym')) if len(q) > 1}
def run(level, seed, minutes=240):
    os.makedirs('build/players', exist_ok=True); s = Player(level, seed, minutes); s.tap(F); s('frames 40'); s.tap(F); s('frames 60')
    play(s)
def play(s):
    end = '?'
    try:
        s.on()
        while True:
            try: s.turn()
            except (Died, Fail): s.died = False
    except Over as e: end = str(e)
    except (Exception, SystemExit) as e:
        import traceback; traceback.print_exc(file=sys.stdout); end = 'BROKEN %s %s' % (type(e).__name__, str(e)[:200])
    s.note('END: %s   (%.0f s of work: %s)' % (end, time.time() - T0, {k: round(v) for k, v in TIMES.items()})); s.save(end); print(s('peek errors')); s.p.kill(); s.pilot.p.kill()
def late(level, seed, minutes, hearths):
    """a player who takes over from the one who knows the way, after so many hearths: to try out the end"""
    import quest
    path = quest.ways()['full']; pos, warm, pw, op, beat, taken = START, 0, 0, frozenset(), frozenset(), frozenset(); os.makedirs('build/players', exist_ok=True)
    for h in path[:min(6, hearths)]: pw, op, beat, taken, *_ = Pv.explore(pos, warm, pw, op, beat, taken); pos = (h, REG[h].hearth[0] - 9, REG[h].hearth[1]); warm ^= 1 << h
    if hearths == 7: pos = (HEART, 68, 72); op = op | {(HEART, 0), (HEART, 1)}
    s = Player(level, 'late%s' % seed, minutes); s.file = 'build/k17/late_%s%s' % (level, seed); s.begin(pos, warm, pw, op, beat, taken, 11)
    for r in range(8 if hearths == 7 else 7):                                                                    # (all of it seen as it is now, except the way to the Heart)
        s.mask(r, warm >> r & 1)[:] = True
        if r == STACKS: s.mask(r, 0)[:34, 236:] = False; s.mask(r, 1)[:34, 236:] = False
    if hearths >= 6: s.cold = {STACKS}; s.tried = {STACKS}
    print('path', [NAMES[r] for r in path], 'from', NAMES[pos[0]], 'powers', bin(pw)); play(s)
def boss(level, n, tries, life=0):
    import quest
    r = WHERE[n]; q = REG[r].boss; path = quest.ways()['full']; pos, warm, pw, op, beat, taken = START, 0, 0, frozenset(), frozenset(), frozenset()
    for h in path:
        a = Pv.explore(pos, warm, pw, op, beat, taken)
        if r in a[2]: break
        pw, op, beat, taken, *_ = a; pos = (h, REG[h].hearth[0] - 9, REG[h].hearth[1]); warm ^= 1 << h
    pw = pw or 1; pw &= ~(1 << 9) if n < 5 else 1023; life = life or min(12, 6 + len([1 for a, i in taken if REG[a].items[i][0] == CELL]) // 3); out = []; print('powers', [POWER[i] for i in range(10) if pw >> i & 1], 'life', life)
    s = Player(level, 'boss%d' % n, 6000); s.begin((r, (q[1] + q[3]) // 2, q[4]), 0 if n == 5 else 1 << r, pw, (), (), (), life)
    for t in range(tries):
        if t: s.poke(beaten=0, spared=0, shown_g=255, met=1, restr=r, restx=(q[1] + q[3]) * 2, resty=q[4] * 4, lifemax=life, hlife=life, goto=2)
        for i in range(80):
            if s.peek('ovl')[0] == 1 and (i > 6 or not t): break
            s('frames 8') if i % 4 else VZ.talk(s)
        s('frames 20')
        if s.peek(str(OVF['who']))[0] != n: print('(not in the hall)'); continue
        s.guardian(); out.append(s.fights[-1]); s('frames 100')
        for i in range(20):
            if s.peek('ovl')[0] != 1: break
            VZ.talk(s)
    json.dump(out, open('build/players/boss_%s_%d.json' % (level, n), 'w')); s.p.kill(); s.pilot.p.kill()
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'run': run(a[1], a[2], float(a[3]) if len(a) > 3 else 240)
    elif a[0] == 'late': late(a[1], a[2], float(a[3]), int(a[4]))
    elif a[0] == 'boss': boss(a[1], int(a[2]), int(a[3]))
    elif a[0] == 'all':
        from concurrent.futures import ThreadPoolExecutor
        os.makedirs('build/players', exist_ok=True); jobs = [(l, str(i)) for i in range(int(a[1]) if len(a) > 1 else 3) for l in ('beginner', 'average', 'good')]; most = a[2] if len(a) > 2 else '360'
        def go(j): f = open('build/players/%s_%s.txt' % j, 'w'); subprocess.call([sys.executable, 'tests/players.py', 'run', *j, most], stdout=f, stderr=subprocess.STDOUT); print(j, open(f.name).read().strip().split('\n')[-2:], flush=True)
        with ThreadPoolExecutor(7) as ex: list(ex.map(go, jobs))
    elif a[0] == 'bosses':
        from concurrent.futures import ThreadPoolExecutor
        def go(j): return j, subprocess.run([sys.executable, 'tests/players.py', 'boss', j[0], str(j[1]), a[1] if len(a) > 1 else '20'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
        with ThreadPoolExecutor(7) as ex:
            for j, o in ex.map(go, [(l, n) for n in range(6) for l in LEVELS]): print(j, o.strip().split('\n')[-1][:200], flush=True)
        for n in range(6):
            for l in LEVELS:
                F = json.load(open('build/players/boss_%s_%d.json' % (l, n))); w = [f for f in F if f['won']]; h = {}
                for f in F:
                    for k, v in f['hurt'].items(): h[k] = h.get(k, 0) + v
                fst = next((i + 1 for i, f in enumerate(F) if f['won']), None); print('%-13s %-9s won %2d of %2d (first at try %s), %3.0f s, %.1f hits a fight, had %2.0f%% left when it won; by %s' % (guards.GUARDS[n].name, l, len(w), len(F), fst, np.mean([f['secs'] for f in F]), np.mean([sum(f['hurt'].values()) for f in F]), 100 * np.mean([f['hp'] / f['hp0'] for f in F if not f['won']] or [0]), sorted(h.items(), key=lambda q: -q[1])[:3]))
    elif a[0] == 'report':
        import glob, collections; R = [json.load(open(f)) for f in sorted(glob.glob('build/players/*_*.json')) if 'boss' not in f]
        for l in LEVELS:
            P = [q for q in R if q['level'] == l]
            if not P: continue
            print('\n%s (%d players)' % (l.upper(), len(P)))
            for q in P: print('   %-9s after %5.1f h, %3d deaths, %d travels, asked %d times' % (q['end'][:9], q['secs'] / 3600, len(q['deaths']), q['travels'], q['hints'] // 2))
            c = collections.Counter(d['cause'] for q in P for d in q['deaths']); print('   died of:', ', '.join('%s %d' % k for k in c.most_common(12)))
            c = collections.Counter(d['region'] for q in P for d in q['deaths']); t = collections.Counter()
            for q in P: t.update(q['spent'])
            print('   by place (deaths, minutes of play, a player):', '; '.join('%s %.1f, %.0f' % (k[4:], c[k] / len(P), v / 1500 / len(P)) for k, v in t.most_common()))
            c = collections.Counter((d['region'], d['x'] // 12 * 12, d['y'] // 10 * 10) for q in P for d in q['deaths'] if d['x']); print('   worst spots:', '; '.join('%s %d,%d: %d' % (*k, v) for k, v in c.most_common(8)))
            for n in range(6):
                f = [[g for g in q['fights'] if g['who'] == guards.GUARDS[n].name] for q in P]; f = [g for g in f if g]
                if f: print('   %-13s met by %d, beaten by %d; tries %s' % (guards.GUARDS[n].name, len(f), sum(any(e['won'] for e in g) for g in f), ' '.join('%d%s' % (len(g), '' if g[-1]['won'] else '+') for g in f)))
            for q in P:
                lit = [(e[0], i) for i, e in enumerate(q['events']) if e[1] == 'LIGHTS']; pw = [(e[0] // 60, e[1][6:]) for e in q['events'] if e[1].startswith('FINDS') and e[1][6:] in POWER]; print('   powers at minute:', ' '.join('%s %d' % (n, m) for m, n in pw), '| hearths:', ' '.join('%d' % (m // 60) for m, _ in lit))
