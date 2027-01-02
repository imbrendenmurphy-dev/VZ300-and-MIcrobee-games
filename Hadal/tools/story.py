"""Short films inside a flight, with recorded music of their own (song.py): the one at the end of a mile is beaten and its light goes home; another boat?; no more; and the
one for whoever has found all six lanterns.   py tools/story.py CLIP [STEP] -> build/story_CLIP.png"""
from scene import *
import cine as C, coast as K
CLIPS = [('gone%d' % m, 240) for m in range(1, 7)] + [('cont', 250), ('over', 110), ('all', 420)]
CUT = 104                                                                                  # so long it dies; then its light
def coast(i, share, dawn=0., cloud=1., fire=()):
    """a harbour at night; share: how many of its windows are lit; all: its lighthouse too"""
    T = K.light(); hz = 38; lit = float(share >= 1); an = i * .06 - 1.; K.sky(T, i, hz, 9, 14, 5, cloud, dawn); [T.__iadd__((Y < hz) * .95 * np.exp(-np.hypot((X - x) / 1.5, Y - y) / (3 + u * .8)) * np.exp(-u / 9.)) for x, y, u in fire if u >= 0]; K.beam(T, i, 119, 9.5, an, lit * (1 - .5 * dawn), hz); K.town(T, i, hz, share, 3, day=.5 * dawn); K.rocks(T, i, 121, hz, 14, 4); K.lighthouse(T, i, 119, hz - 2, 21, lit, an, -1); return T, hz
def gone(m, i):
    import stages as S; M = S.MODS[m]; i = int(i); last = M.DEATH - 66
    if i < CUT:
        a, _, css, _ = M.one('x', min(last, i * last // CUT)); a = a.astype(np.uint8).copy(); C.sub(a, 14 + i // 14, 25 + 2 * np.sin(i * .09), t=i)
        if i > CUT - 9: k = (i - CUT + 9) / 9; a[bayer(X, Y) < k] = 1
        return a, css
    q = i - CUT; a = dark(); hb = 66                                                       # the light goes up
    if q < hb or m == 5:
        y = 52 - (.55 * q + .0035 * q * q if m < 5 else 26 * smooth(0, 70, q)); T = K.light(); K.deep(T, i, 64, y, 20 + 6 * np.exp(-q / 9.), -3.2 * q); K.orb(T, 64, y, 10 + np.sin(q * .2) + (14 * float(smooth(30, 110, q)) if m == 5 else 0), i); T += .8 * np.exp(-q / 7.); a = K.dots(T)
        for j in range(22): t = (q * (1 + j % 3 * .4) + j * 9) % 62; x = 64 + (6 + j % 7 * 3) * np.sin(j * 2.4 + t * .07); yy = 56 - t; a[int(yy) % H, int(x)] = 0
        if m < 5: 8 < q < 60 and C.text(a, 'ITS LIGHT GOES HOME', None, 8, 1)
        else: 8 < q < 62 and C.text(a, 'THE HUM HAS STOPPED', None, 7, 1); 70 < q < 128 and C.text(a, 'AND THE LAST LIGHT', None, 7, 1); 84 < q < 128 and C.text(a, 'IS OURS TO CARRY', None, 45, 1)
        fade(a, 1 - smooth(0, 5, q), i)
        if m < 5: fade(a, smooth(hb - 8, hb - 1, q), i)
    else:
        t = q - hb; share = (m + float(smooth(8, 34, t))) / 6; T, hz = coast(i, share); K.sea(T, i, hz); 
        if t < 16: K.orb(T, 64 + 1.5 * t, 46 - t, 8 - t * .35, i)
        a = K.dots(T)
        t > 14 and C.text(a, '%s HARBOUR%s LIT' % ('ONE TWO THREE FOUR FIVE'.split()[m], 'S' if m else ''), None, 49, 1); fade(a, 1 - smooth(0, 6, t), i)
    fade(a, smooth(229, 239, i), i); return a, 0
def F_rays(i): import film as F; return F.rays(i, .3)
def cont(i):
    """will there be another?  ten counts of a second each, while it sinks and something opens its eye"""
    i = int(i); a = dark(); n, t = divmod(i, 25); n = 9 - n; k = i / 250.; y = 12 + 27 * k + 1.5 * np.sin(i * .07); x = 26 + 3 * np.sin(i * .04); lamp = (i // 3) % 7 != 0 if i < 170 else (i // 3) % 3 == 0; T = K.light(); U = K.light(); K.under(U, i, 1 - float(smooth(0, 150, i)), 2 - i * .25); m, r = K.rock(i * .9, 13); e = np.hypot((X - x - 24) / 1.5, Y - y - 5); T[m] = (r * np.clip(1.9 * np.exp(-e / 26), 0, 1) * (1. if lamp else .25) * float(smooth(20, 90, i)))[m]; lamp and K.cone(T, x + 25, y + 5, .8 - .3 * k, .10, .2, 50); a = K.dots(np.maximum(T, U)); motes(a, i % LOOP, 26, 0, 0)
    if i > 150: C.eye(a, 40, 46, float(smooth(150, 215, i)) * .8, i, 17)
    C.sub(a, x, y, t=0)
    for j in range(7): u = (i * 1.1 + j * 13) % 40; a[int(y + 3 - u) % H, int(x + 6 + 3 * np.sin(j * 2 + u * .2))] = 1 if y + 3 - u > 0 else a[int(y + 3 - u) % H, int(x + 6 + 3 * np.sin(j * 2 + u * .2))]
    C.text(a, 'CARRY ON?', 78, 13, 1); C.text(a, str(n), 88, 24, 1, 4 if t < 4 else 3); fade(a, 1 - smooth(0, 9, i), i); return a, 0
def over(i):
    i = int(i); a = dark(); motes(a, i % LOOP, 16, 0, 0); op = .8 * (1 - float(smooth(30, 62, i)))
    if op > .02: C.eye(a, 40, 46, op, i, 17)
    8 < i and C.text(a, 'GAME OVER', None, 16, 1, 2); 34 < i and C.text(a, 'THE LOG KEEPS YOUR BEST', None, 34, 0); fade(a, 1 - smooth(0, 6, i), i); fade(a, smooth(98, 109, i), i); return a, 0
LX = [19 + 18 * k for k in range(6)]
def lantern(a, x, y, lit):
    m = rect(X, Y, x, y, 9, 9); rimmed(a, m, np.full((H, W), .3, np.float32)); g = rect(X, Y, x, y, 6, 5.4); a[g] = 1 if lit else 2; a[(np.abs(X - x) < .7) & g] = 0; t = (np.hypot((X - x), (Y - y + 6) * 1.5) < 4) & (Y < y - 4) & (np.hypot((X - x), (Y - y + 6) * 1.5) > 2.4); a[t] = 0; a[rect(X, Y, x, y - 5, 11, 1.4)] = 1
def allhome(i):
    i = int(i); a = dark()
    if i < 210:
        a[:] = ramp(np.clip(.08 - Y / 500 + F_rays(i), 0, 1), X, Y); motes(a, i % LOOP, 26, 0, 0)
        for k, x in enumerate(LX):
            t = i - 26 - 20 * k; up = 2 * np.sin(i * .06 + k)
            if t > 0: C.glow(a, x, 31 + up, i, .55 + .5 * np.exp(-t / 6.))
            lantern(a, x, 31 + up, t > 0)
        10 < i < 100 and C.text(a, 'SIX LOST LANTERNS', None, 8, 1); 112 < i < 200 and C.text(a, 'AND YOU FOUND THEM ALL', None, 8, 1); fade(a, smooth(198, 209, i), i)
    else:
        t = i - 210; R = [(16 + (k * 41) % 88, 9 + (k * 5) % 7, t - 14 - 24 * k) for k in range(7)]; T, hz = coast(i, 1., 0., 1., R); K.sea(T, i, hz); a = K.dots(T)
        for x, y, u in R: -12 < u < 0 and a.__setitem__((int(y - u * 2.2), x), 1); K.sparks(a, x, y, u, 17, 44)
        for k in range(2):                                                                 # whales, come to look
            q = (t + 60 * k) % 130 / 130; x0 = 24 + 34 * k + 40 * q; h = 6.5 * np.sin(np.pi * q); u = (X - x0) / 13; bk = (np.abs(u) < 1) & (Y > 50 - h * np.clip(1 - u * u, 0, 1) ** .8) & (Y < 50); a[grow(bk) & ~bk & (Y < 51)] = 2; a[bk] = np.where(Y < 51.5 - h * np.clip(1 - u * u, 0, 1) ** .8, 1, 0)[bk]; fl = bk & (np.abs(u + .1) < .16); fn = (np.abs(X - x0 + 2 - (50 - h - Y)) < 1.5) & (Y > 47.5 - h) & (Y < 51 - h) & (h > 3); a[fn] = 0
            if .3 < q < .6: [a.__setitem__((int(50 - h - abs(6 * np.sin((q - .3) / .3 * np.pi + .3 * j)) * (1 - abs(j) * .2)), int(np.clip(x0 + 7 + j * 1.6, 0, 127))), 1) for j in range(-2, 3)]
        30 < t < 120 and C.text(a, 'THE WHOLE COAST IS LIT', None, 2, 1); 128 < t < 200 and C.text(a, 'A FRIEND GOES WITH YOU NOW', None, 2, 1); fade(a, smooth(199, 209, t), i)
    fade(a, 1 - smooth(0, 9, i), i); return a, 0
def one(c, i): return gone(int(c[4:]) - 1, i) if c[:4] == 'gone' else dict(cont=cont, over=over, all=allhome)[c](i)
if __name__ == '__main__':
    import sys; c = sys.argv[1]; st = int(sys.argv[2]) if len(sys.argv) > 2 else 12; L = [q for n, k in CLIPS if n.startswith(c) for q in [(n, i) for i in range(st // 2, k, st)]]; r = [one(*q) for q in L]; png([q[0][6:49] for q in r], [q[1] for q in r], 'build/story_%s.png' % c, 7, 1)
