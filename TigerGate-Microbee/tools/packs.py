"""packs.py - everything the game loads: pictures, fighters, stages, tunes.

An asset is unpacked in pieces of at most 8K: (length, packed bytes) ..., 0.  Assets never cross a 32K block.

Block W (a stage):          0000 the middle layer's characters, kinds, colours: 3 x 14 rows x 128
  1500 the far layer's: 3 x 11 rows x 64, 1D80 its main colours       2040 the floor: 16 phases x 240 characters       2F40 the moving tiles
Block T (its tiles):        0000 banks 0-11, 2000.. see TILES
A kind is the PCG bank at phase 0 of the layer: far 0 or 2 (two phases), middle 4 or 8 (four)."""
import math
import numpy as np
import stages, scenes, fighters as F, font
from cellart import encode, phases, quantise
from lz import pack
from pal import *

FOES = ['keeper', 'guard', 'monk', 'scout', 'oni', 'kuro']
CHUNK = 8192


def asset(raw):
    out = bytearray()
    for i in range(0, len(raw), CHUNK): c = raw[i:i + CHUNK]; out += len(c).to_bytes(2, 'little') + pack(c)
    return bytes(out + b'\0\0')


# ---------------------------------------------------------------- pictures: n, n x 8 bytes, 1080 characters, banks, colours
def picture(enc):
    b, p, i, _ = enc; t = {bytes(8): 0}; m = np.zeros((3, 1080), np.uint8)
    for k in range(1080):
        r, c = divmod(k, 40); n = t.setdefault(bytes(b[r, c]), len(t)); m[:, k] = 0x80 + n % 128, n // 128, p[r, c] << 4 | i[r, c]
    assert len(t) <= 128 * 12
    return len(t).to_bytes(2, 'little') + b''.join(t) + m.tobytes()


# ---------------------------------------------------------------- fighters: 2-byte address a frame; n, then n x (column, row * 40, ink, 8 x ink, 8 x (not the dark parts))
def record(cells, row0=12):
    cells = sorted(cells, key=lambda k: (k[1], k[0])); out = bytearray([len(cells)])
    for cx, cy, col, ink, mask in cells:
        o = (cy + row0) * 40; out += bytes([cx & 255, o & 255, o >> 8, col]) + bytes(ink) + bytes(~(m & ~i) & 255 for m, i in zip(mask, ink))
    return bytes(out)
def frameset(recs):
    a = 2 * len(recs); tab = bytearray(); body = bytearray()
    for r in recs: tab += (a + len(body)).to_bytes(2, 'little'); body += r
    assert a + len(body) <= 32768, a + len(body)
    return bytes(tab + body)


def props():
    """Small things drawn like fighters, after Ren's frames: the boulder, its rubble, its shadow, a blow's spark (two
    sizes), then petals, leaves and embers, each at four heights"""
    from cellart import Cv
    out = []
    def cut(c, ox, row0=0):
        I = np.array(c.I); H = np.array(c.P); fr = np.where(I > 0, I + 16, np.where(H != 255, 1, 0)).astype(np.uint8); out.append((fr, ox, row0))
    def new(w, h): return Cv(w, h)
    c = new(24, 24); c.dp.ellipse([0, 1, 23, 22], fill=1); c.ell(11.5, 11.5, 10.5, 9.5, WHITE); c.line([(5, 8), (10, 11), (9, 17)], 0, 2); c.line([(14, 4), (16, 9), (21, 11)], 0, 2); c.line([(13, 17), (17, 14)], 0); cut(c, 0)
    c = new(24, 24)
    for x, y, r in ((4, 19, 3), (12, 18, 4), (19, 20, 3), (9, 12, 2), (16, 11, 2)): c.dp.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=1); c.ell(x, y, r, r * .8, WHITE)
    cut(c, 0)
    c = new(24, 8); c.ell(11.5, 4, 11, 3, WHITE); c.rect(2, 4, 21, 4, 0); cut(c, 0)
    for r in (7, 11):
        c = new(24, 24)
        for q in (1, 0):
            p = [(11.5 + math.cos(k * math.pi / 8) * (r + 1 if k % 2 == 0 else r * .42) , 11.5 + math.sin(k * math.pi / 8) * (r + 1 if k % 2 == 0 else r * .42)) for k in range(16)]
            if q: c.dp.polygon(p, fill=1)
            else: c.poly(p, YELLOW if r == 7 else WHITE)
        cut(c, 0)
    for col, pts in ((PINK, ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2))), (LIME, ((0, 1), (1, 0), (1, 1), (2, 0), (3, 0), (2, 1))), (YELLOW, ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))):
        for dy in (0, 2, 4, 5):
            c = new(8, 8)
            for x, y in pts: c.px(x, y + dy, col)
            cut(c, 0)
    return out
def prop_cells(fr, shift):
    h, w = fr.shape; z = np.zeros((h, w + 8), np.uint8); z[:, shift:shift + w] = fr; out = []
    for cy in range(h // 8):
        for cx in range(w // 8 + 1):
            b = z[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]; v = b[b >= 16]
            if len(v): out.append((cx, cy, int(np.bincount(v).argmax()) - 16, np.packbits(b >= 16, 1).ravel().tolist(), np.packbits(b > 0, 1).ravel().tolist()))
    return out


def fighters():
    out = {}; names = [p[0] for p in F.POSES]; pr = props()
    for shift in (0, 4):
        r = [record(F.cells(F.frame(F.HERO, n), shift)) for n in names] + [record(F.cells(F.place(F.frame(F.HERO, n), 1), shift)) for n in names[:5]]
        r += [record(prop_cells(fr, shift), 0) for fr, _, _ in pr]
        out['hero%d' % (shift // 4)] = frameset(r)
        for f in FOES: out['%s%d' % (f, shift // 4)] = frameset([record(F.cells(F.place(F.frame(F.STYLES[f], n), 1), shift)) for n in names])
    return out


# ---------------------------------------------------------------- stages
def uniq(rows, w):
    """rows [n, m] -> distinct rows, index, summed weights"""
    u, inv = np.unique(rows, axis=0, return_inverse=True); return u, inv.ravel(), np.bincount(inv.ravel(), w)


def stage(n, log):
    s = stages.STAGES[n](); s.enc = encode(s.far), encode(s.mid, s.back)
    # ---- the far layer
    b, pap, ink, _ = s.enc[0]; P = phases(s.enc[0], 2).reshape(660, 16); u, inv, w = uniq(P, np.ones(660)); t, to = quantise(u, w, 256)
    k = to[inv]; fc = (0x80 + k % 128).reshape(11, 60); fk = (k // 128 * 2).reshape(11, 60); fl = pap << 4 | ink
    farmap = np.zeros((3, 11, 64), np.uint8); farmap[0, :, :60], farmap[1, :, :60], farmap[2, :, :60] = fc, fk, fl
    lit = np.unpackbits(b, axis=2).sum(2); main = np.where((lit > 32) & (ink < 8), ink, pap); farpap = np.zeros((11, 64), np.uint8); farpap[:, :60] = main << 4
    far = np.zeros((4, 128, 8), np.uint8)
    for i in range(len(t)): far[i // 128 * 2 + 0, i % 128], far[i // 128 * 2 + 1, i % 128] = t[i, :8], t[i, 8:]
    e0 = len(u) - len(t)
    # ---- the middle layer; cells the moving things touch first
    b, pap, ink, clr = s.enc[1]; P = phases(s.enc[1], 4).reshape(14, 120, 32); used = clr < 2
    nx = np.concatenate([used[:, 1:], used[:, -1:]], 1); pv = np.concatenate([used[:, :1], used[:, :-1]], 1); show = used | (nx & (np.arange(14)[:, None] < 6))
    nf, period, boxes, drawf = s.moving or (1, 1, [], None); frames = [P]
    touched = np.zeros((14, 120), bool)
    for x, y, bw, bh in boxes: touched[y:y + bh, max(0, x - 1):x + bw] = True
    for f in range(1, nf):
        drawf(s.mid, f); frames.append(phases(encode(s.mid, s.back), 4).reshape(14, 120, 32))
    M = np.concatenate([np.concatenate([fr[touched] for fr in frames], 1)]) if touched.any() else np.zeros((0, 32), np.uint8)
    moving = np.zeros((0, nf * 32), np.uint8)
    if len(M):
        static = (M.reshape(-1, nf, 32) == M.reshape(-1, nf, 32)[:, :1]).all((1, 2)); idx = np.argwhere(touched)[static]; touched[idx[:, 0], idx[:, 1]] = False
        M = M[~static]; moving, minv = np.unique(M, axis=0, return_inverse=True); minv = minv.ravel()
        if len(moving) > 24: moving, to = quantise(moving, np.bincount(minv), 24); minv = to[minv]
    na = len(moving); mc = np.zeros((14, 120), np.uint8); mk = np.zeros((14, 120), np.uint8)
    # group B (kind 8): the moving tiles, then the solid rows' tiles; what is left over and group A (kind 4): the rest
    wgt = np.ones((14, 120)); bot = np.zeros((14, 120), bool); bot[6:] = True
    q = bot & ~touched; u, inv, w = uniq(P[q], wgt[q]); tb, to = quantise(u, w, 128 - na); mc[q] = 0x80 + na + to[inv]; mk[q] = 8; e1 = len(u) - len(tb)
    if na: mc[touched] = 0x80 + minv; mk[touched] = 8
    q = ~bot & ~touched & show; u, inv, w = uniq(P[q], wgt[q]); room = 128 - na - len(tb); tt, to = quantise(u, w, 128 + room); e2 = len(u) - len(tt)
    k = to[inv]; mc[q] = np.where(k < 128, 0x80 + k, 0x80 + na + len(tb) + k - 128); mk[q] = np.where(k < 128, 4, 8)
    mid = np.zeros((8, 128, 8), np.uint8)
    for i in range(len(tt)):
        g, j = (0, i) if i < 128 else (4, na + len(tb) + i - 128); mid[g:g + 4, j] = tt[i].reshape(4, 8)
    for i in range(len(tb)): mid[4:8, na + i] = tb[i].reshape(4, 8)
    for i in range(na): mid[4:8, i] = moving[i, :32].reshape(4, 8)
    ml = np.where(clr == 0, pap << 4 | ink, np.where(clr == 1, 0x80 | ink, 0)).astype(np.uint8)
    # a cell that is empty itself but shows a neighbour's edge while the layer moves: that one's ink
    for r, c in np.argwhere(show & ~used): ml[r, c] = 0x80 | (ink[r, min(119, c + 1) if nx[r, c] else c - 1] & 15)
    midmap = np.zeros((3, 14, 128), np.uint8); midmap[0, :, :120], midmap[1, :, :120], midmap[2, :, :120] = mc, mk, ml
    # ---- the floor: 128 characters for its first rows, 64 for the rest (with the letters)
    fb = np.packbits(s.floor, 2).reshape(16, 6, 8, 40).transpose(0, 1, 3, 2); fm = np.zeros((16, 6, 40), np.uint8); fb0 = np.zeros((2, 128, 8), np.uint8); wp = np.where(np.arange(16) % 4 == 0, 6., 1.)
    best = None
    for split in (3, 4):
        er = 0; parts = []
        for g, (a, z, room) in enumerate(((0, split, 128), (split, 6, 64))):
            v = fb[:, a:z].reshape(-1, 8); u, inv, w = uniq(v, np.repeat(wp, (z - a) * 40)); t, to = quantise(u, w, room); er += (np.unpackbits(t[to[inv]] ^ v, axis=1).sum(1) * np.repeat(wp, (z - a) * 40)).sum(); parts.append((a, z, t, to[inv]))
        if best is None or er < best[0]: best = (er, split, parts)
    er, split, parts = best
    for g, (a, z, t, k) in enumerate(parts): fm[:, a:z] = 0x80 + k.reshape(16, z - a, 40); fb0[g, :len(t)] = t
    mv = moving.reshape(na, nf, 4, 8).transpose(1, 2, 0, 3).tobytes()
    assert 5376 + 2112 + 64 == 0x1D80 and 0x1D80 + 704 == 0x2040
    W = midmap.tobytes() + farmap.tobytes() + bytes(64) + farpap.tobytes() + fm.tobytes() + mv; assert len(W) <= 0x4000
    T = far.tobytes() + mid.tobytes() + fb0[0].tobytes() + fb0[1, :64].tobytes()
    log('stage %d: merged far %d, middle %d + %d, moving %d x %d, floor error %.1f%%, W %d' % (n + 1, e0, e1, e2, na, nf, er / (16 * 240 * 64 * 2.25) * 100, len(W)))
    return W, T, dict(na=na, nf=nf, period=period, split=split, fcol=s.fpap << 4 | s.fink, part=s.particles)


# ---------------------------------------------------------------- tunes, from the VZ300 game's melodies
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def num(n): return NOTE[n[:-1]] + 12 * (int(n[-1]) - 1) + 1       # 1 = C1
CHORDS = {'Am': ('A2', ['A3', 'C4', 'E4']), 'F': ('F2', ['F3', 'A3', 'C4']), 'E': ('E2', ['E3', 'G#3', 'B3']),
          'Dm': ('D2', ['D3', 'F3', 'A3']), 'C': ('C3', ['C4', 'E4', 'G4']), 'G': ('G2', ['G3', 'B3', 'D4'])}
TITLE_MEL = [('A4',1),('C5',1),('E5',2),('F5',1),('E5',1),('C5',2),('B4',1),('C5',1),('E5',1),('C5',1),('B4',2),('A4',2),
 ('A4',1),('C5',1),('E5',2),('F5',1),('E5',1),('A5',2),('F5',1),('E5',1),('C5',1),('B4',1),('A4',3),(None,1),
 ('E5',1),('E5',1),('F5',1),('E5',1),('C5',2),('B4',2),('C5',1),('B4',1),('A4',1),('F4',1),('E4',2),(None,2),
 ('A4',1),('B4',1),('C5',1),('E5',1),('F5',2),('E5',2),('C5',1),('B4',1),('A4',4)]
END_MEL = [('E4',1),('A4',1),('B4',1),('C5',2),('B4',1),('A4',1),('E5',3),(None,1),
 ('F5',1),('E5',1),('C5',1),('B4',1),('A4',2),('C5',2),('B4',4),(None,1),
 ('A4',1),('C5',1),('E5',1),('A5',2),('G5',1),('F5',1),('E5',2),('C5',1),('E5',1),('F5',2),('E5',2),
 ('C5',1),('B4',1),('A4',1),('B4',1),('C5',2),('E5',2),('A5',6)]


def harmonise(mel, bar):
    t = 0; bars = {}
    for n, b in mel:
        if n: bars.setdefault(int(t // bar), []).append((NOTE[n[:-1]], b))
        t += b
    out = []
    for k in range(int(math.ceil(t / bar))):
        sc = {c: sum(b for p, b in bars.get(k, []) if p in {NOTE[x[:-1]] for x in CHORDS[c][1]}) for c in ('Am', 'F', 'E', 'C', 'Dm', 'G')}; out.append(max(sc, key=sc.get))
    return out


def stream(ev, inst, fields, loop, name):
    """[(note or None, beats)] -> bytes for audio.asm"""
    out = ['$%02X' % (0x80 + inst)]; last = None
    for n, b in ev:
        d = round(b * fields)
        while d:
            k = min(d, 255)
            if k != last: out.append('$%02X' % (0x5F + k) if k <= 32 else '$91,%d' % k); last = k
            out.append(str(num(n) if n else 0)); d -= k; n = n if False else None
    return '%s:\n db %s\n' % (name, ','.join(out)) + (' db $FE\n dw %s\n' % name if loop else ' db $FF\n')


def tune(name, mel, fields, bar=4, chords=None, loop=False, lead=0):
    chords = chords or harmonise(mel, bar); total = sum(b for _, b in mel); bass, harm = [], []
    for k, c in enumerate(chords):
        root, tones = CHORDS[c]; up = root[:-1] + str(int(root[-1]) + 1)
        for o in range(bar):
            if k * bar + o >= total: break
            bass.append(((root, up, root, tones[2][:-1] + str(int(tones[2][-1]) - 1))[o % 4], 1)); harm.append((tones[(0, 1, 2, 1)[o % 4]], 1))
    return '%s:\n dw %s_l,%s_b,%s_h\n' % (name, name, name, name) + stream(mel, lead, fields, loop, name + '_l') + stream(bass, 1, fields, loop, name + '_b') + stream(harm, 14, fields, loop, name + '_h')


BL = [None, 'A4', 'B4', 'C5', 'E5', 'F5', 'A5', 'E4', 'F4']
STAGE_MUS = [[1,0,0,4,0,3,0,0,1,0,2,0,0,0,7,0], [4,0,5,4,0,0,3,0,2,0,0,1,0,0,7,0], [7,0,0,0,1,0,0,0,7,0,0,0,3,0,2,0],
             [1,0,2,0,4,0,2,0,1,0,2,0,7,0,8,0], [7,0,0,7,0,0,1,0,7,0,0,7,0,0,2,0], [1,0,0,7,0,0,1,0,3,0,0,2,0,0,7,0]]


def music():
    m = tune('mus_title', TITLE_MEL, 7.5, loop=True) + tune('mus_end', END_MEL, 8.5, loop=True)
    m += tune('mus_stage', [('E4',1),('A4',1),('E5',1),('A5',3)], 6, 6, ['Am']) + tune('mus_win', [('A4',1),('C5',1),('E5',1),('A5',2)], 5.5, 5, ['Am'], lead=10)
    m += tune('mus_clear', [('A4',1),('B4',1),('C5',1),('E5',1),('F5',1),('E5',1),('A5',3)], 6.5, 4, ['Am','F','Am'], lead=10)
    m += tune('mus_lose', [('E4',1),('C4',1),('B3',1),('A3',3)], 10, 3, ['E','Am'])
    for n, q in enumerate(STAGE_MUS, 1):            # in play: slow single notes, as on the VZ300
        ev = []
        for k in q:
            if k: ev.append([BL[k], 1])
            else: ev[-1][1] += 1
        m += 'mus_play%d:\n dw mus_play%d_l,mus_none,mus_none\n' % (n, n) + stream([tuple(e) for e in ev], 14, 24, True, 'mus_play%d_l' % n)
    m += 'mus_none:\n db $FF\nnote_steps:\n dw ' + ','.join(str(min(32767, round(32.703 * 2 ** (k / 12) * 65536 * 214 / 3375000))) for k in range(95)) + '\n'
    return m


# ---------------------------------------------------------------- the letters: characters 64-127 of bank 13, ASCII 32-95
def letters():
    f = bytearray(font.font()[32 * 8:96 * 8])
    def g(ch, rows): f[(ord(ch) - 32) * 8:(ord(ch) - 32) * 8 + 8] = bytes(int(r.replace('#', '1').replace('.', '0'), 2) for r in rows.split())
    g('#', '.######. .######. .######. .######. .######. .######. .######. ........')       # a point of health
    g('$', '.######. .#....#. .#....#. .#....#. .#....#. .#....#. .######. ........')       # one lost
    g('&', '######## ........ ######## ######## ######## ######## ........ ########')       # a border
    g('%', '...##... ..####.. .######. ######## ######## .######. ..####.. ...##...')
    g('_', '........ ........ ........ ######## ######## ........ ........ ........')
    return bytes(f)


def everything(log=print):
    A = []; info = []
    for n, f in scenes.PICTURES: A.append(('PIC_' + n.upper(), picture(scenes.picture(f))))
    fr = fighters()
    for n in ['hero'] + FOES:
        for p in '01': A.append(('FIG_%s%s' % (n.upper(), p), fr[n + p]))
    log('fighters: ' + ', '.join('%s %d' % (n, len(fr[n + '0'])) for n in ['hero'] + FOES))
    for n in range(6):
        W, T, i = stage(n, log); A += [('STG_W%d' % (n + 1), W), ('STG_T%d' % (n + 1), T)]; info.append(i)
    out = bytearray(); ent = []
    for n, raw in A:
        d = asset(raw)
        if len(out) % 32768 + len(d) > 32768: out += bytes(-len(out) % 32768)
        ent.append((n, len(out) // 32768, len(out) % 32768, len(raw), len(d))); out += d
    log('%d assets, %dK packed from %dK' % (len(A), len(out) // 1024, sum(len(r) for _, r in A) // 1024))
    return dict(store=bytes(out + bytes(-len(out) % 8192)), ent=ent, info=info, font=letters(), music=music())


if __name__ == '__main__': everything()
