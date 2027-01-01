#!/usr/bin/env python3
"""py build.py   builds release/REDBACK.VZ, REDBACK.DAT and the zip.   "nozip" leaves the zip out (it takes longest)
REDBACK.DAT, in units of 2K:  0 magic, boot.asm   2 main.asm   7 a test pattern   8 drawings   15 the helicopter   22 tables   24 what is saved   26 missions (one unit each)
40 heights (2 a world)   50 the map one chooses from   then the films, then the worlds from WORLDB on.  A world: every place across x (from row 0, from row 8) x its rows / 16 sectors;
a sector is 16 rows x 32 bytes.  The file may not pass 256 MB: blocks of 4K are numbered in 16 bits"""
import os, sys, subprocess, zlib, math
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import mkzip, craft, game, fx
from craft import T, Y, B, R
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; MAINU, MAINN, PATU, SPRU, SPRN, HELU, HELN, TABU, TABN, SAVEU, MISSU, HGTU, MENUU = 2, 5, 7, 8, 7, 15, 7, 22, 2, 24, 26, 40, 50; CRASHU, BROKU, BROKEN = 25, 38, 0xFC00; DATA, SPR, MH = 0xA000, 0xB800, 0xB000; XTRA = SPR + 6 * UNIT          # the last of the drawings' units: src/extra.asm
NAME, TAG, HITX, HITY = 'REDBACK', '', 7, 5; craft.size('mid'); MAGIC = b'REDBACK1'
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
GL += '^*'                          # a rocket, a machine
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 27275 72775""".split()))
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
def db(b): return 'db ' + ','.join(str(int(x)) for x in b)
def text(s): return db([GL.index(c) for c in s] + [255])
def zasm(src, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm.log', 'w')); return open('build/%s.bin' % out, 'rb').read()
w16 = lambda v: (int(round(v)) & 0xFFFF).to_bytes(2, 'little')
def pack(a): a = a.reshape(a.shape[0], -1, 4).astype(np.uint8); return (a[..., 0] << 6 | a[..., 1] << 4 | a[..., 2] << 2 | a[..., 3])


def worlds():
    """paint them again only if the painter has changed"""
    from world2 import WORLDS
    k = str(zlib.crc32(open('tools/world.py', 'rb').read() + open('tools/world2.py', 'rb').read())); f = 'build/world.key'
    if not (os.path.exists(f) and open(f).read() == k): subprocess.check_call([sys.executable, 'tools/world2.py']); open(f, 'w').write(k)
    return {n: (lambda z: (z['art'], z['top']))(np.load('build/%s.npz' % n)) for n in WORLDS}
def plate(a): h, w = a.shape; return bytes((w // 4, h)) + pack(a).tobytes()
def letters(t):
    b = np.array([[g >> 6 - 2 * k & 3 for k in range(4)] for c in t for g in glyph(c)]).reshape(len(t), 5, 4); a = np.hstack(list(b)); return np.vstack([np.full((1, a.shape[1]), B), a, np.full((1, a.shape[1]), B)])
def sprites():
    d = craft.bank(); art = craft.art; names = {}; body = b''; ptr = []
    d['shot0'] = art(('.RR.', 'BRRB', '.BB.')); d['shot1'] = art(('.BB.', 'BRRB', 'BRRB', '.BB.')); d['shot2'] = art(('.BB.', 'BYRB', 'BRYB', '.BB.')); n = len(d); at = SPR + 2 * n
    for k, (name, a) in enumerate(d.items()):
        names[name] = k; ys, xs = np.where(a != T); y0, x0 = ys.min(), xs.min(); a = a[y0:ys.max() + 1, x0:xs.max() + 1]; h, w = a.shape; assert not (a == 0).any(), name; ox, oy = d[name].shape[1] // 2 - x0, d[name].shape[0] // 2 - y0
        if name.startswith('fire'): ox, oy = 4 - x0, 17 - y0
        if name.startswith('turret'): oy += 1
        if name == 'rope': oy = 15 - y0
        if name.startswith('drone'): oy += 2
        one = False; c = (w + (3 if not one else 0) + 3) // 4; assert not one or c <= 27; ox += (4 - ox % 4) % 4 if one else 0; size = c * h; b = bytes((c, h, ox, oy)) + size.to_bytes(2, 'little')
        for s in range(1 if one else 4): z = np.zeros((h, c * 4), np.uint8); z[:, s:s + w] = np.where(a == T, 0, a); b += pack(z).tobytes()
        ptr.append(at); body += b; at += len(b)
    names['plates'] = []
    for a in [letters(' ' + t + ' ') for t in game.MSG.values() if t]: names['plates'].append(SPR + 2 * len(ptr) + len(body)); body += plate(a)
    o = b''.join(p.to_bytes(2, 'little') for p in ptr) + body; print('drawings: %d of %d bytes' % (len(o), XTRA - SPR)); assert len(o) <= XTRA - SPR; return o, names
CELLS = set()
def helicopter(broken=False):
    """each picture cut to its outline.  A list, 8 bytes a picture: where, cells, rows, x and y of its corner from the middle, bytes, nothing; then the pictures"""
    m = craft.heli(); pics = [craft.pose(m, h, a, b) for a, b in craft.POSES for h in range(32)]; at = SPR + 8 * len(pics)
    if broken: m = craft.bigheli(craft.Model(), False); pics = [craft.pose(m, h, a, b) for h, a, b in craft.TUMBLE]; at = BROKEN + 8 * len(pics)
    lst = body = b''; W_, H_ = craft.HW, craft.HH
    for p in pics:
        assert not (p == 0).any(); ys, xs = np.where(p != T); y0 = ys.min() & ~1; r = (ys.max() + 2 - y0) & ~1; x0 = xs.min(); c = max(4, (xs.max() - x0) // 4 + 1); q = np.full((r, 4 * c), T); g = p[y0:y0 + r, x0:x0 + 4 * c]; q[:g.shape[0], :g.shape[1]] = g; CELLS.add(int(c))
        lst += w16(at + len(body)) + bytes((c, r, (x0 - W_ // 2) & 255, (y0 - H_ // 2) & 255, c * r, 0)); body += pack(np.where(q == T, 0, q)).tobytes()
    o = lst + body
    if broken: print('without its tail: %d of %d bytes' % (len(o), 1024)); assert len(o) <= 1024; return bytes(1024) + o
    print('helicopter: %d of %d bytes, %s cells wide' % (len(o), HELN * UNIT, sorted(CELLS))); assert len(o) <= 0x3400, 'it runs into the heights'; return o
LEVELS = [0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 30, 36, 43, 50, 58, 66]      # (hlev in flow.asm)
def heights(top):
    """32 x 32 dots -> a number of a tile of 4 x 4 heights: 256 tiles; the rarest are replaced by the nearest"""
    key = 'build/h%08x.npz' % zlib.crc32(top.tobytes())
    if os.path.exists(key): z = np.load(key); return z['b'].tobytes(), z['got']
    H, W = top.shape; c = top.reshape(H // 8, 8, W // 8, 8).astype(float).mean((1, 3)); q = np.abs(c[..., None] - np.array(LEVELS)).argmin(-1); t = q.reshape(H // 32, 4, W // 32, 4).transpose(0, 2, 1, 3).reshape(-1, 16)
    u, inv, cnt = np.unique(t, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); L = np.array(LEVELS, float)[u]; keep = np.argsort(-cnt, kind='stable')[:256]
    if len(u) > 256:                                        # a few rounds of finding better ones
        cen = L[keep].copy()
        for _ in range(12):
            d = (L ** 2).sum(1)[:, None] - 2 * L @ cen.T + (cen ** 2).sum(1)[None]; near = d.argmin(1)
            for j in range(256):
                m = near == j
                if m.any(): cen[j] = np.average(L[m], axis=0, weights=cnt[m])
        cq = np.abs(cen[..., None] - np.array(LEVELS)).argmin(-1); d = ((L[:, None] - np.array(LEVELS, float)[cq][None]) ** 2).sum(-1) if len(L) < 3000 else d; near = d.argmin(1); tiles = cq; idx = near[inv]
    else: tiles = u; idx = inv
    got = np.array(LEVELS)[tiles[idx]].reshape(H // 32, W // 32, 4, 4).transpose(0, 2, 1, 3).reshape(H // 8, W // 8); print('heights: %d tiles, off by %.2f rows on average, %.1f%% of places by more than 6' % (len(u), np.abs(got - c).mean(), 100 * (np.abs(got - c) > 6).mean()))
    stride = 16 if H == 2048 else 64; ix = np.zeros((2048 // stride, stride), np.uint8); ix[:H // 32, :W // 32] = idx.reshape(H // 32, W // 32); tl = np.zeros((256, 16), np.uint8); tl[:len(tiles)] = tiles; o = ix.tobytes() + (tl[:, ::2] << 4 | tl[:, 1::2]).astype(np.uint8).tobytes(); np.savez(key, b=np.frombuffer(o, np.uint8), got=got); return o, got
def mission(m, names, wl, base, got, k):
    """one unit: see MH in flow.asm"""
    H, W = wl[m['world']][0].shape; top = wl[m['world']][1]; st = m.get('stage', 0); g = got[m['world']]; lift = lambda x, y: int(g[y // 8, x // 8]); ways = game.WAYS; T_, P, rest = m.get('targets', []), [('man', x, y) for x, y in m.get('people', [])], m.get('rest', [])
    if st:
        ways, path = game.way(top); start = (path[1960], 1960); home = (112, 40); rng = np.random.default_rng(k); rest = []
        for i, y in enumerate(range(1800, 180, -54)):
            n = m['guns'][i % len(m['guns'])]; c = [x for x in range(24, 200) if top[y - 6:y + 7, x - 9:x + 10].max() < 3 and abs(x - path[y]) > (14 if n != 'drone' else 0)]
            if c: rest.append((n, int(rng.choice(c)), y) + ((int(rng.integers(1, 5)), 16) if n in ('drone', 'boat') else ()))
        rest += [('drum', path[y], y) for y in (1500, 1000, 500)] + [('crate', path[y], y) for y in (1250, 750)]; m['ways'] = ways
    else: start, home = m['start'], m['home']
    if 'roofs' in m:                                        # somebody on a roof: well apart from one another
        r = [tuple(int(v) for v in q) for q in np.load('build/roofs.npy')]; c = [q for q in r if 300 < q[0] < 740 and 150 < q[1] < 900]; P = []; pick = [c[0]]
        while len(pick) < m['roofs']: pick.append(max(c, key=lambda q: min(abs(q[0] - p[0]) + 2 * abs(q[1] - p[1]) for p in pick)))
        pick.sort(key=lambda q: -q[1]); m['people'] = [q[:2] for q in pick]; P = [('man', x, y) for x, y, h in pick]; rest = rest + [('gun', x + 0, y) for x, y, h in c if (x, y, h) not in pick][::max(1, len(c) // 7)]
    e = b''; D = [(0, 0), (1, -1), (1, 1), (-1, 1), (-1, -1)]; all_ = T_ + P + rest; assert len(all_) <= 48; m['all_'] = all_
    for i, t in enumerate(all_):
        n, x, y, d, r = (*t, 0, 0)[:5]; kind, pic, hp, wait, turns = game.KINDS[n]; f = names[pic]; dx, dy = D[d]; h = lift(x, y); assert 0 < x < W and 0 < y < H, t
        if n in ('tank', 'truck', 'gun', 'boat') and kind != game.GUN and h > 3: print('   %s: %s at %d,%d stands %d rows up' % (m['name'], n, x, y, h))
        if n in ('drum', 'crate') and h > 3: print('   %s: %s at %d,%d lies %d rows up' % (m['name'], n, x, y, h))
        e += bytes((kind, hp)) + w16(x) + w16(y - h) + bytes((dx & 255, dy & 255, (i * 5 & 31) if n == 'man' else r, r, 0 if n == 'man' else 20 + 7 * i % 40, f + (max(0, d - 1) if turns else 0), 0, f, 0, wait))
    at = MH + 832; w = b''.join(w16(x) + w16(y) for x, y in ways); nw = len(ways); assert nw <= 32; at += len(w); msg = pl = b''
    for t in (m['go'], m['all'] or ' '): p = plate(letters(' ' + t + ' ')); msg += w16(at + len(pl)) + w16(48 * 32 + (32 - len(t) - 2) // 2); pl += p
    from world2 import WORLDS
    sh = 0 if st else 64; h = w16(base[m['world']]) + bytes((H == 2048, WORLDS.index(m['world']))) + b''.join(w16(v) for v in (W - 129, H - 56, W - 20, H - 10, *home, *start)) + bytes((sh, 12 if st else 0, len(T_), len(T_) + len(P), st, nw)) + w16(HGTU + 2 * WORLDS.index(m['world'])) + msg
    o = (h.ljust(64, b'\0') + e).ljust(832, b'\0') + w + pl; mk, _ = marks(); assert len(o) + len(mk) <= UNIT, m['name']; return o.ljust(UNIT - len(mk), b'\0') + mk
def marks():
    """the map's marks and two of the particles' patterns: at the end of every mission's unit"""
    at = MH + UNIT - sum(len(fx.lst(d)) for d in fx.MARKS.values()) - sum(len(fx.pattern(fx.SMALL[n], 0)) for n in INMH); w = {}; b = b''
    for n in INMH: w['fx_' + n] = at + len(b); b += fx.pattern(fx.SMALL[n], at + len(b))
    for n, d in fx.MARKS.items(): w[n] = at + len(b); b += fx.lst(d)
    return b, w
INMH = 'SMOKE', 'RING'
def tables(names):
    at = 0; out = bytearray(TABN * UNIT); sy = {}
    def put(n, b, align=1):
        nonlocal at
        at = -(-at // align) * align; sy[n] = DATA + at; assert at + len(b) <= len(out), n; out[at:at + len(b)] = b; at += len(b)
    v = range(256); put('SHR0', b''.join(bytes(x >> 2 * s for x in v) for s in range(4)), 256); put('SHL0', b''.join(bytes((x << 8 - 2 * s) & 255 for x in v) for s in range(4)), 256)
    put('MASK', bytes(sum(3 << 2 * k for k in range(4) if not x >> 2 * k & 3) for x in v), 256); put('AIMT', bytes(int(round(math.atan2(x >> 4, x & 15) / (math.pi / 16))) if x else 0 for x in v), 256)
    S = [(math.sin(h * math.pi / 16) * 256, -math.cos(h * math.pi / 16) * 128) for h in range(32)]
    def way(n, k): put(n, b''.join(w16(x * k) for x, _ in S) + b''.join(w16(y * k) for _, y in S))
    way('FWDT', 2.25); way('REVT', -1.); way('SHOTT', 5.); way('FOET', 1.3); way('FOETH', 1.95)
    put('LOOKX', bytes(round(64 - 26 * x / 256) for x, _ in S)); put('LOOKY', bytes(round(35 - 13 * y / 128) for _, y in S))
    put('P_BIG', fx.pattern(fx.BIG, DATA + at))
    put('ARROWS', b''.join(pack(craft.arrow(h)).tobytes() for h in range(8))); print('tables: %d of %d bytes' % (at, len(out))); return bytes(out), sy
def pattern():
    b = bytearray(b'REDBACK1'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    return bytes(b)
def unroll():
    """the helicopter's own drawing, written out once for each width it comes in"""
    f = open('build/unroll.inc', 'w'); n = 0; w = f.write; bank = lambda k: ' ld a,%d\n out ($37),a\n' % k
    w('heli_fetch:\n')                                     # A = pose x 32 + heading -> its picture at POSE, and the calls to the right routines
    w(' ld l,a\n ld h,0\n add hl,hl\n add hl,hl\n add hl,hl\nhf_base: ld de,SPRITES\n add hl,de\n' + bank(7))
    w(' ld e,(hl)\n inc hl\n ld d,(hl)\n inc hl\n push de\n ld b,(hl)\n inc hl\n ld a,(hl)\n ld (h_rows),a\n inc hl\n ld a,(hl)\n ld (h_x),a\n inc hl\n ld a,(hl)\n ld (h_y),a\n inc hl\n ld c,(hl)\n')
    lo = min(CELLS); w(' ld a,b\n sub %d\n add a,a\n add a,a\n add a,a\n ld l,a\n ld h,0\n ld de,hf_tab\n add hl,de\n' % lo)
    for t in ('heli.dot', 'heli.shade', 'heli.body'): w(' ld e,(hl)\n inc hl\n ld d,(hl)\n inc hl\n ld (%s+1),de\n' % t)
    w(' pop hl\n ld b,0\n ld de,POSE\n ldir\n' + bank(3) + ' ret\n')
    w('hf_tab: ' + ''.join(' dw hd%d,ha%d,hb%d,0\n' % (C, C, C) for C in range(lo, max(CELLS) + 1)))
    for C in range(lo, max(CELLS) + 1):
        add = 32 - (C + 1)
        w('hd%d:' % C + ''.join(' ld (hr%d_%d+1),a\n' % (C, k) for k in range(C)) + ' add a,4\n' + ''.join(' ld (hl%d_%d+1),a\n' % (C, k) for k in range(C)) + ' ld a,(h_rows)\n ld ixl,a\n ld de,POSE\n ld bc,SHBUF\nhdr%d:\n' % C)      # SHL0 comes 4 pages on
        for k in range(C): w(' ld a,(de)\n inc e\n ld l,a\nhr%d_%d: ld h,0\n ld a,(hl)\n%s ld (bc),a\n inc c\nhl%d_%d: ld h,0\n ld a,(hl)\n ld ixh,a\n' % (C, k, ' or ixh\n' if k else '', C, k))
        w(' ld (bc),a\n inc c\n dec ixl\n jp nz,hdr%d\n ret\nha%d:\n' % (C, C))
        for m in (0x33, 0xCC):
            for k in range(C + 1): n += 1; w(' ld a,(de)\n inc e\n or a\n jr z,u%d\n ld c,a\n ld a,(bc)\n or %d\n cpl\n ld c,a\n ld a,(hl)\n xor $AA\n and c\n xor (hl)\n ld (hl),a\nu%d: inc hl\n' % (n, m, n))
            n += 1; w(' ld a,l\n add a,%d\n ld l,a\n jr nc,u%d\n inc h\nu%d:\n' % (add, n, n))
        w(' dec ixl\n jp nz,ha%d\n ret\nhb%d:\n' % (C, C))
        for k in range(C + 1): n += 1; w(' ld a,(de)\n inc e\n or a\n jr z,u%d\n ld c,a\n ld a,(bc)\n and (hl)\n or c\n ld (hl),a\nu%d: inc hl\n' % (n, n))
        n += 1; w(' ld a,l\n add a,%d\n ld l,a\n jr nc,u%d\n inc h\nu%d:\n dec ixl\n jp nz,hb%d\n ret\n' % (add, n, n, C))
    w('plate_ldi:' + ' ldi\n' * 32); f.close()
KERN_ORG, KERNN = 0x8A00, 8; SHARED = 'dead', 'film_done', 'joyok', 'r_sdhc', 'clipsec'; CLIPS = 'open', 'story', 'won', 'strait', 'foundry'; AFTER = {4: 'strait', 7: 'foundry'}         # AFTER: a flight's own film with music
def symbols(n): return {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % n) if len(l.split()) > 1}
def csum(x):
    e = d = 0
    for v in x: e = (e + v) & 255; d = (d + e) & 255; d = (d << 1 | d >> 7) & 255
    return d << 8 | e
def scans():
    """the pictures of the films with music, painted again only if something they show has changed"""
    key = '%08x' % zlib.crc32(b''.join(open('tools/%s.py' % n, 'rb').read() for n in ('scan', 'films', 'craft', 'world', 'world2', 'theme'))) ; f = 'build/scan.npz'
    if not (os.path.exists(f) and str(np.load(f)['key']) == key):
        jobs = [('open', k, 3) for k in range(3)] + [('story', 0, 1), ('won', 0, 1), ('strait', 0, 1), ('foundry', 0, 1)]; ps = [subprocess.Popen([sys.executable, 'tools/scan.py', n, str(k), str(m)]) for n, k, m in jobs]; assert not any([p.wait() for p in ps]); z = {}
        for n in CLIPS: q = [np.load('build/scan_%s_%d.npz' % (n, k)) for m, k, _ in jobs if m == n]; z[n] = np.concatenate([x['a'] for x in q]); z[n + 'css'] = np.concatenate([x['css'] for x in q])
        import scan; np.savez_compressed(f, key=key, load=scan.loading(), **z)
    return np.load(f)
def clipunits(n): import theme; return -(-(1536 + theme.SONGS[n][1] * 3584) // UNIT)
def reels_(main, z):
    """tools/scan.py's pictures and tools/theme.py's music -> the player, its kernel, the films, as FOX FORCE FIVE and PLUMMET make them"""
    import kernel as K, theme, scan; K.ABASE = 0xFA7C
    def player(**d): open('build/reel.asm', 'w').write(''.join('%s equ %d\n' % kv for kv in d.items()) + ' include "../src/reel.asm"\n'); c = zasm('build/reel.asm', 'reel'); return c, symbols('reel')
    base = dict({n: main[n] for n in SHARED}, KERN_ORG=KERN_ORG, ABASE=K.ABASE); _, y = player(KERN_SECS=1, KERN_SUM=1, **base); S = {n: y[n] for n in ('STACK', 'ktail', 'KTAIL_T', 'slow', 'nextk')}; S['SLOW_T'] = K.ENTRY_T + y['SLOW_X']; a, bb, ns = K.KINDS['HI']
    import pickle
    kk = zlib.crc32(open('tools/kernel.py', 'rb').read() + repr(sorted(S.items())).encode()); f = 'build/kernel.pkl'; got = pickle.load(open(f, 'rb')) if os.path.exists(f) else (0, 0)
    if got[0] != kk: got = (kk, K.Kernel('HI', KERN_ORG, a, bb, ns, S, 1160)); pickle.dump(got, open(f, 'wb'))
    k = got[1]; code = bytes(k.code); code += bytes(-len(code) % 512); ext = int(open('src/boot.asm').read().split('MAXEXT      equ ')[1].split()[0]); print('film player: kernel %d bytes, buffers from $%X' % (len(code), k.buf)); assert KERN_ORG + len(code) <= y['EXT'] and len(code) <= KERNN * UNIT and y['EXTS'] + 6 * ext + 2 <= k.buf, (len(code), hex(k.buf))
    pl, y2 = player(KERN_SECS=len(code) // 512, KERN_SUM=csum(code), **base); assert all(y[n] == y2[n] for n in S if n in y) and len(pl) <= UNIT
    D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {v: j for j, v in enumerate(k.lat)}; lpos = np.full(len(k.lat), -1)
    for i, (c, v) in enumerate(k.layout):
        if c == 'L': lpos[order[v]] = i
    for ad, v in k.mt.items(): lpos[order[v]] = D[ad]
    PA = np.array([D[K.ABASE + i] for i in range(k.lena)]); PB = np.array([D[K.ABASE - k.lenb + i] for i in range(k.lenb)]); body = [[], []]; kb = zlib.crc32(open('tools/theme.py', 'rb').read() + __import__('inspect').getsource(reels_).encode() + str(z['key']).encode(), kk); f = 'build/reels.pkl'
    if os.path.exists(f):
        got = pickle.load(open(f, 'rb'))
        if got[0] == kb: return pl, code, got[1]
    for name in CLIPS:
        pics = pack(z[name]).reshape(-1, 2048); n = len(pics); assert n == theme.SONGS[name][1]; T_ = (np.array(k.lat, np.int64)[None] + np.arange(n)[:, None] * K.PACKET).ravel(); gap = np.diff(np.append(T_, n * K.PACKET)); q = theme.render(name, (T_ + gap / 2) / 3546894., scan.CUES[name]); theme.check(name, q, T_ / 3546894.)
        # one version for the speaker (and BOTH), the socket silent; one made for the cassette socket, the speaker silent.  There is no room on the card for a third
        v = q.reshape(n, -1); tape = theme.tape(name, T_, gap, scan.CUES[name]).reshape(n, -1); theme.check_tape(name, tape.ravel(), T_ / 3546894.); lk = theme.locked(name, q, T_, 0), theme.locked(name, tape.ravel(), T_, 1); print('      buzz with the pictures: speaker %.1f dB, socket %.1f' % lk, flush=True); assert n < 500 or max(lk) < -20, 'it would buzz'; sp = np.array([0x20, 0, 1], np.uint8)[v + 1]; d = np.zeros((n, k.nsec * 512), np.uint8); d[:, PB] = pics[:, 1408:]; d[:-1, PA] = pics[1:, :1408]; nk = np.full(n, k.org); nk[-1] = 0x8003; d[:, D[k.buf]] = nk & 255; d[:, D[k.buf + 1]] = nk >> 8
        for o in (0, 1): d[:, lpos] = 8 | (1 | tape * 6 if o else sp) | (z[name + 'css'] * 16)[:, None]; b = pics[0, :1408].tobytes() + bytes(128) + d.tobytes(); body[o].append(b + bytes(-len(b) % UNIT)); assert len(body[o][-1]) == clipunits(name) * UNIT
    body = body[0] + body[1]; pickle.dump((kb, body), open(f, 'wb')); return pl, code, body
PAGED = 'snd_reset print controls pressed raw waitfs blank outset outp outmask level smode rotoff reached r_unit r_command r_sector r_in'.split()
def tune():
    """what the sound setting plays: three bars of the opening's theme (tools/theme.py, a1 a2 a4), a step a byte: 16 x bass + lead"""
    import theme; lead = ' '.join(theme.B[b][2] for b in ('a1', 'a2')).split() + 'A5 . . . . . .'.split(); low = []
    for r, o in (('D3', 'D4'), ('A#2', 'A#3')): low += [dict(r=r, o=o).get(c, '.') for c in 'r . r o r r r . r o r o'.split()]
    low += 'D3 . D3 D4 D3 . D3'.split(); ns = sorted({n for n in low if n != '.'}) + sorted({n for n in lead if n not in '.-'}); assert len(ns) < 16; ix = lambda n: ns.index(n) + 1 if n in ns else 0
    return dict(t_song=db([16 * ix(b) + ix(a) for a, b in zip(lead, low)] + [255]), t_inc='dw ' + ','.join(str(round(theme.hz(theme.midi(n)) * 65536 / (3546894 / 120.5))) for n in ns))
def pages(main):
    """src/pages.asm: the options, pause, how to play"""
    T_ = lambda *l: ','.join(text(t).replace('db ', '') for t in l); page = lambda *l: 'db ' + T_(*[' ' + t for t in l])
    menu = lambda *l: 'db %d\n' % len(l) + ''.join(' db %s,%s\n' % (k, T_(t)) for k, t in l); ask = ('K_STEER', 'STEERING'), ('K_SOUND', 'SOUND'), ('K_ROTOR', 'ROTOR'), ('K_HELP', 'HOW TO PLAY')
    w = dict(m_opt=menu(('K_LEVEL', 'LEVEL'), *ask, ('K_MAP', 'FLIGHT MAP'), ('K_INTRO', 'WATCH THE INTRO'), ('K_GO', 'BACK')), m_pause=menu(('K_GO', 'PAUSED: FLY ON'), ('K_MAP', 'MAP'), *ask, ('K_LEAVE', 'LEAVE THIS FLIGHT')),
             v_level='db ' + T_('EASY  ', 'NORMAL', 'HARD  '), v_steer='db ' + T_('ROTATE', 'DIRECT'), v_rotor='db ' + T_('ON ', 'OFF'), v_sound='db ' + T_('SPEAKER ', 'TAPE OUT', 'BOTH    '), w_none='db ' + T_(' ' * 32), w_both='db ' + T_('FILMS: ON THE SPEAKER ONLY.'.center(32)), **tune(),
             w_level='db ' + T_(*[t.center(32) for t in ('HITS HURT HALF. FUEL LASTS.', 'HITS HURT. LAND TO MEND.', 'THEY AIM AHEAD. ONE MEND ONLY.')]), w_steer='db ' + T_(*[t.center(32) for t in ('LEFT, RIGHT: TURN.  UP: FLY ON.', 'PUSH THE WAY YOU WANT TO GO.')]),
             h_one=page('THE CONTROLS', 'KEYS       JOYSTICK', 'Q A        UP DOWN     FLY', 'M ,        LEFT RIGHT  STEER', 'SPACE      FIRE        GUN', 'S          SECOND      ROCKET', 'P PAUSE    V MAP    T ROTOR', 'MAP: O/SECOND SETUP  I INTRO', 'PRESS FIRE'),
             h_two=page('GOOD TO KNOW', 'THE ARROW SHOWS THE WAY.', 'ROCKETS ^ BREAK BIG TARGETS.', 'RED CRATES HOLD MORE ROCKETS.', 'DRUMS ARE FUEL: FLY OVER.', 'PEOPLE: HOVER, THEY CLIMB.', 'LET GO OVER YOUR PAD TO LAND.', 'THERE IT MENDS AND FILLS UP.', '* IS HOW MANY HX-1 ARE LEFT.'))
    open('build/pages.asm', 'w').write('NSTEP equ %d\nSAVEU equ %d\n' % (len(game.M), SAVEU) + ''.join('%s equ %d\n' % (n, main[n]) for n in PAGED) + ' include "../src/pages.asm"\nt_lev: db $09,$08,$28,$0F,$0F,$09,$0F,$0E,$28\n assert HIGH(t_lev)==HIGH(t_lev+8)\n' + ''.join('%s: %s\n' % kv for kv in w.items())); c = zasm('build/pages.asm', 'pages'); print('pages: %d of %d bytes' % (len(c), UNIT)); assert len(c) <= UNIT; return c
def extra(main, C, names):
    """src/extra.asm: the map and the particles.  Always there"""
    d = dict({n: main[n] for n in XUSES}, MAPU=C['MAPU'], NWORLD=C['NWORLD'], P_BIG=C['P_BIG'], SPR_RADAR=names['radar'], SPR_TURRET=names['turret0'], SPR_WRECK=names['wreck'], **marks()[1]); d['fx_SPRAY'] = SPRAYAT; d.update({'P_' + n: k + 1 for k, n in enumerate(fx.SMALL)}); out = ''
    assert [names[n] - names['radar'] for n in ('radar', 'bunker', 'mast', 'core')] == [0, 1, 2, 3]
    for n, p in fx.SMALL.items():
        if n in INMH or n == 'SPRAY': continue
        seen = {}; body = ''; ls = []
        for q in map(fx.lst, p):
            if q not in seen: seen[q] = 'fx_%s%d' % (n, len(seen)); body += '%s: %s\n' % (seen[q], db(q))
            ls.append(seen[q])
        out += 'fx_%s: db %d\n dw %s\n' % (n, len(p), ','.join(ls)) + body
    w = dict(w_whole='WHOLE MAP  FIRE:TARGETS  V:BACK', w_list='STICK:NEXT  FIRE:LOOK', w_look='STICK:LOOK   FIRE:MAP   V:BACK', w_map='V:MAP  ', w_setup='O:SETUP', w_intro='I:INTRO'); nm = ['LANDING PAD', 'THE WAY OUT', 'RADAR', 'BUNKER', 'MAST', 'CORE', 'TRUCK', 'PERSON', 'FUEL', 'ROCKETS', 'COMMAND']
    out += ''.join('%s: %s\n' % (k, text(t)) for k, t in w.items()) + 'w_names: ' + ''.join(' %s\n' % text(t) for t in nm) + 'w_kinds: db 2,6,10,7,6,8,12,9,11,10\nfxpat: dw P_BIG,%s\n' % ','.join('fx_' + n for n in fx.SMALL)
    dots = [c << 6 - 2 * k for c in range(4) for k in range(4)] + [255 ^ 3 << 6 - 2 * k for c in range(4) for k in range(4)]
    open('build/extra.asm', 'w').write(''.join('%s equ %d\n' % kv for kv in d.items()) + ' include "../src/extra.asm"\n' + out + 'xend: ds $EFE0-xend,0\ndotcol: %s\n' % db(dots)); c = zasm('build/extra.asm', 'extra'); print('map and particles: %d of %d bytes' % (symbols('extra')['xend'] - XTRA + 32, UNIT)); assert len(c) == UNIT, len(c); return c
SPRAYAT = 0x10000 - len(fx.pattern(fx.SMALL['SPRAY'], 0))
XUSES = 'title nfields sfx pollfs tickcode ticks dead_t blink alt gh px py armour where ovl ncamx ncamy leave frame_page raw kheld rload2 rotoff quietly print f_part pressed held seq load_mission quiet read_unit buftop f_show lastp camx camy ask read_end spr'.split()
def crash(main, xs, names, W_TRENCH):
    """src/crash.asm: how we go down.  Always there"""
    d = {n: main[n] for n in CUSES}; d.update({n: xs[n] for n in ('fxnew', 'dots', 'below')}, W_TRENCH=W_TRENCH, SPR_WRECK=names['wreck'], SPR_FIRE=names['fire0'], BROKEN=BROKEN, M_MAYDAY=list(game.MSG).index('M_MAYDAY'), M_LOST=list(game.MSG).index('M_LOST')); d.update({'P_' + n: k + 1 for k, n in enumerate(fx.SMALL)}); out = ''
    crunch = [1, 1, 1, 2, 1, 2, 60, 2, 1, 1, 2, 45, 2, 2, 1, 1, 2, 2, 40, 2, 2, 32, 2, 2, 28, 2, 24, 2, 20, 2, 18, 0]
    src = lambda o: ''.join('%s equ %d\n' % kv for kv in d.items()) + ' include "../src/crash.asm"\ncrunch: %s\ns_drone: %s\n' % (db(crunch), db(fx.lst(fx.shade()))) + o + 'c_last: ds %d-c_last,0\n %s\n' % (SPRAYAT, db(fx.pattern(fx.SMALL['SPRAY'], SPRAYAT)))
    for n, p in fx.CRASH.items():
        seen = {}; body = ''; ls = []
        for q in map(fx.lst, p):
            if q not in seen: seen[q] = '%s%d' % (n, len(seen)); body += '%s: %s\n' % (seen[q], db(q))
            ls.append(seen[q])
        out += '%s: db %d\n dw %s\n' % (n, len(p), ','.join(ls)) + body
    open('build/crash.asm', 'w').write(src(out)); c = zasm('build/crash.asm', 'crash'); print('shot down: %d of %d bytes' % (UNIT - SPRAYAT + symbols('crash')['c_last'], UNIT)); assert len(c) == UNIT; return c
CUSES = 'nfields howl dead_t blink turn alt px py px_f py_f vx vy hd8 gh hsx hsy ofx ofy lastp ticks pressed sfxp sfxpri hf_base FWDT boom_in sfx say ease4 go_on between pollfs getgh heading where spr heli.spot'.split()
def main():
    import films
    from world2 import WORLDS
    wl = worlds(); pat = pattern(); a = b = 0
    for x in pat: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
    spr, names = sprites(); hel = helicopter(); brk = helicopter(True); tab, sy = tables(names); hg = {}; got = {}
    for n in WORLDS: hg[n], got[n] = heights(wl[n][1])
    NS = len(game.M); base = {n: 0 for n in WORLDS}; [mission(m, names, wl, base, got, k) for k, m in enumerate(game.M)]        # (once over: the films show what stands where)
    import pickle
    k = zlib.crc32(b''.join(open('tools/%s.py' % n, 'rb').read() for n in ('films', 'game', 'craft', 'world', 'world2')) + repr(GL).encode()); f = 'build/films.pkl'      # (kept until something they show has changed)
    got_ = pickle.load(open(f, 'rb')) if os.path.exists(f) else (0, 0, 0)
    if got_[0] != k: got_ = (k, *films.make(wl, game.M, glyph, GL)); pickle.dump(got_, open(f, 'wb')); films.sheet(got_[2], got_[1], 'build/films.png')
    _, menu, reels = got_; at = MENUU + len(menu); ft = []; fn = {None: 0}
    for k, (n, r) in enumerate(reels.items()): ft.append((at, len(r))); fn[n] = k + 1; at += len(r)
    PLAYU = at; KERNU = at + 1; at += 1 + KERNN; LOADU = at; at += 1; OVLU = at; at += 1; clipu = []
    for n in CLIPS * 2: clipu.append(at); at += clipunits(n)
    MAPU = at; maps = fx.maps(wl); at += len(maps)
    assert at * 4 < 65536; z = scans(); WORLDU = (at + 1) // 2 * 2; at = WORLDU
    for n in WORLDS: H, W = wl[n][0].shape; base[n] = at // 2; at += (W - 128) * H // 32
    # the loader counts whole clusters, up to 64K each
    total = at; assert -(-total // 32) * 16 <= 65535, 'past 256 MB: %d K too much' % (total * 2 - 4095 * 64); miss = [mission(m, names, wl, base, got, k) for k, m in enumerate(game.M)]; demo = dict(game.M[0], all='', go=' '); miss.append(mission(demo, names, wl, base, got, 0)); assert MISSU + len(miss) <= BROKU and HGTU + 2 * len(WORLDS) <= MENUU
    ident = zlib.crc32(b''.join([spr, hel, brk, repr(fx.CRASH).encode(), tab, *miss, *menu, *maps, *hg.values()] + [x for r in reels.values() for x in r] + [wl[n][0].tobytes() for n in WORLDS] + [open('src/' + f, 'rb').read() for f in sorted(os.listdir('src'))] + [open('tools/%s.py' % f, 'rb').read() for f in ('theme', 'scan', 'kernel')])) & 0xFFFF
    C = dict(sy, CRASHU=CRASHU, BROKU=BROKU, BROKEN=BROKEN, MAPU=MAPU, NWORLD=len(WORLDS), PATSUM=b << 8 | a, IDENT=ident, PATU=PATU, SPRU=SPRU, SPRN=SPRN, HELU=HELU, HELN=HELN, TABU=TABU, TABN=TABN, SAVEU=SAVEU, MISSU=MISSU, MENUU=MENUU, NSTEP=NS, M_DEMO=NS, F_TITLE=fn['title'], PLAYU=PLAYU, OVLU=OVLU, KERNU=KERNU, KERNN=KERNN, KERN_ORG=KERN_ORG, NCLIP=len(CLIPS), ROTUP=craft.ROTUP, HITX=HITX, HITY=HITY, TURNMAX=5,
             SPR_SHOT=names['shot0'], SPR_BOOM=names['boom0'], SPR_TURRET=names['turret0'], SPR_FIRE=names['fire0'], SPR_WRECK=names['wreck'], SPR_ROTOR=names['rotor0'], SPR_MAN=names['man0'], SPR_ROPE=names['rope'], SPR_DRONE=names['drone0'], **{k: i for i, k in enumerate(game.MSG)})
    const = lambda l, s, o=1, p=1: open('build/const.inc', 'w').write(''.join('%s equ %d\n' % kv for kv in dict(C, PLAYLEN=l, PLAYSUM=s, OVLLEN=o, OVLSUM=p).items())); const(1, 1)
    with open('build/data.inc', 'w') as f:
        f.write('font: ' + db([x for ch in GL for x in glyph(ch)]) + '\ns_panel: %s\ns_fps: %s\ns_lvls: %s\ns_setup: %s\n' % (text(' ARM       FUEL       ^   *'), text(' A SECOND  LATE '), ','.join(text(t).replace('db ', '') for t in ('EASY  ', 'NORMAL', 'HARD  ')).replace('', 'db ', 1), text('O:SETUP')))
        f.write('howl: %s\n' % db([1 if t % 9 == 8 else int((215 - 2.3 * t) * (1, .97, .74, .71)[t % 4]) for t in range(66)] + [0]))
        f.write('MSGS: ' + ''.join('dw %d,%d\n ' % (p, 48 * 32 + (32 - len(t) - 2) // 2) for p, t in zip(names['plates'], [t for t in game.MSG.values() if t])) + '\n')
        f.write('FILMT: ' + ''.join('dw %d,%d\n ' % t for t in ft) + '\nSEQ: ' + ''.join('db %d,%d,%d\n ' % (k, fn['before%d' % k], 128 + CLIPS.index(AFTER[k]) if k in AFTER else fn.get('after%d' % k, 0)) for k in range(NS)) + '\nCLIPT: dw ' + ','.join(str(u * 4) for u in clipu) + '\n')
    unroll()
    zasm('src/main.asm', 'main'); at_ = symbols('main'); pl, kern, body = reels_(at_, z); ov = pages(at_); xt = extra(at_, C, names); cr = crash(dict(at_, FWDT=sy['FWDT']), symbols('extra'), names, WORLDS.index('s3')); const(len(pl), csum(pl), len(ov), csum(ov)); m = zasm('src/main.asm', 'main' + TAG); assert all(symbols('main')[n] == at_[n] for n in (*SHARED, *PAGED, *XUSES, *CUSES) if n in at_); assert len(m) <= 0x2600, 'it runs into the helicopter buffers: %d over' % (len(m) - 0x2600); print('program: %d of %d bytes' % (len(m), 0x2600)); assert len(m) <= MAINN * UNIT
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    M = dict(s_title=NAME, s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag=NAME + '.DAT: COPY IT AGAIN', s_eold=NAME + '.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nLOADU equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, LOADU, MAINU, MAINN, ident) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in M.items()))
    boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('s_file: db 34,"%s",34,0\nPSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (NAME, BSECS, len(boot), sum(boot) & 255, msg('NO %s.DAT' % NAME), msg('CARD READ ERROR'), msg('WRONG %s.DAT' % NAME)))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/%s.VZ' % NAME, '0x7B00', NAME])
    h = bytearray(WORLDU * UNIT); h[:8] = MAGIC; h[512:512 + len(boot)] = boot; save = MAGIC + bytes((0, 255, 0, 1, 0))
    for u, x in [(MAINU, m), (PATU, pat), (SPRU, spr), (SPRU + 6, xt), (CRASHU, cr), (BROKU, brk), (MAPU, b''.join(maps)), (HELU, hel), (TABU, tab), (SAVEU, save)] + [(MISSU + k, x) for k, x in enumerate(miss)] + [(HGTU + 2 * k, hg[n]) for k, n in enumerate(WORLDS)] + [(MENUU, b''.join(menu))] + [(t[0], b''.join(r)) for t, r in zip(ft, reels.values())]: h[u * UNIT:u * UNIT + len(x)] = x
    for u, x in [(PLAYU, pl), (KERNU, kern), (LOADU, pack(z['load']).tobytes()), (OVLU, ov)] + list(zip(clipu, body)): h[u * UNIT:u * UNIT + len(x)] = x
    assert len(h) == WORLDU * UNIT
    with open('release/%s.DAT' % NAME, 'wb') as f:
        f.write(h)
        for n in WORLDS:
            H, W = wl[n][0].shape; assert f.tell() == base[n] * 4096; P = [pack(np.pad(wl[n][0], ((0, 8), (0, 8)))[:, s:s + W + 4]) for s in range(4)]
            for x in range(W - 128): q = P[x & 3][:, x >> 2:(x >> 2) + 32]; f.write(q[:H].tobytes()); f.write(q[8:].tobytes())
        assert f.tell() == total * UNIT
    if 'nozip' not in sys.argv: z = 'release/%s-sd.zip' % NAME; mkzip.make(z, NAME, ['release/%s.%s' % (NAME, e) for e in ('VZ', 'DAT')]); print('zip %.1f MB' % (os.path.getsize(z) / 1e6)); assert os.path.getsize(z) < 100e6
    print('%s.DAT %.1f MB, films %d units of 2K' % (NAME, total * UNIT / 1e6, sum(len(r) for r in reels.values())))
if __name__ == '__main__': main()
