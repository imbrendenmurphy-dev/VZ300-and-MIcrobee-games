"""The guardians, fought with each weapon by somebody of middling skill, and by somebody who just stands there.   py tests/fight.py [seed] [organist | escapement | lastwaltz | prompter | gardener | ossuary | drowned | cook | gargoyle | lord | portrait | index]"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot
from concurrent.futures import ThreadPoolExecutor
SEED = sys.argv[1] if len(sys.argv) > 1 else '1'; WHO = sys.argv[2:] or ['organist', 'escapement', 'lastwaltz', 'prompter', 'gardener', 'ossuary', 'drowned', 'cook', 'gargoyle', 'lord', 'portrait', 'index']; NAMES = dict(organist=('awake', 'idle', 'hurt', 'dead', 'slam', 'sweep', 'chords', 'notes', 'bite'), escapement=('awake', 'idle', 'hurt', 'dead', 'pendulum', 'stabs', 'wheels', 'weights', 'saw'), lastwaltz=('awake', 'idle', 'hurt', 'dead', 'whirl', 'fans', 'lustres', 'guests', 'rapier'), prompter=('awake', 'idle', 'hurt', 'dead', 'hook', 'storm', 'curtain', 'double', 'lunge'), gardener=('awake', 'idle', 'hurt', 'dead', 'prune', 'pour', 'sow', 'jar', 'petals'), ossuary=('awake', 'idle', 'hurt', 'dead', 'serpent', 'wave', 'walls', 'club', 'bounce'), drowned=('awake', 'idle', 'hurt', 'dead', 'anchor', 'wave', 'bell', 'flood', 'swallow'), cook=('awake', 'idle', 'hurt', 'dead', 'chop', 'flambe', 'plates', 'fat', 'pot'), gargoyle=('awake', 'idle', 'hurt', 'dead', 'spout', 'swoop', 'gale', 'storm', 'stone'), lord=('awake', 'idle', 'hurt', 'dead', 'gaze', 'sword', 'bell', 'dark', 'points'), portrait=('awake', 'idle', 'hurt', 'dead', 'reach', 'brush', 'swing', 'waves', 'drips'), index=('awake', 'idle', 'hurt', 'dead', 'drawers', 'finger', 'cards', 'stamp', 'rain'))
SY = {w: {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_%s.sym' % w) if len(l.split()) == 2} for w in NAMES}
def one(q):
    who, arm, lvl, how = q; S = SY[who]; nm = NAMES[who]; r = random.Random('%s %d %d' % (SEED, arm, lvl)); z = bot.VZ(); z.begin(); z('poke arms 7'); z('poke arm %d' % arm); z('poke level %d' % lvl); lvl > 4 and [z('poke %s 10' % q) for q in ('hlife', 'lifemax')]; z('poke goto 3'); z('frames 20')
    if who == 'organist': z.put(600, 176); z.tap('U', 6, 60)
    else:                                                                                # its candle: struck, from the ledge it stands on
        k, x, y = dict(escapement=(2, 762, 152), lastwaltz=(6, 842, 160), prompter=(4, 42, 60), gardener=(7, 886, 88), ossuary=(9, 498, 272), drowned=(8, 506, 360), cook=(10, 658, 232), gargoyle=(0, 706, 108), lord=(1, 810, 352), portrait=(5, 220, 76), index=(5, 628, 184))[who]; w = int(who in ('lord', 'index')); w and z.turn(); z.at(k, w).put(x, y); z('poke hinv 90')
        for i in range(4):
            z.step('R', 2); z.tap('F', 6, 20)
            if z.peek('gnum')[0]: break
        z('frames 60')
    z.ox = z.oy = 0; P = lambda n, k=1: z.peek('$%X' % S[n], k)
    for i in range(60):
        z('frames 24')
        if P('now')[0] == 1: break
        z.tap('F', 4, 4)
    z('tmark nfields'); n = 0; life = [z.peek('hlife')[0]]; seen = set(); hits = 0
    while n < 1500:
        now = P('now')[0]; seen.add(nm[now] if now < 9 else now); cn = P('cn')[0]; hx, hy = z.word('hx'), z.word('hy'); B = z.peek('$6700', 29); box = [B[5 + 4 * i:9 + 4 * i] for i in range(min(5, B[0]))]; weak = B[1:5]; k = ''
        if how:
            danger = [b for b in box if b[0] - 14 < hx < b[2] + 14]; reach = z.peek('AR_X')[0]
            if danger: b = danger[0]; k = 'J' if b[1] > 36 else ('L' if hx < (b[0] + b[2]) / 2 else 'R')
            elif weak[2]:
                m = (weak[0] + weak[2]) / 2; d = m - hx; k = 'R' if d > reach + 9 else 'L' if d < -reach - 9 else ''
                if not k: k = ('R' if d > 0 else 'L') if z.peek('hface')[0] != (d < 0) else ''; k += 'F' * (n % 3 == 0) + ('J' if weak[3] < 34 and n % 8 < 5 else '')
            if r.random() < .12: k = ''
        z.step(k, 2); n += 1
        l = z.peek('hlife')[0]; l != life[-1] and life.append(l)
        if now == 3 and cn < 40 or l == 0: break
        if n % 150 == 100: z.shot('f_%s%d%d_%d' % (who[:2], arm, lvl, n))
    won = P('now')[0] == 3 and l > 0; st = z('tstats').splitlines()[0]
    if won:
        z('until message 900'); z('frames 20'); z.shot('f_won%s%d' % (who[:2], arm)); z.tap('F', 6, 60); z('until play.frame 400'); z('frames 20'); z.shot('f_back%s%d' % (who[:2], arm)); z.tap('J', 10, 2); a = z.word('hy'); z.tap('J', 6, 4); b = z.word('hy')
    z.at(dict(organist=5, escapement=2, lastwaltz=6, prompter=4, gardener=7, ossuary=9, drowned=8, cook=10, gargoyle=0, lord=1, portrait=5, index=5)[who], int(who in ('lord', 'index'))); e = z.peek('errors')[0]; again = won and (z.word('hx') < -99 or z.peek('musong')[0] > (11 if who not in ('lord', 'index') else 99) or who != 'organist' and z.peek('items_got+%d' % ((12 if who in ('lord', 'index') else 0) + dict(escapement=2, lastwaltz=6, prompter=4, gardener=7, ossuary=9, drowned=8, cook=10, gargoyle=0, lord=1).get(who, 5)))[0] != (64 if who in ('portrait', 'index') else 1)); o = ('WRONG: not back in the castle, or another thing taken: ' if again else '') + who[:4] + ' weapon %d level %d %-5s: %s after %.0f s, life %s, his %d, power %s, candles %d, tune %d, errors %d, ignored %s, castle again: hx %d hy %d mode %d; %s; seen %s' % (arm, lvl + 1, 'plays' if how else 'waits', 'WON' if won else 'lost' if l == 0 else 'STILL AT IT', n / 25, life, P('hp')[0], z.peek('got'), z.peek('candles')[0], z.peek('musong')[0], e, z('sdhits').strip().split()[-1], z.word('hx'), z.word('hy'), z.peek('hmode')[0], st, ' '.join(sorted(map(str, seen)))); z.p.kill(); return o
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as p:
        for o in p.map(one, [(w, *q) for w in WHO for q in (((0, 5, 1), (1, 5, 1), (2, 5, 1), (0, 7, 1)) if w == 'lord' else ()) + ((0, 0, 1), (1, 1, 1), (2, 1, 1), (0, 3, 1), (0, 0, 0))]): print(o, flush=True)
