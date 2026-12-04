"""build.py - art, rooms, sprites, program and the bootable disk JADEFALL.DS8.

  py tools/build.py            everything (the pictures take about half a minute)
  py tools/build.py --code     the program only, with the data of the last full build
"""
import re, struct, sys, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import painter, terrain, rooms, kitart, critters, title, font
from lz import pack, unpack
from zasm import Asm

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'; BUILD.mkdir(exist_ok=True)
SYSTEM = ROOT / 'resources'
ROOMBLK, SPRBLK, GENBLK = 8, 12, 13
KIT_USED = [n for n in ('idle0 idle1 blink run0 run1 run2 run3 run4 run5 jump fall land climb0 climb1 hang swing swim0 swim1 '
                        'push0 push1 dead0 dead1').split()]
TWOFACED = ('snake', 'croc', 'monkey', 'scorp', 'bird', 'dart')


def port(b): return ((b & 28) << 3) | ((b & 3) ^ 2) | 4


# ---------------------------------------------------------------- rooms
def room_record(R, meta):
    """three packed streams: tiles; the four maps; the room's data"""
    R.encode()
    tiles = {bytes(8): 0}; maps = np.zeros((4, 1152), np.uint8)
    for cy in range(28):
        for cx in range(40):
            i = cy * 40 + cx
            if (cy, cx) in R.anim: code, bank = 0x80 + R.anim[cy, cx], 5
            else:
                n = tiles.setdefault(bytes(R.bits[cy, cx]), len(tiles)); code, bank = 0x80 + n % 128, n // 128
            col = int(R.col[cy, cx])
            maps[0, i], maps[1, i], maps[2, i] = code, bank, col
            maps[3, i] = 0x80 if R.mode[cy, cx] == painter.KEEP else col & 0x70
    assert len(tiles) <= 608, (R.r.id, len(tiles))
    head = struct.pack('<HB', len(tiles), 1 if R.anim else 0) + meta
    out = pack(b''.join(tiles)) + pack(maps.tobytes()) + pack(head)
    return out, len(tiles)


def all_rooms():
    recs = {}; info = []; most = 0
    for path in sorted((ROOT / 'data/world').glob('*.txt')):
        reg = rooms.parse(path)
        for r in reg['rooms']:
            name = r.name.encode(); assert len(name) <= 27
            for o in r.objs:                    # camps, signs, scorpions, snakes stand on the ground under them
                assert o[0] != 'gate' or o[3] == '5'
                if o[0] in ('camp', 'sign', 'scorpion', 'snake'):
                    y = int(o[2]) // 4
                    while r.map[y - 1][int(o[1]) // 4] in '#=4C': y -= 1
                    while r.map[y][int(o[1]) // 4] not in '#=4C': y += 1
                    o[2] = str(y * 4)
            objs = b''.join(rooms.obj_bytes(o, r) for o in r.objs); assert len(r.objs) <= 10
            meta = bytes(r.exits + [reg['id'], r.music, r.flags]) + name.ljust(32, b'\0') \
                + bytes(painter.COLL[c] for row in r.map for c in row) + bytes([len(r.objs)]) + objs.ljust(63, b'\0')
            rec, n = room_record(painter.paint(r, reg['style']), meta)
            recs[r.id] = rec; most = max(most, n); info.append((r.id, r.pos, reg['id']))
    recs[63], _ = room_record(title.paint_title(), bytes(7 + 32 + 448 + 64))
    return recs, info, most


# ---------------------------------------------------------------- sprites
def image_record(f, flip):
    """n, h, 8 x n x (first, last row), h + 7 colours, n columns of h x (mask, ink)"""
    ink = np.array(f['ink'], np.uint8); mask = np.array(f['mask'], np.uint8)
    if flip: ink, mask = ink[:, ::-1], mask[:, ::-1]
    h, w = ink.shape
    n = w // 8 + 1
    z = np.zeros((h, n * 8), np.uint8); I, M = z.copy(), z.copy(); I[:, :w] = ink; M[:, :w] = mask
    ext = bytearray()
    for p in range(8):
        m = np.roll(M, p, 1); m[:, :p] = 0
        for c in range(n):
            rows = np.nonzero(m[:, c * 8:c * 8 + 8].any(1))[0]
            ext += bytes((rows[0], rows[-1])) if len(rows) else b'\xff\xff'
    ib, mb = np.packbits(I, 1), np.packbits(M, 1)
    cols = bytes(v for c in range(n) for y in range(h) for v in (mb[y, c], ib[y, c]))
    return bytes((n, h)) + bytes(ext) + bytes(f['tab']) + cols


def all_sprites():
    recs, ox, cr_r, cr_l, enum, keep = [], [], [], [], [], []
    kit = kitart.frames()
    for i, n in enumerate(KIT_USED):
        enum.append('FR_%s equ %d' % (n.upper(), i))
        for flip in (0, 1): recs.append(image_record(kit[n], flip)); ox.append(0); keep.append(0)
    units = {}
    for ln in (ROOT / 'data/creatures.txt').read_text().splitlines():
        if ln.startswith('frame '): cur = ln.split()[1]
        elif ln and ln[0] in '.rgyb' and cur not in units: units[cur] = len(ln)
    for i, (n, f) in enumerate(critters.frames().items()):
        enum.append('CRF_%s equ %d' % (n.upper(), i))
        cr_r.append(len(recs)); recs.append(image_record(f, 0)); ox.append(f['ox']); keep.append(128 * (n in ('fly0', 'fly1', 'drop')))
        if n.startswith(TWOFACED):
            cr_l.append(len(recs)); recs.append(image_record(f, 1)); ox.append(round(units[n] * 2.5) - f['w'] - f['ox']); keep.append(0)
        else: cr_l.append(cr_r[-1])
    size = sum(16 + r[1] + 7 + 16 * r[0] * (r[1] + 17) for r in recs)
    print('%d images, %dK when shifted' % (len(recs), size // 1024))
    return recs, ox, cr_r, cr_l, enum, keep


def blocks(recs):
    """lay records out in 32K blocks without splitting one -> bytes, [(block, address)]"""
    out = bytearray(); where = []
    for r in recs:
        if len(out) % 32768 + len(r) > 32768: out += bytes(-len(out) % 32768)
        where.append((len(out) // 32768, len(out) % 32768)); out += r
    return out + bytes(-len(out) % 8192), where


def db(name, v, w='db'):
    return '%s:\n' % name + '\n'.join(' %s ' % w + ','.join(str(x) for x in v[i:i + 16]) for i in range(0, len(v), 16))


CAST = [    # frame mask, pictures, x, y, text, colour, text column, row
    (8, 'K:run0', 'K:run3', 24, 32, 'KIT CALLOWAY', 11, 8, 6), (32, 'snake0', 'snake1', 176, 48, 'THE HISSERS', 10, 27, 6),
    (64, 'croc0', 'croc2', 16, 104, 'OLD SMILER', 10, 9, 14), (8, 'bat1', 'bat2', 184, 104, 'ROOST BATS', 13, 27, 14),
    (64, 'monkey0', 'monkey1', 24, 144, 'A CRITIC', 11, 9, 20), (8, 'spider0', 'spider1', 184, 152, 'LONG LEGS', 9, 27, 20),
    (4, 'boulder0', 'boulder1', 28, 184, 'ONE VERY ROUND BOULDER', 7, 9, 26)]


def data():
    recs, info, most = all_rooms()
    ids = sorted(recs); rdat, where = blocks([recs[i] for i in ids]); assert len(rdat) <= (SPRBLK - ROOMBLK) * 32768
    bank = [0] * 64; addr = [0] * 64
    for i, (b, a) in zip(ids, where): bank[i] = port(ROOMBLK + b); addr[i] = a
    print('%d rooms, at most %d tiles, %dK packed' % (len(ids), most, len(rdat) // 1024))
    srecs, ox, cr_r, cr_l, enum, keep = all_sprites()
    sdat = b''.join(pack(r) for r in srecs); sdat += bytes(-len(sdat) % 8192); assert len(sdat) <= 32768
    print('%dK of sprites packed' % (len(sdat) // 1024))
    anim = terrain.anim_frames().tobytes()
    boot = font.font() + anim + recs[63]; boot += bytes(-len(boot) % 128)
    names = {e.split()[0]: int(e.split()[2]) for e in enum}
    def img(p): return names['FR_' + p[2:].upper()] * 2 if p.startswith('K:') else cr_r[names['CRF_' + p.upper()]]
    T = enum + ['NIMG equ %d' % len(srecs), 'NANIM equ %d' % painter.NANIM, 'TITLE_LEN equ %d' % len(recs[63]), 'BOOTRECS equ %d' % (len(boot) // 128),
                'ROOMBANK0 equ %d' % port(ROOMBLK), 'SPRBANK equ %d' % port(SPRBLK), 'GENBLK equ %d' % GENBLK,
                'ROOMRECS equ %d' % (len(rdat) // 128), 'SPRRECS equ %d' % (len(sdat) // 128), 'CASTN equ %d' % len(CAST)]
    T += [db('room_bank', bank), db('room_addr', addr, 'dw'), db('img_ox', [v & 255 for v in ox]), db('img_keep', keep), db('cr_r', cr_r), db('cr_l', cr_l)]
    T.append('cast_tab:'); tx = ['cast_txt:', ' db 11', ' dw $F000+2*40+16', ' db "THE CAST",0']
    for m, a, b, x, y, t, c, col, row in CAST:
        T.append(' db %d,%d,%d,%d,%d' % (m, img(a), img(b), x, y)); tx += [' db %d' % c, ' dw $F000+%d' % (row * 40 + col), ' db "%s",0' % t]
    T += tx + [' db 0']
    region = [0] * 64; pos = [255] * 128
    for i, p, g in info:
        region[i] = g; pos[i * 2], pos[i * 2 + 1] = p
    region[63] = 0
    T += [db('room_region', region), db('room_mappos', pos)]
    return dict(boot=boot, rooms=rdat, spr=sdat, inc='\n'.join(T) + '\n')


def note_steps(period=214):
    f = [32.703 * 2 ** (k / 12) for k in range(95)]
    v = [min(32767, round(x * 65536 * period / 3375000)) for x in f]
    return db('note_steps', v, 'dw')


# ---------------------------------------------------------------- the disk
def disk(files):
    """a bootable DS80 disk: the Premium Plus CP/M system tracks, 4K blocks, 3:1 skew"""
    tracks = (SYSTEM / 'boot_tracks.bin').read_bytes(); assert len(tracks) == 20480
    lg = bytearray([0xE5]) * 819200; blk = 1; ent = 0
    for name, d in files.items():
        for part in range(0, max(1, len(d)), 65536):
            ch = d[part:part + 65536]; n = (len(ch) + 127) // 128; k = (len(ch) + 4095) // 4096
            e = bytearray(32); a, b = name.split('.'); e[1:12] = (a.ljust(8) + b.ljust(3)).encode()
            ext = part // 16384 + (n - 1) // 128; e[12] = ext % 32; e[14] = ext // 32; e[15] = (n - 1) % 128 + 1
            e[16:16 + k] = bytes(range(blk, blk + k))
            o = 20480 + ent * 32; lg[o:o + 32] = e
            o = 20480 + blk * 4096; lg[o:o + len(ch)] = ch; blk += k; ent += 1
    assert blk <= 195 and ent <= 128
    image = bytearray(tracks) + bytearray(819200 - 20480)
    for t in range(20480, 819200, 5120):
        for i, j in enumerate((1, 4, 7, 0, 3, 6, 9, 2, 5, 8)): image[t + j * 512:t + (j + 1) * 512] = lg[t + i * 512:t + (i + 1) * 512]
    return image


def main():
    cache = BUILD / 'data.pickle'
    if '--code' in sys.argv and cache.exists(): D = pickle.loads(cache.read_bytes())
    else: D = data(); cache.write_bytes(pickle.dumps(D))
    (BUILD / 'tables.inc').write_text(D['inc'] + note_steps() + '\n')
    z = Asm(); out = z.assemble(str(ROOT / 'src/main.asm')); s = z.sym
    low = bytes(out.get(i, 0) for i in range(0x100, s['himg']))
    high = bytes(out.get(i, 0) for i in range(s['HORG'], s['hcode_end']))
    com = low + high
    (BUILD / 'JADEFALL.COM').write_bytes(com)
    (BUILD / 'jadefall.sym').write_text('\n'.join('%s EQU 0x%04X' % (k, v) for k, v in z.sym.items() if '.' not in k and 0 <= v < 65536) + '\n')
    files = {'CCP.SYS': (SYSTEM / 'CCP.SYS').read_bytes(), 'JADEFALL.COM': com, 'JADEFALL.BIN': D['boot'], 'ROOMS.DAT': D['rooms'],
             'SPRITES.DAT': D['spr'], 'JFSAVE.DAT': bytes(128)}
    (ROOT / 'release').mkdir(exist_ok=True)
    (ROOT / 'release/JADEFALL.DS8').write_bytes(disk(files))
    print('program %d bytes (low %04X-%04X, variables to %04X, engine %04X-%04X)' % (len(com), 0x100, s['himg'], s['vars_end'], s['HORG'], s['hvars_end']))


if __name__ == '__main__': main()
