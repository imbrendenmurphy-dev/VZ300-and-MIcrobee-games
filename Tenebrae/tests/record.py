"""Films the game itself for the round at the title: somebody plays, and every picture the game shows is kept, with its noises.
py tests/record.py [piece ...] -> build/demo/PIECE.npz, build/t/demo.png to look at; when all are there: tools/demo.npz.  Then build again."""
import sys, os, re, random, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, castle as Q, fight as F
from concurrent.futures import ThreadPoolExecutor
S = bot.SYM; ENT = lambda i: '$%X' % (0xF000 + 11 * i)
class Reel:
    def __init__(s, nm, got=0, arm=0, level=5, warm=0, wing=Q.KEEP):
        s.nm = nm; s.z = z = bot.VZ(); z.begin(); z('poke arms 7'); z('poke arm %d' % arm); z('poke level %d' % level); z('poke got %d' % got); s.f = 'build/t/rec_%s.bin' % nm; s.im = []; s.css = []; s.fx = []; s.log = []; z('poke lifemax 12'); z('poke hlife 12'); z('poke tuneoff 1'); z('poke muson 0')
        if warm: z.turn(); z('poke got %d' % got)
        z.at(wing, warm)
    def take(s, ks=''):
        """one picture of the game with these keys"""
        z = s.z; z.hold(ks); z('watch sfxpri sfxpri'); a = z('until present 60'); z('watch off'); z('dump ' + s.f); d = open(s.f, 'rb').read(); a_ = d[S['bufat']] | d[S['bufat'] + 1] << 8; s.im.append(np.frombuffer(d[a_:a_ + 1792], np.uint8)); s.css.append(d[S['css']] > 0)
        s.fx.append(max([int(v, 16) for v in re.findall(r'write [0-9A-F]+=([0-9A-F]+)', a)] or [0])); z('until controls 60')
    def cut(s, a, n): return s.im[a:a + n], s.css[a:a + n], s.fx[a:a + n]
    def ents(s): d = s.z.peek('$F000', 253); return [d[i:i + 11] for i in range(0, 253, 11)]
    def near(s, far=44, high=16):
        """who stands in the way: how far off, on which side"""
        hx, hy = s.z.word('hx') + s.z.ox, s.z.word('hy') + s.z.oy; r = [((e[1] | e[2] << 8) - hx, (e[3] | e[4] << 8) - hy, e) for e in s.ents() if e[0]]; r = [q for q in r if abs(q[0]) < far and abs(q[1]) < high]; return min(r, key=lambda q: abs(q[0])) if r else None
    def only(s, *kinds): s.z('until controls 60'); [s.z('poke %s 0' % ENT(i)) for i, e in enumerate(s.ents()) if e[0] and e[0] not in kinds]
def run(r, n, way='R', leap=0, each=lambda: 0):
    """she runs, strikes whoever is there (but not for ever), leaps now and then; turns round where there is no way"""
    busy = 0; X = []
    for i in range(n):
        each(); q = r.near(34); x = r.z.word('hx'); X.append(x); busy = busy + 1 if q and busy >= 0 else min(0, busy + 1); stuck = len(X) > 12 and max(abs(x - v) for v in X[-12:]) < 5 and busy <= 0
        if busy > 18: busy = -34
        if stuck: way = 'L' if way == 'R' else 'R'; X = []
        k = way + 'F' * (i % 7 < 2) if q and busy > 0 else way + 'J' * (leap and i % leap < 8 or busy < -24)
        if q and busy > 0 and abs(q[0]) < 14: k = ('R' if q[0] > 0 else 'L') + 'F' * (i % 7 < 2)
        r.take(k)
    return r
# ---- the pieces
def run_(): r = Reel('run', level=9); r.z.put(150, 120); r.only(1, 2, 3); run(r, 120, leap=40); return r, 0, 120
def climb():
    r = Reel('climb'); r.z.put(60, 270); r.only(2)
    for i in range(130): r.take('U' if i < 74 else 'RJ' if i < 84 else 'R')
    return r, 6, 120
def candle():
    r = Reel('candle', level=9); r.z.at(4).put(42, 60); r.z('poke hinv 0')
    for i in range(150): r.take('R' if i % 14 < 2 and 20 < i < 80 and not r.z.peek('gnum')[0] else 'F' * (3 < i % 14 < 6 and i > 20))
    return r, 4, 120
def guard():
    """the lesson: under the lance, and up again"""
    r = Reel('guard', level=1); r.z.put(96 * 4 - 80, 120); r.only(7); r.z('poke $%X 40' % (0xF000 + 2 * 11 + 6)); m = 0
    for i in range(290):
        e = r.ents()[2]; d = (e[1] | e[2] << 8) - r.z.ox - r.z.word('hx'); s = e[9]; to = 'R' if d > 0 else 'L'
        if e[0] != 7: k = 'R' if m % 60 < 50 else ''; m += 1
        elif s < 2: k = to if abs(d) > 27 else ''
        elif s < 24: k = 'D'
        elif s < 46: k = to if abs(d) > 20 else 'F' * (i % 8 < 2)
        else: k = ''
        r.take(k)
    return r, 6, 270
def ring():
    r = Reel('ring'); r.z.put(590, 176); r.only(); r.z('poke hinv 0')
    for i in range(150):
        x = r.z.word('hx') if r.z.peek('warm')[0] == 0 else 999; r.take('R' if x < 632 else 'F' * (i % 12 < 2) if i < 60 else '')
    return r, 0, 120
def upside(): r = Reel('upside', level=9, warm=1); r.z.put(330, 360); r.only(1, 2, 3); run(r, 150, 'L', leap=30); return r, 0, 150
def moth():
    r = Reel('moth', got=3); r.z.put(700, 272); r.only(2)
    for i in range(130): r.z('poke dust 75'); m = r.z.peek('hmode')[0]; r.take(('R' if i < 8 else 'RJ' if m != 3 and i % 6 < 3 else 'R' + ('U' if i % 36 < 18 else 'D')))
    return r, 0, 120
def smoke():
    r = Reel('smoke', got=7); r.z('poke items_got+5 255'); r.z.put(118 * 4 - 80, 46 * 4); r.z.tap('F', 6, 30); r.z.put(118 * 4 - 80, 46 * 4); r.only()
    run(r, 130, leap=24, each=lambda: r.z('poke dust 75'))
    return r, 0, 120
def hound():
    r = Reel('hound', got=15, wing=Q.KEEP); r.z.put(440, 272); r.only(1, 2); r.take('D'); r.take('D'); r.take('DJ'); r.take('DJ'); r.take('')
    for i in range(130): q = r.near(40); r.take('R' + ('F' * (i % 6 < 3) if q else 'J' if i % 34 < 10 else ''))
    return r, 0, 120
def fight(who, arm):
    """tests/fight.py's way"""
    r = Reel('f_' + who, arm=arm, level=9); z = r.z; Y = F.SY[who]; rnd = random.Random(who); [z('poke %s 10' % n) for n in ()]
    if who == 'organist': z.put(600, 176); z.tap('U', 6, 60)
    else:
        k, x, y = dict(cook=(10, 658, 232), lastwaltz=(6, 842, 160))[who]; z.at(k).put(x, y); z('until controls 200')
        for i in range(4):
            z.step('R', 2); z.tap('F', 6, 20)
            if z.peek('gnum')[0]: break
        z('frames 60')
    z.ox = z.oy = 0; P = lambda n, k=1: z.peek('$%X' % Y[n], k)
    for i in range(60):
        z('frames 24')
        if P('now')[0] == 1: break
        z.tap('F', 4, 4)
    for n in range(330):
        hx, hy = z.word('hx'), z.word('hy'); B = z.peek('$6700', 29); box = [B[5 + 4 * i:9 + 4 * i] for i in range(min(5, B[0]))]; weak = B[1:5]; k = ''; danger = [b for b in box if b[0] - 14 < hx < b[2] + 14]; reach = z.peek('AR_X')[0]; z('poke hlife 12')
        if danger: b = danger[0]; k = 'J' if b[1] > 36 else ('L' if hx < (b[0] + b[2]) / 2 else 'R')
        elif weak[2]:
            m = (weak[0] + weak[2]) / 2; d = m - hx; k = 'R' if d > reach + 9 else 'L' if d < -reach - 9 else ''
            if not k: k = ('R' if d > 0 else 'L') if z.peek('hface')[0] != (d < 0) else ''; k += 'F' * (n % 3 == 0) + ('J' if weak[3] < 34 and n % 8 < 5 else '')
        r.take(k)
    hit = [sum(q in (3, 22, 9, 6) for q in r.fx[i:i + 120]) for i in range(len(r.fx) - 120)]; return r, int(np.argmax(hit)), 120            # where the most happens
W = [(2, 660, 232, 'R'), (6, 420, 264, 'R'), (4, 300, 272, 'R'), (7, 300, 264, 'R'), (9, 512, 272, 'L'), (8, 250, 216, 'R'), (10, 324, 360, 'R'), (0, 640, 184, 'R')]
def wing(i):
    k, x, y, way = W[i]; r = Reel('w%d' % i, got=3, arm=i % 3, level=9, wing=k); r.z('poke candles 8'); r.z.put(x, y)
    X = []; run(r, 200, way, 30, lambda: (r.log.append(r.z.word('hx')), r.z('poke hlife 12'), r.z('poke dust 75')))
    move = [abs(r.log[i + 79] - r.log[i]) + 25 * sum(f in (3, 4) for f in r.fx[i:i + 80]) - 60 * sum(f == 6 for f in r.fx[i:i + 80]) for i in range(120)]; return r, int(np.argmax(move)), 80
ALL = dict(run=run_, climb=climb, candle=candle, guard=guard, ring=ring, upside=upside, moth=moth, smoke=smoke, hound=hound, f_organist=lambda: fight('organist', 0), f_cook=lambda: fight('cook', 1), f_lastwaltz=lambda: fight('lastwaltz', 2), **{'w%d' % i: (lambda i=i: wing(i)) for i in range(8)})
def one(n):
    r, a, m = ALL[n](); e = r.z.peek('errors')[0]; r.z.p.kill(); im, css, fx = r.cut(a, m); assert len(im) == m, (n, len(im)); np.savez_compressed('build/demo/%s.npz' % n, im=np.stack(im), css=np.array(css, np.uint8), fx=np.array(fx, np.uint8)); os.remove(r.f); return '%-12s from picture %d, %d of them; noises %s; errors %d' % (n, a, m, sorted(set(fx)), e)
if __name__ == '__main__':
    from PIL import Image
    from paint import PAL
    os.makedirs('build/demo', exist_ok=True); L = sys.argv[1:] or list(ALL)
    with ThreadPoolExecutor(5) as p: [print(q, flush=True) for q in p.map(one, L)]
    s = Image.new('RGB', (6 * 262, len(L) * 172))
    for j, n in enumerate(L):
        d = np.load('build/demo/%s.npz' % n); o = d['im']
        for i in range(6): b = o[(len(o) - 1) * i // 5].reshape(56, 32); v = np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], -1).reshape(56, 128); s.paste(Image.fromarray(PAL[int(d['css'][(len(o) - 1) * i // 5])][v]).resize((256, 168), 0), (i * 262, j * 172))
    s.save('build/t/demo.png')
    if all(os.path.exists('build/demo/%s.npz' % n) for n in ALL):
        o = {}
        for n in ALL: d = np.load('build/demo/%s.npz' % n); o[n], o[n + '_css'], o[n + '_fx'] = d['im'], d['css'], d['fx']
        np.savez_compressed('tools/demo.npz', **o); print('tools/demo.npz: %d pictures' % sum(len(o[n]) for n in ALL))
