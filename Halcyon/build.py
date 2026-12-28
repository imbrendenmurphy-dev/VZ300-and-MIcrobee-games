#!/usr/bin/env python3
"""py build.py    builds HALCYON.VZ and HALCYON.DAT into release/.  Islands from the sea, paintings and films are made anew only if their tools changed.
HALCYON.DAT is counted in units of 2K; what lies where is worked out in main() (LAYOUT, printed)."""
import os, sys, subprocess, zlib, math, pickle
from concurrent.futures import ProcessPoolExecutor
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, 'tools')
import art as A, fish as FI, isles as IS, tunes as TU, songs, land as L, hero as HE, story as ST, areas as AR, dungeon as DU, world as WO, chart as CH, lookout as LO, reel, cine, mkzip
VZ = '../VZonPC/tools/'; UNIT = 2048; BSECS = 7; NDATA, NLDATA, NTEXT, NXDATA, MOSTH, PACKN = 8, 4, 32, 6, 8, 2; K0 = {}; SAVEV = 3
EYE = 20; NAMELEN = 11
AT = WO.AT; START = (AT[0][0], AT[0][1], WO.PLACES[0][6])
GL = "0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?"; F = A.M.F
def glints(a):
    """the moon's path on the water, a line for every row: how many cells, the first of them, what is left of the picture in the first and in the last (0: a row without)"""
    out = []
    for r in a:
        x = np.flatnonzero(r != 255)
        if not len(x): out += [0]; continue
        assert len(x) == x[-1] - x[0] + 1 and set(r[x]) == {1}; m = lambda c: sum(3 << (6 - 2 * i) for i in range(4) if not x[0] <= c * 4 + i <= x[-1]); p, q = x[0] // 4, x[-1] // 4; out += [q - p + 1, p, m(p), m(q)]
    return ','.join(map(str, out)) + ',255\n'
def text(s, n=32): assert len(s) <= n, s; return 'db ' + ','.join(str(GL.index(c)) for c in s.ljust(n))
def zasm(src, out):
    subprocess.check_call([sys.executable, VZ + 'zasm.py', src, '-o', 'build/%s.bin' % out, '--sym', 'build/%s.sym' % out], stdout=open('build/asm.log', 'w')); return open('build/%s.bin' % out, 'rb').read()
def db(b): b = bytes(b); return '\n'.join(' db ' + ','.join(map(str, b[i:i + 64])) for i in range(0, len(b), 64)) + '\n'
def picts(rows): return [[int(''.join('0' if c == '#' else '2' for c in (r + '.' * 8)[h:h + 4]), 4) for r in rows.split()] for h in range(0, len(rows.split()[0]), 4)]      # pictures of letters -> letters, 4 dots each
WIND = ["...#.... ..###... .#.#.#.. ...#.... ...#....", ".####... ...##... ..#.#... .#...... #.......", "....#... .....#.. #######. .....#.. ....#...", "#....... .#...... ..#.#... ...##... .####...", "...#.... ...#.... .#.#.#.. ..###... ...#....", "...#.... ..#..... #.#..... ##...... ####....", "..#..... .#...... #######. .#...... ..#.....", "####.... ##...... #.#..... ...#.... ....#..."]
BARS = ["#... #... #... #... ....".replace('#', '.'), ".... .... #... #... ....", "#... ##.. ##.. ##.. ....", "##.. ###. ###. ###. ....", "#### #### #### #### ...."]
HEARTS = ["#.#. ###. ###. .#.. ....", "#.#. #.#. #.#. .#.. ...."]
MARKS = ["###. #.#. ..#. ##.. ....", ".... .... .#.. .... ....", ".##. #### #### .##. ...."]
def effects():
    """each: (width, pitch in 18 Hz) for every picture; 255: noise, lower the greater"""
    sweep = lambda a, b, n, w=100: [(max(8, int(w * (1 - i / n * .7))), int(a + (b - a) * i / (n - 1))) for i in range(n)]
    note = lambda *ns: [(w, round(440 * 2 ** ((m - 69) / 12) / 18.05)) for m in ns for w in (110, 50)]
    return dict(GUST1=[(255, 6), (255, 3)] + sweep(22, 48, 5), GUST2=[(255, 6), (255, 3)] + sweep(28, 64, 5), GUST3=[(255, 6), (255, 3)] + sweep(34, 86, 6), PEARL=note(79, 84), LEAP=sweep(16, 44, 7), SPLASH=[(255, 4), (255, 7), (255, 11), (255, 16)], CLEAN=[(255, 4), (255, 9)] + note(76, 79, 84), ARRIVE=note(67, 72, 76, 79, 76, 79, 84, 84),
        WAVE=[(255, 30), (255, 24), (255, 19), (255, 15), (255, 13), (255, 13), (255, 15), (255, 18), (255, 22), (255, 27), (255, 32), (255, 38)], CRY=sweep(62, 48, 4, 60) + sweep(56, 40, 5, 60), DRIP=[(90, 70), (50, 88)], SWING=[(255, 9), (255, 5), (255, 7)], READY=note(84, 91),
        CLANK=[(80, 95), (110, 88), (50, 95)], HURT=sweep(26, 9, 6), HIT=[(255, 8), (110, 14), (90, 10)], OUCH=[(255, 4), (255, 9), (128, 40), (128, 30), (120, 22), (110, 16), (90, 11)], GONE=[(255, 6)] + sweep(40, 12, 6), TALK=[(60, 13)], TICK=[(70, 60)], BITE=[(255, 5)] + sweep(60, 20, 5), HOOK=sweep(20, 70, 6)+note(79), LOST=sweep(30, 10, 7, 70), RUN=[(255, 14), (120, 13), (255, 18), (120, 11)], REEL=[(128, 12)], BUBBLE=[(60, 40), (60, 52), (50, 66)])
def alloc(o, name, n):
    o[name] = o['_']; o['_'] += n
def paintings():
    """-> the card's 32K each, with who is there.  And the proof that every place can be reached.  Kept in build/paint.pkl as long as its tools stay the same"""
    key = zlib.crc32(b''.join(open('tools/' + f, 'rb').read() for f in sorted(os.listdir('tools')) if f in ('land.py', 'hero.py', 'art.py', 'areas.py', 'dungeon.py', 'ebb.py') or f.startswith('isles_')) + open('concept/mocks.py', 'rb').read())
    try: q, out = pickle.load(open('build/paint.pkl', 'rb')); assert q == key and not os.environ.get('FRESH')
    except Exception:
        with ProcessPoolExecutor(5) as ex: out = b''.join(ex.map(painting, range(len(AR.AREAS))))
        pickle.dump((key, out), open('build/paint.pkl', 'wb'))
    return out
def painting(i):
    a = AR.AREAS[i]; o = b''; ps = [a.painting(0), a.painting(1)]
    for st, p in enumerate(ps): AR.check(a, st, p)
    for k in range(len(a.keys)): p = ps[k & 1]; o += L.packed(L.night(p) if k > 1 else p, a.whos(k & 1, k > 1), a.put(k & 1))
    return o
def packs(land, day):
    """every place's 4K: names, rules, doors, drawings, code"""
    open('build/land.equ', 'w').writelines('%s equ %d\n' % (n, v) for n, v in land.items() if '.' not in n and n != 'none'); jobs = []; two = lambda a: (lambda b: b[:2] + b'\1' + b[3:])(A.sprite(a, 2)); tab = lambda n, v: '%s: dw %s\n' % (n, ','.join('S_' + q for q in v))
    for a in AR.AREAS:
        need = list(a.draws) + (['STAR'] if (a.equ or {}).get('GUARD') else []); tn = lambda t: K0['TU_' + t.upper()] if t else 0; night = lambda f: 1 if f else 0
        o = ' dw %d\n db %d,%d,%d\n db %s\n' % (a.first, a.nights * 2 | a.inside * 4, tn(a.day), tn(a.night), ','.join(str(v & 255) for v in a.wind)) + ''.join(' ' + text(a.title.ljust(ST.PLACEN - 5) + w.rjust(5), ST.PLACEN) + '\n' for w in a.states)
        own = lambda n: ('k_%s:' % n) in open('src/%s.asm' % a.code).read() and (not a.equ or {'flip': a.equ['KIND'] in (1, 6), 'draw': a.equ['GUARD'], 'tick': 1}.get(n, 0)) or n == 'over' and a.dark
        has = lambda n: 'k_' + n if a.code and own(n) else {'flip': 'nothing' if a.inside and not a.nights and a.key != 'cave' else 'tideturn'}.get(n, 'none')
        o += ' dw %s,rtab,stab,prompts,doors,shows,cflags,conchr,comer,%s,%s\n' % (','.join(has(n) for n in ('tick', 'draw', 'here', 'flip')), 'skin' if a.skin else 'A_SKIN', has('over') + ',posted,notering,outwards')
        lists = [r for _, r in a.people] + [None] * (7 - len(a.people)) + [r for _, r in a.chests] + [None] * (6 - len(a.chests)); o += 'rtab: dw %s\n' % ','.join('r%d' % i if r else 'empty' for i, r in enumerate(lists)) + ''.join(ST.rules('r%d' % i, r) for i, r in enumerate(lists) if r) + 'empty: db 0\n'
        o += 'stab: dw %s\n' % (','.join('s%d' % i for i in range(len(a.spots))) or '0') + ''.join(ST.rules('s%d' % i, r) for i, (_, r) in enumerate(a.spots)) + 'prompts:\n' + ''.join(' ' + text(t, ST.PLACEN) + '\n' for t, _ in a.spots) + 'doors:\n'
        for c, to, (x, y), tide, locked in a.doors: o += ' db %d,%d,%d,%d,%d\n dw %s\n db 0\n' % (ST.cond(c)[0] if c else 120, (AR.BY[to].no), x, y, tide, ST.words(locked) or 0)
        shows = [d for d, _ in a.people] + [None] * (13 - len(a.people)) + ['BRAM', 'POST']; need += [d for d, _ in a.people if d]; o += 'shows: dw %s\n' % ','.join('S_' + d if d else '0' for d in shows) + 'cflags: db %s\n' % (','.join(str(ST.flag(f)) for f, _ in a.chests) or '0') + ST.rules('conchr', a.conch) + ST.rules('comer', a.come)
        if a.skin: o += 'skin: dw %s\n' % ','.join('S_' + d for d in a.skin); need += a.skin
        import re; need += re.findall(r' dw S_(\w+),t_', o)
        for d in dict.fromkeys(need):
            if 'S_' + d not in land and 's_' + d.lower() not in land: o += 'S_%s:' % d + db(two(L.FIG[d]))
        if a.code: o = ''.join('%s equ %d\n' % q for q in (a.equ or {}).items()) + o + (tab('gfigs', a.draws[:3]) + ''.join('%s: %s\n' % (n, text(t, 13 if n == 'bname' else 32)) for n, t in DU.CUES[a.equ['KIND']].items()) + 'bhome: %s\nt_gsee equ t_gsee%d\nt_gdo equ t_gdo%d\n' % (text(a.title, 13), a.equ['KIND'], a.equ['KIND']) if a.equ and a.equ['GUARD'] else '') + ' include "%s.asm"\n' % a.code
        if a.dark: o += DARK
        jobs.append((a.key, o))
    return jobs
def beams():
    """Callow's light by night (src/callow.asm): for each of 64 moments, the left edge and the right edge of a beam: dots across for four rows down, and for sixty-four; 24 bits each, the lowest after the point"""
    o = 'BEAMGAP equ 9\nBEAMS:\n'; w = math.radians(4.6)
    for p in range(64):
        c = math.pi * (1 - (p + .5) / 64); e = [max(-16, min(16, 1.5 / math.tan(q))) if .02 < q < math.pi - .02 else 16. if q <= .02 else -16. for q in (c + w, c - w)]
        o += ' db ' + ','.join(str(v) for t in e for r in (round(t * 1024),) for k in (r, r * 16) for v in (k & 255, k >> 8 & 255, k >> 16 & 255)) + '\n'
    open('build/beams.inc', 'w').write(o)
def asmpack(j):
    k, o = j; sys.path.insert(0, VZ); import zasm as Z; os.makedirs('build/packs', exist_ok=True); fn = 'build/packs/%s.asm' % k
    open(fn, 'w').write(open('src/pack.asm').read().replace('"../build/pack.inc"', '"%s.inc"' % k).replace('"../build/', '"../')); open('build/packs/%s.inc' % k, 'w').write(o.replace(' include "', ' include "../../src/')); z = Z.Asm()
    try: out = z.assemble(fn)
    except Z.AsmError as e: return k, None, str(e), {}
    return k, bytes(out.get(i, 0) for i in range(min(out), max(out) + 1)), '', {n: v for n, v in z.sym.items() if n.startswith(('k_', 'm_')) or n in ('packend', 'ghp', 'reel', 'shown', 'rollt')}
def main():
    beams(); open('build/echo.inc', 'w').write(' db ' + ','.join('%d,%d' % (max(5, round(64 * (1 - i / 22))), (33, 33, 24, 24, 43, 43)[i % 6]) for i in range(22)) + ',0,0\n'); os.makedirs('build/t', exist_ok=True); os.makedirs('release', exist_ok=True); w16 = lambda vs: ' dw ' + ','.join(str(v & 65535) for v in vs) + '\n'
    V = IS.allviews(); V = [[[A.sprite(p) for p in s] for s in v] for v in V]; most = [max(-(-len(s[z]) // 512) for v in V for s in v) for z in range(IS.NSIZE)]; assert max(most) <= 3, most
    off = [sum(most[:z]) for z in range(IS.NSIZE + 1)]; VSECS = off[-1]; isles = b''.join(p.ljust(512 * n, b'\0') for v in V for s in v for p, n in zip(s, most)); paint = paintings(); print('from the sea %d KB, paintings %d KB' % (len(isles) // 1024, len(paint) // 1024))
    # ---- what lies where, in units
    U = dict(_=2); NIGHT = NDATA + 10; alloc(U, 'MAINU', 4); alloc(U, 'PATU', 1); alloc(U, 'NEXTU', 1); alloc(U, 'LANDPU', 4); alloc(U, 'LDATAU', NLDATA); alloc(U, 'HEROU', 2); alloc(U, 'TEXTU', NTEXT); alloc(U, 'DATAU', 2 * NIGHT); alloc(U, 'TUNEU', 8); alloc(U, 'PACKU', PACKN * len(AR.AREAS)); alloc(U, 'TITLEPU', PACKN); alloc(U, 'SAVEPU', 1); alloc(U, 'EXTRAPU', 4); alloc(U, 'XDATAU', 2 * NXDATA); alloc(U, 'XPICU', 20); alloc(U, 'SAVEU', 1); alloc(U, 'TITLEU', 1); alloc(U, 'PLAYU', 2); alloc(U, 'KERNU', 8); sheets, zooms, _, _ = LO.everything(); alloc(U, 'WORLDU', 20); alloc(U, 'ZOOMU', 2 * LO.ZN)
    alloc(U, 'PAINTU', len(paint) // UNIT); alloc(U, 'ISLEU', -(-len(isles) // UNIT)); U['REELU'] = U.pop('_')
    fx = effects(); K = dict(**TU.const(), **U, LOWA=songs.LOWA, LOWB=songs.LOWB, TUNETURN=0x7806, NIGHT=NIGHT, NDATA=NDATA, NLDATA=NLDATA, NXDATA=NXDATA, BOOT=FI.BO, SOUPFISH=FI.SO, G_WHAT=GL.index('?'), SAVES=U['SAVEU'] * 4, SAVEV=SAVEV, SKY=0xD000, EYE=EYE, HITW=34, HEARTS0=4, DAYLEN=200, NIGHTLEN=150, NISLES=6, NPLACE=len(AT), QUIET=WO.QUIET, ZOOMN=LO.ZN, HOMEX=LO.home()[0] // 4, HOMEY=LO.home()[1], ISLEN=15, NAMELEN=NAMELEN, VSECS=VSECS, SEASTEP=A.STEP, PEARLAT=ST.SEA['m_pearl'].index('00'), GUSTD=105, SLANT=32, SIGHT=26, CHAINT=170, LANDFALL=165, LANDCONE=48, TOUCH=80, GRAV=30, LEAP=370, EARLY=14, TURNFREE=0x170, TURNTRIM=0xC0, STARTX=START[0], STARTY=START[1], STARTH=START[2], SEAMX=WO.MID, SEAMY=WO.MID, SEAR=WO.EDGE,
         MOONA=A.MOONA, MOSTH=MOSTH, **{'TU_' + n.upper(): i for i, n in enumerate(TU.TUNES)}, **{'FX_' + n: i for i, n in enumerate(fx)}, **{'FILM_' + n.upper(): i for i, (n, _) in enumerate(cine.clips())}, **{'SONG_' + n.upper(): i + 1 for i, n in enumerate(songs.FANS)}, **{'Z_' + n: v for n, v in L.Z.items()}, **{'A_' + a.key: a.no for a in AR.AREAS}, FILM_MOST=len(cine.scenes2.ATTRACT) + 1, PLACEN=ST.PLACEN, STARTAT=ST.at(84, 106), LAMPAT=ST.at(146, 64), LAMPX=146, LAMPTOP=11, TUNES=len(TU.TUNES), **{'F_' + n: ST.FLAGS.index(n) for n in ('HOME', 'SUN', 'STILL', 'HOOK', 'SAIL', 'LANTERN', 'ANCHOR')}); K0.update(K)
    glyphs = [[int(''.join('0' if int(d) >> k & 1 else '2' for k in (2, 1, 0)) + '2', 4) for d in F[c]] for c in GL]; K['G_SPACE'] = GL.index(' ')
    K['G_WIND'] = len(glyphs); [glyphs.extend(picts(w)) for w in WIND]; K['G_BAR'] = len(glyphs); [glyphs.extend(picts(w)) for w in BARS]
    for n, m in zip(('G_GUST', 'G_NOGUST', 'G_PEARL', 'G_HEART', 'G_NOHEART'), MARKS + HEARTS): K[n] = len(glyphs); glyphs.extend(picts(m))
    font = 'font:' + db(v for g in glyphs for v in g)
    open('build/cells.inc', 'w').write(' db $C1,$7E,$A1,$B0,$77,$2C\n' * 30 + ' db $C1,$7E,$A1,$B0,$77,$23\n'); open('build/ldi.inc', 'w').write(' db ' + ','.join(['$ED,$A0'] * 32) + '\n'); open('build/none32.inc', 'w').write(' db ' + ','.join(['255'] * 32) + '\n')
    fxs = 'FXTAB:' + ' dw ' + ','.join('fx_' + n for n in fx) + '\n' + ''.join('fx_%s: db %s,0,0\n' % (n, ','.join('%d,%d' % (a, min(255, b)) for a, b in v)) for n, v in fx.items())
    # ---- the sea's words, small tables: with the program
    s = ''.join('%s: %s\n' % (n, text(t)) for n, t in ST.SEA.items()) + 'ISLE:\n' + ' db 0,0,0,0,0,0,0,0,0,0,255,255,255,0,255\n' * 6
    names = 'NAMES:\n' + ''.join(' ' + text(p[1], NAMELEN) + '\n' for p in WO.PLACES); places = 'PLACES:\n' + ''.join(' dw %d,%d\n db %d\n' % (x, y, p[6]) for (x, y), p in zip(AT, WO.PLACES)) + 'STORY: db ' + ','.join('%d,%d' % (ST.FLAGS.index(f), WO.NO[k]) for f, k in WO.STORY) + ',255\nISLESEC:' + w16([U['ISLEU'] * 4 + i * VSECS * IS.NSIDE for i in range(len(AT))]); assert [a.key for a in AR.AREAS if a.key != 'cave'][:25] == [p[0] for p in WO.PLACES]
    s += 'VOFF: db ' + ','.join(map(str, off)) + '\nSEATAB:' + w16([0xC000 + i * 32 * A.SROWS for i in range(A.PHASES)])
    ef = lambda a, b, c: [round(a + (b - a) * min(1, i / 8) + (c - b) * max(0, i / 8 - 1)) for i in range(17)]
    s += 'EFFREE: db ' + ','.join(map(str, ef(42, 38, 20))) + '\nEFTRIM: db ' + ','.join(map(str, ef(62, 56, 22))) + '\nLIFTAB: db ' + ','.join(str(round(6 * math.exp(-((d - EYE) / 11) ** 2))) for d in range(64)) + '\nBOB: db ' + ','.join(str(round(1.2 + 1.2 * math.sin(i * math.pi / 8)) if i else 1) for i in range(16)) + '\n' + fxs
    s += 'W_WIND: %s\n' % text('WIND', 4)
    story = 'STORY: db ' + ','.join('%d,%d' % (ST.FLAGS.index(f), WO.NO[k]) for f, k in WO.STORY) + ',255\n'; K['F_MAP'] = ST.FLAGS.index('MAP'); K['F_SAWLIGHT'] = ST.FLAGS.index('SAWLIGHT')
    # ---- its drawings, big tables: by day and by night
    def seadata(night):
        d = ' align 256\nSINT:' + db(round(127 * math.sin(i * math.pi / 128)) & 255 for i in range(256)) + 'ATAN:' + db(round(math.atan(i / 256) * 512 / math.pi) for i in range(256)) + 'SECT:' + db(round((math.hypot(1, i / 256) - 1) * 256) for i in range(256))
        d += 'ROWT:' + db(min(31, int(A.FY * A.CAMH / max(1, i))) for i in range(256)) + 'SIZT:' + db(min(range(6), key=lambda j: abs(math.log(A.CURLS[j] * max(i, 1) / 740))) for i in range(256))
        d += 'NEARNESS:' + db(min(IS.NSIZE - 1, max(0, round(math.log(max(1, i * 8 + 4) / IS.NEAR) / math.log(IS.FAR / IS.NEAR) * (IS.NSIZE - 1)))) for i in range(256)) + 'ISMAP:' + db(sum(A.NISLE[i >> k & 3] << k for k in (0, 2, 4, 6)) for i in range(256))
        c = lambda a, m=A.NIGHT: np.where(a == 255, 255, np.array(m, np.uint8)[np.minimum(a, 3)]).astype(np.uint8) if night else a
        d += 'CREST:' + db(b''.join(A.pack(np.array([0, 2, 2, 3], np.uint8)[q] if night else q).tobytes() for q in A.swells())) + font; n = 0
        def add(b):
            nonlocal d, n
            n += 1; d += 'P%d:' % n + db(b); return 'P%d' % n
        def two(a): b = A.sprite(a, 2); return b[:2] + b'\1' + b[3:]
        def part(I): a, x, y = A.crop(I); return ' dw %s\n db %d,%d\n' % (add(A.sprite(c(a))), x, y - (256 if y > 127 else 0))
        t = 'SAILT:\n' + ''.join(part(A.sail(l, sd, tr)) for tr in (0, 1) for sd in (0, 1) for l in range(-2, 3)) + 'HULLT:\n' + ''.join(part(A.hull(l)) for l in range(-2, 3)) + 'WAKET:\n' + part(A.wake(0)) + part(A.wake(1)) + 'SPLASHT:\n' + ''.join(part(A.splash(f)) for f in range(4))
        for f in (0, 1): t += 'CURLT%d: dw %s\n' % (f, ','.join(add(two(c(A.curl(w, f)))) for w in A.CURLS))
        t += 'BARRELT: dw ' + ','.join(add(two(c(A.barrel(w)))) for w in A.BARRELS) + '\n'
        for f in (0, 1): a, _, _ = A.crop(A.bird(f)); t += 'BIRD%d:' % f + db(two(c(a, A.NBIRD)))
        f0, f1, f2 = A.flash(); t += 'FLASH0:' + db(two(f0)) + 'FLASH1:' + db(two(f1)) + 'FLASHW:' + db(two(f2)) + 'HOMELAMP: dw %d,%d\nLAMPY: db ' % (AT[0][0] + 58, AT[0][1]) + ','.join(str(A.HZ - 4 - max(3, min(20, round(44 * A.FY / (i * 32 + 16))))) for i in range(64)) + '\n'     # (tools/isles.py, callow: where the lamp stands, how high)
        di, nn = A.compass(); di = np.where(di == 255, 2 if night else 1, c(di)).astype(np.uint8); t += 'DIAL:' + db(A.pack(di).tobytes()) + 'S_NORTH:' + db(two(c(nn))) + 'NORTHAT: db ' + ','.join('%d,%d' % q for q in A.NORTH) + '\n'
        return d + names + places + t + 'MOON:' + db(A.pack(MO).tobytes()) + ''.join('GLIT%d: db ' % f + glints(A.glitter(f)) for f in (0, 1))
    # ---- the land's
    def code(t):
        t = t.replace('(', '').replace(')', '')
        assert all(ch in GL for ch in t), t
        return ','.join(str(GL.index(ch)) for ch in t)
    def said(pages):
        q = []
        for p in pages: assert len(p) <= 3 and all(len(l) <= 30 for l in p), p; q.append(',254,'.join(code(l) for l in p))
        return 'db ' + ',253,'.join(q) + ',255'
    ld = 'A_SMALL: dw S_HEART,S_PEARL,S_PUFF,S_CHEST,S_CHESTO\nA_SKIN: dw S_CRAB0,S_CRAB1,S_CRABU,S_GULL0,S_GULL1\n' + font + fxs + songs.include() + 'COST:' + db(round(127 * math.cos(i * math.pi / 128)) & 255 for i in range(256)) + ''.join('%s: %s\n' % (n, text(t)) for n, t in ST.PANEL.items() if n[:3] != 'ti_')
    aw = lambda i: ['G_WIND+%d' % (i * 2), 'G_WIND+%d' % (i * 2 + 1)]; ld += 't_songs: db %s\n' % ','.join((['G_SPACE'] + sum(([*aw(i), *(str(GL.index(c)) for c in w), 'G_SPACE'] for i, w in ((0, 'TIDE'), (4, 'HOME'), (6, 'SUN'), (2, 'STILL'))), []) + ['G_SPACE'] * 9)[:32])
    dk = lambda c, r: ','.join(str(round(c * math.sqrt(1 - (i / r) ** 2)) if i < r else 0) for i in range(28)); global DARK; DARK = 'DARK0: db %s\nDARK1: db %s\n' % (dk(5, 13), dk(11, 27))
    ld += 'PROMPTS:\n' + ''.join(' ' + text(t, ST.PLACEN) + '\n' for t in ST.PROMPTS)
    heros = [[], []]; posat = []                                                      # Merrin's poses: 2K at $B800 and 2K at $F800 of the second upper bank
    for i, (w, k) in enumerate(HE.POSES): h = i // 10; b = A.sprite(HE.pose(w, k), 2); posat.append((0xB800, 0xF800)[h] + sum(map(len, heros[h]))); heros[h].append(b[:2] + b'\1' + b[3:])
    heros = [b''.join(h) for h in heros]; assert max(map(len, heros)) <= 2048; heros = b''.join(h.ljust(2048, b'\0') for h in heros)
    com = [n for n in L.FIG if n[:3] == 'ARC' or n in ('B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7')] + 'HCONCH HOLD SHD SHS SPARK CLOTH CHEST CHESTO CRAB0 CRAB1 CRABU GULL0 GULL1 HEART PEARL PUFF BRAM POST'.split(); fig = {n: A.sprite(L.FIG[n], 2) for n in com}; ld += ''.join('S_%s:' % n + db(b[:2] + b'\1' + b[3:]) for n, b in fig.items()); tab = lambda n, v: '%s: dw %s\n' % (n, ','.join('S_' + q for q in v))
    ld += 'A_HERO: dw %s\n' % ','.join(map(str, posat)) + tab('A_HERO2', ['HCONCH', 'HOLD']) + tab('A_BLADE', ['B%d' % i for i in range(8)]) + tab('A_ARC', ['ARC%d' % i for i in range(8)]) + tab('A_SHIELD', ['SHD', 'SHS']) + 'BLADEAT: db ' + ','.join('%d,%d' % (x & 255, y & 255) for x, y in map(HE.at, range(8))) + '\nARCAT: db ' + ','.join('%d,%d' % (x & 255, y & 255) for _, x, y in HE.ARC) + '\n'
    jobs = packs({**{'S_' + n: 0 for n in com}, 'A_SKIN': 0}, None)              # (a first time, to know all the words)
    texts = b''
    for n, p in ST.SAID.items(): q = bytes(int(v) for v in said(p)[3:].split(',')); assert len(q) <= 512, n; texts = texts if len(texts) % 512 + len(q) <= 512 else texts.ljust(-(-len(texts) // 512) * 512, b'\0'); K[n] = len(texts); texts += q
    assert len(texts) <= NTEXT * UNIT; print('words %d of %d' % (len(texts), NTEXT * UNIT))
    # ---- the third program's: fishing and the chart, by day and by night
    def extradata(night):
        c = lambda a: np.where(a == 255, 255, np.array(A.NIGHT, np.uint8)[np.minimum(a, 3)]).astype(np.uint8) if night else a; two = lambda a: (lambda b: b[:2] + b'\1' + b[3:])(A.sprite(c(a), 2)); d = font + fxs + songs.include(); at = [FI.spot(*q) for q in AT]
        d += 'WCLOUD:' + db(b''.join(bytes(v) for m, q in zip(A.pack(np.where(LO.cloud() == 255, 3, 0).astype(np.uint8)).tobytes(), A.pack(np.where(LO.cloud() == 255, 0, LO.cloud()).astype(np.uint8)).tobytes()) for v in [(m, q)]))                                # early: what is read with the second upper bank in must lie below $B800, where that begins
        for k in range(8): d += ''.join('F%d_%d:' % (k, i) + db(two(a)) for i, a in enumerate(FI.pics(k)) if k != FI.BO or i == 0)
        d += 'FISHT: dw ' + ','.join('F%d_%d' % (k, i if k != FI.BO else 0) for k in range(8) for i in range(4)) + '\n' + 'KINDS: db ' + ','.join(str(v) for n, a, sp, shy, st, p, y0, y1, _ in FI.FISH for v in (a.shape[1] // 2, sp, shy, st, p, y0, y1, a.shape[0] // 2)) + '\n'
        d += 'COMES: db ' + ','.join(str(v) for r in FI.WHO for v in r) + '\nCAUGHT:\n' + ''.join(' ' + text((f[8] + [''] * 3)[i], 30) + '\n' for f in FI.FISH for i in range(3)) + 'SHORT:\n' + ''.join(' ' + text(n.center(8), 8) + '\n' for n in ('SPRAT', 'MACKEREL', 'FLOUNDER', 'SOUPFISH', 'EEL', 'PUFFER', 'BOOT', 'BARON'))
        d += 'S_LURE:' + db(two(FI.LURE)) + ''.join('S_FRAME%d:' % i + db(two(CH.frame(i))) for i in (0, 1)) + 'HOPS:' + db(CH.hops()) + 'S_HERE:' + db(two(FI.HERE)) + 'S_BIRDY:' + db(two(FI.BIRDY)) + 'S_DONE:' + db(two(CH.STAR)) + 'FOUND: db ' + ','.join(str(v) for q in AR.found() for v in (*q, 255)) + '\nS_PIP:' + db(two(FI.PIP)) + 'PIPAT: db ' + ','.join('%d,%d,%d,%d' % tuple(int(round(v)) & 255 for v in (sn * 9 - 2, -cs * 6 - 2, sn * 14 - 2, -cs * 9 - 2)) for sn, cs in ((math.sin(i * math.pi / 8), math.cos(i * math.pi / 8)) for i in range(16))) + '\n' + story + 'S_STAR:' + db(two(FI.STAR)) + names + 'WMARKS: db ' + ','.join('%d,%d' % (x // 2, y) for x, y in LO.SPOT) + '\n' + 'S_SAIL:' + db(two(FI.SAILB)) + 'MARKS: db ' + ','.join('%d,%d' % q for q in at) + '\n' + ''.join('%s: %s\n' % (n, text(t)) for n, t in ST.FISHING.items()) + 'PBOOKN equ %d\n' % ST.FISHING['p_book'].index('0')
        return d
    xday, xdark = extradata(False), extradata(True); xpics = b''.join(q.ljust(UNIT, b'\0') for q in [A.pack(FI.water(f, b, night)).tobytes() for night in (False, True) for b in (False, True) for f in range(4)] + [A.pack(q).tobytes() for q in (CH.chart()[0], np.array(A.NIGHT, np.uint8)[FI.book()], CH.chart()[1])] + [CH.spans()]); assert len(xpics) == 20 * UNIT
    pat = bytearray(b'HALCYON1'); x = 0xACE1
    while len(pat) < UNIT: x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; pat.append(x & 255)
    s1 = s2 = 0
    for v in pat: s1 = (s1 + v) & 255; s2 = (s2 + s1) & 255; s2 = (s2 << 1 | s2 >> 7) & 255
    MO = A.moon(); MO = np.where(MO == 255, 2, MO).astype(np.uint8); MO = np.pad(MO, ((0, 0), (0, -MO.shape[1] % 4)), constant_values=2); K['MOONW'] = MO.shape[1] // 4; K['MOONH'] = MO.shape[0]
    K['PATSUM'] = s2 << 8 | s1; day, dark = seadata(False), seadata(True)
    # ---- the programs, twice: how long the film's kernel is, the first time is a guess
    kn = 0
    for turn in range(2):
        K['PLAYN'] = 5 + (len(kern) // 512 if turn else 20); K['IDENT'] = zlib.crc32(b''.join(open('src/' + f, 'rb').read() for f in sorted(os.listdir('src'))) + (s + day + dark + ld + xday + xdark + repr(sorted(K.items())) + repr(jobs)).encode() + isles + paint) & 0x7FFF | 0x8000
        open('build/const.inc', 'w').writelines('%s equ %d\n' % (n, v & 65535) for n, v in K.items()); open('build/words.inc', 'w').write(s); open('build/ldata.inc', 'w').write(ld); sy = {}; M = {}
        for n in ('sea', 'land') if turn else ('land',): open('build/data.inc', 'w').write(day); M[n] = zasm('src/%s.asm' % n, n); sy[n] = {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % n) if len(l.split()) == 2}
        if not turn: pl, kern, kn = reel.build({**{k: sy['land'][k] for k in ('joyok', 'r_sdhc', 'r_last', 'fclip', 'fret', 's_out')}, 'NTITLE': len(cine.scenes2.ATTRACT), 'NCLIPS': len(cine.FILMS), 'resume': 0x4007}, zasm, cine.clips(), U['REELU'] * 4)
    xm = []
    for t in (xday, xdark): open('build/xdata.inc', 'w').write(t); xm.append(zasm('src/extra.asm', 'extra'))
    assert xm[0][:0x2000] == xm[1][:0x2000]; x = {l.split()[1]: int(l.split()[0], 16) for l in open('build/extra.sym') if len(l.split()) == 2}; xdat = b''.join(m[0x5000:].ljust(NXDATA * UNIT, b'\0') for m in xm); print('fishing, chart: program %d of 8192, drawings and words %d of %d' % (x['engineend'] - 0x4000, x['dataend'] - 0x9000, NXDATA * UNIT)); assert len(xdat) == 2 * NXDATA * UNIT
    assert x['WCLOUD'] + 864 <= 0xB800, 'the clouds of the lookout would be read out of the wrong bank'
    a, b = sy['sea'], sy['land']; same = ('blp', 'nfields', 'rest', 'read_sector', 'joyok', 'r_sdhc', 'panhas'); assert all(a[n] == b[n] for n in same), [(n, a[n], b[n]) for n in same]; assert a['TUNEPLAY'] == 0x7803 if 'TUNEPLAY' in a else 1
    open('build/data.inc', 'w').write(dark); dsea = zasm('src/sea.asm', 'sea_night'); assert dsea[:0x2000] == M['sea'][:0x2000]
    open('build/main.equ', 'w').writelines('%s equ %d\n' % (n, a[n]) for n in ('blp', 'nfields', 'LATCH')); player = zasm('src/blip.asm', 'blip'); y = {l.split()[1]: int(l.split()[0], 16) for l in open('build/blip.sym') if len(l.split()) == 2}; assert all(y[n] + 1 == v for n, v in TU.BL.items()), 'tunes.BL'; tune = b''.join(TU.data(n, player) for n in TU.TUNES); nxt = zasm('src/next.asm', 'next')
    dat = [m[0x5000:].ljust(NDATA * UNIT, b'\0') for m in (M['sea'], dsea)]; ldat = M['land'][0x4E04:]; print('sea: program %d of 8192, drawings %d of %d     land: program %d of 8192, drawings %d of 6652     player %d of 2560, kernel %d' % (a['engineend'] - 0x4000, a['dataend'] - 0x9000, NDATA * UNIT, b['engineend'] - 0x4000, b['dataend'] - 0x8E04, len(pl), len(kern)))
    with ProcessPoolExecutor(5) as ex: got = list(ex.map(asmpack, packs(b, None)))
    bad = [(k, e) for k, p, e, _ in got if p is None]; assert not bad, 'ERROR: ' + '\n'.join(map(str, bad[:4])); pickle.dump({k: y for k, _, _, y in got}, open('build/packs.sym', 'wb')); print('packs: ' + ' '.join('%s %d' % (k, len(p)) for k, p, _, _ in got) + ' of %d' % (PACKN * UNIT)); pk = b''.join(p.ljust(PACKN * UNIT, b'\0') for _, p, _, _ in got)
    open('build/title.inc', 'w').write(''.join('%s: %s\n' % (n, text(t)) for n, t in ST.PANEL.items() if n[:3] == 'ti_')); open('build/dev.inc', 'w').write(__import__('dev').inc([f[0] for f in cine.FILMS], text)); ttl = zasm('src/title.asm', 'title'); svp = zasm('src/save.asm', 'save')
    assert len(dat[0]) == len(dat[1]) == NDATA * UNIT; body = cine.body(kn); total = U['REELU'] + -(-len(body) // UNIT); total += total & 1
    screen = lambda t: ','.join(str(ord(c) & 63) for c in t.center(32)[:32]); msg = lambda t: ','.join(str(ord(c) & 63) for c in t) + ',0'
    B = dict(s_title='HALCYON: THE LONG EBB', s_load='LOADING ...', s_ecard='THE CARD DID NOT READ WELL', s_efrag='HALCYON.DAT: COPY IT AGAIN', s_eold='HALCYON.DAT IS ANOTHER VERSION')
    open('build/boot.inc', 'w').write('UNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n' % (total // 2, U['LANDPU'], 4, K['IDENT']) + ''.join('%s: db %s\n' % (n, screen(t)) for n, t in B.items()))
    boot = zasm('src/boot.asm', 'boot'); assert len(boot) <= BSECS * 512
    open('build/stub.inc', 'w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n' % (BSECS, len(boot), sum(boot) & 255, msg('NO HALCYON.DAT'), msg('CARD READ ERROR'), msg('WRONG HALCYON.DAT')))
    zasm('src/stub.asm', 'stub'); assert os.path.getsize('build/stub.bin') + 24 <= 512; subprocess.check_call([sys.executable, VZ + 'mkvz.py', 'build/stub.bin', 'release/HALCYON.VZ', '0x7B00', 'HALCYON'])
    o = bytearray(total * UNIT); o[:8] = b'HALCYON1'; o[512:512 + len(boot)] = boot; title = A.pack(A.M.title())
    for i, n in enumerate((False, True)):
        sky, sea = A.pack(A.night_sky() if n else A.sky()).tobytes(), b''.join(A.pack(q).tobytes() for q in A.sea(n)); assert len(sky) == 4000 and len(sea) <= 8 * UNIT; u = (U['DATAU'] + i * NIGHT) * UNIT; o[u:u + len(dat[i])] = dat[i]; u += NDATA * UNIT; o[u:u + 4000] = sky; o[u + 2 * UNIT:u + 2 * UNIT + len(sea)] = sea
    for n, v in dict(WORLDU=sheets, ZOOMU=zooms, PACKU=pk, TITLEPU=ttl, SAVEPU=svp, MAINU=M['sea'][:0x2000], LANDPU=M['land'][:0x2000], LDATAU=ldat, EXTRAPU=xm[0][:0x2000], XDATAU=xdat, XPICU=xpics, HEROU=heros, TEXTU=texts, NEXTU=nxt, PATU=pat, TUNEU=tune, SAVEU=(b'HALCSAVE' + bytes(504)) * 3, TITLEU=title.tobytes(), PLAYU=pl.ljust(2560, b'\0') + kern, PAINTU=paint, ISLEU=isles, REELU=body).items(): u = U[n] * UNIT; o[u:u + len(v)] = v
    assert len(ldat) <= NLDATA * UNIT and len(tune) <= 8 * UNIT and 2560 + len(kern) <= 10 * UNIT and len(nxt) <= UNIT
    assert len(o) < 0xFE00 * 4096, 'src/film.asm and boot.asm count the file in 4K units, 16 bits of them'
    open('release/HALCYON.DAT', 'wb').write(o); mkzip.make('release/HALCYON-sd.zip', 'HALCYON', ['release/HALCYON.VZ', 'release/HALCYON.DAT']); print('HALCYON.DAT %.2f MB, films %.0f s' % (len(o) / 1e6, sum(c for _, c in cine.clips()) / 25))
if __name__ == '__main__': main()
