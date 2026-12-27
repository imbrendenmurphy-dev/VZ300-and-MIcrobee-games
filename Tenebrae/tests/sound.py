"""The music while she plays: every tune recorded where it belongs (build/t/m/NAME.wav), she running to and fro, alone (to be listened to) and among the creatures (NAME_crowd.wav), or fighting: how many of its notes and drums sound, how long a blip lasts, how near the beat it begins, how many pictures are on time.  And is it silent when T has turned the tune off?
Among many creatures pictures are late, tune or no tune, so there the beat may be a field off, and she may be knocked into the next wing.
py tests/sound.py [names]      (what it measures is HIBERNAUT's tests/sound.py; whether it sounds good only an ear can tell)"""
import sys, re, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools'); import bot, menus, tunes as T, wave, castle as Q; WHERE = {q[w]: (getattr(Q, k), w) for k, q in T.SONGS.items() for w in (0, 1)}
from concurrent.futures import ThreadPoolExecutor
os.makedirs('build/t/m', exist_ok=True); SYM = bot.SYM; BL = {l.split()[1]: int(l.split()[0], 16) for l in open('build/blip.sym') if len(l.split()) == 2}; SEQ = T.const()['T_STEPS']
def open_floor(k, w):
    """a long flat floor, far from the coffins (they save the game, which takes a quarter of a second), the ways out and the bell -> dots"""
    g = Q.W[k]; c = g.cells(w); H_ = Q.CH; no = [(x, y) for x, y in g.beds[w]] + ([(g.bell[0], g.bell[1 + w])] if g.bell else []) + [(x, y) for _, x, y in g.items[w]]
    for h in (26, 22, 18, 14, 10):
        s = [(abs(x - 128) + abs(y - 48), x, y) for y in range(12, H_ - 1) for x in range(44, 212) if (c[y, x - h:x + h] == 1).all() and (c[y - 9:y, x - h:x + h] == 0).all() and all(abs(x - a) > h + 6 or abs(y - b) > 12 for a, b in no)]
        if s: return [4 * v + d for v, d in zip(min(s)[1:], (36, 0))]      # (she goes left first)
NAMES = [n for n in T.NAMES if n not in ('vespers', 'prologue', 'morning', 'crowned', 'road')]      # (those are played by the films since 1.1: tests/show.py)
STORY = dict(vespers=0, prologue=1, morning=2, crowned=3, road=4)                            # the title, and which film
def one(q):
    n, crowd = q; f_ = n + ('_crowd' if crowd else '')
    if n == 'silent':
        z = bot.VZ(); z.begin(); z.at(5).put(120, 120); z('down T'); z('frames 10'); z('up T'); z('frames 6'); z('wav build/t/m/silent.wav'); z('frames 150'); z('wavend'); raw = wave.open('build/t/m/silent.wav'); d = np.frombuffer(raw.readframes(-1), np.int16); z.p.kill(); return [menus.ok(d.max() - d.min() < 200, 'the Keep, the tune turned off, standing still: silent, the wave moves by %d' % (int(d.max()) - int(d.min())))]
    k_, w = WHERE.get(n, (0, 0)); sp, o = T.steps(n); seq = T.data(n)[2][:-1]; z = bot.VZ(); story = n in STORY
    if n == 'prologue': z('poke saved 0'); z.tap('F', 4, 90)
    elif story and n != 'vespers':                                                           # an ending, from the test room; skipped, its last page plays on
        [z.tap(k, 4, 4) for k in 'LRLR']; z('tap E 5'); z('frames 40'); z.tap('L', 4, 8); z.tap('D', 4, 8); [z.tap('R', 4, 8) for _ in range(STORY[n])]; z.tap('F', 4, 80); z.tap('F', 4, 80)
    elif not story: z.begin(); w and z.turn()
    if story: z('until controls 200')
    elif n not in WHERE: z.at(2).put(776, 152); z('poke gnum %d' % ('toccata', 'fight', 'lastwaltz', 'prompter', 'gardener', 'ossuary', 'drowned', 'cook', 'gargoyle', 'lord', 'portrait', 'index').index(n)); z('poke goto 4'); z('frames 60'); z.tap('F', 4, 30)
    else: z.at(k_, w).put(*((560, 232) if n == 'tower' else (600, 352) if n == 'rewot' else (320, 136) if n == 'sbmot' else open_floor(k_, w)))
    if not crowd and n in WHERE: z('until controls 200'); [z('poke $%X 0' % (0xF000 + 11 * i)) for i in range(23)]      # nobody else there: to be listened to
    got = z.peek('musong')[0]
    for l in ('watch $%04X $%04X' % (SYM['blp'], SYM['blp']), 'watch $7807 $7807', 'tbusy $%04X $%04X' % (BL['blplay'], BL['out']), 'tmark nfields', 'wav build/t/m/%s.wav' % f_): z(l)
    k = 'L'; out = []
    for i in range(int(max(12, min(20, len(o) * sp / 50)) * 25 / 20)): z('poke hlife 6'); z.hold(k); out.append(z('frames 40')); k = 'R' if k == 'L' else 'L'
    z('until controls 200'); got = got if z.peek('musong')[0] == got else -1; z.shot('snd_' + f_); z('wavend'); st = z('tstats').splitlines()[0]; bz = [int(v) * .3985 for v in re.findall(r'p\d+:(\d+)%', z('tbusystats'))]
    ev = [(int(f) * 70680 + int(l) * 228 + int(t), int(a, 16), int(v, 16), pc) for a, v, pc, f, l, t in re.findall(r'write (\w+)=(\w+) pc=(\w+) .*?frame (\d+) line (\d+) t (\d+)', '\n'.join(out))]; at = []; k_ = None
    for x, a, v, pc in ev:                                                               # each step the player takes, by its place in the tune; then the blip: from when blp is emptied to the last time the speaker is set before the sync
        if a == 0x7807: k_ = v if pc >= '7800' else None
        elif a == SYM['blp'] and v & 127 and pc.startswith('78') and k_ is not None: at.append([k_, x, v, 0])
        elif a == SYM['blp'] and v == 0 and BL['blplay'] <= int(pc, 16) < 0x7900 and at and not at[-1][3] and x - at[-1][1] < 3 * 70680: at[-1][3] = x
        elif a == SYM['blp'] and v == 0 and int(pc, 16) < 0x7800 and at and not at[-1][3]: at[-1][3] = -1      # an effect sounds: the tune is quiet meanwhile, as it should be
    idx = [(k - (SEQ & 255) - 1) % 256 for k, *_ in at]; run = 0; prev = None; tm = []
    for i, (_, x, v, p) in zip(idx, at): run += (i - prev) % len(seq) if prev is not None else 0; prev = i; tm.append((run, x, v, p))
    some = [t for t in tm if t[2] & 127 and t[3] >= 0]; gave = sum(t[3] < 0 for t in tm); h = [t for t in some if t[3]]; dev = np.array([(b[3] - a[3]) - (b[0] - a[0]) * sp * 70680 for a, b in zip(h, h[1:])]) / 3546.9; pc = 100 * len(h) / max(1, len(some)); q = np.percentile(np.abs(dev), (50, 90)); z('until controls 200'); e = z.peek('errors')[0]; z.p.kill()      # (between two pictures: while she is drawn, her poses lie where these are)
    return [menus.ok((got == T.NAMES.index(n) + 1 or crowd) and pc > 85 and q[0] < (25 if crowd else 8) and not e, '%-7s %-5s tune %d; %3.0f%% of %d notes and drums played, %d more gave way to an effect; from one to the next: half within %2.0f ms of the beat, nine in ten within %2.0f; a blip lasts %.0f ms as a rule, one in ten over %.0f; %s errors %d' % (n, 'crowd' if crowd else 'alone', got, pc, len(some), gave, *q, bz[0], bz[2], st, e))]
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as p: [print('\n'.join(r), flush=True) for r in p.map(one, [(n, c) for n in sys.argv[1:] or ['silent', *NAMES] for c in ((0, 1) if n in WHERE else (0,))])]
