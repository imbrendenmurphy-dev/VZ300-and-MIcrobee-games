#!/usr/bin/env python3
"""py build.py    builds HADAL.VZ and HADAL.DAT into release/.  The stage is filmed again only if its film (tools/film.py, paint.py) has changed.

HADAL.DAT, in units of 2K:   0 a sector of magic and boot.asm   2 the engine   6 a test pattern   7 the game   18 the saved log, two sectors   20 the film, a unit a picture: 56 rows of 32 bytes, then 256 bytes that belong to it (META in src/game.asm; `meta` here)."""
import os, sys, subprocess, zlib
import time, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import mkzip, score, sound, wide, road, tall, stages as St, script as Sc, cine, foes, ours, hurt
from paint import GL, FONT, pack
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; MAINU, MAINN, PATU, DATAU, NDATA, FILMU = 2, 4, 6, 7, 11, 20; SAVEU = 18; ART = 0x6700 + 164
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in FONT[ch]]
BAR = [[0b01010110] * 5, [0b11111110] * 5, [0b10101010] * 2 + [0b00001010] + [0b10101010] * 2]     # a piece of shield; of the fish; nothing
word = lambda b: 'db ' + ','.join(map(str, b)); line = lambda s, n=32: word(GL.index(c) for c in s.ljust(n)[:n])
def syms(n): return {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % n) if len(l.split()) == 2}
def zasm(src, out, org=0x4000):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm_%s.log' % out, 'w')); b = open('build/%s.bin' % out, 'rb').read()
    if out == 'main': k = syms(out)['phase'] - org; assert b[k] | b[k + 1] << 8 == k + org, 'the two passes differ'
    return b
def sprite(rows, key, shifts=(0, 2)):
    w = len(rows[0]); n = -(-(w + max(shifts)) // 4); out = b''
    for sh in shifts:
        for r in rows:
            r = ('.' * sh + r + '.' * 8)[:n * 4]
            for c in range(n):
                m = v = 0
                for ch in r[c * 4:c * 4 + 4]: m = m << 2 | (3 if ch == '.' else 0); v = v << 2 | (0 if ch == '.' else key[ch])
                out += bytes((m, v))
    sz = n * len(rows) * 2; return bytes((n, len(rows), len(shifts) == 4, sz & 255, sz >> 8)) + out
def blast(i):
    """an explosion, six pictures; then a spark, two"""
    if i < 6: n, r, hole = 16, (3, 5.2, 6.6, 7.4, 7.8, 8)[i], (0, 0, 2, 4.2, 6, 7.2)[i]; h = 12
    else: n, h, r, hole = 8, 6, (3.4, 3.8)[i - 6], (0, 2.6)[i - 6]
    rg = np.random.default_rng(i); a = []
    for y in range(h):
        s = ''
        for x in range(n): e = np.hypot(x - n / 2 + .5, (y - h / 2 + .5) * 1.35) + rg.random() * 1.6 * (i > 0); s += '.' if e > r or e < hole else ('y' if e < r * .62 or i in (0, 6, 7) else 'r')
        a.append(s)
    return a
def trim(g): k = np.nonzero((g != 255).any(1))[0]; return g[k[0]:k[-1] + 1], int(k[0])
def bigdraw(m, c, q, r, css):
    """the big one at picture q of its clip, packed: 0 clear, 1 the light one, 2 dark, 3 red"""
    g, down = trim(foes.KINDS[m][2](q, css, any(Sc.bfire(m, c, q + j) for j in range(9)))); n = -(-(g.shape[1] + 2) // 4); g4 = np.full((len(g), n * 4), 255, np.uint8); s = r[0] & 2; g4[:, s:s + g.shape[1]] = g; b = pack(np.where(g4 == 255, 0, np.where(g4 < 2, 1, g4))).tobytes(); assert len(b) <= 184, (m, c, q, len(b)); return b, n, down
FX = 'SHOT HIT GONE HURT BOOM SPIT SNAP WARN START GLANCE BEAT POD PING BHIT FOE TICK FOUND SONG CHIME PFFT'.split()
def meta(z, ev, dx, phi, on, i):
    m_, clip, t = Sc.WHERE[i]; css = int(z['css'][i]); c = Sc.cells(z['sol'][i:i + 1])[0]; m = bytearray(256); m[:112] = np.packbits(c, axis=1).tobytes(); m[112] = 16 * css; m[142:146] = b'\xff\0\0\0'; m[115], m[114], pit2 = map(int, z['snd'][i])
    if m_ < 0:
        sfx = FX[int(cine.DEMO['sfx' + clip[4:]][t]) - 1] if clip[:4] == 'demo' and cine.DEMO is not None and cine.DEMO['sfx' + clip[4:]][t] else {('open', 178): 'BOOM', ('open', 304): 'BEAT', ('open', 340): 'BEAT', ('open', 376): 'BEAT'}.get((clip, t), 'BOOM' if clip[:4] == 'gone' and t < 90 and t % 14 == 0 else 'TICK' if clip == 'cont' and t % 25 == 0 else 0); m[113] = FX.index(sfx) + 1 if sfx else 0; return bytes(m)
    sfx, shake = St.cue(m_, clip, t); m[113] = (FX.index(sfx) + 1 if sfx else score.voice(m_, t, on[i], z['kid'][i], Sc.big(m_, clip, t))) | 128 * bool(shake)
    for k in range(2): m[120 + 8 * k] = int(dx[i, k]) & 255                                # (they move, drawn or not)
    both = on[i, 0] and on[i, 1]; pk = bytearray(); A, B = foes.QUICK[m_][z['kid'][i][0]], foes.SLOW[m_][z['kid'][i][1]]
    for k in range(3):
        o = 116 + 8 * k
        if k < 2:
            if not on[i, k]: continue
            f = Sc.jfire(m_, t) if k else False; g = B(t, css, any(Sc.jfire(m_, t + j) for j in range(0, 14, 2))) if k else A(t, css); g, down = trim(g); b, n = foes.masked(g, 2 * int(phi[i, k])); move = int(dx[i, k]) & 255
        else:
            r = Sc.big(m_, clip, t); nx_ = Sc.big(m_, clip, (t & ~1) + 2)                  # the drawing for two pictures comes in halves, in the two before them
            if nx_:
                q = (t & ~1) + 2; b, n, down = bigdraw(m_, clip, q, nx_, css); h = b[92 * (t & 1):92 * (t & 1) + 92]; assert not on[i].any(), ('the big one wants the place', m_ + 1, clip, t)
                if h: to = 0xEE00 + 0x100 * (q >> 1 & 1) + 92 * (t & 1); m[122], m[130], m[163] = to & 255, to >> 8, len(h); m[164:164 + len(h)] = h
            if r is None: break
            b, n, down = bigdraw(m_, clip, t & ~1, r, css); a = 0xEE00 + 0x100 * (t >> 1 & 1); m[140], m[141] = (r[0] >> 1) & 255, r[1] & 255; m[132:138] = bytes((a & 255, a >> 8, n, len(b) // n, 0, int(Sc.bfire(m_, clip, t)))); m[139] = down; break
        rows = len(b) // n // 2; m[o + 7] = down
        if both:                                                                           # packed: 0 clear, 1 the light one, 2 dark, 3 red
            g4 = np.full((rows, n * 4), 255, np.uint8); sh = 2 * int(phi[i, k]); g4[:, sh:sh + g.shape[1]] = g; g4 = np.where(g4 == 255, 0, np.where(g4 < 2, 1, g4)); a = ART + len(pk); pk += pack(g4).tobytes(); m[o:o + 6] = bytes((a & 255, a >> 8, n, rows, move, int(f))); assert len(pk) <= 92; m[163] = len(pk); m[164:164 + len(pk)] = pk; continue
        assert len(b) <= 92; m[164:164 + len(b)] = b; m[o:o + 6] = bytes((ART & 255, ART >> 8, n, rows, move, int(f)))
    if clip in '123': m[142:146] = bytes(z['box'][i].tolist())
    m[138] = pit2; e = ev[i]; m[146] = len(e)
    for j, v in enumerate(e): m[147 + 4 * j:151 + 4 * j] = bytes(int(q) & 255 for q in v)
    return bytes(m)
def struck(a): return hurt.one(*a)
def tallshot(a): return tall.one(*a)
def shoot(a): n, c, i = a; return road.one(int(c), i) if n == 'road' else cine.one(c, i) if n == 'cine' else St.reel.one(int(n[4:]) - 1, c, i)
def films():
    """each mile is filmed again only if what it is painted with has changed"""
    from concurrent.futures import ProcessPoolExecutor
    rd = lambda n: open('tools/%s.py' % n, 'rb').read(); out = []; ex = None
    for n, clips in [('cine', cine.CLIPS)] + [('mile%d' % (k + 1), [q for q in Mo.LENS if q[0] in '123x']) for k, Mo in enumerate(St.MODS)] + [('road', [(str(m), road.LEN) for m in road.MILES])]:
        now = '%08x' % zlib.crc32(b''.join(rd(q) for q in ('paint', 'scene', n) + (('more' + n[4:],) if n[:4] == 'mile' else ()) + (('more2',) if n == 'mile3' else ()) + (('reel',) if n[:4] == 'mile' else ()) + (('film',) if n in ('mile1', 'cine') else ()) + (('ours', 'foes', 'intro', 'reel', 'outs', 'story', 'coast') + tuple('mile%d' % q for q in range(1, 7)) + tuple('more%d' % q for q in range(1, 7)) if n == 'cine' else ()))+ (open('tools/demo.npz', 'rb').read() if n == 'cine' and os.path.exists('tools/demo.npz') else b'') + repr(clips).encode()); f = 'build/f_%s.npz' % n
        if not os.path.exists(f) or not os.path.exists(f + '.crc') or open(f + '.crc').read() != now:
            ex = ex or ProcessPoolExecutor(6); r = list(ex.map(shoot, [(n, c, i) for c, k in clips for i in range(k)], chunksize=16)); np.savez_compressed(f, img=np.stack([q[0] for q in r]), sol=np.stack([q[1] for q in r]), css=np.array([q[2] for q in r]), box=np.array([q[3] for q in r], np.uint8)); open(f + '.crc', 'w').write(now); print('filmed', n, len(r), time.strftime('%T'), flush=True)
        out.append(np.load(f)); g = 'build/h_%s.npz' % n; now += '%08x' % zlib.crc32(rd('hurt') + rd('film'))
        if n[:4] == 'mile' and (not os.path.exists(g) or open(g + '.crc').read() != now): ex = ex or ProcessPoolExecutor(6); m = int(n[4:]) - 1; r = list(ex.map(struck, [(m, c, i) for c, k in clips if c in '123' for i in range(k)], chunksize=16)); np.savez_compressed(g, img=np.stack(r)); open(g + '.crc', 'w').write(now); print('and hit', n, len(r), flush=True)
    none = dict(img=np.zeros((Sc.TN, 56, 128), out[0]['img'].dtype), sol=np.zeros((Sc.TN, 56, 128), out[0]['sol'].dtype), css=np.zeros(Sc.TN, out[0]['css'].dtype), box=np.tile(np.array([[255, 0, 0, 0]], np.uint8), (Sc.TN, 1))); out.insert(1, none)      # (the flights: tallfilm)
    return {k: np.concatenate([q[k] for q in out]) for k in ('img', 'sol', 'css', 'box')}
def tallfilm():
    """the flights, 112 rows, a film for each mile: pictures, what is solid, colours, between which rows the camera may be"""
    from concurrent.futures import ProcessPoolExecutor
    out = []; ex = None
    for m, Mo in enumerate(St.MODS):
        L = [(m, c, i) for c, n in Mo.LENS if c not in '123x' for i in range(n)]; k = str(m + 1); now = '%08x' % zlib.crc32(b''.join(open('tools/%s.py' % n, 'rb').read() for n in ('tallkit', 'tall', 'tall' + k, 'paint', 'scene', 'reel', 'mile' + k) + (('film',) if m == 0 else ('more3',) if m == 2 else ())) + str(len(L)).encode()); f = 'build/f_tall%s.npz' % k
        if not os.path.exists(f + '.crc') or open(f + '.crc').read() != now:
            ex = ex or ProcessPoolExecutor(6); r = list(ex.map(tallshot, L, chunksize=16)); np.savez_compressed(f, img=np.stack([q[0] for q in r]), sol=np.stack([q[1] for q in r]), css=np.array([q[2] for q in r], np.uint8), lim=np.array([q[3] for q in r], np.uint8)); open(f + '.crc', 'w').write(now); print('filmed tall' + k, len(r), time.strftime('%H:%M:%S'), flush=True)
        out.append(np.load(f))
    t = {k: np.concatenate([q[k] for q in out]) for k in ('img', 'sol', 'css', 'lim')}; assert len(t['img']) == Sc.TN; return t
def tallunits(t, film):
    """two units a picture: the upper half, what belongs to it, the lower half, the same again"""
    im = pack(t['img']); c = np.packbits(Sc.cells4(t['sol']).reshape(Sc.TN, -1), axis=1); out = bytearray()
    for j in range(Sc.TN): m = bytearray(film[(Sc.T0 + j) * UNIT + 1792:(Sc.T0 + j + 1) * UNIT]); assert m[142] == 255; m[:112] = c[j].tobytes(); m[143:145] = bytes(t['lim'][j].tolist()); out += im[j, :56].tobytes() + m + im[j, 56:].tobytes() + m
    return bytes(out)
def chunk(a):
    lo, hi, z, ev, dx, phi, on = a; im = pack(z['img']).astype(np.uint8); full = dict(z); film = bytearray()
    class Off:
        def __init__(s, v): s.v = v
        def __getitem__(s, k): return s.v[slice(k.start - lo, k.stop - lo) if isinstance(k, slice) else k - lo]
    w = {k: Off(v) for k, v in z.items()}
    for i in range(lo, hi): film += im[i - lo].tobytes() + meta(w, ev, dx, phi, on, i)
    return bytes(film)
def strip(z, n, t):
    """the film of the miles, every picture with what belongs to it"""
    from concurrent.futures import ProcessPoolExecutor
    z['box'] = z['box'].copy(); z['css'] = z['css'].copy(); z['css'][Sc.T0:Sc.T0 + Sc.TN] = t['css']; ev, dx, phi, on, worst = Sc.make(z['sol'], t['sol']); tf, tb, tr = Sc.ways_tall(t['sol']); 
    for m in range(6):
        for low in (0, 1):
            r = np.array([q - Sc.T0 for q in Sc.route(m, low) if q < Sc.T0 + Sc.TN]); k_ = tb[low][r].sum((1, 2)); print('mile %d, %s: narrowest %d at %s' % (m + 1, 'low' if low else 'high', k_.min(), Sc.WHERE[Sc.T0 + int(r[k_.argmin()])])); assert k_.min() or os.environ.get('ANYWAY'), ('no way through', Sc.WHERE[Sc.T0 + int(r[np.nonzero(k_ == 0)[0][-1]])])
    z['kid'] = Sc.KID.copy(); assert not any((z['box'][i][0] < 255) for i in range(n) if Sc.WHERE[i][1] not in '123')
    for i in np.nonzero(z['box'][:, 0] < 255)[0]:                                          # a shot that meets the body just in front of the weak place counts
        x0, y0, x1, y1 = map(int, z['box'][i]); row = z['sol'][i][(y0 + y1) // 2]; x = x0
        while x > 0 and row[x - 1]: x -= 1
        z['box'][i][0] = max(0, x - 3) if x < x0 else x0
    bank, mus = score.everything(); z['snd'] = np.array([mus[Sc.WHERE[i][:2]][Sc.WHERE[i][2]] for i in range(n)], np.uint8)
    for q in worst: print('  in the walls: mile %d, %s %d, kind %d, best %s: %d' % q)
    free, back, room = Sc.ways(z['sol'])
    for m, Mo in enumerate(St.MODS):
        for low in (0, 1):
            r = [q for q in Sc.route(m, low) if q >= Sc.T0 + Sc.TN]; k = back[low][r].sum((1, 2)); a = Sc.AT[m, Mo.SEGS[0][0]]
            if not k.min(): j = int(np.nonzero(k == 0)[0][-1]); print('NO WAY THROUGH: mile', m + 1, 'low' if low else 'high', 'closed at', Sc.WHERE[r[j]]); assert os.environ.get('ANYWAY')
            print('way through mile %d, %s: open, narrowest %d places at %s' % (m + 1, 'low' if low else 'high', k.min(), Sc.WHERE[r[int(k.argmin())]]))
        for i in range(Mo.PHASES):
            k = back[0][Sc.AT[m, str(i + 1)]:][:200].sum((1, 2)).min()
            if k < 150: print('  little room: mile', m + 1, 'form', i + 1, k)
    np.savez_compressed('build/world.npz', tfree=tf, thigh=tb[0], tlow=tb[1], troom=tr, tsol=t['sol'], tlim=t['lim'], sol=z['sol'], box=z['box'], css=z['css'], free=free, high=back[0], low=back[1], room=room)
    with ProcessPoolExecutor(6) as ex: film = b''.join(ex.map(chunk, [(a, min(n, a + 500), {k: v[a:a + 500] for k, v in z.items()}, ev, dx, phi, on) for a in range(0, n, 500)]))
    HURT = []; last = n                                                                    # after the strip: the ones at the end, hit; what came with each picture is the same
    for m, Mo in enumerate(St.MODS): im = pack(np.load('build/h_mile%d.npz' % (m + 1))['img']); p = Sc.AT[m, '1']; HURT.append(last - p); last += len(im); film += b''.join(im[j].tobytes() + film[(p + j) * UNIT + 1792:(p + j + 1) * UNIT] for j in range(len(im))); assert len(im) == Mo.PHASES * Sc.LOOP
    assert len(film) == last * UNIT
    two = tallunits(t, film); film = film[:Sc.T0 * UNIT] + film[(Sc.T0 + Sc.TN) * UNIT:]; return bank, film, HURT, last - Sc.TN, two      # (nothing flat is kept of what is two screens high)
NOTGAME = ('sound.py', 'song.py', 'wide.py')                                  # (only the films with recorded sound are made of these)
def main():
    from concurrent.futures import ProcessPoolExecutor
    for d in ('build/t', 'release'): os.makedirs(d, exist_ok=True)
    z = films(); t = tallfilm(); n = len(z['img']); assert n == Sc.N, (n, Sc.N); import pickle; world = lambda f: open(f, 'rb').read(); fc = 'build/filmcache.pkl'      # (the game's own film is put together again only if something it is made of has changed)
    key = zlib.crc32(b''.join(world('tools/' + f) for f in sorted(os.listdir('tools')) if f.endswith('.py') and f not in NOTGAME) + world(__file__) + b''.join(world('build/' + f) for f in sorted(os.listdir('build')) if f.endswith('.npz.crc')))
    if os.path.exists(fc) and pickle.load(open(fc, 'rb')) == key: bank, film, HURT, last, two = pickle.load(open(fc + '2', 'rb'))
    else: bank, film, HURT, last, two = r = strip(z, n, t); pickle.dump(r, open(fc + '2', 'wb')); pickle.dump(key, open(fc, 'wb'))
    R = {}; HN = last                                                                      # after those: the films with real sound, in the order they are shown (src/reel.asm)
    W = wide.films()
    for nm, films_, round_ in sound.STRIPS(): im = np.concatenate([W[c][0] for c, *_ in films_]); cs = np.concatenate([W[c][1] for c, *_ in films_]); R[nm] = (last, len(im)); last += len(im); film += sound.units(nm, films_, round_, pack(im).astype(np.uint8), cs)
    BOOK = FILMU + last; last += 8; film += b''.join([sound.tables(k) for k in range(3)] + [score.wtab(k) for k in range(3)] + [bytes(2 * UNIT)]); film += bytes((FILMU + last) % 2 * UNIT); last += (FILMU + last) % 2; TALLU = FILMU + last; assert TALLU < 65536; film += two; last += 2 * Sc.TN      # (the places two screens high are last of all: their numbers would not go into 16 bits)
    b = bytearray(b'HADALSD1'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    pat = bytes(b); s1 = s2 = 0
    for v in pat: s1 = (s1 + v) & 255; s2 = (s2 + s1) & 255; s2 = (s2 << 1 | s2 >> 7) & 255
    src = ['build.py'] + sorted('tools/' + f for f in os.listdir('tools') if f.endswith('.py')) + sorted('src/' + f for f in os.listdir('src')); ident = zlib.crc32(b''.join(open(f, 'rb').read() for f in src)) & 0xFFFF; total = FILMU + last; total += total & 1
    K = dict(T0=Sc.T0, TN=Sc.TN, TALLU=TALLU, R_BOOK=BOOK, R_GAMEP=BOOK + 6, PATSUM=s2 << 8 | s1, IDENT=ident, PATU=PATU, DATAU=DATAU, NDATA=NDATA, FILMU=FILMU, SHIELD=4, FIRERATE=7, FASTRATE=4, BSPEED=52, LOOPN=Sc.LOOP, FORKY=Sc.FORKY, SAVES=SAVEU * 4, MILES=6, G_PIP=len(GL), G_HEAT=len(GL) + 1, G_NOPIP=len(GL) + 2, G_A=GL.index('A'), G_0=GL.index('0'), G_SP=GL.index(' '))
    for c, k in cine.CLIPS: K['C_' + c.upper()] = Sc.AT[-1, c]; K['C_' + c.upper() + 'N'] = k
    for nm, (a, k) in R.items(): K['R_' + nm] = FILMU + a; K['R_%sN' % nm] = k
    open('build/const.inc', 'w').writelines('%s equ %d\n' % q for q in K.items())
    for f, t in zip(('pitch', 'waves0', 'wtab'), bank.include()): open('build/%s.inc' % f, 'w').write(t)
    open('build/fx.inc', 'w').write(score.fxinc()); open('build/voice.inc', 'w').write(score.voiceinc()); import tall1; open('build/out.inc', 'w').write(tall1.outinc(Sc.AT[0, 't'] + St.reel.at(0, 't', tall1.A0)))
    with open('build/font.inc', 'w') as f:
        for nm, g2 in (('font', lambda v: v), ('font2', lambda v: v & (0xAA | v >> 1))): f.write(nm + ': ' + '\n '.join(word(g2(v) for v in g) for g in [glyph(c) for c in GL] + BAR) + '\n')
    KEYS = [dict(o=2, s=1, g=0, y=1, r=3), dict(o=2, s=0, g=1, y=0, r=3)]
    with open('build/more.inc', 'w') as f:
        L_ = lambda s: word([GL.index(c) for c in s] + [255]); f.write('T_MILES: %s\n' % '\n '.join('db %d\n ' % ((36 - len(t)) // 2) + L_(t) for t in ['MILE %s CLEARED' % q for q in 'ONE TWO THREE FOUR FIVE SIX'.split()]))
        for nm, t in dict(T_SUNK='ENEMIES ', T_HULL='HULL    ', T_OF=' OF ', T_BONUS='BONUS        ', T_DEEP='DEEP', T_LAMPS='LANTERNS').items(): f.write('%s: %s\n' % (nm, L_(t)))
        f.write('pan_out: %s\n' % line('Q A:CHANGE   SPACE OR FIRE:KEEP'))
    with open('build/data.inc', 'w') as f:
        dirs = [(-36, -10), (-36, 10), (-27, -24), (-32, 0), (-27, 24), (-16, -28), (-16, 28), (-24, 0)]; f.write('DIRS: %s\nW1: db 16,8\nW2: db 13,11\nW3: db 34,14\nt_over: %s\n' % (word(v & 255 for d in dirs for v in d), word([GL.index(c) for c in 'LAST SUB LOST'] + [255])))
        for nm, t in dict(pan_title='Q A:CALM   T:SOUND   SPACE:START', pan_mile='Q A:CALM M ,:MILE 1 T:SOUND FIRE', pan_keys='Q A  M ,  SPACE  S SONAR P PAUSE', pan_play='HULL      SUBS   PING          0', pan_boss=' ' * 31 + '0', pan_name='  YOUR MARK: UP, DOWN AND FIRE', pan_cont='FIRE: ON FROM MILE 1   S: ENOUGH', pan_fight='FIRE: BACK TO THE FIGHT S:ENOUGH', pan_log='   THE LOG OF ALL WHO WENT').items(): f.write('%s: %s\n' % (nm, line(t)))
        f.write('T_LOG: %s\n' % word([GL.index(c) for c in 'THE  DEEPEST'] + [255])); first = [('ADA', '05000'), ('KAI', '03000'), ('NEL', '02000'), ('ROY', '01000'), ('SAL', '00500')]
        f.write('FIRST_: db 1\n %s\n' % '\n '.join('db $%s,$%s,$%s,%s' % (('00' + v)[-2 - 0:], ('000000' + v)[-4:-2], ('000000' + v)[-6:-4], ','.join(str(GL.index(c)) for c in nm)) for nm, v in first) + ' db 0,0\n')
        f.write('XEND: dw ' + ','.join(str(Sc.AT[m, 'x'] + Sc.LEN[m, 'x'] - 12) for m in range(6)) + '\nROADS: dw ' + ','.join(str(Sc.AT.get((m, 'w'), 0)) for m in range(6)) + '\n')
        f.write('MILET: ' + '\n '.join('dw %d,%d\n db %s' % (Sc.AT[m, Mo.SEGS[0][0]], Sc.AT[m, 'x'], ','.join(map(str, (Mo.PHASES, *St.HPS[m], 0)[:4] if len(St.HPS[m]) == 3 else (Mo.PHASES, *St.HPS[m], 0)))) for m, Mo in enumerate(St.MODS)) + '\n')
        ring = [(int(round(rr * np.cos(a_))), int(round(rr / 1.5 * np.sin(a_)))) for rr in (9, 18, 28, 39, 50, 62, 75, 88, 101, 114) for a_ in np.arange(32) * 2 * np.pi / 32]; open('build/ring.inc', 'w').write('RING: ' + '\n '.join(word(v & 255 for p in ring[q:q + 32] for v in p) for q in range(0, 320, 32)) + '\n')
        key = dict(o=2, s=1, r=3); f.write('PODART: ' + '\n '.join(word(pack(np.array([[key.get(c, 0) for c in '.' * sh + r + '.' * (4 - sh)] for r in ours.pod(k)])).tobytes()) for k in ours.PODS for sh in (0, 2)) + '\n')
        me = [('me%d' % d, ours.tilted((0, -1, 1)[d])) for d in range(3)] + [('screw%d' % k, r) for k, r in enumerate(ours.SCREW)] + [('DRONE', ours.DRONE)]; runs = []
        for nm, r in me:
            dy = 0
            while nm[:2] == 'me' and not r[0].strip('.'): r = r[1:]; dy += 1
            while nm[:2] == 'me' and not r[-1].strip('.'): r = r[:-1]
            d = sprite(r, KEYS[0]); f.write(' db 0,%d\n%s: %s\n' % (dy, nm, word(d)))
            runs.append('dw %s+5\n db %d' % (nm, (len(d) - 5) // 2)); assert (len(d) - 5) // 2 < 256
        f.write('A_ME: dw me0,me1,me2\nA_SCREW: dw screw0,screw1,screw2,screw3\nME_RUNS: ' + '\n '.join(runs + ['dw 0\n db 0']) + '\nA_BOOM: dw ' + ','.join('bo%d' % i for i in range(8)) + '\n')
        f.write('HURTAT: dw ' + ','.join(str(h & 0xFFFF) for h in HURT) + '\n')
        f.write('SHOWS: ' + '\n '.join('db %d,%d\n dw %d,%d' % (*k, Sc.AT[-1, c], dict(cine.CLIPS)[c]) for c, *k in cine.SHOWS) + '\n db 255\n')
        f.write('REELS: ' + '\n '.join('dw C_%s,R_%s,R_%sN\n db %d' % (c, n_, n_, k) for c, n_, k in (('OPEN', 'OPEN', 0), ('END', 'END', 0), ('LOG', 'NAME', 1), ('SPK', 'SPK', 1), ('TAP', 'TAP', 1), ('DUO', 'DUO', 1), *[(c.upper(), c.upper(), 0) for c in sound.STORY])) + '\n')
        f.write('PATHS: ' + '\n '.join(word(int(v) & 255 for v in p) for p in Sc.PATHS) + '\n')
        for i in range(8):                                                                 # an explosion without what is clear round it; before it how far in (whole cells) and down it begins
            b_ = blast(i); ys_ = [y for y, r in enumerate(b_) if r.strip('.')]; xs_ = [x for r in b_ for x, c in enumerate(r) if c != '.']; x0 = min(xs_) // 2 * 2; f.write(' db %d,%d\nbo%d: %s\n' % (x0, ys_[0], i, word(sprite([r[x0:max(xs_) + 1] for r in b_[ys_[0]:ys_[-1] + 1]], KEYS[0]))))
        for nm, c in (('A_BULL', 0), ('A_BULL1', 1)): f.write('%s: %s\n' % (nm, word(sprite('.rrr. rysyr rsssr .rrr.'.replace('y', 's').split(), KEYS[c], (0, 1, 2, 3)))))
    key = dict(o=1, s=2, r=3); open('build/glow.inc', 'w').write(''.join('%s: %s\n' % (nm, '\n '.join(word(pack(np.array([[key.get(c, 0) for c in '.' * sh + r + '.' * (4 - sh)] for r in g])).tobytes()) for sh in (0, 2))) for nm, g in (('GLOW', ours.GLOW), ('GLOW_S', ours.GLOW_S))))
    open('build/dead.inc', 'w').write(' db ' + ','.join(str(ord(c) & 63) for c in 'THE CARD STOPPED ANSWERING'.center(32)) + '\n'); m = zasm('src/main.asm', 'main'); sy = syms('main'); eng, dat = m[:0x2000], m[0x5000:0xA300]; print('engine %d of 8192, game %d of %d' % (sy['engineend'] - 0x4000, len(dat), NDATA * UNIT)); assert len(dat) <= NDATA * UNIT and sy['dataend'] <= 0xE300
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    B = dict(s_title='HADAL', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='HADAL.DAT: COPY IT AGAIN', s_eold='HADAL.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, MAINU, MAINN, ident) + ''.join('%s: db %s\n' % (k, screen(t)) for k, t in B.items())); boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO HADAL.DAT'), msg('CARD READ ERROR'), msg('OLD HADAL.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/HADAL.VZ', '0x7B00', 'HADAL'])
    d = bytearray(total * UNIT); d[:8] = b'HADALSD1'; d[512:512 + len(boot)] = boot
    for k in (0, 1): d[(SAVEU * 4 + k) * 512:(SAVEU * 4 + k) * 512 + 8] = b'HADALSAV'
    for u, v in ((MAINU, eng), (PATU, pat), (DATAU, dat), (FILMU, film), (BOOK + 6, m[0x8C00:0x9000] + m[0xA100:0xA300] + m[0xB000:0xB200]), (BOOK + 7, m[0xB200:0xB300])): d[u * UNIT:u * UNIT + len(v)] = v
    open('release/HADAL.DAT', 'wb').write(d); mkzip.make('release/HADAL-sd.zip', 'HADAL', ['release/HADAL.VZ', 'release/HADAL.DAT']); print('HADAL.DAT %.2f MB, %d pictures' % (len(d) / 1e6, last))
if __name__ == '__main__': main()
