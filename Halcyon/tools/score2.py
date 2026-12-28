"""The music of tools/scenes2.py: the attract sequence, the title, the story, the moorings, the ebb and the two ends.  Written with the voices of score.py (nothing is ever rounded)"""
import numpy as np, songs as M, score as S
from score import Mix, drums, crickets, surf, call, snap, hz, PIC
TRI = dict(C=(64, 67), F=(65, 69), G=(62, 67), A=(64, 69))                                                                    # two notes of each chord, round the middle
def under(n, ch):
    """the chord's note next below the tune's, a third or more away"""
    r = {'C': (0, 4, 7), 'F': (5, 9, 0), 'G': (7, 11, 2), 'A': (9, 0, 4)}[ch]; k = n - 3
    while k % 12 not in r: k -= 1
    return k
def T(m, bars, p, d, lead=(.3, .08, .22), bass=(.26, .07, .2), tr=0, echo=0, sparkle=None, dr=None, har=1, w=.1):
    """bars of the shanty, from picture p, over d pictures.  har 1: the chord on the off beats, like a squeezebox; 2: a second fiddle under the tune as well; 0: neither"""
    a, b = M.tune(*bars); st = d / (12 * len(bars)); m.lines(a, b, p, st, tr, lead, bass, echo, sparkle); dr and drums(m, p, st, len(bars) * 12 // len(dr), dr); H = ''.join(M.HARM[x] for x in bars)
    if har:
        for i, c in enumerate(H):
            for k in (2, 5): q = p + (i * 6 + k) * st; m.soft(m.c, q, st * .95, TRI[c][0] + tr, w, .03, .12); har == 1 and m.soft(m.d, q, st * .95, TRI[c][1] + tr, w, .03, .12)
    if har == 2:
        q = p
        for n, l in M.notes(a, tr):
            if n: m.soft(m.d, q, l * st * .95, under(n, H[min(len(H) - 1, int((q - p) / st + .01) // 6)]), w, .03, .2)
            q += l * st
def creak(m, p, d=8, f=210): m.slide(m.a, p, d * .45, f, f * 1.35, .12); m.slide(m.a, p + d * .5, d * .4, f * 1.25, f * .9, .1)
def snapp(m, p): m.noise(m.a, p, 2.2, 6500, 1500, .8); m.slide(m.b, p, 4, 520, 90, .4)
def bubble(m, p, f=420): m.slide(m.a, p, 1.1, f, f * 2.1, .3)
def gulls(m, p): m.slide(m.a, p, 2.2, 1500, 900, .3); m.slide(m.a, p + 2.6, 2.6, 1400, 800, .3)
def splash(m, p): m.noise(m.b, p, 9, 3800, 500, .85)
def drone(m, v, p, d, f0, f1, w0, w1): D = d * PIC; m.tone(v, p, d, lambda q: f0 * (f1 / f0) ** (q / D), lambda q: w0 + (w1 - w0) * q / D)
def rope(m):
    drone(m, m.b, 2, 100, 49, 65.4, .02, .3)                                                                      # it comes up
    m.lines('G3 6 C4 6 D4 6 G4 9', '', 14, 5., 0, (.24, .04, .7)); [m.pad(p, d, a, b) for p, d, a, b in ((20, 40, 60, 67), (60, 44, 62, 67), (104, 66, 64, 72))]; drone(m, m.b, 104, 68, 65.4, 98, .22, .34)
    for i, p in enumerate((106, 118, 130, 141, 151)): creak(m, p, 9, 180 + i * 22)
    m.noise(m.a, 160, 14, 700, 4200)
    splash(m, 176); [m.pad(p, 34, a, b, .08) for p, a, b in ((190, 63, 67), (226, 60, 65), (262, 58, 63), (296, 56, 62))]; drone(m, m.b, 186, 130, 82, 41, .3, .24)                                                          # down
    r = np.random.RandomState(4)
    for i in range(11): bubble(m, 186 + i * 3.1 + r.rand(), 340 + r.randint(0, 260))
    call(m, 222, 56, (110, 165, 147, 98), .3, 4.)
    for i in range(6): bubble(m, 281 + i * 3.3, 300 + r.randint(0, 200))
    for p in (300, 304, 312, 316): m.kick(p, .9)
    for p in (322, 334, 346, 356, 366, 374, 384, 390): m.kick(p, 1.); m.kick(p + 3, .8)                              # a heart, or something like one
    for i, p in enumerate((342, 364, 382, 396)): snapp(m, p); creak(m, p - 11, 9, 260 + 40 * i)
    m.boom(400, 1.); m.pad(428, 36, 64, 67, .11); m.pad(464, 38, 67, 71, .12); m.lines('C5 E5 G5 C6 G5 E5 C6 9', '', 426, 2.6, 0, (.36, .06, .3))                              # and she is off
    drone(m, m.b, 428, 74, 98, 240, .1, .34); m.noise(m.a, 462, 40, 260, 6200); m.boom(502, 1.)
    T(m, (1, 3, 2, 4, 6), 512, 188, (.34, .1, .24), (.3, .08, .22), dr='K.HS.HK.HS.H', har=2)
    for i, (a, b) in enumerate((('C5 E5 G5 E5 C5 E5 G5 C6', 'C3 3 G3 3 C3 2'), ('F4 A4 C5 A4 F4 A4 C5 F5', 'F2 3 C3 3 F2 2'), ('A4 C5 E5 C5 A4 C5 E5 A5', 'A2 3 E3 3 A2 2'), ('G4 B4 D5 B4 G4 B4 D5 G5', 'G2 3 D3 3 G2 2'), ('A4 C5 E5 C5 A4 C5 E5 A5', 'A2 3 E3 3 A2 2'), ('F4 A4 C5 A4 F4 A4 C5 F5', 'F2 3 C3 3 F2 2'), ('D5 F5 A5 F5 D5 F5 A5 D6', 'D3 3 A2 3 D3 2'), ('G4 B4 D5 G5 B4 D5 G5 B5', 'G2 2 G2 2 G2 2 G2 2'))): m.lines(a, b, 700 + i * 18, 2.25, 0, (.46, .12, .16), (.42, .1, .2)); m.kick(700 + i * 18, 1.1); m.soft(m.c, 700 + i * 18, 17, (64, 65, 64, 62, 64, 65, 65, 62)[i], .11, .05, .4); m.soft(m.d, 700 + i * 18, 17, (67, 69, 69, 67, 69, 69, 69, 67)[i], .11, .05, .4); m.snare(709 + i * 18)
    m.lines('C6 9', 'C3 9', 844, .6)
def title(m):
    T(m, (1, 2, 3, 4), 0, 150, (.34, .07, .26), (.28, .05, .24), dr='K.....K.....')
    T(m, (1, 2, 5, 6), 150, 150, (.34, .1, .24), (.3, .08, .22), sparkle=(0, 4, 7), dr='K..H..K..H..')
    T(m, (7, 8, 5, 6), 300, 150, (.34, .1, .24), (.3, .08, .22), dr='K.HS.HK.HS.H', har=2); T(m, (1, 3, 7, 6), 450, 148, (.34, .1, .24), (.3, .08, .22), sparkle=(0, 4, 7), dr='K..S..K..S..')
    for i in range(7): m.kick(18 + i * 7, .9)
def moorings(m):
    T(m, (1, 2, 3, 4), 2, 186, (.26, .04, .16), (.18, .03, .2), tr=0)
    for i in range(5): m.slide(m.a, 230 - 190 + i * 14, 2.5, 500 + i * 60, 900 + i * 60, .3)
    T(m, (1, 2, 7, 6), 190, 178, (.36, .06, .2), (.3, .05, .2), dr='K.....H.....')
    for i in range(5): m.snare(190 + 25 + i * 20)
    m.lines('A4 3 G#4 3 A4 3 F4 3 E4 6 D4 3 F4 3 E4 3 D#4 3 E4 9 A4 3 E4 6', 'A2 6 F2 6 E2 6 D3 6 E2 6 A2 6 E2 6 A2 6', 372, 3.8, 0, (.3, .06, .4), (.28, .06, .3)); [m.pad(372 + i * 23, 23, a, b, .08) for i, (a, b) in enumerate(((60, 64), (57, 60), (59, 62), (57, 62), (56, 59), (60, 64), (56, 62), (57, 64)))]
    for p in (410, 428, 446): snapp(m, p)
    for i, p in enumerate((462, 482, 500, 516, 530, 542, 552)): m.noise(m.b, p, 9, 700 + i * 120, 260, None)
    m.lines('E4 3 D4 3 C4 3 A3 3 G3 6 C4 3 D4 3 E4 6', 'C3 6 F2 6 G2 6 F2 6 C3 6', 564, 4.6, 0, (.26, .05, .4), (.26, .05, .5)); [m.pad(564 + i * 27, 27, a, b, .08) for i, (a, b) in enumerate(((64, 67), (60, 65), (59, 62)))]; m.slide(m.a, 620, 9, 900, 300, .3); m.noise(m.b, 661, 4, 1800, 500, .8)
    m.lines('C6 E6 G6', '', 664, 1.6, 0, (.2, .03, .2)); crickets(m, 676, 46)
    T(m, (7, 8, 5, 6), 734, 140, (.34, .1, .24), (.3, .08, .22), dr='K.HS.HK.HS.H')
def howto(m):
    T(m, (1, 2, 3), 2, 138, dr='K..H..K..H..'); T(m, (1, 3, 6), 140, 140, (.46, .1, .24), sparkle=(0, 4, 7), dr='K..H..K..H..'); T(m, (7, 8, 6), 280, 140, (.48, .12, .24), dr='K.HS.HK.HS.H')
    m.slide(m.a, 334, 13, 400, 1100, .36); m.slide(m.a, 350, 17, 1100, 420, .36); m.boom(368, .3)
    T(m, (1, 2), 420, 90, dr='K..H..K..H..'); m.noise(m.a, 458, 4, 2200, 7000); m.snare(463); m.slide(m.a, 465, 6, 900, 300, .4)
    m.lines('G4 3 C5 9', 'C3 6 G2 6', 512, 3.6, 0, (.5, .24, .9), (.4, .1, .4)); m.noise(m.b, 560, 36, 260, 1500)
def winding(m):
    for i, p in enumerate((3, 14, 25, 35, 43)): creak(m, p, 9, 170 + i * 26); m.kick(p + 5, .6)
    m.noise(m.a, 47, 5, 900, 5000)
def moor(w):
    def f(m):
        winding(m); m.boom(52, .8); m.lines(('C4 E4 G4 C5', 'D4 F4 A4 D5', 'E4 G4 C5 E5', 'F4 A4 C5 F5', 'G4 B4 D5 G5')[w - 1] + ' 9', ('C3', 'D3', 'C3', 'F2', 'G2')[w - 1] + ' 12', 54, 1.6, 0, (.5, .12, .3), (.46, .1, .4))
        T(m, ((3, 6), (2, 6), (5, 6), (7, 6), (8, 6))[w - 1], 82, 103, (.32, .07, .3), (.28, .06, .3))
        if w == 1: m.noise(m.b, 80, 40, 1500, 260, .8)
        if w == 2: [gulls(m, 94 + i * 17) for i in range(4)]
        if w == 3: [m.tone(m.a, 93 + i * 9, 2.6, lambda q, k=i: (170 + 25 * (k % 3)) * (1 + .5 * (np.floor(q * 40) % 2)), .3) for i in range(9)]
        if w == 4: [(m.tone(m.a, p, d, 110., .4), m.tone(m.b, p, d, 131., .4)) for p, d in ((98, 14), (118, 34))]
        if w == 5: m.noise(m.b, 78, 30, 700, 120, None)
    return f
def ebb(m):
    m.noise(m.a, 5, 6, 600, 1500, .7); [(m.tone(m.a, p, d, lambda t, a=n: hz(a) * (1 - .06 * np.exp(-t * 14)), .36), m.tone(m.b, p, d, hz(n - 12), .3)) for n, p, d in ((60, 14, 22), (67, 38, 14), (72, 54, 40))]
    drone(m, m.b, 100, 130, 130, 33, .5, .3); m.noise(m.a, 100, 122, 1900, 180, .9); m.boom(100, .6)
    m.lines('G4 3 E4 3 D4 3 A3 6 C4 3 D4 3 G3 9', 'C3 9 F2 6 A2 6 G2 12', 236, 3.7, 0, (.3, .05, .5), (.28, .05, .6)); [m.pad(236 + i * 33, 33, a, b, .08) for i, (a, b) in enumerate(((64, 67), (60, 65), (60, 64)))]; call(m, 300, 0.1, (98, 90))
def cadence(m, p): m.pad(p, 13, 64, 67, .1); m.pad(p + 13, 34, 64, 67, .12); m.lines('C5 E5 G5 C6 9', 'C3 3 G2 3 C3 6', p, 4.2, 0, (.34, .1, .5), (.3, .08, .6)); m.crash(p + 12.6, 12)
def endtie(m):
    winding(m); m.boom(52, 1.); m.lines('G4 C5 E5 G5 C6 9', 'C3 13', 54, 2., 0, (.34, .12, .4), (.32, .1, .5)); m.pad(56, 36, 64, 67, .12); surf(m, 92, 60, 1.); surf(m, 150, 56, 1.); m.lines('A4 2 D5 2 E5 2 G5 5', '', 110, 5., 0, (.3, .05, .5)); call(m, 170, 32, (131, 196, 165), .3, 5.)
    T(m, (1, 2, 5, 6), 212, 214, (.32, .05, .4), (.28, .05, .4)); T(m, (1, 2, 3, 4, 5, 6), 430, 188, (.34, .1, .24), (.3, .08, .22), dr='K.HS.HK.HS.H', har=2); cadence(m, 622)
def endgo(m):
    m.lines('C5 3 G4 3 E4 3', 'C3 9', 2, 4., 0, (.3, .05, .4), (.3, .05, .5)); snapp(m, 40); m.boom(40, .8); drone(m, m.a, 48, 38, 100, 420, .1, .4)
    m.lines('G4 3 C5 3 E5 3 G5 3 A5 3 G5 3 E5 3 C6 9', 'C3 6 A2 6 F2 6 C3 3 C3 9', 92, 4.4, 0, (.3, .05, .5), (.28, .05, .5)); [m.pad(92 + i * 27, 27, a, b, .1) for i, (a, b) in enumerate(((60, 64), (60, 64), (60, 65), (64, 67), (64, 67)))]
    T(m, (3, 4, 7, 6), 232, 214, (.36, .07, .34), (.32, .06, .3), dr='K.....H.....'); T(m, (1, 2, 5, 6, 7, 6), 450, 188, (.34, .1, .24), (.3, .08, .22), sparkle=(0, 4, 7), dr='K..H..K..H..'); cadence(m, 642)
def test(m):
    for i, n in enumerate((36, 40, 43, 48, 43, 40)): m.pluck(m.b, 4 + i * 9, 9, n, .4, .1, .3)
    for i, n in enumerate((72, 76, 79, 84, 79, 76, 72, 79)): m.pluck(m.a, 62 + i * 6.5, 6.5, n, .34, .06, .2)
    T(m, (1, 2), 118, 84, (.34, .1, .24), (.3, .08, .22), har=2)
    drums(m, 208, 3.6, 1, 'K.HS.HK.HS.S')
    surf(m, 254, 40, 1.); call(m, 272, 48, (98, 131, 165, 110), .34, 5.)
S.FILM.update(sound0=test, sound1=test, sound2=test, rope=rope, title=title, titlego=title, moorings=moorings, howto=howto, ebb=ebb, endtie=endtie, endgo=endgo, **{'moor%d' % w: moor(w) for w in (1, 2, 3, 4, 5)})
HARMONY = {'sound0', 'sound1', 'sound2', 'rope', 'title', 'titlego', 'moorings', 'howto', 'ebb', 'endtie', 'endgo'} | {'moor%d' % w for w in (1, 2, 3, 4, 5)}
