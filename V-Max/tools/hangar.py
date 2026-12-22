"""The pilots' pages: pictures for VMAX9.DAT.  py tools/hangar.py makes build/hangar.png to look at."""
import math, os, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import craft, letters
TURNS = 32; COUNT = TURNS * 6 + 18 + 6
C = {'G': 0, 'Y': 1, 'B': 2, 'R': 3}
RGB = [(0x30, 0xD2, 0), (0xC1, 0xE5, 0), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)]
W, H = 128, 56                          # what can be seen of the 64 rows
SMALL = dict(zip("0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!'?", """75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202 22000 71302""".split()))
def small(a, x, y, s, c, bg=None):
    for ch in s:
        for j, d in enumerate(SMALL[ch]):
            for i in range(3):
                if int(d) >> (2 - i) & 1: a[y + j, x + i] = C[c]
                elif bg: a[y + j, x + i] = C[bg]
        x += 4
    return x
FONT = next(p for p in ('C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/impact.ttf') if os.path.exists(p))
def big(a, x, y, s, h, face, edge, shadow=None, slant=.28, wide=1.12, track=1, cut=None):
    """lettering h dots high, leaning, face colour(s) with an edge.  Returns its width"""
    f = ImageFont.truetype(FONT, 160); X = 0; parts = []
    for ch in s:
        l, t, r, b = f.getbbox(ch, anchor='ls'); im = Image.new('L', (r - l + 8, 140), 0); ImageDraw.Draw(im).text((4 - l, 132), ch, 255, font=f, anchor='ls')
        k = h / 126; w = max(2, round((r - l) * k * wide)); q = np.asarray(im.crop((4, 6, 4 + r - l, 132)).resize((w * 4, h * 4), Image.LANCZOS)).reshape(h, 4, w, 4).mean((1, 3)) > 135
        parts.append((X, q)); X += w + track
    m = np.zeros((H + 40, W + 80), bool)
    for px, q in parts:
        for j in range(h):
            o = round((h - 1 - j) * slant); m[20 + y + j, 20 + x + px + o:20 + x + px + o + q.shape[1]] |= q[j]
    e = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): e |= np.roll(np.roll(m, dy, 0), dx, 1)
    if shadow: sh = np.roll(np.roll(e, 1, 0), 2, 1); a[sh[20:20 + H, 20:20 + W]] = C[shadow]
    a[e[20:20 + H, 20:20 + W]] = C[edge]
    for j in range(h):
        c = face[min(len(face) - 1, j * len(face) // h)]; r = m[20 + y + j, 20:20 + W]; a[y + j, r] = C[c]
        if cut is not None and j == cut: a[y + j, r] = C[edge]
    return X
TEAMS = ['VULCAN', 'HALO', 'NOMAD']
# name: speed, grip, power, turbo, slipstream out of 5; what is said of them
INFO = [('JINX', (3, 3, 3, 3, 3), ('THE NEW FACE.', 'DOES IT ALL.')), ('VEGA', (5, 3, 2, 3, 3), ('CHAMPION. FAST', 'AND THIRSTY.')),
        ('ROOK', (2, 3, 5, 3, 3), ('BUILT LIKE A', 'WALL. HITS LESS.')), ('KITE', (2, 5, 3, 3, 3), ('SMOOTH. NEVER', 'LIFTS OFF.')),
        ('JUNO', (3, 3, 3, 5, 3), ('ALL TURBO, ALL', 'THE TIME.')), ('MOSS', (3, 3, 3, 3, 5), ('SITS BEHIND YOU', 'THEN VANISHES.'))]
SAYS = [(('NICE TRY,', 'BUT I AM NEXT.'), ('YOU GOT LUCKY.', 'NOT AGAIN.'), ('TOO EASY!', 'KEEP UP NOW, OK?')),
        (('THIS CUP IS MINE.', 'STAY BEHIND ME.'), ('ENJOY IT. IT WAS', 'YOUR LAST ONE.'), ('SECOND PLACE', 'SUITS YOU.')),
        (('BUMP ME AGAIN.', 'I DARE YOU.'), ('HMPH. NEXT TIME', 'I PUSH BACK.'), ('YOU BOUNCE', 'RATHER WELL.')),
        (('I LIKE YOUR LINE.', 'I WILL TAKE IT.'), ('LOVELY DRIVING.', 'IT WILL NOT LAST.'), ('GRACEFUL, WAS IT', 'NOT? AFTER YOU.')),
        (('RACE YOU TO THE', 'FIRST CORNER!'), ('MY TURBO WAS', 'COLD. HONEST!'), ('BLINK AND', 'YOU MISSED ME!')),
        (('DO NOT LOOK BACK.', 'I AM THERE.'), ('I LET YOU THINK', 'YOU HAD THAT.'), ('YOU NEVER SAW', 'ME, DID YOU?'))]
def shaded(faces, w, h, scale, yaw, pitch=0, down=24):
    """a large craft with dithered light, -> codes, mask"""
    a = craft.draw(faces, w, h, scale, 0, yaw, pitch, ss=5, down=down, cy=h * .52)
    lit = craft.draw([(p, 'H') for p, m in faces], w, h, scale, 0, yaw, pitch, ss=5, down=down, cy=h * .52, outline=False)
    return a, lit
def pilot_page(p, k):
    a = np.full((H, W), C['B'], np.uint8); L = craft.colours(p); name, st, said = INFO[p]; hot = L['H'] if L['H'] != 'B' else 'Y'
    # the floor: a turntable, and light behind
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - 91) / 34, (yy - 39) / 11); ang = np.arctan2((yy - 39) / 11, (xx - 91) / 34)
    glow = np.hypot((xx - 91) / 42, (yy - 24) / 26); a[(glow < 1) & ((xx + yy) % 4 == 0) & (yy % 2 == 0)] = C['R']
    a[r < 1] = C['G']; a[(r < 1) & (r > .9)] = C['Y']; a[(r > .70) & (r < .78) & ((np.degrees(ang) + 360 * k / TURNS * -1) % 30 < 15)] = C['Y']
    g, lit = shaded(craft.HULLS[craft.TEAM[p]], 70, 44, 19, 360 * k / TURNS)
    col = {**L}
    for y in range(44):
        for x in range(70):
            c = g[y][x]
            if c == '.': continue
            v = C[col[c]]
            if c == 'H' and lit[y][x] == 'D': v = C['B' if col['H'] != 'B' else 'R'] if (x + y) & 1 else v
            Y, X = y + 4, x + 56
            if 0 <= Y < H and X < W: a[Y, X] = v
    big(a, 3, 3, name, 14, [hot, hot, 'Y' if hot != 'Y' else 'G'], 'B', 'R' if hot != 'R' else 'G')
    small(a, 3, 20, 'TEAM ' + TEAMS[craft.TEAM[p]], 'G')
    for i, (t, v) in enumerate(zip(('SPEED', 'GRIP', 'POWER', 'TURBO', 'TOW'), st)):
        y = 27 + i * 6 - (0); small(a, 3, y, t, 'Y')
        for q in range(5): a[y + (0 if q < v else 3):y + 5, 25 + q * 5:29 + q * 5] = C['G' if q < v else 'R']
    x = 126 - 4 * max(map(len, said)); a[44:H, x - 2:] = C['B']
    for i, t in enumerate(said): small(a, 127 - 4 * len(t), 45 + i * 6, t, 'Y')
    return a
def helmet(a, cx, cy, p, mood):
    L = craft.colours(p); team = craft.TEAM[p]; hull, two = L['H'], L['D']; dark = 'B' if hull != 'B' else 'B'; yy, xx = np.mgrid[0:H, 0:W]; X = (xx - cx) / 23.; Y = (yy - cy) / 21.
    sh = (np.abs(X) ** 2.3 + np.abs(Y) ** 2.3 < 1) | ((np.abs(X) < .80 - .1 * (Y > .8)) & (Y > .2) & (Y < 1.12)); e = sh.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): e |= np.roll(np.roll(sh, dy, 0), dx, 1)
    rim = 'B' if hull != 'B' else 'Y'
    a[e] = C[rim]; a[sh] = C[hull]
    shade = sh & (X > .45) & ((xx + yy) % 2 == 0); a[shade] = C['B' if hull != 'B' else 'R']
    if team == 0: a[sh & (np.abs(np.abs(X) - .30) < .10) & (Y < -.1)] = C[two if two != 'B' else 'G']
    elif team == 1: a[sh & (np.abs(X) < .10 - .3 * Y) & (Y < -.2)] = C[two]
    else: a[sh & (np.abs(X) < .13) & (Y < -.2)] = C[two]; a[sh & (np.abs(Y + .62) < .07)] = C[two]
    v = sh & (np.abs(X) < .82) & (Y > -.28 + .10 * (team == 1) * np.abs(X) * 4) & (Y < .30 - .15 * np.abs(X)); ve = v.copy()
    for d in (-1, 1): ve |= np.roll(v, d, 0) | np.roll(v, d, 1)
    a[ve & sh] = C[rim if hull != 'B' else 'Y']; a[v] = C['R' if hull != 'R' else 'B']
    a[v & (np.abs(X + Y * .9 + .35) < .09)] = C['Y']; a[v & (np.abs(X + Y * .9 + .12) < .035)] = C['Y']
    # eyes behind the glass
    lid = {0: 0, 1: .10, 2: -.06}[mood]
    for s in (-1, 1):
        u = X - s * .34; ey = v & (np.abs(u) < .15) & (Y > -.08 + lid * 0 + (.35 if mood != 2 else -.3) * s * -u) & (Y < .10); a[ey] = C['G']
    for i in range(5): a[sh & (np.abs(Y - .55 - i * .13) < .035) & (np.abs(X) < .30)] = C[rim]
def card(p, mood):
    a = np.full((H, W), C['B'], np.uint8); L = craft.colours(p); yy, xx = np.mgrid[0:H, 0:W]; name = INFO[p][0]; hot = L['H'] if L['H'] != 'B' else 'Y'
    a[((xx * 1.0 + yy * 2) % 34 < 10) & (yy < 45) & ((xx + yy) % 2 == 0)] = C['R']
    a[(xx < 52) & ((xx + yy * 2) % 34 < 10) & (yy < 45)] = C['G' if hot != 'G' else 'Y']
    helmet(a, 27, 25, p, mood)
    a[2:9, 56:] = C['B']; small(a, 58, 3, ('YOUR RIVAL', 'RIVAL BEATEN +2', 'YOUR RIVAL WINS')[mood], 'G')
    big(a, 57, 11, name, 17, [hot, hot, 'Y' if hot != 'Y' else 'G'], 'B', 'G' if hot != 'G' else 'R', wide=1.0)
    t = SAYS[p][mood]; a[31:45, 54:] = C['Y']; a[30, 55:127] = C['Y']; a[45, 55:127] = C['Y']; a[34:40, 51:54] = C['Y']; a[35:38, 49:51] = C['Y']
    for i, l in enumerate(t): small(a, 57, 33 + 6 * i, l, 'B')
    a[48:H] = C['B']; a[47] = C['R']; small(a, 4, 49, 'BEAT %s' % name, 'Y'); small(a, 46, 49, '+2 POINTS', 'G'); small(a, 101, 49, 'RETURN', 'Y')
    return a
def heading(k):
    """behind the pages of text: 0 records, 1 standings, 2 the last ones, 3 podium, 4 champion, 5 new record"""
    a = np.full((63, W), C['B'], np.uint8); yy, xx = np.mgrid[0:63, 0:W]
    t = ('RECORDS', 'STANDINGS', 'FINAL ORDER', 'PODIUM', 'CHAMPION!', 'NEW RECORD!')[k]; g = letters.fit(t, 88 if k == 0 else 100 if k in (3, 4) else 124, 9 if k == 5 else 8, w=12 if k else 9, slant=.5)
    x0 = 1 if k in (0, 3, 4) else (128 - g.shape[1]) // 2
    for y, l, r in ((1, 0, 128), (3, 0, 128), (4, 0, 128), (6, 0, 128), (7, 0, 128), (8, 0, 128)): a[y, l:r] = C['R']            # streaks
    if k in (0, 3, 4): a[:11, (92 if k == 0 else 102):] = C['B']
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c != '.': a[y, x0 + x] = C[c]
    if k == 4:                      # laurels of light
        a[(yy > 12) & (yy < 60) & ((np.degrees(np.arctan2(yy - 20, xx - 64)) // 9) % 2 == 0) & (yy % 2 == 0) & ((xx + yy // 2) % 2 == 0) & (np.hypot((xx - 64) * .8, yy - 20) > 22)] = C['R']
    if k == 5: a[62] = a[60] = C['R']
    return a
def pack(a):
    f = np.full((64, 128), 2, np.uint8); f[:len(a)] = a
    b = (f[:, 0::4] << 6) | (f[:, 1::4] << 4) | (f[:, 2::4] << 2) | f[:, 3::4]; b[63] = 0        # the last row: race data, none
    return b.reshape(64, 16, 2).transpose(1, 0, 2).astype(np.uint8).tobytes()
def pages(): return [pilot_page(p, k) for p in range(6) for k in range(TURNS)] + [card(p, m) for p in range(6) for m in range(3)] + [heading(k) for k in range(6)]
def film():
    key = zlib.crc32(open(__file__, 'rb').read() + open(craft.__file__, 'rb').read() + open(letters.__file__, 'rb').read()); f = 'build/hangar_%08x.bin' % key
    if not os.path.exists(f): open(f, 'wb').write(b''.join(pack(a) for a in pages()))
    return open(f, 'rb').read()
if __name__ == '__main__':
    P = [pilot_page(p, 3 + p * 4) for p in range(6)] + [card(p, p % 3) for p in range(6)]
    s = Image.new('RGB', (3 * 132, 4 * 60))
    pal = np.array(RGB, np.uint8)
    for i, a in enumerate(P): s.paste(Image.fromarray(pal[a]), (i % 3 * 132, i // 3 * 60))
    s.resize((s.width * 4, s.height * 6), 0).save('build/hangar.png')
