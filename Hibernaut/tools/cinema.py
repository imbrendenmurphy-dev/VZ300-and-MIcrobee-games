"""The films off the card: 128 x 64, 25 pictures a second.    py tools/cinema.py [film ...]  -> build/films/NAME.npz (v: pictures, c: a colour set for each row), build/cine_NAME.png
A scene: what (a scene of tools/Film.cs, a piece of real play from tools/footage.py, or a function here), pictures (always whole half bars: 24), who says it, the words, when they begin.  tools/filmscore.py plays to the same list."""
import os, sys, re, subprocess, hashlib
import numpy as np
import lettering as Le
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
yy, xx = np.mgrid[0:64, 0:128]; CHK = (xx + yy) % 2 == 0; BOARD = 48
_g = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?>;"
_f = dict(zip(_g, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302 42124 02024""".split()))                       # the game's own small letters (build.py)
def small(a, s, x, y, c):
    for i, ch in enumerate(s):
        for j, d in enumerate(_f[ch]):
            for k in range(3):
                if int(d) >> 2 - k & 1 and 0 <= x + i * 4 + k < 128: a[y + j, x + i * 4 + k] = c
def ease(t): return 0. if t <= 0 else 1. if t >= 1 else t * t * (3 - 2 * t)
def code(name):
    """the part of Film.cs a scene is painted by: all but the other scenes"""
    b = open(os.path.join(ROOT, 'tools', 'Film.cs')).read().split('\nclass '); leaf = lambda q: re.match(r'(\w+)\s*:\s*(Scene|HallS|ArkS|TitleArk)\b', q); ark = {'Flyover', 'TitleArk', 'TitleMask', 'MenuArk', 'Depart', 'Freeze'}; keep = (name, 'HallS') + (('ArkS',) if name in ark else ()) + (('TitleArk',) if name == 'TitleMask' else ())
    return [q for q in b if not leaf(q) and not q.startswith('ArkS') or q.split()[0] in keep]
class D3:
    def __init__(s, name, n, first=0, dx=0): s.name, s.n, s.first, s.dx = name, n, first, dx
    def make(s, m):
        exe = os.path.join(ROOT, 'build', 'film.exe'); key = hashlib.md5(repr((code(s.name), s.name, s.n, s.first, m)).encode()).hexdigest()[:16]; fn = os.path.join(ROOT, 'build', 'q', '3d_' + key); os.makedirs(os.path.dirname(fn), exist_ok=True)
        if not os.path.exists(fn):
            assert os.path.getmtime(exe) > os.path.getmtime(os.path.join(ROOT, 'tools', 'Film.cs')), 'film.exe is older than Film.cs: sh build/mk.sh'
            subprocess.check_call([exe, s.name, str(s.first), str(m), str(s.n), fn + '.tmp', '4']); os.replace(fn + '.tmp', fn)
        a = np.fromfile(fn, np.uint8).reshape(m, 8256); v = a[:, :8192].reshape(m, 64, 128).copy(); return (np.roll(v, s.dx, 2) if s.dx else v), a[:, 8192:].copy()
class Foot:
    """real play; at: the first field; two fields to a picture; cut: after so many pictures go on at another field"""
    def __init__(s, name, at, cut=None): s.name, s.at, s.cut = name, at, cut
    def make(s, m): z = np.load(os.path.join(ROOT, 'build', 'foot', s.name + '.npz')); i = s.at + 2 * np.arange(m); i = i if not s.cut else np.where(np.arange(m) < s.cut[0], i, i - s.at - 2 * s.cut[0] + s.cut[1]); assert i.max() < len(z['v']), (s.name, len(z['v']), i[-1]); return z['v'][i].copy(), np.repeat(z['css'][i][:, :1] if 0 else z['css'][i], 1, 1).copy()
class Fn:
    def __init__(s, f): s.f = f
    def make(s, m):
        v = np.full((m, 64, 128), 2, np.uint8); c = np.zeros((m, 64), np.uint8)
        for t in range(m): s.f(v[t], c[t], t, m)
        return v, c
# ---------------------------------------------------------------- pictures drawn here
def snow(a, t, c=0, n=60):
    r = np.random.RandomState(4)
    for i in range(n):
        d = 1 + i % 3; x = int(r.randint(128) + t * .35 * d + 4 * np.sin(t * .07 + i)) % 128; y = int(r.randint(64) + t * .55 * d) % 64
        if a[y, x] == 2: a[y, x] = c if d > 1 else 1
def embers(a, t, n=44):
    r = np.random.RandomState(9)
    for i in range(n):
        d = 1 + i % 3; x = int(r.randint(128) + 5 * np.sin(t * .09 + i * 1.7)) % 128; y = 63 - int(r.randint(64) + t * .5 * d) % 64
        if a[y, x] == 2: a[y, x] = 3 if y < 22 else 1
def glow(a, t, k):
    """fire below: flames of dots"""
    h = 64 - k * (15 + 6 * np.sin(xx * .11 + t * .13) + 4 * np.sin(xx * .31 - t * .21) + 3 * np.sin(xx * .67 + t * .4)); m = yy > h; a[m & CHK] = 3; a[yy > h + 4 * k] = 3; a[(yy > h + 8 * k) & CHK] = 1; a[yy > h + 12 * k] = 1
def thaw_line(k): return -8 + 84 * k
def logo_film(a, c, t, n):
    """the letters fall as ice, one to each beat; then the heat comes down over them"""
    hit = [2 + 6 * i for i in range(9)]; k = ease((t - 72) / 36); c[:] = np.arange(64) >= thaw_line(k); y0 = 10
    if k > .5: glow(a, t, (k - .5) * 2)
    snow(a, t) if k < 1 else embers(a, t)
    shake = 0
    for i, h in enumerate(hit): shake += (1 if t % 2 else -1) if 0 <= t - h < 4 else 0
    m, w = Le.big(); show = sum(t >= h for h in hit)
    if show: Le.logo(a, c, y0 + shake, max(0, t - 60) * 3 if t > 60 else 0, show=show)
    if show < 9:                                                                          # the one that is falling
        q = (hit[show] - t) / 6; l = m & (w == show); y = int(y0 - 34 * q); Le.put(a, l[max(0, -y):], (128 - m.shape[1]) // 2, max(0, y), 0)
    for i, h in enumerate(hit):                                                              # chips of ice
        u = t - h
        if 0 <= u < 14:
            cx = (128 - m.shape[1]) // 2 + np.nonzero(w == i)[1].mean()
            for j in range(9): x, y = int(cx + (j - 4) * u * .5), int(y0 + 17 - u * (1.6 + j % 3 * .4) + u * u * .17); 0 <= x < 128 and 0 <= y < 64 and a.__setitem__((slice(y, y + 2), slice(x, x + 1 + j % 2)), j % 2)
    if 72 < t < 116:
        y = int(thaw_line(k)); r = np.abs(yy - y) < 1; a[r & (yy < 64)] = 1
    if t >= 114:
        g = Le.line('WAKE THE ARK'); s = int(ease((t - 114) / 14) * g.shape[1]); Le.put(a, g[:, :s], (128 - g.shape[1]) // 2, 41, 1) if s else None
STRIP = 51
def board(a, t, cold):
    """PRESS FIRE: large, on a plain dark strip that nothing moves behind; now and then, for a moment, what T does"""
    a[STRIP:] = 2; a[STRIP] = 1
    if t % 192 >= 152: small(a, 'T: SPEAKER OR CASSETTE', 20, 56, 0 if cold else 1); return
    g = Le.line('PRESS FIRE'); x = (128 - g.shape[1]) // 2; Le.put(a, g, x, 53, 0 if cold else 1, None); q = abs((t % 48) - 24) / 24
    for s in (-1, 1):                                                                     # two arrows that breathe in and out beside it
        p = 64 + s * (42 + int(round(5 * ease(q))))
        for d in range(5): a[57 - (4 - d):57 + (4 - d) + 1, p + s * d] = 1 if cold else 3
class Title:
    """the name, and the ark that goes by in front of it (TitleMask: where the ark is)"""
    n, first = 768, 0
    def __init__(s, menu=False): s.menu = menu
    def parts(s): return [D3('MenuArk', 384)] if s.menu else [D3('TitleArk', 768), D3('TitleMask', 768)]
    def make(s, m):
        v, c = s.parts()[0].make(m); ark = None if s.menu else s.parts()[1].make(m)[0] == 1
        for t in range(m):
            if s.menu: menu(v[t], c[t], t); continue
            c[t, STRIP:] = c[t, STRIP - 1]; w = v[t].copy(); Le.logo(v[t], c[t], 2, (t * 2) % 384); k = Le.grow(ark[t]); v[t][k] = 2; v[t][ark[t]] = w[ark[t]]; board(v[t], t, c[t, STRIP - 1])
        return v, c
MENU_Y = (4, 19); MARK_X = 20                                                            # the two lines, and where the player puts its mark (whole bytes: 4 dots)
def menu(a, c, t):
    a[:32] = 2; c[:] = c[40]; cold = c[40]
    for s, y in zip(('CONTINUE', 'NEW GAME'), MENU_Y): Le.put(a, Le.line(s), MARK_X + 16, y, 0 if cold else 1, None)
    a[46:] = 2; a[46] = 1; small(a, 'UP OR DOWN', 44, 50, 0 if cold else 1); small(a, 'THEN FIRE', 46, 57, 0 if cold else 1)
def names(nm, sub=None):
    def f(v, c, t): g = Le.line(nm); s = 128 - int((128 + g.shape[1]) / 2 * ease(t / 7)); c[BOARD:] = c[40]; v[BOARD:] = 2; v[BOARD] = 1; Le.put(v, g, s, 52, 1 if not c[50] else 0, None)
    return f
KEYS = ('MOVE    M AND ,', 'AIM, CURL  Q, A', 'JUMP      SPACE', 'FIRE          S', 'MAP           W', 'TUNE          T')
def keys(v, c, t):
    """the keys, beside the one who uses them"""
    v[:, 62:] = 2; v[:, 62] = 0; g = Le.line('KEYS'); Le.put(v, g, 82, 2, 0, None)
    for i, s in enumerate(KEYS): small(v, s[:max(0, (t - 6 - i * 7) * 2)], 66, 14 + 6 * i, 0)
    if t > 50: v[50, 63:] = 0; small(v, 'OR A JOYSTICK:', 68, 52, 0); small(v, 'WITH 2 BUTTONS', 68, 58, 0)
# ---------------------------------------------------------------- the sound screens: one for each output; what sounds is in tools/filmscore.py (OUTS_)
PARTS = ((1, 'WHERE IT GOES'), (2, 'LOW NOTES'), (2, 'HIGH NOTES'), (6, 'VOICE %d OF 6'), (4, 'ALL SIX, AND DRUMS'), (2, 'DRUMS ALONE'), (2, 'EFFECTS'), (1, 'SILENCE'))      # half bars, what
TABS = (('SPEAKER', 4), ('CASSETTE', 44), ('BOTH', 92)); BARS = ('LOW', 'MID', 'MID', 'RUN', '2ND', 'TOP', 'DRM', 'FX')
def part(t):
    h = t // 24
    for n, s in PARTS:
        if h < n: return s % (h + 1) if '%' in s else s
        h -= n
class Out:
    def __init__(s, k): s.k = k
    def make(s, m):
        import filmscore as Fs; lv, amp = Fs.levels('out%d' % s.k); v = np.full((m, 64, 128), 2, np.uint8); c = np.zeros((m, 64), np.uint8); c[:, :11] = 1; hold = np.zeros(8); far = 0.
        for t in range(m): hold = np.maximum(hold * .8, lv[t]); far += amp[t] * 1.5; s.draw(v[t], t, hold, amp[t], far)
        return v, c
    def draw(s, a, t, lv, amp, far):
        sp, ca = s.k != 1, s.k != 0
        for i, (n, x) in enumerate(TABS):                                                 # which of the three
            w = 4 * len(n) + 3
            if i == s.k: a[1:10, x - 2:x + w] = 0; small(a, n, x, 3, 2)
            else: small(a, n, x, 3, 1)
        a[10] = 1
        a[17:30, 14:56] = 0; a[17, 14] = a[17, 55] = 2; a[28:30, 14:56] = 1               # the machine, its keys, its grille
        for y in range(20, 27, 2): a[y, 27 + y % 4 // 2:53:2] = 2
        a[19:27, 17:25] = 2; a[19:27:2, 17:25] = 3 if sp else 1
        if sp and amp > .02:                                                              # waves from the speaker
            r = np.hypot(xx - 14, (yy - 22) * 1.15); q = (r - far) % 5 < 1.6; a[q & (xx < 13) & (r > 2) & (r < 4 + 13 * min(1, amp * 2.5)) & (np.abs(yy - 22) < 10) & (yy > 11) & (yy < 33)] = 1
        a[25, 56:88] = 1 if ca else 3
        if not ca: a[22:29, 72:74] = 2
        elif amp > .02:                                                                       # pulses along the lead
            for x in range(56, 88):
                if (x - int(far)) % 8 < 3: a[24:27, x] = 0
        a[13:32, 88:122] = 1 if ca else 3; a[15:27, 90:120] = 2; o = far * .16 if ca else 0
        for cx in (98, 111):                                                              # the recorder: its reels turn while something comes in
            r = np.hypot(xx - cx, yy - 20.5); an = np.arctan2(yy - 20.5, xx - cx); a[r < 5.2] = 0 if ca else 3; a[(r < 4.2) & (np.sin(an * 3 + o * 3) > .3)] = 2; a[r < 1.3] = 3 if ca else 1
        n = int(28 * min(1, amp * 2.5)) if ca else 0; a[29, 91:91 + n] = 3
        for i, nm in enumerate(BARS):                                                     # how loud each voice is
            x = i * 16 + 1; h = int(round(min(1, lv[i]) * 9)); a[43, x:x + 14] = 3
            if h: a[43 - h:43, x:x + 14] = 1 if i < 6 else 0; a[43 - h, x:x + 14] = 0 if i < 6 else 1
            small(a, nm, x + (15 - 4 * len(nm)) // 2, 45, 0 if h else 3)
        g = part(t); small(a, g, 64 - 2 * len(g), 52, 1); small(a, 'M OR , : OTHER   FIRE: KEEP IT', 4, 59, 0)
# ---------------------------------------------------------------- the films.  what, pictures, who, words, when; then: something drawn over each picture (v, c, t)
N, A, X = 'NAX'                                                                          # the one who tells it, the ark, somebody else
FILMS = dict(
 intro=[(D3('Flyover', 264), 264, N, "NINE HUNDRED YEARS AGO|AN ARK WENT TO SLEEP.", 96), (D3('Door', 48), 48, A, "", 0), (D3('Hall', 144), 144, N, "TEN THOUSAND PEOPLE|LIE IN THE ICE.", 24), (D3('Pod', 216), 216, A, "TWELVE. WAKE UP.", 72), (D3('Burst', 48), 48, A, "", 0), (D3('Run', 144), 144, A, "", 0),
        (D3('Light', 192), 192, N, "LIGHT A HEARTH, AND|A WHOLE WORLD THAWS.", 104), (D3('Eye', 96), 96, X, "WHAT WAS FROZEN|WAKES, TOO.", 24)] + [(Foot(f, q), 24, A, "", 0, names(s)) for f, q, s in (('mother', 538, 'OLD MOTHER'), ('gardener', 522, 'THE GARDENER'), ('shoal', 604, 'THE SHOAL'), ('smelt', 556, 'THE SMELT'), ('cantor', 540, 'THE CANTOR'))]
       + [(D3('Leap', 72), 72, A, "", 0), (Fn(logo_film), 168, N, "", 0)],
 title=[(Title(), 768, N, "", 0)],
 story=[(D3('Depart', 168), 168, N, "THE LONG WINTER LEFT HOME|WITH TEN THOUSAND PEOPLE.", 14), (D3('Freeze', 144), 144, N, "THEN IT PUT ITSELF TO SLEEP,|AND FROZE.", 10), (D3('Suits', 192), 192, A, "WHEN SOMETHING IS WRONG|IT WAKES A WARDEN.", 12), (D3('Suits', 192, 150), 0, A, "", 0), (D3('Helm', 120), 120, N, "ELEVEN WENT OUT. NONE CAME|BACK. YOU ARE NUMBER TWELVE.", 8),
        (D3('Valley', 240), 240, N, "LIGHT A HEARTH, AND A WHOLE|REGION THAWS.", 40), (D3('Iceman', 144), 144, N, "SOMEBODY LIES IN THE ICE.|WHY DO THEY WEAR YOUR SUIT?", 40), (Foot("mother", 212), 72, N, "NOT ALL THAT SLEEPS HERE|IS PEOPLE.", 6), (D3('Prints', 168), 168, X, "SOMEBODY LIT A FIRE HERE|BEFORE YOU WOKE.", 30)],
 how=[(Foot('run', 40), 72, N, "RUN, JUMP, CLIMB, AND SHOOT|ANY WAY YOU LIKE.", 4), (Foot('cold', 30), 72, N, "RUN, JUMP, CLIMB, AND SHOOT|ANY WAY YOU LIKE.", -72), (Foot('curl', 18), 72, N, "CURL UP, AND DROP A SPARK.", 2), (Foot('hearth', 126), 144, N, "SHOOT A HEARTH TILL IT|CATCHES. ALL OF IT THAWS.", 4), (Foot('swim', 34), 72, N, "WHERE THERE WAS ICE|THERE IS WATER. SWIM.", 4),
      (Foot('picks', 4), 24, N, "TEN TOOLS LIE IN THE ARK.|EACH OPENS NEW WAYS.", 1), (Foot('line', 8), 48, N, "TEN TOOLS LIE IN THE ARK.|EACH OPENS NEW WAYS.", -23), (Foot('mother', 540), 96, N, "SIX GUARDIANS HAVE WOKEN.|SHOOT WHERE THEY ARE RED.", 6), (Foot('smelt', 560), 48, N, "SIX GUARDIANS HAVE WOKEN.|SHOOT WHERE THEY ARE RED.", -90), (Foot('cantor', 456, (48, 568)), 96, N, "OR DO NOT SHOOT. DODGE, AND|SEE IF THEY CALM DOWN.", 4),
      (Foot('cradle', 0), 72, N, "REST IN A CRADLE:|IT REMEMBERS YOU.", 6), (D3('Run', 144, 0, -28), 192, N, "", 0, keys), (D3('Light', 192, 96), 96, A, "THE ARK IS COLD.|GO AND LIGHT IT.", 14)],
 menu=[(Title(True), 384, N, "", 0)],
 wake=[(D3('Lid', 168), 168, A, "TWELVE. WAKE UP.", 40), (D3('Run', 144), 72, A, "THE HEARTHS ARE OUT.|LIGHT THEM.", 4), (D3('Leave', 144), 144, A, "FIND OUT WHY.", 24)],
 out0=[(Out(0), 480, N, "", 0)], out1=[(Out(1), 480, N, "", 0)], out2=[(Out(2), 480, N, "", 0)])
FILMS = {k: [s for s in v if s[1]] for k, v in FILMS.items()}
SHOWN = [(k, sum(s[1] for s in v)) for k, v in FILMS.items()]
def typed(sc, t): w = len(sc[3].replace('|', '')); return max(0, min(w, (t - sc[4]) // (1 if sc[4] + 2 * w + 40 > sc[1] else 2) + 1)) if t >= sc[4] and sc[3] else 0          # (slower where there is time)
def start(f, k): return sum(s[1] for s in FILMS[f][:k])
def where(f, name): return next(start(f, k) for k, s in enumerate(FILMS[f]) if getattr(s[0], 'name', '') == name)
def letter(f, i):
    """-> the letter that is typed in picture i, who types it"""
    for sc in FILMS[f]:
        if i < sc[1]: break
        i -= sc[1]
    k = typed(sc, i); return (sc[3].replace('|', '')[k - 1] if k and k > (typed(sc, i - 1) if i else 0) else None), sc[2]
def caption(v, c, sc, t):
    k = typed(sc, t)
    if not k: return
    cold = np.median(c[:BOARD]) > .5; c[BOARD:] = cold; v[BOARD:] = 2; v[BOARD] = 1; ls = sc[3].split('|')
    for j, l in enumerate(ls): small(v, l[:k], (128 - 4 * len(l)) // 2, (53, 0)[j] if len(ls) == 1 else (50, 57)[j], 0 if cold else 1); k = max(0, k - len(l))
def make(f):
    V, C = [], []
    for sc in FILMS[f]:
        m = min(sc[0].n - sc[0].first, sc[1]) if isinstance(sc[0], D3) else sc[1]; v, c = sc[0].make(m)
        if m < sc[1]: i = np.arange(sc[1]) % m; v, c = v[i].copy(), c[i].copy()
        for t in range(sc[1]):
            if len(sc) > 5: sc[5](v[t], c[t], t)
            caption(v[t], c[t], sc, t)
        V.append(v); C.append(c)
    v, c = np.concatenate(V), np.concatenate(C); c[:, 63] = c[:, 62]; assert v.shape == (dict(SHOWN)[f], 64, 128) and v.max() < 4 and len(v) % 24 == 0; os.makedirs(ROOT + '/build/films', exist_ok=True); np.savez_compressed(ROOT + '/build/films/%s.npz' % f, v=v, c=c); return v, c
P = np.array([[(48, 210, 0), (193, 229, 0), (76, 58, 180), (154, 50, 54)], [(191, 200, 173), (65, 175, 113), (200, 78, 240), (212, 127, 0)]], np.uint8)
def rgb(v, c): return P[np.repeat(c[..., None], 128, -1), v]
def sheet(f, v, c, n=0):
    from PIL import Image; pick = []
    for k, sc in enumerate(FILMS[f]): pick += [start(f, k) + int(sc[1] * q) for q in ((.3, .85) if sc[1] <= 48 else (.05, .4, .7, .97))]
    if len(FILMS[f]) == 1: pick = [int(len(v) * q / 12) for q in range(12)]
    a = np.pad(rgb(v[pick], c[pick]), ((0, 0), (1, 1), (1, 1), (0, 0))); a = np.concatenate([a, np.zeros((-len(a) % 6, *a.shape[1:]), np.uint8)]); a = a.reshape(-1, 6, 66, 130, 3).swapaxes(1, 2).reshape(-1, 780, 3); Image.fromarray(a).resize((1560, a.shape[0] * 3), 0).save(ROOT + '/build/cine_%s.png' % f)
def everything(fs):
    """all of them, painted side by side"""
    from concurrent.futures import ThreadPoolExecutor
    def one(sc): isinstance(sc[0], D3) and sc[0].make(min(sc[0].n - sc[0].first, sc[1])); isinstance(sc[0], Title) and [d.make(d.n) for d in sc[0].parts()]
    seen = {}; [seen.setdefault((getattr(s[0], 'name', ''), getattr(s[0], 'first', 0), s[1]), s) for f in fs for s in FILMS[f] if not isinstance(s[0], (Foot, Fn))]
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, seen.values())); list(ex.map(lambda f: subprocess.check_call([sys.executable, os.path.abspath(__file__), f]), fs))
if __name__ == '__main__':
    if len(sys.argv) == 2: f = sys.argv[1]; v, c = make(f); sheet(f, v, c); print(f, len(v), '%.1f s' % (len(v) / 25.09), flush=True)
    else: everything(sys.argv[1:] or FILMS)
