"""From coffin to coffin (since 1.7).  Plays on copies of the card in build/t/sd3*.   py tests/travel.py [part ..]"""
import sys, os, shutil, zipfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, castle as Q
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; O = menus.O; BD = []                                                         # as build.py writes them
for t in (0, 1):
    for k, w in sorted(Q.W.items(), key=lambda q: Q.slot(q[0], t)[::-1]):
        for i, (x, y) in enumerate(w.beds[t]): s = Q.slot(k, t); BD.append((s[1] * 4 + s[0] + 12 * t, 1 << i, s[0] * 1024 + x * 4, s[1] * 384 + y * 4, k, t))
WHERE = lambda z: (z.word('hx') + z.ox, z.word('hy') + z.oy, z.peek('warm')[0]); SHOWN = lambda z: z.peek('$%X' % O['wing'])[0] + 12 * z.peek('$%X' % O['shown'])[0]
def near(z, b): x, y, w = WHERE(z); return abs(x - b[2]) < 12 and abs(y - b[3]) < 3 and w == b[5]
def lie(z, b, d=-40):
    """she walks up to coffin b"""
    z.at(b[4], b[5]); z.put(b[2] - z.ox + d, b[3] - z.oy); menus.alone(z)
    for i in range(30):
        if z.peek('atbed')[0]: break
        z('poke hinv 9'); z.step('R' if d < 0 else 'L')
    z.step('', 60); return z.peek('atbed')[0]
def all_used(z): S = [0] * 24; [S.__setitem__(b[0], S[b[0]] | b[1]) for b in BD]; [z('poke slept+%d %d' % q) for q in enumerate(S)]
def fly(z, most=600, shots=''):
    """until she stands again -> (pictures, the farthest the view has jumped in one of them, castles seen)"""
    n = far = 0; was = None; W = set()
    while n < most:
        z('frames 2'); n += 1; c = z.word('camx'), z.word('camy'), z.peek('warm')[0]; W.add(c[2])
        if was and was[2] == c[2]: far = max(far, abs(c[0] - was[0]), abs(c[1] - was[1]))
        was = c
        if shots and n in (30, 45, 60): z.shot(shots + str(n))
        if n > 20 and not z.peek('rwv')[0] and z.peek('atbed')[0]: break
    z('frames 60'); return n, far, W
def begin(d=None, got=1): z = bot.VZ('sdlat 6000 500', 'joyif split', **({'d': d} if d else {})); z.begin(); z('poke got %d' % got); z('poke lifemax 12'); return z
A = next(b for b in BD if b[4] == Q.KEEP and b[5] == 0 and b[2] == 1024 + 184 * 4 and b[3] == 384 + 176); B = next(b for b in BD if b[4] == Q.TOMBS and b[5] == 0); C = next(b for b in BD if b[4] == Q.KITCHENS and b[5] == 1) if hasattr(Q, 'KITCHENS') else next(b for b in BD if b[4] == Q.FIRES and b[5] == 1)
def before():
    r = []; z = begin(got=0); r.append(ok(lie(z, A), 'she lies down')); lie(z, B); z.shot('tr_nosign'); z.tap('U', 5, 40); w = SHOWN(z); z.shot('tr_before'); z.tap('F', 6, 60); z.tap('J', 5, 60); r.append(ok(w == B[0] and near(z, B) and not z.peek('goes')[0], 'before the Organist is beaten: only the map')); z.p.kill(); return r
def there():
    r = []; z = begin(); lie(z, A); z.tap('U', 5, 40); w = SHOWN(z); z.tap('F', 6, 60); z.tap('J', 5, 60); r.append(ok(w == A[0] and near(z, A), 'only one used: only the map')); lie(z, B); z('poke hlife 3'); z.shot('tr_sign'); r.append(ok(z.peek('slept+%d' % A[0])[0] == A[1] and z.peek('slept+%d' % B[0])[0] == B[1], 'both are written down'))
    z.tap('U', 5, 40); z.shot('tr_choose'); r.append(ok(SHOWN(z) == A[0], 'the other one is offered')); z.tap('F', 5, 0); n, far, _ = fly(z, shots='tr_fly'); z.shot('tr_there'); r.append(ok(near(z, A) and 0 < far <= 48, 'she flies there: %.1f s and at %s; the view never jumps further than %d' % (n / 25, WHERE(z), far))); menus.alone(z)
    r.append(ok(z.peek('hlife')[0] == 12, 'and is whole again')); z.step('R', 30); r.append(ok(z.word('hx') + z.ox > A[2] + 40 and z.peek('hmode')[0] == 0, 'and can walk away')); z.goto(A[2] - z.ox); z.step('', 40); menus.alone(z)
    z.tap('U', 5, 40); z.tap('U', 5, 40); z.shot('tr_map'); r.append(ok(SHOWN(z) == A[0], 'up again: the map, where she is')); z.tap('J', 5, 60); r.append(ok(near(z, A), 'and back')); z.tap('U', 5, 40); z.tap('L', 5, 40); z.tap('F', 6, 60); r.append(ok(near(z, A), 'the one she lies in: she stays')); z('tap E 5'); z('frames 40'); w = SHOWN(z); z('tap E 5'); z('frames 60'); r.append(ok(w == A[0] and near(z, A), 'E: the map')); r.append(ok(not z.peek('errors')[0], 'no errors')); z.p.kill(); return r
def across():
    r = []; z = begin(); lie(z, A); z.turn(); lie(z, C)
    for i, (a, b) in enumerate(((C, A), (A, C))):
        z.tap('U', 5, 40); z.shot('tr_over%d' % i); w = SHOWN(z); z.tap('F', 5, 0); z('frames 90'); z.shot('tr_turn%d' % i); n, far, W = fly(z, 900); z.shot('tr_across%d' % i); r.append(ok(w == b[0] and near(z, b) and z.peek('css')[0] == 16 * b[5] and far <= 48, 'from the %s castle to the other: %.1f s, at %s, no jump over %d' % (('standing', 'turned')[a[5]], (n + 45) / 25, WHERE(z), far)))
    r.append(ok(not z.peek('errors')[0], 'no errors')); z.p.kill(); return r
def round_():
    r = []; z = begin(); lie(z, A); all_used(z); z.tap('U', 5, 40); W = []; i = BD.index(A)
    for n in range(len(BD)): W.append(SHOWN(z)); z.tap('R', 5, 24)
    r.append(ok(W == [BD[(i + 1 + n) % len(BD)][0] for n in range(len(BD))], 'right: all %d in turn, and round again' % len(BD))); V = []
    for n in range(4): z.tap('L', 5, 24); V.append(SHOWN(z))
    r.append(ok(V == [BD[(i - n) % len(BD)][0] for n in range(4)], 'left: the other way')); z.p.kill(); return r
def each(q):
    """to every coffin there is, by way of the game's own list"""
    r = []; z = begin(); at = A; lie(z, A); all_used(z)
    for b in BD[q::4]:
        if b is at: continue
        z.tap('U', 5, 30); k = (BD.index(b) - BD.index(at)) % len(BD) - 1; m = len(BD) - 1 - k
        for i in range(min(k, m + 1)): z.tap('R' if k <= m + 1 else 'L', 4, 14)
        z.tap('F', 5, 0); z('frames 60'); z.tap('F', 6, 0); n, _, _ = fly(z, 500); good = near(z, b) and z.peek('hmode')[0] == 0; r.append(ok(good, 'to %s, %s, %d %d' % (Q.NAMES[b[4]], ('standing', 'turned')[b[5]], b[2] % 1024, b[3] % 384) + ('' if good else ': at %s mode %d, bed %d' % (WHERE(z), z.peek('hmode')[0], z.peek('atbed')[0])))); at = b
        if not good: break
    r.append(ok(not z.peek('errors')[0], 'no errors')); z.p.kill(); return r
def saved():
    r = []; d = menus.card(31); z = begin(d); lie(z, A); lie(z, B); s = bytes(z.peek('slept', 24)); menus.off(z); z = menus.on_title(d); z.tap('F', 6, 100); r.append(ok(bytes(z.peek('slept', 24)) == s and sum(s), 'saved and gone on with: the coffins are remembered')); menus.off(z)
    if os.path.exists('build/v1.6/TENEBRAE-sd.zip'):                                         # a book of 1.6's, which knew nothing of it
        e = 'build/t/sd32'; os.makedirs(e, exist_ok=True); f = zipfile.ZipFile('build/v1.6/TENEBRAE-sd.zip'); [open(e + '/' + os.path.basename(n), 'wb').write(f.read(n)) for n in f.namelist() if n.endswith(('.VZ', '.DAT'))]; sh = open(e + '/TENEBRAE.DAT', 'rb').read(); q = menus.SAVES * 512
        b = bytearray(open(d + '/TENEBRAE.DAT', 'rb').read()); one = bytearray(b[q:q + 1024])
        for c in (0, 512):                                                                  # the same book, but shorter: 0 where the coffins would be
            at = c + 10 + bot.SYM['slept'] - bot.SYM['sv0']; one[at:at + 24] = bytes(24); lo = 0x17; hi = 0x5A
            for v in one[c:c + 510]: lo = (lo + v) & 255; hi = (hi + lo) & 255; hi = (hi << 1 | hi >> 7) & 255
            one[c + 510] = lo; one[c + 511] = hi
        b[q:q + 1024] = one; open(d + '/TENEBRAE.DAT', 'wb').write(b); z = menus.on_title(d); z.tap('F', 6, 160); s = z.peek('slept', 24); r.append(ok(z.peek('saved')[0] == 1 and near(z, B) and sum(s) == B[1], 'an older saved game goes on, and begins with the coffin she wakes at: %s' % [i for i, v in enumerate(s) if v])); menus.off(z)
    return r
if __name__ == '__main__':
    T = dict(before=before, there=there, across=across, round=round_, saved=saved, **{'each%d' % i: (lambda i=i: each(i)) for i in range(4)}); L = [n for n in T if len(sys.argv) < 2 or n in sys.argv or n[:4] in sys.argv]
    def run(n):
        try: return T[n]()
        except BaseException: import traceback; return ['WRONG  ' + traceback.format_exc()[-700:]]
    with ThreadPoolExecutor(7) as p:
        for n, r in zip(L, p.map(run, L)): print('== ' + n); print('\n'.join(r), flush=True)
