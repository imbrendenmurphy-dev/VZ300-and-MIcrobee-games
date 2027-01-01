"""The test menu (D, E, V at the books): its pages, and where each test begins.  -> build/dev.inc for src/ov_title.asm"""
import numpy as np, paint as P, rooms as Q, dungeon as U
SAFE = [(29, 7), (45, 7), (45, 7), (50, 7), (37, 7)]                                       # before each guardian's room, in the dungeon's own columns and lines
FILMS = 5                                                                              # the first page of films
GUARD = ['THE EAR', 'THE LUNG', 'THE HEART', 'THE HAND', 'THE DREAM']
def free(f, x, y, r=40):
    """the nearest place to x, y where one can stand, with room about it"""
    y0, u0 = max(0, y - r), max(0, x // 2 - r); g = f[y0:y + r + 1, u0:x // 2 + r + 1]; n = np.pad(g, 2).astype(int); ok = sum(np.roll(n, (a, b), (0, 1)) for a in (-2, 0, 2) for b in (-2, 0, 2))[2:-2, 2:-2] == 9
    q = np.argwhere(ok & g) + (y0, u0); assert len(q), ('nowhere to stand', x, y); q = q[(abs(q[:, 0] - y) + 2 * abs(q[:, 1] - x // 2)).argmin()]; return int(q[1]) * 2, int(q[0])
def deep(n, x, y):
    """the same inside dungeon n"""
    dot = np.repeat(np.repeat(np.load('build/dungeons.npz')['sol'][(n - 1) // 2], 4, 0), 4, 1); b = np.zeros(dot.shape, bool)
    for dx in (-4, 0, 3):
        for dy in (0, -2): b |= np.roll(np.roll(dot, -dx, 1), -dy, 0)
    return free(~b[:, ::2], (n - 1) % 2 * 1024 + x * 16, y * 8, 24)
def pages(films, doors):
    E = np.load('build/walk.npz')['e']; at = lambda a, x, y: free(E[a], x, y); door = [(P.MOUNDS[-1], 1), (P.MINE, 2), (P.CASTLE, 2), (P.HAND, 3), (P.EYES[0], 0)]; dark = next(d for d in doors if d[4] == Q.NH + 1)
    def rec(name, kind, a, x, y, q=7, ages=3, notes=31, got=63, planted=255, life=8, bx=0, by=0): return dict(name=name, v=(kind, a, x, y, q, ages, notes, got, planted, life, bx, by))
    d = []; b = []
    for n, ((x, y), a) in enumerate(door, 1):
        k = dict(ages=(0, 1, 1, 3, 3)[n - 1], notes=(1 << n - 1) - 1, got=15, life=(6, 7, 8, 8, 8)[n - 1]); x, y = at(a, x, y + 26); d.append(rec(GUARD[n - 1], n, a, x, y, **k)); X, Y = deep(n, *SAFE[n - 1]); b.append(rec(GUARD[n - 1], 128 + n, a, x, y, bx=X, by=Y, **k))
    s = lambda name, i, q, **k: rec(name, 0, 0, *at(0, P.SPOTS[i][0], P.SPOTS[i][1] + 3), q=q, ages=0, notes=0, got=0, planted=0, **k)
    story = [rec('THE FIRST MORNING', 0, 0, *P.START, q=0, ages=0, notes=0, got=0, planted=0, life=4), s('DIG UP THE HOURGLASS', 0, 1, life=4), s('DIG UP THE IRON BLADE', 1, 3, life=5), s('DIG UP THE BELL', 2, 5, life=6),
             rec('THE EYES OF THE HILL', 0, 1, *at(1, 1560, 390), q=6, ages=0, notes=0, got=0, planted=0, life=6), rec('THE BROW: THREE ENDINGS', 0, 0, *at(0, P.BROW[0], P.BROW[1] + 24))]
    land = [rec(n, 0, a, *at(a, *p)) for a, (n, p) in enumerate([('THE GREEN AGE', (660, 660)), ('THE GREY AGE', (1650, 700)), ('THE CROWN AGE', (1640, 720)), ('THE GONE AGE', (1840, 880))])]
    o = P.OAKS[0][0]; r = P.ROPES[0][0]; t = P.TOWERS[0]
    side = [rec('PLANT AN ACORN', 0, 0, *at(0, o[0] + 14, o[1] + 12), planted=0), rec('CLIMB THE GROWN OAK', 0, 1, *at(1, o[0] + 14, o[1] + 12)), rec('CROSS A ROPE', 0, 0, *at(0, r[0] - 10, r[1] + 6)), rec('CLIMB A LOOKOUT', 0, 0, *at(0, t[0], t[1] + 16)),
            rec('A CAVE IN THE DARK', 0, 2, *at(2, dark[0], dark[1] + 16)), rec('STOP THE SPRING', 0, 0, *at(0, 532, 556))]
    f = dict(title='THE TITLE', mapmaker='THE MAPMAKER', ages='THE AGES', deep='THE DEEP SHAFT', night='THE NIGHT BEFORE', glass='THE HOURGLASS', eyes='THE EYES CLOSE', ear='THE EAR', lung='THE LUNG', heart='THE HEART', hand='THE HAND', dream='THE DREAM', sleep='ENDING: IT SLEEPS', gently='ENDING: IT WALKS', badly='ENDING: IT WAKES', green='THE GREEN AGE', grey='THE GREY AGE', crown='THE CROWN AGE', gone='THE GONE AGE', voices='SIX CHANNELS')
    f = [dict(name=f[n], v=(255, 0, i, 0, 0, 0, 0, 0, 0, 0, 0, 0)) for i, (n, _) in enumerate(films)]
    return [('DUNGEONS, FROM THE DOOR', d), ('GUARDIANS, AT THE GATE', b), ('MOMENTS OF THE STORY', story), ('THE LAND, WITH EVERYTHING', land), ('THINGS TO TRY', side), ('FILMS: THE TITLE', f[:5]), ('FILMS: ON THE WAY', f[5:10]), ('FILMS: TO THE END', f[10:15]), ('FILMS: THE FLIGHTS', f[15:])]
def write(films, doors, words, pan):
    pg = pages(films, doors); w = lambda v: 'db %d,%d\n dw %d,%d\n db %d,%d,%d,%d,%d,%d\n' % v[:10]; assert all(len(e) <= 6 for _, e in pg) and all(len(e['name']) <= 27 for _, q in pg for e in q) and all(len(e) == 5 for _, e in pg[FILMS:-1])
    names = {}; nm = lambda n: names.setdefault(n, 'dn_%d' % len(names))
    with open('build/dev.inc', 'w') as f:                                                   # the guardians' page is the dungeons' again; the films' have only names
        f.write('DEVN equ %d\nDEVFILMS equ %d\nDEVPAGES: %s\n' % (len(pg), FILMS, ''.join('\n dw dp_t%d,dp_e%d\n db %d' % (i, 0 if i == 1 else i, len(e)) for i, (_, e) in enumerate(pg))))
        for i, (t, e) in enumerate(pg):
            f.write('dp_t%d: %s\n' % (i, words('%d/%d ' % (i + 1, len(pg)) + t)))
            if i != 1: f.write('dp_e%d:\n' % i + ''.join(' dw %s\n %s' % (nm(r['name']), w(r['v']) if i < FILMS else '') for r in e))
        for n, l in names.items(): f.write('%s: %s\n' % (l, words(n)))
        done = lambda d: [sum(128 >> i % 8 for i in range(len(U.flags(d))) if i // 8 == b) for b in range(4)]
        f.write('DEVDONE: %s\n' % ''.join('\n db %s\n dw %d,%d' % (','.join(map(str, done(d))), *r['v'][10:]) for d, r in zip(U.D, pg[1][1])) + 'pan_dev: %s\n' % pan(' TESTS          NOTHING IS SAVED')); [f.write('%s: %s\n' % (k, words(v))) for k, v in dict(t_real='RETURN: HEARTS ARE REAL', t_endless='RETURN: HEARTS NEVER END', t_dkeys='FIRE: GO   X: BACK   W: LEAVE').items()]
    return pg
