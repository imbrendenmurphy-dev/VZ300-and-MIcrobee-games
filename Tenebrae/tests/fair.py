"""Is every creature fair to a person?   py tests/fair.py [cast,cast..] [kinds] [player,..]  -> build/t/fair_CAST.json, and a table (tests/fairsum.py reads them all)
Each creature is met where it lives, alone, on the same floor, with each weapon, at the level she has when she first gets there, by three players:
  masher   walks up and strikes as fast as the key goes, whatever happens
  wary     has never seen it: strikes when it is near enough, gives way when it is too near or has hurt her
  knows    has been told its trick (KNOWS below)
All three see everything LATE pictures late (0.28 s), judge distances a few dots wrong, change their minds at most every third picture, and miss a beat now and then.
Creatures one does not fight (what falls from a ceiling) are passed under instead: 'masher' runs, 'wary' walks up, stops at the first sign of anything, and goes on when it is over"""
import sys, os, random, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q, numpy as np
from concurrent.futures import ThreadPoolExecutor
E0 = bot.SYM['ents']; CAST = {0: (Q.KEEP, 'dead'), 1: (Q.TOP, 'clock'), 2: (Q.DANCE, 'ball'), 3: (Q.THEATRE, 'stage'), 4: (Q.GLASSES, 'glass'), 5: (Q.TOMBS, 'bones'), 6: (Q.LAKE, 'lake'), 7: (Q.FIRES, 'cook'), 8: (Q.OUTER, 'wall'), 9: (Q.THR, 'court')}
NAMES = dict(dead='crawler bat lamp guard choirboy', clock='soldier hands weight wheel cuckoo', ball='couple mask chandelier footman mirror', stage='horse puppet limelight tragedian devil', glass='rose bees creeper mandrake toadstool', bones='bones skull spider sexton hand', lake='crab light drip diver eel', cook='rat cleaver hook scullion pepper', wall='cannonball raven bats archer wind', court='courtier crown banner jester chair')
LEVEL = dict(dead=(1, 6), clock=(4, 5), ball=(3, 5), stage=(7, 8), glass=(6, 7), bones=(2, 7), lake=(7, 8), cook=(2, 5), wall=(7, 7), court=(8, 8))      # when she first gets there (tests/hard.py), standing and turned
PASSED = {('dead', 3), ('clock', 3), ('ball', 3), ('stage', 3), ('cook', 3), ('wall', 3), ('court', 3), ('glass', 8), ('cook', 8), ('wall', 8)}                 # not to be fought, but got past
LATE, SLOPPY, LAPSE, MOST = 7, 4, .1, 300; ARMS = [(16, 17), (25, 18), (17, 19)]                                                                              # a blade: how far ahead its middle is, how far it cuts from there
class S:                                                                                    # what she sees: d dots to the right, dy rows down (its feet - hers), st and age the creature's, near, to, fro: keys, face: she looks at it
    pass
def reach(a): return ARMS[a][0] + ARMS[a][1]
def fight(s, near, keep=15):
    """strike as soon as it can be reached, give way when it is nearer than keep"""
    if s.a < max(keep, s.wide) and s.room: return s.fro
    if not s.face: return s.to
    if s.a > near: return '' if s.comes and s.a < near + 26 else s.to                         # (it is coming anyway: let it)
    return 'F' if s.beat else ''
def high(s): return ('J' if s.dy < -20 and s.n % 16 < 6 else '')
def low(s): return 'D' + ('F' if s.beat and s.face else '') if s.a < s.far and s.face else fight(s, s.far)
# ---- the tricks.  s.k(...) = fight as anybody does
def k_guard(s): return (s.fro if s.a < 40 else '') if 2 <= s.st < 24 else fight(s, s.far, 12) if 24 <= s.st < 58 else (s.to if s.a > 46 else '')
def k_singer(s): return fight(s, s.far) if s.age & 63 >= 38 else '' if s.face else s.to
def k_soldier(s): return low(s) if s.st >= 50 else ('J' + s.to if s.a < 34 else '') if s.st >= 14 else fight(s, s.far)
def k_hands(s): return ('D' if s.a < 60 else '') if 1 <= s.st < 31 else fight(s, s.far) + high(s)
def k_cuckoo(s): return 'D' + ('F' if s.beat and s.face else '') if 1 <= s.st < 37 else (s.to if s.a > 28 or not s.face else 'D')
def k_mask(s): return s.to if not s.face or s.a > s.far else fight(s, s.far) + high(s)
def k_foot(s): return fight(s, s.far, 12)
def k_mirror(s): return ('D' if s.a > 12 else s.fro) if 1 <= s.st < 20 else fight(s, s.far, 16)
def k_puppet(s): return fight(s, s.far) + ('J' if s.a < 30 and s.n % 16 < 6 else '')
def k_actor(s): return (low(s) if s.st >= 72 else '') if s.st >= 64 else (s.fro if s.a < 40 else '') if 1 <= s.st < 20 else fight(s, s.far, 20)
def k_devil(s): return (s.fro if s.a < 32 else '') if 1 <= s.st < 12 else (fight(s, s.far, 17)) if s.st else (s.to if s.a > 22 else '')
def k_rose(s): return (s.fro if s.a < 50 else '') if 1 <= s.st < 14 else fight(s, s.far, 14) if 14 <= s.st < 35 else fight(s, s.far, 12) if s.st else (s.to if s.a > 42 else '')
def k_bees(s): return 'F' if s.beat and s.face and s.a < s.far + 6 else (s.to if s.a > s.far + 6 or not s.face else '')
def k_drake(s): return (fight(s, s.far, 10) if s.life <= s.hard * 2 or s.st < 6 else s.fro) if 1 <= s.st < 38 else fight(s, s.far, 10) if s.st >= 38 else s.to if s.a > 20 else ''
def k_bones(s): return low(s) if s.st else fight(s, s.far)
def k_skull(s): return 'D' if s.st and s.st < 40 else fight(s, s.far) + high(s)
def k_spider(s): return (s.fro if s.a < 22 else fight(s, s.far, 18)) if s.way else (s.to if s.a > 16 else '')
def k_sexton(s): return fight(s, s.far, 12)
def k_hand(s): return 'F' if s.st and s.beat else low(s)
def k_crab(s): return low(s) if s.st >= 9 else fight(s, s.far)
def k_light(s): return (s.fro if s.a < 60 else '') if 1 <= s.st < 26 else fight(s, s.far, 10) if s.st >= 26 else fight(s, s.far, 28)
def k_drip(s): return (s.fro if s.a < 26 else '') if s.st < 3 and s.st else fight(s, s.far) if s.st else (s.to if s.a > 18 else '')
def k_diver(s): return ('D' if s.a > 14 else s.fro) if s.st else fight(s, s.far, 16)
def k_eel(s): return ('J' if s.st >= 14 and s.a < 90 else '') if 12 <= s.st < 32 and not s.wet else (s.fro if s.a < 50 and s.st < 32 and s.st and s.wet else fight(s, s.far, 14))
def k_cleaver(s): return s.fro if 1 <= s.st < 16 and s.a < 26 else fight(s, s.far, 10) if s.st >= 40 else (s.fro if s.n % 50 < 25 else s.to) if s.st == 0 and s.a > 30 else ''
def k_scull(s): return s.fro if 1 <= s.st < 22 and s.a < 40 else fight(s, s.far, 12)
def k_ball(s): return fight(s, s.far)
def k_raven(s): return 'D' if s.st and s.st < 38 else fight(s, s.far) + high(s)
def k_archer(s): return fight(s, s.far, 12) if s.st < 12 or s.st > 26 else (s.to if s.a > 26 else s.fro)
def k_court(s): return ('D' if s.st == 0 and s.a < 40 else fight(s, s.far, 12)) if s.a < 44 else s.to
def k_crown(s): return 'D' if s.st and s.st < 48 or s.a < 10 and not s.st else fight(s, s.far, 0) + high(s)
def k_jester(s): return ('F' if s.beat and s.face else '') if s.st and s.a > s.far else fight(s, s.far, 14)
def k_chair(s): return ('F' if s.beat else '') if s.st == 2 else ('J' + s.to if s.a < 36 else '') if s.st == 1 else fight(s, s.far, 14)
KNOWS = dict(guard=k_guard, choirboy=k_singer, soldier=k_soldier, hands=k_hands, cuckoo=k_cuckoo, mask=k_mask, footman=k_foot, mirror=k_mirror, puppet=k_puppet, tragedian=k_actor, devil=k_devil, rose=k_rose, bees=k_bees, mandrake=k_drake, bones=k_bones, skull=k_skull, spider=k_spider, sexton=k_sexton, hand=k_hand, crab=k_crab, light=k_light, drip=k_drip, diver=k_diver, eel=k_eel, cleaver=k_cleaver, scullion=k_scull, raven=k_raven, archer=k_archer, courtier=k_court, crown=k_crown, jester=k_jester, chair=k_chair)
SIGNS = dict(lamp=(1, 99), weight=(1, 15), chandelier=(47, 61), hook=(1, 99), banner=(44, 88), pepper=(1, 46), wind=(1, 56))                                    # what there is to see of it before it does anything: (ix+9) from, to
def floor(g, x, y):
    c = x // 4; r = y // 4
    while r < Q.CH and g[r, c] not in (1, 2): r += 1
    if r >= Q.CH: return None
    ok = lambda q: 2 <= q < Q.CW - 2 and g[r, q] in (1, 2) and np.isin(g[max(0, r - 6):r, q - 1:q + 2], (Q.AIR, Q.WATER)).all()
    a = b = c
    while ok(a - 1): a -= 1
    while ok(b + 1): b += 1
    return r * 4, a * 4 + 4, b * 4
class Arena:
    def __init__(s, cast, w):
        s.cast, s.w = cast, w; s.k, s.name = CAST[cast]; z = s.z = bot.VZ('sdlat 6000 500', 'joyif off'); z.begin(); w and z.turn(); z.at(s.k, w); g = s.g = Q.W[s.k].cells(w); s.put = None
        ok = np.isin(g[1:], (1, 2)) & (g[:-1] == Q.AIR); y, x = [(int(a) + 1, int(b)) for a, b in zip(*np.nonzero(ok)) if 20 < b < Q.CW - 20 and a > 12 and np.isin(g[a + 1, b - 4:b + 5], (1, 2)).all() and (g[a - 6:a + 1, b - 4:b + 5] == Q.AIR).all()][7]
        z.put(x * 4, y * 4); s.sync(); s.home = [z.peek('$%X' % (E0 + 11 * i), 11) for i in range(23)]
    def sync(s):
        """at the start of a picture (there everybody can be read); a message is sent away"""
        for i in range(60):
            s.z('until play.frame 40')
            if 'play.frame+0' in s.z('regs'): return
            s.z.hold(''); s.z('tap S 4')
        raise RuntimeError('no picture any more')
    def spots(s, kind):
        o = []
        for i, e in enumerate(s.home):
            if e[0] != kind: continue
            x, y = (e[1] | e[2] << 8) - s.z.ox, (e[3] | e[4] << 8) - s.z.oy; f = floor(s.g, x, y if kind in (1, 7, 8) and s.cast else y - (4 if s.cast and kind != 3 else 0))
            if f and f[2] - f[1] > (24 if s.cast == 1 else 40) and f[0] - y < (72 if kind == 8 and not s.cast else 54 if kind == 2 else 110): o.append((min(f[2] - x, 100) + min(x - f[1], 100), i, x, *f))
        return sorted(o, reverse=True)
    def ready(s, kind, spot, arm, side):
        z = s.z; _, i, x, y, lo, hi = spot; e = s.home[i]; away = 74 if kind not in (3,) else 60; hx = x + side * away
        if not lo + 6 <= hx <= hi - 6: hx = x - side * away
        if not lo + 6 <= hx <= hi - 6: hx = max(lo + 6, min(hi - 6, hx)) if hi - x < x - lo else hi - 8; hx = lo + 8 if x - lo > hi - x else hi - 8
        z('poke arms 7'); z('poke arm %d' % arm); z('poke lifemax 12'); z('poke level %d' % (LEVEL[s.name][s.w] - 1)); z.put(hx, y); s.sync(); X, Y = hx + z.ox, y + z.oy
        for j in range(23): z('poke $%X 0' % (E0 + 11 * j))
        z('frames 4'); s.sync(); [z('poke %s %d' % q) for q in (('hx', X & 255), ('hx+1', X >> 8), ('hy', Y & 255), ('hy+1', Y >> 8), ('hinv', 0), ('hlife', 12), ('arm', arm), ('hface', int(hx > x)), ('dust', 75))]
        b = list(e); b[10] = 0; b[5] = 0; b[8] = 0; b[9] = 0; [z('poke $%X %d' % (E0 + 11 * i + q, v)) for q, v in enumerate(b)]; return hx
    def meet(s, kind, spot, arm, side, who, seed):
        z = s.z; name = NAMES[s.name].split()[(1, 2, 3, 7, 8).index(kind)]; passed = (s.name, kind) in PASSED; hx0 = s.ready(kind, spot, arm, side); _, i, x0, y, lo, hi = spot; r = random.Random(seed); q = E0 + 11 * i; past = []; key = ''; held = 0; beat = 0; hurts = []; life = 12; cuts = 0; elife = s.home[i][6]; sore = 0; w0 = z.peek('warm')[0]; end = 'time'; goal = hi - 10 if hx0 < x0 else lo + 10
        far0 = min(abs(goal - x0), 70); goal = x0 + (far0 if hx0 < x0 else -far0); hard = [4, 5, 9][arm] + LEVEL[s.name][s.w] - 1; wait = 0
        for n in range(MOST):
            s.sync(); e = z.peek('$%X' % q, 11); hx, hy = z.word('hx'), z.word('hy')
            if z.peek('warm')[0] != w0: end = 'left'; break
            if e[0] != kind: end = 'WON' if e[0] in (0, 4, 5, 6) else 'left'; break
            o = S(); o.d = (e[1] | e[2] << 8) - z.ox - hx; o.dy = (e[3] | e[4] << 8) - z.oy - hy; o.st, o.age, o.way, o.life = e[9], e[5], e[7], e[6]; far = -1 if e[7] else 1
            if name == 'cuckoo' and 14 <= o.st < 34: o.d += 32 * far                         # (what she sees is the bird, the rose's head, the nearer half of the horse)
            if name == 'rose' and 14 <= o.st < 35: o.d += 30 * far
            if name == 'horse' and o.st: o.d = min(o.d - o.st, o.d + o.st, key=abs)
            o.ex = o.d + hx; past.append(o); s1 = past[max(0, n - LATE)]; v = S(); v.__dict__.update(s1.__dict__); v.n = n; v.hard = hard; v.wide = 24 if name == 'horse' else 0
            step = s1.ex - past[max(0, n - LATE - 4)].ex; v.d = s1.ex + step * LATE // 4 - hx + int(r.gauss(0, SLOPPY)); v.a = abs(v.d); v.comes = step * v.d < 0 and abs(step) > 2      # (anybody sees which way it is going, and knows where they are themselves)
            v.to, v.fro = ('R', 'L') if v.d > 0 else ('L', 'R'); v.face = (z.peek('hface')[0] == 0) == (v.d > 0); v.beat = z.peek('atkt')[0] == 0 and n % 4 < 2; v.far = reach(arm) + 4; v.wet = z.peek('hwet')[0]; v.room = lo + 14 < hx < hi - 14 or (hx <= lo + 14) == (v.fro == 'R')
            if passed:
                a, b = SIGNS.get(name, (1, 99)); on = 'R' if goal > x0 else 'L'; shown = a <= v.st < b
                if (hx - goal) * (1 if goal > x0 else -1) >= 0: end = 'PAST'; break
                if who == 'masher': want = on
                elif name == 'banner': want = '' if v.st >= a else on
                elif name == 'wind': want = 'D' if shown else on
                elif shown and abs(x0 - hx) < 46 and (x0 - hx) * (1 if goal > x0 else -1) > 6: want = '' if abs(x0 - hx) > 22 else v.fro; wait += 1
                elif name in ('lamp', 'weight', 'hook') and v.st == 0 and 10 < abs(x0 - hx) < 20 and wait == 0 and (x0 - hx) * (1 if goal > x0 else -1) > 0: want = on
                else: want = on
            elif who == 'masher': want = (v.to if not v.face and v.a > 3 or v.a > v.far - 4 else '') + ('F' if v.beat and v.a < v.far + 12 else '') + ('J' if v.dy < -24 and n % 16 < 6 else '')
            elif sore > n: want = v.fro if v.room else 'J' + v.to
            elif who == 'wary' or name not in KNOWS: want = fight(v, v.far) + high(v)
            else: want = KNOWS[name](v)
            if hx < lo + 8: want = want.replace('L', '')
            if hx > hi - 8: want = want.replace('R', '')
            if 'F' in want and 'F' in key and held > 2: want = want.replace('F', '')
            if want != key and (held >= 3 or n < 2) and r.random() > LAPSE: key = want; held = 0
            held += 1; z.hold(key); l = z.peek('hlife')[0]
            if l < life: hurts.append((n, life - l)); sore = n + LATE + 10
            life = l
            if l < 5: z('poke hlife 12'); life = 12
        z.hold(''); return dict(end=end, n=n, hurts=hurts, x=x0, y=y)
def one(q):
    cast, w, kind, whos = q; r = []; name = '?'
    try:
        a = Arena(cast, w); name = NAMES[a.name].split()[(1, 2, 3, 7, 8).index(kind)]; sp = a.spots(kind)[:3]
        passed = (a.name, kind) in PASSED
        for who in whos:
            if passed and who == 'knows': continue
            for arm in ((0,) if passed else (0, 1, 2)):
                for t in range(4 if passed else 3):
                    if not sp: continue
                    for again in range(3):                                                   # (she has rung a bell, or woken a guardian: once more, from the start)
                        try: m = a.meet(kind, sp[(t + again) % len(sp)], arm, 1 if t & 1 else -1, who, 97 * t + arm + 1000 * again)
                        except RuntimeError: m = dict(end='left')
                        if m['end'] != 'left': r.append(dict(cast=a.name, name=name, warm=w, who=who, arm=arm, **m)); break
                        a.z.p.kill(); a = Arena(cast, w)
        e = a.z.peek('errors')[0]; a.z.p.kill(); return r, ('%s %d: no room anywhere' % (name, w) if not sp else 'errors %d' % e if e else '')
    except BaseException: import traceback; return r, '%s %d: %s' % (name, w, traceback.format_exc()[-400:])
if __name__ == '__main__':
    A = sys.argv[1:]; casts = [c for c in CAST if not A or CAST[c][1] in A[0].split(',') or A[0] == 'all']; kinds = [int(q) for q in A[1].split(',')] if len(A) > 1 and A[1] != 'all' else (1, 2, 3, 7, 8); whos = A[2].split(',') if len(A) > 2 else ('masher', 'wary', 'knows')
    import fairsum; R = []; tag = A[3] if len(A) > 3 else 'fair'
    with ThreadPoolExecutor(7) as p:
        for r, bad in p.map(one, [(c, w, k, whos) for c in casts for w in (0, 1) for k in kinds]): R += r; bad and print('WRONG ', bad, flush=True)
    for c in casts:
        f = 'build/t/%s_%s.json' % (tag, CAST[c][1]); m = [r for r in R if r['cast'] == CAST[c][1]]; json.dump(m, open(f, 'w'))
    print(fairsum.table(R), flush=True)
