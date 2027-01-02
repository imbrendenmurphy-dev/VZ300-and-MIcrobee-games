"""Who and what comes when, mile by mile.  Clips are named as in the miles' SEGS; '1' '2' '3' are the forms of the one at the end, 'x' its death.
waves: (picture, kind 1 or 2, y wished for, path, how many, how far apart); bigs: (from, to, y, sway); pods: (picture, 1 weapon 2 hull 3 sonar, y); says: {picture: sound or tune}"""
import mile1, mile2, mile3, mile4, mile5, mile6, more1, more2, more3, more4, more5, more6, reel, tall1, tall3, tall5, tall6, film as F
import numpy as np
from paint import smooth
MODS = [mile1, mile2, mile3, mile4, mile5, mile6]
DARKS = ('d',); FAR_ = (more1, more2, more3, more4, more5, more6)
for m, M in enumerate(MODS): M.MORE = FAR_[m]; M.SEGS = reel.SEGS[m]
FLEN = [{c: q[-1] for q in M.SEGS for c in (q[1:-1] if q[0] in ('fork', 'dark') else q[:1])} for M in MODS]     # each film's pictures
BEFORE = [{L[k - 1][1] if L[k - 1][0] == 'dark' else L[k - 1][0] for k in range(1, len(L)) if L[k][0] == 'fork'} for L in reel.FLOW]     # the films that end at a fork
# the big ones: (from picture, to, y, sway)
BIGS = [dict(h=[(90, 214, 52, 22)]), dict(a=[(300, 450, 54, 24)], i=[(200, 350, 60, 14)]), dict(e=[(200, 350, 52, 22)]), dict(a=[(320, 470, 54, 24)], h=[(300, 450, 50, 24)]), dict(a=[(400, 550, 54, 22)], h=[(270, 420, 54, 20)]), dict(a=[(310, 454, 42, 14)], h=[(200, 350, 54, 22)], i=[(230, 380, 54, 18)])]
def pairs(m):
    """film -> which of the mile's quick ones and of its slow ones swim there (foes.QUICK, SLOW).  From scene to scene one of the two changes, the one whose turn it is"""
    q = [0, 0]; out = {}
    for k, seg in enumerate(MODS[m].SEGS):
        if k and seg[0] != 'b': i = (k + 1) % 2; q[i] = (q[i] + 1) % 4
        for c in (seg[1:-1] if seg[0] in ('fork', 'dark') else seg[:1]): out[c] = tuple(q); out[c + '+'] = tuple(q)
    return out
WHO = [pairs(m) for m in range(6)]
# How they come: (pictures after the first, 1 quick or 2 slow, higher or lower than the first, path).  Paths: script.PATHS
FORMS = dict(line=[(i * 13, 1, 0, 1) for i in range(4)], stairs=[(i * 11, 1, i * 8, 0) for i in range(4)], vee=[(0, 1, 0, 0), (9, 1, -10, 0), (9, 1, 10, 0), (18, 1, -20, 0), (18, 1, 20, 0)], pincer=[(0, 1, -14, 10), (0, 1, 14, 11), (16, 1, -14, 10), (16, 1, 14, 11)], weave=[(i * 12, 1, 0, 2 + 6 * (i % 2)) for i in range(5)],
    dive=[(i * 14, 1, 0, 10) for i in range(3)], climb=[(i * 14, 1, 0, 11) for i in range(3)], loop=[(i * 13, 1, 0, 12) for i in range(4)], under=[(i * 13, 1, 0, 13) for i in range(4)], pair=[(0, 1, -9, 7), (0, 1, 9, 7), (24, 1, -9, 7), (24, 1, 9, 7)], zig=[(i * 16, 1, 0, 14) for i in range(3)], cross=[(0, 1, -12, 9), (4, 1, 12, 3), (20, 1, -12, 9), (24, 1, 12, 3)],
    lone=[(0, 2, 0, 7)], two=[(0, 2, -11, 7), (22, 2, 11, 7)], guard=[(0, 1, -11, 0), (0, 1, 11, 0), (12, 2, 0, 7), (30, 1, -11, 0), (30, 1, 11, 0)], sink=[(0, 2, 0, 15), (30, 2, 0, 15)], gate=[(0, 2, -14, 0), (0, 2, 14, 0), (26, 1, 0, 1)], swarm=[(0, 1, 0, 1), (8, 1, -9, 8), (15, 1, 7, 1), (22, 1, -4, 8), (30, 1, 5, 1), (37, 1, -8, 8)], one=[(0, 1, 0, 1)])
EASY = 'line lone stairs pair dive loop climb two weave under'.split(); MORE = EASY + 'vee pincer guard zig sink cross'.split(); ALL = MORE + 'gate swarm guard vee'.split(); POOL = [EASY + ['vee', 'pincer'], MORE, MORE, ALL, ALL, ALL]
REST = (32, 28, 25, 22, 20, 18); MOST = (5, 5, 5, 5, 5, 5)                                   # pictures of quiet after the last one of a wave has come; and never more than so many there at once
# (1 the gun, 2 the hull, 3 the sonar, 4 the little one, 5 the bubble, 6 rapid fire)
PODS = [dict(a=[(250, 1, 66)], e=[(260, 2, 84)], m=[(200, 4, 40)], n=[(200, 4, 72)], t=[(300, 5, 60), (680, 1, 56)], h=[(20, 2, 50)], b=[(10, 3, 84)]),
        dict(a=[(180, 1, 40)], u=[(220, 6, 50)], l=[(220, 6, 56)], e=[(200, 2, 78)], d=[(200, 4, 56)], h=[(200, 5, 56)], i=[(100, 3, 76)], b=[(10, 2, 84)]),
        dict(a=[(180, 4, 32)], f=[(330, 1, 56)], u=[(200, 5, 70)], l=[(200, 5, 40)], e=[(110, 2, 30)], h=[(200, 6, 56)], i=[(180, 2, 80)], b=[(10, 3, 84)]),
        dict(a=[(180, 6, 40)], u=[(200, 2, 30)], l=[(200, 2, 56)], e=[(250, 4, 56)], h=[(150, 5, 56)], i=[(200, 1, 80)], b=[(20, 2, 80)]),
        dict(a=[(180, 1, 56)], d=[(200, 5, 56)], u=[(200, 6, 56)], l=[(200, 6, 70)], e=[(220, 2, 70)], h=[(140, 4, 56)], i=[(200, 2, 30)], b=[(20, 3, 84)]),
        dict(a=[(180, 4, 44)], u=[(200, 6, 56)], l=[(200, 6, 56)], h=[(100, 3, 60)], g=[(150, 2, 56)], i=[(120, 1, 56)], e=[(200, 5, 56)], b=[(20, 2, 80)])]
for m_, q_ in ((1, 6), (4, 2)): PODS[m_]['w'] = [(14, 1, 24), (82, 4, 14), (150, 5, 32), (218, q_, 18), (286, 3, 30)]                          # on the whales' road
# what is hidden: (picture, what, y).  1 to 6 a pod, 7 the mile's lost lantern (it shows when a shot or the sonar finds it; a glint and a chime tell of it), 8 a way into the whales' road (road.py)
HIDE = [dict(e=[(390, 6, 14)], n=[(330, 7, 90)], t=[(820, 5, 44)]), dict(u=[(340, 1, 80)], l=[(340, 7, 20)], h=[(50, 8, 20)]), dict(a=[(330, 5, 84)], u=[(320, 7, 84)], h=[(90, 4, 40)]),
        dict(u=[(330, 7, 16)], e=[(400, 1, 84)], i=[(330, 3, 20)]), dict(a=[(290, 6, 20)], l=[(330, 7, 16)], e=[(60, 8, 24)]), dict(l=[(330, 7, 40)], h=[(30, 5, 84)], e=[(290, 1, 40)])]
FIRES = [{}] * 5 + [dict(e=lambda t: tall6.shots(reel.step(5, 'e', t)) if t % 2 == 0 else [])]
HPS = [(30, 34), (36, 42), (42, 46), (40, 24), (40, 46, 50), (48, 52, 56)]; BIGHP = [8, 10, 12, 13, 14, 16]
TRAINS = (64, 132, 200, 262); X1 = more1.CLIPS; SECOND = [('e', 'rails'), ('e', 'moored'), ('e', 'ash'), ('e', 'lamps'), ('e', 'line'), ('h', 'drift')]
def far(m, c, t):
    """cue, for the later scenes: what is heard is what can be seen"""
    s, k = 0, 0; u = SECOND[m][1] if (c, t) == (SECOND[m][0], 0) else 0; seen = lambda x: 0 <= x < 128
    if m == 0:
        if c == 'e': s = 'BEAT' if any(t - a in (-20, -8) for a in TRAINS) else 'SNAP' if any(t == a + 2 for a in TRAINS) else 0; k = any(2 <= t - a < 10 for a in TRAINS)
        if c == 'm': s = 'GLANCE' if t % 42 == 20 else 0
        if c == 'n': s = 'SNAP' if any((t + p) % tall1.FALLS == 14 and seen(x - 2 * t) for x, p in tall1.FALL) else 0
    if m == 2:
        if c == 'e': s = 'SPIT' if any((t + p) % 66 == 21 and seen(x - 2 * t) for x, p, _ in tall3.GEY) else 0
        if c == 'i': f = lambda q, p: smooth(.35, .95, .5 + .5 * np.sin(q * .06 + p)); k = any(f(t - j, p) == 0 < f(t - j - 1, p) and seen(x - 2 * t) for x, p in tall3.LEGS for j in (0, 1, 2)); s = 'SNAP' if any(f(t, p) == 0 < f(t - 1, p) and seen(x - 2 * t) for x, p in tall3.LEGS) else 0
    if m == 4:
        if c == 'h': s = 'SPIT' if any((t + p) % 72 == 27 and seen(x - 2 * t) for x, _, p, _h in tall5.JETS) else 0
        if c == 'i': s = 'GLANCE' if any(abs(np.sin(t * v + p)) > .985 >= abs(np.sin((t - 1) * v + p)) and seen(x - 2 * t) for x, p, _, v in tall5.SAWS) else 0
    return s, int(k), u
def cue(m, c, i):
    """-> sound, shake, of picture i of a film"""
    if c == 'w': return ('SONG' if i in (12, 200) else 0), 0
    if c == 'x': return scue(m, c, i)[:2]
    p = i / 2 if c in '123' else reel.step(m, c, i); s, k, _ = scue(m, c, int(np.floor(p))); return s if p % 1 == 0 else 0, k
def scue(m, c, t):
    """-> sound, shake, tune"""
    M = MODS[m]; s, k, u = 0, 0, 0
    if m == 0:
        if c == 't' and tall1.G0 + tall1.SQ <= t < tall1.A0 + 16:                          # out, by the only way there is
            q = t - tall1.A0; return 'PFFT' if q == 0 else 'GONE' if q == 14 else 'BEAT' if q < -8 and q % (16 if q < -50 else 10) == 0 else 0, -20 <= q < 12, 0
        if c in M.CUT:
            i = t + M.CUT[c][0]; u = {0: 'sail', 360: 'sail', F.GUT: 'gut', F.ABYSS: 'calm', F.ENTER + 10: 'lantern'}.get(i, 0)
            if i in (F.ENTER - 38, F.ENTER - 10): s = 'WARN'
            if i in (F.GUT - 6, F.ENTER + 100): s = 'SNAP'
            k = F.GUT - 6 <= i < F.GUT + 6
        elif c in X1: s, k, u = far(m, c, t)
        elif c in '12': s = 'SNAP' if t in (108, 147) else 0; k = 147 <= t < 154
        else: s = 'BOOM' if t in (0, 13, 28, 43, 60, 74, 90) else 0; k = t < 90 and t % 15 < 7; u = 'calm' if t == 92 else 0
        return s, k, u
    if c in M.MORE.CLIPS: return far(m, c, t)
    n = dict(M.LENS)
    if c == 'b':
        e = reel.WIN[m]['b'][1] - 200
        if t in (54, 78, 102): s = 'WARN'
        if t == 50: u = 'last' if m == 5 else 'lantern'
        k = 150 + e <= t < 166 + e; s = 'BOOM' if t == 150 + e else s
    if c == 'x':
        d = M.DEATH - 80; s = 'BOOM' if t < d - 10 and t % 14 == 0 else 0; k = t < d and t % 15 < 7; u = 'calm' if t == d + 4 else 0
    if m == 1:
        if c == 'l': s = 'SNAP' if t % 70 == 34 else 0; k = t % 70 in (34, 35, 36)
        if c in '12': s = 'SNAP' if t in (58, 98, 132, 164) else 0
    if m == 2:
        if c == 'l': s = 'SPIT' if any((t + p) % 70 == 1 and 0 <= x - 2 * t < 128 for x, p in tall3.LEAP) else 0
        if c == 'a' and t == 330: s = 'WARN'
        if c in '12': s = 'SNAP' if t in (102, 156) else 'BEAT' if t in (56, 126) else 0; k = 128 <= t < 136
    if m == 4:
        if c == 'u':                                                                       # each ram's blow, if it can be seen
            for x, up, ph in tall5.RAMS:
                if (t + ph) % 84 == 42 and 0 <= x - 2 * t < 128: s, k = 'SNAP', 1
        if c in '123': s = 'SNAP' if t in (96, 160) else s; k = 118 <= t < 130
    if m == 5:
        if c in '123': s = 'SNAP' if t in (98, 162) else s
        if c == 'x' and t == 112: s = 'START'
    return s, k, u
def bossev(m, ph, t):
    """what the one at the end sends out: 4 aimed, 5 in one of eight directions, 1 one of its small ones"""
    e = []; M = MODS[m]; at = lambda x, y, *d: [(5, int(x), int(y), v) for v in d]; aim = lambda x, y: [(4, int(x), int(y), 0)]; small = lambda y, w=1: [(1, None, y, w)]
    if m == 0:
        cx, cy, jaw, l = F.pose(t); mx, my = cx - 26, cy + 7
        if ph == 1:
            if t in (18, 30, 42, 172, 184): e = aim(l[0] - 2, l[1])
            if t in (78, 92): e = at(mx, my, 0, 1, 3)
        else:
            if t in (76, 88): e = at(mx, my, 0, 1, 2, 3)
            if t == 140: e = at(mx, my, 1, 2, 3)
            if t in (8, 18, 28, 164, 174): e = small(5 if t < 100 else 40)
    if m == 1:
        cx, cy, reach, grab = M.pose(t)
        if ph == 1:
            if t in (12, 24, 174, 186): e = aim(cx - 14, cy - 12)
            if t in (66, 84): e = at(cx - 18, cy + 5, 0, 1, 3)
            if t in (130, 142): e = aim(cx - 18, cy + 4)
        else:
            if t in (62, 78, 92): e = at(cx - 20, cy + 5, 0, 1, 2 if t == 78 else 3)
            if t in (126, 146): e = at(cx - 20, cy + 5, 2, 3, 4)
            if t in (10, 18, 26, 170, 178): e = small(8 if t < 100 else 38)
    if m == 2:
        cx, cy, jaw, gl = M.pose(t)
        if ph == 1:
            if t in (50, 60, 70, 80, 90): e = aim(cx - 8, cy)
            if t in (120, 138): e = at(cx - 8, cy, 0, 1, 3)
        else:
            if t in (56, 74, 90): e = at(cx - 8, cy, 0, 1, 3)
            if t in (118, 134): e = at(cx - 8, cy, 2, 3, 4)
            if t in (6, 14, 22, 166, 174): e = small(6 if t < 100 else 40, 1)
    if m == 3:
        cx, cy, w = M.pose(t)
        if ph == 1:
            if t % 40 == 20: e = at(cx - 34, cy, 0, 1, 3)
            if t % 40 == 0: e = aim(cx - 34, cy - 4)
        else:
            if t in (42, 58, 74, 124, 138): e = at(cx - 12, cy, *((0, 1, 3) if t % 4 == 2 else (2, 3, 4)))
            if t in (4, 11, 18, 100, 107): e = small(8 if t < 50 else 36, 2)
    if m == 4:
        cx, cy, w = M.pose(t)
        if ph == 1:
            if t in (52, 66, 80): e = at(cx - 14, cy + 3, 0, 1, 3)
            if t in (10, 110, 170): e = aim(cx - 6, cy - 9)
        elif ph == 2:
            if t in (48, 62, 76, 126, 142): e = at(cx - 14, cy + 3, 0, 1, 2 if t % 4 == 0 else 3)
            if t in (10, 22, 170, 182): e = aim(cx - 6, cy - 9)
        else:
            if t in (48, 60, 72, 84, 128, 144, 184): e = at(cx - 14, cy + 3, *((0, 1, 3) if t % 8 == 0 else (2, 3, 4)))
            if t in (4, 11, 18, 100, 107): e = small(8 if t < 50 else 38, 1)
    if m == 5:
        cx, cy, w, near = M.pose(t)
        if ph == 1:
            if t in (46, 58, 70, 82): e = aim(cx - 22, cy)
            if t in (128, 146): e = at(cx - 22, cy, 0, 1, 3)
            if t in (6, 13, 20): e = small(6, 2)
        elif ph == 2:
            if t in (48, 64, 80): e = at(cx - 22, cy, 0, 1, 3)
            if t in (56, 72, 128, 144): e = at(cx - 22, cy, 2, 4)
            if t in (4, 11, 18, 104, 111): e = small(8 if t < 50 else 38, 2)
        else:
            if t in (46, 60, 74, 88, 128, 142, 186): e = at(cx - 22, cy, *((0, 1, 3) if t % 4 == 2 else (2, 0, 1, 4)))
            if t in (2, 9, 16, 102, 109, 170): e = small(8 if t < 50 else 40, 2)
    return e
for m, M in enumerate(MODS):
    L = []; M.DEATH = (M.DEATH + 7) // 8 * 8
    for q in M.SEGS: L += [(q[1], q[3]), (q[2], q[3])] if q[0] == 'fork' else [(q[1], q[2]), (q[1] + '+', q[2])] if q[0] == 'dark' else [q]
    M.LENS = L + [(str(i + 1), 400) for i in range(M.PHASES)] + [('x', M.DEATH)]
    assert all(n % 8 == 0 for _, n in M.LENS), m
