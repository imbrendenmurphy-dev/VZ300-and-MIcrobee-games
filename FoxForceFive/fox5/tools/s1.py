"""Stage 1, SCRAMBLE: out of the launch tube, a dogfight over Vesper, the bombers, their leader"""
from stagelib import *
from shots import DUST
V = 1.1
F = Rail(lambda k: (2.5 * math.sin(k * .05), 0, k * V), lambda k: (16 * wob(k, 520) + 6 * wob(k, 170, 1), 1 + 5 * wob(k, 260), 20 * wob(k, 300, .6) + 6 * wob(k, 130)))
N1, N2, N3 = 1500, 850, 640
F3 = calm((0, 0, (N1 + N2) * V), V, 4)
F2 = into(later(F, N1), N2, F3)
SUNV = np.array([-.4, .7, -.5])
PX = lambda K: lerp(-90, 60, sm((K - N1 + 120) / 260.))                       # it goes across the sky slowly
def planet(p, c, k, x=-90, y=-330, d=420, r=300):
    stars(p, c, 'YYG'); f = lambda n_, l: .16 * np.sin(n_[..., 0] * 9 + 3 * np.sin(n_[..., 1] * 7)) * (l > .05); sphere(p, c, c.p + np.array((x, y, d)), r, 'BGY', SUNV, 0, f, put_z=False)
def dust(p, k, v, f=F, cols='G'):
    c = f.cam(k, v); DUST.draw(p, c, f.R(k) @ np.array((0, 0, 2.4)), cols)

# ---- the launch tube: shoot the lights
NT = 190; TZ = lambda k: .00001 * k ** 3 + .55 * k + .004 * k * k; TL = 330.
TF = Rail(lambda k: (0, 0, TZ(k)), lambda k: (0, 0, 8 * math.sin(k * .05)))
def tube():
    m = Mesh(); L = []
    for i in range(int(TL // 8)):
        a = i * 8.; P = lambda t, z: (7 * math.cos(t), 5.5 * math.sin(t), z)
        for s in range(8):
            t0, t1 = s * math.pi / 4 + .39, (s + 1) * math.pi / 4 + .39; lit = s in (0, 3)
            m.face([P(t0, a), P(t1, a), P(t1, a + 8), P(t0, a + 8)], ('GY' if i % 2 else 'BG') if lit else ('BRY' if (i + s) % 2 else 'BR'), .5 if lit else .1)
            if i % 3 == 0: m.face([P(t0, a), P(t1, a), tuple(.86 * v for v in P(t1, a)[:2]) + (a,), tuple(.86 * v for v in P(t0, a)[:2]) + (a,)], 'Y', 1)
        if i % 5 == 4: L.append(m.build()); m = Mesh()
    return L + ([m.build()] if m.f else [])
TUBE = tube()
def tscene(q, c, k): [q.draw(m, fog=(25, 150)) for m in TUBE]
def back1(p, c, k): planet(p, c, k, PX(k))
def back2(p, c, k): planet(p, c, k, PX(k + N1))
def back3(p, c, k): planet(p, c, k, 60)
def dust1(p, k, v):
    dust(p, k, v)
    if k < 14: glare(p, 1 - k / 14.)                          # out of the tube into the light
def tpost(p, k, v):
    if 56 <= k < 116: hud.say(p, ['3', '2', '1', 'GO!'][(k - 56) // 15], None, 14, 'Y', 'R')
    if k > NT - 14: glare(p, (k - NT + 14) / 11.)
def lamp():
    m = Mesh(); m.box(-1, -1, -.6, 1, 1, .6, 'GY', .4, 'Y'); return m.build()
LAMP = lamp()
LIGHTS = [T('lamp', LAMP, lambda k, z=z, x=x, y=y: np.array((x, y, z)), 40, NT, 1.0, 1, 1, lambda k: EYE3, near=9, far=120, group='lamps') for x, y, z in ((-4, 3.4, 95), (4, 3.4, 125), (-4.6, -2, 150), (4.6, -2, 175), (0, 4.2, 205), (-4, 3.2, 235))]
EYE3 = np.eye(3)

# ---- the dogfight
def friend(q, c, k, k0, side, n=110, F=F):
    """a fox cuts across, one of them on its tail"""
    u = (k - k0) / n
    if 0 < u < 1:
        P = lambda u: F.G(k, side * (-40 + 80 * u), 6 * math.sin(u * 7) + 1, 24 + 10 * u); v = P(u + .02) - P(u - .02); q.draw(FOX, P(u), facing(v, side * 40 * math.sin(u * 9)), 1.15, amb=.3, flat=30)
def tail(k0, side, n=110):
    def path(u): q = (u - 13) / n; return side * (-40 + 80 * q), 6 * math.sin(q * 7) + 2, 24 + 10 * q
    return flier(F, 'shrike', path, k0, n + 14, .2, 1.6, 2, 5, (50,))
def carrier(q, c, k, x, y, d, a, s=1.0, F=F):
    q.draw(CAR, F.G(k, x, y, d), F.R(k) @ rot(a, 0, -6), s, amb=.18)
def scene1(q, c, k):
    if k < 460: carrier(q, c, k, -15 + .02 * k - 150 * sm((k - 330) / 130.), 13 + .012 * k, 70 + k * .22, 8)
    friend(q, c, k, 560, 1); friend(q, c, k, 1090, -1)
def bare(L):
    """these carry no shield cell: three in the whole stage are enough"""
    for t in L: t.cell = False
    return L
L1 = (cross(F, 60, 1) + cross(F, 105, -1, 3) + chase(F, 150, 1) + strafe(F, 205, -1) + pair(F, 290) + vee(F, 330, 6, 0) + chase(F, 400, -1) + strafe(F, 470, 1) + wheel(F, 470, 6.5, 1) + [tail(560, 1)] + snake(F, 650, 1) + chase(F, 700, 1) + chase(F, 712, -1, d=34)
      + burst(F, 800, 6) + strafe(F, 850, -1) + pair(F, 905, 28) + over(F, 950) + rook(F, 625, 180, -6, 2) + bare(rook(F, 1215, 185, 6, 1)) + strafe(F, 1010, 1) + snake(F, 1040, -1) + [tail(1090, -1)] + vee(F, 1160, 7, 2) + chase(F, 1190, 1) + chase(F, 1205, -1, d=35) + wheel(F, 1300, 7, 3) + strafe(F, 1330, -1) + strafe(F, 1360, 1))
R1 = {10: (0, 'FOX FORCE, SOUND OFF.', 'FIVE, YOU ARE WITH ME.'), 180: (3, 'HOLD THE TRIGGER, BUT', 'WATCH YOUR HEAT.'), 555: (1, 'BEHIND ME! SHOOT PAST', 'ME, KIT. I WILL DUCK.'), 660: (2, 'SOME ROOKS CARRY SHIELD', 'CELLS. BREAK IT, CATCH IT.'), 840: (0, 'STUCK? W OR BUTTON TWO', 'CALLS ONE OF US IN.'), 1085: (1, 'NOT AGAIN! ON MY TAIL!', 'GET IT OFF!')}

# ---- the bombers go for the carrier
OX = lambda k: 140 * (1 - sm(k / 120.)) + 140 * sm((k - N2 + 120) / 115.)                  # it comes into sight, and we leave it behind
def scene2(q, c, k):
    carrier(q, c, k, 12 - .012 * k + OX(k), 9 + 2 * wob(k, 300), 92 - .03 * k, -58 + .03 * k, 1.0, F2); friend(q, c, k, 420, 1, F=F2)
def bshots(p, k, v):
    """what the bombers send at the carrier"""
    c = F2.cam(k, v); e = c.pt(F2.G(k, 12 - .012 * k + OX(k), 9, 92 - .03 * k))
    for i in range(3 if OX(k) < 12 else 0):
        u = (k * .9 + i * 23) % 70 / 22.
        if u < 1 and e: s = c.pt(F2.G(k, -10 + 9 * i, -3, 40)); p.line(lerp(s[0], e[0], u), lerp(s[1], e[1], u), lerp(s[0], e[0], min(1, u + .16)), lerp(s[1], e[1], min(1, u + .16)), 'Y', 1.2, .6)
        elif u < 1.6 and e: boom(p, e[0] + 9 * i - 9, e[1], 9, (u - 1) / .6, i)
    dust(p, k, v, F2)
L2 = bare(rook(F2, 20, 210, 7, 0)) + rook(F2, 150, 210, -7, 3, 33) + pair(F2, 190) + bare(rook(F2, 300, 210, 8, -2, 31) + rook(F2, 312, 215, -8, 4, 36)) + strafe(F2, 330, 1) + snake(F2, 420, 1) + rook(F2, 480, 210, 7, 2) + chase(F2, 520, -1) + bare(rook(F2, 590, 220, -7, 0, 32) + rook(F2, 604, 220, 7, 5, 37)) + vee(F2, 690, 6) + strafe(F2, 720, -1)
R2 = {8: (0, 'ROOKS! THEY WANT THE', 'CARRIER. BREAK THEM.'), 300: (2, 'ARMOUR. KEEP SHOOTING', 'UNTIL THEY FOLD.')}

# ---- the lead rook turns to face you
def boss():
    def path(u): d, w = away(u, N3, 26); return 9 * w * math.sin(u * .037), 1 + 4 * w * math.sin(u * .053), d + 6 * w * math.sin(u * .045)
    return flier(F3, 'rook', path, 0, N3, -1.8, 1.75, 38, 50, tuple(range(70, N3 - 60, 22)), bank=6, near=15, job=True)
L3 = [boss()] + vee(F3, 140, 7, 1) + pair(F3, 250) + wheel(F3, 330, 7) + strafe(F3, 480, 1) + strafe(F3, 500, -1)
R3 = {8: (3, 'THAT ONE LEADS THEM.', 'IT HAS SEEN YOU.')}
SEGS = [Seg('tube', NT, TF, LIGHTS, 1, 0, None, tscene, tpost, radio={70: (0, 'WARM YOUR GUNS UP.', 'THE LIGHTS ARE YOURS.')}, next='dog', title=(1, 'SCRAMBLE'), note=lambda k: 26 + k * .2),
        Seg('dog', N1, F, L1, 1, 0, back1, scene1, dust1, radio=R1, next='bombers', chk='dog', cuts=(780,), red=True),
        Seg('bombers', N2, F2, L2, 1, 0, back2, scene2, bshots, radio=R2, next='lead', chk='bombers', red=True),
        Seg('lead', N3, F3, L3, 1, 0, back3, None, lambda p, k, v: dust(p, k, v, F3), radio=R3, next=None, alt='lead', flags=1, boss='rook', chk='lead', red=True)]
