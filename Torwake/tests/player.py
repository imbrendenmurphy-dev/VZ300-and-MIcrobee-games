"""Playtesters: they play without being told the answers.   py tests/player.py SKILL SEED [land|1..5] [minutes of game time]     SKILL: new, fair, good
What one knows: what has been in the picture (128 x VROWS dots) since it began, a reaction time late; the words of the game (what to do next names a place: it is taken for a rough guess of where that is, the worse the
less skilled); what its blows have done, by what was to be seen.  No hearts are given, nothing is poked but the start of a trial.  It is not a model of a person: it cannot say whether a riddle is a good one.
The last line is for tests/players.py: a dictionary."""
import sys, os, re, random, json, numpy as np
SKILL, SEED, WHAT = sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else 'land'; LIMIT = float(sys.argv[4]) if len(sys.argv) > 4 else 240
#            fields until it reacts, blows that go wrong, dodges, goes away with so many hearts, a wrong note, knows the place on a scrap when it sees it, a pit misjudged, dots its guess of a place is out
S = dict(new=dict(late=26, miss=.35, dodge=.15, fear=1, note=.18, eye=.35, pit=.35, out=420), fair=dict(late=16, miss=.2, dodge=.45, fear=2, note=.09, eye=.6, pit=.18, out=280), good=dict(late=9, miss=.08, dodge=.8, fear=3, note=.02, eye=.85, pit=.05, out=160))[SKILL]
os.environ['PLAIN'] = '1'; sys.argv = ['bot.py', '0']; sys.path[:0] = ['tests', 'tools']; import bot as B, paint as P, dungeon as U, rooms as Q
from bot import do as do_, raw
SYM = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; OSYM = {}; cache = {}; BLOCKS = [(SYM['blink'], SYM['varsend'] - SYM['blink']), (SYM['age'] & ~15, 32)]
def do(c):
    if c[:4] != 'peek': cache.clear()
    return do_(c)
def peek(s, n=1):
    """a whole block at a time: it is much quicker"""
    m = re.match(r'(\$?)(\w+?)(?:\+(\d+))?$', s); a = int(m[2], 16) if m[1] else (OSYM.get(m[2]) or SYM[m[2]]) + int(m[3] or 0); b = next((b for b in BLOCKS if b[0] <= a and a + n <= b[0] + b[1]), None)
    if b is None: v = cache.get((a, n)) or [int(x, 16) for x in re.findall(r'\b[0-9A-F]{2}\b', do_('peek $%04X %d' % (a, n)).split(':', 1)[1])]; cache[a, n] = v
    else:
        if b not in cache: cache[b] = [int(x, 16) for x in re.findall(r'\b[0-9A-F]{2}\b', do_('peek $%04X %d' % b).split(':', 1)[1])]
        v = cache[b][a - b[0]:a - b[0] + n]
    return v[0] if n == 1 else v[0] | v[1] << 8 if n == 2 else v
R = random.Random(SEED * 7 + len(SKILL)); H = P.H; VR = 56; B.name = 'pl_%s_%s_%d' % (WHAT, SKILL, SEED)
clock = 0; falls = []; hurts = {}; log = []; T0 = {}; mir = False; lastlife = None; stage = 'start'
def note(*a): s = '%6.1f min  %s' % (clock / 50 / 60, ' '.join(map(str, a))); log.append(s); print(s, flush=True)
class Over(Exception): pass
class Woke(Exception): pass
def wait(n):
    global clock
    do('frames %d' % n); clock += n
    if clock > LIMIT * 3000: raise Over('time')
def keys(k): cache.clear(); B.keys([{'M': 'COMMA', 'COMMA': 'M'}.get(q, q) if mir else q for q in k])
def tap(k, n=5): B.keys([]); do('down ' + k); wait(n); do('up ' + k); wait(5)
def here(): return peek('hx', 2), peek('hy', 2) + H * peek('inside')
def look(n):
    """time goes by; then what is to be seen.  Falls and words on the screen are dealt with here"""
    global lastlife, mir
    b = peek('blink'); wait(n); f = 0
    while peek('blink') == b:                                                             # the game stands still: words, or a film
        wait(6); f += 1
        if peek('blink') != b: break
        if not peek('hlife'):
            falls.append((stage, *here())); note('FELL', stage, here(), 'fall', len(falls)); B.keys([])
            for _ in range(60):
                tap('SPACE', 6); wait(30); b2 = peek('blink'); wait(8)
                if peek('ovcur') != 7 and peek('hlife') and peek('blink') != b2: break
            lastlife = peek('hlife'); raise Woke()
        if f % 5 == 4: keys([]); wait(R.randint(40, 120)); tap('SPACE', 6)              # (read, and gone on)
        if f > 80: raise Over('stands still at %s' % (here(),))
    if mir and not peek('dphase'): mir = False                                            # (awake again)
    l = peek('hlife')
    if lastlife is not None and l < lastlife: hurts[stage] = hurts.get(stage, 0) + lastlife - l; x, y = here(); q = min(ents(), key=lambda e: abs(e[1] - x) + abs(e[2] - y % H), default=(0, 0, 0, 0)); note('hurt by', q[0], 'state', q[3], 'off', (q[1] - x, q[2] - y % H), 'life', l, 'about', len(ents()))
    lastlife = l
def ents():
    """everybody in the picture"""
    do('until present 12'); cx, cy = peek('camx', 2), peek('camy', 2); v = []
    if peek('dung'):
        raw = [];
        for i in range(3): raw += peek('$%04X' % (0xD000 + 52 + 60 * i), 60)
        v = [raw[k:k + 10] for k in range(0, 180, 10)]
    else:
        a = peek('awake', 16)
        for i in range(0, 16, 2):
            if a[i + 1]: v.append(peek('$%02X%02X' % (a[i + 1], a[i]), 10))
    return [(q[0] & 127, q[1] | q[2] << 8, q[3] | q[4] << 8, q[9]) for q in v if q[0] & 127 and -8 < (q[1] | q[2] << 8) - cx < 136 and -4 < (q[3] | q[4] << 8) - cy < VR + 12]
past = []
def seen_late():
    """as it was a moment ago"""
    past.append((clock, ents())); past[:] = past[-12:]; o = [e for t, e in past if t <= clock - S['late']]; return o[-1] if o else []
def face(x, y, hx, hy): dx, dy = x - hx, (y - hy) * 1.5; return ('COMMA' if dx > 0 else 'M') if abs(dx) > abs(dy) else 'A' if dy > 0 else 'Q'
def swing(k):
    keys([k]); wait(4); B.keys([]); do('down SPACE'); wait(5); do('up SPACE'); look(10)
def fight():
    """-> whether it was busy with somebody"""
    e = seen_late(); x, y = here(); y -= H * peek('inside')
    ht = peek('hearttab', 5) if isinstance(peek('hearttab', 5), list) else [0] * 5; hx, hy = ht[1] | ht[2] << 8, ht[3] | ht[4] << 8          # a heart lies there: that is for us
    near = min((abs(q[1] - x) + 1.5 * abs(q[2] - y) for q in e), default=99)
    if ht[0] and peek('hlife') < peek('lifemax') and abs(hx - x) + 1.5 * abs(hy - y) < 60 and near > 24 and R.random() < .5 + S['eye'] / 2:
        keys([face(hx, hy, x, y)]); look(5); return True
    if not e: return False
    k, ex, ey, st = min(e, key=lambda q: abs(q[1] - x) + 1.5 * abs(q[2] - y)); d = abs(ex - x) + 1.5 * abs(ey - y)
    if d > 46: return False
    if peek('hlife') <= S['fear'] and R.random() < S['dodge'] or st in (1, 2) and k == 2 and R.random() < S['dodge']:       # away, or out of its way
        q = {'COMMA': 'M', 'M': 'COMMA', 'A': 'Q', 'Q': 'A'}[face(ex, ey, x, y)]; q = R.choice(['Q', 'A']) if q in ('M', 'COMMA') and st else q; keys([q]); look(12); return True
    if d < 26: swing(R.choice(['M', 'COMMA', 'A', 'Q']) if R.random() < S['miss'] else face(ex, ey, x, y)); return True
    keys([]) if R.random() < S['dodge'] else keys([face(ex, ey, x, y)]); look(6); return True
# ------------------------------------------------------------------------------------------- finding the way over what it has seen
def dist(free, goal, near=3):
    """steps to the goal (a mask, or a place) over what is free"""
    n = free.shape[1] + 2; f = np.zeros((free.shape[0] + 2, n), bool); f[1:-1, 1:-1] = free; f = f.ravel(); d = np.full(f.size, -1, np.int32); m = np.zeros((free.shape[0] + 2, n), bool)
    if isinstance(goal, tuple): u, v = goal[0] // 2 + 1, goal[1] + 1; m[max(0, v - near):v + near + 1, max(0, u - near):u + near + 1] = True
    else: m[1:-1, 1:-1] = goal
    at = np.flatnonzero(m.ravel() & f); k = 0
    while at.size: d[at] = k; f[at] = False; q = np.concatenate((at + 1, at - 1, at + n, at - n)); q = q[f[q]]; f[q] = False; at = np.unique(q); k += 1
    return d.reshape(-1, n)[1:-1, 1:-1]
def walk(free, goal, near=3, quick=False, stop=None, most=700):
    """there, fighting on the way.  -> 'there', 'no way', 'stuck', 'stop'"""
    d = dist(free(), goal, near); still = 0; last = None; busy = 0
    for t in range(most):
        x, y = here(); see(); u = x // 2; v = d[y, u] if y < d.shape[0] else -1
        if v == 0: B.keys([]); return 'there'
        if v < 0:
            o = [(yy, uu) for yy in range(max(0, y - 7), min(d.shape[0], y + 8)) for uu in range(max(0, u - 7), min(1024, u + 8)) if d[yy, uu] >= 0]
            if not o: B.keys([]); return 'no way'
            yy, uu = min(o, key=lambda p: abs(p[0] - y) + abs(p[1] - u)); keys(['A' if yy > y else 'Q' if yy < y else 'COMMA' if uu > u else 'M']); look(4); still += 1
            if still > 25: return 'stuck'
            continue
        if stop and stop(): B.keys([]); return 'stop'
        if not quick and busy < 40 and fight(): busy += 1; continue
        busy = max(0, busy - .2); n = min(14, int(v)); yy, uu = y, u; first = None; i = n
        for j in range(n):
            q = [(d[yy + a, uu + b], a, b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= yy + a < d.shape[0] and 0 <= uu + b < 1024 and d[yy + a, uu + b] >= 0]; m = min(q)[1:]; first = first or m
            if m != first: i = j; break
            yy += m[0]; uu += m[1]
        keys([B.KEY[(first[1], first[0])]]); look(2 * max(1, i - 2) if t % 5 else 2 + t % 7)
        still = still + 1 if (x, y) == last else 0; last = (x, y)
        if still > 12: B.keys([]); swing(R.choice(['M', 'COMMA', 'A', 'Q'])); keys([R.choice(['M', 'COMMA', 'A', 'Q'])]); look(14)
        if still > 40: B.keys([]); return 'stuck'
    B.keys([]); return 'stuck'
known = {}
def see():
    """what is in the picture now is known from now on"""
    a, g = peek('age'), peek('dung'); m = known.setdefault(('d', g) if g else a, np.zeros((H + 256, 1024), bool)); cx, cy = peek('camx', 2), peek('camy', 2) + H * peek('inside'); m[cy:cy + VR, cx // 2:cx // 2 + 64] = True; return m
def edge(free, m): u = ~m; q = np.zeros_like(u); q[1:] |= u[:-1]; q[:-1] |= u[1:]; q[:, 1:] |= u[:, :-1]; q[:, :-1] |= u[:, 1:]; return free & q

exec(open('tests/player_in.py', encoding='utf8').read()); exec(open('tests/player_out.py', encoding='utf8').read())
def at_guardian(n):
    """a trial of the fight alone: all before it is done, and it knows the way"""
    d = U.D[n - 1]; b = d['boss']; v = [0] * 4
    for i in range(len(U.flags(d))): v[i // 8] |= 128 >> i % 8
    for i in range(4): do('poke dbits+%d %d' % (4 * (n - 1) + i, v[i]))
    known['d', n] = np.ones((H + 256, 1024), bool); x = (n - 1) % 2 * 1024 + (b[0] + b[2]) * 8; do('until play.frame 20'); [do('poke %s %d' % kv) for kv in {'hx': x & 255, 'hx+1': x >> 8, 'hy': 72, 'hy+1': 0}.items()]; wait(10)
def main():
    global stage
    how = 'finished'
    try:
        if WHAT in ('land', 'late'): outdoors()
        else:
            for _ in range(4): tap('SPACE', 8); wait(50)
            n = int(WHAT[-1]); [do('poke %s %d' % kv) for kv in dict(quest=7, told=7, lifemax=5 + n, hlife=5 + n, ages=(0, 1, 1, 3, 3)[n - 1], notes=(1 << n - 1) - 1, goto=n).items()]; wait(150); WHAT[0] == 'b' and at_guardian(n); inside(n)
    except Over as e: how = str(e)
    note('END', how, 'falls', len(falls)); do('screen build/t/%s_end.png 3' % B.name)
    print(json.dumps(dict(skill=SKILL, seed=SEED, what=WHAT, how=how, minutes=round(clock / 3000, 1), falls=len(falls), where=falls, hurts=hurts, marks=T0, crash=peek('errors'))))
main()
