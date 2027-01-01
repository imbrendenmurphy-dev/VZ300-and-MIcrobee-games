"""The hibernaut played by keys alone, with somebody who knows the way: pilot.exe finds the keys (the game's own movement, picture for picture, and a search), vzemu plays them, and every picture is compared.
Used by quest.py, places.py, fights.py"""
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['tools', 'tests']
import numpy as np
from world import *
import prove as Pv
if not os.path.exists('build/pilot.exe') or os.path.getmtime('build/pilot.exe') < os.path.getmtime('tests/Pilot.cs'): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-out:build\\pilot.exe', 'tests\\Pilot.cs'])
SYM = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; OVF = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_fight.sym') if len(l.split()) == 2}
KEYS = ['Q', 'A', 'M', 'COMMA', 'S', 'SPACE', 'W', 'T']
if os.environ.get('JOY'): KEYS = ['J1UP', 'J1DOWN', 'J1LEFT', 'J1RIGHT', 'J1FIRE', 'J1ARM', 'W', 'T']
U, D, L, R_, F, J = 1, 2, 4, 8, 16, 32
WORDS = {'hx', 'hy', 'hvy', 'ringx', 'ringy', 'restx', 'resty', 'mins', 'camx', 'camy', 'selx', 'sely'}
class Lost(Exception): pass
import atexit; CELLF = []; ALL = []; atexit.register(lambda: [p.kill() for p in ALL])
def late(): print('OUT OF TIME', flush=True); [p.kill() for p in ALL]; os._exit(3)
import threading; T_ = threading.Timer(float(os.environ.get('LIMIT', 100)), late); T_.daemon = True
class Pipe:
    def __init__(s, *cmd): s.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1 << 16); ALL.append(s.p)
class Pilot(Pipe):
    def __init__(s): super().__init__(os.path.abspath('build/pilot.exe')); s.map = None
    def __call__(s, l): s.p.stdin.write(l + '\n'); s.p.stdin.flush(); return s.p.stdout.readline().strip()
class VZ(Pipe):
    def __init__(s, extra=(), tag='ride', sd='release'):
        T_.is_alive() or T_.start(); super().__init__('../VZonPC/vzemu.exe', '-i'); s.keys = 0; s.n = 0; s.tag = tag; s.shots = []; s.pilot = Pilot(); s.off = 0; s.pics = 0; s.hits = 0; s.refill = 0; s.alone = True; s.log = []
        for l in ['sdsave ' + ('off' if sd == 'release' else 'on'), 'sdstrict on', 'sdspi 13', *(extra or ['sdspc 64', 'sdlat 6000 500', 'joyif split']), 'sd ' + sd, 'sym build/main.sym', 'crash $7800', 'vz %s/HIBERNAU.VZ' % sd, 'until OM_TITLE 3000', 'poke nofilm 1', 'frames 60']: s(l)
    def many(s, ls):
        s.p.stdin.write(''.join(l + '\n' for l in ls)); s.p.stdin.flush(); out = []
        for l in ls:
            o = []
            while True:
                q = s.p.stdout.readline()
                if not q: raise SystemExit('vzemu ended: ' + ''.join(o) + ' after ' + l)
                if q.strip() == '.': break
                o.append(q)
            out.append(''.join(o))
        return out
    def __call__(s, l): return s.many([l])[0]
    def peek(s, n, k=1): return [int(v, 16) for v in s('peek %s %d' % (n, k)).split(':')[1].split()]
    def say(s, t): f = int(s('until 0 0').split('frame')[-1]) if 0 else s.pics; t = '%6.1f s  %s' % (s.pics / 25, t); s.log.append(t); print(t, flush=True)
    def shot(s, name): f = 'build/t/%s_%s.png' % (s.tag, name); s('screen %s 2' % f); s.shots.append(f)
    def press(s, h): return [('down ' if h >> i & 1 else 'up ') + k for i, k in enumerate(KEYS) if (h ^ s.keys) >> i & 1]
    def hold(s, h): c = s.press(h); s.keys = h; c and s.many(c)
    def tap(s, h, n=6): s.hold(h); s('frames %d' % n); s.hold(0)
    def poke(s, **k): s.many([c for n, v in k.items() for c in (['poke %s %d' % (n, v & 255)] + (['poke %s+1 %d' % (n, v >> 8 & 255)] if n in WORDS else []))])
    def pic(s, h):
        """one picture with the keys h -> the state after it, or None if there is none within a third of a second"""
        c = s.press(h); s.keys = h; o = s.many(c + ['frames 0', 'until play.ctl 16', 'peek vars %d' % (SYM['varsend'] - SYM['vars']), 'peek held 1', 'peek under 1', 'peek blink 1', 'peek ringx 8', 'peek region 1'])
        if 'NOT' in o[-7]: return None
        s.pics += 1; b = [[int(v, 16) for v in q.split(':')[1].split()] for q in o[-6:]]; v = b[0]; o_ = SYM['vars']; d = {n: v[a - o_] | (v[a - o_ + 1] << 8 if n in WORDS else 0) for n, a in SYM.items() if o_ <= a < SYM['varsend'] and '.' not in n}
        d.update(region=b[5][0], held=b[1][0], under=b[2][0], blink=b[3][0], ringx=b[4][0] | b[4][1] << 8, ringy=b[4][2] | b[4][3] << 8, zx=b[4][4] | b[4][5] << 8, zy=b[4][6] | b[4][7] << 8, got_=v[SYM['got'] - o_:SYM['got'] - o_ + 10], items_=v[SYM['items_got'] - o_:SYM['items_got'] - o_ + 8], opened_=v[SYM['opened'] - o_:SYM['opened'] - o_ + 8]); s.st = d; return d
    def talk(s): s.hold(0); s('frames 24'); s.tap(F); s('frames 4')
    def on(s, h=0, words=True, secs=30):
        """a picture, whatever comes between: words are read, a guardian is dealt with"""
        for i in range(secs * 3):
            q = s.pic(h)
            if q: return q
            if s.peek('ovl')[0] == 1: s.guardian(); continue
            if words: s.talk() if i % 2 else s.hold(0)
        s.shot('stuck'); raise Lost('nothing goes on: ' + s('regs'))
    def guardian(s):                                                                      # (fights.py is where they are fought)
        s('frames 40'); s.poke(goto=0); s.many(['sym build/ov_fight.sym', 'until clip 2000', 'poke phase2 1']); s.shot('g%d' % s.peek('who')[0]); s('poke next 3'); s('sym build/main.sym'); s.say('met guardian %d' % s.peek(str(OVF['who']))[0])
        for i in range(60):
            if s.peek('ovl')[0] != 1: return
            s.talk()
        s.shot('stuck'); raise Lost('the fight does not end')
    def world(s, d, goal=()):
        """tells the pilot where we are"""
        r, w = d['region'], d['warms'] >> d['region'] & 1; q = REG[r]; op = tuple(i for i in range(len(q.walls)) if d['opened_'][r] >> i & 1); b = d['beaten']; key = (r, w, op, b, tuple(d['got_']), tuple(goal))
        if key != s.pilot.map:
            c = q.cells(w, op); f = 'build/t/%s_%d.cells' % (s.tag, os.getpid()); f in CELLF or (CELLF.append(f), atexit.register(lambda: os.path.exists(f) and os.remove(f))); c.tofile(f); s.pilot('map %d %d %s' % (CW, CH, f)); s.pilot('rings ' + ' '.join('%d %d' % (x * 4 + 2, y * 4 + 2) for y, x in zip(*np.nonzero(c == RING)))); s.pilot('got ' + ' '.join(map(str, d['got_'])))
            av = [(x0 * 4 - 4, x1 * 4 + 4, y0 * 4, y1 * 4 + 1) for x0, y0, x1, y1, *_ in q.doors]
            if q.boss and not b >> q.boss[0] & 1 and (w or q.boss[0] == 5): _, x0, y0, x1, y1 = q.boss; av.append((x0 * 4, x1 * 4, y0 * 4, y1 * 4 + 1))
            for k, x0, y0, x1, y1 in q.zones:
                if not d['got_'][{DARK: LAMP, DEEP: COAT}[k]]: av.append((x0 * 4, x1 * 4, y0 * 4, y1 * 4 + 1))
            s.pilot('avoid ' + ' '.join(str(v) for a in av if a not in goal for v in a)); s.pilot.map = key
    def tell(s, d): vy = d['hvy'] - 65536 if d['hvy'] > 32767 else d['hvy']; s.pilot('state ' + ' '.join(str(v) for v in (d['hx'], d['hy'], d['hyf'], (d['hvx'] ^ 128) - 128, vy, d['hmode'], d['hface'], d['hside'], d['hcurl'], d['hwet'], d['hknock'], d['hdrop'], d['hcoy'], d['jbuf'], d['hwind'], d['hrun'], d['hdash'], d['hmant'], d['under'], d['blink'], d['held'], d['ringx'], d['ringy'], d['zt'], d['zx'], d['zy'], d['sel'], d['selx'], d['sely'])))
    def to(s, x0, x1, y0, y1, how=1, tag='', goal=(), until=None, tries=40, most=1200000):
        """to a place in dots; follows a plan, and makes another when something has got in the way"""
        d = s.on()
        for _ in range(tries):
            if until and until(d): return d
            here = d['region']; s.world(d, goal)
            if s.alone: s.many(['poke ents+%d 0' % (i * 10) for i in range(24)])
            elif d['hlife'] < 3: s.poke(hlife=d['lifemax']); s.refill += 1
            s.tell(d); a = s.pilot('plan %d %d %d %d %d %d' % (x0, x1, y0, y1, how, most)).split()
            if a[0] != 'ok':
                if d['hmode'] == 1 or d['hinv']: d = s.on(); continue                      # (thrown about: wait until we land)
                s.shot('noway'); raise Lost('no way from (%d, %d) mode %d in %s to %s %s: %s' % (d['hx'] / 4, d['hy'] / 4, d['hmode'], NAMES[here], (x0 // 4, y1 // 4), tag, ' '.join(a)))
            if len(a) < 3: return d
            keys = bytes.fromhex(a[2]); want = [w.split() for w in s.pilot('sim ' + a[2]).split(';')]
            for k, w in zip(keys, want):
                q = s.pic(k)
                if q is None or until and until(q) or q['region'] != here: break
                h0 = d['hlife']; d = q; s.hits += q['hlife'] < h0
                if [d['hx'], d['hy'], d['hmode']] != [int(w[0]), int(w[1]), int(w[5])]:
                    s.off += 1
                    if s.alone and s.off <= 12: print('   (%s: %s, not %s, keys %02X)' % (NAMES[here], [d[n] for n in ('hx', 'hy', 'hyf', 'hvx', 'hvy', 'hmode', 'hface', 'hcurl', 'hwet', 'held')], w, k))
                    break
            else: return d
            d = s.on(k if q is not None and s.off < 0 else 0)
            if d['region'] != here: return d
        s.shot('stuck'); raise Lost('never got to %s %s' % ((x0 / 4, y1 / 4), tag))
    def stop(s, d=None):
        for _ in range(30):
            d = s.on()
            if d['hvx'] == 0 and d['hmode'] == 0: return d
        return d
    def begin(s, pos, warm=0, pw=0, op=(), beat=(), taken=(), life=6):
        """past the title, then anywhere in the quest"""
        s.tap(F); s('frames 40'); s.tap(F); s('frames 60'); d = s.on(); r, x, y = pos; P = dict(region=r, restr=r, warms=warm, beaten=sum(1 << REG[b].boss[0] for b in beat), lifemax=life, hlife=life, goto=2, restx=x * 4, resty=y * 4)
        s.many(['poke got+%d %d' % (i, pw >> i & 1) for i in range(10)] + ['poke opened+%d %d' % (q, sum(1 << i for a, i in op if a == q)) for q in range(8)] + ['poke items_got+%d %d' % (q, sum(1 << i for a, i in taken if a == q)) for q in range(8)]); s.poke(**P); s.hold(0); return s.on()
    # ---- what there is to do
    def item(s, r, i):
        k, x, y = REG[r].items[i]; s.to(x * 4 - 8, x * 4 + 9, y * 4 - 8, y * 4 + 1, 16, 'item %d' % k, until=lambda d: d['items_'][r] >> i & 1)
        for _ in range(12):
            d = s.on()
            if d['items_'][r] >> i & 1: return d
        raise Lost('it cannot be taken')
    def door(s, r, i):
        x0, y0, x1, y1, t, x, y = REG[r].doors[i]; a = (x0 * 4 - 4, x1 * 4 + 4, y0 * 4, y1 * 4 + 1); d = s.to(*a, 16, 'the door to ' + NAMES[t], goal=[a], until=lambda d: d['region'] == t); d = s.on() if d['region'] != t else d
        assert d['region'] == t, d; return d
    def guard(s, r): q = REG[r].boss; a = (q[1] * 4, q[3] * 4, q[2] * 4, q[4] * 4 + 1); s.to(*a, 16, 'the guardian', goal=[a], until=lambda d: d['beaten'] >> q[0] & 1); d = s.on(); assert d['beaten'] >> q[0] & 1; return d
    def wall(s, r, i):
        k, x0, y0, x1, y1, *sw = REG[r].walls[i]; open_ = lambda d: d['opened_'][r] >> i & 1; d = s.on()
        if k == GATE:
            x, y = sw; d = s.to(x * 4 - 20, x * 4 + 21, y * 4, y * 4 + 17, 13, 'the switch'); d = s.stop()
            for _ in range(120):
                d = s.on(F)
                if open_(d): break
        else:
            for side in ((-1, 1) if d['hx'] < x0 * 4 else (1, -1)):
                X = x0 * 4 - 8 if side < 0 else x1 * 4 + 8
                try:
                    if k == CRACK: d = s.to(X - 8, X + 9, y1 * 4 - 8, y1 * 4 + 1, 9, 'the cracked wall'); break
                    d = s.to(X + side * 72 - 6, X + side * 72 + 7, y1 * 4 - 8, y1 * 4 + 9, 13, 'a run at the plated wall'); break
                except Lost as e: err = e
            else: raise err
            if k == CRACK:
                if not d['hcurl']: s.on(D); s.on(); s.on()
                s.on(F); s.on(F)
                for _ in range(60):
                    d = s.on(L if side < 0 and _ < 20 else R_ if _ < 20 else 0)
                    if open_(d): break
            else:
                d = s.to(X - 8 if side < 0 else X - 20, X + 21 if side < 0 else X + 9, y1 * 4 - 8, y1 * 4 + 1, 1, 'the plated wall', until=open_) if 0 else d
                for _ in range(80):
                    d = s.on(R_ if side < 0 else L)
                    if open_(d): break
        if not open_(d): s.shot('stuck'); raise Lost('the wall %d in %s stands' % (i, NAMES[r]))
        return s.on()
    def hearth(s, r):
        x, y = REG[r].hearth; w = s.on()['warms'] >> r & 1; d = s.to(x * 4 - 40, x * 4 - 23, y * 4 - 8, y * 4 + 9, 13, 'the hearth')
        while d['hface']: d = s.on(R_)
        t = 0
        while d['warms'] >> r & 1 == w and t < 400:
            q = s.pic(F if t % 12 < 8 else 0); d = q or d; t += 1
            if q is None: d = s.on()
        assert d['warms'] >> r & 1 != w, 'the hearth'; return d
    def end(s): return ''.join(s(c) for c in ('tstats', 'peek errors', 'peek misses', 'sdhits', 'snow', 'stack $7EE2 $7FF0'))
