#!/usr/bin/env python3
"""Z-AXIS graphics: sprites (pre-shifted, masked), the 3x5 font and the title picture.
Writes build/gen/gfx.asm and build/gen/title.asm"""
import os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, 'build', 'gen')
os.makedirs(GEN, exist_ok=True)
G, Y, B, R = 0, 1, 2, 3
CM = {'g': G, 'y': Y, 'b': B, 'r': R}

SPRITES = {}
ZONE = []          # sprites that come with a zone's file (loaded to ZSPR), not resident

def spr(name, art, zone=False):
    rows = [r for r in art.strip('\n').split('\n')]
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, '.') for r in rows]
    SPRITES[name] = rows
    if zone:
        ZONE.append(name)

# --- the player's ship: the Kestrel, nose to the far end (up-right)
spr('ship', """
...........bbb
.........bbyyb
..bb...bbyyrb.
.byybbbyyyrb..
byrrryyyybb...
.byyyyrrb.....
..brrbbb......
...bb.........
""")
spr('ship2', """
...........bbb
.........bbyrb
..bb...bbyyrb.
.byrbbbyyyrb..
byrrryyyybb...
.byyrrrrb.....
..byybbb......
...bb.........
""")
spr('shadow', """
.......bbb
...bbbbbb.
.bbbbbb...
bbb.......
""")
spr('shot', """
....bbr
..bbyrb
bbyyb..
.bb....
""")
spr('shell', """
ry
yr
""")
spr('gun', """
...bbb...
..brrrb..
.brryyrb.
bbyrryrrb
byybbbbyb
.bgggggb.
..bbbbb..
""")
spr('fuel', """
.bbbb.
byyyyb
brrrrb
byyyyb
brrrrb
byyyyb
brrrrb
.bbbb.
""")
spr('dish0', """
r......
yr.....
yyr....
.yyrr..
..yr...
..gg...
.gggg..
""")
spr('dish1', """
...r...
..yyr..
.yyyyr.
..yyr..
...r...
..gg...
.gggg..
""")
spr('dish2', """
......r
.....ry
....ryy
..rryy.
...ry..
...gg..
..gggg.
""")
spr('silo', """
.r.
yyy
yry
yry
yyy
r.r
""")
spr('flame', """
yry
.y.
""")
spr('fighter', """
r.........
yrr.......
.yyyyyrr..
yyyybyyyyr
..yyyyrr..
.yrr......
r.........
""")
spr('mine0', """
..y...
.rrr.y
yrrrry
.rrrr.
y.rr..
...y..
""")
spr('mine1', """
...y..
y.rrr.
.rrrry
yrrrr.
.rrr.y
..y...
""")
spr('sat', """
yyyy....yyyy
ygyg.rr.ygyg
yyyyrrrryyyy
ygyg.rr.ygyg
yyyy....yyyy
""")
spr('post', """
yy
rr
yy
rr
yy
""")
spr('boom0', """
...y..
.y.r.y
..ryr.
.rryrr
..ryr.
.y.r.y
""")
spr('boom1', """
y..r..y.
.r.y.r..
..yry..r
ryyyyyr.
..ryry..
.r.y..r.
y..r...y
""")
spr('boom2', """
r...g...r
..g...g..
g.......g
....r....
g.......g
..g...g..
r...g...r
""")
spr('life', """
...yr
.yyy.
yyr..
""")
# the Warden: a floating fortress head with a core
spr('warden', """
......rrrrrrrrrr......
....rryyyyyyyyyyrr....
...ryyrrrrrrrrrryyr...
..ryyr..........ryyr..
.ryyr.rrrr..rrrr.ryyr.
.ryr.ryyyyrryyyyr.ryr.
ryyr.ryggyrryggyr.ryyr
ryr..ryggyrryggyr..ryr
ryr...rrrr..rrrr...ryr
ryyr......rr......ryyr
.ryyrrr..ryyr..rrryyr.
..ryyyyrryyyyrryyyyr..
...rrryyyy..yyyyrrr...
.....rrryyyyyyrrr.....
...g...rrrrrrrr...g...
..gyg..........gyg....
...g............g.....
""", zone=True)
spr('core0', """
.yy.
yrry
yrry
.yy.
""", zone=True)
spr('core1', """
.rr.
ryyr
ryyr
.rr.
""", zone=True)
spr('wshot', """
.yr.
yrry
.ry.
""", zone=True)

# --- zone enemies and fittings (each zone's file carries the ones it uses)
# the crawler: a tracked turret that patrols across the hull
spr('tank0', """
....bbbb...
...byyyyb..
..byrrrybbb
..byyyyyrrb
.bbbbbbbbb.
byrrrrrrryb
bygbgbgbgyb
.bbbbbbbbb.
""", zone=True)
spr('tank1', """
....bbbb...
...byyyyb..
..byrrrybbb
..byyyyyrrb
.bbbbbbbbb.
byrrrrrrryb
byg.gbgbgyb
.bbbbbbbbb.
""".replace('byg.gbgbgyb', 'bybgbgbgbyb'), zone=True)
# the hunter: a drone that turns to the ship and comes for it
spr('hunter0', """
r.......r
yr.bbb.ry
.yrbyyrr.
..ryggyr.
.yrbyyrr.
yr.bbb.ry
r.......r
""", zone=True)
spr('hunter1', """
.r.....r.
.yr...ry.
..yrbyr..
..ryyyr..
..yrbyr..
.yr...ry.
.r.....r.
""", zone=True)
# a plasma vent's plume, stacked as it rises
spr('plume0', """
.y..y.
yryyry
.rrrr.
.yrry.
yrryry
.ryyr.
""", zone=True)
spr('plume1', """
y..y..
ryyryy
.rrrr.
yrryr.
.ryyry
.yrry.
""", zone=True)
spr('vent', """
.bbbbbb.
bgygygyb
.bbbbbb.
""", zone=True)
# the sentry: an orb that circles its post
spr('orb0', """
..bbb..
.byyrb.
byyrrrb
byrrryb
.brryb.
..bbb..
""", zone=True)
spr('orb1', """
..bbb..
.brryb.
brrryyb
byyyrrb
.byyrb.
..bbb..
""", zone=True)
# the twin cannon: bursts of shells
spr('cannon', """
.......ry.ry
......ry.ry.
...bbbyybyb.
..byyyrrryb.
.byrrryyyrb.
byyyyyyyyyyb
bgrgrgrgrgrb
.bbbbbbbbbb.
""", zone=True)
# the layer: flies ahead of the ship sowing mines
spr('layer', """
.....rrr.....
...rryyyrr...
.rryyrggryyrr
ryyrrrrrrrryy
.rr.yy.yy.rr.
....r...r....
""", zone=True)
# a beacon on a mast: decoration, worth a shot
spr('beacon0', """
.y.
yyy
.y.
.r.
.r.
rrr
""", zone=True)
spr('beacon1', """
.r.
.r.
.r.
.r.
.r.
rrr
""", zone=True)

# the Heart: the dreadnought's reactor core (its glow drawn over the middle)
spr('heart', """
...rrrrrr...
.rryyyyyyrr.
.ryrrrrrryr.
ryr.yyyy.ryr
ryryrrrryryr
ryryryyryryr
ryryryyryryr
ryryrrrryryr
ryr.yyyy.ryr
.ryrrrrrryr.
.rryyyyyyrr.
...rrrrrr...
""", zone=True)
# a plate of the Heart's spinning cage
spr('shield', """
gyyg
yrry
yrry
yrry
yrry
gyyg
""", zone=True)

ORDER = [n for n in SPRITES if n not in ZONE]      # resident, in low RAM
NRES = len(ORDER)
ZSPR = 0xB000                 # the zone's sprites: 2K below $B800 (src/defs.asm)
ZSPR_LEN = 0xB800 - ZSPR

def sprite_ids():
    ids = {n: i for i, n in enumerate(ORDER)}
    for i, n in enumerate(ZONE):
        ids[n] = NRES + i
    return ids

def zone_blob(names):
    """the ZSPR image for a zone that uses these zone sprites: a table of 4 pointers a
    sprite (all zone sprites; ones not carried point at an empty one), their widths and
    heights, then the shifted images"""
    tab = len(ZONE) * 8 + len(ZONE) * 2
    data = bytes([1, 1, 0xFF, 0x00])          # the empty sprite
    ptr = {}
    for n in ZONE:
        if n not in names:
            continue
        ps = []
        for sh in range(4):
            wb, h, d = shifted(SPRITES[n], sh)
            ps.append(ZSPR + tab + len(data))
            data += bytes([wb, h] + d)
        ptr[n] = ps
    out = b''
    for n in ZONE:
        for v in ptr.get(n, [ZSPR + tab] * 4):
            out += bytes([v & 255, v >> 8])
    for n in ZONE:
        out += bytes([len(SPRITES[n][0]), len(SPRITES[n])])
    out += data
    assert len(out) <= ZSPR_LEN, 'zone sprites too big: %d' % len(out)
    return out

def shifted(rows, sh):
    """-> (wb, h, bytes) of (mask, data) pairs, 4 pixels a byte, pixel 0 in bits 7-6"""
    h = len(rows)
    w = len(rows[0])
    wb = (w + sh + 3) // 4
    out = []
    for r in rows:
        line = ['.'] * sh + list(r) + ['.'] * (wb * 4 - w - sh)
        for b in range(wb):
            m = 0
            d = 0
            for p in range(4):
                c = line[b * 4 + p]
                sft = 6 - 2 * p
                if c == '.':
                    m |= 3 << sft
                else:
                    d |= CM[c] << sft
            out += [m, d]
    return wb, h, out

def font():
    """3x5 font, 4 bits a row (pixels in bits 3..1), 5 rows a character, $20-$5F"""
    F = {
        ' ': ['...', '...', '...', '...', '...'],
        '0': ['###', '#.#', '#.#', '#.#', '###'],
        '1': ['.#.', '##.', '.#.', '.#.', '###'],
        '2': ['###', '..#', '###', '#..', '###'],
        '3': ['###', '..#', '.##', '..#', '###'],
        '4': ['#.#', '#.#', '###', '..#', '..#'],
        '5': ['###', '#..', '###', '..#', '###'],
        '6': ['###', '#..', '###', '#.#', '###'],
        '7': ['###', '..#', '.#.', '.#.', '.#.'],
        '8': ['###', '#.#', '###', '#.#', '###'],
        '9': ['###', '#.#', '###', '..#', '###'],
        'A': ['.#.', '#.#', '###', '#.#', '#.#'],
        'B': ['##.', '#.#', '##.', '#.#', '##.'],
        'C': ['.##', '#..', '#..', '#..', '.##'],
        'D': ['##.', '#.#', '#.#', '#.#', '##.'],
        'E': ['###', '#..', '##.', '#..', '###'],
        'F': ['###', '#..', '##.', '#..', '#..'],
        'G': ['.##', '#..', '#.#', '#.#', '.##'],
        'H': ['#.#', '#.#', '###', '#.#', '#.#'],
        'I': ['###', '.#.', '.#.', '.#.', '###'],
        'J': ['..#', '..#', '..#', '#.#', '.#.'],
        'K': ['#.#', '#.#', '##.', '#.#', '#.#'],
        'L': ['#..', '#..', '#..', '#..', '###'],
        'M': ['#.#', '###', '###', '#.#', '#.#'],
        'N': ['##.', '#.#', '#.#', '#.#', '#.#'],
        'O': ['.#.', '#.#', '#.#', '#.#', '.#.'],
        'P': ['##.', '#.#', '##.', '#..', '#..'],
        'Q': ['.#.', '#.#', '#.#', '##.', '.##'],
        'R': ['##.', '#.#', '##.', '#.#', '#.#'],
        'S': ['.##', '#..', '.#.', '..#', '##.'],
        'T': ['###', '.#.', '.#.', '.#.', '.#.'],
        'U': ['#.#', '#.#', '#.#', '#.#', '###'],
        'V': ['#.#', '#.#', '#.#', '#.#', '.#.'],
        'W': ['#.#', '#.#', '###', '###', '#.#'],
        'X': ['#.#', '#.#', '.#.', '#.#', '#.#'],
        'Y': ['#.#', '#.#', '.#.', '.#.', '.#.'],
        'Z': ['###', '..#', '.#.', '#..', '###'],
        '-': ['...', '...', '###', '...', '...'],
        '.': ['...', '...', '...', '...', '.#.'],
        ':': ['...', '.#.', '...', '.#.', '...'],
        '!': ['.#.', '.#.', '.#.', '...', '.#.'],
        '(': ['.#.', '#..', '#..', '#..', '.#.'],
        ')': ['.#.', '..#', '..#', '..#', '.#.'],
        '/': ['..#', '..#', '.#.', '#..', '#..'],
        '?': ['##.', '..#', '.#.', '...', '.#.'],
        "'": ['.#.', '.#.', '...', '...', '...'],
        ',': ['...', '...', '...', '.#.', '#..'],
        '=': ['...', '###', '...', '###', '...'],
        '>': ['#..', '.#.', '..#', '.#.', '#..'],
        '<': ['..#', '.#.', '#..', '.#.', '..#'],
        '@': ['.#.', '###', '###', '.#.', '...'],     # used as a heart / life
        '*': ['#.#', '.#.', '###', '.#.', '#.#'],
    }
    out = []
    for c in range(0x20, 0x60):
        g = F.get(chr(c), F[' '])
        for row in g:
            v = 0
            for i, ch in enumerate(row):
                if ch == '#':
                    v |= 8 >> i
            out.append(v)
    return out

# ---------------------------------------------------------------- title picture
LOGO = {
    'Z': ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
    '-': ['...', '...', '...', '###', '...', '...', '...'],
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
    'I': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'],
    'S': ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
}

def title_picture():
    """128 x 64: the name as solid blocks at the game's own slant, over the
    back of a dreadnought running off into the distance"""
    img = np.full((64, 128), B, dtype=np.uint8)
    rng = np.random.RandomState(3)
    for _ in range(40):
        x, y = rng.randint(0, 128), rng.randint(0, 54)
        img[y, x] = Y if rng.rand() < 0.4 else G
    def put(px, py, col):
        if 0 <= px < 128 and 0 <= py < 64:
            img[py, px] = col
    # the hull: rows 30-53, each row up starts 2 px further right
    for y in range(36, 54):
        k = 53 - y
        x0 = 2 * k - 20
        for lx in range(0, 120):
            x = x0 + lx
            a = k
            if lx < 3 or lx > 116:
                c = Y if (a % 6 == 0 and lx in (1, 118)) else R      # rails, lights
            elif lx in (3, 30, 58, 62, 90, 116):
                c = G                                                 # seams
            elif 58 < lx < 62:
                c = Y if a % 4 < 2 else G                            # the spine
            elif 30 < lx < 58 or 90 < lx < 116:
                c = Y if (a + lx) & 1 else G                         # armour
                if 6 <= a < 12 and 36 <= lx < 52:
                    c = G if a & 1 else Y                            # a vent
            else:
                c = Y
                if a in (0, 12) and lx not in (3, 30, 58, 62, 90, 116):
                    c = G
            put(x, y, c)
        # the flank under the right rail
    for y in range(54, 56):
        for x in range(0, 128):
            k = 53 - y
            put(x, y, R if ((x - 2 * k) // 2) % 4 else Y)
    CW, CH, DEP = 3, 4, 2
    def word_cells(word, x0, y0):
        cells = []
        x = 0
        for ch in word:
            gl = LOGO[ch]
            for r, line in enumerate(gl):
                for c, p in enumerate(line):
                    if p == '#':
                        cells.append((x0 + (x + c) * CW, y0 + r * CH))
            x += len(gl[0]) + 2
        return cells
    cells = word_cells('Z-AXIS', 8, 4)
    for d in range(DEP, 0, -1):
        for (bx, by) in cells:
            for yy in range(CH):
                for xx in range(CW):
                    put(bx + xx + 2 * d, by + yy - d, R if d < DEP else G)
    for (bx, by) in cells:
        for yy in range(CH):
            for xx in range(CW):
                put(bx + xx, by + yy, Y)
    return img

def pack_img(img):
    out = []
    for y in range(img.shape[0]):
        for b in range(32):
            v = 0
            for p in range(4):
                v |= int(img[y, b * 4 + p]) << (6 - 2 * p)
            out.append(v)
    return out

def rle(data):
    """$00-$7F n: n+1 literal bytes follow; $80-$FE: (n-$7F) copies of the next byte; $FF end"""
    out = []
    i = 0
    lit = []
    def flush():
        while lit:
            chunk = lit[:128]
            del lit[:128]
            out.append(len(chunk) - 1)
            out.extend(chunk)
    while i < len(data):
        j = i
        while j < len(data) and data[j] == data[i] and j - i < 127:
            j += 1
        if j - i >= 3:
            flush()
            out.append(0x7F + (j - i))
            out.append(data[i])
            i = j
        else:
            lit.append(data[i])
            i += 1
    flush()
    out.append(0xFF)
    return out

def save_png(img, path, scale=4):
    from PIL import Image
    PAL = np.array([(0x18, 0xE0, 0x18), (0xF0, 0xF0, 0x60), (0x18, 0x18, 0xE8), (0xE8, 0x20, 0x20)], dtype=np.uint8)
    im = Image.fromarray(PAL[img]).resize((img.shape[1] * 2 * scale // 2, img.shape[0] * 3 * scale // 2), Image.NEAREST)
    im.save(path)

def db(lines, data, per=16):
    for i in range(0, len(data), per):
        lines.append('            db ' + ','.join('$%02X' % b for b in data[i:i + per]))

def render_code():
    """the unrolled ring -> screen copy by the stack: 18 bytes, then 12 (columns 0-29;
    30-31 are the altimeter panel).  After the first 9 pops SP is already where the
    second half starts: it is kept in the second half's ld sp."""
    L = ['; generated by tools/gfx.py', 'render_rows:']
    P9 = ['af', 'bc', 'de', 'hl', 'ix', 'iy', 'X', 'bc', 'de', 'hl']
    P6 = ['af', 'bc', 'de', 'hl', 'X', 'bc', 'de']
    for y in range(8, 64):
        L.append('            ld sp,(ROWTAB+%d)' % (2 * y))
        for r in P9:
            L.append('            exx' if r == 'X' else '            pop ' + r)
        L.append('            ld (rr%d+1),sp' % y)
        L.append('            ld sp,VRAM+%d' % (32 * y + 18))
        for r in reversed(P9):
            L.append('            exx' if r == 'X' else '            push ' + r)
        L.append('rr%d:        ld sp,0' % y)
        for r in P6:
            L.append('            exx' if r == 'X' else '            pop ' + r)
        L.append('            ld sp,VRAM+%d' % (32 * y + 30))
        for r in reversed(P6):
            L.append('            exx' if r == 'X' else '            push ' + r)
    L.append('            jp render_done')
    # build_rowtab's fill.  Screen row y (k = 63 - y) shows ring row (scroll + k) & 63
    # from pixel 116 - 2k + cam_x.  Main registers: the even rows (DE = ring offset,
    # B = their bank's high byte $C0 or $E0); the other set: the odd rows.
    L.append('rowtab_fill:')
    L.append('            ld sp,ROWTAB+128')
    for k in range(56):
        if k & 1:
            c = k * 128 + 29 - ((k + 1) >> 1)
        else:
            c = k * 128 + 29 - (k >> 1)
        L.append('            ld hl,$%04X' % c)
        L.append('            add hl,de')
        L.append('            ld a,h')
        L.append('            and $1F')
        L.append('            or b')
        L.append('            ld h,a')
        L.append('            push hl')
        L.append('            exx')
    L.append('            jp rowtab_done')
    return L

def main():
    L = ['; generated by tools/gfx.py - do not edit', '']
    # sprite table: each sprite: 4 pointers (one per shift)
    for name, i in sprite_ids().items():
        L.append('SP_%s equ %d' % (name.upper(), i))
    L.append('NRES equ %d' % NRES)
    L.append('NZSPR equ %d' % len(ZONE))
    L.append('spr_tab:')
    for name in ORDER:
        L.append('            dw %s' % ', '.join('sp_%s_%d' % (name, s) for s in range(4)))
    total = 0
    for name in ORDER:
        rows = SPRITES[name]
        L.append('; %s %dx%d' % (name, len(rows[0]), len(rows)))
        L.append('SPW_%s equ %d' % (name.upper(), len(rows[0])))
        L.append('SPH_%s equ %d' % (name.upper(), len(rows)))
        for s in range(4):
            wb, h, data = shifted(rows, s)
            L.append('sp_%s_%d: db %d,%d' % (name, s, wb, h))
            db(L, data)
            total += len(data) + 2
    L.append('spr_wh:')
    for name in ORDER:
        rows = SPRITES[name]
        L.append('            db %d,%d' % (len(rows[0]), len(rows)))
    import math
    H = ['; generated by tools/gfx.py - do not edit (high RAM: read with upper bank 0 in)']
    H.append('sin_tab:')
    db(H, [int(round(math.sin(i * 2 * math.pi / 64) * 64)) & 255 for i in range(64)])
    H.append('font:')
    db(H, font())
    open(os.path.join(GEN, 'gfx.asm'), 'w').write('\n'.join(L) + '\n')
    open(os.path.join(GEN, 'gfxhi.asm'), 'w').write('\n'.join(H) + '\n')
    open(os.path.join(GEN, 'render.asm'), 'w').write('\n'.join(render_code()) + '\n')
    img = title_picture()
    save_png(img, os.path.join(ROOT, 'build', 'title_pv.png'))
    T = ['; generated by tools/gfx.py', 'title_pic:']
    db(T, rle(pack_img(img)))
    open(os.path.join(GEN, 'title.asm'), 'w').write('\n'.join(T) + '\n')
    print('sprites %d bytes, title %d bytes' % (total, len(rle(pack_img(img)))))

if __name__ == '__main__':
    main()
