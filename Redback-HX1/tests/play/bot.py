"""People of different skill, played by programs: REDBACK in the real emulator (vzemu -i), one decision a picture.
A bot is given only what is on the screen or the panel (56 rows of ground, the bars, the arrow's eight ways, the number left), late by its reaction time and with mistakes.
It knows the place it has taken off from, and what it has seen itself.  It never sees the list of targets, the map, or where somebody waits.
  py tests/play/bot.py SKILL FLIGHT SEED [SEED ...]     -> a line of JSON for each to build/play/log.jsonl"""
import subprocess, sys, os, json, math, random
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); os.makedirs('build/play', exist_ok=True)
SYM = {}
for l in open('build/main.sym'):
    p = l.split()
    if len(p) >= 2: SYM[p[1]] = int(p[0], 16)
SHIELD = int(dict(l.split(' equ ') for l in open('build/const.inc'))['M_SHIELD'])
V0, V1 = SYM['vars'], SYM['codeend']
TANK, TRUCK, GUN, BOAT, RADAR, DRUM, FIRE, WRECK, MAN, BOSS, AMMO = 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12
KIND = {1: 'tank', 2: 'truck', 3: 'gun', 4: 'boat/drone', 5: 'target', 11: 'boss'}; HIT = (TANK, TRUCK, GUN, BOAT, RADAR, BOSS); ARMED = (TANK, GUN, BOAT, BOSS)
STAGES = {2: 's1', 5: 's2', 8: 's3'}; UP, DOWN, LEFT, RIGHT, GUNB, ROCK = 1, 2, 4, 8, 16, 32
# delay: pictures before it acts on what it sees; see: chance a picture to notice something; tol: how far off (of 256) it still fires; steer: how far off before it turns back; dodge; rocket: chance to use one when it would help;
# heal: armour (of 24) at which it goes home to mend; drums: fuel (of 96) at which it looks for drums; press: does it stop to fight what it meets; hover: how well it judges the glide; wall: how well it reads the walls; wander: chance to go and look elsewhere
SKILL = dict(
 novice=dict(delay=13, see=.05, tol=26, steer=16, dodge=0., rocket=.04, heal=0, drums=0, press=.7, hover=.35, wall=.35, wander=.25, fumble=.05),
 casual=dict(delay=9, see=.09, tol=17, steer=11, dodge=.15, rocket=.25, heal=0, drums=30, press=.8, hover=.6, wall=.65, wander=.12, fumble=.02),
 regular=dict(delay=6, see=.16, tol=11, steer=8, dodge=.45, rocket=.6, heal=8, drums=45, press=.9, hover=.85, wall=.9, wander=.05, fumble=.006),
 expert=dict(delay=4, see=.3, tol=9, steer=6, dodge=.8, rocket=.9, heal=10, drums=50, press=1., hover=1., wall=1., wander=.02, fumble=.001),
 rusher=dict(delay=6, see=.16, tol=12, steer=8, dodge=.1, rocket=.5, heal=0, drums=20, press=.12, hover=.8, wall=.85, wander=0., fumble=.01),
 explorer=dict(delay=8, see=.12, tol=14, steer=10, dodge=.25, rocket=.35, heal=6, drums=45, press=.9, hover=.7, wall=.8, wander=.8, fumble=.015))

class Emu:
    def __init__(s, extra=()):
        s.p = subprocess.Popen(['../VZonPC/vzemu.exe', '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open('build/play/err_%d.txt' % os.getpid(), 'w'), text=True)
        s.do('sd release;sdsave off;sdstrict on;sym build/main.sym;sdspc 64;sdlat 6000 500;joyif split;crash' + ''.join(';' + e for e in extra) + ';vz release/REDBACK.VZ')
    def do(s, c):
        s.p.stdin.write(c + '\n'); s.p.stdin.flush(); o = []
        while 1:
            l = s.p.stdout.readline()
            if not l: raise EOFError('the emulator stopped')
            l = l.strip()
            if l == '.': return o
            o.append(l)
    def mem(s, a, n): return bytes.fromhex(s.do('peek $%X %d' % (a, n))[0].split(':')[1].replace(' ', ''))
    def start(s, k):
        s.do('until reel 1500;frames 140;poke reached %d;poke level %d;poke smode %d;tap SPACE 6;until menu 300;frames 60;tap SPACE 6' % (k, int(os.environ.get('LEVEL', 1)), int(os.environ.get('STEER', 0))))
        for _ in range(12):
            s.do('until new_game 60;frames 0')
            if s.regs_at('new_game'): break
            s.do('tap SPACE 6')
        s.do('until update 400'); s.tune(os.environ.get('TUNE', '')); s.do('snap go')
    def tune(s, t):
        """trying out other difficulties, in this emulator's memory only.  TUNE=wait50,fast150: how long they load (%), how fast their shots are (%)"""
        for q in filter(None, t.split(',')):
            n = int(''.join(c for c in q if c.isdigit())); k = q.rstrip('0123456789')
            if k == 'wait':
                m = s.mem(0x7C00, 768); [s.do('poke $%X %d' % (0x7C00 + 16 * i + 15, m[16 * i + 15] * n // 100)) for i in range(48) if m[16 * i + 15]]
            if k == 'fast':
                m = s.mem(SYM['FOET'], 128)
                for i in range(0, 128, 2): v = m[i] | m[i + 1] << 8; v = v - 65536 if v > 32767 else v; v = int(v * n / 100) & 0xFFFF; s.do('poke $%X %d;poke $%X %d' % (SYM['FOET'] + i, v & 255, SYM['FOET'] + i + 1, v >> 8))
    def regs_at(s, n): return s.mem(SYM['worldis'], 1)[0] < 255 and s.mem(SYM['demo'], 1)[0] == 0 and s.mem(SYM['msgt'], 1)[0] > 0
    def step(s, held):
        """one picture with this held -> what there is"""
        j = 31 & ~((1 if held & UP else 0) | (2 if held & DOWN else 0) | (4 if held & LEFT else 0) | (8 if held & RIGHT else 0) | (16 if held & GUNB else 0)); arm = 31 & ~(16 if held & ROCK else 0)
        o = s.do('joy 0 %X;joy 1 %X;until update 9;peek $%X %d;peek $7C00 768;peek $7A40 117;frame;peek lives;peek rockets' % (j, arm, V0, V1 - V0)); h = lambda l: bytes.fromhex(l.split(':')[1].replace(' ', ''))
        return State(h(o[0]), h(o[1]), h(o[2]), int(o[3].split()[1]), h(o[4])[0], h(o[5])[0])
class State:
    def __init__(s, v, e, sh, frame, lives, rockets=0):
        s.rockets = rockets
        g = lambda n: v[SYM[n] - V0]; w = lambda n: v[SYM[n] - V0] | v[SYM[n] - V0 + 1] << 8; sg = lambda q, b: q - (1 << b) if q >> b - 1 else q
        s.frame, s.lives = frame, lives; s.px, s.py, s.camx, s.camy = w('px'), w('py'), w('camx'), w('camy'); s.vx, s.vy = sg(w('vx'), 16) / 256, sg(w('vy'), 16) / 256
        for n in 'hd8 alt fuel armour todo gh dead_t over leave wayn hsx hsy msg msgt goalt turn'.split(): setattr(s, n, g(n))
        dx, dy = w('goalx') - s.px, w('goaly') - s.py; s.arrow = int(round(math.atan2(dx, -2 * dy) / (math.pi / 4))) % 8; s.goal = math.hypot(dx, 2 * dy)
        s.seen = []
        for i in range(48):
            q = e[i * 16:i * 16 + 16]; x, y = (q[2] | q[3] << 8) - s.camx, (q[4] | q[5] << 8) - s.camy
            if 0 < q[0] < 128 and 2 <= x < 126 and 2 <= y < 55: s.seen.append((i, q[0], x, y))
        s.hp = sum(e[i * 16 + 1] for i in range(48) if e[i * 16] in HIT); s.foes = []; s.mine = 0
        for i in range(9):
            q = sh[i * 13:i * 13 + 13]
            if q[0]:
                if q[1] & 1: s.foes.append((i, q[0], (q[3] | q[4] << 8) - s.camx, (q[6] | q[7] << 8) - s.camy, sg(q[8] | q[9] << 8, 16) / 256, sg(q[10] | q[11] << 8, 16) / 256))
                else: s.mine += 1
bear = lambda dx, dy: int(round(math.atan2(dx, -2 * dy) * 128 / math.pi)) % 256
off = lambda a, h: (a - h + 128) % 256 - 128

class Player:
    def __init__(s, name, flight, seed):
        s.k = SKILL[name]; s.r = random.Random('%s %d %d' % (name, flight, seed)); s.stage = flight in STAGES; s.top = np.load('build/%s.npz' % STAGES[flight])['top'] if s.stage else None
        s.past = []; s.know = {}; s.drums = {}; s.home = None; s.walk = None; s.t = 0; s.fum = 0; s.roof_ok = s.k['hover'] > .8; s.roof_try = 0; s.pass_ = {}; s.side = 1; s.aimx = None; s.fixing = False; s.lastdead = False; s.dodging = 0; s.lastman = None; s.shield = s.dry = False; s.wait = s.was = 0
    def act(s, now):
        """the same decisions for both ways of steering.  DIRECT: the turn it wants becomes a place on the stick (eight ways)"""
        c = s.act_(now)
        if not int(os.environ.get('STEER', 0)) or s.stage: return c
        t = c & 15; c &= ~15
        if not t: return c
        h = now.hd8 + (40 if t & RIGHT else -40 if t & LEFT else 0) + (128 if t & DOWN else 0); return c | (UP, UP | RIGHT, RIGHT, DOWN | RIGHT, DOWN, DOWN | LEFT, LEFT, UP | LEFT)[round(h % 256 / 32) % 8]
    def act_(s, now):
        k, r = s.k, s.r; s.t += 1; s.past.append(now); s.past = s.past[-20:]; o = s.past[max(0, len(s.past) - 1 - k['delay'])]
        if s.home is None: s.home = (now.px, now.py)
        if now.dead_t: s.fixing = False; s.walk = None; s.know.clear(); return GUNB if r.random() < .3 else 0
        ids = set()
        for i, t, x, y in o.seen:                           # noticed?
            ids.add(i)
            if i in s.know or r.random() < k['see']: s.know[i] = s.know.get(i, r.random() < k['press'])
            if t == DRUM or t == AMMO and o.rockets < 5: s.drums[i] = (x + o.camx, y + o.camy)
        for i in list(s.know):
            if i not in ids: del s.know[i]
        for i in list(s.drums):
            x, y = s.drums[i]
            if abs(x - now.px) < 8 and abs(y - now.py) < 4: del s.drums[i]
        if s.fum: s.fum -= 1; return s.fumk
        if r.random() < k['fumble'] / 4: s.fum = r.randrange(5, 16); s.fumk = r.choice((LEFT, RIGHT, UP | LEFT, UP | RIGHT, DOWN, 0))
        if s.stage: return s.fly_stage(o)
        if now.alt < 12 and not s.fixing and not now.over and not (now.todo == 0 and s.t > 30): return UP
        hx, hy = o.hsx, o.hsy; ent = [e for e in o.seen if e[0] in s.know]
        # ---- over: landed and done
        if o.over: return 0
        # ---- home: to mend, or because all is done
        mend = k['heal'] and o.armour <= k['heal'] and math.hypot(s.home[0] - o.px, 2 * (s.home[1] - o.py)) < 700
        if k['drums'] and o.fuel < 14 and not s.drums: mend = True
        if o.alt == 0 and o.fuel >= 90 and o.armour < 23 and s.fixing:      # nothing happens: no more spares
            s.wait = s.wait + 1 if o.armour == s.was else 0; s.was = o.armour
            if s.wait > 60: s.dry = True
        if s.dry: mend = k['drums'] and o.fuel < 14 and not s.drums
        if s.fixing and (o.armour >= 23 or s.dry) and o.fuel >= 90: s.fixing = False
        elif mend: s.fixing = True
        if s.fixing: return s.land(o, s.home[0], s.home[1], True)
        if o.todo == 0 and s.t > 30:
            if o.goalt == 0 and o.goal < 130 and hx - 64 < 128: return s.land(o, *s.goalpos(o), False)
            return s.toward(o, o.arrow * 32, 0)
        # ---- a shot on its way: get out of its line
        if s.dodging: s.dodging -= 1; return UP | s.dkey
        for _, _, x, y, vx, vy in o.foes:
            d = math.hypot(x - hx, 2 * (y - hy))
            if d < 34 and r.random() < k['dodge'] * .12: s.dodging = r.randrange(8, 16); s.dkey = LEFT if off(bear(vx, vy), o.hd8) > 0 else RIGHT; return UP | s.dkey
        # ---- somebody to lift
        men = [e for e in ent if e[1] == MAN]; near = [e for e in ent if e[1] in ARMED and s.know[e[0]]]
        if men and (not near or r.random() < .7 or s.lastman):
            i, _, x, y = min(men, key=lambda e: abs(e[2] - hx) + 2 * abs(e[3] - hy)); gy = hy - (o.gh if s.roof_ok else 0); s.lastman = i
            if not s.roof_ok and o.gh > 6:
                s.roof_try += 1
                if s.roof_try > 260 / k['hover']: s.roof_ok = True        # it sees at last that it is the shadow that counts
            return s.hover(o, x - hx, y - gy, 11, 8)
        s.lastman = None
        # ---- fuel
        if k['drums'] and s.drums and (o.fuel < k['drums'] or o.rockets < 4):
            i = min(s.drums, key=lambda i: abs(s.drums[i][0] - o.px) + 2 * abs(s.drums[i][1] - o.py)); x, y = s.drums[i]; return s.toward(o, bear(x - o.px, y - o.py), 0)
        # ---- a fight
        if o.msgt and o.msg == SHIELD: s.shield = True                # it can read
        foe = [e for e in ent if e[1] in HIT and s.know[e[0]] and not (e[1] == BOSS and o.todo > 1 and s.shield)]
        if foe:
            i, t, x, y = min(foe, key=lambda e: abs(e[2] - hx) + 2 * abs(e[3] - hy) - (30 if e[1] in (RADAR, BOSS) else 0)); dx, dy = x - hx, y - hy; d = math.hypot(dx, 2 * dy); a = off(bear(dx, dy), o.hd8); c = s.turn(o, a)
            if abs(a) < k['tol'] + (10 if t == BOSS else 0) and d < 105 or r.random() < .02:
                c |= GUNB
                if o.rockets and r.random() < k['rocket'] * (.5 if t in (RADAR, BOSS) else .1 if t == TANK else .02): c |= ROCK
            if d < 20: c |= UP                               # over it: on, and round again
            elif abs(a) < 45 and d > 52: c |= UP
            elif k['dodge'] > .4 and near: c |= UP if s.t % 60 < 30 else DOWN       # never stand still under fire
            return c
        # ---- where the arrow points, or a look round
        if s.walk and s.walk[1] > 0: s.walk[1] -= 1; return s.toward(o, s.walk[0], .02)
        if s.t % 120 == 0 and r.random() < k['wander']: s.walk = [r.randrange(256), r.randrange(60, 220)]
        return s.toward(o, o.arrow * 32, .03 if k['tol'] > 20 else .008)
    def goalpos(s, o): return s._g if hasattr(s, '_g') else s.home
    def turn(s, o, a):
        a -= o_turn(o) * 3 if s.k['hover'] > .5 else 0
        return 0 if abs(a) < s.k['steer'] else RIGHT if a > 0 else LEFT
    def toward(s, o, b, blind):
        a = off(b, o.hd8); c = s.turn(o, a)
        if abs(a) < 70: c |= UP
        if s.r.random() < blind: c |= GUNB
        return c
    def hover(s, o, dx, dy, tx, ty):
        """stop over a place: it has to let go early, for the machine glides on"""
        g = 15 * s.k['hover']; ex, ey = dx - o.vx * g, dy - o.vy * g; v = math.hypot(o.vx, 2 * o.vy)
        if abs(ex) < tx and abs(ey) < ty and (abs(dx) < tx * 2 or v > .5): return 0
        a = off(bear(ex, ey), o.hd8); d = math.hypot(ex, 2 * ey)
        if abs(a) > 100 and d < 40: return DOWN | s.turn(o, off(a + 128, 0))
        c = s.turn(o, a)
        if abs(a) < 30 and (d > 26 or s.t % 6 < 3): c |= UP
        return c
    def land(s, o, x, y, mend):
        dx, dy = x - o.px, y - o.py
        return s.hover(o, dx, dy, 11, 6) if math.hypot(dx, 2 * dy) < 110 else s.toward(o, bear(dx, dy), 0)
    def fly_stage(s, o):
        k, r = s.k, s.r; hx, hy = o.hsx, o.hsy; best = None
        if s.t % 4 == 1 or s.aimx is None:                  # which way is open, as far as the picture goes?
            y0 = max(0, o.camy); g = s.top[y0:y0 + 56, o.camx:o.camx + 128]; rows = max(4, int((hy - 2) * (.45 + .55 * k['wall']))); cost = []
            for x in range(8, 120, 4):
                cst = abs(x - hx) * .25
                for j in range(2, rows, 3):
                    yy = hy - j; xx = hx + (x - hx) * min(1, j / 16.)
                    if 0 <= yy < g.shape[0]:
                        q = g[yy, max(0, int(xx) - 7):int(xx) + 8]
                        if q.size and q.max() >= 18 and r.random() < k['wall']: cst += 60 * (1.3 - j / 60)
                cost.append((cst + r.random() * (1 - k['wall']) * 40, x))
            s.aimx = min(cost)[1]
        wx = s.aimx - hx; want = max(-38, min(38, wx * 1.6)); foe = [e for e in o.seen if e[0] in s.know and s.know[e[0]] and e[1] in HIT and e[3] < hy]; c = 0
        if foe and abs(wx) < 14:
            i, t, x, y = max(foe, key=lambda e: e[3]); a = off(bear(x - hx, y - hy), o.hd8)
            if abs(a) < 40 and r.random() < k['press']: want = off(bear(x - hx, y - hy), 0) * .8
            if abs(a) < k['tol'] + 4: c |= GUNB | (ROCK if r.random() < k['rocket'] * .05 else 0)
        elif r.random() < .05 + (.1 if k['tol'] > 20 else 0): c |= GUNB
        if abs(wx) > 26 and r.random() < k['wall']: c |= DOWN            # a long way round: slower
        return c | s.turn(o, off(int(want), o.hd8))
def o_turn(o): return o.turn - 256 if o.turn > 127 else o.turn

def play(e, name, flight, seed, limit=14):
    """one go at a flight: up to three machines -> what happened"""
    e.do('restore go;untilmem $6FFF 300 %d' % (seed % 7 + 1)); p = Player(name, flight, seed); s = e.step(0); f0 = s.frame; hurt = {}; where = []; src = {}; last = s; pics = 0; shots = 0; lowf = s.fuel; deaths = []; lost = 0; idle = 0; held = 0; hover = 0; missed = 0; prev = set(); mend = 0; healed = 0; ammo = 0; todo0 = None; hits = 0
    import game; M = game.M[flight]; p._g = M.get('home')
    res = 'time out'
    while s.frame - f0 < limit * 60 * 50:
        c = p.act(s); last = s; s = e.step(c); pics += 1
        if s.frame == last.frame: res = 'stuck'; break
        if s.leave or s.frame - last.frame >= 9: res = {1: 'done', 2: 'lost', 3: 'title'}.get(s.leave, 'left %d' % s.leave); break
        if pics == 30: todo0 = s.todo
        now = {q[0]: q[1] for q in s.foes}; old = {q[0]: q[1] for q in last.foes}
        for i, l in now.items():                            # whose shot is it?
            if l > old.get(i, 0):
                x, y = [(q[2], q[3]) for q in s.foes if q[0] == i][0]; near = [(abs(a - x) + abs(b - y), t) for _, t, a, b in s.seen if t in ARMED]; src[i] = KIND[min(near)[1]] if near else '?'; shots += 1
        if s.armour < last.armour and not s.dead_t or s.dead_t and not last.dead_t:
            gone = [i for i in old if i not in now and old[i] > 1 and abs([q for q in last.foes if q[0] == i][0][2] - s.hsx) < 20]; w = src.get(gone[0], '?') if gone else ('wall' if p.stage else '?')
            if s.dead_t and not last.dead_t:
                w2 = 'fuel' if last.fuel == 0 and last.armour > 2 else w; deaths.append([w2, round((s.frame - f0) / 50), s.px, s.py])
            else: hits += 1
            hurt[w] = hurt.get(w, 0) + 1
        if s.armour > last.armour and not last.dead_t and last.alt < 12: healed += 1
        lowf = min(lowf, s.fuel); hover += bool(p.lastman)
        if s.hp < last.hp: lost += last.hp - s.hp
        if pics % 50 == 0: where.append((s.px, s.py, s.todo))
    o = dict(skill=name, flight=flight, seed=seed, res=res, secs=round((s.frame - f0) / 50), pics=pics, lives=s.lives, todo=s.todo, todo0=todo0, armour=s.armour, fuel=s.fuel, rockets=s.rockets, level=int(os.environ.get('LEVEL', 1)), steer=int(os.environ.get('STEER', 0)), lowfuel=lowf, hits=hits, hurt=hurt, deaths=deaths, shots=shots, damage=lost, hover=round(hover / max(1, pics), 3), healed=healed, where=where[::3], roof=p.roof_ok)
    return o
if __name__ == '__main__':
    sys.path[:0] = ['tools', 'tests/play']; name, flight = sys.argv[1], int(sys.argv[2]); e = Emu(); e.start(flight)
    for sd in map(int, sys.argv[3:]):
        o = play(e, name, flight, sd); open('build/play/%s.jsonl' % os.environ.get('LOG', 'log'), 'a').write(json.dumps(o) + '\n'); print({k: v for k, v in o.items() if k != 'where'}, flush=True)
    e.p.stdin.close()
