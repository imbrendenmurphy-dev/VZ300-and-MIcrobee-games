#!/usr/bin/env python3
"""py build.py    builds HIBERNAU.VZ and HIBERNAU.DAT into release/.  What is painted is painted again only if what it is painted from has changed.

HIBERNAU.DAT, in units of 2K:   0 a sector of magic and boot.asm   2 the engine   6 a test pattern   7 the game   12 the fights (ov_fight.asm), the title and more (ov_menu.asm), the map (ov_map.asm)   18 the saved game: two copies, a sector each, and where the sound goes
19 a map for each region, cold and warm   35 the whole ark on one picture   36 the regions' places and words (2K at $F000), cold and warm   52 their drawings, 10K each   then what is solid: a sector for each 128 x 128 dots   the films
then the tunes, a sector each, then the land: 1K for each piece: 64 x 32 dots, then the same two dots further along; the regions one after another, cold then warm, then the pieces that change when a wall goes; at the very end the films with real sound (tools/talkies.py)"""
import os, sys, subprocess, zlib
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import mkzip, sprites as S, folk, music as M, tunes as TU, paint as P, world as Wd, story as T, talkies
from world import *
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; MAINU, MAINN, PATU, DATAU, NDATA, OVU, SAVEU, MAPU, CHARTU, REGU, ARTU, NART = 2, 4, 6, 7, 5, 12, 18, 19, 35, 36, 52, 5; SOLIDU = ARTU + 16 * NART; ART = 0xB800; REGA = 0xF000; ENTS = 24; W, H = P.W, P.H
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?>;"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302 42124 02024""".split()))
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
BAR = [[0b11111110] * 4 + [0b10101010], [0b10101010] * 3 + [0b01010110] + [0b10101010]]      # a piece of heat, and the place of one
def word(b): return 'db ' + ','.join(map(str, b))
def wbytes(s): return bytes([v for i, l in enumerate(s.split('|')) for v in ([254] if i else []) + ([GL.index(c) for c in l] or [10])] + [255])
def words(s): return word(wbytes(s))
def pack(a): a = a.astype(np.uint8); return (a[..., 0::4] << 6 | a[..., 1::4] << 4 | a[..., 2::4] << 2 | a[..., 3::4]).tobytes()
def w2(*v): return bytes(b for q in v for b in (int(q) & 255, int(q) >> 8 & 255))
def syms(n): return {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % n) if len(l.split()) == 2}
def zasm(src, out, org=0x4000):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm_%s.log' % out, 'w'))
    b = open('build/%s.bin' % out, 'rb').read()
    if out not in ('boot', 'stub', 'blip'): k = syms(out)['phase'] - org; assert b[k] | b[k + 1] << 8 == k + org, ('the two passes differ', out)
    return b
def sprite(rows, key, shifts=(0, 2), cells=None):
    """rows of letters ('.' clear) -> a sprite for draw.asm"""
    w = len(rows[0]); rows = [r + '.' * (-w % 4) for r in rows]; w = len(rows[0]); n = cells or w // 4 + 1; out = b''
    for sh in shifts:
        for r in rows:
            r = ('.' * sh + r + '.' * 8)[:n * 4]
            for c in range(n):
                m = v = 0
                for ch in r[c * 4:c * 4 + 4]: m = m << 2 | (3 if ch == '.' else 0); v = v << 2 | (0 if ch == '.' else key[ch])
                out += bytes((m, v))
    sz = n * len(rows) * 2; return bytes((n, len(rows), 0, sz & 255, sz >> 8)) + out
def rim(a): return [r.replace('o', 's') if i < len(a) // 2 else r for i, r in enumerate(a)]      # red on blue is hard to see: a light rim above
def drawings(r, warm):
    """the drawings for one region, to lie at ART.  -> bytes, labels; every region's are laid out alike"""
    G = dict(A_HERO=S.HERO, A_IDLE=S.IDLE, A_CRAWL=folk.walkers(r), A_FLIT=folk.flyers(r), A_SPIT=folk.SPITTER, A_ICICLE=S.ICICLE, A_PUFF=S.PUFF, A_EMBER=S.EMBER, A_CELL=S.CELL, A_GIFT=S.GIFT, A_LOG=S.LOG, A_SHOT=S.SHOT, A_SHOTV=S.SHOTV, A_SHOTD=S.SHOTD, A_SPLAT=S.SPLAT, A_SPARK=S.SPARK, A_BOOM=S.BOOM, A_FIRE=S.FIRE)
    key = S.KEYS[warm]; lab = dict(A_MIR=ART, A_BUF=ART + 256); out = bytearray((v & 3) << 6 | (v & 12) << 2 | v >> 2 & 12 | v >> 6 for v in range(256)) + bytes(256 + 240)      # (each byte the other way round; and where 12 is turned round: drawm in src/game.asm)
    assert ART % 256 == 0 and all(len(a[0]) % 4 == 0 and (len(a[0]) // 4 + 1) * 2 * len(a) <= 112 for a in S.HERO[:8] + S.IDLE[:5] + S.IDLE[7:])
    for k, g in G.items():
        lab[k] = ART + len(out); at = len(out); out += bytes(2 * len(g)); seen = {}
        for i, a in enumerate(g):
            if warm and k in ('A_CRAWL', 'A_FLIT', 'A_FIRE'): a = rim(a)
            b = sprite(a, key); t = b if k == 'A_HERO' else (i, b)                        # (only the hero's are shared: theirs are the same everywhere)
            if t not in seen: seen[t] = ART + len(out); out += b
            out[at + 2 * i:at + 2 * i + 2] = w2(seen[t])
    return bytes(out), lab
HEAD = ('sh_piece sh_solid sh_pp sh_sp rg_hx rg_hy rg_items rg_crad rg_walls rg_doors rg_zones rg_hints rg_rings rg_surf rg_pools rg_flow rg_lookx rg_looky rg_gone rg_meet rg_bx0 rg_bx1 rg_by0 rg_by1').split(); HEADB = 'rg_nitems rg_ncrad rg_song rg_boss'.split(); HEADA = REGA + 10 * ENTS; NAMEA = HEADA + 2 * len(HEAD) + len(HEADB); LATE = [(30, 190, 24), (31, 212, 24), (32, 236, 24)]
def region(r, w, pp, sp):
    """2K for $F000: who is where, then the head, then tables and words"""
    q = REG[r]; c = q.cells(w); o = b''; assert len(q.ents[w]) <= ENTS, (r, w); bad = []
    for i, (k, x, y) in enumerate(q.ents[w]):
        if k in (1, 6) and not (c[y, x] in (1, 2, 6) and c[y - 1, x] in (0, 3)) or k == 2 and c[y, x] not in (0, 4, 10, 11) or k == 3 and not (c[y - 1, x] in (1, 6) and c[y, x] == 0): bad.append((k, x, y, int(c[y - 1, x]), int(c[y, x])))
        o += bytes((k, *w2(x * 4, y * 4 + (10 if k == 3 else 0)), i * 7 & 63, {1: 2 + w, 2: 1 + w, 3: 1, 6: 3}[k], i & 1, 0, 0))
    if bad: print('  NOBODY CAN BE THERE:', NAMES[r], 'warm' if w else 'cold', bad)
    o += bytes(10 * ENTS - len(o)); head = {}; body = bytearray(); at = NAMEA + 14
    def put(b): a = at + len(body); body.extend(b); return a
    head['sh_piece'], head['sh_solid'] = (2 * r + w) * 192, (2 * r + w) * 24; head['sh_pp'], head['sh_sp'] = [put(b''.join(w2(*t[:2]) + bytes([t[2]]) for t in l) + b'\xff\xff') for l in (pp, sp)]
    head['rg_hx'], head['rg_hy'] = [v * 4 for v in q.hearth or (0, 0)]; logs = iter(T.LOGS.get(r, ())); kept = {}
    def say(s):
        if s not in kept: kept[s] = put(wbytes(s))
        return kept[s]
    its = [(k, x * 4, y * 4, say(T.FOUND[k] if k < 10 else T.CELLT if k == CELL else next(logs))) for k, x, y in q.items] + ([(k, x * 4, y * 4, 0) for k, x, y in LATE] if r == HEART and w else []); assert len(its) <= 8
    head['rg_items'] = put(b''.join(bytes([k]) + w2(*v) for k, *v in its)); head['rg_crad'] = put(b''.join(w2(x * 4, y * 4) for x, y in q.cradles)); wl = b''
    for i, (k, x0, y0, x1, y1, *s) in enumerate(q.walls): wl += bytes((1 << i, k)) + w2((x0 + x1) * 2, (y0 + y1) * 2, *[v * 4 for v in s or (0, 0)])
    head['rg_walls'] = put(wl + b'\0'); head['rg_doors'] = put(b''.join(w2(x0 * 4 - 4, x1 * 4 + 4, y0 * 4, y1 * 4 + 1) + bytes([t]) + w2(x * 4, y * 4) for x0, y0, x1, y1, t, x, y in q.doors) + b'\xff\xff')
    head['rg_zones'] = put(b''.join(bytes([k]) + w2(x0 * 4, x1 * 4, y0 * 4, y1 * 4 + 1) for k, x0, y0, x1, y1 in q.zones) + b'\0'); head['rg_rings'] = put(b''.join(w2(x * 4 + 2, y * 4 + 2) for y, x in zip(*np.nonzero(c == RING))) + b'\xff\xff'); hs = [h for h in T.H[r] if h[1] in (w, 2)]
    ht = [put(bytes([(32 - len(h[5])) // 2]) + wbytes(h[5])) for h in hs]; head['rg_hints'] = put(b''.join(bytes([*h[0], 255 if h[2] is None else h[2], 255 if h[3] is None else h[3], 0 if h[4] is None else 1 << h[4]]) + w2(a) for h, a in zip(hs, ht)) + b'\xff')
    head['rg_surf'], head['rg_pools'], head['rg_flow'] = waters(q, c, w, put)
    head['rg_lookx'], head['rg_looky'] = q.look; head['rg_gone'] = put(wbytes(T.GONE[r])); head['rg_meet'] = put(wbytes(T.MEET[r])) if T.MEET[r] and not w else 0; b = q.boss if q.boss and (w or q.boss[0] == 5) else (255, 0, 0, 0, 0); head['rg_bx0'], head['rg_bx1'], head['rg_by0'], head['rg_by1'] = b[1] * 4, b[3] * 4, b[2] * 4, b[4] * 4 + 1
    hb = [len(its), len(q.cradles), TU.here(r, w), b[0]]; o += w2(*[head[k] for k in HEAD]) + bytes(hb) + bytes(GL.index(ch) for ch in NAMES[r].rjust(14)) + bytes(body); assert len(o) <= UNIT, (r, w, len(o)); return o
def plan(r, w):
    """the map: a dot for 2 x 2 cells, 128 x 48"""
    q = REG[r]; c = q.cells(w); G, Y, B, R = 0, 1, 2, 3; key = {ROCK: B, AIR: Y, LEDGE: G, VINE: G, WATER: G, HARM: R, CRACK: R, PLATE: R, GATE: R, FLOWR: G, FLOWL: G, RING: R, ICE: G}; pri = {AIR: 0, WATER: 1, FLOWR: 1, FLOWL: 1, ICE: 2, ROCK: 3, LEDGE: 4, VINE: 4, HARM: 5, RING: 5, CRACK: 9, PLATE: 9, GATE: 9}
    a = np.zeros((48, 128), np.uint8); wet = np.zeros((48, 128), bool)
    for y in range(48):
        for x in range(128): k = max(c[y * 2:y * 2 + 2, x * 2:x * 2 + 2].ravel(), key=lambda k: pri[k]); a[y, x] = key[k]; wet[y, x] = k in (WATER, FLOWR, FLOWL)
    a[wet & ((Y_ * 2 + X_) % 4 == 0)] = Y                                                    # (water glitters; ice and ledges do not)
    for x, y in q.cradles: x, y = x // 2, y // 2; a[y - 4:y, x - 2:x + 3] = B; a[y - 3:y - 1, x - 1:x + 2] = G; a[y - 3, x] = R
    for x0, y0, x1, y1, *_ in q.doors: a[y0 // 2:y1 // 2, x0 // 2:max(x0 // 2 + 2, x1 // 2)] = R
    if q.hearth: x, y = q.hearth; a[y // 2 - 4:y // 2, x // 2 - 2:x // 2 + 3] = R; a[y // 2 - 3, x // 2 - 1:x // 2 + 2] = Y if w else B
    return pack(a)
Y_, X_ = np.mgrid[0:48, 0:128]
def waters(q, c, w, put):
    """for src/water.asm: where water meets air (row, first cell, last + 1), and what lies on each fifth row"""
    wet = np.isin(c, (WATER, FLOWR, FLOWL)); surf = []; assert w or not wet.any(); assert not (c == FLOWR).any()
    for y in range(1, CH):
        t = wet[y] & ~np.isin(c[y - 1], (WATER, FLOWR, FLOWL, VINE, ROCK, GATE, CRACK, PLATE)); x = 0
        while x < CW:
            if t[x]:
                e = x
                while e < CW and t[e]: e += 1
                if e - x > 2: surf += [y, x, e]
                x = e
            x += 1
    if not wet.any(): return put(b'\xff'), 0, 0
    kept = {}; lines = [[], []]
    for Y in range(1, H - 2, 5):
        for k, l in zip((WATER, FLOWL), lines):
            t = np.concatenate([[False], (c[Y // 4] == k) & (c[(Y + 2) // 4] == k) & wet[(Y - 2) // 4], [False]]); e = np.flatnonzero(t[1:] != t[:-1])
            o = b''.join(bytes((min(254, b), a)) for a, b in zip(e[::2], e[1::2]) if b - a > 3)
            if o not in kept: kept[o] = put(o + b'\xff\xff') if o else 0
            l.append(kept[o])
    return put(bytes(surf) + b'\xff'), put(w2(*lines[0])), put(bytes([next(i for i, v in enumerate(lines[1]) if v)]) + w2(*lines[1])) if any(lines[1]) else 0
WAVES = [''.join('w' if 6 <= x < 14 or 21 <= x < 27 else '-' for x in range(32)), ''.join('-' if 6 <= x < 14 or 21 <= x < 27 else 'w' for x in range(32))]
def waves(): return b''.join(pack(np.array([[1 if WAVES[j][(x + s) % 32] == '-' else 2 for x in range(160)]])) for s in range(4) for j in (0, 1))
CHAT = {HULL: (0, 0), CHOIR: (1, 0), SLEEPERS: (2, 0), FOUNDRY: (1, 1), WELL: (2, 1), HEART: (0, 2), STACKS: (1, 2), ORCHARD: (2, 2)}
def chart():
    """the whole ark (src/chart.asm): a dot for 8 x 8 cells, green where one can be, cradles red.  -> the picture, and its tables"""
    b = bytearray(b'\xaa' * UNIT); at = lambda r: CHAT[r][0] * 11 + 1 + CHAT[r][1] * 19 * 32; ways = {}
    def say(p, s, f=lambda v: v):
        for i, ch in enumerate(s):
            for j, v in enumerate(glyph(ch)): b[p + i + 32 * j] = f(v)
    for r in range(8):
        c = REG[r].cells(0); a = np.where(np.isin(c, (AIR, WATER, ICE, LEDGE, HARM, RING, VINE, FLOWL)).reshape(12, 8, 32, 8).mean((1, 3)) > .3, 0, 2)
        for x, y in REG[r].cradles: a[(y - 1) // 8, x // 8] = 3
        for j, l in enumerate(pack(a[k:k + 1]) for k in range(12)): b[at(r) + 32 * j:at(r) + 32 * j + 8] = l
        say(at(r) + 13 * 32, NAMES[r][4:])
        for d in REG[r].doors: ways.setdefault(tuple(sorted((r, d[4]))), {})[r] = (r * 6 + (d[3] - 1) // 16, 1 << d[0] // 32)
    say(19 * 32 + 1, 'COLD', lambda v: v & (0xAA | v >> 1)); say(25 * 32 + 1, 'WARM'); say(31 * 32 + 2, 'CRADLE'); b[33 * 32 + 1] = b[34 * 32 + 1] = 0xBE; tab = b''
    for (r, t), e in sorted(ways.items()):
        (x, y), (u, v) = sorted((CHAT[r], CHAT[t]), key=lambda p: (p[1], p[0])); assert abs(x - u) + abs(y - v) == 1, (r, t)
        p, n, h = (y * 19 * 32 + 5 * 32 + x * 11 + 9, 3, 2) if y == v else (y * 19 * 32 + 12 * 32 + x * 11 + 8, 1, 7)
        tab += bytes([*e[r], *e[t]]) + w2(0x6000 + p) + bytes([n, h, 0x55 if y == v else 0x96])
    return bytes(b), 'CHPOS: dw %s\nCHLINK: %s\nt_ark: db %s\n' % (','.join(str(0x6000 + at(r)) for r in range(8)), word(tab + b'\xff'), ','.join(str(GL.index(ch)) for ch in 'YOU ARE IN'))
def newer(out, *src): return os.path.exists(out) and all(os.path.getmtime(out) >= os.path.getmtime(s) for s in src)
def main():
    for d in ('build', 'build/t', 'release'): os.makedirs(d, exist_ok=True)
    import inspect; same = lambda *v: '%08x' % zlib.crc32(repr(v).encode()); text = lambda *n: [open('tools/%s.py' % q, 'rb').read() for q in n]; old = dict(l.split() for l in open('build/painted.txt')) if os.path.exists('build/painted.txt') else {}
    now = {'guards': same(text('paint', 'sprites', 'guards', 'ark')), 'ark': same(text('paint', 'sprites', 'guards', 'ark'), inspect.getsource(Wd.R), [sorted((k, v) for k, v in q.__dict__.items() if k != 'ents') for q in REG])}        # (who lives there is not in the painting)
    todo = [subprocess.Popen([sys.executable, 'tools/%s.py' % n]) for n, f in (('guards', 'build/guard%d.npz'), ('ark', 'build/ark%d.npz')) if old.get(n) != now[n] or not all(os.path.exists(f % i) for i in range(7))]
    for p in todo: assert p.wait() == 0
    open('build/painted.txt', 'w').write(''.join('%s %s\n' % q for q in now.items()))
    def pieces(v): wide = np.pad(v, ((0, 0), (0, 2)), mode='edge'); return [b''.join(pack(wide[y:y + 32, x + q:x + q + 64]) for q in (0, 2)) for y in range(0, H, 32) for x in range(0, W, 64)]
    def blocks(c): return [(c[y:y + 32, x:x + 32:2] << 4 | c[y:y + 32, x + 1:x + 32:2]).astype(np.uint8).tobytes() for y in range(0, len(c), 32) for x in range(0, W // 4, 32)]
    land, solid, extra, sextra, regs, arts, maps, labs = [], [], [], [], [], [], [], []
    for r in range(8):
        z = np.load('build/ark%d.npz' % r)
        for w in (0, 1):
            a, b = pieces(z['img%d' % w]), blocks(z['cell%d' % w]); land += a; solid += b; pp, sp = [], []
            for i in range(len(REG[r].walls)):
                for old, new, lst, more, base in ((a, pieces(z['img%d_%d' % (w, i)]), pp, extra, 16 * 192), (b, blocks(z['cell%d_%d' % (w, i)]), sp, sextra, 16 * 24)):
                    for j in range(len(old)):
                        if old[j] != new[j]: lst.append((j, base + len(more), 1 << i)); more.append(new[j])
            for l, n in ((pp, 'piece'), (sp, 'block')): assert len({q[0] for q in l}) == len(l), ('two walls share a ' + n, NAMES[r], l)
            regs.append(region(r, w, pp, sp)); a, l = drawings(r, w); arts.append(a); labs.append(l); maps.append(plan(r, w))
    assert all(l == labs[0] for l in labs), 'the drawings of all regions must be laid out alike'; print('drawings %d of %d, places and words at most %d of %d' % (max(map(len, arts)), NART * UNIT, max(map(len, regs)), UNIT)); assert max(map(len, arts)) <= NART * UNIT - 272      # (hintbuf and nearl in src/main.asm lie behind them)
    land, solid = b''.join(land + extra), b''.join(solid + sextra); FILMU = SOLIDU + -(-len(solid) // UNIT); film = []; clips = []; at = FILMU; import guards
    for i in range(7):
        z = np.load('build/guard%d.npz' % i); l = []
        for n in z['names']: a = z[str(n)]; l.append((at, len(a))); at += len(a); film.append(a.tobytes())
        clips.append(l)
    film = b''.join(film); import demos; dem = demos.pictures(glyph); DEMOU = at; at += sum(len(p) for _, p in dem); TUNEU = at; LANDU = at + -(-len(TU.NAMES) // 4); total = LANDU + len(land) // UNIT + 2; total += total & 1; TALKU = total; total += talkies.sizes(); total += total & 1
    b = bytearray(b'HIBERNA1'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    pat = bytes(b); s1 = s2 = 0
    for v in pat: s1 = (s1 + v) & 255; s2 = (s2 + s1) & 255; s2 = (s2 << 1 | s2 >> 7) & 255
    src = ['build.py'] + sorted('tools/' + f for f in os.listdir('tools') if f.endswith('.py')) + sorted('src/' + f for f in os.listdir('src')) + ['tools/Film.cs']; ident = zlib.crc32(b''.join(open(f, 'rb').read() for f in src)) & 0xFFFF
    K = dict(FPLAYU=TALKU + 24, PATSUM=s2 << 8 | s1, IDENT=ident, PATU=PATU, DATAU=DATAU, NDATA=NDATA, OVU=OVU, SAVES=SAVEU * 4, MAPU=MAPU, CHARTU=CHARTU, G_ASK=GL.index('?'), REGU=REGU, ARTU=ARTU, NART=NART, ART=ART, SOLIDS=SOLIDU * 4, LANDS=LANDU * 4, WROWS=H, WDOTS=W, ENTS=ENTS, LIFE=6, ELEVENX=ELEVEN[0] * 4, ELEVENY=ELEVEN[1] * 4 - 1, LIGHTS=8, STARTX=START[1] * 4, STARTY=START[2] * 4, G_HOT=len(GL), G_COLD=len(GL) + 1, G_GT=GL.index('>'), G_SP=10, G_COLON=GL.index(':'), rg_name=NAMEA,
             **{'P_' + n: i for i, n in enumerate('CURL ARC LAMP PICKS FINS LINE COAT WIND BREAKER DAMPER'.split())}, **{k: HEADA + 2 * i for i, k in enumerate(HEAD)}, **{k: HEADA + 2 * len(HEAD) + i for i, k in enumerate(HEADB)}, **labs[0], TUNES=TUNEU * 4, **TU.const(), **M.const(), **{'FILM%d' % i: u for i, (u, n) in enumerate(clips[6])}, **{'FILM%dN' % i: n for i, (u, n) in enumerate(clips[6])})
    with open('build/const.inc', 'w') as f: f.writelines('%s equ %d\n' % kv for kv in K.items())
    with open('build/font.inc', 'w') as f:
        for n, g2 in (('font', lambda v: v), ('font2', lambda v: v & (0xAA | v >> 1))): f.write(n + ': db %s\n' % ','.join(str(g2(v) if i < len(GL) else v if n == 'font' or i == len(GL) else g2(v)) for i, g in enumerate([glyph(c) for c in GL] + BAR) for v in g))
    line = lambda s, n=32: 'db ' + ','.join(str(GL.index(c)) for c in s.ljust(n)[:n]); open('build/music.inc', 'w').write(M.include() + '\nWAVE: %s\n' % '\n '.join(word(waves()[i:i + 40]) for i in range(0, 320, 40)))
    with open('build/data.inc', 'w') as f:
        f.write('t_outs: %s\n' % '\n '.join(line(n, 8) for n in ('SPEAKER', 'CASSETTE', 'BOTH')));  f.write(''.join('%s: %s\n' % (k, words(v)) for k, v in T.GENERAL.items() if k not in ('t_press',))); f.write('pan_rest: %s\npan_cells: %s\n' % (line(' YOU REST HERE', 14), line('   CELL   OF 3', 14))); pass
    with open('build/menu.inc', 'w') as f:
        f.write('t_press: %s\nt_cont: %s\nt_new: %s\npan_title: %s\nm_keys: %s\nm_start: %s\n' % (words('PRESS FIRE'), words('CONTINUE'), words('NEW GAME'), line(' HIBERNAUT 1.11  T:SOUND'), words(T.KEYS_), words(T.START_)) + ''.join('m_open%d: %s\n' % (i, words(v)) for i, v in enumerate(T.OPENING)) + ''.join('m_end%d%d: %s\n' % (i, j, words(v)) for i, e in enumerate(T.ENDS) for j, v in enumerate(e)))
        tours = [(0, 0, 100, 34, 380, 40), (1, 0, 300, 20, 480, 150), (2, 1, 400, 190, 640, 260), (3, 0, 420, 40, 760, 60), (4, 1, 180, 100, 460, 60), (5, 0, 300, 60, 640, 60), (0, 1, 620, 90, 630, 280), (6, 0, 420, 40, 700, 90), (7, 1, 160, 180, 420, 220), (0, 0, 820, 270, 880, 288)]; f.write('NTOURS equ %d\nTOUR: %s\nLOGO: %s\n' % (len(tours), word(v for r, w, *q in tours for v in (r, w, *w2(*q))), word(sprite(S.logo(), S.KEYS[0], (0,), 26))))
        f.write('pmend equ m_start+%d\n' % len(wbytes(T.START_))); f.write('t_nosave: %s\n' % line('NOT SAVED!', 14))
        tl = 'THE END|CELLS 00/22      LOGS 0/8|TIME  00:00      SPARED 0/6'; open('build/tally.inc', 'w').write('t_tally: %s\nt_tally2 equ t_tally+8\nt_cells equ t_tally+%d\nt_logs equ t_tally+%d\nt_time equ t_tally+%d\nt_spared equ t_tally+%d\n' % (words(tl), tl.index('00/'), tl.index('0/8'), tl.index('00:'), tl.index('0/6')))
        f.write('LASTS: dw %s\n' % ','.join('FILM%d+FILM%dN-60' % (i, i) for i in (1, 2, 3)))
        f.write('ENDS: ' + '\n '.join('dw FILM%d\n db FILM%dN/2\n dw m_end%d0,m_end%d1' % (i + 1, i + 1, i, i) for i in range(3)) + '\n')
    chartb, chartl = chart()
    with open('build/map.inc', 'w') as f:
        f.write(chartl + 'rgnames: ' + '\n '.join(line(s, 14) for s in NAMES) + '\n'); u = DEMOU
        for k, v in dict(t_mapk='S:TRAVEL A:CARRIED Q:ARK M,:MAP', t_travk='TRAVEL?  M ,:WHERE  S:GO  W:NO', t_near='HERE ONLY, TILL A HEARTH BURNS', t_none='YOU HAVE RESTED IN NO CRADLE', t_notnow='NO TIME TO REST NOW! UP!').items(): assert len(v) <= 31; f.write('%s: %s\n' % (k, words(v)))
        f.write('t_carry: %s\nNCRADS equ %d\nCRADS: %s\n' % (line(' M ,:NEXT   Q:MAP   W:BACK'), sum(len(q.cradles) for q in REG), '\n '.join(word([v for c in q.cradles for v in c] + [255]) for q in REG)))
        f.write('CLIPS:\n')
        for n, p in dem: f.write(' dw %d\n db %d\n' % (u, len(p))); u += len(p)
    with open('build/fight.inc', 'w') as f:
        f.write('GUARDS: dw %s\nm_fight: %s\n' % (','.join('g_%d' % i for i in range(6)), words(T.FIGHT)))
        for i, g in enumerate(guards.GUARDS):
            f.write('g_%d: db %d,%d\n dw m_over%d,m_calm%d\n %s\n' % (i, g.hp, len(clips[i]) - 5, i, i, line(g.name, 18)) + ''.join(' dw %d\n db %d\n' % c for c in clips[i]) + 'm_over%d: %s\nm_calm%d: %s\n' % (i, words(T.OVER[i][0]), i, words(T.OVER[i][1])))
        f.write('LEDGES: dw %s\n' % ','.join('l_%d' % i for i in range(6)) + ''.join('l_%d: %s\n' % (i, word([v for l in g.ledges for v in l] + [255])) for i, g in enumerate(guards.GUARDS)))
    m = zasm('src/main.asm', 'main'); sy = syms('main'); skip = {'phase'}; const = set(K)
    with open('build/main.inc', 'w') as f: f.writelines('%s equ %d\n' % (k, v) for k, v in sy.items() if '.' not in k and k not in skip)
    talk = talkies.make(TALKU, zasm, syms, sy); assert len(talk) == talkies.sizes() * UNIT
    ovs = []
    for n, org, size in (('ov_fight', 0xE380, 0xEE00 - 0xE380), ('ov_menu', 0xE000, 4096), ('ov_map', 0xE000, 4096)):
        o = zasm('src/%s.asm' % n, n, org); print('%s %d of %d' % (n, len(o), size)); assert len(o) <= size, n; ovs.append(bytes(org - 0xE000) + o)
    open('build/blip.inc', 'w').writelines('%s equ %d\n' % (n, v) for n, v in (('LATCH', 0x6800), ('blp', sy['blp']), ('nfields', sy['nfields']))); blip = zasm('src/blip.asm', 'blip', 0x7800); bs = syms('blip'); assert [sy[n] for n in ('BL_HAT', 'BL_NOTE', 'BL_DRUM')] == [bs[n] + 1 for n in ('hatm', 'notem', 'drumm')], ('put these into src/main.asm', [hex(bs[n] + 1) for n in ('hatm', 'notem', 'drumm')]); print('the player of the blips: %d of %d' % (len(blip), TU.TUNEAT))
    eng, dat = m[:0x2000], m[0x5000:]; print('engine %d of 8192, game %d of %d' % (sy['engineend'] - 0x4000, len(dat), NDATA * UNIT)); assert len(dat) <= NDATA * UNIT
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    B = dict(s_title='HIBERNAUT', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='HIBERNAU.DAT: COPY IT AGAIN', s_eold='HIBERNAU.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, MAINU, MAINN, ident) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in B.items()))
    boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO HIBERNAU.DAT'), msg('CARD READ ERROR'), msg('OLD HIBERNAU.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/HIBERNAU.VZ', '0x7B00', 'HIBERNAU'])
    d = bytearray(total * UNIT); d[:8] = b'HIBERNA1'; d[512:512 + len(boot)] = boot; sv = b'HIBERSAV' + bytes(504)
    for u, v in [(MAINU, eng), (PATU, pat), (DATAU, dat), (OVU, ovs[0]), (OVU + 2, ovs[1]), (OVU + 4, ovs[2]), (DEMOU, b''.join(q for _, p in dem for q in p)), (SAVEU, sv * 3), (SOLIDU, solid), (FILMU, film), (TUNEU, TU.sectors(blip)), (LANDU, land), (TALKU, talk)] + [(CHARTU, chartb)] + [(MAPU + i, v) for i, v in enumerate(maps)] + [(REGU + i, v) for i, v in enumerate(regs)] + [(ARTU + i * NART, v) for i, v in enumerate(arts)]: d[u * UNIT:u * UNIT + len(v)] = v
    open('release/HIBERNAU.DAT', 'wb').write(d); mkzip.make('release/HIBERNAUT-sd.zip', 'HIBERNAU', ['release/HIBERNAU.VZ', 'release/HIBERNAU.DAT']); print('HIBERNAU.DAT %.2f MB: the ark %d KB, guardians %d KB, films %d KB' % (len(d) / 1e6, len(land) // 1024, len(film) // 1024, len(talk) // 1024))
if __name__ == '__main__': main()
