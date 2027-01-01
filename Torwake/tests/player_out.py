# the land, from a new book to the lullaby sung (part of player.py)
Z_ = np.load('build/indoors.npz'); LAND = np.load('build/land.npz')['sol']; DOOR = Z_['doors'].tolist(); GROUND = [P.room(np.vstack([LAND[a], Z_['sol'][a]])) for a in range(4)] if WHAT in ('land', 'late') else []; AFTER = [2, 3, 1, 0]
def ground(a, all_=False):
    """where it can walk, as far as it has seen (outside)"""
    m = GROUND[a].copy(); m[H:] = False; k = known.get(a)
    if not all_: m &= k if k is not None else False
    if a < 2:
        br = peek('broken', 6)
        for (x, y), v in zip(P.BOULDERS, br):
            if not v & (1 << a | 1): m[y - P.BR:y + P.BR, (x - P.BD) // 2 + 1:(x + P.BD) // 2] = False
    for x, y, *_ in DOOR: m[y - 4:y + 4, x // 2 - 4:x // 2 + 5] = False                  # (a door is shut, unless we mean to go in)
    return m
def nextage(a):
    b = AFTER[a]
    while b > 1 and not peek('ages') >> b - 2 & 1: b = AFTER[b]
    return b
def plan(goal, ga, near=4):
    """over what it knows of every age, with the glass: -> where to walk next, and whether to turn it there"""
    a = peek('age'); x, y = here(); G = np.zeros((H + 256, 1024), bool); G[max(0, goal[1] - near):goal[1] + near + 1, max(0, goal[0] // 2 - near):goal[0] // 2 + near + 1] = True; lay = []; S0 = np.zeros_like(G); S0[y - 6:y + 7, x // 2 - 4:x // 2 + 5] = True
    for k in range(6 if peek('quest') >= 2 else 1):
        f = ground(a); r = dist(f, S0 & f) >= 0; lay.append((a, f, r))
        if a == ga and (r & G).any(): break
        a = nextage(a); S0 = r & ground(a)
        if not S0.any(): return None
    else: return None
    T = G & r
    for k in range(len(lay) - 1, 0, -1):                                                 # back from the goal to the first turn of the glass
        a, f, r = lay[k]; d = dist(f, T); s = lay[k - 1][2] & f & (d >= 0); c = np.argwhere(s); v = d[s]; j = int(v.argmin()); T = np.zeros_like(G); q = c[j]; T[q[0] - 1:q[0] + 2, q[1] - 1:q[1] + 2] = True; T &= lay[k - 1][2] & f
    q = np.argwhere(T); q = q[len(q) // 2]; return ((int(q[1]) * 2, int(q[0])), len(lay) > 1)
def glass(): tap('RETURN', 6); look(30); see()
def elsewhere(a, D, tried):
    """nothing new is left here: the nearest spot to turn the glass, from where another age has ground not seen yet"""
    b = nextage(a); ok = D >= 0
    while b != a:
        g = ground(b); k = known.get(b)
        if k is not None:
            e = edge(g, k); q = np.argwhere(e)
            for v in q:
                if tried.get((int(v[0]) // 16, int(v[1]) // 16, b), 0) >= 5: e[v[0], v[1]] = False
            s = ok & (dist(g, e) >= 0) & (D < 99999)
            if e.any() and s.any(): w = np.argwhere(s); j = w[int(D[s].argmin())]; return (int(j[1]) * 2, int(j[0])), b
        ok &= GROUND[b]; b = nextage(b)
    v = np.argwhere(D > 60)
    if not len(v): return None
    w = v[R.randrange(len(v))]; return (int(w[1]) * 2, int(w[0])), nextage(a)
def outdoors():
    global stage
    for _ in range(4): tap('SPACE', 8); wait(R.randint(60, 200))
    if WHAT == 'late':                                                                    # the second half: the hill sleeps, and we stand before its left eye, in the Grey Age
        do('until play.frame 20'); [do('poke %s %d' % kv) for kv in {'quest': 7, 'told': 7, 'lifemax': 6, 'hlife': 6, 'hx': 1500 & 255, 'hx+1': 1500 >> 8, 'hy': 366 & 255, 'hy+1': 1}.items()]; wait(30)
    C, TW = P.CHESTS, P.TOWERS; rested = set(); opened = set(); tolds = set(); begun = clock; last = None; guess = None; know = False; roll = 0; best = 1e9; dull = 0; tried = {}; since = clock; turns = 0; trail = []; jams = 0; fr = lambda: ground(peek('age'))
    NAMES = ['the chest at home', 'the first dig', 'the chest a hundred years on', 'the second dig', 'the ring of stones', 'the well', 'the eyes']
    def task():
        q = peek('quest'); n = peek('notes')
        if q < 7: return NAMES[q], [(0, C[0][0], C[0][1] + 5, 'use'), (0, *P.SPOTS[0], 'dig'), (1, C[1][0], C[1][1] + 5, 'use'), (0, *P.SPOTS[1], 'dig'), (0, C[2][0], C[2][1] + 5, 'use'), (0, *P.SPOTS[2], 'dig'), (1, P.EYES[0][0] + 10, P.EYES[0][1] + 15, 'eyes')][q]
        for i, (nm, t) in enumerate([('to the EAR', (1, 1792, 360, 'cave')), ('to the LUNG', (2, P.MINE[0], P.MINE[1] + 14, 'in')), ('to the HEART', (2, P.CASTLE[0], P.CASTLE[1] + 14, 'in')), ('to the HAND', (3, P.HAND[0], P.HAND[1] + 14, 'in')), ('to the DREAM', (0, P.EYES[0][0], P.EYES[0][1] + 24, 'in'))]):
            if not n >> i & 1: return nm, (*t, i + 1)
        return 'to the brow', (0, P.BROW[0], P.BROW[1] + 14, 'end')
    def act(t):
        ga, gx, gy, how, *n = t
        if how == 'use': keys(['Q']); wait(4); swing('Q'); look(30)
        elif how == 'dig':
            for _ in range(5):
                q0 = peek('quest'); walk(fr, (gx + R.randint(-8, 8), gy + R.randint(-4, 4)), 2, most=40); swing(R.choice(['Q', 'A', 'M', 'COMMA'])); look(30)
                if peek('quest') != q0: break
        elif how == 'eyes':
            for i in (0, 1) * 4:
                ex, ey = P.EYES[i]
                if peek('eyelife+%d' % i) >= 3 or walk(fr, (ex + 10, ey + 15), 2, most=80) != 'there': continue
                for _ in range(30):
                    if not peek('eyeshut+%d' % i): break
                    if R.random() < S['dodge'] * .2: keys([R.choice(['M', 'COMMA'])]); look(6); B.keys([])
                    look(4)
                wait(int(S['late'] * R.random())); swing('Q' if R.random() > S['miss'] else 'A')
                if peek('hlife') <= 1: return
                if peek('quest') > 6: break
        elif how == 'cave':
            keys(['Q']); look(24); keys([]); look(20)
            if peek('inside'): gi = lambda: GROUND[1] & (np.arange(H + 256)[:, None] >= H); w = walk(gi, (Q.DRUM[0], Q.DRUM[1] + H + 6), 8); note('in the cave', w, here()); tap('SPACE', 8); look(60); note('struck the drum', here(), 'dungeon', peek('dung'))
        else: keys(['Q']); look(34); keys([]); look(80)
        return
    while True:
        try:
            stage, t = task(); quest = (peek('quest'), peek('notes'))
            if quest != last:
                if last is not None: T0[lastname] = round((clock - since) / 3000, 1); note('--- done:', lastname, 'in %.1f min' % ((clock - since) / 3000), 'hearts', peek('hlife'), 'of', peek('lifemax'))
                last, lastname, since, know, best, dull, tried, out = quest, stage, clock, False, 1e9, 0, {}, S['out']; guess = (t[1] + R.gauss(0, out), t[2] + R.gauss(0, out)); note('now:', stage)
            if peek('dung'): inside(peek('dung')); continue
            if t[3] == 'end' and peek('ovcur') == 0: raise Over('finished')
            if (clock - since) / 3000 > 60: raise Over('lost: ' + stage)
            if peek('inside'):                                                            # in a house, or a cave: a look, a word, and out again
                r_ = lambda: GROUND[peek('age')] & (np.arange(H + 256)[:, None] >= H); x, y = here(); f = [v for v in Q.FOLK if v[0] == peek('age') and abs(v[1] * 128 + v[2] - x) < 64]
                if f and f[0][5] not in tolds: tolds.add(f[0][5]); walk(r_, (f[0][1] * 128 + f[0][2], f[0][3] + H + 6), 5, True, most=40); swing('Q'); look(40)
                e = min((v for v in DOOR + Z_['doors2'].tolist()), key=lambda v: abs(v[2] - x) + abs(v[3] + H - y)); walk(r_, (e[2], e[3] + H - 3), 2, True, most=80); keys(['A']); look(20); keys([]); look(24); continue
            a = peek('age'); see(); x, y = here(); ga, gx, gy = t[:3]; s = known.get(ga); trail.append((x // 12, y // 12, a)); del trail[:-60]
            if len(trail) == 60 and len(set(trail)) < 6:                                  # going nowhere: why?
                f_ = ground(a); d_ = dist(f_, (x, y), 4); note('JAMMED at', (x, y), 'age', a, 'quest', quest, 'know', know, 'goal', t, 'free here', bool(f_[y, x // 2]), 'reach', int((d_ >= 0).sum()), 'edges', int((edge(f_, see()) & (d_ >= 0)).sum()), 'plan', plan((gx, gy), ga), 'inside', peek('inside'), 'tried', sorted(tried.items(), key=lambda v: -v[1])[:5]); trail.clear(); jams += 1
                if jams > 2: raise Over('jammed')
            if s is not None and s[min(gy, H - 1), gx // 2] and not know and clock > roll: know = R.random() < S['eye']; roll = clock + 4500; note('sees the place' if know else 'does not see that this is the place', (gx, gy)) if know else None
            fre = ground(a); D = dist(fre, (x, y), 4)
            tw = [i for i, w in enumerate(TW) if see()[w[1], w[0] // 2] and a in (0, 1) and D[w[1]:w[1] + 9, w[0] // 2 - 4:w[0] // 2 + 5].max() >= 0]
            low = peek('hlife') <= S['fear'] + 1 and peek('hlife') < peek('lifemax')
            if tw and (low and R.random() < S['eye'] or any(i not in rested for i in tw) and R.random() < .5):
                i = min((i for i in tw if low or i not in rested), key=lambda i: abs(TW[i][0] - x) + abs(TW[i][1] - y), default=None)
                if i is not None and tried.get(('t', i), 0) < 4:
                    tried['t', i] = tried.get(('t', i), 0) + 1
                    if walk(fr, (TW[i][0], TW[i][1] + 4), 2) == 'there': swing('Q'); look(130); tap('SPACE', 6); look(60); rested.add(i) if abs(peek('restx', 2) - TW[i][0]) < 14 else None; note('rested at lookout', i) if i in rested else None
                    continue
            ch = [i for i in range(3, 7) if i not in opened and C[i][2] == a and see()[C[i][1], C[i][0] // 2] and D[C[i][1]:C[i][1] + 10, C[i][0] // 2 - 4:C[i][0] // 2 + 5].max() >= 0]
            if ch: i = ch[0]; opened.add(i); walk(fr, (C[i][0], C[i][1] + 5), 3) == 'there' and (swing('Q'), look(40), note('a heart more', peek('lifemax'))); continue
            br = peek('broken', 6); bo = [] if quest[0] < 4 or a > 1 else [i for i, (bx, by) in enumerate(P.BOULDERS) if not br[i] & (1 << a | 1) and tried.get(('b', i, a), 0) < 4 and see()[by, bx // 2] and D[by - P.BR - 9:by + P.BR + 10, (bx - P.BD) // 2 - 7:(bx + P.BD) // 2 + 8].max() >= 0]
            if bo and R.random() < S['eye']:                                               # a cracked stone, and the iron blade in hand
                i = bo[0]; bx, by = P.BOULDERS[i]; tried['b', i, a] = tried.get(('b', i, a), 0) + 1; oy, ox = by - P.BR - 9, (bx - P.BD) // 2 - 7; q = np.argwhere(D[oy:by + P.BR + 10, ox:(bx + P.BD) // 2 + 8] >= 0) + (oy, ox)
                w = q[int(np.argmin(np.hypot(q[:, 1] * 2 - bx, (q[:, 0] - by) * 1.5) + 2 * np.minimum(abs(q[:, 1] * 2 - bx), abs(q[:, 0] - by))))]; walk(fr, (int(w[1]) * 2, int(w[0])), 1); swing(face(bx, by, *here())); look(20)
                if peek('broken+%d' % i) != br[i]: note('split the cracked stone', i)
                continue
            dr = [i for i, v in enumerate(DOOR) if ('d', i, a) not in tried and see()[v[1] - 8, v[0] // 2] and 0 <= D[max(0, v[1] - 2):v[1] + 6, v[0] // 2 - 3:v[0] // 2 + 4].max() < 160]
            if dr:
                i = dr[0]; tried['d', i, a] = 1
                if R.random() < dict(new=.5, fair=.3, good=.15)[SKILL]: walk(fr, (DOOR[i][0], DOOR[i][1] + 3), 1); keys(['Q']); look(16); keys([]); look(24); continue
            if know:
                p = plan((gx, gy), ga)
                if p:
                    w, turn_ = p; r = walk(fr, w, 3 if not turn_ else 1); tried['go'] = tried.get('go', 0) + (r != 'there')
                    if r == 'there': glass() if turn_ else act(t)
                    if tried['go'] % 6 == 5: glass() if quest[0] >= 2 else look(60)
                    continue
            aim = (gx, gy) if know else guess; e = edge(fre, see()) & (D >= 0); q = np.argwhere(e); q = q[[tried.get((int(v[0]) // 16, int(v[1]) // 16, a), 0) < 5 for v in q]] if len(q) else q      # go on looking, the way it thinks
            near = np.hypot(aim[0] - x, (aim[1] - y) * 1.5); dull = 0 if near < best - 20 else dull + 1; best = min(best, near)
            if quest[0] >= 2 and not len(q):
                o = elsewhere(a, D, tried)
                if o:
                    walk(fr, o[0], 1, most=500); turns += 1
                    for _ in range(3):
                        if peek('age') == o[1]: break
                        glass()
                    if turns % 9 == 8 and not know: out = max(90, out * .75); guess = (gx + R.gauss(0, out), gy + R.gauss(0, out))
                    continue
            if quest[0] >= 2 and (not len(q) or dull > 6 + R.random() * 8 or a != ga and near < 200 and R.random() < .4):
                dull = 0; best = near + 200; turns += 1; glass()
                if peek('age') == a and not len(q): v = np.argwhere(D > 30); w = v[R.randrange(len(v))] if len(v) else (y, x // 2); walk(fr, (int(w[1]) * 2, int(w[0])), 5, most=150)
                if turns % 9 == 8 and not know: out = max(90, out * .75); guess = (gx + R.gauss(0, out), gy + R.gauss(0, out))       # it reads what to do next again
                continue
            if not len(q): v = np.argwhere(D > 30); w = v[R.randrange(len(v))] if len(v) else (y, x // 2); walk(fr, (int(w[1]) * 2, int(w[0])), 5, most=100); swing(R.choice('QAM')) if 0 else None; guess = (gx + R.gauss(0, out), gy + R.gauss(0, out)); out = max(90, out * .75); known[a][:] &= True; continue
            c = D[q[:, 0], q[:, 1]] * 1. + 1.6 * np.hypot(aim[0] - q[:, 1] * 2, (aim[1] - q[:, 0]) * 1.5) + np.array([R.random() * 50 for _ in range(len(q))]) + [90 * tried.get((int(v[0]) // 16, int(v[1]) // 16, a), 0) for v in q]; j = int(c.argmin()); w = q[j]; k = (int(w[0]) // 16, int(w[1]) // 16, a); tried[k] = tried.get(k, 0) + 1
            walk(fr, (int(w[1]) * 2, int(w[0])), 3, most=60)
        except Woke: past.clear(); note('awake again at', here())
