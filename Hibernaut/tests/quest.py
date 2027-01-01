"""Plays the quest from the first cradle to an ending with the keys alone, one hearth after another.   py tests/quest.py [vzemu lines ...]
WAY=short (the shortest) or full (every power); PART=n only from the nth hearth to the next; ENEMIES=1 with everybody at home (else the places are empty). No PART: all of them at once, each in its own machine"""
import sys, os, subprocess, pickle; sys.path.insert(0, 'tests'); from ride import *
WAY = os.environ.get('WAY', 'short')
def ways():
    f = 'build/t/ways.pickle'; src = ['tools/world.py', 'tools/prove.py']
    if os.path.exists(f) and all(os.path.getmtime(f) > os.path.getmtime(q) for q in src): return pickle.load(open(f, 'rb'))
    out = {}; lev = [(START, 0, 0, frozenset(), frozenset(), frozenset(), ())]; seen = set()
    while lev:
        nxt = []
        for a in lev:
            pos, warm, pw, op, beat, taken, path = a
            if (pos, warm, pw) in seen: continue
            seen.add((pos, warm, pw)); q = Pv.explore(pos, warm, pw, op, beat, taken)
            if q[5]:
                out.setdefault('short', path)
                if q[0] == 1023: out.setdefault('full', path)
                continue
            for h in q[4]:
                if h != HEART and (not warm >> h & 1 or q[0] >> DAMPER & 1): nxt.append(((h, REG[h].hearth[0] - 9, REG[h].hearth[1]), warm ^ 1 << h, *q[:4], path + (h,)))
        lev = nxt
    os.makedirs('build/t', exist_ok=True); pickle.dump(out, open(f, 'wb')); return out
def part(n, path):
    pos, warm, pw, op, beat, taken = START, 0, 0, frozenset(), frozenset(), frozenset()
    for h in path[:n]: pw, op, beat, taken, *_ = Pv.explore(pos, warm, pw, op, beat, taken); pos = (h, REG[h].hearth[0] - 9, REG[h].hearth[1]); warm ^= 1 << h
    z = VZ(sys.argv[1:], os.environ.get('TAG', '') + 'q%s%d%s' % (WAY[0], n, os.environ.get('END', '') + 'e' * ('ENEMIES' in os.environ))); z.alone = not os.environ.get('ENEMIES')
    try:
        if n: d = z.begin(pos, warm, pw, op, beat, taken, 6 + len([1 for r, i in taken if REG[r].items[i][0] == CELL]) // 3)
        else: z.tap(F); z('frames 40'); z.tap(F); z('frames 60'); d = z.on()
        z.poke(errors=0); z('snowreset'); z('tmark nfields'); z.say('from %s with powers %s, warm %s; next the hearth of %s' % (NAMES[pos[0]], ''.join(str(i) for i in range(10) if pw >> i & 1), bin(warm), NAMES[path[n]] if n < len(path) else NAMES[HEART]))
        goal = path[n] if n < len(path) else HEART; left = Pv.explore(pos, warm, pw, op, beat, taken); left = (left[1] - op, left[2] - beat, left[3] - taken); skip = {}
        for _ in range(80):                                                               # everything that can be had before the next hearth
            d = z.on(); r = d['region']; state = lambda: (sum(b << i for i, b in enumerate(d['got_'])), frozenset((a, i) for a in range(8) for i in range(8) if d['opened_'][a] >> i & 1), frozenset(a for a in range(8) if REG[a].boss and d['beaten'] >> REG[a].boss[0] & 1), frozenset((a, i) for a in range(8) for i in range(8) if d['items_'][a] >> i & 1)); P, O, B, T = state(); todo = []
            # which places can we reach from here, and what is there?
            seen = {}; far = [(r, (int(round(d['hx'] / 4)), d['hy'] // 4), ())]
            while far:
                a, at, route = far.pop(0)
                if a in seen and at in seen[a]: continue
                seen.setdefault(a, set()).add(at); s_ = Pv.rch(a, d['warms'] >> a & 1, P, frozenset(i for q, i in O if q == a), frozenset([at]), a in B); q = REG[a]
                for i, (k, x, y) in enumerate(q.items): (a, i) not in T and Pv.at(s_, x, y) and todo.append((len(route), 'item', a, i, route))
                for i, (k, x0, y0, x1, y1, *sw) in enumerate(q.walls):
                    near = Pv.in_(s_, x0 - 3, y0, x0 + 1, y1) or Pv.in_(s_, x1, y0, x1 + 4, y1)
                    if (a, i) not in O and (k == CRACK and near and P & 1 or k == PLATE and near and P >> BREAKER & 1 or k == GATE and P >> ARC & 1 and Pv.in_(s_, sw[0] - 5, sw[1], sw[0] + 6, sw[1] + 4)): todo.append((len(route), 'wall', a, i, route))
                if q.boss and a not in B and (d['warms'] >> a & 1 or q.boss[0] == 5) and Pv.in_(s_, q.boss[1] - 3, *q.boss[2:3], q.boss[3] + 4, q.boss[4]): todo.append((len(route), 'guard', a, 0, route))
                if q.hearth and a == goal and Pv.at(s_, *q.hearth, 16): todo.append((99 + len(route), 'hearth', a, 0, route))
                for i, (x0, y0, x1, y1, t, x, y) in enumerate(q.doors):
                    if Pv.in_(s_, x0 - 1, y0, x1 + 1, y1): far.append((t, (x, y), route + (i,)))
            todo = sorted(t for t in todo if skip.get(t[1:4], 0) < 2)
            if not todo: z.shot('stuck'); raise Lost('nothing left to do in %s, and the hearth is out of reach' % NAMES[r])
            _, what, a, i, route = todo[0]
            for k in route[:1]:
                t = REG[r].doors[k][4]; d = z.door(r, k); z.say('through the door to %s' % NAMES[t]); z.shot('in%d' % t)
            if route: continue
            try: d = getattr(z, what)(*((a, i) if what in ('item', 'wall') else (a,)))
            except Lost as e:
                skip[what, a, i] = skip.get((what, a, i), 0) + 1; print('   LOST', what, a, i, e)
                if skip[what, a, i] > 1 and what != 'item': raise
                continue
            z.say('%s %s in %s' % (what, REG[a].items[i][0] if what == 'item' else i, NAMES[a]))
            if what == 'hearth': z.shot('lit'); break
        if goal == HEART:                                                                 # and up again
            e = int(os.environ.get('END', 0)); x = (190, 212, 236)[e]; d = z.on(); print('   the race: ', d['raceleft'], 's'); d = z.to(x * 4 - 8, x * 4 + 9, 95, 98, 9, 'the bridge', until=lambda d: d['raceleft'] == 0); z.say('on the bridge with %d s left' % d['raceleft']); assert d['raceleft']; z.shot('bridge'); z.hold(U); z('frames 200'); z.shot('end'); z.hold(0); z('frames 900'); z.shot('end2'); z('frames 900'); z.shot('end3'); z('frames 200'); z('poke nofilm 0'); z.hold(F); print('   after the end the film of the title:', z('until films_go 1500').strip(), '; first clip', z.peek('filmat')); z('frames 6'); z.hold(0); z('frames 120'); z.shot('title')
        missed = [w for w in skip if skip[w] > 1]; print('DONE%s; off the plan %d times in %d pictures; hurt %d times, filled up %d times' % (' BUT NOT %s' % missed if missed else '', z.off, z.pics, z.hits, z.refill))
    except (Lost, AssertionError) as e: print('FAILED:', type(e).__name__, str(e)[:600])
    print(z.end()); z.p.kill(); z.pilot.p.kill(); subprocess.call([sys.executable, 'tests/sheet.py', 'build/%s.png' % z.tag, '6', *z.shots])
if __name__ == '__main__':
    path = ways()[WAY]
    if 'PART' in os.environ: part(int(os.environ['PART']), path); sys.exit()
    print(WAY, [NAMES[h] for h in path]); from concurrent.futures import ThreadPoolExecutor
    def one(n): return subprocess.run([sys.executable, 'tests/quest.py', *sys.argv[1:]], env=dict(os.environ, PART=str(n)), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout
    with ThreadPoolExecutor(6) as ex:
        for n, o in enumerate(ex.map(one, range(len(path) + 1))): print('==== part', n); print(o)
