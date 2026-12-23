"""Stage 5, GHOST LIGHT: a duel in a cloud that glows"""
from stagelib import *
from shots import DUST
V = 1.3
F = Rail(lambda k: (0, 0, k * V), lambda k: (22 * wob(k, 300) + 8 * wob(k, 170), 8 * wob(k, 210), 26 * wob(k, 300, .8) + 6 * wob(k, 120)))
N1, N2, N3, N4 = 850, 640, 640, 704
FB = calm((0, 0, N1 * V), V, 0, 0, (16, 6, 20))             # the three duels
F1 = into(F, N1, FB)
EYE = lambda k: sm(k / 64.) * sm((N4 - k) / 64.)             # it opens, and closes before we come round again
def cloud(base=lambda k: .43, storm=.4, drift=lambda k: N1 * .006):
    def back(p, c, k):
        j = (k + 52) % 97                                      # (never lightning where two segments meet)
        D = np.stack([(XC - c.cx) / c.f, -(YC - c.cy) / (c.f * ASP), np.ones((H, W))], -1) @ c.R.T; D /= np.linalg.norm(D, axis=-1)[..., None]; x, y = D[..., 0], D[..., 1]; vis = YY < ROWS
        w = np.sin(x * 5 + 1.5 * np.sin(y * 6) + drift(k)) + .8 * np.sin(y * 9 + 2 * np.sin(x * 4 + 1)) + .5 * np.sin(x * 17 + y * 11) + .35 * np.sin(y * 23 - x * 9); f = storm * (j < 5) * (1 - j / 5.)
        p.paint(vis, np.clip(base(k) + .17 * w + f, 0, 1), 'MMMOO')
        if j < 4 and storm:                             # lightning
            r = np.random.default_rng((k + 52) // 97); X = r.uniform(15, 113); Y = 0
            for _ in range(9): X1, Y1 = X + r.uniform(-9, 9), Y + 6; p.line(X, Y, X1, Y1, X1 if 0 else 'W', .8) if False else p.line(X, Y, X1, Y1, 'W', .8); X, Y = X1, Y1
        stars(p, c, 'W', .25)
    return back
def dust(p, k, v, F=FB): DUST.draw(p, F.cam(k, v), F.R(k) @ np.array((0, 0, 2.8)), 'W')
# ---- into the cloud
def hulk(q, c, k):
    """dead ships that hang in it"""
    for i, (z, x, y, m) in enumerate(((190, -30, 8, CAR), (470, 95, -48, CON), (760, -26, -12, CAR), (980, 24, 12, CAR))):
        if -40 < z - k * V < 230: q.draw(m, (x, y, z), rot(40 * i + 15 + k * .05, 10 * i, 50 - 30 * i), .8 if m is CON else 1.2, amb=.1, swap={a: b.replace('C', 'O') for a, b in M.SWAP1.items()}, fog=(60, 240))
L1 = chase(F1, 60, 1) + strafe(F1, 130, -1) + snake(F1, 190, 1) + pair(F1, 290) + burst(F1, 330, 7) + chase(F1, 400, -1) + chase(F1, 412, 1, d=35) + strafe(F1, 480, 1) + wheel(F1, 520, 7) + cross(F1, 610, 1, 3, slope=6) + cross(F1, 625, -1, -3, slope=-6) + strafe(F1, 660, -1) + strafe(F1, 690, 1) + over(F1, 690) + rook(F1, 215, 185, 6, 1) + rook(F1, 545, 185, -6, 2)
R1 = {10: (3, 'NO RADAR IN HERE. USE', 'YOUR EYES.'), 330: (1, 'DID YOU SEE THAT? IT', 'WAS BLACK. IT WAS FAST.'), 640: (5, 'ONLY FIVE OF YOU LEFT?', 'NO. I COUNT FOUR.')}
TL = {'BRY': 'C', 'BR': 'C', 'RY': 'CCCW', 'Y': 'M', 'G': 'W', 'R': 'C', 'W': 'M', 'YRB': 'CCC', 'BGY': 'C', 'RGY': 'CCCW', 'B': 'M'}
def talon(n, hp, near, every, wx=13, px=74, wy=5.5, py=48, size=1.5, pts=100, job=True, roll=5., ph=0., F=FB):
    """it is never where it was"""
    def at(k): d, w = away(k, n, near + 16, 60, 45); return F.G(k, w * (wx * math.sin(k * 2 * math.pi / px + ph) + 4 * math.sin(k * .21 + ph)), w * wy * math.sin(k * 2 * math.pi / py + .5 + ph), d - 14 * w * math.exp(-(((k + 30 * ph) % 110 - 60) / 18.) ** 2))
    return T('talon', TAL, at, 0, n, size, hp, pts, lambda k: F.R(k) @ rot(180 + 26 * math.cos(k * 2 * math.pi / px + ph), 0, k * roll), tuple(range(46, n - 40, every)), near=9, job=job, liv=TL)
# ---- the first pass
L2 = [talon(N2, 24, 14, 26)] + strafe(FB, 150, 1) + strafe(FB, 320, -1)
R2 = {8: (0, 'THE TALON. IT IS YOURS,', 'KIT. WE COVER YOU.')}
# ---- three of it: two are only light.  They break at a touch
L3 = [talon(N3, 28, 18, 22)] + [talon(N3, 2, 18, 60, size=1.5, pts=2, job=False, ph=p, roll=r, px=q) for p, r, q in ((2.1, -4, 81), (4.2, 6, 67))] + vee(FB, 220, 8) + vee(FB, 420, 8, 3)
R3 = {8: (3, 'THREE OF THEM? TWO ARE', 'ONLY LIGHT.'), 250: (3, 'THE TRUE ONE IS THE ONE', 'THAT DOES NOT BREAK.')}
# ---- the eye
def eye(p, c, k):
    e = EYE(k); cloud(lambda k: lerp(.43, .34, e), .5)(p, c, k); q = c.pt(c.p + np.array((0, 0, 500.)))
    if q:
        X, Y = XC - q[0], (YC - q[1]) / ASP; g = np.hypot(X, Y); a = np.arctan2(Y, X); m = (YY < ROWS) & (g < 60 * e); p.paint(m & (g > 15 * e), np.clip(.45 + .4 * np.sin(a * 3 + g * .22 - k * .12) - g * .004, 0, 1), 'MOW'); m = (YY < ROWS) & (g <= 15 * e); p.a[m] = IDX['M']
L4 = [talon(N4, 40, 11, 16, 15, 66, 7, 41, 1.6, 200)] + strafe(FB, 180, 1) + burst(FB, 260, 6) + strafe(FB, 420, -1) + burst(FB, 470, 6) + rook(FB, 290, 185, 6, 1, every=200)        # (its shield cell: one each time round)
R4 = {8: (5, 'COME INTO THE EYE THEN.', 'NO ONE LEAVES IT.'), 330: (0, 'IT IS HURT. DO NOT LET', 'IT TURN.')}
SEGS = [Seg('cloud', N1, F1, L1, 1, 1, cloud(drift=lambda k: k * .006), hulk, lambda p, k, v: dust(p, k, v, F1), radio=R1, next='first', chk='cloud', title=(5, 'GHOST LIGHT')),
        Seg('first', N2, FB, L2, 1, 1, cloud(), None, dust, radio=R2, next='mirror', alt='first', flags=1, boss='talon', chk='first'),
        Seg('mirror', N3, FB, L3, 1, 1, cloud(), None, dust, radio=R3, next='eye', alt='mirror', flags=1, boss='talon', chk='mirror'),
        Seg('eye', N4, FB, L4, 1, 1, eye, None, dust, radio=R4, next=None, alt='eye', flags=1, boss='talon', chk='eye')]
