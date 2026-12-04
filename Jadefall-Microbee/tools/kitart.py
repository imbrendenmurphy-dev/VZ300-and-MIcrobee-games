"""kitart.py - Kit Calloway, 32 x 48, posed from a skeleton (angles in degrees from straight
down, + = forward, Kit faces right).  The feet stand on row 48, the body's centre is x = 16."""
import math
from gfx import *

HAT, SKIN, SHIRT, TROUSER, BOOT = YELLOW, SALMON, WHITE, YELLOW, BROWN


def pt(p, ang, l):
    a = math.radians(ang)
    return (p[0] + math.sin(a) * l, p[1] + math.cos(a) * l)


def kit(la, lb, aa, ab, lean=0, drop=0, head=0, blink=False, back=False, look=0, plant=True, dx=0):
    """la/lb = (thigh, knee) front and back leg; aa/ab = (upper arm, elbow) front and back arm"""
    s = Spr(32, 48)
    T, SH, UA, FA = 9.0, 9.0, 6.5, 6.0
    hip0 = (16 + dx, 29)
    def leg(h, l):
        k = pt(h, l[0], T); return k, pt(k, l[0] - l[1], SH)
    if plant:                                       # put the lower foot on the ground
        low = max(leg(hip0, l)[1][1] for l in (la, lb))
        hip = (hip0[0], hip0[1] + 45.6 - low)
    else:
        hip = (hip0[0], hip0[1] + drop)
    neck = pt(hip, 180 - lean, 13.5)
    sh = pt(hip, 180 - lean, 11.5)
    def draw_leg(l, front):
        k, f = leg(hip, l)
        s.pen = TROUSER
        if front:
            s.line([hip, k, f], 6.2, 0)
        s.line([hip, k], 4.8); s.line([k, f], 3.8)
        fa = l[0] - l[1]
        toe = (f[0] + 3.2 * math.cos(math.radians(fa)), f[1] - 3.2 * math.sin(math.radians(fa)) + .4)
        s.pen = BOOT
        s.line([pt(k, fa, SH * .62), f], 3.8); s.line([(f[0] - .6, f[1] + .3), toe], 3.2)
        a = pt(k, fa, SH * .52); b = (a[0] + 2.4 * math.cos(math.radians(fa)), a[1] - 2.4 * math.sin(math.radians(fa)))
        c = (a[0] - 2.4 * math.cos(math.radians(fa)), a[1] + 2.4 * math.sin(math.radians(fa)))
        s.line([b, c], .9, 0)                       # the boot top
    def draw_arm(a, front):
        e = pt(sh, a[0], UA); h = pt(e, a[0] + a[1], FA)
        s.pen = SHIRT
        if front: s.line([sh, e, h], 5.0, 0)
        s.line([sh, e], 3.4); s.line([e, h], 2.8); s.ell(h[0] - 1.8, h[1] - 1.8, h[0] + 1.8, h[1] + 1.8)
    draw_arm(ab, False)
    draw_leg(lb, False)
    # torso: a tapered shirt, the belt, the satchel strap
    nx, ny = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    def off(p, w): return (p[0] + nx * w, p[1] + ny * w)
    s.pen = SHIRT
    top, bot = pt(hip, 180 - lean, 12.6), (hip[0], hip[1] + 1)
    s.poly([off(top, -4.6), off(top, 4.4), off(bot, 3.9), off(bot, -3.9)])
    draw_leg(la, True)
    s.line([off(hip, -4.2), off(hip, 4.2)], 1.1, 0)                 # belt
    if not back:
        s.line([off(top, -3.6), off(pt(hip, 180 - lean, 2), 3.6)], 1.0, 0)     # strap
    # head
    s.pen = SKIN
    hx, hy = neck[0] + 1 + head + lean * .05, neck[1] - 4.6
    s.ell(hx - 4.4, hy - 4.6, hx + 4.2, hy + 4.8)
    if back:
        s.line([(hx - 3, hy + 4.6), (hx + 3, hy + 4.6)], .9, 0)
    else:
        if not blink:
            s.rect(round(hx + 1 + look), round(hy - 1), round(hx + 2 + look), round(hy + 1), 0)
        s.rect(round(hx + 3.2), round(hy + .2), round(hx + 5.2), round(hy + 1.6))   # nose
        s.line([(hx - 2.5, hy - 1), (hx - 2.5, hy + 1)], 1, 0)      # ear / hair
        s.line([(hx - 2.4, hy + 4.9), (hx + 2.6, hy + 4.9)], .9, 0) # neckerchief
    # the hat
    s.pen = HAT
    by = hy - 3.2
    s.line([(hx - 7.4, by + .5), (hx - 4, by - .2), (hx + 5, by - .2), (hx + 8.4, by + .9)], 1.9)
    s.poly([(hx - 4.8, by - 1), (hx - 4.0, by - 6.2), (hx - .8, by - 5.2), (hx + 3.2, by - 6.4), (hx + 4.9, by - 1)])
    s.line([(hx - 4.6, by - 1.7), (hx + 4.6, by - 1.7)], .9, 0)     # hat band
    draw_arm(aa, True)
    return s


def prone():
    s = Spr(32, 48)
    s.pen = TROUSER
    s.line([(5, 44), (13, 44.5)], 4.4); s.pen = BOOT; s.line([(3.4, 45.4), (5, 44)], 4.4)
    s.pen = SHIRT
    s.poly([(12, 41), (22, 41.2), (22, 47), (12, 47)]); s.line([(13.2, 41), (13.2, 47)], 1, 0)
    s.pen = SKIN
    s.ell(21, 39.4, 29, 47.4); s.rect(21, 41, 22, 46, 0)
    s.line([(24, 42), (26, 44)], .8, 0); s.line([(26, 42), (24, 44)], .8, 0)
    s.pen = SHIRT; s.line([(16, 45.6), (22, 46.6)], 2.4)
    s.pen = HAT
    s.line([(1, 39), (12, 39.6)], 1.9); s.poly([(3.6, 39), (4.1, 34), (9.6, 34.4), (10, 39)]); s.line([(3.4, 37.8), (10, 38.1)], .9, 0)
    return s


def swim(k):
    s = Spr(32, 48)
    d = k * 3
    s.pen = TROUSER
    s.line([(11, 33), (6, 33 + (3 if k else -1)), (2.5, 35 - d)], 3.8)
    s.line([(11, 34), (6, 36 - (3 if k else 0)), (3, 38 + d * .6)], 3.6)
    s.pen = SHIRT
    s.poly([(8, 30), (18, 25.5), (20, 33), (9, 38)]); s.line([(10.6, 29), (11.8, 36.6)], 1, 0)
    s.pen = SKIN
    s.ell(16.4, 19.8, 25, 29.4); s.rect(22, 23, 23, 25, 0); s.rect(24, 24, 26, 26); s.line([(16.5, 28.6), (21, 29.6)], .9, 0)
    s.pen = HAT
    s.line([(12.6, 20), (24.4, 18.6), (27, 20)], 1.9); s.poly([(15.4, 19), (15.8, 13.5), (19.4, 14.2), (22.8, 13), (24, 18.4)])
    s.line([(15.4, 17.8), (23.6, 17)], .9, 0)
    e = [(16, 30), (23, 32), (28, 29)] if not k else [(16, 30), (18, 36), (14, 41)]
    s.pen = SHIRT; s.line(e, 4.8, 0); s.line(e, 3); s.pen = SKIN; s.line(e[-1:] * 2, 3.4)
    return s


R = [((34, 12), (-26, 40)), ((14, 10), (-8, 78)), ((-8, 10), (26, 82)),
     ((-26, 40), (34, 12)), ((-8, 78), (14, 10)), ((26, 82), (-8, 10))]
ARM = [((-48, 60), (40, 70)), ((-22, 65), (18, 60)), ((14, 62), (-18, 60)),
       ((42, 70), (-48, 60)), ((18, 60), (-22, 65)), ((-18, 60), (14, 62))]


def frames():
    f = {}
    st = dict(la=(7, 4), lb=(-9, 2), aa=(-10, 34), ab=(14, 28))
    f['idle0'] = kit(**st)
    f['idle1'] = kit(la=(13, 16), lb=(-5, 14), aa=(-13, 42), ab=(16, 34))
    f['blink'] = kit(blink=True, **st)
    for n in range(6):
        f['run%d' % n] = kit(R[n][0], R[n][1], ARM[n][0], ARM[n][1], lean=13)
    f['jump'] = kit((62, 70), (-22, 34), (128, 24), (-52, 40), lean=8, plant=False, drop=-1)
    f['fall'] = kit((34, 40), (-30, 28), (142, 12), (-138, -10), lean=0, plant=False, drop=-1)
    f['land'] = kit((62, 92), (-6, 66), (-52, 50), (50, 50), lean=20)
    f['climb0'] = kit((34, 64), (-8, 10), (158, 10), (-118, -50), back=True, plant=False, drop=0)
    f['climb1'] = kit((8, 10), (-34, -64), (118, 50), (-158, -10), back=True, plant=False, drop=0)
    f['hang'] = kit((10, 12), (-4, 18), (172, 4), (-176, -4), plant=False, drop=1)
    f['swing'] = kit((52, 26), (30, 34), (168, 8), (176, 2), lean=-8, plant=False, drop=0)
    f['swim0'] = swim(0); f['swim1'] = swim(1)
    f['push0'] = kit((40, 34), (-34, 8), (78, 10), (66, 18), lean=24)
    f['push1'] = kit((6, 24), (-12, 60), (78, 10), (66, 18), lean=24)
    f['teeter'] = kit((4, 2), (-6, 4), (110, 10), (-110, -10), lean=-12)
    f['dead0'] = kit((70, 100), (-10, 100), (96, 14), (-96, -14), lean=-18, blink=True)
    f['dead1'] = prone()
    f['look'] = kit(look=-2, **st)
    f['crouch'] = kit((76, 118), (20, 110), (-12, 60), (20, 60), lean=16)
    return {n: s.done() for n, s in f.items()}


if __name__ == '__main__':
    preview(frames(), '../build/preview/kit.png', 5, 10)
