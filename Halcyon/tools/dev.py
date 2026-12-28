"""The DEV menu (src/dev.asm): where one can jump to, and what one has by then.  -> build/dev.inc
A line: where its label is, then 7 bytes: kind, number, level, x, y, how.   x = 0: the area's own place.  how: 0 low water (state 0), 1 high, 2 as the options say; + 4 it is night; + 8 it is day;  and the place whose boat it is"""
import areas as AR, story as ST, world as WO
W = 22; HOW = 2
START = []; SW = ['CONCH', 'SWORD']; LE = SW + ['GULL', 'LENS']; LI = LE + ['LIT', 'ROD', 'MAP', 'TUPSAID']; PE = LI + ['ASKED', 'HOB', 'NOB']; LT = PE + ['PEN', 'LETTER']; TO = LT + ['TOM', 'STAMP']
LEVELS = [START, SW, LE, LI, PE, LT, TO]                       # then two for each dungeon: before one has its tool, and with it
TOOL = ['HOOK', 'SAIL', 'LANTERN', 'ANCHOR', 'STILL']; NAMES = ['stair', 'pipes', 'works', 'hold', 'kiln']; HOMES = ['tamber', 'whistle', 'gloam', 'perpetua', 'cinder']
for i, t in enumerate(TOOL):
    done = TO + [q for j in range(i) for q in (TOOL[j], 'G%d' % (j + 1), 'M%d' % (j + 1))] + ['HOME', 'HOMETOLD', 'SUN'] * (i > 0); LEVELS += [done, done + [t]]
LM = LEVELS[-1] + ['G5', 'M5']; LEVELS += [LM, LM + ['EBB'], LM + ['EBB', 'G6', 'ENDED']]; M5, EBB, END = len(LEVELS) - 3, len(LEVELS) - 2, len(LEVELS) - 1
AREA, FILM, SEA, LAMP, FISH, OPT, NEW, SOUND = range(8)
def before(i): return 7 + 2 * i
def into(key):
    """how one comes to a room by its door"""
    for a in AR.AREAS:
        for d in a.doors:
            if d[1] == key and d[3] != 3 and not (a.key[:-1] == key[:-1] and a.key[-1] > key[-1]): return (*d[2], d[3])
def room(label, key, lv, how=None): x, y, t = into(key); return label, (AREA, AR.BY[key].no, lv, x, y, t if how is None else how)
def isle(label, key, lv, how=HOW, x=0, y=0): return label, (AREA, AR.BY[key].no, lv, x, y, how)
def pages(films):
    lamp = AR.BY['callow'].painting(1).cells(); import land as L, numpy as np; r, c = np.argwhere(lamp == L.Z['LAMP'])[0]; lx, ly = int(c) * 4 + 6, int(r) * 4 + 14
    nice = dict(stair='DROWNED STAIR', pipes='THE PIPES', works='LAMP WORKS', hold='THE HOLD', kiln='THE KILN')
    P = [('CHAPTERS', [('A NEW GAME', (NEW, 0, 0, 0, 0, 1)), room('THE CAVE', 'cave', 1), isle('LIGHT THE LAMP', 'callow', 2, 5, lx, ly), isle('THE BROTHERS, THE PEN', 'brothers', 4), isle('WAKE OLD TOM', 'tom', 5, 5),
                       isle('THE FIVE MOORINGS', 'tamber', 6, 1), isle('BLOW: THE LONG EBB', 'callow', M5, 1), isle('AFTER THE END', 'callow', END, 1)]),
         ('BOSSES', [room(n, k + '3', before(i) + 1) for i, (k, n) in enumerate(zip(NAMES, ('1 THE BAILIFF', '2 OLD BELLOWS', '3 THE SNUFFER', '4 THE BOSUN', '5 KEEPER OF THE KILN')))] + [room('6 THE LOOSE END', 'cellar2', EBB)])]
    P += [('DUNGEONS, THE WAY IN', [isle(nice[k], HOMES[i], before(i), 1) for i, k in enumerate(NAMES)]), ('DUNGEONS, ROOM 1 AND 2', [room('%s %d' % (nice[k], r), k + str(r), before(i)) for i, k in enumerate(NAMES[:4]) for r in (1, 2)]),
          ('DUNGEONS, THE LAST', [room('THE KILN %d' % r, 'kiln%d' % r, before(4)) for r in (1, 2)] + [room('UNDER CALLOW', 'cellar1', EBB)]), ('THE LONG EBB', [room('ROOM %d OF 6' % r, 'ebb%d' % r, EBB) for r in range(1, 7)])]
    isl = [isle(p[1], p[0], M5) for p in WO.PLACES]; P += [('ISLANDS %d OF 4' % (j // 7 + 1), isl[j:j + 7]) for j in range(0, 25, 7)]
    P += [('AT SEA', [('BY DAY', (SEA, 0, 6, 0, 0, 9)), ('BY NIGHT', (SEA, 0, 6, 0, 0, 5)), ('THE DARK VOYAGE', (SEA, AR.BY['gull'].no, 2, 0, 0, 5)), ('FISHING, BY DAY', (FISH, 0, 6, 0, 0, 9)), ('FISHING, BY NIGHT', (FISH, 0, 6, 0, 0, 5)), ('THE WORLD FROM THE LAMP', (LAMP, 0, M5, 0, 0, 9))][:6])]
    P[-1][1][-1] = ('WORLD FROM THE LAMP', P[-1][1][-1][1])
    F = [n for n in films if n[:2] not in ('d_', 'n_') and n not in ('rope', 'title', 'titlego', 'moorings', 'howto', 'sound0', 'sound1', 'sound2')]; T = dict(open='SETTING OUT', landfall='LANDFALL', whale='THE WHALE', lamp='THE LAMP IS LIT', tom='OLD TOM WAKES', ebb='THE SEA GOES OUT', endtie='ENDING: TIE IT', endgo='ENDING: LET IT GO', **{'moor%d' % i: 'KNOT %d IS TIED' % i for i in range(1, 6)})
    F = [(T[n], (FILM, films.index(n), 0, 0, 0, 1)) for n in F]; P += [('FILMS 1 OF 2', F[:7]), ('FILMS 2 OF 2', F[7:])]
    P += [('OPTIONS', [('NOTHING HURTS', (OPT, 2, 0, 0, 0, 0)), ('ISLANDS BY NIGHT', (OPT, 4, 0, 0, 0, 0)), ('ISLANDS AT LOW WATER', (OPT, 8, 0, 0, 0, 0)), ('SOUND TEST', (SOUND, 0, 0, 0, 0, 0))])]; return P
def place(no): k = AR.AREAS[no].key; k = 'gull' if k == 'cave' else HOMES[NAMES.index(k[:-1])] if k[:-1] in NAMES else 'callow' if k[:-1] in ('ebb', 'cellar') else k; return WO.NO[k]
def inc(films, text):
    P = pages(films); S = {}; st = lambda t: 'DEVS+%d' % S.setdefault(t, sum(len(q) + 1 for q in S)); n = 0; o = 'DEVPAGES equ %d\nDEVREC equ 9\nDEVPAGE:\n' % len(P)
    for t, ls in P: assert 0 < len(ls) <= 8 and all(len(q) <= W for q, _ in ls), t; o += ' dw %s,DEVL+%d\n db %d\n' % (st(t), n * 9, len(ls)); n += len(ls)
    o += 'DEVL:\n' + ''.join(' dw %s\n db %s\n' % (st(l), ','.join(map(str, (*b, place(b[1]) if b[0] in (AREA, SEA) else 0)))) for _, ls in P for l, b in ls) + 'DEVS:\n' + ''.join(' %s,255\n' % text(t, len(t)) for t in S) + 'DEVLEV:\n'
    for fl in LEVELS:
        b = bytearray(15)
        for f in fl: i = ST.FLAGS.index(f); b[i >> 3] |= 1 << (i & 7)
        k = sum(f[0] == 'M' and f[1:].isdigit() for f in fl); o += ' db %s\n' % ','.join(map(str, (*b, 4 + k + ('STAMP' in fl))))
    return o + 'DEVON: %s\nDEVOFF: %s\nDEVFOOT: %s\n' % (text('ON', 2) + ',255', text('OFF', 3) + ',255', text(' Q A M ,  SPACE   RETURN: TITLE', 32))
