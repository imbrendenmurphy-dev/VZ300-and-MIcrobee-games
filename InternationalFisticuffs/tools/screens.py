#!/usr/bin/env python3
"""Full-screen pictures, the logo and the words on them (tools/pack.py puts them in the card file).

  SCREENS  2K pictures: 0 select, 1 map, 2 versus, 3 knock-out, 4 champion, 5 logo (top 27 rows only), 6 controls
  PORT     the portraits, 1K each: fighter*4 + battered + mirrored*2   (56 x 44, 14 bytes a row)
  TEXT     512 bytes a fighter: 16 lines of 32 bytes (see LINES)

  screens.py out.png     contact sheet
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import portraits as P
G, Y, B, R = 0, 1, 2, 3

# nickname, quote, quote, ending page 1, ending page 2 (31 letters a line at most)
WORDS = {
 'FLICK': ('THE GUN SHEARER',
   ("TWO HUNDRED SHEEP BEFORE LUNCH.", "YOU WERE NO TROUBLE AT ALL."), ("STRUTH! YOU GO DOWN EASIER", "THAN A COLD ONE IN JANUARY."),
   ("WITH THE PRIZE MONEY FLICK", "BOUGHT THE STATION, THE PUB", "AND EVERY SHEEP IN BETWEEN."),
   ("THE SHEEP STILL ASK FOR THE", "CHAMPION'S HAIRCUT: SHORT", "BACK AND SIDES.")),
 'DUSTY': ('RODEO QUEEN',
   ("EIGHT SECONDS? HONEY, YOU", "DIDN'T EVEN LAST FOUR."), ("BEST PUT SOME ICE ON THAT.", "THE BIG KIND. FROM A TRUCK."),
   ("DUSTY RODE HOME DOWN MAIN", "STREET WITH THE BELT ON AND", "THE WHOLE TOWN CHEERING."),
   ("SABLE'S BIG TOP IS A RODEO", "NOW. THE CLOWNS GOT TO", "KEEP THEIR JOBS.")),
 'NIKOS': ('BRONZE OF OIA',
   ("THE ANCIENTS CARVED HEROES.", "YOU THEY WOULD LEAVE A ROCK."), ("I HAVE THROWN GOATS FURTHER,", "AND THE GOATS COMPLAINED LESS."),
   ("THEY PUT UP A STATUE OF NIKOS", "ON THE CLIFFS. IT IS TWICE HIS", "SIZE. HE ASKED FOR THREE."),
   ("SHIPS STEER BY IT, AND GULLS", "LAND ON THE HELMET. NIKOS IS", "VERY PATIENT WITH THE GULLS.")),
 'HANA': ('CRANE OF KYOTO',
   ("SNOW FALLS WITHOUT A SOUND.", "YOU MADE QUITE A LOT OF NOISE."), ("YOUR STANCE WAS GOOD.", "THEN THE FIGHT BEGAN."),
   ("HANA CLIMBED BACK UP TO THE", "TEMPLE AND HUNG THE BELT ON", "THE GREAT BRONZE BELL."),
   ("IT RINGS A LITTLE FLAT NOW.", "SHE SAYS IT IS THE FINEST", "SOUND IN ALL JAPAN.")),
 'AMUN': ('SON OF THE SUN',
   ("FOUR THOUSAND YEARS I SLEPT.", "YOU NEARLY SENT ME BACK."), ("I SHALL HAVE YOUR DEFEAT", "PAINTED ON A VERY LARGE WALL."),
   ("AMUN BUILT A NEW PYRAMID WITH", "THE PRIZE MONEY. IT HAS A GYM,", "A POOL AND NO CURSES."),
   ("WELL, ONE CURSE. DO NOT TOUCH", "THE BELT. THE LAST THIEF STILL", "WALKS LIKE AN EGYPTIAN.")),
 'SIGRUN': ('THE STORM MAIDEN',
   ("MY GRANDMOTHER HITS HARDER.", "SHE IS NINETY, AND A GHOST."), ("STAND UP! THE SAGA NEEDS", "ANOTHER VERSE."),
   ("SIGRUN SAILED HOME WITH THE", "BELT ON THE DRAGON'S HEAD AND", "THE NORTHERN LIGHTS ABOVE."),
   ("THE SKALDS SING OF NINE GREAT", "BATTLES. SHE MAKES THEM DO", "THE LOUD PARTS TWICE.")),
 'LUPE': ('LA ESTRELLA',
   ("THE MASK STAYS ON, AMIGO.", "YOUR SHOES DID NOT."), ("HEAR THAT CROWD? OH, YOU", "CANNOT. IT WILL COME BACK."),
   ("LUPE TOOK THE BELT HOME TO", "THE MERCADO, WHERE THE PARTY", "WENT ON FOR NINE DAYS."),
   ("NOBODY HAS EVER SEEN THE FACE", "UNDER THE MASK. THE BAKER", "HAS A THEORY.")),
 'RAVI': ('THE MONSOON',
   ("AFTER THE RAIN, CALM.", "AFTER ME, A LITTLE LIE DOWN."), ("BREATHE IN. BREATHE OUT.", "NOW TRY IT WITHOUT WHEEZING."),
   ("RAVI RODE HOME ON THE LAST", "TRAIN, AND THE RAINS CAME THE", "MOMENT HE STEPPED OFF."),
   ("A THOUSAND PALACE WINDOWS", "OPENED AT ONCE, AND EVERY ONE", "OF THEM CHEERED.")),
 'SABLE': ('THE RINGMASTER',
   ("LADIES AND GENTLEMEN, THE", "GREAT VANISHING CHALLENGER!"), ("DO COME AGAIN. THE CLOWNS", "NEED SOMETHING TO SWEEP UP."),
   ("THE SHOW", "MUST", "GO ON."), ("", "", "")),
}


def text_part(fighters):
    out = b''
    import fighters as F
    dn = {F.DN: 'DOWN', F.BK: 'BACK', F.FW: 'FORWARD'}
    for f in fighters:
        n, q1, q2, e1, e2 = WORDS[f['name']]
        L = [n, f['specials'][0], f['specials'][1], *q1, *q2, '%s,%s,A+B' % (dn[f['fin'][1]], dn[f['fin'][2]]), *e1, *e2]
        L += [''] * (16 - len(L))
        for s in L:
            assert len(s) < 32, s
            out += s.encode().ljust(32, b'\0')
    return out


def pack(a):
    a = np.asarray(a, np.uint8)
    return bytes((a[:, 0::4] << 6 | a[:, 1::4] << 4 | a[:, 2::4] << 2 | a[:, 3::4]).astype(np.uint8).tobytes())


def port_part():
    out = b''
    for i in range(9):
        for k in range(4):
            a = P.face(i, bool(k & 1))
            if k & 2: a = a[:, ::-1]
            out += pack(a).ljust(1024, b'\0')
    return out


# ------------------------------------------------------------------ lettering
def fat(word, w, h, size=200, slant=0.0, font='impact.ttf'):
    """a word as a w x h coverage picture 0..1 (tall pixels allowed for by the caller)"""
    f = ImageFont.truetype(font, size)
    x0, y0, x1, y1 = f.getbbox(word)
    im = Image.new('L', (x1 - x0 + int(slant * (y1 - y0)), y1 - y0), 0)
    ImageDraw.Draw(im).text((-x0, -y0), word, fill=255, font=f)
    if slant:
        k = slant; im = im.transform(im.size, Image.AFFINE, (1, k, -k * im.size[1] * 0, 0, 1, 0), Image.BICUBIC)
    return np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.


def grow(m, l=1, r=1, u=1, d=1):
    o = m.copy()
    for dy in range(-u, d + 1):
        for dx in range(-l, r + 1):
            s = np.roll(np.roll(m, dy, 0), dx, 1)
            if dy > 0: s[:dy] = 0
            if dy < 0: s[dy:] = 0
            if dx > 0: s[:, :dx] = 0
            if dx < 0: s[:, dx:] = 0
            o |= s
    return o


def letters(word, widths, h, gap=1, th=.5, font='impact.ttf'):
    cols = []
    for c, w in zip(word, widths):
        cols.append(fat(c, w, h, font=font) > th); cols.append(np.zeros((h, gap), bool))
    return np.hstack(cols[:-1])


BIG = dict(                                             # INTERNATIONAL, by hand: 7 rows, with proper holes in A, O and R
    I='###|###|###|###|###|###|###',
    N='###..###|####.###|####.###|########|###.####|###.####|###..###',
    T='#######|#######|..###..|..###..|..###..|..###..|..###..',
    E='#######|#######|###....|######.|###....|#######|#######',
    R='#######.|###..###|###..###|#######.|######..|###.###.|###..###',
    A='..####..|.######.|###..###|###..###|########|###..###|###..###',
    O='.######.|########|###..###|###..###|###..###|########|.######.',
    L='###...|###...|###...|###...|###...|######|######')
BANG = '#####|#####|#####|#####|#####|.###.|.###.|.###.|.....|.....|.....|#####|#####|#####'   # the dot well clear


def drawn(rows):
    return np.array([[c == '#' for c in r] for r in rows.split('|')])


def logo(rows=27):
    """INTERNATIONAL over FISTICUFFS!: yellow and red, thick blue ink"""
    a = np.full((rows, 128), B, np.uint8)
    yy, xx = np.mgrid[0:rows, 0:128]
    # a burst of rays behind it
    ang = np.arctan2((yy - 15) * 1.5, xx - 63.5)
    ray = (np.floor((ang + math.pi) / (2 * math.pi) * 28) % 2 == 0)
    a[ray & ((xx + yy) % 2 == 0)] = R
    m = np.hstack([np.pad(drawn(BIG[c]), ((0, 0), (0, 1))) for c in 'INTERNATIONAL'])[:, :-1]
    x = (128 - m.shape[1]) // 2
    M = np.zeros((rows, 128), bool); M[1:8, x:x + m.shape[1]] = m
    a[grow(M, 1, 1, 1, 1)] = B; a[M] = G
    w = [10, 5, 11, 10, 5, 11, 11, 10, 10, 11, 5]
    m = letters('FISTICUFFS!', w, 14, 2); m[:, -5:] = drawn(BANG)
    x = (128 - m.shape[1]) // 2
    M = np.zeros((rows, 128), bool); M[10:24, x:x + m.shape[1]] = m
    sh = np.roll(np.roll(M, 1, 0), 1, 1)
    a[grow(M | sh, 1, 1, 1, 1)] = B
    a[sh] = R; a[M] = Y
    a[M & (yy >= 17) & ((xx + yy) % 2 == 0)] = R      # it glows red-hot from below
    a[M & (yy >= 21)] = R
    a[M & (yy >= 21) & ((xx + yy) % 2 == 0) & (yy < 22)] = Y
    a[21:24, x + m.shape[1] - 5:x + m.shape[1]] = Y      # the dot stays bright
    a[rows - 1] = B
    return a


def boxes(a, y=7):
    for x in (0, 72):
        a[y:y + 44, x:x + 56] = G


def versus(word='VS'):
    a = np.full((64, 128), B, np.uint8)
    yy, xx = np.mgrid[0:64, 0:128]
    boxes(a)
    mid = (xx >= 56) & (xx < 72) & (yy >= 7) & (yy < 51)
    # a jagged split down the middle, red against blue
    edge = 64 + np.array([[-4, -2, 0, 2, 4, 2, 0, -2][(r // 2) % 8] for r in range(64)])
    a[mid & (xx < edge[:, None]) & ((xx + yy) % 2 == 0)] = R
    for i, c in enumerate(word):
        m = fat(c, 14, 14) > .5
        M = np.zeros((64, 128), bool); y = 13 + i * 18; M[y:y + 14, 57:71] = m
        sh = np.roll(np.roll(M, 1, 0), 1, 1)
        a[grow(M | sh, 1, 1, 1, 1) & mid] = B; a[sh & mid] = R; a[M] = Y
        a[M & (yy >= y + 8) & ((xx + yy) % 2 == 0)] = R
    return a


def champion():
    """the trophy: portrait box at the left, words underneath"""
    a = np.full((64, 128), B, np.uint8)
    yy, xx = np.mgrid[0:64, 0:128]
    cx, cy = 96, 20
    ang = np.arctan2((yy - cy) * 1.5, xx - cx)
    ray = np.floor((ang + math.pi) / (2 * math.pi) * 24) % 2 == 0
    a[ray & (yy < 44) & ((xx + yy) % 2 == 0)] = R
    a[0:44, 0:56] = G; a[0:44, 56:58] = B
    # the cup, drawn big on square units then reduced
    d = P.Ink(P.G); d.im.paste(9, (0, 0) + d.im.size)
    d.poly([(17, 4), (39, 4), (37, 22), (33, 29), (30, 31), (30, 40), (37, 43), (37, 47), (19, 47), (19, 43), (26, 40), (26, 31), (23, 29), (19, 22)], Y, 1.6)
    d.curve([(18, 8), (9, 7), (10, 18), (20, 23)], 2.6, Y); d.curve([(38, 8), (47, 7), (46, 18), (36, 23)], 2.6, Y)
    d.curve([(18, 6), (7.4, 4.6), (8.4, 19.4), (20, 25)], 1.1); d.curve([(38, 6), (48.6, 4.6), (47.6, 19.4), (36, 25)], 1.1)
    d.poly([(33, 6), (37, 6), (35.4, 21), (32, 27)], P.SK); d.line([(21, 7), (22, 19)], 1.4, G)
    d.poly([(13, 48), (43, 48), (46, 60), (10, 60)], R, 1.4)
    q = [(28, 9), (29.4, 13), (33, 13), (30.2, 15.6), (31.2, 20), (28, 17.4), (24.8, 20), (25.8, 15.6), (23, 13), (26.6, 13)]
    d.poly(q, R)
    big = np.asarray(d.im)
    for r in range(44):
        for c in range(56):
            cell = big[int(r * 18):int(r * 18 + 18), c * 12:c * 12 + 12]
            v, n = np.unique(cell, return_counts=True); k = v[n.argmax()]
            if (cell == B).mean() > .4: k = B
            if k == 9: continue
            if k == P.SK: k = Y if (r + c) & 1 else R
            a[r, 68 + c] = k
    # confetti
    rnd = np.random.RandomState(4)
    for _ in range(26):
        x, y = rnd.randint(59, 127), rnd.randint(0, 40)
        if a[y, x] in (B, R) and not 74 < x < 118: a[y, x:x + 2] = rnd.choice([Y, G])
    return a


def controls():
    """which key does what; row 58 is the prompt (the program changes it when this is opened from the menu)"""
    from art import FONT
    a = np.full((64, 128), B, np.uint8)

    def say(t, x, y, c):
        for i, ch in enumerate(t):
            for r, row in enumerate(FONT[ch]):
                for q, v in enumerate(row):
                    if v == '#': a[y + r, x + i * 4 + q] = c

    def mid(t, y, c): say(t, 64 - len(t) * 2, y, c)

    def key(ch, x, y, c):                               # a key cap: 9 x 8, corners off, a shadow under it
        a[y:y + 8, x + 1:x + 8] = c; a[y + 1:y + 7, x:x + 9] = c; a[y + 8, x + 1:x + 9] = R; a[y + 2:y + 8, x + 9] = R
        glyph = FONT[ch] if ch not in ';:' else {';': ['   ', ' # ', '   ', ' # ', '#  '], ':': ['   ', ' # ', '   ', ' # ', '   ']}[ch]
        for r, row in enumerate(glyph):
            for q, v in enumerate(row):
                if v == '#': a[y + 1 + r, x + 3 + q] = B
    a[0:7] = R; mid('CONTROLS', 1, Y)
    a[8:32, 62:64] = R
    for x, who, up, row, p, k in ((1, 'PLAYER 1', 'W', 'ASD', 'F', 'G'), (65, 'PLAYER 2', 'I', 'JKL', ';', ':')):
        say(who, x + 14, 8, G)
        key(up, x + 10, 14, Y)
        for i, ch in enumerate(row): key(ch, x + i * 10, 23, Y)
        key(p, x + 31, 14, Y); say('PUNCH', x + 41, 15, Y); key(k, x + 31, 23, Y); say('KICK', x + 41, 24, Y)
    for y, what, how in ((34, 'JOYSTICK', 'FIRE=PUNCH  ARM=KICK'), (40, 'BLOCK', 'HOLD AWAY'), (46, 'THROW', 'UP CLOSE, PUSH+KICK'), (52, 'SPECIAL', 'PUNCH+KICK TOGETHER')):
        say(what, 5, y, G); say(how, 42, y, Y)
    mid('RETURN: PAUSE     Q: QUIT', 58, Y)
    return a


def select(frames_by_fighter, FR):
    a = np.full((64, 128), B, np.uint8)
    a[0:44, 0:56] = G
    for i in range(8):
        f, frames = frames_by_fighter[i]
        x0 = i * 16
        a[51:63, x0 + 1:x0 + 15] = G
        top = 4 if f['name'] == 'SIGRUN' else 0
        rows = frames[FR['IDLE']]['rows'][top:top + 12]
        cols = [c for row in rows[2:10] for c, v in enumerate(row) if v == 1]      # centred on the face
        mid = 7 if f['name'] == 'AMUN' else int(round(sum(cols) / len(cols)))
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                x = 8 + c - mid
                if v in (1, 2, 3) and 1 <= x < 15:
                    a[51 + r, x0 + x] = {1: Y, 2: R, 3: B}[v]
    return a


if __name__ == '__main__':
    import fighters as F
    built = F.build_all()
    s = select([(f, fr) for (f, fr, b) in built], F.FR)
    L = np.vstack([logo(), np.full((37, 128), B, np.uint8)])
    v = versus(); v[7:51, 0:56] = P.face(0); v[7:51, 72:] = P.face(8)[:, ::-1]
    s[0:44, 0:56] = P.face(3)
    c = champion(); c[0:44, 0:56] = P.face(5)
    k = versus('KO'); k[7:51, 0:56] = P.face(1); k[7:51, 72:] = P.face(6, True)[:, ::-1]
    g = np.full((64, 4), 0, np.uint8); h = np.full((3, 128 * 2 + 4), 0, np.uint8)
    P.png(np.vstack([np.hstack([L, g, v]), h, np.hstack([s, g, c]), h, np.hstack([k, g, k])]), sys.argv[1], k=4)
