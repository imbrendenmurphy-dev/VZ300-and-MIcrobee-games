# inside the giant: rooms, keys, chimes, and the one who waits at the end (part of player.py)
SOL = np.load('build/dungeons.npz')['sol']
def base(n):
    dot = np.repeat(np.repeat(SOL[(n - 1) // 2], 4, 0), 4, 1); blk = np.zeros((256, 2048), bool)
    for dx in (-4, 0, 3):
        for dy in (0, -2): blk |= np.roll(np.roll(dot, -dx, 1), -dy, 0)
    m = np.zeros((H + 256, 1024), bool); m[H:] = ~blk[:, ::2]; m[H:H + 4] = False; return m
def inside(n):
    global stage, mir
    name = U.D[n - 1]['name']; stage = name; d = U.D[n - 1]; OX = (n - 1) % 2 * 1024; fl = U.flags(d); M = base(n); OSYM.clear(); OSYM.update({l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % name.lower()) if len(l.split()) == 2 and l.split()[1] not in SYM}); b = d['boss']; t0 = clock; tries = {}; read = set(); lore = {}; fights = []; hits = [0, 0]
    # which drawing of the guardian: what one may learn to tell apart.  How often a blow helped, how often not
    belief = {}; crossed = {}; told = [clock]
    def flag(): v = peek('dbits+%d' % (4 * (n - 1)), 4); return {f for i, f in enumerate(fl) if v[i // 8] & 128 >> i % 8} | ({'boss'} if v[3] & 1 else set())
    def shape(t):
        i = U.gate_way(d, t); w = d['ways'][i]; tall = w[0] == 'h'; x, y = OX + int(t[1] * 16), int(t[2] * 8); hw, hh, cy = (8, 13, 8) if tall else (20, 7, 5); return slice(H + y - cy - hh + 1, H + y - cy + hh), slice((x - hw - 3) // 2, (x + hw + 4) // 2)
    PITS = [(slice(H + y0 * 8 - 1, H + y1 * 8 + 9), slice((OX + x0 * 16) // 2 - 1, (OX + (x1 + 1) * 16) // 2 + 1)) for x0, y0, x1, y1 in d.get('pits', ())]
    def free(all_=False):
        m = M & (see() | all_); F = flag(); ph = peek('dphase')
        for t in d['things']:
            if t[0] in ('gate', 'lock') and t[3] not in F or t[0] == 'valve' and n in (4, 5) and ph == t[4]: m[shape(t)] = False
        for p in PITS: m[p] = False
        return m
    def spot(t): return OX + int(t[1] * 16), H + int(t[2] * 8)
    def insight(t): x, y = spot(t); return see()[max(0, y - 2), x // 2] or t[0] == 'lock' and see()[y - 6:y + 6, x // 2 - 24:x // 2 + 25].any()      # (a way that leads to a shut door is worth a look)
    def turn(): global mir; tap('RETURN', 6); look(24); mir = bool(peek('dphase')) and R.random() > S['miss'] * .5                  # (now and then it forgets that left is right)
    def use(t):
        """close to it, facing it, fire"""
        x, y = spot(t); y -= 4 * (t[0] == 'lock'); w = beside(x, y)
        if not w: return 'no way'
        r = walk(free, w, 1)
        if r != 'there': return r
        hx, hy = here(); swing(face(x, y, hx, hy)); look(20)
        if t[0] == 'lock' and t[3] not in flag(): swing(('COMMA' if x > hx else 'M') if face(x, y, hx, hy) in 'QA' else ('A' if y > hy else 'Q')); look(20)
        return 'there'
    def beside(x, y):
        """the nearest ground to it that we can get to"""
        hx, hy = here(); D = dist(free(), (hx, hy), 4); q = np.argwhere(D[y - 20:y + 22, x // 2 - 16:x // 2 + 17] >= 0) + (y - 20, x // 2 - 16)
        if not len(q): return None
        w = q[int(np.argmin(abs(q[:, 1] * 2 - x) + 1.5 * abs(q[:, 0] - y) + 3 * (abs(q[:, 1] * 2 - x) > 5) * (abs(q[:, 0] - y) > 4)))]; return int(w[1]) * 2, int(w[0])
    def ring(t):
        x, y = spot(t); r = walk(free, (x - 14 if here()[0] < x else x + 14, y), 4)
        if r == 'there': hx, hy = here(); swing(face(x, y, hx, hy))
        return r
    def tune(f):
        drum = next(t for t in d['things'] if t[0] == 'drum' and t[3] == f); seq = (0, 1, 2, 1) if f == 'p1' else (0, 1, 2, 3, 2, 0); ch = {t[4]: t for t in d['things'] if t[0] == 'chime' and t[3] == f}
        if not all(insight(t) for t in ch.values()): return 'later'
        if ring(drum) != 'there': return 'no'
        for _ in range(28): look(8)
        for c in seq:                                                                     # as it remembers it
            c = R.choice(list(ch)) if R.random() < S['note'] else c
            if ring(ch[c]) != 'there': return 'no'
        look(30); return 'there'
    def over():
        """a pit in sight and near: over it, with the breath"""
        x, y = here(); o = []
        for (a, q) in PITS:
            if a.start - 4 <= y <= a.stop + 4 and see()[a.start + 10, q].any():
                for side, e in ((1, q.start * 2 - 8), (-1, q.stop * 2 + 8)):
                    D = dist(free(), (x, y), 2); p = (e, (a.start + a.stop) // 2)
                    if 0 <= p[0] < 2048 and D[p[1] - 6:p[1] + 7, p[0] // 2].max() >= 0: o.append((side, p, q))
        if not o: return False
        side, p, q = min(o, key=lambda v: crossed.get((v[0], v[2].start), 0) + R.random() * 1.5); crossed[side, q.start] = crossed.get((side, q.start), 0) + 1
        if walk(free, p, 5) != 'there': return False
        want = 1 if side > 0 else 255; prev = want
        for _ in range(90):
            do('until present 12'); w = peek('wind')
            if w == want and prev != want or R.random() < S['pit'] * .02: break
            prev = w; look(4)
        else: return False
        wait(int(S['late'] * R.random())); keys(['COMMA' if side > 0 else 'M']); far = q.stop * 2 + 10 if side > 0 else q.start * 2 - 10
        for _ in range(60):
            look(4); hx = here()[0]
            if (hx - far) * side >= 0: B.keys([]); note('over a pit'); return True
        B.keys([]); return True
    def look_at():
        """how the guardian looks at the moment"""
        do('until present 12')
        if n == 4: f = peek('ft'); return 'down' if 6 <= f <= 40 else 'up'
        return peek('dphase') if n == 5 else peek('bst')
    def boss():
        global mir
        t1 = clock; c0 = peek('bhp'); note('the guardian, with hearts', peek('hlife')); do('screen build/t/%s_boss.png 3' % B.name); idle = 0; F0 = len(falls)
        while 'boss' not in flag():
            if not peek('bon'): walk(free, (OX + (b[0] + b[2]) * 8, H + 50), 8, True, lambda: peek('bon'), 60); idle += 1
            if idle > 60: note('cannot find the guardian again'); break
            wait(int(S['late'] * R.random() * .6)); st = look_at(); mir = bool(peek('dphase')) if R.random() < S['eye'] * .4 else mir; g, w = belief.get(st, (1, 1)); p = g / (g + w); x, y = here(); y -= H
            bx, by = (peek('fx', 2), peek('fy', 2)) if n == 4 else (peek('bossx', 2), peek('bossy', 2)); dx, dy = bx - x, by - y; near = abs(dx) < 24 and abs(dy) < 14 or n == 4 and abs(dx) < 22 and -8 < dy < 34; k = face(bx, by, x, y)
            if n == 4 and st == 'up': keys([R.choice(['M', 'COMMA'])] if peek('ft') > 40 and abs(dx) < 20 and R.random() < S['dodge'] else []); look(4); continue
            if near and R.random() < max(.12, p):                                         # try it
                q = peek('bhp'); hits[0] += 1; swing(R.choice(['M', 'COMMA', 'A', 'Q']) if R.random() < S['miss'] else k); g, w = belief.get(st, (1, 1))
                if peek('bhp') < q or peek('bfl'): belief[st] = (g + 1, w); hits[1] += 1
                elif peek('sparkt') & 128: belief[st] = (g, w + 1)                        # it clanked: that was no use
                else: belief[st] = (g, w + .25)                                          # nothing was to be seen: did we miss?
                continue
            if p < .4 and n == 1 and R.random() < .5:                                      # no use: what else is there to strike?
                c = [t for t in d['things'] if t[0] == 'chime' and not t[3]]; c.sort(key=lambda t: abs(spot(t)[0] - OX - bx % 1024)); ring(c[-1 if R.random() < S['eye'] else R.randrange(len(c))]); keys([R.choice(['Q', 'A', 'M', 'COMMA'])]); look(20); B.keys([])
                for _ in range(16):
                    if look_at() == 2: break
                    look(5)
                continue
            if n == 5 and p < .5 and R.random() < .12: turn(); continue
            if p < .4 and abs(dx) < 34 and R.random() < S['dodge']: keys([{'COMMA': 'M', 'M': 'COMMA', 'A': 'Q', 'Q': 'A'}[k]]); look(8); continue
            if p < .4 and R.random() < .6: B.keys([]); look(8); continue
            kk = (['COMMA' if dx > 0 else 'M'] if abs(dx) > 13 else []) + (['A' if dy > 0 else 'Q'] if abs(dy) > 5 else []); keys(kk); look(5)
            if (clock - t1) / 3000 > 25: note('gives up on the guardian', belief); raise Over('gave up on the guardian of the ' + name)
        note('the guardian sleeps after %.1f min' % ((clock - t1) / 3000), 'blows', hits, belief); fights.append(round((clock - t1) / 3000, 1))
    seenF = set(); dull = 0; prev = 0
    while True:
        try:
            F = flag(); m = see(); now = free(); x, y = here(); D = dist(now, (x, y), 4); keysn = peek('dkeys+%d' % (n - 1))
            if peek('dung') != n: break
            if F - seenF: note('done', sorted(F - seenF), 'hearts', peek('hlife')); seenF = F; dull = 0
            else: dull += 1
            if (clock - t0) / 3000 > 45: raise Over('lost in the %s, at %s, done %s' % (name, here(), sorted(F)))
            if peek('bon') and 'boss' not in F: boss(); continue
            if 'boss' in F and dull > 3 and peek('notes') >> n - 1 & 1: walk(free, (OX + d['start'][0] * 16, H + d['start'][1] * 8), 3, most=400); keys(['A']); look(60); keys([]); look(40); continue      # all done here: out again by the stairs
            todo = []
            if clock - told[0] > 9000: told[0] = clock; note('at', (x - OX, y - H), 'done', len(F), 'of', len(fl) + 1, 'keys', keysn, 'hearts', peek('hlife'))
            if len(F) >= len(fl) and 'boss' not in F and see()[H + 20:H + 60, (OX + (b[0] + b[2]) * 8) // 2].any() and walk(free, (OX + (b[0] + b[2]) * 8, H + 50), 8, stop=lambda: peek('bon')) != 'no way': continue
            for i, t in enumerate(d['things']):
                if not insight(t): continue
                X, Y = spot(t); near = D[max(0, Y - 12):Y + 14, max(0, X // 2 - 14):X // 2 + 15]; near = near[near >= 0]
                if not near.size and t[0] == 'lock': near = D[max(0, Y - 30):Y + 32, max(0, X // 2 - 30):X // 2 + 31]; near = near[near >= 0]
                if not near.size: continue
                c = int(near.min()) + 60 * tries.get(i, 0) + R.randint(0, 40); k = t[0]
                if k == 'sign' and i not in read: todo.append((c * .5, i, t))
                elif k == 'chest' and (t[3] not in F if t[3] != 'note' else 'boss' in F): todo.append((c * .4, i, t))
                elif k == 'lock' and t[3] not in F and keysn: todo.append((c, i, t))
                elif k == 'drum' and t[3] not in F: todo.append((c + 60, i, t))
                elif k in ('plate', 'heavy') and t[3] not in F: todo.append((c + 30, i, t))
            e = edge(now, m) & (D >= 0)
            if e.any(): q = np.argwhere(e); v = D[e]; j = int(np.argmin(v + np.array([R.random() * 60 for _ in range(len(v))]))); todo.append((int(v[j]) + 20, 'new', (int(q[j][1]) * 2, int(q[j][0]))))
            if not todo or dull % 7 == 6:                                                  # nothing new to be had: whoever is left; the glass; over the pits; a stroll
                E = ents()
                if E and R.random() < .8: k, ex, ey, _ = R.choice(E); walk(free, (ex, H + ey), 8, most=40); continue
                if n == 5 and R.random() < .5: turn(); continue
                if PITS and over(): continue
                q = np.argwhere(D > 20)
                if len(q): v = q[R.randrange(len(q))]; walk(free, (int(v[1]) * 2, int(v[0])), 6, most=120)
                else: look(20)
                continue
            if dull % 60 == 59: note('still to do', [(v[0], v[2] if v[1] == 'new' else v[2][:4]) for v in todo], 'at', (x - OX, y - H), 'locks seen', [(t[3], bool(insight(t))) for t in d['things'] if t[0] == 'lock' and t[3] not in F])
            c, i, t = min(todo, key=lambda v: v[0]); tries[i] = tries.get(i, 0) + 1
            if i == 'new': tries[i] = 0; walk(free, t, 3, stop=lambda: False, most=60); continue
            if t[0] == 'sign': use(t); read.add(i)
            elif t[0] == 'drum': tune(t[3])
            elif t[0] == 'plate': walk(free, (spot(t)[0], spot(t)[1] - 3), 2); look(6)
            elif t[0] == 'heavy':                                                         # stand on it; when the shadow comes, off again
                walk(free, (spot(t)[0], spot(t)[1] - 3), 2, True)
                for _ in range(60):
                    look(5); do('until present 12')
                    if peek('ft') > 44: break
                wait(int(S['late'] * R.random())); keys([R.choice(['M', 'COMMA'])]) if R.random() < .5 + S['dodge'] / 2 else None; look(26); B.keys([]); look(30)
            else: use(t)
        except Woke: past.clear(); mir = False; tries.clear(); note('awake again at', here())
    mir = False; T0[name] = dict(minutes=round((clock - t0) / 3000, 1), fights=fights, blows=hits, falls=sum(f[0] == name for f in falls)); note('OUT OF THE', name, T0[name])
