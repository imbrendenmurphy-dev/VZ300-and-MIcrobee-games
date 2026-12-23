#!/usr/bin/env python3
"""py build.py   builds release/VMAX.VZ, the circuits VMAX1-9 and VMAXA-F.DAT, VMAXP.DAT (pilots' pages, tools/hangar.py) and VMAX0.DAT (films)
The rendered circuits are cached in build/film0.bin to film14.bin: pass --film (or --film 0 2) after changing tools/render_game.py or tools/tracks.py."""
import os, sys, subprocess, math, zlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, 'tools')
import render_game as rg, music, tracks, craft, hangar, letters
VZ = next(d for d in ('../../VZonPC/tools/', '../VZonPC/tools/') if os.path.isdir(d))      # the assembler

GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
def glyph(ch, fg=1):
    out = []
    for d in F[ch]:
        v = int(d); b = 0
        for k in (2, 1, 0): b = b << 2 | (fg if v >> k & 1 else 2)
        out.append(b << 2 | 2)
    return out
def text(s): return 'db ' + ','.join(str(GL.index(c)) for c in s) + ',$FF'
def leantab():
    return [[2 * (8 + int(math.floor(t / 2 * (s - 7.5) / 7.5 + .5))) for s in range(16)] for t in range(-16, 17)]

C = {'G': 0, 'Y': 1, 'B': 2, 'R': 3}
SIZES = [24, 20, 17, 14, 12, 10, 8, 7, 6, 5, 4, 3, 2]

TRACKS = [t['name'] for t in tracks.T]
SHORT = [t['short'] for t in tracks.T]      # for the records page: 7 letters
TEAMNAMES = ['VEGA', 'ROOK', 'KITE', 'JUNO', 'MOSS', 'YOU']
SETS = [t['colours'] for t in tracks.T]             # colour sets. Codes in the second: G buff, Y cyan, B magenta, R orange
SWAP = [t in (3, 6, 11, 13) for t in range(len(TRACKS))]              # the road is Y there: the craft's Y becomes G
TEAMPILOT = (1, 2, 3)                               # whose colours a team's craft have on the track
# power: the share of a full tank a clean lap of 2,040 pictures takes at each level; longer laps take somewhat more
USE = (.22, .42, .53)
# added to every rival's best speed, per track; and how much more power it takes (the smooth, fast ones are about picking that up)
PACE = (0, 18, 3, 8, 14, 0, 12, 8, 38, 24, 40, 14, 10, 32, 5)
MORE = {8: 2.6, 9: 2.3, 10: 2.9, 13: 2.2}
def trk(k):
    t = tracks.T[k]; p = PACE[k] & 0xFFFF
    return bytes([round(131072 * u * MORE.get(k, 1) * (t['n'] / 2040) ** .35 / t['n']) for u in USE] + [p & 255, p >> 8])     # and the rivals' pace
LETTERS = '123456789ABCDEF'; DARK = (1, 3, 8, 11, 13)      # where the lettering is buff
CEND = int(open('build/cells.txt').read()) if os.path.exists('build/cells.txt') else 90      # LOW(cells+90) in draw.asm
def encode(g, shifts):
    """columns of what isn't blank: db blank rows x 2, CEND - rows x 6 ; mask, data for each.  All shifts padded to one size"""
    w = len(g[0]); cols = (w + (3 if shifts > 1 else 0) + 3) // 4; S = []
    for sh in range(shifts):
        rows = ['.' * sh + r + '.' * (cols * 4 - sh - w) for r in g]; out = b''
        for c in range(cols):
            q = [r[c * 4:c * 4 + 4] for r in rows]; on = [k for k, s in enumerate(q) if s != '....']
            if not on: out += bytes([0, CEND]); continue
            out += bytes([on[0] * 2, CEND - 6 * (on[-1] - on[0] + 1)])
            for s in q[on[0]:on[-1] + 1]:
                m = v = 0
                for ch in s: m = m << 2 | (3 if ch == '.' else 0); v = v << 2 | (0 if ch == '.' else C[ch])
                out += bytes([m, v])
        S.append(out)
    n = max(map(len, S)); return b''.join(s.ljust(n, b'\0') for s in S), cols, len(g), n

def banner(s):
    """a message for the race: whole cells of 4 dots, quick to copy (see banner in draw.asm)"""
    r = letters.rows(letters.fit(s, 92, 12)); n = (len(r[0]) + 3) // 4; at = (32 - n) // 2; out = bytes([128 | at])
    for c in range(n):
        q = [x[c * 4:c * 4 + 4].ljust(4, '.') for x in r]; i = last = 0
        while i < len(q):
            if q[i] == '....': i += 1; continue
            k = i
            while k < len(q) and q[k] != '....': k += 1
            out += bytes([(i - last) * 2, 3 * (14 - (k - i))]) + bytes(sum(C[ch if ch != '.' else 'B'] << (6 - 2 * j) for j, ch in enumerate(v)) for v in q[i:k]); last = i = k
        out += b'\xff'
    return out[:-1] + b'\xfe'
READY = {'s_ready': 'GET READY', 's_go': 'GO!', 's_final': 'FINAL LAP', 's_low': 'LOW POWER', 's_out': 'NO POWER'}     # at the end of the pilots' 8K
def ready():
    b = {k: banner(v) for k, v in READY.items()}; at = 0x6800 - sum(map(len, b.values())); out = b''; sy = {}
    for k, v in b.items(): sy[k] = at + len(out); out += v
    return out, sy
def logo(at=0x4800 + 528):
    """the title page's big name, in two sprites"""
    g = letters.logo(); r = letters.rows(g); r = [('..' + v).ljust(128, '.')[:128] for v in r]; assert len(r) == 26, len(r)
    e = [encode(r[:13], 1), encode(r[13:], 1)]; p = at + 16; out = b''; hd = b''
    for d, cols, rows, st in e: hd += bytes([p + len(out) & 255, p + len(out) >> 8, cols, rows, 0, 0, 0, 0]); out += d
    return hd + out
def data_block(t):
    """-> track t's 10K for $C000 (its first two bytes still to be filled in), symbols"""
    ents = []; blobs = []
    def add(g, shifts=4):
        b, cols, rows, st = encode(g, shifts); ents.append((len(blobs), cols, rows, st, (len(g[0]) + 1) // 2)); blobs.append(b)
    for team in range(3):
        for w in SIZES: add(craft.paint(RIVALS[team][w], craft.colours(TEAMPILOT[team], SWAP[t])))
    g = letters.fit(TRACKS[t], 124, 13); add(letters.rows(g), 1); nx = (128 - g.shape[1]) // 8 * 4       # the track's name
    blobs[-1] = blobs[-1].ljust(964, b'\0'); assert len(blobs[-1]) == 964
    msgs = [banner(v) for v in ('LAP 2', 'SLIPSTREAM', '3', '2', '1')]; blobs += msgs
    # projection: for each distance ahead, knot, sixteenths on, scale, size
    proj = b''; K = rg.KNOTS; z = lambda g: rg.SHIPZ + g * rg.D
    for i in range(232):
        g = i / 8 if i < 128 else i - 112
        k = max(j for j in range(len(K) - 1) if K[j] <= g)
        f = (1 / z(K[k]) - 1 / z(g)) / (1 / z(K[k]) - 1 / z(K[k + 1]))      # even steps on the screen
        s = rg.SHIPZ / z(g)
        proj += bytes([k, min(15, int(f * 16)), min(255, round(s * 256)), min(range(len(SIZES)), key=lambda j: abs(SIZES[j] - 24 * s))])
    base = 0xC000; pos = []; p = base + 2 + len(ents) * 8 + len(proj)
    for b in blobs: pos.append(p); p += len(b)
    body = b''.join(bytes([pos[b] & 255, pos[b] >> 8, c, r, st & 255, st >> 8, nx if r == 15 and b == len(ents) - 1 else hw, 0]) for b, c, r, st, hw in ents) + proj + b''.join(blobs)
    fontd = base + 2 + len(body); body += bytes([8 + 16 * SETS[t]] + [x for c in GL for x in glyph(c, 0 if t in DARK else 1)]); trkd = base + 2 + len(body); body += trk(t)
    d = bytes(2) + body
    assert len(d) <= 10240, len(d)
    sy = {'s_lap2': pos[-5], 's_slip': pos[-4], 's_num3': pos[-3], 's_num2': pos[-2], 's_num1': pos[-1], 'COLOURS': fontd, 'FONTD': fontd + 1, 'FONTLEN': 5 * len(GL), 'RSHIP': base + 2, 'NSIZE': len(SIZES), 'TRK': trkd, 'NAMEART': base + 2 + 3 * len(SIZES) * 8,
          'PROJ': base + 2 + len(ents) * 8}
    print('sprites and tables: %d bytes' % len(d))
    return d.ljust(10240, b'\0'), sy

def crew_block(pilot, t):
    """-> the 8K of a pilot's own sprites for $4800, in the colours of track t"""
    col = craft.colours(pilot, SWAP[t]); E, K, Y = col['E'], col['C'], 'G' if SWAP[t] else 'Y'
    G = [craft.paint(r, col) for r in FRAMES[pilot]]
    team = craft.TEAM[pilot]; mouths = ((6, 3), (18, 3)) if team == 0 else ((12, 4),) if team == 1 else ((12, 3), (4, 1), (20, 1))
    for size, wob in ((2, 0), (3, 1), (5, 0), (5, 1)):
        g = [['.'] * 25 for _ in range(5)]
        for x, hw in mouths:
            n = size if hw > 1 else max(1, size - 2)
            for y in range(n):
                k = max(0, round((hw + (size > 4)) * (1 - (y / n) ** 2) - .5))
                for d in range(-k, k + 1):
                    if y == n - 1 and wob and d % 2: continue
                    g[y][x + d] = K if abs(d) <= k // 2 and y < n - 1 else E
        G.append([''.join(r) for r in g])
    for ph in (0, 1):
        g = [['.'] * 25 for _ in range(5)]
        for x in range(25):
            y = [1, 0, 2, 3, 1, 2, 4, 2][(x + ph * 3) % 8]; g[y][x] = Y if (x + ph) % 3 else 'B'
            if (x + ph) % 4 == 0 and y < 4: g[y + 1][x] = 'B'
        G.append([''.join(r) for r in g])
    for sp in (['....Y.....', 'Y...R..Y..', '..Y.YY....', '.RYYYYYR.Y', '..YYRY....', 'Y..Y..R...', '...R....Y.'], ['Y.....R..Y', '.....Y....', '..R.YYR...', '...YYYY...', '.Y.RYY.Y..', '......Y...', '..Y......R']):
        G.append([r.replace('Y', Y) for r in sp])
    G.append(['RRRRR', 'BRRRB', '.BRB.'])
    head = b''; body = b''; at = 0x4800 + len(G) * 8
    for g in G:
        d, cols, rows, st = encode(g, 4); a = at + len(body); head += bytes([a & 255, a >> 8, cols, rows, st & 255, st >> 8, (len(g[0]) + 1) // 2, 0]); body += d
    d = head + body; ms = ready()[0]; assert len(d) + len(ms) <= 8192, (len(d), len(ms))
    if t == 0: print('%s: %d of 8192 bytes' % (craft.PILOTS[pilot], len(d)))
    return d.ljust(8192 - len(ms), b'\0') + ms

FILMLEN = int(open('build/filmlen.txt').read()) if os.path.exists('build/filmlen.txt') else 1
def make_films(part, pat, ident):
    """VMAX0.DAT: the pattern, film.asm, the kernel, the films of tools/film.py"""
    import pickle, film, kernel as K
    from numpy import array, frombuffer, full, zeros, uint8, arange, where
    K.ABASE = 0xE280; ORG = 0x9C00; d = dict(KERN_ORG=ORG, KERN_SECS=1, KERN_SUM=0, FILM_ABASE=K.ABASE)
    def asm(units):
        open('build/films.inc', 'w').write(' dw ' + ','.join(map(str, units)) + '\n'); b = part('film', ['glide', 'extra'], d)
        return b, {p[1]: int(p[0], 16) for p in map(str.split, open('build/film.sym')) if len(p) == 2}
    src = [m.__file__ for m in (film, film.shots, film.native, film.sfx, music, hangar, craft, letters, tracks, rg)]; fc = 'build/films_%08x.pkl' % zlib.crc32(b''.join(open(f, 'rb').read() for f in src))
    if not os.path.exists(fc): pickle.dump(film.films(), open(fc, 'wb'))
    F = pickle.load(open(fc, 'rb')); _, sy = asm([0] * len(F))
    S = dict(STACK=sy['FSTACK'], ktail=sy['ktail'], KTAIL_T=sy['KTAIL_T'], slow=sy['slow'], nextk=sy['nextk'], SLOW_T=K.ENTRY_T + sy['SLOW_X'])
    fn = 'build/kernel_%08x.pkl' % zlib.crc32(repr((S, ORG, K.ABASE)).encode() + open(K.__file__, 'rb').read())
    if not os.path.exists(fn): a, b, ns = K.KINDS['HI']; pickle.dump(vars(K.Kernel('HI', ORG, a, b, ns, S, 1160)), open(fn, 'wb'))
    k = type('Made', (), pickle.load(open(fn, 'rb'))); code = bytes(k.code); print('kernel: %d bytes, %d T a sector' % (len(code), k.tokT))
    secs = -(-len(code) // 512); assert ORG + secs * 512 <= sy['FILMORG']; code += bytes(-len(code) % 2048)
    e = s2 = 0
    for x in code[:secs * 512]: e = (e + x) & 255; s2 = (s2 + e) & 255; s2 = (s2 << 1 | s2 >> 7) & 255
    d.update(KERN_SECS=secs, KERN_SUM=s2 << 8 | e)
    # where each latch write and each picture byte sits in a packet
    D = {v: i for i, (c, v) in enumerate(k.layout) if c == 'D'}; order = {w: j for j, w in enumerate(k.lat)}; lpos = full(len(k.lat), -1)
    for i, (c, v) in enumerate(k.layout):
        if c == 'L': lpos[order[v]] = i
    for a, w in k.mt.items(): lpos[order[w]] = D[a]
    assert (lpos >= 0).all()
    A = array([D[K.ABASE + i] for i in range(k.lena)]); B = array([D[K.ABASE - k.lenb + i] for i in range(k.lenb)]); N = D[k.buf], D[k.buf + 1]
    lat = array(k.lat); late = (lat < K.FIELD) & ((lat - 22) // K.LINE - K.PIC >= 44 * 3)     # the first field's bottom rows still show the picture before
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: Q = list(ex.map(lambda g: film.native.track(g[3], k, K, '16' if os.environ.get('QUICK') else '64'), F))
    body = b''; units = []; SPK = array([0, 1, 0x20], uint8); base = 2 + len(code) // 2048
    for (name, pics, sets, _), q in zip(F, Q):
        units.append(base + len(body) // 2048); out = [pics[0][:1408].rjust(1536, b'\0')]
        for p, pic in enumerate(pics):
            o = zeros(k.nsec * 512, uint8); old = sets[max(0, p - 1)]; o[lpos] = 8 | SPK[q[p] % 3] | where(late, 16 * old, 16 * sets[p]).astype(uint8)
            o[B] = frombuffer(pic[1408:], uint8); nk = sy['FILMORG'] + 3
            if p + 1 < len(pics): o[A] = frombuffer(pics[p + 1][:1408], uint8); nk = ORG
            o[N[0]], o[N[1]] = nk & 255, nk >> 8; out.append(o.tobytes())
        body += b''.join(out); body += bytes(-len(body) % 2048 + 2048); print('film %s: %.1f s' % (name, len(pics) / 25))
    b, _ = asm(units); assert len(b) <= 2046
    open('release/VMAX0.DAT', 'wb').write(pat + b.ljust(2046, b'\0') + bytes([ident & 255, ident >> 8]) + code + body + bytes(4096))
def dbs(v): return '\n'.join(' db ' + ','.join(map(str, v[i:i + 24])) for i in range(0, len(v), 24))

if __name__ == '__main__':
    os.makedirs('build', exist_ok=True); os.makedirs('release', exist_ok=True)
    again = [int(a) for a in sys.argv[sys.argv.index('--film') + 1:]] or list(range(len(TRACKS))) if '--film' in sys.argv else []
    for t in range(len(TRACKS)):
        if t in again or not os.path.exists('build/film%d.bin' % t):
            print('rendering track', t + 1); subprocess.check_call([sys.executable, 'tools/render_game.py', '--film', 'build/film%d.bin' % t], env={**os.environ, 'GW_TRACK': str(t)})
    RIVALS = [{w: craft.rival(k, w) for w in SIZES} for k in range(3)]; FRAMES = [[craft.pose(p, k) for k in range(7)] for p in range(6)]
    blocks = [data_block(t) for t in range(len(TRACKS))]; pat = rg.pattern(); sy = blocks[0][1]; assert all(b[1] == sy for b in blocks); sy.update(ready()[1])
    ident = zlib.crc32(repr([t['n'] for t in tracks.T]).encode() + b''.join(b[0] for b in blocks) + b''.join(open(f, 'rb').read() for f in ('src/glide.asm', 'src/draw.asm', 'src/stream.asm', 'src/sound.asm', 'src/fe.asm', 'src/extra.asm', 'src/crew.asm', 'tools/craft.py', 'tools/music.py'))) & 0xFFFF; sy['BUILD_ID'] = ident
    a = b = 0
    for x in pat: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
    T = {'s_title': 'V-MAX', 's_demo': 'DEMO', 's_wait': 'LOADING TRACKS', 's_start': 'PRESS RETURN',
         's_pick': 'TRACK  1/15  M , CHANGE   R BACK', 's_hud': ' P6/6 L1/3 000KPH 0:00.0', 's_res1': 'YOU CAME 1ST', 's_res2': 'TIME 0:00.0 ', 's_res3': 'BEST 0:00.0 ',
         's_efile': 'CANT OPEN VMAX1.DAT', 's_ecard': 'CARD READ FAILED', 's_efrag': 'CANT MAP VMAX1.DAT', 's_eold': 'VMAX1.DAT IS ANOTHER VERSION'}
    TX = {'s_rlap': 'BEST LAP 0:00.00 AAA', 's_rrace': 'BEST RACE 0:00.00 AAA', 's_ghost': 'GHOST 0:00.00', 's_noghost': 'NO GHOST YET ', 's_unsaved': 'GHOST IS NOT SAVED', 's_trial': ' TT   L1   000KPH 0:00.0',
          's_level': 'Q A LEVEL PRO   ', 's_levels': 'NOVICE', 's_levels1': 'PRO   ', 's_levels2': 'ELITE ', 's_first': 'GHOST!', 's_round': 'BRONZE CUP ROUND 1/5 RETURN RACE', 's_rchg': ' M , CHANGE', 's_rrun': 'RETURN RACE', 's_lapm': '', 's_lapt': ' 0:00.00 +0.00 '}
    TF = {'s_help': 'M , STEER Q GO W TURBO A BRAKE', 's_menu': '-  SINGLE RACE -', 's_m1': '- CHAMPIONSHIP -', 's_m2': '-  TIME TRIAL  -', 's_m3': '-   RECORDS    -', 's_after': 'AFTER ROUND 1 OF 5',
          's_won': 'YOU WIN THE BRONZE CUP!', 's_won2': 'YOU WIN THE SILVER CUP!', 's_won3': ' YOU WIN THE GOLD CUP! ', 's_lost': 'YOU FINISHED 1ST OVERALL', 's_npe': 'NPE', 's_recs': 'CUP NPE', 's_cols': 'LAP          RACE', 's_time': '0:00.00 AAA', 's_none': ' NONE YET  ', 's_nlap': 'BEST LAP  0:00.00', 's_nrace': 'BEST RACE 0:00.00',
          's_your': 'YOUR INITIALS', 's_hown': 'M , LETTER  RETURN NEXT   ', 's_saving': '     SAVING TO THE CARD   ', 's_saved': '     SAVED ON THE CARD    ', 's_notsaved': '  COULD NOT SAVE IT       '}
    def strings(d): return ''.join('%s: %s\n' % (k, 'db 8' if k == 's_lapm' else text(v)) for k, v in d.items())
    open('build/extra.inc', 'w').write(strings(TX) + 's_cups:\n' + ''.join(' %s\n' % text(n.rjust(6)) for n, _ in tracks.CUPS) + 'cups: db ' + ','.join(str(t) for _, c in tracks.CUPS for t in c) + '\n')
    open('build/fetext.inc', 'w').write(strings(TF) + 's_short:\n' + '\n'.join(' ' + text(v.ljust(7)) for v in SHORT) + '\n'
        + 'teams:\n' + '\n'.join(' ' + text(v.ljust(6)) for v in TEAMNAMES) + '\n')
    with open('build/data.inc', 'w') as f:
        f.write('PATSUM equ %d\n' % (b << 8 | a))
        for k, v in sy.items(): f.write('%s equ %d\n' % (k, v))
        f.write('font:\n%s\n' % dbs([x for c in GL for x in glyph(c)]))
        for k, v in T.items(): f.write('%s: %s\n' % (k, text(v)))
        f.write('laps_tab: dw ' + ','.join(str(t['n']) for t in tracks.T) + ',%d,%d\n' % (hangar.COUNT, FILMLEN))
        f.write('places:\n' + '\n'.join(' db ' + ','.join(str(GL.index(c)) for c in p + ' ') for p in ('1ST', '2ND', '3RD', '4TH', '5TH', '6TH')) + '\n')
    subprocess.check_call([sys.executable, VZ + 'zasm.py', 'src/glide.asm', '-o', 'build/glide.bin', '--sym', 'build/glide.sym'])
    low = next(int(l.split()[0], 16) + 90 & 255 for l in open('build/glide.sym') if l.split()[1:] == ['cells'])
    if low != CEND:                                                        # the sprites hold that address: once more with the right one
        assert '--again' not in sys.argv, 'cells moves about'
        open('build/cells.txt', 'w').write(str(low)); sys.exit(subprocess.call([sys.executable, 'build.py', '--again']))
    subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/glide.bin', 'release/VMAX.VZ', '0x8000', 'V-MAX'])
    # the parts loaded later, which use the main program's addresses (and the pages those of extra.asm)
    def part(name, syms, defs={}):
        seen = set()
        with open('build/%s.asm' % name, 'w') as f:
            for q in defs.items(): f.write('%s equ %d\n' % q)
            for sf in syms:
                for l in open('build/%s.sym' % sf):
                    p = l.split()
                    if len(p) == 2 and '.' not in p[1] and p[1] not in seen and (sf != 'fe' or p[1] == 'teams'): seen.add(p[1]); f.write('%s equ $%s\n' % (p[1], p[0]))
            f.write(' include "../src/%s.asm"\n' % name)
        subprocess.check_call([sys.executable, VZ + 'zasm.py', 'build/%s.asm' % name, '-o', 'build/%s.bin' % name, '--sym', 'build/%s.sym' % name])
        return open('build/%s.bin' % name, 'rb').read()
    with open('build/crew.inc', 'w') as f:
        f.write(strings({'s_jinx': 'JINX  ', 's_pilot': 'M , PILOT  RETURN OK  R BACK'}))
    with open('build/extra.inc', 'a') as f:                                 # the podium's craft: 12 rows of 6 bytes
        f.write('craft:\n')
        for p in range(6):
            for row in craft.paint(craft.draw(craft.HULLS[craft.TEAM[p]], 24, 12, 9, cy=6.9), craft.colours(p)):
                v = [C[c] if c != '.' else 2 for c in row]; f.write(' db ' + ','.join(str(v[i] << 6 | v[i + 1] << 4 | v[i + 2] << 2 | v[i + 3]) for i in range(0, 24, 4)) + '\n')
    extra = part('extra', ['glide']); assert len(extra) == 4096
    music.write('build/songs.inc')
    fe = part('fe', ['glide', 'extra']); print('title, standings, records: %d bytes' % len(fe)); fe = fe.ljust(4096, b'\0'); fsy = {p[1]: int(p[0], 16) for p in map(str.split, open('build/fe.sym')) if len(p) == 2}; at = fsy['thisname'] - 0xC800; assert len(fe) == 4096
    crew = part('crew', ['glide', 'extra', 'fe']); assert len(crew) == 2048
    assert len(logo()) <= 1520; print('the name: %d bytes' % len(logo()))
    for t, (d, _) in enumerate(blocks):
        film = open('build/film%d.bin' % t, 'rb').read(); assert len(film) == tracks.T[t]['n'] * 2048
        nm = bytes([16 - len(TRACKS[t])] + [GL.index(c) for c in TRACKS[t]] + [255]); assert len(nm) <= 16; fe = fe[:at] + nm + fe[at + len(nm):]
        open('release/VMAX%s.DAT' % LETTERS[t], 'wb').write(pat + bytes([ident & 255, ident >> 8]) + d[2:] + (bytes(x for r in leantab() for x in r) + logo()).ljust(2048, b'\0') + fe + extra + crew + b''.join(crew_block(p, t) for p in range(6)) + film)
    film = hangar.film(); assert len(film) == hangar.COUNT * 2048
    open('release/VMAXP.DAT', 'wb').write((pat + bytes([ident & 255, ident >> 8])).ljust(36 * 2048, b'\0') + film)
    make_films(part, pat, ident)
    n = os.path.getsize('release/VMAX0.DAT') // 2048 - 36                  # the game must know the file's length to find all its pieces on the card
    if n != FILMLEN:
        assert '--films' not in sys.argv, 'the films keep changing length'
        open('build/filmlen.txt', 'w').write(str(n)); sys.exit(subprocess.call([sys.executable, 'build.py', '--films']))
    # the file it saves in, as new: sector 0 and 1 records, 2-9 ghosts, the rest spare
    def sector(i, body):
        d = b'VMAXSV' + bytes([i, 2]) + body; d = d.ljust(510, b'\0'); a, b = 1, 0x5A
        for x in d: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
        return d + bytes([a, b])
    recs = bytes(2) + (b'\xff' * 4 + bytes([17] * 6)) * 8 + bytes([17] * 3)
    open('build/VMAXREC.DAT', 'wb').write(b''.join(sector(i, recs if i < 2 else b'\xff\xff') for i in range(16)))
    if not os.path.exists('release/VMAXREC.DAT'): open('release/VMAXREC.DAT', 'wb').write(open('build/VMAXREC.DAT', 'rb').read())
