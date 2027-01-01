"""The beta tester: tries to break REDBACK.  py tests/play/beta.py TEST [TEST ...]   (it may put the helicopter somewhere by hand to save time; the game's rules are left alone)"""
import sys, os, random, math
sys.path[:0] = ['tools', 'tests/play']
import bot, game
from bot import *
def go(k, *x): e = Emu(*x); e.start(k); return e
def pk(e, n, v, w=1): a = SYM[n]; [e.do('poke $%X %d' % (a + i, v >> 8 * i & 255)) for i in range(w)]
def at(e, x, y, h=12): pk(e, 'px', x, 2); pk(e, 'py', y, 2); pk(e, 'alt', h); pk(e, 'vx', 0, 2); pk(e, 'vy', 0, 2)
def dumpc(e): return e.mem(0x4000, SYM['vars'] - 0x4000), e.mem(0x8000, 0x17FF) + bytes(0x801) + e.mem(0xA000, 0xD30) + bytes(0x2D0) + e.mem(0xB000, 0x800), e.mem(0xB800, 0x3000)
def same(a, b, m0=0x4000): return [(hex(o + i)) for p, q, o in zip(a, b, (0x4000, 0x8000, 0xB800)) for i in range(len(p)) if p[i] != q[i]]
def shot_on(e, s):
    """one of their shots, right where we are"""
    for j, v in enumerate((20, 1, 0, s.px & 255, s.px >> 8, 0, s.py & 255, s.py >> 8, 0, 0, 0, 0, 11)): e.do('poke $%X %d' % (0x7A40 + j, v))
def t_endwall():
    "flying stage: one last shot arrives after MISSION COMPLETE, on its last machine"
    e = go(2); s = e.step(0); pk(e, 'lives', 1); ways = game.way(np.load('build/s1.npz')['top'])[0]; at(e, ways[-1][0], 88); a = 0
    for i in range(400):
        s = e.step(0); a = a or s.over
        if s.over and not s.dead_t and s.over < 140: pk(e, 'armour', 2); shot_on(e, s)
        if s.leave: break
    return 'complete=%d; then shot: leave=%d (1 won, 2 lost) lives=%d' % (a > 0, s.leave, s.lives)
def t_endshot():
    "lands with everything done, takes off again at once, is shot down on its last machine"
    e = go(0); [e.step(0) for _ in range(8)]
    for i in range(3): e.do('poke $%X 8' % (0x7C00 + 16 * i))
    at(e, 150, 560, 3); a = 0
    for i in range(80):
        s = e.step(0); a = s.over
        if a: break
    pk(e, 'lives', 1)
    for i in range(300):
        s = e.step(UP)
        if s.alt >= 8 and not s.dead_t: pk(e, 'armour', 2); shot_on(e, s)
        if s.leave: break
    return 'complete=%d; then shot: leave=%d (1 won, 2 lost) lives=%d' % (a > 0, s.leave, s.lives)
def t_edges():
    "flies along all four edges and into the corners of each world, all buttons held"
    o = []
    for k in (0, 6, 2, 8):
        e = go(k); s = e.step(0); c0 = dumpc(e); H, W = np.load('build/%s.npz' % game.M[k]['world'])['art'].shape; bad = 0; late = 0
        for (x, y) in ((30, 40), (W - 30, 40), (W - 30, H - 20), (30, H - 20)) if k not in STAGES else ((24, H - 30), (W - 24, H - 200), (24, 700), (W - 24, 300)):
            at(e, x, y); pk(e, 'armour', 24)
            for i in range(120): p = s; s = e.step([UP | LEFT, UP | RIGHT, UP, DOWN | LEFT][i // 30] | GUNB | ROCK); late += s.frame - p.frame > 3; bad += not (20 <= s.px <= W and 20 <= s.py <= H)
            e.do('screen build/play/edge_%d_%d_%d.png 2' % (k, x, y))
        d = same(c0, dumpc(e)); err = e.mem(SYM['errors'], 1)[0]; o.append('flight %d: outside %d, pictures over 3 fields %d, read errors %d, code/tables changed %d %s' % (k + 1, bad, late, err, len(d), d[:3] + d[-3:])); e.p.stdin.close()
    return '; '.join(o)
def t_slots():
    "stands among the enemy and holds fire: does its gun ever fail for want of room (9 shots at most, theirs too)?"
    o = []
    for k, xy in ((1, (1040, 300)), (4, (1600, 400)), (9, (1010, 760)), (10, (1215, 610))):
        e = go(k); e.step(0); at(e, *xy); full = mt = n = mx = 0
        for i in range(700):
            pk(e, 'armour', 24); s = e.step(GUNB | ROCK | (LEFT if i % 90 < 45 else 0)); n += 1; c = len(s.foes) + s.mine; full += c >= 9; mx = max(mx, len(s.foes))
        o.append('flight %d: all nine in use %.0f%% of the time, most enemy shots at once %d' % (k + 1, 100 * full / n, mx)); e.p.stdin.close()
    return '; '.join(o)
def t_snipe():
    "stays just out of their reach and shoots: can they ever answer?"
    o = []
    for k, t, xy in ((0, 3, (512, 318)), (10, 11, (1215, 640)), (4, 3, (1500, 372))):
        e = go(k); s = e.step(0); at(e, xy[0] - 84, xy[1]); pk(e, 'hd8', 64); [e.step(0) for _ in range(70)]; a0 = s.armour; hit = 0; h0 = s.hp; a = s.armour; done = None
        for i in range(1500):
            c = GUNB | ROCK; m = [q for q in s.seen if q[1] == t]
            if m:
                _, _, x, y = min(m, key=lambda q: abs(q[2] - s.hsx)); dx, dy = x - s.hsx, y - s.hsy; d = math.hypot(dx, 2 * dy); q = off(bear(dx, dy), s.hd8); c |= (RIGHT if q > 5 else LEFT if q < -5 else 0) | (UP if d > 78 and abs(q) < 30 else DOWN if d < 70 and abs(q) < 30 else 0)
            p = s; s = e.step(c); hit += s.armour < p.armour
            if s.leave or s.dead_t: break
            if k == 10 and not e.mem(0x7C00 + 32 + 1, 1)[0] or k != 10 and not m and i > 200: done = i; break
        o.append('flight %d %s: %s after %d pictures, hit %d times, enemy hits taken off %d' % (k + 1, KIND[t], 'gone' if done else 'shot down' if s.dead_t else 'still there', i, hit, h0 - s.hp)); e.p.stdin.close()
    return '; '.join(o)
def t_pad():
    "sits on its pad; leaves the game alone; holds the stick without leaving"
    e = go(0); f = [e.step(0) for _ in range(1500)][-1]; r = 'a minute on the pad: fuel %d armour %d' % (f.fuel, f.armour)
    e.step(UP); [e.step(UP) for _ in range(60)]
    for i in range(7000):
        s = e.step(0)
        if s.dead_t: break
    return r + '; hovering untouched: shot down or dry after %d pictures (%d s), fuel %d' % (i, (s.frame - f.frame) / 50, s.fuel)
def t_keys():
    "presses every other key in flight: pause, leave, restart?"
    e = go(0); [e.step(UP) for _ in range(60)]; o = []
    for k in 'R X Z B C D E F G H I J K L N O T U V W Y 0 1 2 3 4 5 6 7 8 9 - ; : . SHIFT CTRL'.split():
        a = e.step(0); e.do('tap %s 6' % k); b = e.step(0); 
        if b.leave or b.frame - a.frame > 16: o.append(k)
    s = e.step(0); return 'keys that left or stopped the flight: %s; still flying: alt %d lives %d' % (o or 'none', s.alt, s.lives)
def t_mash():
    "random keys through the whole game, films and map too, with an eye on crashes and hangs"
    o = []
    for seed in map(int, os.environ.get('SEED', '1,2,3').split(',')):
        e = Emu(); r = random.Random(seed); K = 'SPACE SPACE SPACE RETURN Q A M , S O P C F T V V J1UP J1DOWN J1LEFT J1RIGHT J1FIRE J1FIRE J1ARM'.split(); dn = set(); last = None; still = 0; where = {}; c0 = None
        e.do('frames 200')
        for i in range(2600):
            k = r.choice(K); e.do(('up ' if k in dn else 'down ') + k); dn ^= {k}; e.do('frames %d' % r.choice((1, 2, 3, 5, 9, 20)))
            if r.random() < .01: [e.do('up ' + x) for x in dn]; dn.clear()
            if i % 50 == 0:
                e.do('frames 60'); m = e.mem(0x7000, 64 * 30); still = still + 1 if m == last else 0; last = m
                if still > 30: break
        n = e.mem(SYM['errors'], 1)[0]; fr = e.do('frame')[0]; e.do('screen build/play/mash_%d.png 2' % seed); o.append('seed %d: %s, read errors %d, reached %d%s' % (seed, fr, n, e.mem(SYM['reached'], 1)[0], ', STOOD STILL' if still > 30 else '')); e.p.stdin.close()
    return '; '.join(o)
def t_skip():
    "presses fire at every awkward moment of the films and the map"
    o = []
    for d in range(0, 120, 9):
        e = Emu(); e.do('until reel 1500;frames %d;tap SPACE 2;frames %d;tap RETURN 3;frames %d;tap SPACE 4;frames 30;tap SPACE 2;frames 7;tap SPACE 2;frames 300' % (d, d // 2 + 1, d + 1)); e.do('tap SPACE 4;frames 400;tap SPACE 4;frames 400;tap SPACE 4;until update 900'); a = e.do('frame;peek demo;peek errors'); b = e.do('frames 100;peek ticks'); c = e.do('frames 40;peek ticks'); o.append(b == c); e.p.stdin.close()
    return '%d of %d ways hung' % (sum(o), len(o))
def t_save():
    "the card refuses to write; the saved place is nonsense"
    e = Emu('sdwfail 9'); e.do('until reel 1500;frames 140;tap SPACE 6;until menu 300;frames 60;tap O 6;frames 60;tap SPACE 6;frames 20;tap O 6;tap Q 6;frames 20;tap SPACE 6;frames 200'); a = e.do('peek level;peek ticks'); e.do('tap SPACE 6;until reel 300;frames 100;tap SPACE 6;frames 200;tap SPACE 6;frames 60;tap SPACE 6;until film 400;frames 60;tap SPACE 6'); h = e.do('until update 900;peek demo;frame'); return 'card refuses: level chosen %s, game goes on: %s' % (a[0], h)
def t_low():
    "drops to its last drop of fuel over the pad, and runs dry in the middle of a rescue"
    e = go(1); e.step(0); at(e, 150, 560, 4); pk(e, 'fuel', 0); pk(e, 'ticks', 60); r = []
    for i in range(80): s = e.step(0)
    r.append('dry while settling on the pad: dead=%d lives=%d fuel=%d' % (s.dead_t, s.lives, s.fuel)); e.do('restore go'); e.step(0); at(e, 1040, 262); pk(e, 'fuel', 1); n = e.step(0).todo
    for i in range(260): s = e.step(0)
    r.append('dry over a rigger: lives %d, still to do %d (was %d)' % (s.lives, s.todo, n)); return '; '.join(r)
def t_dieafter():
    "lifts people, is shot down before it brings them home"
    e = go(1); [e.step(0) for _ in range(8)]; at(e, 1040, 262)
    for i in range(60): s = e.step(0)
    a = s.todo; pk(e, 'fuel', 0); pk(e, 'ticks', 60)
    for i in range(160): s = e.step(0)
    return 'to do after the lift %d; after being lost with them aboard %d, lives %d' % (a, s.todo, s.lives)
def t_walls():
    "flies straight into a wall in each flying stage and keeps the stick there"
    o = []
    for k in STAGES:
        for d in (LEFT, RIGHT):
            e = go(k); s = e.step(0); f = s.frame; n = 0; t = None
            for i in range(2500):
                p = s; s = e.step(d); 
                if s.dead_t and not p.dead_t: n += 1; t = t or i
                if s.leave: break
            o.append('flight %d %s: first lost after %s pictures, lost %d, ended %s after %d s at row %d' % (k + 1, 'left' if d == LEFT else 'right', t, n, {1: 'DONE', 2: 'lost', 0: 'no end'}[s.leave], (s.frame - f) / 50, s.py)); e.p.stdin.close()
    return '; '.join(o)
def t_blind():
    "flying stages: hands off the stick altogether, only fire held"
    o = []
    for k in STAGES:
        e = go(k); s = e.step(0); f = s.frame
        for i in range(5000):
            s = e.step(GUNB)
            if s.leave: break
        o.append('flight %d: %s after %d s, lives %d' % (k + 1, {1: 'DONE', 2: 'lost', 0: 'no end at row %d' % s.py}[s.leave], (s.frame - f) / 50, s.lives)); e.p.stdin.close()
    return '; '.join(o)
def t_top():
    "comes to the top edge of the map from high up: is anything written outside the picture?"
    o = []
    for k, xy in ((1, (1040, 90)), (4, (1560, 90)), (9, (1060, 90))):
        e = go(k); e.step(0); c0 = dumpc(e); at(e, *xy, 60); pk(e, 'hd8', 0); pk(e, 'settle', 25); hi = 0
        for i in range(140): s = e.step(UP | (0 if i < 90 else LEFT if i % 40 > 20 else RIGHT)); hi = max(hi, s.alt - s.py + 11)
        d = same(c0, dumpc(e)); o.append('flight %d: row %d height %d, above the picture by %d, changed %d %s' % (k + 1, s.py, s.alt, max(0, hi), len(d), d[:4])); e.p.stdin.close()
    return '; '.join(o)
def t_shade():
    "high beside the walls and roofs: does the shadow run out below?"
    o = []
    for k in (2, 5, 8, 6):
        e = go(k); s = e.step(0); c0 = dumpc(e); r = random.Random(1); c = 0
        for i in range(700):
            if i % 25 == 0: c = r.choice((LEFT, RIGHT, UP, UP | LEFT, UP | RIGHT, DOWN))
            if i % 100 == 0: pk(e, 'armour', 24)
            if k == 6 and i % 120 == 0: pk(e, 'alt', r.choice((12, 40, 60))); pk(e, 'px', r.randrange(300, 700), 2); pk(e, 'py', r.randrange(200, 900), 2)
            s = e.step(c)
            if s.leave: break
        d = same(c0, dumpc(e)); o.append('flight %d: %d pictures, changed %d %s' % (k + 1, i, len(d), d[:4])); e.p.stdin.close()
    return '; '.join(o)
def t_rockets():
    "all rockets away, a crate, the pad; on HARD the pad mends once"
    os.environ['LEVEL'] = '2'; e = go(0); [e.step(UP) for _ in range(60)]; n = [e.step(ROCK).rockets for _ in range(400)]; cr = [i for i in range(48) if e.mem(0x7C00 + 16 * i, 1)[0] == AMMO][0]; q = e.mem(0x7C00 + 16 * cr + 2, 4); at(e, q[0] | q[1] << 8, q[2] | q[3] << 8); a = [e.step(0) for _ in range(12)][-1].rockets; r = []
    for j in range(2):
        at(e, 150, 560, 2); pk(e, 'armour', 4); pk(e, 'rockets', 0); s = [e.step(0) for _ in range(300)][-1]; r.append((s.armour, s.rockets, s.fuel))
    os.environ['LEVEL'] = '1'; return 'fired down to %d, after a crate %d; on the pad from armour 4, rockets 0: %s, and a second time %s' % (n[-1], a, r[0], r[1])
def t_boss():
    "the command unit: shield, calls for help, hits it needs on each level"
    o = []
    for lv in (0, 1, 2):
        os.environ['LEVEL'] = str(lv); e = go(10); e.step(0); h0 = e.mem(0x7C21, 1)[0]; at(e, 1215, 690); pk(e, 'hd8', 0); msg = set()
        for i in range(60): pk(e, 'armour', 24); s = e.step(GUNB | ROCK); msg.add(s.msg if s.msgt else 0)
        h1 = e.mem(0x7C21, 1)[0]; e.do('poke $7C00 8;poke $7C10 8'); n = None; at(e, 1215, 690); pk(e, 'rockets', 99)
        for i in range(900):
            pk(e, 'armour', 24); q = [b for b in s.seen if b[1] == BOSS]; c = GUNB | ROCK
            if q: a = off(bear(q[0][2] - s.hsx, q[0][3] - s.hsy), s.hd8); c |= RIGHT if a > 8 else LEFT if a < -8 else 0
            s = e.step(c); msg.add(s.msg if s.msgt else 0)
            if not e.mem(0x7C21, 1)[0]: n = i; break
        al = sum(e.mem(0x7C00 + 16 * j, 1)[0] & 128 > 0 for j in range(48)); o.append('level %d: %d hits, under its shield still %d, gone after %s pictures, asleep %d, shield/help said %s' % (lv, h0, h1, n, al, sorted(msg))); e.p.stdin.close()
    os.environ['LEVEL'] = '1'; return '; '.join(o)
if __name__ == '__main__':
    for n in sys.argv[1:]:
        f = globals()['t_' + n]
        try: r = f()
        except Exception as x: r = 'FAILED: %r' % x
        print('%s (%s): %s' % (n, f.__doc__, r), flush=True)
