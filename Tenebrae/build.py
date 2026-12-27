#!/usr/bin/env python3
"""py build.py    builds TENEBRAE.VZ and TENEBRAE.DAT into release/.  (The castle is painted again only if tools/paint.py or tools/castle.py changed.)

TENEBRAE.DAT, in units of 2K:   0 a sector of magic and boot.asm   2 the engine   6 a test pattern   7 the game   12 the drawings everybody needs: standing, then turned   22 the title's letters   36 her poses, standing, turned   46 what she fights with: three units
standing, three turned   52 the fight (ov_fight.asm)   54 the map, the Librarian, saving (ov_menu.asm)   56 the saved game: two copies, a sector each   58 the Librarian   60 the wings, 4 x 3 standing, 4 x 3 turned: who lives there, what lies about, what
moves, flames, words   84 their maps   108 casts: who lives there, what they think and look like, three units each, standing, turned (room for ten)   168 the fights with the other guardians, two units each (room for twelve)   192 the test room (ov_test.asm)   194 the tunes, a sector each, room for 36 (72)   212 the films   then what is solid: a sector for each 128 x 128 dots, standing, turned   then the land, standing, turned, then the other versions of the pieces in which something moves, three for each, wing by wing:
1K for each piece: 64 x 32 dots, then the same two dots further along"""
import os, sys, subprocess, zlib
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import mkzip, speaker as SPK, soundpage as SPG, sprites as S, clockfolk as K_, ballfolk as B_, stagefolk as T_, glassfolk as V_, bonefolk as D_, lakefolk as L_, cookfolk as C_, wallfolk as O_, courtfolk as H_, tunes as TU, paint as P, outside as OUT, reels as R, show as SH, pages as G, castle as Q
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; MAINU, MAINN, PATU, DATAU, NDATA, ARTU, NART, LOGOU, POSEU, BLADEU, OVU, MENUU, SAVEU, SHOPU, ZONEU, MAPU, CASTU, TUNEU, OVGU, FILMU, TESTU, HOUNDU, WHOLEU = 2, 4, 6, 7, 5, 12, 3, 22, 36, 46, 52, 54, 56, 58, 60, 84, 108, 194, 168, 216, 192, 212, 214; ART = 0xB800; CASTART, CASTCODE, CASTLEN = 4608, 0x5A00, 1536; ENTS = 23; W, H = Q.CW * Q.COLS * 4, Q.CH * Q.ROWS * 4; NINE = 9; FAR = 0x7000
C = dict(G=0, Y=1, B=2, R=3)
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?>"
F = dict(zip(GL, """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302 42124""".split()))
def glyph(ch): return [sum((1 if int(d) >> k & 1 else 2) << (2 * k + 2) for k in (2, 1, 0)) | 2 for d in F[ch]]
BAR = [[0b11111110] * 4 + [0b10101010], [0b10101010] * 3 + [0b01010110] + [0b10101010]]      # a piece of heat, and the place of one
def word(b): return 'db ' + ','.join(map(str, b))
def words(s): return 'db ' + ',254,'.join(','.join(str(GL.index(c)) for c in l) if l else '10' for l in s.split('|')) + ',255'
def pack(a): a = a.astype(np.uint8); return (a[..., 0::4] << 6 | a[..., 1::4] << 4 | a[..., 2::4] << 2 | a[..., 3::4]).tobytes()
def w2(*v): return tuple(b for q in v for b in (q & 255, q >> 8))
def zasm(src, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm.log', 'w'))
    b = open('build/%s.bin' % out, 'rb').read()
    if out == 'main': sy = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; k = sy['phase'] - 0x4000; assert b[k] | b[k + 1] << 8 == sy['phase'], 'the two passes differ'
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
CASTS = [('cast_dead', dict(A_CRAWL=S.CRAWL, A_FLIT=S.FLIT, A_ICICLE=S.ICICLE, A_GUARD=S.GUARD, A_LANCE=S.LANCE, A_SINGER=S.SINGER)), ('cast_clock', K_.GROUPS), ('cast_ball', B_.GROUPS), ('cast_stage', T_.GROUPS), ('cast_glass', V_.GROUPS), ('cast_bones', D_.GROUPS), ('cast_lake', L_.GROUPS), ('cast_cook', C_.GROUPS), ('cast_wall', O_.GROUPS), ('cast_court', H_.GROUPS)]; CASTOF = {Q.TOP: 1, Q.DANCE: 2, Q.THEATRE: 3, Q.GLASSES: 4, Q.TOMBS: 5, Q.LAKE: 6, Q.FIRES: 7, Q.OUTER: 8, Q.THR: 9}; GUARDS = {(Q.TOP, 0): 1, (Q.DANCE, 0): 2, (Q.THEATRE, 0): 3, (Q.GLASSES, 0): 4, (Q.TOMBS, 0): 5, (Q.LAKE, 0): 6, (Q.FIRES, 0): 7, (Q.OUTER, 0): 8, (Q.THR, 1): 9, (Q.KEEP, 0): 10, (Q.KEEP, 1): 11}; SONGS = {(getattr(Q, k), w): n for k, q in TU.SONGS.items() for w, n in enumerate(q)}      # which wing has which cast, guardian, tune (standing, turned)
GROUPS = dict(A_PUFF=S.PUFF, A_EMBER=S.EMBER, A_CELL=S.CELL, A_WAX=S.WAX, A_WEAPON=None, A_FIRE=S.FIRE, A_MOTH=S.MOTH, A_RELIC=None, A_CRACK=S.CRACK, A_CANDLE=S.CANDLE)
_n = [n for _, g in CASTS for n in g] + list(GROUPS); assert len(set(_n)) == len(_n), 'two drawings of one name: %s' % {n for n in _n if _n.count(n) > 1}      # (all the casts read one list of names: a second A_DROP once made the Ballroom crash)
def rim(a): return [r.replace('o', 's') if i < len(a) // 2 else r for i, r in enumerate(a)]      # red on blue is hard to see: a light rim above
# who lives where: kind, x (cells), the floor's row (an icicle: the ceiling's)
COLD = [(1, 50, 30), (1, 74, 30), (7, 96, 30), (8, 176, 34), (1, 192, 44), (1, 238, 90), (1, 100, 68), (7, 126, 68), (8, 176, 58), (1, 40, 90), (7, 84, 90), (1, 130, 90), (1, 40, 68),
        (2, 44, 14), (2, 84, 18), (2, 180, 20), (2, 222, 24), (2, 226, 46), (2, 50, 48), (3, 90, 6), (3, 110, 50), (3, 150, 50), (8, 110, 80)]
WARM = [(7, 30, 90), (1, 70, 90), (1, 90, 90), (8, 140, 80), (7, 200, 90), (1, 236, 90), (1, 100, 46), (7, 140, 46), (1, 180, 46), (1, 40, 22), (8, 90, 14), (7, 140, 22), (1, 50, 58),
        (2, 44, 76), (2, 92, 80), (8, 150, 70), (2, 180, 62), (2, 222, 60), (2, 226, 30), (2, 46, 48), (2, 120, 14), (3, 110, 28), (3, 160, 28)]
HPS = {k: min(250, int(__import__(k).HP * m)) for k, m in dict(organist=1.1, cook=1.15, lastwaltz=1.2, portrait=1.4, ossuary=1.2, escapement=1.4, gardener=1.4, index=1.4, gargoyle=1.4, prompter=1.4, drowned=1.4, lord=1.25).items()}      # how much a guardian can take (tests/fairfight.py)
LIVES = [{1: 8, 2: 4, 3: 1, 7: 12, 8: 12}, {1: 14, 2: 8, 3: 0, 7: 16, 8: 8}, {1: 16, 2: 8, 3: 6, 7: 14, 8: 12}, {1: 22, 2: 8, 3: 0, 7: 22, 8: 22}, {1: 18, 2: 10, 3: 18, 7: 7, 8: 1}, {1: 10, 2: 7, 3: 10, 7: 14, 8: 5}, {1: 18, 2: 14, 3: 14, 7: 22, 8: 18}, {1: 5, 2: 9, 3: 9, 7: 8, 8: 12}, {1: 1, 2: 14, 3: 14, 7: 20, 8: 18}, {1: 22, 2: 14, 3: 18, 7: 26, 8: 26}]      # two or three blows at the level she has when she first gets there (tests/fair.py)
def settle(k, warm):
    """settled, or as it was settled last time if nothing it depends on has changed"""
    import hashlib, inspect, json; w = Q.W[k]; key = hashlib.md5(repr((inspect.getsource(settled), CASTOF.get(k), k, warm, w.beds, w.bell, w.ways, w.chains, Q.CW, Q.CH)).encode() + w.cells(warm).tobytes()).hexdigest(); f = 'build/settled_%d_%d.json' % (k, warm)
    if os.path.exists(f):
        q = json.load(open(f))
        if q[0] == key: return [tuple(e) for e in q[1]]
    o = [tuple(int(v) for v in e) for e in settled(k, warm)]; json.dump([key, o], open(f, 'w')); return o
def settled(k, warm):
    """who lives in the other wings: by rule, and always the same.  Nobody where she comes in, wakes, or rings"""
    w = Q.W[k]; c = w.cells(warm); r = np.random.RandomState(100 * k + warm); o = []; R = Q.ROCK; quiet = [(x, y, 14) for x, y in w.beds[warm]] + ([(w.bell[0], w.bell[1 + warm], 14)] if w.bell else []); f = (lambda y: Q.CH - y) if warm else lambda y: y
    for x0, y0, x1, y1 in w.ways + w.chains: quiet += [((x0 + x1) // 2, f(y0), 10), ((x0 + x1) // 2, f(y1), 10)]
    free = lambda x, y, d: all(abs(x - a) > n or abs(y - b) > 14 for a, b, n in quiet) and all(abs(x - a) > d or abs(y - b) > 9 for _, a, b in o)
    def some(kind, n, spots, d):
        for i in r.permutation(len(spots)):
            if n and free(*spots[i], d): o.append((kind, *spots[i])); n -= 1
    floors = lambda h, up: [(x, y) for y in range(up + 1, Q.CH) for x in range(h, Q.CW - h) if (c[y, x - h:x + h] == R).all() and (c[y - up:y, x - h:x + h] == Q.AIR).all()]
    if CASTOF.get(k) == 1:
        stand = lambda h, up: [(x, y) for y in range(up + 1, Q.CH) for x in range(h, Q.CW - h) if (c[y, x - h:x + h] != Q.AIR).all() and (c[y, x - h:x + h] <= 2).all() and (c[y - up:y, x - h:x + h] == Q.AIR).all()]
        some(1, 3, floors(12, 6), 60); some(2, 4, [(x, y - 8) for x, y in stand(3, 13)], 30); some(1, 3, stand(4, 6), 22); some(7, 4, stand(4, 6), 26); some(8, 4, [(x, y - 1) for x, y in stand(4, 9)], 24); some(3, 4, [(x, y) for y in range(1, Q.CH - 14) for x in range(6, Q.CW - 6) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 14, x - 2:x + 3] == Q.AIR).all()], 18)
        return o
    if CASTOF.get(k) == 2:
        some(1, 4, floors(12, 6), 44); some(8, 3, floors(4, 8), 22); some(7, 4, floors(6, 7), 22); some(3, 5, [(x, y) for y in range(1, Q.CH - 14) for x in range(6, Q.CW - 6) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 11, x - 2:x + 3] == Q.AIR).all() and (c[y:min(Q.CH, y + 26), x] == R).any()], 20)
        some(2, 6, [(x, y) for y in range(6, Q.CH - 6) for x in range(8, Q.CW - 8) if (c[y - 4:y + 5, x - 7:x + 8] == Q.AIR).all()], 30); return o
    if CASTOF.get(k) == 3:
        some(3, 4, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 12, x - 2:x + 3] == Q.AIR).all() and any((c[q, x - 6:x + 7] == R).all() for q in range(y + 12, min(Q.CH, y + 26)))], 30)
        some(1, 3, floors(12, 6), 40); some(7, 4, floors(7, 7), 26); some(8, 4, floors(4, 8), 18)
        some(2, 5, [(x, y) for y in range(10, Q.CH - 6) for x in range(8, Q.CW - 8) if (c[y - 8:y + 5, x - 7:x + 8] == Q.AIR).all() and any((c[q, x - 5:x + 6] != Q.AIR).all() for q in range(y + 6, min(Q.CH, y + 11)))], 26); return o      # (over some floor or ledge, not too high)
    if CASTOF.get(k) == 4:
        stand = [(x, y) for y in range(10, Q.CH) for x in range(5, Q.CW - 5) if (c[y, x - 4:x + 4] != Q.AIR).all() and (c[y, x - 4:x + 4] <= 2).all() and (c[y - 8:y, x - 5:x + 5] == Q.AIR).all()]
        some(3, 4, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 8, x - 3:x + 4] == Q.AIR).all() and any(np.isin(c[q, x - 4:x + 5], (1, 2)).sum() > 4 for q in range(y + 8, y + 14))], 30)      # (what hangs too high is never seen)
        some(8, 4, floors(5, 12), 26); some(7, 4, floors(5, 8), 26); some(1, 6, stand, 26)
        some(2, 5, [(x, y) for y in range(8, Q.CH - 6) for x in range(8, Q.CW - 8) if (c[y - 6:y + 5, x - 7:x + 8] == Q.AIR).all() and any((c[q, x - 5:x + 6] != Q.AIR).all() for q in range(y + 5, min(Q.CH, y + 11)))], 30); return o
    if CASTOF.get(k) == 5:
        some(3, 5, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 3:x + 4] == R).all() and (c[y:y + 6, x - 3:x + 4] == Q.AIR).all() and any((c[q, x - 3:x + 4] != Q.AIR).all() for q in range(y + 7, min(Q.CH, y + 13)))], 28)
        some(2, 5, [(x, y) for y in range(8, Q.CH - 6) for x in range(9, Q.CW - 9) if (c[y - 6:y + 5, x - 8:x + 9] == Q.AIR).all() and any((c[q, x - 7:x + 8] != Q.AIR).all() for q in range(y + 5, min(Q.CH, y + 9)))], 13)
        some(7, 3, floors(8, 9), 44); some(1, 5, floors(8, 6), 26); some(8, 5, floors(4, 6), 16); return o
    if CASTOF.get(k) == 6:
        quiet += [(130, f(90), 14)]                                                                  # (the guardian's candle, and where it is turned)
        wet = np.isin(c, (Q.AIR, Q.WATER)); deep = c == (Q.AIR if warm else Q.WATER); beds = lambda h, up: [(x, y) for y in range(up + 1, Q.CH) for x in range(h, Q.CW - h) if (c[y, x - h:x + h] == R).all() and wet[y - up:y, x - h:x + h].all()]
        some(2, 6, [(x, y) for y in range(8, Q.CH - 6) for x in range(9, Q.CW - 9) if deep[y - 5:y + 3, x - 8:x + 9].all() and any((c[q, x - 5:x + 6] != c[y, x]).any() for q in range(y + 3, min(Q.CH, y + 11)))], 16)
        some(3, 5, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 6, x - 2:x + 3] == Q.AIR).all() and any((np.isin(c[q, x - 3:x + 4], (1, 2))).all() for q in range(y + 7, min(Q.CH, y + 13)))], 26)
        some(7, 3, beds(9, 9), 40); some(8, 2, [(x, y) for x, y in beds(5, 6) if c[y - 1, x] == Q.WATER], 20); some(8, 4 - sum(q[0] == 8 for q in o), beds(5, 6), 20); some(1, 5, beds(5, 5), 18); return o
    if CASTOF.get(k) == 7:
        quiet += [(168, f(58), 12)]
        some(3, 4, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 7, x - 2:x + 3] == Q.AIR).all() and any(np.isin(c[q, x - 5:x + 3], (1, 2)).all() or np.isin(c[q, x - 2:x + 6], (1, 2)).all() for q in range(y + 8, min(Q.CH, y + 15)))], 30)      # (with room to stand beside it)
        some(2, 5, [(x, y) for y in range(8, Q.CH - 6) for x in range(9, Q.CW - 9) if (c[y - 5:y + 5, x - 6:x + 7] == Q.AIR).all() and any(np.isin(c[q, x - 4:x + 5], (1, 2)).all() for q in range(y + 5, min(Q.CH, y + 11)))], 26)
        some(7, 3, floors(9, 6), 36); some(8, 4, floors(7, 5), 24); some(1, 6, floors(6, 5), 15); return o
    if CASTOF.get(k) == 8:
        quiet += [(180, f(27), 12)]; over = lambda x, y, n, a, b: any(np.isin(c[q, x - n:x + n + 1], (1, 2)).all() for q in range(y + a, min(Q.CH, y + b)))
        some(3, 4, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 7, x - 3:x + 4] == Q.AIR).all() and over(x, y, 4, 8, 16)], 30)
        some(1, 3, floors(11, 5), 40); some(8, 2, floors(5, 6), 30); some(7, 2, floors(9, 9), 20); some(7, 4 - sum(q[0] == 7 for q in o), floors(4, 9), 16); some(8, 1, floors(5, 6), 24)
        some(2, 5, [(x, y) for y in range(8, Q.CH - 6) for x in range(9, Q.CW - 9) if (c[y - 5:y + 5, x - 8:x + 9] == Q.AIR).all() and over(x, y, 4, 7, 12)], 28); return o
    if CASTOF.get(k) == 9:
        quiet += [(206, f(8) if warm else 200, 16)]; over = lambda x, y, n, a, b: any(np.isin(c[q, x - n:x + n + 1], (1, 2)).all() for q in range(y + a, min(Q.CH, y + b)))
        some(3, 4, [(x, y) for y in range(1, Q.CH - 14) for x in range(8, Q.CW - 8) if (c[y - 1, x - 2:x + 3] == R).all() and (c[y:y + 7, x - 3:x + 4] == Q.AIR).all() and over(x, y, 4, 8, 26)], 34)
        some(8, 3, floors(12, 7), 44); some(7, 3, floors(9, 12), 34); some(1, 5, floors(9, 6), 24)
        some(2, 4, [(x, y) for y in range(8, Q.CH - 6) for x in range(9, Q.CW - 9) if (c[y - 5:y + 5, x - 8:x + 9] == Q.AIR).all() and over(x, y, 4, 7, 12)], 30); return o
    some(7, 4, floors(9, 6), 40); some(1, 6, floors(7, 5), 26); some(8, 3, [(x, y - 11) for x, y in floors(5, 18)], 40)
    some(3, 3, [(x, y) for y in range(1, Q.CH - 12) for x in range(4, Q.CW - 4) if c[y - 1, x] == R and (c[y:y + 12, x - 2:x + 3] == Q.AIR).all()], 30)
    some(2, 6, [(x, y) for y in range(6, Q.CH - 6) for x in range(8, Q.CW - 8) if (c[y - 4:y + 5, x - 7:x + 8] == Q.AIR).all()], 26); return o
def people(k, warm):
    if k not in Q.W: return bytes(11 * ENTS)
    cast = CASTOF.get(k, 0)
    c = Q.W[k].cells(warm); o = b''; q = (WARM if warm else COLD) if k == Q.KEEP else settle(k, warm); assert len(q) <= ENTS; cx, cy = Q.slot(k, warm); cx *= 1024; cy *= 384
    for i, (k, x, y) in enumerate(q):
        if k in (1, 7) or cast in (2, 3, 4, 5, 6, 7, 8, 9) and k == 8: assert c[y, x] in (1, 2) and c[y - 1, x] in (Q.AIR, Q.WATER), (k, x, y); y *= 4
        elif k in (2, 8): assert c[y, x] != 1, (k, x, y); y *= 4
        else: assert c[y - 1, x] == 1 and c[y, x] == 0, (k, x, y); y = y * 4 + (10, 14, 16, 12, 6, 12, 8, 13, 10, 16)[cast]
        o += bytes((k, *w2(cx + x * 4, cy + y), i * 7 & 63, LIVES[cast][k] * (4 + warm) // 4, i & 1, 0, 0, 0))
    return o + bytes(11 * ENTS - len(o))
def drawings(warm, groups=GROUPS, base=ART + CASTART):
    """the drawings for one castle, to lie at base.  -> bytes, labels"""
    key = S.KEYS[warm]; lab = {}; out = bytearray(); ART = base
    for k, g in groups.items():
        g = g or [{'A_WEAPON': (S.PIKE, S.CHAIN), 'A_RELIC': (S.RING, S.MOTHB)}[k][warm]]
        lab[k] = ART + len(out); at = len(out); out += bytes(2 * len(g)); seen = {}
        for i, a in enumerate(g):
            b = sprite(a, key)
            if b not in seen: seen[b] = ART + len(out); out += b
            out[at + 2 * i:at + 2 * i + 2] = bytes(w2(seen[b]))
    if groups is not GROUPS: return bytes(out), lab
    lab['A_FSHAPE'] = ART + len(out); K = dict(h=3, s=0 if warm else 1)
    for f in P.FLAME:
        for l in (f[::-1] if warm else f): c = [K.get(q, 2) for q in l]; out += bytes((0xA0 | c[0] << 2 | c[1], c[2] << 6 | c[3] << 4 | 0x0A, c[0] << 6 | c[1] << 4 | c[2] << 2 | c[3]))
    lab['ZONE'] = ART + len(out); return bytes(out), lab
NFL, NIT, NBED = 40, 8, 3; ZAT = {}; a = 0                                                  # what comes with each wing (game.asm, zone_here), after everybody's places
for n, l in dict(z_x0=1, z_y0=1, z_id=1, z_bellx=2, z_belly=2, z_crx=2, z_cry=2, z_crid=1, z_live=2, z_cast=1, z_song=1, z_living=192, z_flames=3 * NFL, z_items=5 * NIT, z_beds=4 * NBED, z_hints=0).items(): ZAT[n] = a; a += l
def zone(k, warm, at, living, live, fl):
    """wing k: its unit on the card; at = where ZONE is.  (The Keep's cracked wall stands so near the Theatre that it counts there as well)"""
    w = Q.W.get(k); cx, cy = Q.slot(k, warm); X = lambda x: cx * 1024 + x * 4; Y = lambda y: cy * 384 + y * 4; o = bytes((cx * 16, cy * 12, k)); far = bytes(w2(FAR, FAR)); own = Q.KEEP if k == Q.THEATRE else k; ox = 1024 * (own - k); cr = [b for b in Q.W[own].bars if b[0] == Q.CRACK] if w else []; assert len(cr) < 2 and len(fl) <= NFL
    o += bytes(w2(X(w.bell[0]), Y(w.bell[1 + warm]))) if w and w.bell else far; o += bytes(w2(ox + X((cr[0][1] + cr[0][3]) // 2), Y(Q.CH - cr[0][2] if warm else cr[0][4]))) if cr else far; assert not cr or (cr[0][3] - cr[0][1], cr[0][4] - cr[0][2]) == (2, 8)
    o += bytes((own,)) + bytes(w2(live - 4)) + bytes((CASTOF.get(k, 0), TU.NAMES.index(SONGS[k, warm]) + 1 if (k, warm) in SONGS else 0)) + bytes(living) + b''.join(bytes((x, *w2(cy * 384 + y))) for x, y in fl) + bytes((255, *w2(FAR))) * (NFL - len(fl)); it = w.items[warm] if w else []; bd = w.beds[warm] if w else []; assert len(it) <= NIT and len(bd) <= NBED
    o += b''.join(bytes((*w2(X(x), Y(y)), 8 + GUARDS[k, warm] if kd in (Q.CANDLE, Q.LAST) and (k, warm) in GUARDS else kd)) for kd, x, y in it) + (far + b'\0') * (NIT - len(it)) + b''.join(bytes(w2(X(x), Y(y))) for x, y in bd) + bytes(far) * (NBED - len(bd)); assert len(o) == ZAT['z_hints']
    hs = [h for h in (w.hints if w else []) if not h[1] & (2 >> warm)]; p = at + len(o) + 7 * len(hs) + 1; tab = tx = b''
    for (x0, y0, x1, y1), when, t in hs: assert len(t) <= 30; tab += bytes((x0, y0, x1, y1, when, *w2(p + len(tx)))); tx += bytes((32 + (32 - len(t)) // 2, *(GL.index(c) for c in t), 255))
    return o + tab + b'\xff' + tx
TEXTS = dict(m_keys='RUN M ,   JUMP SPACE  STRIKE S|CLIMB Q A   DUCK A   WEAPON W|MAP E   STICK: BUTTON 2 JUMPS', m_hound='A HOUND, ASLEEP. SHE KNOWS YOU|DUCK AND JUMP, ON THE GROUND:|FOUR LEGS. Q, AND YOU HAVE TWO', m_ring='A RING THAT SMELLS OF TALLOW.|ALL WAX COUNTS DOUBLE.', m_moth='A MOTH, ASLEEP. IT KNOWS YOU.|JUMP ONCE MORE IN MID-AIR AND|FLY. JUMP OR STRIKE: YOURSELF', m_hoard='CANDLE ENDS, A WHOLE HOARD.|THE LIBRARIAN WILL LIKE THEM.', m_start='WHO RANG? YOU HAVE LAIN HERE|A HUNDRED YEARS, AND THE BELL|IS YOURS TO RING.', m_cell='A LAMP, STILL LIT.|YOUR LIFE GROWS.', m_smoke='COLD SMOKE. IT KNOWS THE WAY.|BARS ARE NOTHING TO YOU NOW.', m_out='ANOTHER CANDLE IS OUT.|THE CASTLE IS DARKER FOR IT.', m_nine='NINE ARE OUT. THE VEIL IS THIN|NOW. TURN THE CASTLE, AND GO|DOWN, BELOW THE KEEP.', m_end='THE LORD IS OUT. BUT CANDLES|STILL BURN IN HIS CASTLE. FIND|THEM. A CHART WOULD HELP.', m_last='FOURTEEN ARE OUT. ONE BURNS|YET: YOURS. IT STANDS WHERE|YOU WOKE, THE RIGHT WAY UP.',
             m_pike='A PIKE. IT REACHES FAR,|BUT STRAIGHT.|W, OR UP AND STRIKE: CHANGE', m_chain='A CENSER ON ITS CHAIN. SLOW.|NO SHIELD STOPS IT.|W, OR UP AND STRIKE: CHANGE',
             m_candle='THE FIRST CANDLE IS OUT.|FOURTEEN STILL BURN.|JUMP AGAIN IN MID-AIR.')
FIGHTS = [dict(film='organist', song='toccata', name='  THE ORGANIST', text='THE ORGANIST. HE HAS PLAYED|FOR A HUNDRED YEARS.|CUT HIS FACE WHEN IT COMES LOW'), dict(film='escapement', song='fight', name='THE ESCAPEMENT', text='THE ESCAPEMENT. IT HAS KEPT|THE HOUR OF YOUR WAKING.|STRIKE ITS FACE, AND STOP IT.'), dict(film='lastwaltz', song='lastwaltz', name='THE LAST WALTZ', text='THE LAST WALTZ. SHE HAS A FACE|AND HE HAS A RAPIER.|STRIKE WHEN SHE LOOKS AT YOU.'), dict(film='prompter', song='prompter', name=' THE PROMPTER', text='THE PROMPTER. HE KNOWS YOUR|LINES, AND HOW IT ENDS.|MAKE HIM FORGET HIS OWN.'), dict(film='gardener', song='gardener', name="GARDENERS WIFE", text="THE GARDENER'S WIFE. SHE LIKES|TO SEE WHAT COMES UP.|YOU HAVE COME UP."), dict(film='ossuary', song='ossuary', name='  THE OSSUARY', text='THE OSSUARY. SO MANY DEAD,|AND ONE HEART AMONG THEM.|STRIKE WHEN THE RIBS OPEN.'), dict(film='drowned', song='drowned', name='  THE DROWNED', text='THE DROWNED. HE WENT DOWN WITH|HIS BELL, AND HE HAS GROWN.|HOLD YOUR BREATH.'), dict(film='cook', song='cook', name='    THE COOK', text='THE COOK. HE HAS TASTED|EVERYTHING BUT YOU.|HE IS LOOKING FOR THE SALT.'), dict(film='gargoyle', song='gargoyle', name=' THE GARGOYLE', text='THE GARGOYLE. HE HAS HELD HIS|TONGUE FOR SIX HUNDRED YEARS,|AND HIS MOUTH IS FULL OF RAIN.'), dict(film='lord', song='lord', name='  THE LORD', text='THE LORD OF THIS HOUSE. HE IS|LONG DEAD. NOBODY HAS DARED|TO TELL HIM. HE LOOKS AT YOU.'), dict(film='portrait', song='portrait', name=' THE PORTRAIT', text='THE PORTRAIT. A HUNDRED YEARS|IT HAS LOOKED LIKE YOU. NOW IT|WANTS TO BE YOU.'), dict(film='index', song='index', name='  THE INDEX', text='THE INDEX. EVERYBODY IS IN IT.|YOUR CARD IS A HUNDRED YEARS|OVERDUE.')]
MENU = dict(t_stand='STANDING     %', t_turn='TURNED       %', t_lib='THE LIBRARIAN', t_sold='SOLD', s_hello='WHO? AH. THE BELL-RINGER.|I TAKE WAX.', s_thanks='WAX! I SHALL READ ALL NIGHT.|IT IS ALWAYS NIGHT.', s_poor='THAT IS NOT ENOUGH WAX.|THE DEAD ARE FULL OF IT.', s_none='YOU HAVE THAT. READ IT AGAIN.',
            g_pike='A PIKE STANDS HIGH UP AT THE|END OF THE LONG GALLERY.', g_organ='SOMEONE PLAYS UP IN THE LOFT.|THE RED DOOR, BY THE BELL.', g_moth='TURN THE CASTLE. A MOTH SLEEPS|ON A HIGH SHELF IN THE CRYPT.', g_ring='A CRACK IN THE EAST OF THE|OUTER WALL. TOO LOW FOR YOU.', g_chain='A CENSER SWINGS IN THE GALLERY|WHEN THE CASTLE IS TURNED.', g_smoke='SMOKE SULKS IN A FLUE OF THE|KITCHENS, TURNED. BARS HATE IT.', g_hound='BY THE RING, IN THE KEEP, LIES|A HOUND BEHIND BARS. AND WHERE|SHE HAS BEEN, SHE DIGS.', g_more='NINE CANDLES MUST BE OUT. THEN|TURN IT, AND GO BELOW THE KEEP.', g_end='HE WAITS BELOW THE KEEP, IN THE|TURNED CASTLE. PUT HIM OUT.', g_rest='CANDLES STILL BURN, HERE OR|THERE. A CHART SHOWS WHERE.', g_last='THE LAST BURNS WHERE YOU WOKE.|FIND ALL THERE IS: I KNOW MORE', g_all='YOU FOUND EVERYTHING. CARRY IT|OUT, THEN. I SHALL FLY AHEAD.')
GOODS = [('WHETSTONE', 'YOUR BLADES CUT DEEPER.|THREE TIMES, THEN NO MORE.'), ('LONG COAT', 'YOU HAVE LONGER TO GET AWAY,|AND NO BLOW COUNTS TWICE.'), ('CHART', 'WHAT YOU HAVE NOT FOUND YET|BLINKS ON YOUR MAP.'), ('POWDER', 'FOR WINGS: THEY CARRY TWICE|AS LONG. YOU HAVE NO WINGS?'), ('GOSSIP', 'WHAT I KNOW COSTS NOTHING.|LISTEN.')]
def overview(w):
    """the whole castle on one page, and where everything lies: which byte of items_got, its bit, dot, row"""
    o = pack(G.whole(w)); t = b''.join(bytes((k + 12 * w, 1 << i, Q.slot(k, w)[0] * 32 + x // 8, G.TOPROW + (Q.slot(k, w)[1] * 96 + y - 3) // 8)) for k, g in Q.W.items() for i, (_, x, y) in enumerate(g.items[w])); assert len(o) == 1792 and len(t) < 251; return (o + t + b'\xff').ljust(2044, b'\0') + OUT.pattern(w)
def saves():
    """the two copies of the saved game: those in release/, if this version can still read them"""
    v = int(next(l.split()[2] for l in open('src/save.asm') if l.startswith('SAVEV'))); o = b''; f = 'release/TENEBRAE.DAT'; old = open(f, 'rb').read()[SAVEU * UNIT:SAVEU * UNIT + 1024] if os.path.exists(f) else b''
    for i in (0, 512): s = old[i:i + 512]; o += s if s[:8] == b'TENEBSAV' and s[9] == v else b'TENEBSAV' + bytes(504)
    return o
TOURS = [(1104, 450, 1404, 452, 0), (2148, 444, 2448, 540, 0), (560, 30, 700, 80, 0), (1784, 1010, 1484, 990, 1), (3372, 534, 3552, 634, 1), (2608, 60, 2748, 120, 0), (60, 918, 400, 988, 0), (1584, 664, 1684, 684, 1), (500, 474, 260, 454, 0), (2110, 1040, 2410, 1058, 0)]
ROLL = [27, 25, 22, 18, 13, 8, 3, -3, -8, -13, -18, -22, -25, -27, -28]
def chart(k, w):
    g = Q.W[k]; it = [(x * 4, y * 4, kd) for kd, x, y in g.items[w]]; o = pack(G.chart(k, w)); assert len(o) == 1792
    return o + b''.join(bytes((*w2(x, y), kd)) for x, y, kd in it) + bytes((*w2(FAR, FAR), 0)) * (NIT - len(it)) + bytes((k, *(GL.index(c) for c in Q.NAMES[k]), 255))
LORD = 9; THINGS = {Q.LAMP: 'LAMP', Q.PIKE: 'PIKE', Q.CENSER: 'CENSER', Q.RING: 'RING', Q.MOTH: 'MOTH', Q.HOARD: 'WAX', Q.SMOKE: 'SMOKE', Q.HOUND: 'HOUND', Q.CANDLE: 'CANDLE', Q.LAST: 'LAST CANDLE'}
ORGANISTS = (Q.KEEP, 0, 150, 44)                                                             # his fight begins at the organ, not at a candle
def beside(k, warm, x, y):
    """where she can stand next to a thing at x, y without having it yet"""
    c = Q.W[k].cells(warm)
    for d in (-5, 5, -6, 6, -4, 4, -3, 3):
        q = c[y, x + d - 1:x + d + 1]
        if ((q == Q.ROCK) | (q == Q.LEDGE)).all() and np.isin(c[y - 4:y, x + d - 1:x + d + 1], (Q.AIR, Q.WATER, Q.VINE)).all(): return x + d
    return x
def testroom():
    """what can be chosen in the test room: every coffin, bell and thing of every wing, every guardian"""
    ws = list(Q.W); names = ['COFFIN', 'BELL', *THINGS.values()]; o = ['T%d_%d: db %d\n%s' % (i, w, len(p), ''.join(' db %d,%s\n' % (n, word(w2(Q.slot(k, w)[0] * 1024 + x * 4, Q.slot(k, w)[1] * 384 + y * 4))[3:]) for n, x, y in p)) for i, k in enumerate(ws) for w in (0, 1) for g in [Q.W[k]] for p in [[(0, x, y) for x, y in g.beds[w]] + ([(1, g.bell[0] - 8, g.bell[1 + w])] if g.bell else []) + [(2 + list(THINGS).index(t), beside(k, w, x, y), y) for t, x, y in g.items[w]]]]
    at = {0: ORGANISTS}; at.update({n: (k, w, beside(k, w, *q[1:]), q[2]) for (k, w), n in GUARDS.items() for q in Q.W[k].items[w] if q[0] in (Q.CANDLE, Q.LAST)}); T = lambda n, l: '%s:\n%s' % (n, ''.join(' %s\n' % words(t) for t in l))
    return ''.join(o) + 'WHERE: dw %s\n' % ','.join('T%d_%d' % (i, w) for i in range(len(ws)) for w in (0, 1)) + 'ARENAS:\n' + ''.join(' db %d,%s\n' % (w, word(w2(Q.slot(k, w)[0] * 1024 + x * 4, Q.slot(k, w)[1] * 384 + y * 4))[3:]) for k, w, x, y in (at[i] for i in range(len(FIGHTS)))) + 'NFILMS equ 5\nNBOSS equ %d\nHOWMANY: db 3,%d,2,0,9,3,2,2\nt_head: %s\n' % (len(FIGHTS), len(ws), words('THE TEST ROOM')) + ''.join(T(*q) for q in dict(
        RESULTS=['YOU WON', 'YOU LOST'], LABELS=['GO TO', 'WHERE', 'CASTLE', 'PLACE', 'LEVEL', 'WEAPON', 'POWERS', 'BLOWS'], MODES=['A WING', 'A GUARDIAN', 'A FILM'], FILMS=['THE OPENING', 'HOW IT BEGAN', 'PUT IT OUT', 'LET IT BURN', 'CARRY IT AWAY'], WINGS=[Q.NAMES[k] for k in ws], ARKS=['STANDING', 'TURNED'], PLACES=names, BOSSES=[f['text'].split('.')[0] for f in FIGHTS], WEAPONS=[a[0].strip() for a in S.ARMS], POWERS=['NONE', 'ALL'], BLOWS=['HURT', 'DO NOTHING']).items())
def main():
    for d in ('build', 'release'): os.makedirs(d, exist_ok=True)
    if not os.path.exists('build/land.npz') or os.path.getmtime('build/land.npz') < max(os.path.getmtime('tools/paint.py'), os.path.getmtime('tools/castle.py')): subprocess.check_call([sys.executable, 'tools/paint.py'])
    z = np.load('build/land.npz'); img = np.empty((2, 4, H, W), np.uint8); cell = np.empty((2, H // 4, W // 4), np.uint8); fl = {}
    for k in range(12):
        for w in (0, 1): cx, cy = Q.slot(k, w); img[w, :, cy * 384:cy * 384 + 384, cx * 1024:cx * 1024 + 1024] = z['img%d_%d' % (k, w)]; cell[w, cy * 96:cy * 96 + 96, cx * 256:cx * 256 + 256] = z['cell%d_%d' % (k, w)]; fl[k, w] = [tuple(map(int, q)) for q in z['fl%d_%d' % (k, w)]]
    films = []; film = b''
    for f in FIGHTS:
        n = f['film']; p = 'build/%s.npz' % n
        if not os.path.exists(p) or os.path.getmtime(p) < max(os.path.getmtime('tools/%s.py' % q) for q in (n, 'organist', 'ballfolk')): subprocess.check_call([sys.executable, 'tools/%s.py' % n])
        o = np.load(p); clips = []; films.append(clips)
        for c in o['names']: clips.append((FILMU + len(film) // UNIT, len(o[c]))); film += o[c].tobytes()
    def pieces(v):
        wide = np.pad(v, ((0, 0), (0, 2)), mode='edge'); return [b''.join(pack(wide[y:y + 32, x + q:x + q + 64]) for q in (0, 2)) for y in range(0, H, 32) for x in range(0, W, 64)]
    def blocks(c): c = np.pad(c, ((0, -len(c) % 32), (0, 0)), constant_values=1); return [(c[y:y + 32, x:x + 32:2] << 4 | c[y:y + 32, x + 1:x + 32:2]).astype(np.uint8).tobytes() for y in range(0, len(c), 32) for x in range(0, W // 4, 32)]
    V = [[pieces(img[w][k]) for k in range(4)] for w in (0, 1)]; npiece = len(V[0][0]); land = V[0][0] + V[1][0]; living, liveat = {}, {}; many = 0
    for w in (0, 1):
        for k in range(12):
            t = []; n = 0; liveat[k, w] = len(land); cx, cy = Q.slot(k, w)
            for i in ((cy * 12 + y) * (W // 64) + cx * 16 + x for y in range(12) for x in range(16)):
                q = [V[w][p][i] for p in range(4)]; m = any(p != q[0] for p in q[1:])
                if m: n += 1; land += q[1:]
                t.append(n if m else 0)
            assert n < 256; living[k, w] = t; many += n
    assert len(land) < 65536; print('pieces that move: %d of %d' % (many, 2 * npiece))
    solid = [blocks(c) for c in cell]; nsolid = len(solid[0]); land, solid = b''.join(land), b''.join(solid[0] + solid[1])
    for w in (0, 1):
        for k, g in Q.W.items():
            c = g.cells(w)
            for x, y in [q[1:] for q in g.items[w]] + g.beds[w]: assert c[y, x] in (1, 2) and c[y - 1, x] in (0, 4), ('nothing to lie on', k, w, x, y)
    SOLIDU = FILMU + -(-len(film) // UNIT); LANDU = SOLIDU + -(-len(solid) // UNIT); FADEU = LANDU + -(-len(land) // UNIT); SCENEU = FADEU + 2 * OUT.NFADE; SHOWU = SCENEU + 2; SOUNDU = SHOWU + 5; REELU = SOUNDU + 5
    if not os.path.exists('build/reels.npz') or os.path.getmtime('build/reels.npz') < max(os.path.getmtime('tools/%s.py' % q) for q in ('reels', 'outside', 'organist', 'portrait', 'lord', 'pages', 'sprites')): subprocess.check_call([sys.executable, 'tools/reels.py'])
    cand = np.load('build/reels.npz')['choice']; reel, strips = SH.everything(); CHOICEU = REELU; strips = [(REELU + len(cand) + a, n, REELU + len(cand) + ra if rn else 0, rn, kind, css) for a, n, ra, rn, kind, css in strips]; reel = cand.tobytes() + reel
    total = REELU + len(reel) // UNIT; total += total & 1
    b = bytearray(b'TENEBRA1'); x = 0xACE1
    while len(b) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    pat = bytes(b); s1 = s2 = 0
    for v in pat: s1 = (s1 + v) & 255; s2 = (s2 + s1) & 255; s2 = (s2 << 1 | s2 >> 7) & 255
    src = ['build.py'] + sorted('tools/' + f for f in os.listdir('tools') if f.endswith('.py')) + sorted('src/' + f for f in os.listdir('src')); ident = zlib.crc32(b''.join(open(f, 'rb').read() for f in src)) & 0xFFFF
    arts, labs = zip(*(drawings(w) for w in (0, 1))); folk = [[drawings(w, g, ART) for w in (0, 1)] for _, g in CASTS]; assert labs[0] == labs[1] and all(a[1] == b[1] for a, b in folk), 'the drawings of the two arks must be the same size'; [labs[0].update(q[0][1]) for q in folk]; print('casts:', [len(q[0][0]) for q in folk], 'of', CASTART); assert max(len(q[0][0]) for q in folk) <= CASTART; at = labs[0]['ZONE']; labs[0].update({n: at + v for n, v in ZAT.items()}); ZLEN = ART + 5 * UNIT - at; zones = {Q.slot(k, w)[1] * 4 + k % 4 + 12 * w: (people(k, w), zone(k, w, at, living[k, w], liveat[k, w], fl[k, w])) for k in range(12) for w in (0, 1)}
    big = max(len(q[1]) for q in zones.values()); print('drawings %d, a wing %d: of %d' % (len(arts[0]), big, 5 * UNIT - CASTART)); assert big <= ZLEN; ZLEN = min(ZLEN, UNIT - 11 * ENTS); logo = sprite(S.logo(), S.KEYS[0], (0,), 26); assert S.KEYS[0]['s'] == 1; assert len(logo) <= 1792
    poses = [sprite(a, S.KEYS[w]) for w in (0, 1) for a in S.POSES]; assert {q[:2] for q in poses} == {bytes((6, 17))}; PN = len(poses[0]) - 5 >> 1; print('poses: 24 of 2 x %d bytes, %d of 10240' % (PN, 48 * PN)); assert PN * 48 <= 5 * UNIT; poses = [b''.join(q[5:] for q in poses[24 * w:24 * w + 24]) for w in (0, 1)]
    dogs = []
    for w in (0, 1):
        q = [sprite(a, S.KEYS[w], (0,), 6) for a in S.HOUNDS]; assert {v[:2] for v in q} == {bytes((6, 11))}; HP = len(q[0]) - 5; nap = sprite(S.ASLEEP, S.KEYS[w]); dogs.append(b''.join(v[5:] for v in q) + nap); assert len(q) == 14 and len(dogs[w]) <= UNIT
    K = dict(SOUNDU=SOUNDU, FADEU=FADEU, NFADE=OUT.NFADE, SCENEU=SCENEU, SHOWU=SHOWU, HOUNDU=HOUNDU, WHOLEU=WHOLEU, HOUNDK=Q.HOUND, HPOSEN=HP, HSLEEPN=len(nap), LORD=LORD, PATSUM=s2 << 8 | s1, IDENT=ident, PATU=PATU, DATAU=DATAU, NDATA=NDATA, ARTU=ARTU, NART=NART, ART=ART, SOLIDS=SOLIDU * 4, LANDS=LANDU * 4, WROWS=H, WDOTS=W, BLADEU=BLADEU, OVU=OVU, OVGU=OVGU, CASTU=CASTU, NCAST=len(CASTS), CASTART=CASTART, CASTCODE=CASTCODE, CASTLEN=CASTLEN, TUNES=TUNEU * 4, **TU.const(), MENUU=MENUU, SAVES=SAVEU * 4, MAPU=MAPU, SHOPU=SHOPU, LIBX=1024 + P.LIBRARIAN[0], LIBY=384 + P.LIBRARIAN[1], G_MARK=GL.index('>'), G_SP=GL.index(' '), G_SLASH=GL.index('/'), TESTU=TESTU, FLAMES0=NFL, ORGANX=1024 + P.ORGAN[0], ORGANY=384 + P.ORGAN[1], ENTS=ENTS, NITEMS=NIT, POSEU=POSEU, POSEN=PN, LIFE=6, LOGOU=LOGOU, LOGON=len(logo), ZONEU=ZONEU, ZLEN=ZLEN, NINE=NINE, NPIECE=npiece, NSOLID=nsolid, LIVESLACK=15, LIGHTS=3,
             STARTX=1024 + 22 * 4, STARTY=384 + 30 * 4, G_HOT=len(GL), G_COLD=len(GL) + 1, **labs[0])
    with open('build/const.inc', 'w') as f: f.writelines('%s equ %d\n' % kv for kv in K.items())
    open('build/ldis.inc', 'w').write(''.join('            db %s\n' % ','.join(['$ED,$A0'] * min(16, PN - i)) for i in range(0, PN, 16)))
    with open('build/font.inc', 'w') as f:
        for n, g2 in (('font', lambda v: v), ('font2', lambda v: v & (0xAA | v >> 1))): f.write(n + ': db %s\n' % ','.join(str(g2(v) if i < len(GL) else v if n == 'font' or i == len(GL) else g2(v)) for i, g in enumerate([glyph(c) for c in GL] + BAR) for v in g))
    pan = lambda s: 'db ' + ','.join(str(GL.index(c)) for c in s.ljust(32)[:32])
    for k, v in TEXTS.items(): assert max(map(len, v.split('|'))) <= 30 and v.count('|') < 3, (k, v)
    with open('build/data.inc', 'w') as f:
        f.write(''.join('%s: %s\n' % (k, words(v)) for k, v in TEXTS.items()))
        f.write('pan_title: %s\npan_play: %s\npan_level: %s\nARMNAMES: %s\npan_rest: %s\npan_cand: %s\npan_test: %s\npan_dark: %s\n' % (pan(' TENEBRAE                   1.0'), pan('LIFE              LV1 W000'), word(GL.index(c) for c in 'SHE IS LEVEL 2'), word(GL.index(c) for a in S.ARMS for c in a[0].ljust(5)), word(GL.index(c) for c in ' YOU REST HERE'), word(GL.index(c) for c in 'CANDLES  0/14 '), pan('M ,: CHANGE  S: GO  SPACE: TITLE'), pan('  DARK. AND BACK TO THE COFFIN')))
        f.write('LASTX equ %d\nLASTY equ %d\n' % (1024 + 26 * 4, 384 + 30 * 4))
        f.write('FSONGS: %s\n' % word(TU.NAMES.index(q['song']) + 1 for q in FIGHTS))
        f.write('HPTAB: dw %s\n' % ','.join(str(0xB800 + i * HP) for i in range(14))); f.write('POSETAB: dw %s\nTURNS: %s\n db 0\n' % (','.join(str(0x4000 + i * PN) for i in range(48)), '\n '.join('db %d\n dw %d' % (abs(h), int((1 if h > 0 else -1) * 56 * 256 / (2 * abs(h))) & 65535) for h in ROLL)))
    open('build/engine.inc', 'w').write('pan_go: %s\nm_travel: %s\n' % (pan('  FROM ONE COFFIN TO ANOTHER'), words('THE COFFINS YOU HAVE LAIN IN|OPEN INTO ONE ANOTHER NOW.|AT ANY OF THEM: Q, OR STICK UP')))      # (there is more room there than with the game's other texts)
    m = zasm('src/main.asm', 'main'); sy = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}
    eng, dat = m[:0x2000], m[0x5000:]; print('engine %d of 8192, game %d of %d' % (sy['engineend'] - 0x4000, len(dat), NDATA * UNIT)); assert len(dat) <= NDATA * UNIT
    blades = []
    for w in (0, 1):
        for k, (_, _, (t, p1, p2), (hi, lo), x, y, bw, bh, hard, snd) in enumerate(S.ARMS):
            tab, art = b'', b''
            for a, dx, dy in S.swings(k): tab += bytes((*w2(0xF100 + 35 + len(art)), dx & 255, dy & 255)); art += sprite(a, S.KEYS[w])
            b = tab + bytes((t, p1, p2, hi, lo, x, y & 255, bh, bw, hard, snd)) + art; assert len(b) <= 1792, (k, len(b)); blades.append(b)
    print('weapons:', [len(b) for b in blades[:3]], 'of 1792')
    ORG = 0xE380
    open('build/main.inc', 'w').write(''.join('%s equ $%04X\n' % (n, v) for n, v in sy.items() if '.' not in n and n not in K and n not in ('phase', 'BUF', 'COLL')) + 'COLL equ $E000\nBUF equ $6000\n' + ''.join('%s equ %d\n' % kv for kv in K.items()))
    ovs = []
    for f, clips in zip(FIGHTS, films):
        F_ = __import__(f['film']); assert max(map(len, f['text'].split('|'))) <= 30
        open('build/fight.inc', 'w').write('HP equ %d\nHPPART equ %d\nGRIM equ %d\nTOUGH equ %d\nNATK equ %d\nCLIPS: %s\nLEDGES: db %s\nNAME: %s\nm_fight: %s\n' % (HPS[f['film']], -(-HPS[f['film']] // 11), getattr(F_, 'GRIM', 0), f['film'] in ('lord', 'prompter', 'index'), len(clips) - 4, ''.join('\n dw %d\n db %d' % c for c in clips), ','.join(map(str, [v for l in F_.LEDGES for v in l] + [255])), word(GL.index(c) for c in f['name'].ljust(14)), words(f['text'])))
        ov = zasm('src/ov_fight.asm', 'ov_fight'); os.replace('build/ov_fight.sym', 'build/ov_%s.sym' % f['film']); print('the fight with %s: %d of %d' % (f['film'], len(ov), 0xEE00 - ORG)); assert len(ov) <= 0xEE00 - ORG; ovs.append(bytes(ORG - 0xE000) + ov)
    casts = []; assert NIT == 8; assert len(TU.NAMES) <= 4 * (HOUNDU - TUNEU) and CASTU + 6 * len(CASTS) <= OVGU and OVGU + 2 * (len(FIGHTS) - 1) <= TESTU
    for i, (n, _) in enumerate(CASTS):
        c = zasm('src/%s.asm' % n, n); print('%s: %d of %d' % (n, len(c), CASTLEN)); assert len(c) <= CASTLEN
        for w in (0, 1): a = folk[i][w][0].ljust(CASTART, b'\0'); casts.append((CASTU + 3 * (i + len(CASTS) * w), a + c.ljust(CASTLEN, b'\0')))
    open('build/blip.inc', 'w').writelines('%s equ %d\n' % (n, v) for n, v in (('LATCH', 0x6800), ('blp', sy['blp']), ('nfields', sy['nfields']), ('snd_m', sy['snd_m']), ('snd_a', sy['snd_a']), ('snd_b', sy['snd_b']))); blip = zasm('src/blip.asm', 'blip'); print('the player of the blips: %d of %d' % (len(blip), TU.TUNEAT))
    sq = [G.squares(c) for c in cell]; assert sq[0].sum() == sq[1].sum() < 1310; bits = lambda q: word(int(sum(1 << i for i in range(8) if r[x + i])) for r in q for x in range(0, 64, 8)); page = lambda v: pack(v).ljust(UNIT, b'\0'); owls = [G.owl(0), G.owl(1)]; ew, eh = 9, 12
    EY = [pack(o)[12 * 32:24 * 32] for o in owls]; assert all(pack(owls[0])[r * 32:r * 32 + 32] == pack(owls[1])[r * 32:r * 32 + 32] for r in range(56) if not 12 <= r < 24)
    with open('build/menu.inc', 'w') as f:
        open('build/squares.inc', 'w').write('NSQ equ %d\nSQUARES: %s\n %s\n' % (sq[0].sum() // 2, bits(sq[0]), bits(sq[1])))
        f.write('pan_all: %s\nWNAMES: %s\n' % (pan('ARROWS  W:CLOSER S:TURN  E:BACK'), '\n '.join(words(Q.NAMES.get(k, '')) for k in range(12)) + '\n ' + words('. . .')) + 'pan_trav: %s\nNBEDS equ %d\nBEDS:\n%s' % (pan('M ,:COFFIN  S:GO  Q:MAP  E:BACK'), len(BD := [(s[1] * 4 + s[0] + 12 * t, 1 << i, s[0] * 1024 + x * 4, s[1] * 384 + y * 4) for t in (0, 1) for k, w in sorted(Q.W.items(), key=lambda q: Q.slot(q[0], t)[::-1]) for s in [Q.slot(k, t)] for i, (x, y) in enumerate(w.beds[t])]), ''.join(' db %d,%d\n dw %d,%d\n' % b for b in BD)) + 'pan_map: %s\n' % pan('ARROWS  W:WHOLE  S:TURN  E:BACK') + ''.join('%s: %s\n' % (k, word(GL.index(c) for c in v)) for k, v in dict(t_rest=' SHE IS SAVED.', t_travel='SAVED Q:TRAVEL', t_nosave='CARD: NO SAVE ', t_trying='TEST: NO SAVE ').items()))
        f.write(''.join('%s: %s\n' % (k, words(v)) for k, v in MENU.items() if k in ('t_stand', 't_turn')))
    with open('build/tale.inc', 'w') as f:
        have = [sum(1 << i for i in range(len(Q.W[k].items[w]))) if k in Q.W else 0 for w in (0, 1) for k in range(12)]; things = sum(bin(v).count('1') for v in have); lk, lw, li = next((k, w, i) for k, g in Q.W.items() for w in (0, 1) for i, q in enumerate(g.items[w]) if q[0] == Q.LAST)
        f.write('EYEW equ %d\nEYEH equ %d\n' % (ew, eh) + ''.join('EYES%d: %s\n' % (i, word(b''.join(e[r * 32 + 2:r * 32 + 2 + ew] for r in range(eh)))) for i, e in enumerate(EY)))
        f.write('ALLOF: %s\nLASTAT equ %d\nLASTBIT equ %d\nCHOICEU equ %d\n' % (word(have), lk + 12 * lw, 1 << li, CHOICEU))
        f.write('pan_last: %s\nCHOICES:\n%s' % (pan('Q A: CHOOSE  S: DO IT  E:NOT YET'), ''.join(' %s\n' % words(q) for q in ('PUT IT OUT', 'LET IT BURN', 'CARRY IT AWAY')))); assert things == R.THINGS
        f.write('pan_shop: %s\n' % pan('Q A: CHOOSE  S: BUY  SPACE: BYE') + ''.join('%s: %s\n' % (k, words(v)) for k, v in MENU.items() if k not in ('t_stand', 't_turn')) + 'GOODS:\n' + ''.join(' %s\n' % words(v) for v, _ in GOODS) + 'ABOUT:\n' + ''.join(' %s\n' % words(v) for _, v in GOODS))
    num = SH.NUMBERS % things; at = [num.index(q) for q in ('LEVEL', 'THINGS', '%')]; assert len(num) == 32 and SH.GL == GL
    with open('build/show.inc', 'w') as f: f.write('ALLOF: %s\nSCLV equ %d\nSCTH equ %d\nSCAT equ %d\nscline: %s\nMENU: %s\n %s\nSTRIPS:\n%s' % (word(have), at[0] + 7, at[1] + 8, at[2] - 3, pan(num), pan(SH.MENU[0]), pan(SH.MENU[1]), ''.join(' dw %d,%d,%d,%d\n db %d,%d\n ds 6\n' % q for q in strips)))
    show = zasm('src/ov_show.asm', 'ov_show'); print('the player of the films: %d of 4096' % len(show)); assert len(show) <= 4096
    hw = lambda f: max(1, round((3546900 / 2 / f - 45) / 16)); tone = lambda f, t: ' db %d\n dw %d\n' % (hw(f), round(t * 3546900 / (45 + 16 * hw(f)))); assert max(hw(f) for f in (440, 523)) < 256
    open('build/sound.inc', 'w').write('SNDTOP equ %d\npan_sound: %s\nONE:\n%s db 0\nEIGHT:\n%s db 0\n' % (SPG.ROW0 + 1, pan(' M,:WHERE QA:TEST S:PLAY E:BACK '), tone(440, 1.6), ''.join(tone(523.25 * 2 ** (k / 12), .22) for k in (0, 2, 4, 5, 7, 9, 11, 12)))); sndp = zasm('src/ov_sound.asm', 'ov_sound'); print('where the sound goes: %d of 4096' % len(sndp))
    menu = zasm('src/ov_menu.asm', 'ov_menu'); print('the map, saving: %d of 4096' % len(menu)); assert len(menu) <= 4096; tale = zasm('src/ov_tale.asm', 'ov_tale'); print('the Librarian, the films: %d of 4096' % len(tale)); assert len(tale) <= 4096
    open('build/fights.txt', 'w').write(' '.join(f['film'] for f in FIGHTS)); open('build/test.inc', 'w').write(testroom()); troom = zasm('src/ov_test.asm', 'ov_test'); print('the test room: %d of 4096' % len(troom)); assert len(troom) <= 4096
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    B = dict(s_title='TENEBRAE', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='TENEBRAE.DAT: COPY IT AGAIN', s_eold='TENEBRAE.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, MAINU, MAINN, ident) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in B.items()))
    boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO TENEBRAE.DAT'), msg('CARD READ ERROR'), msg('OLD TENEBRAE.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/TENEBRAE.VZ', '0x7B00', 'TENEBRAE'])
    d = bytearray(total * UNIT); d[:8] = b'TENEBRA1'; d[512:512 + len(boot)] = boot
    for u, v in [(MAINU, eng), (PATU, pat), (DATAU, dat), (ARTU, arts[0]), (ARTU + NART, arts[1]), (POSEU, poses[0]), (POSEU + 5, poses[1]), (SOLIDU, solid), (OVU, ovs[0]), *[(OVGU + 2 * i, o) for i, o in enumerate(ovs[1:])], *casts, (TUNEU, TU.sectors(blip)), (MENUU, menu), (TESTU, troom), (SAVEU, saves()), (LOGOU, logo), *[(ZONEU + i, p + q) for i, (p, q) in zones.items()], *[(MAPU + Q.slot(k, w)[1] * 4 + k % 4 + 12 * w, chart(k, w)) for k in Q.W for w in (0, 1)], (SHOPU, page(owls[0])), *[(HOUNDU + w, dogs[w]) for w in (0, 1)], *[(WHOLEU + w, overview(w)) for w in (0, 1)], (FILMU, film), (SCENEU, tale), (SHOWU, show), *[(SHOWU + 2 + i, SPK.tables(i)) for i in range(3)], (SOUNDU, sndp), *[(SOUNDU + 2 + i, pack(SPG.page(i))) for i in range(3)], (REELU, reel), (FADEU, b''.join(pack(q).ljust(UNIT, b'\0') for w in (0, 1) for q in OUT.fade(w))), *[(BLADEU + i, q) for i, q in enumerate(blades)], (LANDU, land)]: d[u * UNIT:u * UNIT + len(v)] = v
    open('release/TENEBRAE.DAT', 'wb').write(d); mkzip.make('release/TENEBRAE-sd.zip', 'TENEBRAE', ['release/TENEBRAE.VZ', 'release/TENEBRAE.DAT']); print('TENEBRAE.DAT %.2f MB, the land %d KB, the film %d KB' % (len(d) / 1e6, len(land) // 1024, len(film) // 1024))
if __name__ == '__main__': main()
