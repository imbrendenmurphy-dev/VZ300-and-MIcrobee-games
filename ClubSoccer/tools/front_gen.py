"""Data for the front end (src/front.asm, in the BennVenn's second 10K bank): the title and
team-select backgrounds, the title's runner and tune, team names and kits.  Writes src/front_data.inc and
build/title.png, build/select.png (previews of the backgrounds).

Pictures are MODE(1) 128 x 64, 2 bits a pixel, left pixel in bits 7-6, 32 bytes a row.
"""
import math
from pathlib import Path

from gen import FONT, FONT_ORDER, TEAMS, db, font_code
from front_art import RUNNER, title_art, crest, CW, CH, pose, POSE_ORDER, PW, PH

ROOT = Path(__file__).resolve().parent.parent
PAL0 = [(34, 199, 34), (239, 239, 62), (43, 43, 221), (214, 34, 61)]       # colour set 0


class Pic:
    def __init__(self, c=0):
        self.p = [[c] * 128 for _ in range(64)]

    def ps(self, x, y, c):
        if 0 <= x < 128 and 0 <= y < 64:
            self.p[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.ps(xx, yy, c)

    def text(self, s, x, y, c, scale=1):
        for ch in s:
            g = FONT[ch]
            for r in range(5):
                for k in range(3):
                    if g[r * 3 + k] == "1":
                        self.rect(x + k * scale, y + r * scale, scale, scale, c)
            x += 4 * scale

    def bytes(self):
        out = bytearray()
        for row in self.p:
            for i in range(0, 128, 4):
                out.append((row[i] << 6) | (row[i + 1] << 4) | (row[i + 2] << 2) | row[i + 3])
        return bytes(out)

    def png(self, name, pal):
        try:
            from PIL import Image
        except ImportError:
            return
        im = Image.new("RGB", (256, 192))
        px = im.load()
        for y in range(192):
            for x in range(256):
                px[x, y] = pal[self.p[y // 3][x // 2]]
        im.save(ROOT / "build" / name)


def width(s, scale=1):
    return len(s) * 4 * scale - scale


def title():
    t = Pic(0)
    title_art(t)
    t.text("PRESS FIRE", 44, 58, 1)
    return t


# ---------------------------------------------------------------- the title's tune
# One step is 8 fields.  Melody: a note, '.' holds it, '-' is a rest, 'K' a clap, 'W' the whistle.
TUNE = [                                       # (a bar of melody, its chord)
    ("W - W - W . . -", " "),
    ("C5 C5 - G4 C5 . E5 .", "C"),
    ("F5 . E5 D5 C5 . A4 .", "F"),
    ("B4 B4 - D5 G5 . F5 .", "G"),
    ("E5 . K - K K K -", "C"),
    ("A5 . G5 F5 E5 . D5 .", "F"),
    ("D5 B4 - G4 B4 . D5 .", "G"),
    ("C5 . G4 . C5 . . -", "C"),
    ("W - W - W . . .", " "),
]
CHORDS = {"C": ("C3", "C4", "E4", "G4"), "F": ("F3", "C4", "F4", "A4"), "G": ("G3", "B3", "D4", "G4")}
SAMPLE = 228 * 312 * 49.86 / 180 * .972        # the player's samples a second (180 T-states each, less
                                               #  what it misses between fields: measured)


def inc_of(hz):
    return round(hz * 65536 / SAMPLE)


def note(n):
    semi = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[n[0]] + 12 * (int(n[1]) - 4) - 9
    return inc_of(440 * 2 ** (semi / 12))


def tune():
    """Steps: 0 hold, 1 rest, 2 clap, 3 whistle, 4+ a note; $FF the end.  A chord (or 0) a bar."""
    notes = sorted({n for bar, _ in TUNE for n in bar.split() if len(n) == 2}, key=note)
    code = {".": 0, "-": 1, "K": 2, "W": 3, **{n: 4 + i for i, n in enumerate(notes)}}
    steps = [code[n] for bar, _ in TUNE for n in bar.split()]
    assert len(steps) == 8 * len(TUNE)
    ch = sorted(CHORDS)
    dw = lambda v: "        dw " + ",".join(map(str, v)) + "\n"
    return ["tune:\n", db(steps + [255], 8), "tune_ch:\n", db([0 if c == " " else 1 + ch.index(c) for _, c in TUNE], 16),
            "tune_n:\n", dw([note(n) for n in notes]),
            "chords:                          ; bass, then three notes\n"] + [dw([note(n) for n in CHORDS[c]]) for c in ch] + [
            f"WH1 equ {inc_of(2950)}\nWH2 equ {inc_of(2600)}\nWH3 equ {inc_of(3080)}\n"]


def runner():
    """The title's player: 3 frames of 14 rows x 4 bytes (a pixel clear on his left)."""
    out = []
    for f in RUNNER:
        for row in f:
            q = ([0] + [{".": 0, "y": 1, "r": 3, "b": 2}[c] for c in row] + [0] * 4)[:16]
            out += [(q[k] << 6) | (q[k + 1] << 4) | (q[k + 2] << 2) | q[k + 3] for k in range(0, 16, 4)]
    return out


def select():
    """Colour set 0: 0 green, 1 yellow, 2 blue, 3 red."""
    s = Pic(0)
    s.rect(10, 8, 108, 1, 1)
    s.rect(0, 56, 128, 8, 0)
    return s


def rle(b):
    """$00-$7F: n+1 bytes follow; $80-$FE: n-126 copies of the next byte; $FF: the end."""
    out, lit, i = [], [], 0

    def flush():
        while lit:
            n = min(len(lit), 128)
            out.append(n - 1)
            out.extend(lit[:n])
            del lit[:n]
    while i < len(b):
        j = i
        while j < len(b) and b[j] == b[i] and j - i < 128:
            j += 1
        if j - i >= 3:
            flush()
            out += [0x7E + j - i, b[i]]
            i = j
        else:
            lit.append(b[i])
            i += 1
    flush()
    return out + [0xFF]


def main():
    t, s = title(), select()
    t.png("title.png", PAL0)
    s.png("select.png", PAL0)
    inc = ["; generated by tools/front_gen.py - do not edit\n",
           f"NTEAMS  equ {len(TEAMS)}\n",
           "title_bg:                        ; (packed: see rle)\n", db(rle(t.bytes()), 32),
           "select_bg:\n", db(rle(s.bytes()), 32),
           "run_spr:\n", db(runner(), 28)] + tune()
    inc.append("team_names:                      ; 10 glyph codes each\n")
    for name, *_ in TEAMS:
        inc.append(db([font_code(c) for c in name.center(10)], 10))
    inc.append("team_codes:                      ; 3 glyph codes each\n")
    for _, code, *_ in TEAMS:
        inc.append(db([font_code(c) for c in code], 3))
    inc.append("team_kits:                       ; head, shirt, shorts\n")
    for _, _, h, b, l in TEAMS:
        inc.append(db([h, b, l], 3))
    inc.append(f"crests:                          ; {CW} x {CH}, 2 bits a pixel\n")
    for i, (_, code, h, b, l) in enumerate(TEAMS):
        g, _ = crest(i, b, l, h, code, FONT)
        out = []
        for row in g:
            for k in range(0, CW, 4):
                out.append((row[k] << 6) | (row[k + 1] << 4) | (row[k + 2] << 2) | row[k + 3])
        inc.append(db(out, CW // 4))
    inc.append(f"poses:                           ; {PW} x {PH}, a role a nibble\n")
    for n in POSE_ORDER:
        g = pose(n)
        inc.append(db([(row[k] << 4) | row[k + 1] for row in g for k in range(0, PW, 2)], PW // 2))
    strings = {"s_choose": "CHOOSE YOUR TEAM", "s_fire": "FIRE TO KICK OFF", "s_vs": "VS",
               "s_you": "YOU", "s_cpu": "CPU", "s_demo": "DEMO",
               "s_full": "FULL TIME", "s_shots": "SHOTS ", "s_p1": "P1", "s_p2": "P2",
               "s_opt": "OPTIONS", "s_match": "MATCH", "s_skill": "SKILL", "s_sound": "SOUND",
               "s_m0": "4 MINUTES", "s_m1": "6 MINUTES", "s_m2": "10 MINUTES",
               "s_k0": "EASY", "s_k1": "NORMAL", "s_k2": "HARD", "s_s0": "ON", "s_s1": "OFF",
               "s_oh": "Q A PICK   O P CHANGE   FIRE OK"}
    hints = {"s_h1": "O P TEAM   Q A RIVAL", "s_h2": "M OR STICK 2 FOR 2 PLAYERS",
             "s_h3": "O P AND J L FOR TEAMS", "s_h4": "M TO PLAY THE COMPUTER",
             "s_h5": "RETURN FOR OPTIONS"}
    for label, text in hints.items():
        inc.append(f"{label}:  db {(128 - width(text)) // 2},{','.join(str(font_code(c)) for c in text)},$FF\n")
    for label, text in strings.items():
        inc.append(f"{label}:  db {','.join(str(font_code(c)) for c in text)},$FF\n")
    inc.append("bounce:\n" + db([round(abs(math.sin(i * math.pi / 16)) * 7) for i in range(32)], 32))
    inc.append("bounce8:                         ; the title's ball, a beat\n" +
               db([round(math.sin(i * math.pi / 8) * 10) for i in range(8)], 8))
    (ROOT / "src" / "front_data.inc").write_text("".join(inc))


if __name__ == "__main__":
    main()
