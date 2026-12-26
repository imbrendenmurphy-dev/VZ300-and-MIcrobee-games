#!/usr/bin/env python3
"""py build.py    builds release/PLUMMET.VZ, PLUMMET.DAT and the zip.  The pictures (build/pictures0-18.bin, 99 = the silent title) come from
bash tools/render.sh, the rides (build/ride0-17.bin) from tools/ride.py.  "draft" allows missing ones: black pictures, for trying out a course with the bot.

PLUMMET.DAT, in units of 2K:   0 a sector of magic and boot.asm   2 main.asm   7 a test pattern   8 over.asm   35 the best times
36 the title film's kernel   44 the silent title (16 pictures)   60 the film player (film.asm)   62 the title film, then the rides, each section's tables (9), and the pictures of the sections
A picture: 56 rows x 32 bytes, then at 1792 its camera (camera() below), at 2041 the latch byte (which four colours).    SECTION=n py build.py section   makes one section's tables (main() runs these)"""
import os, sys, subprocess, zlib, json
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import mkzip
from course import *
import course as CO
from table import Table, nominal
from pack import INDEX, UNITS
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; MAINU, MAINN, PATU, OVERU, NDATA, SCOREU, KERNU, TITLEU, PLAYU, FILMU = 2, 5, 7, 8, 9, 35, 36, 44, 60, 62; KERN_ORG = 0x8A00; WIN = [(20, 34, 6, 30), (8, 36, 1, 5), (0, 42, 7, 5)]; SECTIONS = 19; CLOCKS = [3000, 3250, 3000, 3250, 3375, 3375]; DATA = 0xA000
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
def text(s): return 'db ' + ','.join(str(GL.index(c)) for c in s) + ',$FF'
def dw(v): return 'dw ' + ','.join(str(int(round(x)) & 0xFFFF) for x in v)
def zasm(src, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm.log', 'w'))
    return open('build/%s.bin' % out, 'rb').read()
def symbols(n): return {p[1]: int(p[0], 16) for p in (l.split() for l in open('build/%s.sym' % n)) if len(p) >= 2}
s8 = lambda v: int(round(float(v))) & 255
s16 = lambda v: (int(round(float(v))) & 0xFFFF).to_bytes(2, 'little')
NAMES = 'THE STEPS', 'THE MILL', 'THE SWELL', 'GLASSHOUSE', 'UPSIDE DOWN', 'THE LONG DROP'
CELLW, PW, PH = 32, 64, 84                                  # the cell map is 32 x 32, the spot maps 64 x 84 spots of 1 radius


def camera(n):
    """what draws the marble in this picture: the rail point (x, y, z in 1/512 radii), then across, up and away as bytes, then where each of the 7 columns of the marble lies on the floor"""
    c = Cam(n); t = LOOK[n][[0, 1, 3]]; b = b''.join(s16(v * 512) for v in t); k = c.s / 2 * 48; z = ZOOM[n]; twice = max(abs(c.r[0]) * k, abs(c.r[1]) * k, max(map(abs, c.u)) * c.s / 3 * 48) > 127; k /= 1 + twice
    co = [c.r[0] * k, c.r[1] * k] + [v * c.s / 3 * 48 / (1 + twice) for v in c.u] + [v * 48 for v in c.f]; assert max(map(abs, co)) < 127.5, (n, co); b += bytes(s8(v) for v in co)
    # how big the marble is here: columns, rows, bytes a view, rows above its middle; its pictures (0: the program's own); how high its top row is, a row, and all but one of them; close up the numbers for across and up are halves: twice; rows for a radius of height x 32; its shadow, how many rows
    q = 0 if z < 1.2 else 1 if z < 1.5 else 2; cols, rows, srows = BALLS[q]; row = 328 / z; pic = (0, 0) if not q else BALLAT[q]
    b += bytes((cols, rows, cols * rows, rows // 2)) + s16(pic[0]) + s16(512 + rows // 2 * row - 1) + s16(row) + s16((rows - 1) * row) + bytes((int(twice), int(round(50 * z)))) + s16(pic[1]) + bytes((srows, 0))
    for j in range(-(cols // 2), cols // 2 + 1): b += s16(c.r[0] * j * 2 / c.s * 512) + s16(c.r[1] * j * 2 / c.s * 512)
    b = b.ljust(76, b'\0') + ground_shadow(c, cols, rows); assert len(b) <= 104; return b.ljust(104, b'\0')
def ground_shadow(c, cols, rows):
    """the marble's shadow on the floor it stands on, but for what the marble hides: a byte a column (two more than the marble has): its first row below the marble's top row x 16, and how many rows"""
    S = 6; w = cols + 2; h = rows + 4; yy, xx = np.mgrid[0:h * S, 0:w * S]; x = ((xx + .5) / S - cols / 2) * 2 / c.s; y = -((yy + .5) / S - rows / 2) * 3 / c.s
    d = c.f + x[..., None] / DIST * c.r + y[..., None] / DIST * c.u; e = -c.f * DIST; t = (-1 - e[2]) / d[..., 2]; X, Y_ = e[0] + d[..., 0] * t, e[1] + d[..., 1] * t      # on the floor, from under the marble's middle
    on = (np.hypot(X - .42, Y_ + .12) < 1.08).reshape(h, S, w, S).mean((1, 3)) > .5; u = np.abs(np.arange(w) + .5 - cols / 2); v = np.abs(np.arange(h) + .5 - rows / 2); R1 = cols - .1; R2 = max(R1, rows * 1.5) + .1
    on &= ~(np.hypot(u[None] * 2 / R1, v[:, None] * 3 / R2) < 1); on[:rows // 2] = False; o = b''
    for j in range(w): r = np.nonzero(on[:, j])[0]; o += bytes([r[0] << 4 | min(7, r[-1] - r[0] + 1)]) if len(r) else b'\0'
    return o
BALLS = (7, 5, 3), (9, 7, 4), (11, 7, 5); BALLAT = {}        # columns, rows, rows of its shadow
def bigball(q):
    """the marble close up, four times as it turns, a column at a time, and its shadow: colours x 85, 1 = nothing there"""
    cols, rows, sr = BALLS[q]; S = 8; o = b''; col = {0: 85, 1: 0, 2: 170, 3: 255} if CO.CSS else {0: 0, 1: 85, 2: 170, 3: 255}
    for t in range(5):
        r = rows if t < 4 else sr; yy, xx = np.mgrid[0:r * S, 0:cols * S]; u = ((xx + .5) / S - cols / 2) * 2; v = ((yy + .5) / S - r / 2) * 3; R1 = cols - .1; w = r * 1.5 if t == 4 else max(R1, rows * 1.5) ; d = np.hypot(u / R1, v / (w + .1)); a = np.full(d.shape, 9); a[d < 1] = 2
        if t < 4:
            u, v = u / (R1 - 1.9), v / (rows * 1.5 - 2.6); d = np.hypot(u, v); g = t * np.pi / 2 + .5; k = np.where(np.hypot(u - .5 * np.cos(g), v - .5 * np.sin(g)) < .52, 3, 1); k = np.where((u * .55 + v * .8 > .72), 3, k); a = np.where(d < 1, k, a)
        n = np.stack([(a == c).reshape(r, S, cols, S).sum((1, 3)) for c in (0, 1, 2, 3, 9)], -1).argmax(-1); o += bytes(1 if c == 4 else col[int(c)] for c in n.T.reshape(-1))
    return o
FIXED = bytes(min(31, h // 6) for h in range(256)) + bytes(h % 6 for h in range(256)) + bytes(min(255, round(170.667 * DIST / (DIST + (w - 256 if w > 127 else w) / 3))) for w in range(256))     # DIV6, REM6, PERS: the last 768 bytes of the program
def data(ident):
    out = bytearray(18432); sy = {}; at = 1024; out[:2] = ident.to_bytes(2, 'little')
    # the head: see H_ in main.asm
    out[2] = len(SAFE); out[3] = 0 if not PIPE else 2 if SEC % 3 == 2 else 1; out[4:8] = s16(EXIT[0] * C * 512) + s16(EXIT[1] * C * 512); out[8] = len(BEETLES); out[9] = sum(1 << k for k, b in enumerate(BEETLES) if len(b) > 3); out[12:14] = s16(768 if PIPE else 0); out[14:16] = s16(nominal(np.array([EXIT[0] * C]), np.array([EXIT[1] * C]))[0]); assert len(SAFE) <= 7 and len(BEETLES) <= 4 and NCAM <= 512
    for k, (x, y) in enumerate(SAFE): out[16 + 8 * k:24 + 8 * k] = s16(x * C * 512) + s16(y * C * 512) + s16(float(ground(x * C, y * C, 0)) * 512) + s16(0 if not k else nominal(np.array([x * C]), np.array([y * C]))[0]); assert ground(x * C, y * C, 0) > VOID, (SEC, k)
    for ph in range(PHASES):
        for k, (x, y, z, *_) in enumerate(beetles(ph)): out[72 + 2 * k:74 + 2 * k] = s16(z * 512); o = 80 + 64 * k + 4 * ph; out[o:o + 4] = s16(x * 512) + s16(y * 512)
    out[369] = ANTI; assert len(HINT) <= 25; out[384] = (32 - len(HINT)) // 2; out[385:386 + len(HINT)] = bytes(GL.index(c) for c in HINT) + b'\xff'
    def put(name, b, align=1):
        nonlocal at
        at = -(-at // align) * align; sy[name] = DATA + at; assert at + len(b) <= NDATA * UNIT, 'section %d: tables too big at %s' % (SEC, name); out[at:at + len(b)] = b; at += len(b); return sy[name]
    used = [0] + sorted((set(CO.px_[h0 > VOID]) | set(CO.py_[h0 > VOID])) - {0}); assert len(used) <= 16, 'too many curves'; no = {p: k for k, p in enumerate(used)}; low = CO.PT.min(1)
    ch = lambda p: [[-128 if i >= 21 or j >= 28 or HT[p][i, j] == VOID else int(round((HT[p][i, j] + low[CO.px_[i, j]] + low[CO.py_[i, j]]) * 4)) for i in range(32)] for j in range(32)]
    H = [[[min(v, 127) for v in r] for r in ch(p)] for p in range(PHASES)]; assert (h0[21:] == VOID).all() and (h0[:, 28:] == VOID).all()
    kinds = [[0] * 32 for _ in range(32)]; mats = [[0] * 32 for _ in range(32)]
    for i in range(21):
        for j in range(28):
            if h0[i, j] > VOID: kinds[j][i] = no[CO.px_[i, j]] << 4 | no[CO.py_[i, j]]; mats[j][i] = int(CO.mat[i, j])
    put('CELLS', bytes(v & 255 for r in H[0] for v in r), 1024); put('CELLK', bytes(v for r in kinds for v in r), 1024); put('CELLM', bytes(v for r in mats for v in r), 1024)
    cv = bytearray(2048)
    for p, k in no.items():
        q = CO.PT[p] - low[p]; cv[k * 128:k * 128 + 48] = bytes(int(round((q[u] + q[u + 1]) * 16)) for u in range(48)); cv[k * 128 + 64:k * 128 + 112] = bytes(int(np.clip(round(-(q[u + 1] - q[u]) * 16 * 122), -127, 127)) & 255 for u in range(48))
    put('CURVES', bytes(cv), 256)
    T = Table(1.); hd = np.clip(np.round(T.hide * 4), 0, 255).astype(int)[:, :PW, :PH]; hd[:, 63:] = 0
    # only spots the marble can be at or overlap: within 2.5 radii of floor
    gx, gy = np.meshgrid(np.arange(PW) + .5, np.arange(PH) + .5, indexing='ij'); g = np.any([ground(gx, gy, p) > VOID for p in range(PHASES)], 0); near = g.copy()
    for dx in range(-2, 3):
        for dy in range(-2, 3): near |= np.roll(np.roll(g, dx, 0), dy, 1)
    hd = np.where(near[None], hd, hd[:1])
    put('HIDE', bytes(5376), 256); X, Y_ = np.meshgrid(np.arange(32) * 2 + 1., np.arange(42) * 2 + 1., indexing='ij'); put('CAMT', bytes((nominal(X, Y_) // 2).T.reshape(-1).astype(np.uint8).tolist()), 256)
    put('INDEX', b''.join((u | (0x8000 if m else 0)).to_bytes(2, 'little') for u, m in INDEX).ljust(1024, b'\0')); lg = 'src/demo%d.bin' % SEC
    put('LOG', (open(lg, 'rb').read() if os.path.exists(lg) else bytes((250, 0, 0))).ljust(3, b'\0')); room = NDATA * UNIT - at + 500
    if CO.VIEW:                                             # the marble close up
        for q in (1, 2): BALLAT[q] = (put('_', bigball(q)), DATA + at - BALLS[q][0] * BALLS[q][2])
        room = NDATA * UNIT - at + 500; out[370:372] = s16(BALLAT[2][0])
    full = hd; cc = sum(H[p][j][i] != H[p - 1][j][i] for p in range(PHASES) for j in range(32) for i in range(32))
    for slack in range(2, 13):                              # leave out changes of up to half a radius (more if they do not fit): fewer to make
        hd = full.copy()
        for _ in range(2):
            for p in range(PHASES): o = hd[(p - 1) % PHASES]; hd[p] = np.where(abs(hd[p] - o) <= slack, o, hd[p])
        per = [(hd[p] != hd[p - 1]).sum() + sum(H[p][j][i] != H[p - 1][j][i] for j in range(32) for i in range(32)) for p in range(PHASES)]
        if 3 * sum(per) + 8 * PHASES < room - 300 and max(per) < 180: break
    o = sy['HIDE'] - DATA; out[o:o + 5376] = bytes(hd[0].T.reshape(-1).astype(np.uint8).tolist())
    lists = []; ns = []; hole = 512                         # what changes in the maps when the machinery goes on to each phase
    for p in range(PHASES):
        q = (p - 1) % PHASES; l = [(sy['CELLS'] + j * 32 + i, H[p][j][i] & 255) for j in range(32) for i in range(32) if H[p][j][i] != H[q][j][i]]
        l += [(sy['HIDE'] + j * 64 + i, int(hd[p, i, j])) for j in range(PH) for i in range(PW) if hd[p, i, j] != hd[q, i, j]]; ns.append(len(l)); assert len(l) < 256
        l += [(DATA + 380, 0)] * (max(4, len(l) + len(l) % 2) - len(l)); n = len(l) // 2      # in pairs, half of them with each picture
        b = bytes([(n + 1) // 2, n // 2]) + b''.join(x.to_bytes(2, 'little') + y.to_bytes(2, 'little') + bytes([v, w]) for (x, v), (y, w) in zip(l[::2], l[1::2]))
        if hole + len(b) <= 1024: out[hole:hole + len(b)] = b; lists.append(DATA + hole); hole += len(b)      # the maps begin at $A400: there is room before them
        else: lists.append(put('_', b))
    out[336:368] = b''.join(x.to_bytes(2, 'little') for x in lists); print('section %d: %d of %d bytes; %d curves; map changes a phase %d-%d (slack %d); %d camera places, %d pictures' % (SEC, at, NDATA * UNIT, len(used), min(ns), max(ns), slack, NCAM, UNITS))
    return bytes(out[:NDATA * UNIT]), {k: v for k, v in sy.items() if k != '_'}


def csum(x):
    e = d = 0
    for v in x: e = (e + v) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
    return d << 8 | e
SHARED = 'dead', 'film_done', 'film_table', 'joyok', 'r_sdhc', 'clip'
def titlefilm(main, units):
    """tools/titlefilm.py's pictures and tools/chimes.py's sound -> the player, its kernel, the film, as FOX FORCE FIVE makes them"""
    import kernel as K, chimes; K.ABASE = 0xFA7C
    def player(**d):
        open('build/film.asm', 'w').write(''.join('%s equ %d\n' % kv for kv in d.items()) + ' include "../src/film.asm"\n'); c = zasm('build/film.asm', 'film'); return c, symbols('film')
    base = dict({n: main[n] for n in SHARED}, KERN_ORG=KERN_ORG, ABASE=K.ABASE, FILMSEC=units[0] * 4, GUIDESEC=units[1] * 4, QUIETSEC=units[2] * 4)
    open('build/windows.inc', 'w').write('TABR: ds 400\n'); _, y = player(KERN_SECS=1, KERN_SUM=1, **base); S = {n: y[n] for n in ('STACK', 'ktail', 'KTAIL_T', 'slow', 'nextk')}; S['SLOW_T'] = K.ENTRY_T + y['SLOW_X']; a, bb, ns = K.KINDS['HI']
    k = K.Kernel('HI', KERN_ORG, a, bb, ns, S, 1160); code = bytes(k.code); code += bytes(-len(code) % 512); assert KERN_ORG + len(code) <= y['EXT'] and len(code) <= 8 * UNIT and 0xE800 + 1536 <= k.buf, (len(code), hex(k.buf))
    w = lambda v: ' dw %d\n' % v; t = l = ''
    for x, r, ws, h in WIN: t += w(0x7000 + r * 32 + x) + ' db %d,%d\n' % (ws, h); l += ''.join(w(k.org + k.pat[0x7000 + (r + j) * 32 + x + 2 * c]) for j in range(h) for c in range(ws))
    open('build/windows.inc', 'w').write('TABR: dw .list\n' + t + ' dw 0\n.list:\n' + l); pl, y2 = player(KERN_SECS=len(code) // 512, KERN_SUM=csum(code), **base); assert all(y[n] == y2[n] for n in S if n in y)
    L = [(i, v) for i, (c, v) in enumerate(k.layout) if c == 'L']; D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {v: j for j, v in enumerate(k.lat)}; lpos = np.full(len(k.lat), -1)
    for i, v in L: lpos[order[v]] = i
    for ad, v in k.mt.items(): lpos[order[v]] = D[ad]
    PA = np.array([D[K.ABASE + i] for i in range(k.lena)]); PB = np.array([D[K.ABASE - k.lenb + i] for i in range(k.lenb)]); import guide; body = []
    for name, sound in (('title', chimes.render), ('guide', guide.sound), ('guide', None)):
        a = np.load('build/%s.npy' % name); n = len(a); assert n == (chimes.N if name == 'title' else guide.N), 'run tools/titlefilm.py, tools/guide.py'
        pics = (a[:, :, 0::4] << 6 | a[:, :, 1::4] << 4 | a[:, :, 2::4] << 2 | a[:, :, 3::4]).astype(np.uint8).reshape(n, 2048); T = (np.array(k.lat, np.int64)[None] + np.arange(n)[:, None] * K.PACKET).ravel(); gap = np.diff(np.append(T, n * K.PACKET)); q = sound((T + gap / 2) / 3546894.).reshape(n, -1) if sound else np.zeros((n, len(k.lat)), np.int8)
        d = np.zeros((n, k.nsec * 512), np.uint8); d[:, lpos] = 8 | np.array([0x20, 0, 1], np.uint8)[q + 1]; d[:, PB] = pics[:, 1408:]; d[:-1, PA] = pics[1:, :1408]; nk = np.full(n, k.org); nk[-1] = 0x8003; d[:, D[k.buf]] = nk & 255; d[:, D[k.buf + 1]] = nk >> 8
        if name == 'guide': d[:, lpos] |= np.array([0x10 * guide.css(p) for p in range(n)], np.uint8)[:, None]      # the other four colours
        b_ = pics[0, :1408].tobytes() + bytes(128) + d.tobytes(); body.append(b_ + bytes(-len(b_) % UNIT)); print('film %s: %.1f s, %.1f MB' % (name, n * K.PACKET / 3546894, len(b_) / 1e6))
    print('player %d bytes, kernel %d' % (len(pl), len(code))); return pl, code, body
def pictures(name, n):
    p = np.fromfile('build/%s.bin' % name, np.uint8).reshape(-1, UNIT) if os.path.exists('build/%s.bin' % name) else np.zeros((0, UNIT), np.uint8)
    if len(p) != n:
        assert 'draft' in sys.argv, '%s has %d pictures, not %d: render it again' % (name, len(p), n)
        p = np.full((n, UNIT), 0xAA, np.uint8)
    return p.copy()
def ridesound(ride):
    """a note a picture: 0 silence, 2 a rattle, else Hz / 3.55"""
    T0 = ride.DIVE + ride.TUBE; s = [0] * ride.F
    for k in range(11): s[k] = 190 - 11 * k                 # it drops ...
    for k in range(11, T0): s[k] = 2 if k % 2 else 26 + (k - 11)      # ... rattles along, higher as it gets quicker ...
    s[T0] = 90; s[T0 + 1] = 170                             # ... pops out ...
    for k in range(T0 + 2, T0 + 14): s[k] = 175 - 8 * (k - T0)        # ... falls ...
    for k, v in ((15, 250), (16, 2), (23, 235), (28, 250), (31, 240)): s[T0 + k] = v      # ... and chinks to rest
    return s
def rideunits(ride, r, tables, css):
    u = pictures('ride%d' % r, ride.UNITS); u[:, 2041] = 0x19 if css[0] else 9; u[ride.DIVE * 16 + 17:, 2041] = 0x19 if css[1] else 9; assert len(u) == ride.UNITS and len(tables) == 96 * 192, 'run tools/ride.py'; s = ridesound(ride)
    for k in range(ride.F):
        c = slice(k * 16, k * 16 + 16) if k < ride.DIVE else slice(ride.DIVE * 15 + k, ride.DIVE * 15 + k + 1); u[c, 2040] = s[k]
        if k < 96: u[c, 1792:1984] = np.frombuffer(tables[k * 192:k * 192 + 192], np.uint8)
    return u.tobytes()
def pattern():
    b = bytearray(b'PLUMMET1'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    return bytes(b)
def main():
    pat = pattern(); a = b = 0
    for x in pat: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
    ident = zlib.crc32(b''.join(open(f, 'rb').read() for f in ['build.py', 'tools/course.py', 'tools/levels.py'] + sorted('src/' + f for f in os.listdir('src')))) & 0xFFFF
    if 'section' in sys.argv:
        key = zlib.crc32(b''.join(open(p, 'rb').read() for p in ('build.py', 'tools/course.py', 'tools/levels.py', 'tools/table.py', 'tools/pack.py', 'src/demo%d.bin' % SEC) if os.path.exists(p))); js = 'build/tables%d.json' % SEC
        if os.path.exists(js) and json.load(open(js)).get('key') == key: return      # nothing it is made from has changed
        d, sy = data(0); open('build/tables%d.bin' % SEC, 'wb').write(d)
        cam = np.array([np.frombuffer(camera(n), np.uint8) for n in range(NCAM)]); np.save('build/cams%d.npy' % SEC, np.repeat(cam, [PHASES if m else 1 for _, m in INDEX], 0)); json.dump(dict(sy=sy, units=UNITS, css=CO.CSS, key=key), open('build/tables%d.json' % SEC, 'w')); return
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: assert not any(ex.map(lambda k: subprocess.call([sys.executable, 'build.py', 'section'], env=dict(os.environ, SECTION=str(k))), range(SECTIONS)))
    J = [json.load(open('build/tables%d.json' % k)) for k in range(SECTIONS)]; D = [bytearray(open('build/tables%d.bin' % k, 'rb').read()) for k in range(SECTIONS)]; sy = J[0]['sy']; assert all(j['sy'] == sy for j in J)
    import chimes, guide; total = FILMU; FILMS = []
    for n in (chimes.N, guide.N, guide.N): FILMS.append(total); total += -(-(1536 + n * 3584) // UNIT)
    total0 = total; assert total < 8192
    import ride; RIDEU = total; total += (SECTIONS - 1) * ride.UNITS; SECTU = total; total += SECTIONS * NDATA; assert total < 65536
    for d, j in zip(D, J): d[10:12] = (total & 0xFFFF).to_bytes(2, 'little'); d[368] = total >> 16; d[0:2] = ident.to_bytes(2, 'little'); total += j['units']
    total += 2; total += total & 1
    T = dict(s_press='PRESS FIRE', s_lost='OVER THE EDGE', s_broke='SMASHED', s_home='HOME IN', s_time='OUT OF TIME', s_hurry='HURRY UP!', s_panel='T:      COURSE  -    BEST     ', s_blank=' ' * 32, s_course='SIX COURSES. ONE MARBLE', s_bottom='      A LONG WAY FROM UP THERE  ',
             s_stick='C: UP IS ', s_scr='SCREEN', s_slo='SLOPE ', s_sound='  S: SOUND ', s_on='ON', s_off='OFF', s_help1='STICK OR Q A M , TO ROLL', s_help2='FIRE OR SPACE IS A BRAKE', s_help3='C: UP IS SCREEN OR SLOPE', s_home1='THE BOTTOM AT LAST', s_home2='ALL SIX IN ')
    T2 = dict(s_new='IN THE TOP FIVE!', s_how='UP/DOWN: CHOOSE  FIRE: OK', s_cou='COURSE ', s_best='BEST ', s_pick='STICK: ANOTHER   FIRE: GO')
    times = b'PLUMTIM2\0' + b''.join(bytes(GL.index(c) for c in n) + int(q * t).to_bytes(2, 'little') for t in CLOCKS for n, q in zip(('TOP', 'RIM', 'LIP', 'PIT', 'POP'), (.7, .75, .8, .85, .9))); c = 0x5A
    for x in times: c = c + x & 255; c = (c << 1 | c >> 7) & 255
    times += bytes([c]); assert len(times) == 160
    N = dict(C=147, D=165, E=186, G=221, A=248)              # tone = Hz / 3.55; chinks on the page for the initials: a note sounds for one picture, then lets go
    TUNE = 'C.E.G..E A.G.E... C.E.A..G E.D.C... D.E.G..A G.E.D... CCE.GGA. G.E.C...'.replace(' ', '')
    rides = b''.join(rideunits(ride, k, bytes(D[k + 1]), (J[k]['css'], J[k + 1]['css'])) for k in range(SECTIONS - 1))
    playlen, playsum = 1000, 0
    for turn in range(3):                                   # the player must know the program's addresses, and the program the player's checksum
        with open('build/const.inc', 'w') as f:
            for k, v in dict(sy, DIV6=0x6500, REM6=0x6600, PERS=0x6700, PATSUM=b << 8 | a, IDENT=ident, OVERU=OVERU, SECTU=SECTU, PATU=PATU, NDATA=NDATA, SCOREU=SCOREU, TITLEU=TITLEU, RIDEU=RIDEU, RIDEN=ride.UNITS, RIDEF=ride.F, DIVE=ride.DIVE, PLAYU=PLAYU, KERNU=KERNU, KERN_ORG=KERN_ORG, PLAYLEN=playlen, PLAYSUM=playsum, T_TABLE=325).items(): f.write('%s equ %d\n' % (k, v))
        with open('build/data.inc', 'w') as f:
            f.write('FONTN equ %d\n' % (5 * len(GL)))
            f.write('font: db %s\n' % ','.join(str(x) for ch in GL for x in glyph(ch)))
            for k, v in T.items(): f.write('%s: %s\n' % (k, text(v)))
            f.write('names: dw %s\n' % ','.join('n%d' % k for k in range(6)) + ''.join('n%d: %s\n' % (k, text(n)) for k, n in enumerate(NAMES)))
            f.write('tunedata: db %s,255\n' % ','.join('%d,2,0,1' % N.get(n, 0) for n in TUNE))
        with open('build/over.inc', 'w') as f:
            for k, v in T2.items(): f.write('%s: %s\n' % (k, text(v)))
            f.write('clocks: dw %s\nsc_first: db %s\n' % (','.join(map(str, CLOCKS)), ','.join(map(str, times))))
        m = zasm('src/main.asm', 'main')
        over = m[0xF800 - 0x4000:]; m = m[:symbols('main')['codeend'] - 0x4000]
        if turn == 2: break
        if turn == 0: at = symbols('main'); pl, kern, body = titlefilm(at, FILMS); playlen, playsum = len(pl), csum(pl)
    assert all(symbols('main')[n] == at[n] for n in SHARED); body = b''.join(body); assert len(body) == (total0 - FILMU) * UNIT
    print('program: %d of %d bytes, and %d of %d' % (len(m), MAINN * UNIT - 768, len(over), UNIT)); assert len(over) <= UNIT; assert len(m) <= MAINN * UNIT - 768; m = m.ljust(MAINN * UNIT - 768, b'\0') + FIXED
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    B = dict(s_title='PLUMMET', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='PLUMMET.DAT: COPY IT AGAIN', s_eold='PLUMMET.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, MAINU, MAINN, ident) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in B.items()))
    boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO PLUMMET.DAT'), msg('CARD READ ERROR'), msg('WRONG PLUMMET.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/PLUMMET.VZ', '0x7B00', 'PLUMMET'])
    h = bytearray(FILMU * UNIT); h[:8] = b'PLUMMET1'; h[512:512 + len(boot)] = boot
    title = pictures('pictures99', 16); title[:, 2041] = 9; title = title.tobytes(); assert len(title) == 16 * UNIT and len(pl) <= 0xA00
    for u, x in ((MAINU, m), (PATU, pat), (OVERU, over), (SCOREU, times), (KERNU, kern), (PLAYU, pl), (TITLEU, title)): h[u * UNIT:u * UNIT + len(x)] = x
    with open('release/PLUMMET.DAT', 'wb') as f:
        f.write(h); f.write(body); f.write(rides); [f.write(d) for d in D]
        for k, j in enumerate(J): p = pictures('pictures%d' % k, j['units']); c = np.load('build/cams%d.npy' % k); p[:, 1792:1792 + c.shape[1]] = c; p[:, 2041] = 0x19 if j['css'] else 9; f.write(p.tobytes())
        f.write(bytes(total * UNIT - f.tell()))
    mkzip.make('release/PLUMMET-sd.zip', 'PLUMMET', ['release/PLUMMET.VZ', 'release/PLUMMET.DAT']); print('PLUMMET.DAT %.1f MB' % (total * UNIT / 1e6))
if __name__ == '__main__': main()
