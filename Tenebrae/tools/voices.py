"""How many voices has the films' player?  The sound page's last test counts them: a procession in D minor, a new voice every two bars until all six are there, a candle for each, its flame as
high as that voice is loud just then (as wide as its pulses are; not made up).  The six are tools/speaker.py's own, nothing else sounds.
py tools/voices.py -> build/voices.png"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BAR = 48; N = 6; TUTTI = 6; LONG = BAR * (2 * N + TUTTI) + 72                                # in pictures; 16 steps a bar; at the end a chord
def L(s): return [[(int(d), None if m == 'r' else m) for m, d in (w.split(':') for w in b.split())] for b in s.split('|')]
# name for the panel, its line (four bars: Dm C Bb A), who plays it, how loud
VOICES = [
    ('ONE: THE TUNE', L('D4:6 E4:2 F4:8|E4:6 F4:2 G4:8|F4:4 D4:4 Bb4:8|A4:6 G4:2 E4:4 C#4:4'), 'organ', .24),
    ('TWO: THE BASS', L('D2:6 D2:2 A2:4 D3:4|C3:6 C3:2 G2:4 C3:4|Bb2:6 Bb2:2 F2:4 Bb2:4|A2:6 A2:2 E2:4 A2:4'), 'bass', .16),
    ('THREE: A HARPSICHORD', L('D5:2 A4:2 F4:2 D5:2 A4:2 F4:2 D5:2 A4:2|C5:2 G4:2 E4:2 C5:2 G4:2 E4:2 C5:2 G4:2|D5:2 Bb4:2 F4:2 D5:2 Bb4:2 F4:2 D5:2 Bb4:2|C#5:2 A4:2 E4:2 C#5:2 A4:2 E4:2 C#5:2 A4:2'), 'pluck', .24),
    ('FOUR: A SECOND TUNE', L('A3:8 D4:8|G3:8 C4:8|D4:8 F4:8|E4:8 A3:8'), 'organ', .13),
    ('FIVE: CELLOS', L('F3:16|E3:16|D3:16|C#3:16'), 'pad', .1),
    ('SIX: VIOLAS', L('D4:16|C4:16|Bb3:16|E3:16'), 'pad', .1)]
ROOT = [38, 36, 34, 33]; LAST = 'D4 D2 A4 F4 A3 D3'.split()
WORDS = [(2 * BAR * i, v[0]) for i, v in enumerate(VOICES)] + [(2 * BAR * N, 'ALL SIX AT ONCE'), (2 * BAR * (N + 1) + BAR, 'AND A FULL PICTURE WITH THEM'), (LONG - 30, ' ')]
def loud(who, d, g, q):
    """how wide a pulse is q seconds after the note began"""
    e = np.minimum(1, (d - q) / .03)
    return g * e * (np.minimum(1, q / .012) if who == 'organ' else .55 + .45 * np.exp(-q / .25) if who == 'bass' else .02 + .98 * np.exp(-q / .11) if who == 'pluck' else np.minimum(1, .45 + q / .25))
def notes():
    """-> (voice, when in pictures, how long in seconds, note, the chord's root, who, how loud)"""
    from score import note, P
    o = []; st = BAR / 16
    for i, (_, line, who, g) in enumerate(VOICES):
        for b in range(2 * i, 2 * N + TUTTI):
            q = 0
            for d, m in line[b % 4]: m and o.append((i, b * BAR + q * st, d * st * P * .97, note(m), ROOT[b % 4], who, g * (1.3 if b < 2 * i + 2 else 1))); q += d          # (it steps forward when it comes in)
        o.append((i, BAR * (2 * N + TUTTI), 60 * P, note(LAST[i]), 38, who if who != 'pluck' else 'organ', g * .8))
    return o
def count(s, t0, n, at):
    assert n == LONG, n
    for i, q, d, m, r, who, g in notes(): s.root = r; s.tone(6 - .1 * i, i, at(q), d, s.hz(m), lambda q, who=who, d=d, g=g: loud(who, d, g, q))
# ------------------------------------------------------------------------------------------------ to look at
def levels():
    """how loud each voice is in every picture, 0 to 1"""
    from score import P
    o = np.zeros((N, LONG)); t = np.arange(LONG)
    for i, q, d, m, r, who, g in notes(): u = (t + .5 - q) * P; w = (u >= 0) & (u < d); o[i, w] = np.maximum(0, loud(who, d, g, u[w])) / VOICES[i][3] / 1.3
    return o
def arc(x, y, rx, ry, a, b, n=60): t = np.radians(np.linspace(a, b, n)); return np.stack([x + rx * np.cos(t), y + ry * np.sin(t)], 1)
def line(*p, n=30): return np.concatenate([np.stack([np.linspace(a[0], b[0], n), np.linspace(a[1], b[1], n)], 1) for a, b in zip(p, p[1:])])
def curves():
    six = [arc(.5, .69, .42, .31, 0, 360), arc(.98, .69, .9, .66, 180, 262)]                 # x to the right, y down, both 0 to 1
    return {'0': [arc(.5, .5, .43, .5, 0, 360)], '1': [line((.2, .2), (.52, .02), (.52, 1)), line((.22, 1), (.82, 1))], '2': [arc(.5, .28, .4, .28, 190, 385), line((.86, .4), (.08, 1), (.94, 1))], '3': [arc(.46, .25, .38, .25, 200, 440), arc(.46, .74, .44, .27, 278, 520)],
            '4': [line((.62, 1), (.62, 0), (.04, .68), (.98, .68))], '5': [line((.88, 0), (.2, 0), (.16, .45)), arc(.46, .68, .44, .32, 228, 510)], '6': six, '7': [line((.08, 0), (.94, 0), (.36, 1))], '8': [arc(.5, .24, .35, .24, 0, 360), arc(.5, .74, .42, .26, 0, 360)], '9': [1 - q for q in six]}
def digit(v, c, x, y, w, h, X, Y, LT, DK, grow):
    """a numeral written with a broad pen: strokes downwards are thick, those across are thin"""
    m = np.zeros(v.shape, bool)
    for q in curves()[c]:
        for a, b in q: m |= (np.abs(X - x - a * w) <= 1.5) & (np.abs(Y - y - b * h) <= .55)
    v[grow(m)] = DK; v[m] = LT
def film(t):
    from reels import Pic, X, Y, LT, MD, DK, HOT, CH, QT, grow, rect, write
    if not hasattr(film, 'l'): film.l = levels()
    p = Pic(); v = p.v; n = min(N, t // (2 * BAR) + 1); e = film.l[:, min(t, LONG - 1)]; new = t - 2 * BAR * (n - 1); full = t >= 2 * BAR * N
    arch = (np.abs(X - 64) < 57) & (Y > 1 + (X - 64) ** 2 * .0028) & (Y < 49); v[~arch] = MD; v[~arch & QT] = LT; v[grow(arch) & ~arch] = LT; v[arch] = DK      # a niche
    digit(v, str(n), 64 - 6, 5, 11, 15, X, Y, LT, DK, grow)
    if full: write(v, 'ALL', 34, 11); write(v, 'VOICES', 80, 11)
    v[49:] = MD; v[49, :] = LT; v[52:][(X.astype(int) // 8 % 2 == 0)[52:]] = LT; v[52, :] = DK
    for i in range(N):
        x = 19 + 18 * i; on = i < n; v[rect(x - 3, 37, x + 4, 49)] = LT if on else MD; v[rect(x + 2, 38, x + 4, 49)] = MD; v[rect(x - 5, 47, x + 6, 49)] = LT
        if on:
            k = max(0., float(e[i])) ** .7; f = 3 + 14 * k * (1 if i < n - 1 or new > 3 else (new + 1) / 4); y = 36.5 - f; r = 2.2 + 1.6 * k; j = .8 * math.sin(t * .9 + i * 2.1)
            u = np.clip((Y - y) / f, 0, 1); h = np.abs(X - x - .5 - j * (1 - u)); w = np.sqrt(u) * np.sqrt(np.clip(1.25 - u, 0, 1)) * 1.7; b = (Y >= y) & (Y <= 36); m = b & (h <= r * w + .3); v[m] = HOT; v[b & (u > .35) & (h <= r * w * .5)] = LT
        else: v[36, x:x + 1] = MD
    if t > LONG - 24: v[np.random.RandomState(3).rand(*v.shape) < (t - LONG + 24) / 22] = DK
    return p
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from PIL import Image; from paint import PAL
    s = Image.new('RGB', (4 * 262, 2 * 169))
    for i, t in enumerate((20, 110, 220, 330, 400, 500, 600, 800)): s.paste(Image.fromarray(PAL[0][film(t).v.astype(np.uint8)[:55]]).resize((256, 165), 0), (i % 4 * 262, i // 4 * 169))
    s.save('build/voices.png')
