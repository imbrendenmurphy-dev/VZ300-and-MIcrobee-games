"""fighters.py - Ren, his six opponents and Master Hoshi.

The poses are the VZ300 game's (angles of the limbs, one unit a Microbee pixel); the figures are drawn afresh,
S times larger, at 320 pixels across.  Every part is drawn with a dark line round it, so a limb reads in front of
the body.  A pixel is 0 (nothing), 1 (dark: shows the cell's paper) or 16 + colour."""
import math
import numpy as np
from PIL import Image, ImageDraw
from pal import *

S = 1.2             # size against the VZ300 pictures
SS = 5              # drawn this much larger, then thinned down
OX, CW, CH = 40, 136, 88    # pixel 0 of the fighter's column in the canvas; the canvas
HIPX = 20           # the figures grow about this line
BASE = 85.5         # the soles
TH, SH, TO, UA, FA = 16, 17, 19, 10, 10
HOLE = 1


def dv(a):
    r = math.radians(a); return (math.sin(r), math.cos(r))
def add(p, v, k): return (p[0] + v[0] * k, p[1] + v[1] * k)
def mix(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


class Fig:
    def __init__(self):
        self.im = Image.new('L', (CW * SS, CH * SS), 0); self.d = ImageDraw.Draw(self.im)
    def p(self, q): return ((OX + HIPX + (q[0] - HIPX) * S) * SS, (BASE + (q[1] - 70.2) * S) * SS)
    def disc(self, q, r, c):
        x, y = self.p(q); r *= S * SS; self.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    def ell(self, q, rx, ry, c, o=.9):
        x, y = self.p(q)
        for k, cc in ((o, HOLE), (0, c)):
            if k or cc == c:
                a, b = (rx + k) * S * SS, (ry + k) * S * SS; self.d.ellipse([x - a, y - b, x + a, y + b], fill=cc)
    def cap(self, a, b, r0, r1, c, o=.9):
        """a tapered limb with a dark line round it"""
        for k, cc in ((o, HOLE), (0, c)):
            if k == 0 and cc == HOLE: continue
            n = max(2, int(math.hypot(a[0] - b[0], a[1] - b[1]) * 3))
            for i in range(n + 1): self.disc(mix(a, b, i / n), r0 + (r1 - r0) * i / n + k, cc)
    def poly(self, pts, c, o=.9):
        q = [self.p(x) for x in pts]
        if o:
            w = int(o * 2 * S * SS)
            self.d.polygon(q, fill=HOLE); self.d.line(q + q[:2], fill=HOLE, width=w)
            for x, y in q: self.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=HOLE)
        self.d.polygon(q, fill=c)
    def line(self, pts, c, w=1.0):
        q = [self.p(x) for x in pts]; self.d.line(q, fill=c, width=max(1, int(w * S * SS)), joint='curve')
    def done(self):
        a = np.array(self.im).reshape(CH, SS, CW, SS).transpose(0, 2, 1, 3).reshape(CH, CW, SS * SS)
        lit = (a >= 16).sum(2); op = (a > 0).sum(2); n = SS * SS
        out = np.zeros((CH, CW), np.uint8)
        for y, x in zip(*np.nonzero(op)):
            if lit[y, x] >= n * .46:
                v = a[y, x][a[y, x] >= 16]; out[y, x] = np.bincount(v).argmax()
            elif op[y, x] >= n * .5: out[y, x] = HOLE
        z = out.copy(); l = out >= 16
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = np.roll(np.roll(l, dy, 0), dx, 1)
            if dy == 1: m[0] = 0
            if dy == -1: m[-1] = 0
            z[(out == 0) & m] = HOLE
        return z


def draw(st, hipx, lean, fl, bl, fa, ba, hipy=None, head=0):
    """one figure, facing right"""
    f = Fig(); C = lambda k, d=None: 16 + st.get(k, d if d is not None else st['gi'])
    gi, trim, skin = C('gi'), C('trim'), C('skin', SALMON)
    slv, hand, foot, trou = C('sleeve'), C('hand', st.get('skin', SALMON)), C('foot', st.get('skin', SALMON)), C('trousers')
    b = st.get('bulk', 0); hat = st.get('hat')
    def leg(h, an):
        k = add(h, dv(an[0]), TH); return k, add(k, dv(an[1]), SH)
    if hipy is None: hipy = 68.5 - max(leg((0, 0), fl)[1][1], leg((0, 0), bl)[1][1])
    hip = (hipx, hipy); r = math.radians(lean); tv = (math.sin(r), -math.cos(r)); sv = (-tv[1], tv[0])
    sh = add(hip, tv, TO); r = math.radians(lean + head); hv = (math.sin(r), -math.cos(r)); hs = (-hv[1], hv[0])
    hc = add(sh, hv, 8.0)
    H = lambda x, y: (hc[0] + hs[0] * x - hv[0] * y, hc[1] + hs[1] * x - hv[1] * y)      # head coordinates: x forward, y down

    def arm(an, near):
        s = add(sh, sv, .8 if near else -.6); s = add(s, tv, -1.8)
        e = add(s, dv(an[0]), UA); w = add(e, dv(an[1]), FA); m = mix(e, w, .55)
        f.cap(e, w, 2.1 + b / 3, 1.9 + b / 3, hand)
        f.cap(s, e, 3.4 + b / 2, 2.9 + b / 2, slv); f.cap(e, m, 2.9 + b / 2, 3.1 + b / 2, slv, 0 if st.get('bare') else .9)
        if st.get('bare'): f.cap(s, e, 3.3 + b / 2, 2.6 + b / 2, hand); f.cap(e, w, 2.6 + b / 2, 2.2 + b / 2, hand, 0)
        if 'cuff' in st: f.cap(mix(e, w, .5), mix(e, w, .75), 2.7 + b / 3, 2.7 + b / 3, C('cuff'))
        f.ell(w, 2.7 + b / 3, 2.7 + b / 3, hand, .7)
    def legp(an, near):
        h = add(hip, sv, 1.0 if near else -1.0); k, a = leg(h, an)
        fd = dv(an[1] + 90) if an[1] <= 75 else dv(an[1] + 62)
        if an[1] < -45: fd = dv(an[1] + 60)
        f.cap(add(a, fd, -1), add(a, fd, 4.6), 2.0, 1.5, foot)
        f.cap(k, a, 2.4, 2.0, skin if not st.get('wrap') else C('wrap'))
        f.cap(h, k, 4.2 + b / 2, 3.7 + b / 2, trou)
        e = mix(k, a, st.get('hem', .78)); f.cap(k, e, 3.6 + b / 2, 3.7 + b / 2, trou, 0); f.cap(k, e, 3.5 + b / 2, 3.7 + b / 2, trou, .8)
        f.cap(h, k, 4.1 + b / 2, 3.6 + b / 2, trou, 0)
        if 'guard' in st: f.cap(mix(k, a, .15), mix(k, a, .8), 2.6, 2.2, C('guard'))
        return k, a

    if hat == 'kabuto':                         # the cape
        q = add(hip, sv, -15); cape = C('cape')
        f.poly([add(sh, sv, -3), add(sh, sv, 3), add(hip, sv, 1), add(add(hip, sv, -5), (0, 1), 16), add(add(hip, sv, -12), (0, 1), 13)], cape)
        for t in (.3, .62): f.line([add(sh, sv, -2 + 2 * t), add(add(hip, sv, -12 + 9 * t), (0, 1), 13)], HOLE, .9)
    if hat == 'hood':                           # scarf tails
        f.cap(add(sh, sv, -2), add(add(sh, sv, -13), (0, 1), 3), 1.7, 1.0, trim); f.cap(add(sh, sv, -2), add(add(sh, sv, -11), (0, 1), -2), 1.5, .8, trim)
    if hat is None:                             # the headband's tails
        f.cap(H(-4, -2.2), H(-12, 0), 1.0, .9, trim, .6); f.cap(H(-4, -2.2), H(-10, 3), 1.0, .8, trim, .6)
    arm(ba, 0); kb, ab = legp(bl, 0)
    if hat == 'bald':                           # the robe's skirt
        kf, af = leg(hip, fl); x = [add(hip, sv, -5), add(hip, sv, 5.5), add(mix(kf, af, .35), (1, 0), 3.5), add(mix(kb, ab, .35), (1, 0), -3.5)]
        kf, af = legp(fl, 1); f.poly(x, gi)
        for t in (.35, .65): f.line([add(hip, sv, -5 + 10 * t), mix(x[3], x[2], t)], HOLE, .8)
        f.line([x[3], x[2]], trim, 1.6)
    else: kf, af = legp(fl, 1)
    # ---- the body
    w0, w1 = 5.0 + b, 6.6 + b
    f.poly([add(hip, sv, -w0), add(add(hip, tv, 1), sv, w0), add(add(sh, tv, -3), sv, w1), add(sh, sv, 3.6), add(sh, sv, -3.6), add(add(sh, tv, -3), sv, -w1)], gi)
    if hat in ('helm', 'kabuto'):               # lamellar armour
        for t in (.28, .5, .72): f.line([add(add(hip, tv, TO * t), sv, -w1), add(add(hip, tv, TO * t), sv, w1)], HOLE, .9)
        for s in (-1, 0, 1):
            q = add(hip, sv, s * 3.8); f.poly([add(q, sv, -2.1), add(q, sv, 2.1), add(add(q, sv, 2.7 + s * .8), tv, -6.5), add(add(q, sv, -2.3 + s * .8), tv, -6.5)], gi, .8)
            f.line([add(add(q, sv, -2), tv, -3.6), add(add(q, sv, 2), tv, -3.6)], trim, .9)
    elif hat == 'oni':                          # bare chest, tiger skin
        f.line([add(add(hip, tv, 12), sv, -2), add(add(hip, tv, 11), sv, 3), add(add(hip, tv, 13), sv, 6)], HOLE, .9); f.line([add(add(hip, tv, 7), sv, 0), add(add(hip, tv, 7), sv, 5)], HOLE, .8)
        f.poly([add(hip, sv, -6.5), add(hip, sv, 6.5), add(add(hip, sv, 7), tv, -7), add(add(hip, sv, 3), tv, -5), add(hip, tv, -8), add(add(hip, sv, -3), tv, -5), add(add(hip, sv, -7), tv, -7)], trim)
        for s in (-4, 0, 4): f.line([add(add(hip, sv, s), tv, -1), add(add(hip, sv, s + 1), tv, -5)], HOLE, 1.1)
    elif hat == 'bald':                         # the robe's sash across the chest, the beads
        f.line([add(add(sh, tv, -1), sv, -5), add(add(hip, tv, 3), sv, 5)], HOLE, 1.1)
        for k in range(6): q = add(add(sh, tv, -2 - 4.6 * math.sin(k * math.pi / 5)), sv, -3 + 1.6 * k); f.disc(q, 1.0, C('bead', WHITE))
    else:                                       # the jacket
        n = add(add(hip, tv, 9), sv, 2.2)
        f.poly([add(sh, sv, 1.0), add(sh, sv, 4.4), n], skin if hat != 'hood' else gi, .7)
        f.line([n, add(add(hip, tv, 3), sv, 3.6)], HOLE, .9)
    if hat not in ('oni',):
        f.cap(add(add(hip, tv, 1.6), sv, -w0 + .4), add(add(hip, tv, 1.6), sv, w0 - .4), 1.5, 1.5, trim, .8)
        if hat in (None, 'kasa', 'old', 'hood'): f.cap(add(add(hip, tv, 1), sv, 3), add(add(hip, sv, 4.6), tv, -6), 1.1, 1.0, trim, .6)
    # ---- the head
    if hat == 'helm':
        f.ell(H(0, 0), 4.8, 6.0, skin); f.ell(H(-1, 2.6), 5.0, 4.4, trim); f.ell(H(2.6, 1.2), 2.6, 2.6, skin, .6)
        f.poly([H(-6.6, 3), H(-6.2, -2.5), H(-3.4, -6.4), H(1.4, -6.8), H(5, -3.6), H(6.6, -1.2), H(-1, -1)], trim); f.line([H(-5, -2), H(5.6, -2)], HOLE, .9)
        f.cap(H(1, -6), H(-2.5, -11.5), 1.3, .7, C('horn', WHITE)); f.cap(H(3.5, -5), H(7.5, -10.5), 1.3, .7, C('horn', WHITE))
        f.disc(H(3.6, .6), .8, HOLE)
    elif hat == 'kasa':
        f.ell(H(0, .5), 4.6, 5.8, skin); f.line([H(2.6, .9), H(4.6, .9)], HOLE, 1.0)
        f.poly([H(-10.5, -.6), H(10.5, -.6), H(1.6, -8.6), H(-1.6, -8.6)], C('straw', YELLOW))
        for t in (-6.5, -2.4, 2.4, 6.5): f.line([H(t * .25, -7.5), H(t, -1.4)], HOLE, .7)
        f.line([H(-2, 0), H(1.5, 6)], HOLE, .7)
    elif hat == 'bald':
        f.ell(H(0, 0), 4.9, 6.2, skin); f.ell(H(-1.2, .8), 1.0, 1.4, skin, .7); f.line([H(2.2, -1.2), H(4.8, -1.2)], HOLE, .9); f.line([H(3, 2.8), H(5, 2.8)], HOLE, .7)
        for k in (-1.5, .3): f.disc(H(k, -4.4), .6, HOLE)
    elif hat == 'hood':
        f.ell(H(0, 0), 5.0, 6.4, gi); f.poly([H(.2, -2.2), H(5.4, -2.2), H(5.4, .4), H(.2, .4)], skin, .5); f.disc(H(3.6, -.9), .7, HOLE)
        f.line([H(-5, -3.2), H(5, -3.4)], HOLE, .6); f.cap(add(sh, sv, -3), add(sh, sv, 3.4), 2.2, 2.2, trim)
    elif hat == 'oni':
        f.ell(H(0, 0), 6.0, 6.6, gi); f.poly([H(-6.4, 4), H(-7, -2), H(-4, -6.8), H(3, -6.6), H(0, -3), H(-2, 0), H(-3, 4)], C('hair', WHITE))
        f.cap(H(-1.5, -6), H(-4.5, -12), 1.7, .7, C('horn', YELLOW)); f.cap(H(3, -6), H(6, -11.5), 1.7, .7, C('horn', YELLOW))
        f.line([H(1.4, -2.6), H(5.4, -.9)], HOLE, 1.1); f.poly([H(1.5, 1.8), H(6, 1.8), H(5.2, 4.2), H(2, 4.2)], HOLE, 0); f.disc(H(2.6, 3.4), .9, C('hair', WHITE)); f.disc(H(5, 3.4), .9, C('hair', WHITE))
    elif hat == 'kabuto':
        f.ell(H(0, 0), 4.8, 6.0, C('mask', GREY)); f.line([H(1, .2), H(5, .2)], HOLE, 1.1); f.line([H(2, 3.4), H(4.8, 2.8)], HOLE, .8)
        f.poly([H(-7.6, 4.8), H(-6.6, -2), H(-3.6, -6.4), H(1.8, -6.8), H(5.2, -3.6), H(7, -1.2), H(0, -1.2), H(-3, 4.4)], gi); f.line([H(-5.6, -2.2), H(6.2, -2.2)], HOLE, .8); f.line([H(-6.4, 1.4), H(-2.4, 1.2)], HOLE, .8)
        f.line([H(2.6, -5), H(-1.5, -8.5), H(-3.6, -13.5)], trim, 1.9); f.line([H(2.6, -5), H(7, -7.5), H(10, -12)], trim, 1.9); f.ell(H(2.8, -5), 1.6, 1.6, trim, .5)
    elif hat == 'old':
        f.ell(H(0, 0), 4.7, 6.0, skin); f.poly([H(1.5, 2.2), H(5, 2.0), H(4.6, 9), H(2.8, 12)], C('beard', WHITE), .6); f.ell(H(-1.4, -3.6), 4.2, 3.4, C('beard', WHITE), .5); f.ell(H(-5, -6), 2, 2, C('beard', WHITE), .6)
        f.line([H(2.4, -1.2), H(4.8, -1.2)], HOLE, .9)
    else:                                       # Ren
        f.ell(H(-5.0, -7.0), 2.3, 2.0, C('hair', skin - 16)); f.ell(H(-.4, -1.2), 5.4, 6.6, C('hair', skin - 16))
        f.poly([H(-1.4, -2), H(5.4, -2), H(5.0, 3.4), H(2.6, 6.2), H(0, 5)], skin, 0)
        f.line([H(-1.4, -1), H(-1.6, 2.4), H(.2, 5)], HOLE, .9)
        f.line([H(-6, -2.2), H(5.6, -3.0)], HOLE, 3.2); f.line([H(-6.4, -2.2), H(5.6, -3.0)], trim, 1.5)
        f.disc(H(3.2, .2), .85, HOLE); f.line([H(3, 3.2), H(4.8, 3)], HOLE, .6)
    # ---- shoulder plates, then the near arm
    if hat in ('helm', 'kabuto'):
        arm(fa, 1); q = add(add(sh, sv, .5), tv, -1.5); d = dv(fa[0]); n = (d[1], -d[0])
        f.poly([add(add(q, d, -2), n, -4), add(add(q, d, -2), n, 4), add(add(q, d, 7), n, 4.4), add(add(q, d, 7), n, -4.4)], gi, .8); f.line([add(add(q, d, 2.5), n, -4), add(add(q, d, 2.5), n, 4)], trim, .9)
    else: arm(fa, 1)
    return f.done()


ST = (42, 0); SB = (-30, -34)
POSES = [
 ('STAND', dict(hipx=18, lean=2, fl=(4, 0), bl=(-4, 0), fa=(8, 14), ba=(-6, 4))),
 ('RUN1', dict(hipx=18, lean=14, fl=(42, 12), bl=(-32, -58), fa=(-42, 25), ba=(48, 105))),
 ('RUN2', dict(hipx=18, lean=14, fl=(8, 0), bl=(22, -68), fa=(0, 48), ba=(8, 60))),
 ('RUN3', dict(hipx=18, lean=14, fl=(-32, -58), bl=(42, 12), fa=(48, 105), ba=(-42, 25))),
 ('RUN4', dict(hipx=18, lean=14, fl=(22, -68), bl=(8, 0), fa=(8, 60), ba=(0, 48))),
 ('FIGHT1', dict(hipx=20, lean=-4, fl=(40, 0), bl=(-28, -34), fa=(42, 118), ba=(8, 105))),
 ('FIGHT2', dict(hipx=20, lean=-2, fl=(46, 0), bl=(-30, -40), fa=(46, 116), ba=(10, 108))),
 ('STEP', dict(hipx=20, lean=-3, fl=(18, 0), bl=(-14, -16), fa=(42, 118), ba=(8, 105))),
 ('PWIND', dict(hipx=19, lean=-8, fl=ST, bl=SB, fa=(-35, 80), ba=(40, 115))),
 ('PH', dict(hipx=22, lean=8, fl=ST, bl=SB, fa=(112, 112), ba=(-10, 80))),
 ('PM', dict(hipx=22, lean=10, fl=ST, bl=SB, fa=(90, 90), ba=(-10, 80))),
 ('PL', dict(hipx=22, lean=18, fl=(46, 0), bl=(-32, -36), fa=(62, 62), ba=(-10, 80))),
 ('KWIND', dict(hipx=18, lean=-10, fl=(85, 5), bl=(-6, -6), fa=(30, 115), ba=(-5, 100))),
 ('KH', dict(hipx=19, lean=-28, fl=(118, 118), bl=(-10, -10), fa=(10, 100), ba=(-40, 40))),
 ('KM', dict(hipx=19, lean=-20, fl=(92, 92), bl=(-8, -8), fa=(10, 100), ba=(-40, 40))),
 ('KL', dict(hipx=19, lean=-10, fl=(58, 58), bl=(-6, -6), fa=(20, 110), ba=(-30, 60))),
 ('HIT', dict(hipx=18, lean=-24, fl=(28, 6), bl=(-30, -24), fa=(95, 140), ba=(-70, -30), head=-15)),
 ('FALL1', dict(hipx=30, hipy=52, lean=-60, fl=(75, 35), bl=(65, 50), fa=(-100, -120), ba=(-80, -60))),
 ('FALL2', dict(hipx=32, hipy=64.5, lean=-88, fl=(115, 45), bl=(92, 88), fa=(100, 100), ba=(85, 85))),
 ('BOW', dict(hipx=16, lean=62, fl=(3, 0), bl=(-3, 0), fa=(30, 25), ba=(20, 15))),
 ('GUARD', dict(hipx=19, lean=-10, fl=ST, bl=SB, fa=(55, 172), ba=(35, 165))),
]
HERO = dict(gi=WHITE, trim=SALMON, skin=SALMON)
STYLES = {
 'keeper': dict(gi=CYAN, trim=YELLOW, skin=SALMON, hat='kasa', hem=.45),
 'guard': dict(gi=SALMON, trim=YELLOW, skin=YELLOW, hat='helm', bulk=.7, trousers=GREY, sleeve=GREY, guard=YELLOW, foot=YELLOW, hand=YELLOW),
 'monk': dict(gi=YELLOW, trim=WHITE, skin=SALMON, hat='bald', hem=.3),
 'scout': dict(gi=GREY, trim=PINK, skin=YELLOW, hat='hood', bulk=-.4, wrap=GREY, foot=GREY, hand=GREY),
 'oni': dict(gi=LIME, trim=YELLOW, skin=LIME, hat='oni', bulk=1.7, hem=.2, bare=1, trousers=LIME, foot=LIME, hand=LIME, cuff=YELLOW),
 'kuro': dict(gi=PINK, trim=YELLOW, skin=GREY, hat='kabuto', bulk=.5, trousers=GREY, sleeve=GREY, guard=PINK, foot=GREY, hand=GREY, cape=SALMON, mask=WHITE),
}
OLD = dict(gi=GREY, trim=YELLOW, skin=SALMON, hat='old')
def pidx(name): return [p[0] for p in POSES].index(name)
_c = {}
def frame(style, name):
    k = (repr(sorted(style.items())), name)
    if k not in _c: _c[k] = draw(style, **dict(POSES[pidx(name)][1]))
    return _c[k]


def place(fr, flip):
    """-> picture with the fighter's column 0 at pixel OX.  Facing left: turned about the middle of 64 units."""
    if not flip: return fr
    z = np.zeros_like(fr); m = 2 * OX + 64
    for x in range(CW):
        if 0 <= m - 1 - x < CW: z[:, x] = fr[:, m - 1 - x]
    return z


def cells(fr, shift):
    """cut a placed picture, moved shift pixels right, into cells: (column, row, ink colour, ink[8], mask[8])"""
    z = np.zeros((CH, CW + 8), np.uint8); z[:, shift:shift + CW] = fr; out = []
    for cx in range((CW + 8) // 8):
        for cy in range(CH // 8):
            b = z[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]; v = b[b >= 16]
            if not len(v): continue
            ink = np.packbits(b >= 16, 1).ravel().tolist(); mask = np.packbits(b > 0, 1).ravel().tolist()
            out.append((cx - OX // 8, cy, int(np.bincount(v).argmax()) - 16, ink, mask))
    return out


if __name__ == '__main__':
    rows = [('hero', HERO)] + list(STYLES.items()); n = len(POSES); Z = 1
    im = Image.new('RGB', (CW * 11, (CH + 4) * 2 * len(rows)), (0, 0, 110))
    for j, (k, s) in enumerate(rows):
        most = 0; tot = 0
        for i, (p, _) in enumerate(POSES):
            fr = place(frame(s, p), j > 0); c = cells(fr, 0); most = max(most, len(c)); tot += len(c)
            X, Y = (i % 11) * CW, (j * 2 + i // 11) * (CH + 4)
            for cx, cy, col, ink, mask in c:
                for y in range(8):
                    for x in range(8):
                        if ink[y] >> (7 - x) & 1: im.putpixel((X + OX + cx * 8 + x, Y + cy * 8 + y), PAL[col])
        print(k, 'most cells', most, 'total', tot)
    im.save('build/fighters.png')
    im.crop((0, 0, CW * 6, (CH + 4) * 4)).resize((CW * 12, (CH + 4) * 8), 0).save('build/f1.png')
