#!/usr/bin/env python3
"""py fox5/build.py      builds fox5/release/FOX5.VZ and FOXFORCE.DAT, the whole game (filming first whatever is out of date).   --quick: rougher speech, faster

FOXFORCE.DAT, in units of 2K:   0 a sector of magic and the start-up program (boot.asm)   2 the score table   3 the resident part (res.asm)   the engine
(main.asm)   the film player (player.asm) and its kernel, clip table   a test pattern   drawings for each colour set   a sheet for each segment   the film   the stages"""
import os, sys, subprocess, zlib, hashlib, shutil, pickle
from concurrent.futures import ThreadPoolExecutor
FOX5 = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(FOX5); os.chdir(FOX5); sys.path[:0] = ['tools', '../tools', '..']
import numpy as np
import kernel as K, hud
from r3d import *
sys.path.insert(0, os.path.join(ROOT, 'game', 'tools'))
VZ = '../../VZonPC/tools/'; UNIT = 2048; NDATA = 5; KERN_ORG = 0x8A00; TOK = 1160; K.ABASE = 0xFA7C; BSECS = 7
SCOREU, RESU, RESN, ENGU, PLAYU, KERNU, CLIPU, PATU, DATAU, SEGU = 2, 3, 3, 7, 11, 13, 21, 22, 23, 33
FIX = dict(C_LAUNCH=8, C_LOST=9, C_TALLY=10, C_TALES=11, SCRIPT=0x5180, DUMMY=0x7FFC); IGN, SR = 254, 62500; PIC = K.PACKET / 3546894.0
WING = (15, 15, 15, 15, 11, 11, 11)                       # who can be called in each stage: Corsac (4) is lost in the fourth
DEMO = ('dog', 'ring', 'decks', 'fields', 'mirror', 'towers', 'canyon')
src = open('../game/build.py').read(); G = {}; exec(src[src.index('GL = "'):src.index('def panel(')], globals())      # the letters and the drawings' format, from the canyon test
GL += '?'; F['?'] = '71202'; C = {}; MAP = (dict(G=0, Y=1, B=2, R=3), dict(G=1, Y=0, B=2, R=3)); FG = (1, 0)
L_ = GL.index
def codes(s): return bytes(L_(c) for c in s)
def text(s): return 'db ' + ','.join(str(x) for x in codes(s)) + ',$FF'
def glyph(ch, css=0): return [sum((FG[css] if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
RAVEN = ["..RR..", ".RRRR.", "RYRRYR", "RRYYRR", ".RYYR.", "..YY.."]
CALLS = [(0, 'VIXEN HERE. ALL GUNS', 'ON MY MARK. FIRE!'), (1, 'I HEAR THEM ALL, KIT.', 'JUST SHOOT NEAR THEM.'), (2, 'GET BEHIND ME.', 'NOTHING GETS PAST.'), (3, 'ONE SHOT IS PLENTY.', '... DONE.'), (0, 'KIT! GET OUT OF THERE!', 'TAKE THE NEXT SHIP.'), (0, 'NO! KIT!', 'FOX FIVE, ANSWER ME.'), (1, 'NEW SHIP, SAME FOX.', 'GO GET THEM, KIT!')]


def csum(b):
    e = d = 0
    for x in b: e = (e + x) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
    return d << 8 | e
def zasm(src_, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src_, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm.log', 'w')); sym = {}
    for l in open('build/%s.sym' % out):
        p = l.split()
        if len(p) >= 2:
            try: sym[p[1]] = int(p[0], 16)
            except ValueError: pass
    return sym
def packed(a): return np.packbits(np.stack([a >> 1, a & 1], -1).reshape(a.shape[0], -1).astype(np.uint8), axis=1)
def message(m):
    who, *L = m; assert len(L) == 2 and all(len(s) <= 27 for s in L), m; return bytes([who]) + b''.join(codes(s) + b'\xff' for s in L)


SIGHT5 = ["XXXX.......XXXX", "X.............X", "X.............X", "...............", ".......X.......", "...............", "X.............X", "X.............X", "XXXX.......XXXX"]      # thin, and open in the middle: it must not hide what it is aimed at
def ringed(rows, core, rim):
    """the sight: its colour, and all round it another.  A background can hide one of them, never both"""
    m = np.pad(np.array([[c == 'X' for c in r] for r in rows]), ((1, 1), (3, 2))); g = np.zeros_like(m)
    for dy, dx in [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]: g |= np.roll(m, (dy, dx), (0, 1))
    g[4:7, 9:12] = False                                      # the middle dot has no rim: a small enemy shows round it
    return [''.join(core if a else rim if b else '.' for a, b in zip(x, y)) for x, y in zip(m, g)]
def turn():
    """the arrow that says which way to turn: solid, 21 x 13, dark all round so that no scenery can swallow it"""
    m = np.zeros((13, 21), bool)
    for y in range(-5, 6): m[6 + y, 1:10] = abs(y) <= 1; m[6 + y, 9:20] |= np.arange(11) < 2 * (6 - abs(y)) - 1
    g = np.zeros_like(m)
    for dy, dx in [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]: g |= np.roll(m, (dy, dx), (0, 1))
    return [''.join('Y' if a else 'B' if b else '.' for a, b in zip(x, y)) for x, y in zip(m, g)]
CELL = ["BBBBBBBBBBBBBB", "BYYYYYYYYYYYYB", "BYYYYYxxYYYYYB", "BYYYYYxxYYYYYB", "BYYYxxxxxxYYYB", "BYYYxxxxxxYYYB", "BYYYYYxxYYYYYB", ".BYYYYxxYYYYB.", ".BYYYYYYYYYYB.", "..BBYYYYYYBB..", "....BBYYBB....", "......BB......"]      # a shield with a cross on it
def cell(x): return [r.replace('x', x) for r in CELL]
def ranks():
    """CUB, FOX, ACE: 8 cells by 12 rows each, in colour set 0"""
    o = b''
    for w, c in (('CUB', 'GGG'), ('FOX', 'YYG'), ('ACE', 'YYR')):
        g = np.array([list(''.join(r)) for r in hud.big(w, 9.4, 11, c, 'B', 'R', .15)]); p = np.full((12, 32), 2); h, n = min(12, g.shape[0]), min(32, g.shape[1]); x = (32 - n) // 2
        for y in range(h):
            for i in range(n):
                if g[y, i] in 'GYBR': p[y, x + i] = 'GYBR'.index(g[y, i])
        o += packed(p).tobytes()
    return o


def data(css):
    """-> the 10K for $C000 in one colour set, symbols (the same for both sets)"""
    C.clear(); C.update(MAP[css]); out = bytearray(2); sy = {}; k = hud.S1 if css else {c: c for c in 'GYBR'}
    def put(name, b): sy[name] = 0xC000 + len(out); out.extend(b)
    def table(name, items):
        at = []
        for b in items: at.append(0xC000 + len(out)); out.extend(b)
        put(name, b''.join(bytes((a & 255, a >> 8)) for a in at))
    table('A_BURST', [art(blast(w, h, q, w), 0) for w, h in ((12, 8), (20, 14), (32, 22)) for q in (.12, .42, .72)])
    table('A_BALL', [art(disc(w, h, c)) for w, h, c in ((4, 3, 'R'), (4, 3, 'RY'), (6, 5, 'RY'), (8, 6, 'RYY'), (12, 8, 'RYG'), (16, 11, 'RYYG'), (16, 11, 'RYYG'))])
    table('A_CELL', [art(["BBBBBBBB", "BYYYYYYB", "BYYYYYYB", ".BYYYYB.", "..BYYB..", "...BB..."], 0), art(cell('B'), 0), art(cell('R'), 0)])
    put('A_SIGHT', art(ringed(SIGHT5, 'Y', 'B'))); put('A_LOCK', art(ringed(SIGHT5, 'R', 'Y'))); put('A_RIGHT', art(turn(), 0)); put('A_LEFT', art([r[::-1] for r in turn()], 0))
    p = Pic('B', css); hud.hud(p, css, 0, 1.0, 0, None, wing=()); a = p.a[52:].copy(); a[2:7, 103:] = 2; a[8:11, :28] = a[8:11, 80:] = 2; put('A_PANEL', packed(a).tobytes())
    w = b''
    for i in range(16):
        q = Pic('B', css); q.a[:] = 2
        for j in range(4): q.art(["Y..Y", "YYYY", ".YY."] if i >> j & 1 else ["R..R", "RRRR", ".RR."], 32 + 5 * j, 0, hud.S1 if css else None)
        w += packed(q.a[:3, 32:52]).tobytes()
    put('WINGART', w); w = b''
    for i in range(6): q = Pic('B', css); q.a[:] = 2; hud.ships_left(q, i, hud.S1 if css else None); w += packed(q.a[54:62, 60:68]).tobytes()
    put('NUMART', w)
    f = b''; hud.FACE[5:] = [RAVEN]
    for i in range(6): q = Pic('B', css); hud.hud(q, css, 0, 1, 0, (i, (' ', ' '))); f += packed(q.a[52:, :12]).tobytes()
    put('FACES', f); table('A_CALLS', [message(m) for m in CALLS]); put('RANKS', ranks())
    put('BALLT', bytes(min(64, round(64 * (i / 24) ** 1.7)) for i in range(1, 26))); put('recip', bytes([0] + [min(255, round(256 / n)) for n in range(1, 60)]))
    put('CFX', bytes(((0x55, 0xDD, 0x67), (0x00, 0xCC, 0x23))[css])); g, y = (0xFF, 0x3F, 0x0F, 0x03, 0x00), (0xFF, 0x7F, 0x5F, 0x57, 0x55)
    put('BARG', bytes((g, y)[css])); put('BARY', bytes((y, g)[css])); put('FONT', bytes(x for ch in GL for x in glyph(ch, css)))
    assert len(out) <= NDATA * UNIT - 384, len(out); return out, sy


def sheet(s, base, names, part):
    """a segment's 2K (main.asm: SEG)"""
    b = bytearray(UNIT); ix = names.index; b[0:3] = bytes((base & 255, base >> 8 & 255, base >> 16)); k0, k1, me, last, chk = part; base += k0 * s.nv; b[0:3] = bytes((base & 255, base >> 8 & 255, base >> 16)); b[3:5] = bytes((k1 - k0 & 255, k1 - k0 >> 8)); jobs = [t for t in s.targets if t.job]; boss = [t for t in jobs if t.kind == s.boss]
    b[5:14] = bytes((s.nv, (ix(s.next) if s.next else 255) if last else me + 1, ix(s.alt) if s.alt else 255, s.flags | 8 * (k0 > 0) | 16 * s.red, s.need or len(jobs), len(s.targets), boss[0].id if boss else 0, max(0, (boss[0].hp - 1).bit_length() - 4 if boss and boss[0].hp > 20 else 0), chk))
    b[16:48] = bytes(s.groups)
    for i, t in enumerate(s.targets): b[48 + 3 * i:51 + 3 * i] = bytes((t.hp, t.pts, getattr(t, 'gno', 0) | (128 if t.job else 64 if t.kind in ('rook', 'talon') and t.hp > 4 and getattr(t, 'cell', True) else 0)))
    a = 1024 + 32; assert len(s.says) <= 16
    for i, m in enumerate(s.says): e = message(m); b[1024 + 2 * i:1026 + 2 * i] = bytes(((0x4000 + a) & 255, (0x4000 + a) >> 8)); b[a:a + len(e)] = e; a += len(e)
    assert a <= UNIT and len(b) == UNIT; return bytes(b)


def scores():
    b = b'FOXTALES' + bytes([1])
    for n, v, st in (('VIX', '201150', 8), ('FEN', '176300', 8), ('SIL', '150000', 8), ('COR', '120500', 7), ('KIT', '096450', 6), ('FOX', '064000', 5), ('CUB', '032000', 3), ('PUP', '012500', 2)): b += codes(n) + bytes(map(int, v)) + bytes([st])
    c = 0x5A
    for x in b: c = (x + c) & 255; c = (c << 1 | c >> 7) & 255
    return b + bytes([c])
def pattern():
    b = bytearray(b'FOXFLY01'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    return bytes(b)


def soundtrack(k, n, beam):
    """-1/0/+1 at every latch write (tools/native5.py); only the spoken lines are rounded to three levels"""
    import native5 as native, fizz
    exe = os.path.abspath('../build/quant.exe'); os.makedirs('build/q', exist_ok=True); assert os.path.exists(exe), 'run ../build.py once'
    T = (np.array(k.lat, np.int64)[None] + np.arange(n)[:, None] * K.PACKET).ravel(); end = n * K.PACKET; t = T / 3546894.0; gap = np.diff(np.append(T, end)) / 3546894.0; q = native.render(t + gap / 2); sp = native.speech()
    def one(c):
        a, b, y = c; i, j = np.searchsorted(t, (a, b)); tt = (T[i:j + 1] - T[i]).astype(np.int32); x = np.append(y, np.zeros(400)).astype(np.float32); fn = 'build/q/' + hashlib.md5(tt.tobytes() + x.tobytes() + beam.encode()).hexdigest()[:16]
        if not os.path.exists(fn): tt.tofile(fn + '_t'); x.tofile(fn + '_i'); subprocess.check_call([exe, fn + '_i', fn + '_t', fn + '_o', beam, '2500', '1', '8', '1'], stdout=subprocess.DEVNULL); os.remove(fn + '_t'); os.remove(fn + '_i'); os.replace(fn + '_o', fn)
        r = np.fromfile(fn, np.int8); ex = np.array([np.abs(y[max(0, int((v - t[i]) * SR) - 700):int((v - t[i]) * SR) + 700]).max(initial=0) for v in t[i:j]]); return i, j, np.where(ex < .05, 0, r)
    with ThreadPoolExecutor(4) as e:
        for i, j, r in e.map(one, sp): q[i:j] = r
    e = end / 3546894.0; g = (np.arange(int(e * fizz.R)) + .5) / fizz.R; s = fizz.seconds(fizz.played(q, t, e), native.render(g)); d = s[:, 0] - s[:, 1]
    d = np.array([v for i, v in enumerate(d) if not any(a < i + 1 and b > i for a, b, _ in sp)]); print('  film: sound over fizz %.0f dB, worst second %.0f (outside the %d spoken lines, %.1f s)' % (np.median(d), d.min(), len(sp), sum(b - a for a, b, _ in sp)))
    assert np.median(d) > 12 and d.min() > 9, ('the film would sound scratchy: see tools/native.py', np.argsort(d)[:8], np.sort(d)[:8]); return q.reshape(n, len(k.lat))
WIN = dict(tally=[(2, 14, 6, 5), (8, 22, 2, 5), (16, 22, 2, 5), (8, 30, 3, 5), (8, 38, 3, 5), (8, 46, 3, 5), (22, 46, 4, 12), (2, 55, 7, 5)], tales=[(4, 14 + 6 * i, 8, 5) for i in range(8)])      # column, row, pairs of cells, rows: the engine writes here (front.asm), the film does not
def windows(k):
    """the player's lists: where in the kernel each word of a window is copied (player.asm: TABR)"""
    o = bytearray(0x110); w = lambda v: bytes((v & 255, v >> 8))
    for i, n in enumerate(('tally', 'tales')):
        a = 0x4000 + len(o); o[0xF0 + 2 * i:0xF2 + 2 * i] = w(a); r = b''; l = b''
        for x, y, ws, h in WIN[n]:
            assert not x & 1; r += w(0x7000 + y * 32 + x) + bytes((ws, h))
            for j in range(h):
                for c in range(ws): l += w(k.org + k.pat[0x7000 + (y + j) * 32 + x + 2 * c])
        t = w(0x7800 + 2 + len(r) + 2) + r + w(0) + l; assert len(t) <= 800, len(t); o += t
    assert len(o) <= UNIT; return bytes(o)
def player(defs): open('build/player.asm', 'w').write(''.join('%s equ %d\n' % kv for kv in defs.items()) + ' include "../src/player.asm"\n'); return zasm('build/player.asm', 'player')
def film(res, sec0):
    """-> player, kernel, clip table, the film for sector sec0 on"""
    import cuts
    defs = dict(res, PSECS=5, KERN_ORG=KERN_ORG, KERN_SECS=1, KERN_SUM=0x1234, ABASE=K.ABASE); sym = player(defs); S = dict(STACK=sym['STACK'], ktail=sym['ktail'], KTAIL_T=sym['KTAIL_T'], slow=sym['slow'], nextk=sym['nextk'], SLOW_T=K.ENTRY_T + sym['SLOW_X']); a, b, ns = K.KINDS['HI']; plain = K.ENTRY_T; K.ENTRY_T += sym['IRQ_X']
    k = K.Kernel('HI', KERN_ORG, a, b, ns, S, TOK); code = bytes(k.code); code += bytes(-len(code) % 512); assert KERN_ORG + len(code) <= sym['EXT'] and len(code) <= 8 * UNIT and sym['EXT'] + 6 * sym['MAXEXT'] <= k.buf, hex(k.buf)
    defs.update(KERN_SECS=len(code) // 512, KERN_SUM=csum(code)); s2 = player(defs); assert all(s2[n] == sym[n] for n in ('ktail', 'slow', 'nextk', 'cend')); pl = open('build/player.bin', 'rb').read(); assert len(pl) <= 0xA00, len(pl); lib = [s2['start']]
    assert pl[3] == 0xC3
    L = [(i, v) for i, (c, v) in enumerate(k.layout) if c == 'L']; D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {w: j for j, w in enumerate(k.lat)}; lpos = np.full(len(k.lat), -1)
    for i, w in L: lpos[order[w]] = i
    for ad, w in k.mt.items(): lpos[order[w]] = D[ad]
    assert (lpos >= 0).all(); bb = K.ABASE - k.lenb; PA = np.array([D[K.ABASE + i] for i in range(k.lena)]); PB = np.array([D[bb + i] for i in range(k.lenb)]); PN = [D[k.buf], D[k.buf + 1]]
    ln = (np.array(k.lat) - 22) // K.LINE; f1 = ln >= K.FL; row = np.clip((ln % K.FL - K.PIC) // 3, 0, 63); old = ~f1 & (row >= 44)        # the bottom 20 rows change a field later
    fr = cuts.full(); pics = [pack(a) for a, _ in fr]; css = np.array([c for _, c in fr]); q = soundtrack(k, len(pics), '16' if '--quick' in sys.argv else '64'); SPK = np.array([0x00, 0x01, 0x20], np.uint8); tab = bytearray(windows(k).ljust(UNIT, b'\0')); body = bytearray(); p0 = 0
    for ci, (name, L, fire, miss, _) in enumerate(cuts.CLIPS):
        n = sum(x[1] for x in L); sec = sec0 + len(body) // 512; tab[ci * 16:ci * 16 + 16] = bytes([sec & 255, sec >> 8 & 255, sec >> 16, 12, 255, 0, 0, 0, 0, IGN, IGN, IGN, IGN, fire, miss, 0]); body += pics[p0][:1408] + bytes(128)
        for p in range(p0, p0 + n):
            d = np.zeros(k.nsec * 512, np.uint8); c = np.where(old, css[max(p0, p - 1)][row], css[p][row]); d[lpos] = 0x08 | c << 4 | SPK[q[p] % 3]; d[PB] = np.frombuffer(pics[p][1408:], np.uint8)
            if p + 1 < p0 + n: d[PA] = np.frombuffer(pics[p + 1][:1408], np.uint8); nk = k.org
            else: nk = 0x8003
            d[PN[0]], d[PN[1]] = nk & 255, nk >> 8; body += d.tobytes()
        p0 += n; print('  clip %d %-8s %4d pictures %5.1f s' % (ci, name, n, n * PIC))
    assert (sec0 * 512 + len(body)) <= 16384 * UNIT; return pl, code, bytes(tab), bytes(body)


def main():
    import stagelib
    for d in ('build', 'release'): os.makedirs(d, exist_ok=True)
    segs = []; names = []; firsts = []; sets = []; bins = stagelib.film()
    for i, m in enumerate(stagelib.STAGES):
        S = stagelib.stage(m).SEGS; firsts.append(len(segs)); sets.append(S[0].css); own = S[0].name
        for s in S:
            assert s.css == S[0].css and s.name not in names; e = [0, *s.cuts, s.n]
            for j in range(len(e) - 1): names.append(s.name if j == 0 else '%s+%d' % (s.name, j)); own = names[-1] if j or s.chk or s is S[0] else own; segs.append((s, (e[j], e[j + 1], len(names) - 1, j == len(e) - 2, names.index(own))))
    d0, sy = data(0); d1, sy1 = data(1); assert sy == sy1; pat = pattern(); a = b = 0
    for x in pat: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
    ident = zlib.crc32(bytes(d0 + d1) + b''.join(open(f, 'rb').read() for f in ['tools/cuts.py', 'tools/native5.py'] + ['src/' + f for f in sorted(os.listdir('src'))]) + ''.join(open(x + '.key').read() for x in bins).encode()) & 0xFFFF
    for d in (d0, d1): d[:2] = bytes((ident & 255, ident >> 8))
    FILM = (SEGU + len(segs) + 1) & ~1; print('drawings and tables: %d of %d bytes; %d segments' % (len(d0), NDATA * UNIT - 384, len(segs)))
    E = dict(sy, IDENT=ident, DATAID=ident, PATSUM=b << 8 | a, SCOREU=SCOREU, RESU=RESU, ENGU=ENGU, PLAYU=PLAYU, KERNU=KERNU, CLIPU=CLIPU, PATU=PATU, DATAU=DATAU, SEGU=SEGU, **FIX, LIVESEG=names.index('dog'), DEMOLEN=800, L_A=L_('A'))
    open('build/equ.inc', 'w').write(''.join('%s equ %d\n' % kv for kv in E.items()))
    T = dict(t_from='FLY FROM STAGE', t_pick='LEFT AND RIGHT, THEN FIRE', t_extra='ONE MORE SHIP ', t_name='YOUR NAME FOR THE TALES', t_pick2='UP AND DOWN, FIRE FOR NEXT', t_home='HOME', s_press='PRESS FIRE TO FLY', s_group='WHOLE FLOCK! 1000', s_blank=' ' * 14,
             s_low='SHIELD LOW! ', s_help='PRESS W FOR HELP', s_cell='CATCH THE SHIELD', s_got='SHIELD UP! ', s_lost='SHIP LOST', s_new='NEW SHIP', s_left=' SHIPS LEFT', s_last='LAST SHIP! ', s_none='NO SHIPS LEFT')
    db = lambda n, v: '%s: db %s\n' % (n, ','.join(map(str, v))); sc = scores()
    open('build/front.inc', 'w').write(''.join('%s: %s\n' % (n, text(s)) for n, s in T.items()) + 't_names:\n' + ''.join(' %s\n' % text(stagelib.stage(m).SEGS[0].title[1]) for m in stagelib.STAGES) + db('STAGES', firsts) + db('DEMOS', [names.index(x) for x in DEMO]) + db('WINGS', WING) + db('SETS', sets) + db('sc_first', sc))
    sym = zasm('src/main.asm', 'main'); mb = open('build/main.bin', 'rb').read(); res = mb[:sym['resend'] - 0x4800]; eng = mb[0x3800:]; print('resident %d of %d bytes, engine %d of %d' % (len(res), RESN * UNIT, len(eng), 0x1C00)); assert len(res) <= RESN * UNIT
    names_ = {n: sym[n] for n in ('go_eng', 'r_dead', 'r_sdhc', 'r_clip', 'r_next', 'joyok')}; names_.update(FIX); fk = hashlib.md5(repr((names_, FILM, WIN, '--quick' in sys.argv)).encode() + b''.join(open(f, 'rb').read() for f in ['tools/cuts.py', 'tools/s2.py', 'tools/native5.py', 'src/player.asm', 'src/pprim.asm', '../tools/tune.py', '../tools/sound.py', '../tools/shots.py', '../tools/kernel.py'])).hexdigest(); fc = 'build/filmbin.pkl'; k0, fv = pickle.load(open(fc, 'rb')) if os.path.exists(fc) else (0, 0)
    if k0 != fk: fv = film(names_, FILM * 4); pickle.dump((fk, fv), open(fc, 'wb'))
    pl, code, tab, body = fv; body = bytearray(body)
    body += bytes(-len(body) % UNIT); base = FILM + len(body) // UNIT; sheets = []; at = base
    for s, p in segs:
        sheets.append(sheet(s, at, names, p))
        if p[3]: at += s.n * s.nv
    total = at + 2; total += total & 1; screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32])
    B = dict(s_title='FOX FORCE FIVE', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='FOXFORCE.DAT: COPY IT AGAIN', s_eold='FOXFORCE.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nRES equ $4800\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, RESU, RESN, ident) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in B.items()))
    zasm('src/boot.asm', 'boot'); boot = open('build/boot.bin', 'rb').read(); assert len(boot) <= BSECS * 512, len(boot)
    msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO FOXFORCE.DAT'), msg('CARD READ ERROR'), msg('WRONG FOXFORCE.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/FOX5.VZ', '0x7B00', 'FOXFIVE'])
    h = bytearray(FILM * UNIT)
    def put(u, b, n): assert len(b) <= n * UNIT, (u, len(b)); h[u * UNIT:u * UNIT + len(b)] = b
    h[:8] = b'FOXFORCE'; h[8:10] = bytes((ident & 255, ident >> 8)); h[512:512 + len(boot)] = boot; put(SCOREU, sc, 1); put(RESU, res, RESN); put(ENGU, eng, 4); put(PLAYU, pl, 2); put(KERNU, code, 8); put(CLIPU, tab, 1); put(PATU, pat, 1); put(DATAU, d0, NDATA); put(DATAU + NDATA, d1, NDATA); put(SEGU, b''.join(sheets), len(segs))
    for i, (u, n) in enumerate(((PLAYU, 2), (CLIPU, 1), (KERNU, 8), (ENGU, 4))):       # what res.asm (r_prog) checks before it runs them
        c = csum(h[u * UNIT:(u + n) * UNIT:16]); o = RESU * UNIT + sym['r_sums'] - 0x4800 + 2 * i; h[o:o + 2] = bytes((c & 255, c >> 8))
    with open('release/FOXFORCE.DAT', 'wb') as f:
        f.write(h); f.write(body)
        for x in bins:
            with open(x, 'rb') as g: shutil.copyfileobj(g, f, 1 << 22)
        f.write(bytes(total * UNIT - f.tell()))
    assert os.path.getsize('release/FOXFORCE.DAT') == total * UNIT; print('FOXFORCE.DAT %.1f MB, %d enemies, %.0f s of film' % (total * UNIT / 1e6, sum(len(s.targets) for s, p in segs if p[3]), sum(n for _, n in __import__('cuts').LIST) * PIC))


if __name__ == '__main__': main()
