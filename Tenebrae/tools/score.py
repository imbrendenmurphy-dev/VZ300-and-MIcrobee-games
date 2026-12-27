"""The music of the opening, the title's round and the endings, written for six voices (tools/speaker.py): the tune, a second voice, the bass, two that hold the chord, one that runs through it; drums between, and every noise in the pictures.   py tools/score.py [part ...] -> build/score_PART.wav
Bars of 16 steps: (chord, the tune as note:steps, r a rest).  All of it is played an octave lower than written: above D5 three levels are only sharp."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from speaker import *
VESPERS = [('Dm', 'D5:4 F5:2 E5:2 D5:4 A4:4'), ('Dm', 'D5:4 F5:2 G5:2 A5:8'), ('BbM', 'Bb4:4 D5:2 C5:2 A4:8'), ('FM', 'A5:4 C6:2 Bb5:2 A5:4 F5:4'), ('Gm', 'G5:4 Bb5:2 A5:2 G5:4 D5:4'), ('A7', 'E5:4 G5:2 F5:2 E5:2 C#5:2 A4:4'), ('BbM', 'F5:4 D5:4 E5:4 F5:4'), ('A7', 'E5:8 C#5:6 r:2')]
LAMENT = [('Am', 'A4:6 C5:2 E5:6 D5:2'), ('FM', 'F4:6 A4:2 C5:6 B4:2'), ('Dm', 'D5:6 F5:2 E5:4 C5:4'), ('E7', 'B4:6 D5:2 G#4:8'), ('Am', 'A4:6 C5:2 E5:6 G5:2'), ('FM', 'F5:6 E5:2 C5:8'), ('Dm', 'D5:4 F5:4 A5:4 G5:4'), ('E7', 'E5:4 G#4:4 B4:8')]
HUNT = [('Dm', 'D5:2 A4:2 D5:2 E5:2 F5:4 E5:2 D5:2'), ('BbM', 'D5:2 Bb4:2 D5:2 F5:2 G5:4 F5:4'), ('CM', 'E5:2 C5:2 E5:2 G5:2 C6:4 Bb5:4'), ('A7', 'A5:4 G5:2 F5:2 E5:4 C#5:4'), ('Dm', 'F5:2 D5:2 F5:2 G5:2 A5:4 G5:2 F5:2'), ('Gm', 'G5:2 D5:2 G5:2 A5:2 Bb5:4 A5:4'), ('EbM', 'G5:4 Eb5:2 G5:2 Bb5:4 G5:4'), ('A7', 'A5:4 E5:4 C#5:4 A4:4')]
TOCCATA = [('Dm', 'D5:2 F5:2 A5:2 D6:2 C#6:2 A5:2 E5:2 C#5:2'), ('BbM', 'D5:2 F5:2 Bb5:2 D6:2 A5:2 F5:2 D5:4'), ('Gm', 'G5:2 Bb5:2 D6:2 G5:2 E5:2 G5:2 C#6:2 A5:2'), ('A7', 'D6:2 C#6:2 D6:2 A5:2 Bb5:2 A5:2 G5:2 E5:2'), ('Dm', 'F5:2 E5:2 F5:2 D5:2 A5:4 F5:4'), ('CM', 'E5:2 G5:2 C6:2 G5:2 E5:4 C5:4'), ('EbM', 'Eb5:2 G5:2 Bb5:2 Eb6:2 D6:2 Bb5:2 G5:4'), ('A7', 'C#6:2 A5:2 G5:2 E5:2 C#5:4 A4:4')]
WINGS = [('FM', 'C5:3 F5:3 A5:4 G5:2 F5:4'), ('Dm', 'D5:3 F5:3 A5:4 C6:2 A5:4'), ('BbM', 'D5:3 F5:3 Bb5:4 A5:2 F5:4'), ('CM', 'E5:3 G5:3 C6:4 Bb5:2 G5:4')]
MARCH = [('Cm', 'C5:4 G4:4 Eb5:4 D5:2 C5:2'), ('AbM', 'Ab4:4 C5:4 Eb5:4 F5:2 Eb5:2'), ('Gs', 'G5:4 F5:2 Eb5:2 D5:4 B4:4'), ('Cm', 'C6:4 G5:4 Ab5:4 G5:2 Eb5:2')]
DAWN = [('DM', 'D5:2 F#5:2 A5:4 B5:2 A5:2 F#5:4'), ('GM', 'G5:2 B5:2 D6:4 C#6:2 A5:6'), ('Em', 'E5:2 G5:2 B5:4 A5:2 G5:2 E5:4'), ('AM', 'F#5:2 E5:2 C#5:4 A4:8'), ('Bm', 'B4:4 D5:4 F#5:4 E5:4'), ('GM', 'D5:4 B4:4 G5:6 F#5:2'), ('As', 'E5:8 A4:4 C#5:4'), ('DM', 'D5:12 r:4')]
ROAD = [('GM', 'G5:2 D5:2 G5:2 A5:2 B5:4 A5:2 G5:2'), ('CM', 'E5:2 G5:2 C6:4 B5:2 A5:2 G5:4'), ('DM', 'A5:2 F#5:2 D5:4 F#5:2 A5:2 D6:4'), ('GM', 'B5:4 G5:4 D5:6 r:2'), ('Em', 'G5:2 E5:2 B4:4 E5:2 G5:2 B5:4'), ('CM', 'A5:4 G5:4 E5:4 C5:4'), ('Ds', 'D5:4 G5:4 A5:4 F#5:4'), ('GM', 'G5:12 r:4')]
CH.update({'h': (0, 3, 6, 10), 'm': (0, 3, 7, 12), 'M': (0, 4, 7, 12)})
def over(bars):
    """hung upside down: every step up is a step down, about D"""
    def f(n): return n if n[0] == 'r' else str(124 + 16 - midi(n.split(':')[0])) + ':' + n.split(':')[1]
    def g(c):                                                                              # (and so do the chords: minor is major then)
        k = 2 if c[1:2] in ('#', 'b') else 1; q = (8 - midi(c[:k] + '2')) % 12; t = c[k:]; return ('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B')[(q - dict(m=7, M=7)[t] if t != '7' else q - 10) % 12] + dict(m='M', M='m').get(t, 'h')
    return [(g(c), ' '.join(f(w) for w in mel.split())) for c, mel in bars]
def note(n): return int(n) if n[0].isdigit() else midi(n)
def under(m, ch):
    """the next note of the chord, a third or more below"""
    return max(c + 12 * k for c in ch for k in range(-3, 3) if c + 12 * k <= m - 3)
BASS = dict(vespers=((0, 0, 7), (8, 7, 5), (14, 5, 2)), lament=((0, 0, 8), (10, 7, 5)), hunt=[(z, (0, 0, 12, 0, 7, 0, 12, 7)[z // 2], 1.8) for z in range(0, 16, 2)], toccata=[(z, (0, 12, 7, 12)[z // 2 % 4], 1.8) for z in range(0, 16, 2)], wings=((0, 0, 3), (3, 12, 3), (6, 7, 2), (8, 0, 3), (11, 12, 3), (14, 7, 2)), march=((0, 0, 3), (4, 0, 3), (8, 7, 3), (12, 0, 1.6), (14, 0, 1.6)), dawn=((0, 0, 7), (8, 7, 7)), road=((0, 0, 3.6), (4, 7, 3.6), (8, 0, 3.6), (12, 7, 3.6)))
RUN = dict(hunt=1, toccata=1, wings=2, vespers=2, march=2, road=2, dawn=2, lament=2)
def tune(s, t0, pics, bars, how, up=0, n=None, soft=0):
    """n bars of a tune in so many pictures"""
    n = n or len(bars); st = pics * P / (16 * n); at = lambda b, q: t0 + (16 * b + q) * st; g = .7 if soft else 1.
    for b in range(n):
        c, mel = bars[b % len(bars)]; r, ch = chord(c); r += up; ch = [q + up for q in ch]; s.root = r; tri = sorted({q % 12 for q in ch}); held = sorted(53 + (q - 53) % 12 for q in tri)
        s.pad(at(b, 0), 16 * st, [held[-1], held[1]] if len(held) < 4 else [held[1], held[3]], (.085 if how not in ('hunt', 'toccata') else .06) * g)
        for q, k, d in BASS[how]: s.bass(at(b, q), d * st, r + k, .15 * g)
        run = [ch[0], ch[2 % len(ch)], ch[1], ch[0] + 12, ch[2 % len(ch)], ch[1], ch[0] + 12, ch[1] + 12]
        for i, q in enumerate(range(0, 16, RUN[how])): s.pluck(at(b, q), run[i % 8] + (12 if run[i % 8] < 60 else 0), (.16 if q % 4 else .22) * g * (.7 if how == 'lament' else 1), 3., max(.13, min(.3, RUN[how] * st * 1.02)))
        q = 0
        for w in mel.split():
            m, d = w.split(':'); d = int(d)
            if m != 'r':
                m = note(m) + up - 12; long = d * st
                if how in ('vespers', 'toccata', 'march'): s.organ(at(b, q), long, m, .21 * g, 6.2); s.organ(at(b, q), long, under(m, ch), .11 * g, 4.)
                elif how in ('lament', 'dawn'): s.lead(at(b, q), long, m, .2 * g, 1); how == 'dawn' and s.lead(at(b, q), long, under(m, ch), .1 * g, 1, 4.); how == 'lament' and s.lead(at(b, q + 4), long, m, .08, 1, 4.)
                else: s.lead(at(b, q), long, m, .25 * g); s.lead(at(b, q + 3), long, m, .1 * g, 0, 4.)      # (and once more, softly: an echo)
            q += d
        if soft: continue
        for q in dict(hunt=(0, 6, 8), toccata=(0, 8), wings=(0, 6, 8), march=(0, 4, 8, 12, 14), vespers=(0,), road=(0, 8)).get(how, ()): s.kick(at(b, q), .4)
        for q in dict(hunt=(4, 12), toccata=(4, 12), wings=(4, 12), march=(6, 14), road=(4, 12)).get(how, ()): s.snare(at(b, q), .1)
    s.root = 38
# ------------------------------------------------------------------------------------------------ the parts; q in pictures of the part
def intro(s, t0, n, at):
    """to the picture: see tools/opening.py for what happens when"""
    s.wind(at(0), 12, .17); s.toll(at(10), 38, .5); s.toll(at(75), 38, .6)
    for q, m in ((30, 74), (46, 77), (54, 76), (62, 74), (92, 69), (110, 70), (124, 72), (138, 69)): s.organ(at(q), 14 * P, m - 12, .2, 5)
    [s.pad(at(q), 50 * P, c, .16) for q, c in ((0, (50, 57, 62, 65)), (50, (50, 57, 62, 65)), (100, (46, 58, 62, 65)))]
    for i, (r, c) in enumerate(((38, 'Dm'), (36, 'CM'), (34, 'BbM'), (33, 'A7'))):          # towards it
        q = 150 + i * 36; tune(s, at(q), 36, [(c, ('D5:4 F5:4 A5:4 F5:4', 'E5:4 G5:4 C6:4 G5:4', 'F5:4 Bb5:4 D6:4 Bb5:4', 'E5:4 A5:4 C#6:4 G5:4')[i])], 'hunt')
    for q in (186, 252): s.thunder(at(q), .8, 1.3)
    s.boom(at(294), .5, .6)
    for k, q in enumerate((330, 366, 402)): s.toll(at(q), 38 - k, 1., 1.42); s.boom(at(q), .3, .15)
    for q in range(300, 330, 6): s.pluck(at(q), 50 + (q - 300) // 6, .16)
    rise(s, at(414), 25 * P, 40, 60, .3)
    tune(s, at(440), 144, TOCCATA[:4], 'toccata')                                            # down through the castle
    s.boom(at(584), .8, .9); s.wind(at(590), 4.2, .15)
    for q in (612, 640, 668): s.kick(at(q), .4); s.kick(at(q + 7), .3)
    s.organ(at(636), 50 * P, 57, .16, 5); s.lead(at(690), 28 * P, 62, .22, 1); s.thunder(at(716), .9, 1.)
    tune(s, at(740), 192, TOCCATA[4:] + TOCCATA[2:4], 'toccata', 0)                          # those who guard it
    for i in range(6): s.boom(at(740 + 32 * i), .5, .25)
    s.toll(at(934), 38, 1., 2.2); rise(s, at(950), 60 * P, 38, 70, .34); s.boom(at(1012), .5, .6)     # over it goes
    for i, m in enumerate((50, 57, 62, 65, 69, 74)): s.organ(at(1018 + 3 * i), (n - 1018 - 3 * i) * P, m, .15, 5 + i * .1, i % 2)
    s.thunder(at(1020), 1., 1.2); s.boom(at(1020), .8, .9)
def rise(s, at, d, a, b, g): s.tone(6.5, 1, at, d, lambda q: hz(a + (b - a) * q / d), lambda q: .03 + 1.3 * g * (q / d) ** 1.4)
def title(s, t0, n, at): tune(s, t0, n, VESPERS, 'vespers'); s.toll(at(0), 38, .8, 1.6); s.toll(at(n // 2), 38, .7, 1.6); s.thunder(at(n // 2 + 10), .45, 1.2)
def title2(s, t0, n, at): tune(s, t0, n, VESPERS[4:], 'vespers'); s.toll(at(0), 38, .8, 1.6)
def story(s, t0, n, at): tune(s, t0, 880, LAMENT, 'lament', 0, 11); s.wind(at(0), 190 * P, .14); tune(s, at(945), 144, VESPERS[:2], 'vespers', 0, 2, 1)
def keep(s, t0, n, at): tune(s, t0, n, HUNT, 'hunt', 0, max(2, round(n / 45)))
def lesson(s, t0, n, at): tune(s, t0, n, HUNT[4:] + HUNT[:4], 'hunt', 0, max(2, round(n / 45)))
def bell(s, t0, n, at):
    """the tune; the bell; and the same tune the other way up"""
    k = 170; tune(s, t0, k, VESPERS[:4], 'vespers', 0, 4, 1); s.toll(at(k), 38, 1., 2.4); rise(s, at(k + 14), 50 * P, 38, 66, .3); s.boom(at(k + 66), .6, .8); tune(s, at(k + 70), n - k - 70, over(VESPERS[:4]), 'vespers', 0, 4, 1)
def turned(s, t0, n, at): tune(s, t0, n, over(HUNT), 'hunt', 0, max(2, round(n / 45)))
def shapes(s, t0, n, at): tune(s, t0, n, ROAD, 'wings', -2, max(2, round(n / 45)))
def guardians(s, t0, n, at): tune(s, t0, n, TOCCATA, 'toccata', 0, n // 40)
def fights(s, t0, n, at): tune(s, t0, n, TOCCATA[4:] + TOCCATA[:4], 'toccata', 2, max(2, round(n / 40)))
def wings(s, t0, n, at): k = n // 40; [tune(s, at(40 * i), 40, [WINGS[i % 4]], 'wings', (0, 0, 0, 0, 2, 2, 2, 2, 3, 3, 3, 3, 5, 5, 5, 5)[i % 16]) for i in range(k)]
MARCH2 = [('Fm', 'Ab5:4 F5:4 C5:4 F5:2 Ab5:2'), ('Cm', 'G5:4 Eb5:4 C5:4 D5:2 Eb5:2'), ('G7', 'F5:4 D5:4 B4:4 D5:2 F5:2'), ('Cm', 'Eb5:4 D5:4 C5:6 r:2')]
LEAP = [('GM', 'B4:4 D5:4 G5:8'), ('CM', 'E5:4 G5:4 C6:8'), ('DM', 'A5:6 F#5:2 D5:8')]
LAST = 384                                                                                 # the last page goes round (endings.py, PAGE)
def out(s, t0, n, at):
    """to the picture: tools/endings.py, CUTS3"""
    k = n - LAST; s.pad(at(0), 106 * P, (50, 57, 62, 65), .15); [s.organ(at(q), d * P, m - 12, .17, 5) for q, d, m in ((8, 22, 69), (32, 12, 74), (46, 12, 72), (60, 40, 69), (104, 30, 70), (136, 34, 69))]
    for q in (4, 34, 64, 94, 122, 146): s.kick(at(q), .3); s.kick(at(q + 6), .22)            # a heart, and then none
    s.pad(at(108), 62 * P, (45, 57, 61, 64), .14); s.noise(6, 0, at(158), 15 * P, 900, 2600, lambda q: .34 * np.sin(np.pi * np.clip(q / (15 * P), 0, 1))); s.wind(at(178), 34 * P, .13)
    tune(s, at(215), 135, [('Dm', 'A5:8 F5:8'), ('Gm', 'D5:8 Bb4:8'), ('A7', 'C#5:8 A4:8')], 'lament', 0, 3, 1); [s.toll(at(q), m, .55, 1.6) for q, m in ((217, 38), (262, 38), (307, 38))]     # the windows go
    tune(s, at(350), 229, over(LAMENT[:4]), 'dawn', 0, 4, 1); [s.bell(at(358 + 26 * i), (62, 66, 69, 74, 66, 69, 74, 78)[i], .16) for i in range(8)]                  # they are let go
    s.whale(at(585), 1.2, 45, 38, .3); tune(s, at(613), 132, TOCCATA[4:8], 'toccata', 0, 4); s.thunder(at(745), .6, 1.7); s.wind(at(752), 40 * P, .15)                                           # and it falls
    s.pad(at(794), 104 * P, (38, 50, 57, 62), .14); [s.organ(at(q), 24 * P, m, .12, 4) for q, m in ((812, 57), (836, 53), (860, 50))]; s.pad(at(902), 42 * P, (50, 57, 62, 66), .17); rise(s, at(916), 28 * P, 50, 74, .12)
    tune(s, at(944), k - 944, DAWN, 'dawn', 0, 4, 1); tune(s, at(k), LAST, DAWN, 'dawn')
def burn(s, t0, n, at):
    k = n - LAST; s.pad(at(0), 56 * P, (48, 55, 60, 63), .13); [s.pluck(at(4 + 7 * i), (60, 63, 67, 72, 67, 63, 60, 55)[i], .16) for i in range(8)]; s.whale(at(60), 1.6, 48, 36, .4); tune(s, at(67), 48, MARCH[:1], 'march', 0, 1, 1)
    tune(s, at(115), 190, MARCH, 'march', 0, 4); rise(s, at(306), 58 * P, 36, 60, .3); s.pad(at(306), 58 * P, (48, 55, 60), .10)                                             # up the nave; the crown
    s.toll(at(365), 36, 1., 2.4); [s.organ(at(379 + 2 * i), (430 - 379 - 2 * i) * P, m, .17, 5 + .1 * i, i % 2) for i, m in enumerate((48, 55, 60, 63, 67))]; [s.kick(at(q), .4) for q in (391, 404, 417)]
    tune(s, at(430), 156, TOCCATA[:3], 'toccata', -2, 3); tune(s, at(586), 202, TOCCATA[4:8] + TOCCATA[3:4], 'toccata', -2, 5); [s.thunder(at(q), .8, 1.3) for q in (610, 691, 743)]              # the court; the sea lets go
    rise(s, at(788), 46 * P, 40, 72, .3); s.wind(at(788), 48 * P, .2); tune(s, at(838), k - 838, [('Cm', 'C5:8 G4:8'), ('G7', 'Ab4:4 G4:12')], 'march', 0, 2, 1); tune(s, at(k), LAST, MARCH + MARCH2, 'march')
def carry(s, t0, n, at):
    k = n - LAST; tune(s, t0, 120, over(VESPERS)[:3], 'lament', 0, 3, 1); s.pad(at(120), 92 * P, (50, 55, 59, 62), .12); [s.bell(at(124 + 7 * i), (67, 71, 74, 79, 74, 71, 74, 79, 83, 79, 74, 79)[i] - 12, .17) for i in range(12)]      # a small light
    tune(s, at(215), 200, HUNT[:4] + TOCCATA[7:8], 'hunt', 0, 5); s.boom(at(414), .7, .9); s.wind(at(424), 40 * P, .14); tune(s, at(424), 141, LEAP, 'dawn', 0, 3)                             # run; and nothing underneath
    tune(s, at(565), 135, LAMENT[4:7], 'lament', 0, 3, 1); tune(s, at(700), 92, ROAD, 'road', 0, 2, 1); tune(s, at(792), 92, ROAD[2:4], 'road', 0, 2); tune(s, at(884), k - 884, ROAD[4:7], 'road', 0, 3, 1); tune(s, at(k), LAST, ROAD, 'road')
# ------------------------------------------------------------------------------------------------ what the pictures sound like: the game's own effects (F_ in main.asm), as this voice says them
FX = {1: lambda s, t: s.hat(t, .07), 2: lambda s, t: s.shot(t, .2), 3: lambda s, t: (s.kick(t, .4), s.pluck(t + .04, 64, .2, 6.5)), 4: lambda s, t: s.boom(t, .3, .2), 5: lambda s, t: [s.bell(t + .07 * i, m, .3) for i, m in enumerate((62, 66, 69, 74))], 6: lambda s, t: s.boom(t, .4, .3), 7: lambda s, t: s.tone(6.4, 1, t, .11, lambda q: 220 + 1500 * q, fall(.3, .12, .06)),
    8: lambda s, t: s.boom(t, .15, .1), 9: lambda s, t: s.boom(t, .6, .6), 10: lambda s, t: s.kick(t, .3), 11: lambda s, t: s.boom(t, .3, .3), 12: lambda s, t: [s.hat(t + .05 * i, .1) for i in range(5)], 14: lambda s, t: s.toll(t, 50, .5, .9), 15: lambda s, t: s.pluck(t, 71, .2, 6.5), 16: lambda s, t: s.pluck(t, 69, .3, 7), 17: lambda s, t: s.shot(t, .25), 18: lambda s, t: s.pluck(t, 72, .2, 5),
    19: lambda s, t: [s.bell(t + .06 * i, m, .3) for i, m in enumerate((62, 65, 69, 74))], 20: lambda s, t: s.whale(t, .8, 66, 60, .25), 21: lambda s, t: [s.organ(t, .5, m, .3, 7, i % 2) for i, m in enumerate((50, 57))], 22: lambda s, t: s.noise(7, 0, t, .4, 1500, 500, fall(.3, .05, .15)), 23: lambda s, t: s.bubble(t, 62, .2), 24: lambda s, t: s.whale(t, .5, 58, 56, .35), 25: lambda s, t: (s.bell(t, 71, .3), s.bell(t + .2, 67, .3)), 26: lambda s, t: s.wind(t, 1.5, .25), 99: lambda s, t: s.toll(t, 38, 1., 1.7)}
def test(s, t0, n, at): import voices; voices.count(s, t0, n, at)                              # the sound page's last test
def play(parts, cues):
    """parts: [(which of the above, pictures)]; cues: (picture, effect)  -> all of it, noted down (finish() makes sound of it)"""
    s = Tape(sum(n for _, n in parts)); a = 0
    for f, n in parts: t0 = a * P; s.root = 38; globals()[f](s, t0, n, lambda q, t0=t0: t0 + q * P); a += n
    s.root = 38; [FX[k](s, q * P) for q, k in cues if k in FX]; return s
LENGTHS = dict(intro=1080, title=399, title2=201, story=1095, keep=360, lesson=270, bell=411, turned=270, shapes=360, guardians=720, fights=360, wings=640, out=1488, burn=1332, carry=1398)
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for n in sys.argv[1:] or LENGTHS:
        s = play([(n, LENGTHS[n])], []); y = s.finish(); o = s.over; save('build/score_%s.wav' % n, y.astype(float)); e = edge(y); t = s.finish(True)
        print('%-9s %5.1f s; over 4 kHz: %.1f dB, worst %.1f; two at once too many %.1f%% (tape %.1f%%); voices sounding %.1f, notes without one %d' % (n, len(y) / FS, np.median(e), e.max(), 100 * o, 100 * s.over, s.used[:, :s.n].sum(0).mean(), len(s.lost)), flush=True)
