"""Plays all of 0.1 with the keys: Callow, the reef, Gull Rock, the cave, the night, the lamp, bed; then switches off and goes on from the card.  Speed, card errors, snow.
py tests/voyage.py [KIND ...]   (all of KINDS side by side if none is named)   FILM=1: pictures to build/t/y_*.png on the way;  LOG=1: what it does"""
import subprocess, sys, os, re, shutil, math
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools'); sys.path.insert(0, 'tests')
CARD = ['sdspc 64', 'sdlat 6000 500']
KINDS = dict(good=CARD, plain=CARD, joy=CARD + ['joyif split'], ideal=['sdspc 64'], slow=['sdspc 64', 'sdlat 20000 2000'], pieces=['sdspc 8', 'sdfrag 128', 'sdlat 6000 500'], vz200=['machine vz200'] + CARD, fat16=['sdfat 16', 'sdspc 64', 'sdlat 6000 500'], sc=['sdtype sc'] + CARD,
             off=['joyif off'] + CARD, bus=['joyif bus'] + CARD, noise=['joyif noise'] + CARD, zeros=['joyif zeros'] + CARD, field=['fieldt 71364'] + CARD, rand=CARD)
import land as L, story as ST, areas as AR
from collections import deque
sym = lambda n: {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % n) if len(l.split()) == 2}
SY = dict(sea=sym('sea'), land=sym('land'), extra=sym('extra')); BIN = {n: open('build/%s.bin' % n, 'rb').read() for n in SY}; S = 0x7A00
AT = next(i for i in range(0x600, 0x1000) if len({BIN[n][i:i + 6] for n in BIN}) == 3); CELL = {}; FILM = os.environ.get('FILM'); LOG = os.environ.get('LOG')
CRAB = 16
class Lost(Exception): pass
class Run:
    nopoke = False
    heavy = burn = False
    def __init__(s, kind):
        s.kind = kind; s.start(); s.log = []; s.down = set(); s.t = 0; s.ev = []; s.shot = 0; s.joy = kind == 'joy'
        s.sd = 'build/t/sd_%s_%d_%d' % (kind, os.getpid(), id(s)); shutil.rmtree(s.sd, True); shutil.copytree('release', s.sd, ignore=shutil.ignore_patterns('*.zip')); s.on()
    def start(s): s.p = subprocess.Popen(['../VZonPC/vzemu.exe', '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    def on(s): s.do('sdsave on', 'sdstrict on', 'sdspi 13', *KINDS[s.kind], 'sd ' + s.sd, 'crash $7800', 'vz %s/HALCYON.VZ' % s.sd)
    def do(s, *c):
        o = []
        for q in c:
            s.p.stdin.write(q + '\n'); s.p.stdin.flush()
            while True:
                l = s.p.stdout.readline()
                if not l: raise Lost('the emulator ended: ' + ''.join(s.log[-12:]))
                l = l.rstrip(); s.log.append(l + '\n')
                if l.endswith('.') and l.strip('. ') == '': break
                o.append(l)
        return o
    def peek(s, a, n=1): return [int(v, 16) for v in re.search(r':((?: ?[0-9A-Fa-f]{2})+)', s.do('peek $%04X %d' % (a, n))[-1]).group(1).split()]
    def g(s, n, k=1, w='land'): return s.peek(SY[w][n], k)
    def run(s, n):
        s.do('frames %d' % n); s.t += n
        if s.t > 50 * float(os.environ.get('MOST', 1500)): raise Lost('too long')
    def key(s, k): return dict(UP='J1UP', DOWN='J1DOWN', LEFT='J1LEFT', RIGHT='J1RIGHT', FIRE='J1FIRE', CONCH='J1ARM')[k] if s.joy else dict(UP='Q', DOWN='A', LEFT='M', RIGHT='COMMA', FIRE='SPACE', CONCH='RETURN')[k]
    def hold(s, ks):
        ks = set(ks)
        for k in s.down - ks: s.do('up ' + s.key(k))
        for k in ks - s.down: s.do('down ' + s.key(k))
        s.down = ks
    def tap(s, k, n=6): s.hold(()); s.run(4); s.hold([k]); s.run(n); s.hold(()); s.run(4)
    def where(s):
        m = s.peek(0x4000 + AT, 6); return next((n for n in BIN if list(BIN[n][AT:AT + 6]) == m), None)
    def mark(s, t):
        s.ev.append('%5.1f s  %s' % (s.t / 50, t)); LOG and print(s.kind, s.ev[-1], flush=True)
        if FILM: s.do('screen build/t/y_%02d.png 2' % s.shot); s.shot += 1
    def talk(s, want=True):
        """hear it out"""
        for i in range(60):
            if s.g('tkon')[0]: break
            s.run(4)
        else:
            if want: raise Lost('nobody speaks')
            return
        n = j = 0
        while s.g('tkon')[0]:
            if s.g('tkfull')[0]:
                if FILM and n == 0: s.mark('(they speak)')
                n += 1; s.tap('FIRE')
            else: j += 1; s.run(7 + j % 4)            # (never in step with the redraw, during which tkfull is 0)
    def area(s):
        a, t, n = s.peek(S + 8, 3); a = AR.AREAS[a]; k = a.keys[(2 if n and a.nights else 0) + t]
        if (a.key, t) not in CELL: CELL[a.key, t] = a.painting(t).cells()
        s.cell = CELL[a.key, t]; return k
    def go(s, goal, near=0, fight=True):
        """walk there; goal = (x, y) or a zone's name"""
        n = s.area(); c = s.cell; ok = lambda x, y: all((lambda v: v == 0 or v >= 16 or v == 3 and s.heavy)(c[(y - 1) >> 2, q >> 2]) for q in (x - 4, x + 3)); at = (lambda x, y: c[(y - 1) >> 2, x >> 2] == L.Z[goal]) if isinstance(goal, str) else (lambda x, y: abs(x - goal[0]) <= (max(near, 1) if near >= 0 else 0) and abs(y - goal[1]) <= (max(near * .7, 1) if near >= 0 else 0))
        dist = {}; q = deque((x, y) for x in range(6, 250, 2) for y in range(4, 220) if at(x, y) and ok(x, y)); e = s.g('ent', 108); ch = [e[i:i + 9] for i in range(0, 108, 9) if 0 < e[i] < CRAB and not (e[i] == 14 and s.burn)]
        for p in q: dist[p] = 0
        free = lambda x, y: ok(x, y) and not any(abs(x - o[1]) < 11 and abs(y - o[2]) < 6 for o in ch)
        q = deque(p for p in q if free(*p)); assert q, (n, goal)
        while q:
            x, y = q.popleft()
            for p in ((x - 2, y), (x + 2, y), (x, y - 1), (x, y + 1)):
                if p not in dist and 0 < p[0] < 255 and 0 < p[1] < 223 and free(*p): dist[p] = dist[x, y] + 1; q.append(p)
        w = s.where(); last = None; stuck = 0
        for i in range(900):
            if s.where() != w or s.area() != n:
                s.hold(()); sun = lambda q: q.replace('_night', '_day')
                if s.where() == w and s.area() != n and sun(s.area()) == sun(n): s.run(60); return s.go(goal, near, fight)      # (night fell, or day broke: on we go)
                return
            if s.g('tkon')[0]: s.talk()
            if s.g('fly')[0]:
                s.hold(())
                while s.g('fly')[0]: s.run(4)
                return
            x, y = s.g('hx', 2)
            if dist.get((x, y), 1) == 0: s.hold(()); return
            e = s.g('ent', 108); foe = [e[k:k + 9] for k in range(0, 108, 9) if e[k] in ((CRAB, CRAB + 1, 14) if s.burn else (CRAB, CRAB + 1)) and abs(e[k + 1] - x) < 22 and abs(e[k + 2] - y) < 14]
            if fight and foe and s.peek(S + 11)[0] & 2:
                o = foe[0]; dx, dy = o[1] - x, o[2] - y; s.hold(['RIGHT' if dx > 0 else 'LEFT'] if abs(dx) > abs(dy) else ['DOWN' if dy > 0 else 'UP']); s.run(4); s.hold(['FIRE']); s.run(4); s.hold(()); s.run(10); continue
            def val(dx, dy): return min((dist.get((x + dx * k, y + dy * k), 9999) + 0 for k in (1, 2, 3)), default=9999)
            d = {k: dist.get((x + a * 6, y + b * 4), 9999) if all(free(x + a * j, y + b * max(1, j * 2 // 3)) if b else free(x + a * j, y) for j in (2, 4, 6)) else 9999 for k, a, b in (('LEFT', -1, 0), ('RIGHT', 1, 0), ('UP', 0, -1), ('DOWN', 0, 1))}
            k = min(d, key=d.get)
            if d[k] >= dist.get((x, y), 9998) or stuck > 2:
                d = {k: dist.get((x + a, y + b), 9999) for k, a, b in (('LEFT', -2, 0), ('RIGHT', 2, 0), ('UP', 0, -1), ('DOWN', 0, 1))}; k = min(d, key=d.get); s.hold([k]); s.run(2); s.hold(()); s.run(2)
            else:
                if d[k] == 9999: k = ('DOWN', 'RIGHT', 'UP', 'LEFT')[i // 4 % 4]              # (too close to somebody: any way out)
                s.hold([k]); s.run(4)
            stuck = stuck + 1 if (x, y) == last else 0; last = (x, y)
            if stuck > 30: raise Lost('stuck at %s in %s on the way to %s' % ((x, y), n, goal))
        raise Lost('never got to %s in %s' % (goal, n))
    def conch(s):
        s.run(6); a = s.area(); s.tap('CONCH', 8)
        for i in range(100):
            if s.area() != a: break
            s.run(5)
        else: raise Lost('the conch does nothing')
        s.run(70); s.talk(False) if s.g('tkon')[0] else None; s.mark('the conch: ' + s.area())
    def waitfor(s, w, most=60):
        for i in range(most * 10):
            if s.where() == w and s.peek(0x7FEE)[0] >= 0 and s.ready(w): return
            s.run(5)
        raise Lost('waiting for ' + w)
    def ready(s, w):
        a = s.g('clock', 1, w); s.run(8); return s.where() == w and s.g('clock', 1, w) != a
    def sail(s, whale, to=None):
        s10 = lambda b: (lambda v: v - 65536 if v > 32767 else v)(b[0] | b[1] << 8); None if to is None or s.nopoke else s.do('poke $%X %d' % (S + 42, to)); s.waitfor('sea'); s.mark('at sea'); t0 = s.t; g = lambda n, k=1: s.g(n, k, 'sea'); seen = 0; mood = 0; hush = []
        s.do('tmark $%04X' % SY['sea']['nfields'], 'tbusy $%04X $%04X' % (SY['sea']['frame'], SY['sea']['present'])); a0 = s.peek(S + 5, 6); early = {150, 700, 1100}
        while s.where() == 'sea' and s.t - t0 < 15000:
            m = g('lift', 3); w = s10(g('tang', 2)); b = g('GUST', 9); go = w; md = g('mood')[0]; hush.append(g('hush')[0])
            if s.t - t0 > min(early | {9999}): early.discard(min(early)); s.mark('sailing, hush %d mood %d' % (hush[-1], md))
            if md != mood: s.mark('the sea is in mood %d' % md); mood = md
            if b[8] and abs(s10(b[4:6])) < 90 and abs(s10(b[4:6]) - w) < 90 and b[7] == 0: go = s10(b[4:6]) * 256 / max(20, b[6]) * .5 if b[6] < 60 else s10(b[4:6])
            sl = s.peek(SY['sea']['ISLE'], 90); want = to if s.nopoke else s.peek(S + 42)[0]                   # round what lies in the way
            for q in range(0, 90, 15):
                an, di = s10(sl[q + 4:q + 6]), sl[q + 6] | sl[q + 7] << 8
                if sl[q + 14] not in (255, want, 23) and to is not None and di < 1100:
                    cl = 163 * math.asin(min(1, 380 / max(di, 1)))
                    if abs(an - go) < cl and abs(an) < 256: go = an + (cl if go >= an else -cl)
            go -= s10(g('tv', 2)) / 256 * 22; ks = {'FIRE'} if not (m[0] >= 3 and m[2] == 0) else set()
            if go > 7: ks.add('RIGHT')
            if go < -7: ks.add('LEFT')
            if s.g('fslast', 1, 'sea')[0] not in (0, 255): pass
            s.hold(ks); s.run(6)
            if s.peek(0x8000, 2) == [0xC3, 0x06] and not seen: seen = s.t; s.hold(()); s.mark('a film'); 
            if seen and s.t > seen + 200 and s.peek(0x8000)[0] == 0xE1: s.mark('(after the film)'); seen = 0
        s.hold(()); s.ev += ['        ' + l.strip()[:150] for l in s.do('tstats', 'tbusystats') if 'per frame' in l]; s.ev.append('        silent %.0f%% of the way' % (100 * hush.count(2) / max(1, len(hush))))
    def totitle(s):
        """switched on: a film.  A key: the title, which is one too"""
        for i in range(600):
            if s.where() == 'land' and s.g('rest')[0] == 9 and s.peek(0x8000)[0] == 0xF3 or i > 100 and s.where() == 'land': break
            s.run(5)
        else: raise Lost('nothing is shown')
        for i in range(40):
            s.run(60); s.tap('FIRE', 20); s.run(60)
            if s.peek(S + 2)[0] in (1, 2): return
        raise Lost('no title')
    def play(s):
        for i in range(400):
            if s.where() == 'land' and s.g('rest')[0] == 9: break
            s.run(5)
        else: raise Lost('no title')
        s.totitle(); s.do('snowreset'); s.mark('title'); s.tap('FIRE', 20); s.run(50); s.mark('film')
        if s.kind in ('good', 'vz200', 'pieces', 'slow'):
            for q in range(4): s.run(100); s.mark('film')
        else: s.run(40); s.tap('FIRE', 20)
        s.waitfor('land', 150); s.do('tmark $%04X' % SY['land']['nfields']); s.talk(); s.mark('Callow'); s.go((100, 112), 4); s.tap('FIRE'); s.talk(); s.talk(); assert s.peek(S + 11)[0] & 1, 'no conch'; s.mark('has the conch')
        s.go('BOAT'); s.mark('at the boat'); s.go((100, 112), 4); s.conch(); s.go('BOAT'); s.tap('FIRE'); s.talk(); s.go((64, 194), 12); s.mark('on the reef'); s.go((64, 207), 7); x = s.go; s.face(64, 200); s.tap('FIRE'); s.talk(); assert s.peek(S + 11)[0] & 2, 'no sword'; s.mark('has the sword')
        s.tap('FIRE', 4); s.mark('swings it'); s.go((110, 150), 4); s.conch(); s.go('BOAT'); s.ev += ['        ' + l.strip()[:150] for l in s.do('tstats') if 'per frame' in l]; s.tap('FIRE'); s.sail(0)
        s.waitfor('land', 40); s.mark('Gull Rock'); s.go((160, 150), 4); s.conch(); s.go('CAVEIN'); s.waitfor('land', 9); s.run(20); s.mark('the cave'); assert s.area() == 'cave_low', s.area()
        s.go((128, 112), 5); s.conch(); s.go((128, 56), 3); s.face(128, 46); s.tap('FIRE'); s.talk(); assert s.peek(S + 11)[0] & 4, 'no glass'; s.mark('has the glass'); s.go((128, 112), 5); s.conch(); s.go('CAVEOUT'); s.waitfor('land', 9); s.run(20); s.mark('it is night')
        s.go((150, 150), 4); s.conch(); s.go('BOAT'); s.tap('FIRE'); s.sail(1); s.waitfor('land', 40); s.mark('Callow by night'); s.go((100, 112), 4); s.tap('FIRE'); s.talk(); s.go('LAMP'); s.tap('FIRE'); s.run(50); s.mark('film')
        for q in range(5): s.run(100); s.mark('film')
        s.waitfor('land', 150); s.talk(); s.run(40); s.mark('the lamp is lit'); s.go((180, 60), 8); s.mark('the beam'); s.go('HOUSE'); s.mark('at the door'); s.tap('FIRE'); s.talk(); s.waitfor('land', 9); s.run(20); assert s.area() == 'callow_day_high', s.area(); s.mark('morning')
        s.ev.append('        hearts %d pearls %d, card errors %d; %s; %s' % (*s.peek(S + 12, 2), s.g('errors')[0], ' '.join(s.do('snow'))[-70:], ' '.join(s.do('sdhits'))[-90:])); w = s.do('sdwrites'); s.ev.append('        written: ' + ' '.join(w[-2:])[:160])
        a = s.peek(S + 8, 6); s.p.stdin.write('quit\n'); s.p.stdin.close(); s.p.wait(); s.start(); s.on(); s.down = set()
        s.totitle()
        s.run(60); s.mark('the title again'); s.tap('FIRE', 20); s.waitfor('land', 20); s.mark('gone on'); assert s.peek(S + 8, 6) == a, (s.peek(S + 8, 6), a)
    def face(s, x, y):
        a, b = s.g('hx', 2); dx, dy = x - a, y - b; s.hold([('RIGHT' if dx > 0 else 'LEFT') if abs(dx) > abs(dy) else ('DOWN' if dy > 0 else 'UP')]); s.run(3); s.hold(()); s.run(4)
def run(kind):
    r = Run(kind); bad = ''
    try: r.play()
    except (Lost, AssertionError, OSError) as e:
        bad = '*** %s %s' % (type(e).__name__, e)
        try: bad += ' ' + ' '.join(r.do('regs', 'screen build/t/lost_%s.png 2' % kind)); 
        except Exception: pass
    try: r.p.kill(); r.p.wait(); shutil.rmtree(r.sd, True)
    except Exception: pass
    return kind, r.ev, bad
def main():
    ok = True
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex:
        for k, ev, bad in ex.map(run, sys.argv[1:] or KINDS): print('== ' + k, *(ev if k == 'good' or bad else [e for e in ev if e.startswith('   ' * 2)] + ev[-1:]), *([bad] if bad else ['all of it done']), sep='\n   '); ok &= not bad
    return not ok
if __name__ == '__main__': sys.exit(main())
