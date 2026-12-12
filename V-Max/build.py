#!/usr/bin/env python3
"""py build.py   builds release/VMAX.VZ and release/VMAX1.DAT to VMAX5.DAT
The rendered films are cached in build/film0.bin to film4.bin: pass --film (or --film 0 2) after changing tools/render_game.py."""
import os, sys, subprocess, math, zlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, 'tools')
import render_game as rg, music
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

PLAYER = """
..........BBBB..........
.........BYYYYB.........
........BYYBBYYB........
........BYBBBBYB........
..B....BYYBBBBYYB....B..
.BYB..BRYYYBBYYYRB..BYB.
.BYB.BYRYYYYYYYYRYB.BYB.
.BYBBYYRYYRYYRYYRYYBBYB.
BYYYYYYRYYRYYRYYRYYYYYYB
BRRYYBBBRRRBBRRRBBBYYRRB
BBBBBB.BRRYRRYRRB.BBBBBB
........BBBB.BBBB.......
""".split()
# the rivals: a twin-hulled craft, H hull, O outline, E engine
RIVAL = """
...OOO............OOO...
..OHHHO....OO....OHHHO..
..OHHHO...OHHO...OHHHO..
.OHHHHHO.OHEEHO.OHHHHHO.
.OHHHHHOOHHEEHHOOHHHHHO.
.OHHEHHHHHHEEHHHHHHEHHO.
OHHHEHHHHHHHHHHHHHHEHHHO
OHHEEEHHHHHHHHHHHHEEEHHO
OHHEEEHHOOOHHOOOHHEEEHHO
OHEEEEEHO..OO..OHEEEEEHO
OHEEEEEHO......OHEEEEEHO
.OOOOOOO........OOOOOOO.
""".split()
LOGO = """
XX.....XX......XX......XX....XXX....XX.....XX
XX.....XX......XXX....XXX...XX.XX....XX...XX.
XX.....XX......XXXX..XXXX..XX...XX....XX.XX..
.XX...XX..XXXX.XX.XXXX.XX..XX...XX.....XXX...
.XX...XX.......XX..XX..XX.XXXXXXXXX...XX.XX..
..XX.XX........XX......XX.XX.....XX..XX...XX.
...XXX.........XX......XX.XX.....XX.XX.....XX
""".split()
C = {'G': 0, 'Y': 1, 'B': 2, 'R': 3}
SIZES = [24, 21, 18, 16, 14, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2]

def shrink(g, w, h):
    W, H = len(g[0]), len(g); out = []
    for y in range(h):
        r = ''
        for x in range(w):
            n = {}
            for j in range(8):
                for i in range(8):
                    c = g[int((y + (j + .5) / 8) * H / h)][int((x + (i + .5) / 8) * W / w)]; n[c] = n.get(c, 0) + 1
            if n.get('.', 0) > 34: r += '.'
            else: n.pop('.', 0); r += max(n, key=lambda c: n[c] * (1.25 if c in 'HE' else 1))
        out.append(r)
    return out
TRACKS = ['NEON CITY', 'RED CANYON', 'SUNSET COAST', 'POLAR RUN', 'MOON HARBOUR']
SHORT = ['NEON', 'CANYON', 'SUNSET', 'POLAR', 'HARBOUR']      # for the records page: 7 letters
TEAMNAMES = ['VEGA', 'ROOK', 'KITE', 'JUNO', 'MOSS', 'YOU']
SETS = [0, 1, 0, 1, 0]                                # colour sets. Codes there: G buff, Y cyan, B magenta, R orange
SHIP = [{}, {}, {}, {'Y': 'G'}, {}]                     # the player's colours changed
TEAMS = [({'H': 'R', 'O': 'B', 'E': 'Y'}, {'H': 'B', 'O': 'Y', 'E': 'R'}), ({'H': 'R', 'O': 'B', 'E': 'Y'}, {'H': 'B', 'O': 'R', 'E': 'Y'}),
         ({'H': 'R', 'O': 'B', 'E': 'Y'}, {'H': 'B', 'O': 'Y', 'E': 'R'}), ({'H': 'R', 'O': 'B', 'E': 'G'}, {'H': 'B', 'O': 'G', 'E': 'R'}),
         ({'H': 'R', 'O': 'B', 'E': 'Y'}, {'H': 'B', 'O': 'Y', 'E': 'R'})]
def encode(g, shifts):
    w = len(g[0]); cols = (w + (3 if shifts > 1 else 0) + 3) // 4; out = b''
    for sh in range(shifts):
        rows = ['.' * sh + r + '.' * (cols * 4 - sh - w) for r in g]
        for c in range(cols):
            for r in rows:
                m = v = 0
                for ch in r[c * 4:c * 4 + 4]: m = m << 2 | (3 if ch == '.' else 0); v = v << 2 | (0 if ch == '.' else C[ch])
                out += bytes([m, v])
    return out, cols, len(g), cols * len(g) * 2

def data_block(t):
    """-> track t's 10K for $C000 (its first two bytes still to be filled in), symbols"""
    ents = []; blobs = []
    def add(g, shifts=4):
        b, cols, rows, st = encode(g, shifts); ents.append((len(blobs), cols, rows, st, (len(g[0]) + 1) // 2)); blobs.append(b)
    for roll in (0, 1, -1):
        g = [['.'] * 24 for _ in range(12)]
        for x in range(24):
            d = round(roll * (11.5 - x) / 11.5 * 1.6)
            for y in range(12):
                if 0 <= y - d < 12: g[y][x] = SHIP[t].get(PLAYER[y - d][x], PLAYER[y - d][x])
        add([''.join(r) for r in g])
    for tr in TEAMS[t]:
        for w in SIZES:
            add([''.join(tr.get(c, c) for c in r) for r in shrink(RIVAL, w, max(1, round(w / 2)))])
    big = [''.join(c * 2 for c in r) for r in LOGO for _ in (0, 1)]         # the name, with a shadow
    W, H = len(big[0]) + 2, len(big) + 1; g = [['.'] * W for _ in range(H)]
    for col, dx, dy in (('B', 1, 1), ('B', 2, 1), ('YG'[SETS[t]], 0, 0)):
        for y in range(H - 1):
            for x in range(W - 2):
                if big[y][x] == 'X': g[y + dy][x + dx] = col
    add([''.join(r) for r in g], 1)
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
    body = b''.join(bytes([pos[b] & 255, pos[b] >> 8, c, r, st & 255, st >> 8, hw, 0]) for b, c, r, st, hw in ents) + proj + b''.join(blobs)
    fontd = base + 2 + len(body); body += bytes([8 + 16 * SETS[t]] + [x for c in GL for x in glyph(c, 0 if t == 3 else 1)])
    d = bytes(2) + body
    assert len(d) <= 10240, len(d)
    sy = {'LOGOAT': pos[-1], 'COLOURS': fontd, 'FONTD': fontd + 1, 'FONTLEN': 5 * len(GL), 'PSHIP': base + 2, 'RSHIP': base + 2 + 24, 'NSIZE': len(SIZES), 'LOGO': base + 2 + (3 + 2 * len(SIZES)) * 8,
          'PROJ': base + 2 + len(ents) * 8}
    print('sprites and tables: %d bytes' % len(d))
    return d.ljust(10240, b'\0'), sy

def dbs(v): return '\n'.join(' db ' + ','.join(map(str, v[i:i + 24])) for i in range(0, len(v), 24))

if __name__ == '__main__':
    os.makedirs('build', exist_ok=True); os.makedirs('release', exist_ok=True)
    again = [int(a) for a in sys.argv[sys.argv.index('--film') + 1:]] or list(range(len(TRACKS))) if '--film' in sys.argv else []
    for t in range(len(TRACKS)):
        if t in again or not os.path.exists('build/film%d.bin' % t):
            print('rendering track', t + 1); subprocess.check_call([sys.executable, 'tools/render_game.py', '--film', 'build/film%d.bin' % t], env={**os.environ, 'GW_TRACK': str(t)})
    blocks = [data_block(t) for t in range(len(TRACKS))]; pat = rg.pattern(); sy = blocks[0][1]; assert all(b[1] == sy for b in blocks)
    ident = zlib.crc32(b''.join(b[0] for b in blocks) + b''.join(open(f, 'rb').read() for f in ('src/glide.asm', 'src/draw.asm', 'src/stream.asm', 'src/sound.asm', 'src/fe.asm', 'src/extra.asm', 'tools/music.py'))) & 0xFFFF; sy['BUILD_ID'] = ident
    a = b = 0
    for x in pat: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
    T = {'s_title': 'V-MAX', 's_demo': 'DEMO', 's_wait': 'LOADING TRACKS', 's_start': 'PRESS RETURN',
         's_pick': 'TRACK 1/5   M , CHANGE   R BACK', 's_round': 'ROUND 1/5  RETURN RACE  R QUIT', 's_hud': ' P6/6 L1/3 000KPH 0:00.0', 's_res1': 'YOU CAME 1ST', 's_res2': 'TIME 0:00.0 ', 's_res3': 'BEST 0:00.0 ',
         's_efile': 'CANT OPEN VMAX1.DAT', 's_ecard': 'CARD READ FAILED', 's_efrag': 'CANT MAP VMAX1.DAT', 's_eold': 'VMAX1.DAT IS ANOTHER VERSION'}
    TX = {'s_rlap': 'BEST LAP 0:00.00 AAA', 's_rrace': 'BEST RACE 0:00.00 AAA', 's_ghost': 'GHOST 0:00.00', 's_noghost': 'NO GHOST YET ', 's_unsaved': 'GHOST IS NOT SAVED', 's_trial': ' TT   L1   000KPH 0:00.0',
          's_level': 'Q A LEVEL PRO   ', 's_levels': 'NOVICE', 's_levels1': 'PRO   ', 's_levels2': 'ELITE ', 's_first': 'GHOST!', 's_lapm': '', 's_lapt': ' 0:00.00 +0.00 '}
    TF = {'s_help': 'M , STEER Q GO A BRAKE R QUIT', 's_menu': '-  SINGLE RACE -', 's_m1': '- CHAMPIONSHIP -', 's_m2': '-  TIME TRIAL  -', 's_m3': '-   RECORDS    -', 's_after': 'AFTER ROUND 1 OF 5',
          's_final4': ' FINAL STANDINGS', 's_won': ' YOU ARE THE CHAMPION!', 's_lost': 'YOU FINISHED 1ST OVERALL', 's_recs': 'RECORDS', 's_cols': 'LAP          RACE', 's_time': '0:00.00 AAA', 's_none': ' NONE YET  ', 's_new': 'NEW RECORD', 's_nlap': 'BEST LAP  0:00.00', 's_nrace': 'BEST RACE 0:00.00',
          's_titles': 'CHAMPION ', 's_podium': 'CHAMPIONSHIP - ', 's_your': 'YOUR INITIALS', 's_hown': 'M , LETTER  RETURN NEXT   ', 's_saving': '     SAVING TO THE CARD   ', 's_saved': '     SAVED ON THE CARD    ', 's_notsaved': '  COULD NOT SAVE IT       '}
    def strings(d): return ''.join('%s: %s\n' % (k, 'db 8' if k == 's_lapm' else text(v)) for k, v in d.items())
    open('build/extra.inc', 'w').write(strings(TX))
    open('build/fetext.inc', 'w').write(strings(TF) + 's_short:\n' + '\n'.join(' ' + text(v.ljust(7)) for v in SHORT) + '\n'
        + 'teams:\n' + '\n'.join(' ' + text(v.ljust(6)) for v in TEAMNAMES) + '\n')
    M = {'s_go': (14, 'GO!'), 's_ready': (12, 'GET READY'), 's_num': (15, '3'), 's_lap2': (13, 'LAP 2'), 's_final': (11, 'FINAL LAP')}
    with open('build/data.inc', 'w') as f:
        f.write('PATSUM equ %d\n' % (b << 8 | a))
        for k, v in sy.items(): f.write('%s equ %d\n' % (k, v))
        f.write('font:\n%s\n' % dbs([x for c in GL for x in glyph(c)]))
        for k, v in T.items(): f.write('%s: %s\n' % (k, text(v)))
        for k, (c, v) in M.items(): f.write('%s: db %d\n %s\n' % (k, c, text(v)))
        f.write('names: dw ' + ','.join('name%d' % t for t in range(len(TRACKS))) + '\n')
        for t, v in enumerate(TRACKS): f.write('name%d: db %d\n %s\n' % (t, 16 - len(v), text(v)))
        f.write('places:\n' + '\n'.join(' db ' + ','.join(str(GL.index(c)) for c in p + ' ') for p in ('1ST', '2ND', '3RD', '4TH', '5TH', '6TH')) + '\n')
    subprocess.check_call([sys.executable, VZ + 'zasm.py', 'src/glide.asm', '-o', 'build/glide.bin', '--sym', 'build/glide.sym'])
    subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/glide.bin', 'release/VMAX.VZ', '0x8000', 'V-MAX'])
    # the parts loaded later, which use the main program's addresses (and the pages those of extra.asm)
    def part(name, syms):
        seen = set()
        with open('build/%s.asm' % name, 'w') as f:
            for sf in syms:
                for l in open('build/%s.sym' % sf):
                    p = l.split()
                    if len(p) == 2 and '.' not in p[1] and p[1] not in seen: seen.add(p[1]); f.write('%s equ $%s\n' % (p[1], p[0]))
            f.write(' include "../src/%s.asm"\n' % name)
        subprocess.check_call([sys.executable, VZ + 'zasm.py', 'build/%s.asm' % name, '-o', 'build/%s.bin' % name, '--sym', 'build/%s.sym' % name])
        return open('build/%s.bin' % name, 'rb').read()
    with open('build/craft.inc', 'w') as f:                                 # the podium's craft: 12 rows of 6 bytes, in the last track's colours
        f.write('craft:\n')
        for art, m in ((PLAYER, SHIP[4]), (RIVAL, TEAMS[4][0]), (RIVAL, {'H': 'G', 'O': 'Y', 'E': 'R'})):
            for row in art:
                v = [C[m.get(c, c)] if c != '.' else 2 for c in row]; f.write(' db ' + ','.join(str(v[i] << 6 | v[i + 1] << 4 | v[i + 2] << 2 | v[i + 3]) for i in range(0, 24, 4)) + '\n')
    extra = part('extra', ['glide']); assert len(extra) == 2048
    music.write('build/songs.inc')
    fe = part('fe', ['glide', 'extra']); print('title, standings, records: %d bytes' % len(fe)); fe = fe.ljust(4096, b'\0'); assert len(fe) == 4096
    assert sy['LOGOAT'] >= 0xC800 + 4096
    for t, (d, _) in enumerate(blocks):
        film = open('build/film%d.bin' % t, 'rb').read(); assert len(film) == rg.N * 2048
        open('release/VMAX%d.DAT' % (t + 1), 'wb').write(pat + bytes([ident & 255, ident >> 8]) + d[2:] + bytes(x for r in leantab() for x in r).ljust(2048, b'\0') + fe + extra + film)
    # the file it saves in, as new: sector 0 and 1 records, 2-6 ghosts, 7 spare
    def sector(i, body):
        d = b'VMAXSV' + bytes([i, 1]) + body; d = d.ljust(510, b'\0'); a, b = 1, 0x5A
        for x in d: a = (a + x) & 255; b = (b + a) & 255; b = (b << 1 | b >> 7) & 255
        return d + bytes([a, b])
    recs = bytes(2) + (b'\xff' * 4 + bytes([17] * 6)) * 4 + bytes([17] * 3)
    open('build/VMAXSAVE.DAT', 'wb').write(b''.join(sector(i, recs if i < 2 else b'\xff\xff') for i in range(8)))
    if not os.path.exists('release/VMAXSAVE.DAT'): open('release/VMAXSAVE.DAT', 'wb').write(open('build/VMAXSAVE.DAT', 'rb').read())
