"""What is shown with real sound, and in which order: the opening, then round and round the title, how it began, pieces of the game and what they mean; the three endings; the sound test.
Pictures: tools/opening.py, tools/demo.npz (the game itself, filmed by tests/record.py).  Sound: tools/score.py, tools/speaker.py.  Shown by src/ov_show.asm.
py tools/show.py [NAME ...] -> build/show_NAME.wav as the speaker plays it, how shrill, how long
A unit is 2K: a picture of 55 rows; 32 bytes that belong to it (colours, bit 7; the last page of an ending, bit 6; which half of the line, bit 5; what the panel says: 0 the title, 1 the letters
that follow, 2 her numbers | 16 letters: the left half of the line with every other picture, the right half with the next); then 256 bytes of sound, those of the picture LEAD further on.
A byte holds the looks i, i + 256, i + 512 of a picture's 768, each 0 to 5"""
import numpy as np, os, sys, hashlib; from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import score as M, speaker as S
from speaker import LEAD, PER, FS
ROWS = 55
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?>"                                      # (as in build.py)
c32 = lambda s: s.center(32)
# ---- the round.  (which film, which music, what the panel says: from picture so and so on). '' : the title's own words
DEMOS = dict(keep=['run', 'climb', 'candle'], lesson=['guard'], turned=['ring', 'upside'], shapes=['moth', 'smoke', 'hound'], fights=['f_organist', 'f_cook', 'f_lastwaltz'], wings=['w%d' % i for i in range(8)])
ROUND = [
    ('intro', [(0, 'A HUNDRED YEARS, AND NO SOUND'), (150, 'A CASTLE WITHOUT A LORD'), (300, 'AND A BELL WITHOUT A RINGER'), (400, 'WHO RANG?'), (440, 'ALL THE WAY DOWN, IT IS HEARD'), (584, 'ILSE VARR HAS LAIN HERE LONG'), (690, 'LONG ENOUGH'), (740, 'THEY HEARD IT, TOO'), (932, 'RING IT ONCE MORE, AND ...'), (1012, ' ')]),
    ('title', [(0, '')]),
    ('story', None),
    ('title2', [(0, '')]),
    ('keep', [(0, 'TEN WINGS TO RUN THROUGH'), (120, 'LEDGES, CHAINS, AND WHO LIVES ON'), (240, 'PUT OUT THE FOURTEEN CANDLES')]),
    ('lesson', [(0, 'A LANCE? DUCK, AND IT GOES OVER'), (130, 'NOW IT IS HEAVY. STRIKE!')]),
    ('bell', [(0, 'THE CASTLE. SO MANY ROOMS'), (174, 'RING ITS BELL ...'), (250, '... AND IT ALL TURNS OVER')]),
    ('turned', [(0, 'WHAT WAS A CEILING'), (120, 'IS A FLOOR. WHO LIVES THERE?')]),
    ('title2', [(0, '')]),
    ('guardians', [(60 * i, s) for i, s in enumerate(['THE ORGANIST', 'THE ESCAPEMENT', 'THE LAST WALTZ', 'THE PROMPTER', "THE GARDENER'S WIFE", 'THE OSSUARY', 'THE DROWNED', 'THE COOK', 'THE GARGOYLE', 'THE LORD', 'THE PORTRAIT', 'THE INDEX'])]),
    ('fights', [(0, 'EACH OF THEM KEEPS A CANDLE'), (120, 'EACH OF THEM HAS A WEAK MOMENT'), (240, 'AND SHE HAS A SABRE')]),
    ('shapes', [(0, 'A MOTH, OVER ANY WALL'), (120, 'SMOKE, BETWEEN THE BARS'), (240, 'A HOUND, UNDER THE THORNS')]),
    ('wings', [(80 * i, s) for i, s in enumerate(['THE CLOCK TOWER', 'THE BALLROOM', 'THE THEATRE', 'THE GLASSHOUSE', 'THE CATACOMBS', 'THE CISTERN', 'THE KITCHENS', 'THE OUTER WALL'])])]
ENDS = [('out', 384), ('burn', 384), ('carry', 384)]                                        # how long the last page is (tools/endings.py, PAGE)
TITLE = c32('PRESS FIRE        O: SOUND'); MENU = ['   NEW GAME > CONTINUE O: SOUND ', ' > NEW GAME   CONTINUE O: SOUND ']; NUMBERS = 'LEVEL     THINGS    OF %d     %% '
from voices import WORDS as TESTS
def letters(s): assert len(s) == 32, s; return np.array([GL.index(c) for c in s], np.uint8)
def panel(n, w):
    """w: (picture, words; '' the title's own).  -> for each of n pictures what it says, which letters.  What was said is taken away, a letter a picture, before the next is written"""
    kind = np.ones(n, np.uint8); say = np.tile(letters(' ' * 32), (n, 1)); w = list(w)
    for (a, s), (b, _) in zip(w, w[1:] + [(n + 99, '')]):
        if s == '': kind[a:b] = 0; say[a:b] = letters(TITLE); continue
        h = c32(s); e = max(a, b - len(h.replace(' ', '')) - 5) if b < n else b; say[a:e] = letters(c32(s))
    return kind, say
def film(name):
    """-> pictures, colours (0, 1), noises; None if it has not been filmed yet"""
    o = np.load('build/opening.npz')
    if name in o: return o[name], o[name + '_css'], o[name + '_fx']
    if not os.path.exists('tools/demo.npz'): return None
    d = np.load('tools/demo.npz'); L = DEMOS[name]
    if any(k not in d for k in L): return None
    im, css, fx = (np.concatenate([d[k + z] for k in L]) for z in ('', '_css', '_fx')); n = len(im) // 3 * 3; return im[:n, :ROWS * 32], css[:n], fx[:n]
def sound(q):
    """-> a code for every look; made again only if its notes, or how they are played, have changed"""
    name, parts, cues, loop = q
    if os.environ.get('QUIET'): return np.ones(sum(m for _, m in parts) * PER, np.uint8)     # to try the program without waiting for the sound
    key = hashlib.md5(repr((parts, cues)).encode() + b''.join(open('tools/' + f, 'rb').read() for f in ('score.py', 'speaker.py') + (('voices.py',) if parts[0][0] == 'test' else ()))).hexdigest()[:12]; f = 'build/snd_%s_%s.npy' % (name, key)
    if not os.path.exists(f):
        for g in os.listdir('build'): g.startswith('snd_%s_' % name) and g.endswith('.npy') and os.remove('build/' + g)
        s = M.play(parts, cues); y = s.finish(); o = s.over; np.save(f, S.encode(y, s.finish(True), name)); print('      %-6s two at once too many: %.1f%% of the time, out of the tape socket %.1f%%; notes that found no voice: %d of %d' % (name, 100 * o, 100 * s.over, len(s.lost), len(s.ev)), flush=True)
    return np.load(f)
def halves(say):
    """which half of the line comes with each picture: the player writes a letter a picture, so first the left one, as long as that takes, then the right one, then in turns"""
    n = len(say); h = np.arange(n) & 1; old = np.full(32, 10)
    for i in range(n):
        if (say[i] != say[i - 1]).any() if i else True:
            d = say[i] != old; a, b = int(d[:16].sum()), int(d[16:].sum()); h[i:i + a + 1] = 0; h[i + a + 1:i + a + b + 2] = 1; old = say[i]
    return h
def units(img, css, last, kind, say, cod, loop):
    """loop: the picture its end goes on with (None: silence)"""
    n = len(img); c = cod.reshape(n, 3, 256).astype(int); assert c.max() < 6; on = [p if p < n else p - n + loop if loop is not None else -1 for p in range(LEAD, n + LEAD)]; c = np.stack([c[p] if p >= 0 else np.ones((3, 256), int) for p in on]); b = (c[:, 0] + 6 * c[:, 1] + 36 * c[:, 2]).astype(np.uint8)
    h = halves(say); i = np.zeros((n, 32), np.uint8); i[:, 0] = css.astype(np.uint8) << 7 | last.astype(np.uint8) << 6 | h.astype(np.uint8) << 5 | kind; i[:, 1:17] = np.where(h[:, None] == 1, say[:, 16:], say[:, :16]); return np.concatenate([img, i, b], 1).astype(np.uint8).tobytes()
def strips():
    """-> [(name, parts, cues, loop)], and for each: pictures, colours, last page, panel, loop"""
    import opening as OP; L = []; V = []; miss = [n for n, _ in ROUND if film(n) is None]; miss and print('NOT FILMED YET (py tests/record.py):', miss); im, css, cues, w, parts, at, a = [], [], [], [], [], {}, 0
    for n, q in ROUND:
        f = film(n)
        if f is None: continue
        at.setdefault(n, a); im.append(f[0]); css.append(f[1]); cues += [(a + i, int(k)) for i, k in enumerate(f[2]) if k]; w += [(a + i, s) for i, s in (q or [(0, ' ')] + OP.lines('prologue'))]; parts.append((n, len(f[2]))); a += len(f[2])
    im = np.concatenate(im); L.append(('round', parts, cues, at['title'])); V.append((im, np.concatenate(css), np.zeros(len(im), int), *panel(len(im), w), at['title']))
    for n, k in ENDS:
        im, css, fx = film(n); m = len(fx) - k; kind, say = panel(len(im), [(0, ' ')] + OP.lines(n)); page = OP.E3.ENDS3[n]; a = m; kind[a:] = 2; i = 0
        for j, s in enumerate(page): kind[a + j * 64:a + j * 64 + 64] = 1; say[a + j * 64:a + j * 64 + 64] = letters(c32(s))      # its two lines; her numbers; how one gets away
        z = len(im) - 64; kind[z:] = 1; say[z:] = letters(c32('SPACE: TITLE')); L.append((n, [(n, len(fx))], [(i, int(q)) for i, q in enumerate(fx) if q and i < m], m)); V.append((im, css, np.arange(len(im)) >= a, kind, say, a))
    im, css, fx = film('test'); L.append(('test', [('test', len(fx))], [], None)); V.append((im, css, np.zeros(len(im), int), *panel(len(im), TESTS), None)); return L, V, at
def everything():
    """-> all units; the strips as ov_show.asm knows them: from where, how many, where the end goes on, how many from there, what kind, its colours"""
    import subprocess; f = 'build/opening.npz'; new = lambda *q: not os.path.exists(f) or os.path.getmtime(f) < max(os.path.getmtime('tools/%s.py' % z) for z in q)
    if new('opening', 'reels', 'outside', 'pages', 'logo', 'voices'): subprocess.check_call([sys.executable, 'tools/opening.py'])
    else:                                                                                   # (only what is drawn there)
        few = ('out burn carry ' if new('endings', 'ray', 'keep3d', 'ilse3d', 'nave3d') else '') + ('intro title title2 story' if new('legend', 'ray', 'keep3d', 'ilse3d', 'nave3d') else '')
        if few: subprocess.check_call([sys.executable, 'tools/opening.py', *few.split()])
    L, V, at = strips()
    with Pool(4) as p: cod = p.map(sound, L, 1)
    o = b''; G = []; t = 0
    for q, v, c in zip(L, V, cod): n = len(v[0]); G.append((t, n, v[5])); o += units(*v[:5], c, v[5]); t += n
    n = G[0][1]; a = at['title']; T = dict(L[0][1]); R = [(0, n, a, n - a, 1, 0), (a, n - a, a, n - a, 1, 0), (0, T['intro'], 0, 0, 0, 0), (at['story'], T['story'], 0, 0, 0, 0)] + [(b, k, b + r, k - r, 2, 0) for b, k, r in G[1:4]] + [(G[4][0], G[4][1], 0, 0, 0, 0)]
    print('the show: opening %.0f s, a round of %.0f s, endings %s s; %.1f MB' % (a * .04, (n - a) * .04, ' '.join('%.0f' % (q[1] * .04) for q in R[4:7]), len(o) / 1e6)); return o, R
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); L, _, _ = strips()
    for q in L:
        if q[0] in (sys.argv[1:] or [z[0] for z in L]): sound(q)
