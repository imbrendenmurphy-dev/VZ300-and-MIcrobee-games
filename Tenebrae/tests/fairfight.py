"""Are the guardians fair to a person?   py tests/fairfight.py [who,..]
Each is fought at the level and with the life she comes with (tests/hard.py), with each weapon, by a masher (goes for its weak spot and strikes, whatever comes) and by somebody careful who sees everything 0.28 s late, misses a beat now and then, and gets out of the way.  Nobody poked about their tricks.  And by somebody who has fought it before (learnt): 0.28 s after an attack begins they know which one it is, take a way out of it that tests/dodge.py has found, and strike when there is time to; one decision in ten is a slip"""
import sys, os, random, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, dodge
from concurrent.futures import ThreadPoolExecutor
WHO = dict(organist=(5, 600, 176, 1, 6), cook=(10, 658, 232, 2, 9), lastwaltz=(6, 842, 160, 3, 9), portrait=(5, 220, 76, 4, 10), ossuary=(9, 498, 272, 4, 10), escapement=(2, 762, 152, 5, 10), gardener=(7, 886, 88, 6, 12), index=(5, 628, 184, 6, 12), gargoyle=(0, 706, 108, 8, 12), prompter=(4, 42, 60, 8, 12), drowned=(8, 506, 360, 8, 12), lord=(1, 810, 352, 8, 12))
LATE = 7; SAFE = {}; HALL = {}
def ways():
    """for each guardian and clip: who can still get through, picture by picture (tests/dodge.py)"""
    for w, (L, C) in dodge.films().items():
        HALL[w] = L
        for k in range(9): e = []; dodge.clip([q[0] for q in C[k]], 0, [q[4] for q in C[k]], L, e); SAFE[w, k] = e[::-1]
def free(who, now, t, x, j):
    """is whoever is at x, in state j (0 stands, 1 ducks, 2 stands on a ledge, 4.. jumps), at picture t still able to get through?  (Give or take a picture)"""
    e = SAFE.get((who, now)) or [[[True] * 57] * 40]; i = min(56, max(0, (x - 8) // 2)); return all(e[min(len(e) - 1, max(0, t + q))][j][i] for q in (0, 1))
def holds(who, now, t, x, j, key, shelf, v=0, n=5):
    """does holding this key for n pictures bring nothing, and leave a way out after them?"""
    for q in range(n):
        to = 4 * ('R' in key) - 4 * ('L' in key); v += max(-2, min(2, to - v)); x = min(120, max(8, x + v))      # (it takes her a picture to gather speed, or to stop)
        if j >= 4: j = j + 1 if j < 21 else 0
        elif 'J' in key: j = 22 if shelf else 4
        else: j = (2 if shelf else 0) + ('D' in key)
        if not free(who, now, t + 1 + q, x, j): return False
    return True
def one(q):
    who, how, arm, seed = q; k, x, y, lvl, lives = WHO[who]; S = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % who) if len(l.split()) == 2}; r = random.Random(seed * 10 + arm); z = bot.VZ('sdlat 6000 500', 'joyif off'); z.begin(); turned = who in ('lord', 'index'); turned and z.turn()
    for n, v in (('arms', 7), ('arm', arm), ('level', lvl - 1), ('lifemax', lives), ('hlife', lives), ('candles', list(WHO).index(who))): z('poke %s %d' % (n, v))
    if who == 'organist': z.put(600, 176); z.tap('U', 6, 60)
    else:
        z.at(k, int(turned)).put(x, y); z('poke hinv 90')
        for i in range(4):
            z.step('R', 2); z.tap('F', 6, 20)
            if z.peek('gnum')[0]: break
        z('frames 60')
    z.ox = z.oy = 0; P = lambda n: z.peek('$%X' % S[n])[0]; z('poke hlife %d' % lives)
    for i in range(60):
        z('frames 24')
        if P('now') == 1: break
        z.tap('F', 4, 4)
    n = 0; life = lives; hits = 0; past = []; key = ''; held = 0; worst = 0; runs = []; since = 0; old = None; plan = ''; air = 0; ox = 0
    while n < 2000:
        now, cn = P('now'), P('cn'); hx = z.word('hx'); B = z.peek('$6700', 29); past.append(([B[5 + 4 * i:9 + 4 * i] for i in range(min(5, B[0]))], B[1:5])); box, weak = past[max(0, n - LATE)]; k = ''; reach = z.peek('AR_X')[0]; danger = [b for b in box if b[0] - 14 < hx < b[2] + 14] if how == 'careful' else []
        since = since + 1 if now == old else 0; old = now; h = how == 'learnt'
        if h:
            t = LEN[who][now] - cn + 1; up = z.peek('hmode')[0]; hy = z.word('hy'); shelf = hy < 46 and not up; air = air + 1 if up else 0; st = 3 + min(18, max(1, air)) if up else 2 if shelf else 0; d = (weak[0] + weak[2]) / 2 - hx if weak[2] else 64 - hx
            near = weak[2] and abs(d) <= reach + 9; face = (z.peek('hface')[0] == 0) == (d > 0); high = weak[2] and weak[3] < 34; to, fro = 'RL' if d > 0 else 'LR'; good = lambda q: since < LATE or holds(who, now, t, hx, st, q, shelf, hx - ox)
            first = ['J', ''] if near and face and high and not up else [''] if near and face or not weak[2] and abs(d) < 8 else [to, '']      # what she would like to do, and what will do if that hurts
            k = next((q for q in first + ['', to, fro, 'D', 'J', 'J' + to, 'J' + fro] if good(q)), 'J')
            if near and face and n % 3 == 0 and (up or k in ('', 'J') and good('')): k += 'F'
        elif danger: b = danger[0]; k = 'J' if b[1] > 36 else 'L' if hx < (b[0] + b[2]) / 2 else 'R'
        elif weak[2]:
            d = (weak[0] + weak[2]) / 2 - hx + r.gauss(0, 4); k = 'R' if d > reach + 9 else 'L' if d < -reach - 9 else ''
            if not k: k = (('R' if d > 0 else 'L') if z.peek('hface')[0] != (d < 0) else '') + 'F' * (n % 3 == 0) + ('J' if weak[3] < 34 and n % 8 < 5 else '')
        if not k and not weak[2] and how == 'masher': k = 'F' * (n % 3 == 0)
        if held >= 2 and r.random() > .1: held = 0; key = k + 'J' * (h and up and air < 11 and 'J' in key and 'J' not in k)      # (a jump is held to its top: a tap is only a hop)
        ox = hx
        held += 1; z.step(key.replace('F', '') if n % 3 == 2 else key, 2); n += 1; l = z.peek('hlife')[0]
        if l < life: hits += life - l; runs.append('%d/%d' % (now, cn))
        life = l
        if now == 3 and cn < 40 or l == 0: break
    won = P('now') == 3 and l > 0; e = z.peek('errors')[0]; z.p.kill(); return who, how, arm, won, hits, lives, n / 25, e, runs
if __name__ == '__main__':
    W = sys.argv[1].split(',') if len(sys.argv) > 1 else list(WHO); HOW = sys.argv[2].split(',') if len(sys.argv) > 2 else ['masher', 'careful', 'learnt']; J = [(w, h, a, s) for w in W for h in HOW for a in (0, 1, 2) for s in (1, 2)]
    def run(q):
        try: return one(q)
        except BaseException: import traceback; return ['WRONG  %s ' % (q,) + traceback.format_exc()[-400:]]
    ways(); LEN = {w: [len(c) for c in C] for w, (L, C) in dodge.films().items()}
    with ThreadPoolExecutor(7) as p: R = list(p.map(run, J))
    [print(r[0]) for r in R if len(r) == 1]; R = [r for r in R if len(r) > 1]
    for w in W:
        o = []
        for h in HOW:
            m = [r for r in R if r[0] == w and r[1] == h]; o.append('%s won %d/%d, lost %4.1f of %2d, %2.0f s (%s)' % (h, sum(r[3] for r in m), len(m), sum(r[4] for r in m) / max(1, len(m)), WHO[w][4], sum(r[6] for r in m) / max(1, len(m)), ' '.join('%s%d' % ('W' if r[3] else 'L', r[4]) for r in m)))
        print('%-11s %s' % (w, '   |   '.join(o)), 'errors' if any(r[7] for r in R if r[0] == w) else '')
