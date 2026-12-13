"""Generate the prototype's data: the pitch bitmap, pre-shifted player sprites and tables.

Writes build/pitch.bin (105 rows of 62 bytes, 2 bits a pixel, left pixel in bits 7-6),
src/gen_data.inc (sprites, row tables, formation) and build/pitch.png (a preview).
Colours (MODE(1), CSS 0): 0 green, 1 yellow, 2 blue, 3 red.
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H, PW = 248, 105, 62            # the sideways pitch in VZ pixels, bytes per row
# The logic's world is the vertical pitch in square "iso" units (x across,
# y from the top goal to the bottom one).  On screen it lies on its side:
# VZ x = (iso y - 20) / 2, VZ y = iso x / 4 + 14.  (A VZ pixel is 2 iso wide and 3
# tall, so a quarter lays the pitch flatter than square, as a camera in the stand
# sees it, and leaves room for the crowd.)
SX0, SY0 = 20, 14
CROWD, SIGNS = 10, 7                       # rows of crowd, then of signs, along the far side
NEAR = 6                                   # rows of crowd along the near side
ADS = ["KOALA COLA", "SD 128K", "PIE FLOATER", "CLUB SOCCER", "VZ 300", "MEAT PIES"]


def sx(iy):
    return (iy - SX0) / 2


def sy(ix):
    return ix / 4 + SY0


L, R = round(sx(36)), round(sx(501))       # goal lines (x)
T, B = int(sy(16)), int(sy(334))           # touchlines (y)
MX, MY = round(sx(268.5)), int(sy(175))    # centre spot
GY0, GY1 = int(sy(154)), int(sy(196))      # goal posts

G, Y, BL, RD = 0, 1, 2, 3


def pitch():
    p = [[G] * (PW * 4) for _ in range(H)]

    def ps(x, y, c):
        x, y = round(x), round(y)
        if 0 <= x < W and 0 <= y < H:
            p[y][x] = c

    # mown stripes: sparse blue dots in alternate bands down the pitch
    for x in range(L + 1, R):
        if ((x - L) // 20) & 1:
            for y in range(T + 1, B):
                if y % 3 == 0 and x % 8 == ((y // 3) & 1) * 4:
                    ps(x, y, BL)
    # the crowd: rows of people, a head over a shirt, each row half hiding the one behind


    def crowd(y0, y1):
        for y in range(y0, y1):
            for x in range(W):
                ps(x, y, BL)
            k = (y - y0) // 2
            for i, x in enumerate(range(-(k & 1) * 2, W, 4)):
                who = random.Random(k * 1000 + i + y0)
                if who.random() < 0.06:         # (an empty seat)
                    continue
                shirt = who.choice([RD, RD, Y, BL, RD, BL])
                if (y - y0) & 1 == 0:
                    ps(x + 1, y, Y if shirt != Y else RD)
                else:
                    for dx in range(3):
                        ps(x + dx, y, shirt)
    crowd(0, CROWD)
    crowd(H - NEAR, H)
    # the signs along the far side
    pad = W - sum(4 * len(t) - 1 for t in ADS)
    x = 0
    for i, t in enumerate(ADS):
        w = 4 * len(t) - 1 + pad * (i + 1) // len(ADS) - pad * i // len(ADS)
        for yy in range(CROWD, CROWD + SIGNS):
            for xx in range(x, x + w):
                ps(xx, yy, BL if i & 1 else RD)
        tx = x + (w - 4 * len(t) + 1) // 2
        for ch in t:
            for j, bit in enumerate(FONT[ch]):
                if bit == "1":
                    ps(tx + j % 3, CROWD + 1 + j // 3, Y)
            tx += 4
        x += w
    # lines
    for x in range(L, R + 1):
        ps(x, T, Y); ps(x, B, Y)
    for y in range(T, B + 1):
        ps(L, y, Y); ps(R, y, Y); ps(MX, y, Y)
    for a in range(0, 360, 2):
        ps(MX + 14 * math.cos(math.radians(a)), MY + 7 * math.sin(math.radians(a)), Y)
    ps(MX - 1, MY, Y); ps(MX + 1, MY, Y)
    for gx, s in ((L, 1), (R, -1)):                 # penalty areas, spots, arcs, goals
        y0, y1 = int(sy(88)), int(sy(264))
        for k in range(31):
            ps(gx + s * k, y0, Y); ps(gx + s * k, y1, Y)
        for y in range(y0, y1 + 1):
            ps(gx + s * 30, y, Y)
        y0, y1 = int(sy(136)), int(sy(216))
        for k in range(10):
            ps(gx + s * k, y0, Y); ps(gx + s * k, y1, Y)
        for y in range(y0, y1 + 1):
            ps(gx + s * 9, y, Y)
        px = gx + s * 21
        ps(px, MY, Y); ps(px + s, MY, Y)
        for a in range(0, 360, 2):
            x, y = px + 14 * math.cos(math.radians(a)), MY + 7 * math.sin(math.radians(a))
            if (x - (gx + s * 30)) * s > 0.5:
                ps(x, y, Y)
        for k in range(1, 7):                        # the goal: posts, back bar, net
            x = gx - s * k
            ps(x, GY0, Y); ps(x, GY1, Y)
            for y in range(GY0 + 1, GY1):
                ps(x, y, Y if k == 6 else (BL if (x + y) & 1 else G))
    return p


def pack(row):
    out = bytearray()
    for i in range(0, len(row), 4):
        out.append((row[i] << 6) | (row[i + 1] << 4) | (row[i + 2] << 2) | row[i + 3])
    return out


# People are drawn from 5 x 5 templates, feet at the middle of the bottom row
# (the top left is x-2, y-4).  Roles: h head, b body, l legs, y the ball.  The
# engine builds each kit's pre-shifted, masked copies at start-up.
FRAMES = [
    ["..h..", ".bbb.", "..b..", ".l.l.", ".l.l."],   # 0 standing (facing the screen)
    ["..h..", ".bbb.", "..b..", ".ll..", ".l..."],   # 1 running
    ["..h..", ".bbb.", "..b..", "..ll.", "...l."],   # 2
    [".....", ".....", "h....", ".bbl.", "..bll"],   # pose 1 slide tackle (to the right)
    ["...h.", "..bb.", "..b..", "..l.l", "..l.."],   # 2 kick (to the right)
    ["b.h.b", ".bbb.", "..b..", ".l.l.", ".l.l."],   # 3 celebrating
    ["l....", ".lb..", "..bb.", "...b.", "...h."],   # 4 keeper dives right (down the screen)
    ["...h.", "...b.", "..bb.", ".lb..", "l...."],   # 5 keeper dives left (up the screen)
    ["..h..", "bbbbb", "..b..", ".l.l.", ".l.l."],   # 6 keeper holds it
    ["..y..", ".bhb.", ".bbb.", ".l.l.", ".l.l."],   # 7 throw-in
    ["...h.", "..bb.", "..b..", ".ll..", "l...."],   # 8 header (to the right)
    [".....", ".....", ".....", "hbbb.", "..lll"],   # 9 fallen
    [".....", ".....", "..h..", ".bb..", ".blll"],   # 10 sitting up
    ["..h..", "bbbbb", "..b..", ".l.l.", "l...l"],   # 11 star jump
    ["..h..", "bbbbb", "..b..", ".ll..", ".l..."],   # 12 aeroplane
    ["..h..", "bbbbb", "..b..", "..ll.", "...l."],   # 13
    [".....", "..h..", "bbbbb", "..b..", ".lll."],   # 14 knee slide
    [".....", "..h..", ".bbb.", ".bbb.", ".l.l."],   # 15 head down
    ["..h..", ".bbbb", "..b..", ".l.l.", ".l.l."],   # 16 referee points
    ["..h..", "..bb.", ".bb..", ".l.l.", ".l.l."],   # 19 standing, facing right
    ["...h.", "..bb.", ".bb..", ".l.l.", "l...l"],   # 20 running right
    ["...h.", "..bb.", ".bb..", ".lll.", ".l..."],   # 21
]
# Frames as the game asks for them (0-18 as above, by pose), then the ones
# facing along the pitch: 19-21 right, 22-27 left (the right ones mirrored).
# Each is (template, mirrored).
LOGICAL = [(i, 0) for i in range(22)] + [(19, 1), (20, 1), (21, 1), (3, 1), (4, 1), (10, 1)]
FACE_R = {0: 19, 1: 20, 2: 21}                          # front frame -> facing right
FACE_L = {0: 22, 1: 23, 2: 24, 3: 25, 4: 26, 10: 27}    #  -> facing left
# what each kind of kit is drawn in; anything else falls back
TEAM_F = [0, 1, 2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27]
KEEP_F = [0, 1, 2, 4, 5, 6, 7, 8, 11, 12, 19, 20, 21, 22, 23, 24, 26]
REF_F = [0, 1, 2, 18, 19, 20, 21, 22, 23, 24]
KEEP_FB = {3: 11, 25: 11, 9: 8, 10: 4, 27: 26, 13: 5, 14: 5, 15: 5, 16: 5, 17: 12}
KIT_F = [TEAM_F, TEAM_F, KEEP_F, KEEP_F, REF_F]
ROLE = {".": 0, "h": 1, "b": 2, "l": 3, "y": 4}
KITS = [(Y, RD, RD), (Y, BL, BL), (RD, Y, RD), (BL, Y, BL), (RD, BL, Y)]   # head, body, legs
NKIT = len(KITS)


# Square "iso" units: a VZ pixel is 2 wide and 3 tall.  The Microbee pitch
# (26-406 x 34-590) maps onto ours (16-334 x 36-501) at 0.837.
def iso(x, y):
    return round(16 + (x - 26) * 0.837), round(36 + (y - 34) * 0.837)


# Microbee HOMES: x, y, team (4 = referee), keeper
HOMES_MB = [(216, 580, 0, 1), (75, 495, 0, 0), (163, 485, 0, 0), (269, 485, 0, 0), (357, 495, 0, 0),
            (72, 407, 0, 0), (170, 392, 0, 0), (262, 392, 0, 0), (360, 407, 0, 0), (186, 334, 0, 0),
            (246, 330, 0, 0), (216, 44, 1, 1), (357, 129, 1, 0), (269, 139, 1, 0), (163, 139, 1, 0),
            (75, 129, 1, 0), (360, 217, 1, 0), (262, 232, 1, 0), (170, 232, 1, 0), (72, 217, 1, 0),
            (246, 290, 1, 0), (186, 294, 1, 0), (176, 352, 4, 0)]

FONT = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "K": "101101110101101", "L": "100100100100111", "M": "101111111101101",
    "N": "110101101101101", "O": "010101101101010", "P": "110101110100100", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111", "W": "101101111111101",
    "0": "111101101101111", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110",
    "4": "101101111001001", "5": "111100110001110", "6": "011100111101111", "7": "111001010010010",
    "8": "111101111101111", "9": "111101111001110", "!": "010010010000010", "'": "010010000000000",
    "-": "000000111000000", " ": "000000000000000",
    "V": "101101101101010", "Y": "101101010010010", "Q": "010101101110011", "Z": "111001010100111",
    "X": "101101010101101", "J": "001001001101010", "*": "000101010101000", ".": "000000000000010",
}
FONT_ORDER = " 0123456789-'!ABCDEFGHIKLMNOPRSTUWVYQZXJ*."

# The teams: name, code, head, shirt, shorts.  Two sides need different shirts.
TEAMS = [("KOALA CITY", "KOA", Y, RD, RD), ("BUNYIP UTD", "BUN", Y, BL, BL),
         ("WOMBAT FC", "WOM", RD, Y, BL), ("DINGO TOWN", "DIN", Y, RD, Y),
         ("EMU ROVERS", "EMU", Y, BL, Y), ("GOANNA UTD", "GOA", RD, Y, RD),
         ("MOZZIE FC", "MOZ", Y, RD, BL), ("WALLABY AC", "WAL", Y, BL, RD)]
MSGS = ["", "KICK OFF", "THROW IN", "CORNER", "GOAL KICK", "GOAL!", "HALF TIME", "FULL TIME", "REPLAY"]


def font_code(ch):
    return FONT_ORDER.index(ch)


def pack_pitch(data):
    """Ops: $00-$7F n+1 literal bytes; $80-$BF copy n+1 bytes from a row above;
    $C0-$FF copy n+1 bytes from 8 rows above.  Unpacks until PW * H bytes are out."""
    out, i, n = bytearray(), 0, len(data)

    def run(back):
        k = 0
        while i + k < n and i + k - back >= 0 and k < 64 and data[i + k] == data[i + k - back]:
            k += 1
        return k
    lit = bytearray()

    def flush():
        while lit:
            chunk = lit[:128]
            out.append(len(chunk) - 1)
            out.extend(chunk)
            del lit[:128]
    while i < n:
        a, b = run(PW), run(PW * 8)
        if max(a, b) >= 3:
            flush()
            if a >= b:
                out.append(0x80 + a - 1); i += a
            else:
                out.append(0xC0 + b - 1); i += b
        else:
            lit.append(data[i]); i += 1
    flush()
    return bytes(out)


def db(values, per=16):
    return "".join("        db " + ",".join(str(v) for v in values[i:i + per]) + "\n"
                   for i in range(0, len(values), per))


# The sprite tables, in the twin area: each kit's list of templates to build
# (+$80 mirrored), and where each kit * 32 + frame was built.
def sprite_tables():
    out = ["; generated by tools/gen.py - do not edit\n"]
    addr = {}
    slot = 0
    for k, fl in enumerate(KIT_F):
        for f in fl:
            addr[k, f] = slot
            slot += 1
    assert slot * 80 <= 0x67B0 - 0x4A00, slot
    out.append(f"NSLOT   equ {slot}\n")
    for k, fl in enumerate(KIT_F):
        out.append(f"spr_k{k}:\n" + db([LOGICAL[f][0] + 128 * LOGICAL[f][1] for f in fl] + [255]))
    out.append("spr_klist:\n" + "".join(f"        dw spr_k{k}\n" for k in range(NKIT)))
    out.append("spr_addr:                        ; kit * 32 + frame -> its sprites\n")
    for k, fl in enumerate(KIT_F):
        row = []
        for f in range(32):
            g = f
            if (k, g) not in addr and k in (2, 3):
                g = KEEP_FB.get(g, 0)
            if (k, g) not in addr:
                g = 0
            row.append(f"SPR+{addr[k, g] * 80}")
        out += [f"        dw {','.join(row[i:i + 8])}\n" for i in range(0, 32, 8)]
    return "".join(out)


def main():
    p = pitch()
    data = b"".join(pack(r) for r in p)
    assert len(data) == PW * H
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build" / "pitch.bin").write_bytes(data)
    (ROOT / "build" / "pitch.pak").write_bytes(pack_pitch(data))
    inc = ["; generated by tools/gen.py - do not edit\n",
           f"NKIT    equ {NKIT}\nNFRAME  equ {len(FRAMES)}\n",
           "frame_tpl:                       ; 25 roles a frame\n"]
    for f in FRAMES:
        inc.append(db([ROLE[c] for row in f for c in row], 25))
    inc.append("kit_cols:                        ; per kit: none, head, body, legs, ball\n")
    for h, b, l in KITS:
        inc.append(f"        db 0,{h},{b},{l},{Y}\n")
    inc.append(f"pitch_rows:                      ; y * {PW}\n")
    inc += [f"        dw {y * PW}\n" for y in range(H)]
    inc.append("HOMES:                           ; x, y (iso px), team, keeper\n")
    for x, y, t, k in HOMES_MB:
        ix, iy = iso(x, y)
        inc.append(f"        dw {ix},{iy}\n        db {t},{k}\n")
    inc.append("font:                            ; 5 rows of 3 bits a glyph\n")
    for ch in FONT_ORDER:
        g = FONT[ch]
        inc.append(db([int(g[r * 3:r * 3 + 3], 2) for r in range(5)], 5))
    inc.append("MSGS:                            ; 10 glyph codes each\n")
    for m in MSGS:
        inc.append(db([font_code(c) for c in m.center(10)], 10))
    (ROOT / "src" / "gen_data.inc").write_text("".join(inc))
    (ROOT / "src" / "gen_twin.inc").write_text(sprite_tables())
    # (ix+11): 0 down 1 up 2 right 3 left, 4 + 2 * up + left; the world's down is the screen's right
    (ROOT / "src" / "gen_face.inc").write_text("; generated by tools/gen.py - do not edit\n" + "".join(
        db([m.get(f, f) for f in range(32)], 32) for m in (FACE_R, FACE_L, {}, {}, FACE_R, FACE_R, FACE_L, FACE_L)))
    try:
        from PIL import Image
        pal = [(34, 199, 34), (239, 239, 62), (43, 43, 221), (214, 34, 61)]
        im = Image.new("RGB", (W * 2, H * 3))
        px = im.load()
        for y in range(H):
            for x in range(W):
                for dy in range(3):
                    for dx in range(2):
                        px[x * 2 + dx, y * 3 + dy] = pal[p[y][x]]
        im.save(ROOT / "build" / "pitch.png")
    except ImportError:
        pass
    print("pitch.bin", len(data), "bytes, packed", len(pack_pitch(data)))


if __name__ == "__main__":
    main()
