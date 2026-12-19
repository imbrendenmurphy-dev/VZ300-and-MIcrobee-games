"""7. The spectral knight guards a shield in a ruined chapel.  Only an enchanted blade can wound it:
with the sword, strike (fire) and win the shield; without, sidestep (left) and it fades away."""
from common import *

from stage import *

ALT_Z = S3.ALTAR[1]

KK = 1.25                     # the knight's size
HZ = 30.0                     # where he stands
KZ = 52.0                     # where it takes shape


KN = lambda a, lean=0: dict(STAND, sword=a, sh_f=a - 5, el_f=-15, lean=lean, hip_f=28, kn_f=-15, hip_b=-24, kn_b=-10, head=-6)


def ghost(z, i, pose, appear=1.0, x=0.0, heading=(0, -1)):
    def f(cv, cm):
        return S3.billboard(cv, cm, (x + math.sin(i * 0.25) * 0.8, 16.5 * KK + 1.2 * math.sin(i * 0.2), z), cast.armour, KK,
                            heading=heading, pose=pose, weapon='sword', ghost=True, fade=1 - appear)
    return ((x, 16, z), f)


def him(z, pose, yaw, x=0.0, **kw):
    return ((x, 10, z), lambda cv, cm: hero3(cv, cm, x, z, pose, yaw, **kw))


def shoot(cm, i, things, **kw):
    return S3.chapel3(cm, i, items=[(pt, (lambda f=f: lambda cv: f(cv, cm))()) for pt, f in things], **kw)


def c_knight(name, share=None, sword=False):
    moves = {LEFT: 'KN_DODGE'}
    if sword:
        moves[FIRE] = 'KN_WIN'
    c = Clip(name, win=50, moves=moves, wrong='SLAIN', miss='SLAIN', flags=CHECKPOINT,
             test=0 if sword else SWORD, alt=None if sword else 'KNIGHT_S', share=share)
    if share:
        return c
    steps = []
    for i in T(76):
        if i < 26:
            p = walk_pose(i * math.pi / 5); z = lerp(-4, HZ, i / 26.0)
            if beat(i, 5): steps.append(i)
        else:
            p = dict(GUARD if i > 36 else STAND, brow='scared', head=-10, sword=None); z = HZ
        th = [him(z, p, 270)]
        if i >= 26:
            a = 150 if i < 50 else (lerp(150, 215, seg(i, 50, 60)) if i < 64 else lerp(215, 120, seg(i, 64, 76)))
            kz = KZ if i < 56 else lerp(KZ, HZ + 12, seg(i, 56, 70))
            th.append(ghost(kz, i, KN(a, -6 if i < 64 else 12), appear=seg(i, 26, 40)))
        if i < 14:                                  # high in the corner, down the nave to the altar
            cm = cam((20, 40, -8), (0, 6, 50))
        elif i < 26:                                # low behind him: the window's light ahead
            cm = cam((-6, 8, z - 30), (0, 20, 76))
        elif i < 40:                                # from the floor, looking up as it takes shape over us
            cm = cam((6, 2, KZ - 18), (0, 26, KZ))
            th = th[1:]
        elif i < 50:                                # past its shoulder, down at him
            cm = cam((9, 34, KZ + 14), (0, 8, HZ))
        else:                                       # high three-quarter: the blade goes up, it comes on
            cm = cam((14, 24, HZ - 26), (0, 10, KZ - 6))
        cv = shoot(cm, i, th)
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 76, 'ghost')
    footsteps(c, steps, .5)
    c.at(26, lambda: sfx.moan(2.0), .9)
    c.at(28, lambda: sfx.shimmer(1.5, .5, 72))
    c.at(28, lambda: sfx.say('Prove your worth!', 'David', 1, .75), 1.0)
    c.at(50, lambda: sfx.tremolo([58, 61, 64], 1.2), .5)
    c.at(64, lambda: sfx.whoosh(.5), .9)
    return c


def c_dodge():
    """from above: he throws himself aside, the blade bites the flags in sparks, the knight fades"""
    c = Clip('KN_DODGE', miss='FOUNTAIN')
    for i in T(44):
        if i < 10:
            k = i / 10.0
            h = him(HZ, mix(TAKEOFF, LAND, k), 180, x=-12 * k, y=R.ground_y(LAND) + 7 * math.sin(k * math.pi))
        elif i < 30:
            h = him(HZ, mix(LAND, STAND, seg(i, 10, 16)), 0, x=-12)
        else:
            h = him(lerp(HZ, 66, seg(i, 30, 44)), walk_pose(i * math.pi / 5), 270, x=-12 + 8 * seg(i, 30, 44))
        th = [h]
        if i < 30:
            th.append(ghost(HZ + 10, i, KN(lerp(120, 60, seg(i, 0, 6)), 16 - 10 * seg(i, 10, 20)), appear=1 - seg(i, 14, 28)))
        cm = cam((8, 46, HZ - 14), (-4, 0, HZ + 8)) if i < 30 else cam((-20, 10, HZ - 4), (-4, 12, 64))
        cv = shoot(cm, i, th, shield=i < 26)
        if 4 <= i < 9:
            for k in range(6):
                sx, sy, _, _, zz = S3.place(cm, (-2 + k * 0.8, 0.5 + (k * 3 + i) % 3, HZ + 2))
                if zz > 1: cv.plot(sx, sy, 'Y')
        fadeout(cv, i, 36, 8)
        c.add(cv)
    bed(c, 44, 'ghost')
    c.at(4, lambda: sfx.clank(1.0, 1.6))
    c.at(12, lambda: sfx.moan(1.6) * .8)
    c.at(4, lambda: sfx.say('Unworthy.', 'David', -1, .7), .9)
    c.at(24, lambda: sfx.shimmer(1.0, .5, 70))
    return c


def c_win():
    """side on: the lit blade passes through it; a ring of light; it bows and goes.  Low and close as he lifts the shield."""
    c = Clip('KN_WIN', miss='FOUNTAIN', give=SHIELD)
    for i in T(60):
        if i < 6:
            p = mix(SLASH0, SLASH1, ease(i / 5.0)); z = HZ
        elif i < 30:
            p = mix(SLASH1, STAND, seg(i, 8, 14)); z = HZ
        elif i < 40:
            p = walk_pose(i * math.pi / 5); z = lerp(HZ, ALT_Z - 8, seg(i, 30, 40))
        else:
            p = dict(STAND, sh_f=100, el_f=-80); z = ALT_Z - 8
        th = [him(z, p, 270 if i < 40 else 100, glow_sword=i < 30, t=i, shieldon=i >= 40)]
        if i < 30:
            bow = seg(i, 8, 20)
            th.append(ghost(HZ + 12, i, dict(KN(lerp(120, 0, bow), 30 * bow), head=20 * bow), appear=1 - seg(i, 16, 30)))
        if i < 30:
            cm = cam((34, 12, HZ + 6), (0, 14, HZ + 6))
        elif i < 40:
            cm = cam((-14, 10, HZ - 10), (0, 10, ALT_Z))
        else:
            cm = cam((6, 5, ALT_Z - 30), (0, 16, ALT_Z - 8))
        cv = shoot(cm, i, th, shield=i < 40, light=1.0 + 0.4 * seg(i, 10, 20))
        if 4 <= i < 12:
            sx, sy, k, _, zz = S3.place(cm, (0, 18, HZ + 12))
            if zz > 1:
                cv.px[cast.edge(Canvas.ellipse(sx, sy, (4 + i) * k * 0.6, (4 + i) * k * 0.6 * ASPECT))] = NAMES['Y']
        if i >= 40:
            sx, sy, k, _, zz = S3.place(cm, (0, 16, ALT_Z - 8))
            for j in range(int(6 * (1 - seg(i, 40, 56)))):
                cv.plot(sx + math.cos(j + i * 0.3) * 6 * k * 0.5, sy + math.sin(j + i * 0.3) * 4 * k * 0.5, 'G')
        fadeout(cv, i, 52, 8)
        c.add(cv)
    bed(c, 60, 'ghost')
    c.at(0, lambda: sfx.whoosh(.3), 1.0)
    c.at(2, lambda: sfx.clank(1.2, 1.5))
    c.at(3, lambda: sfx.shimmer(1.4, .8, 76))
    c.at(10, lambda: sfx.say('Take the shield.', 'David', 1, .75), 1.0)
    c.at(40, item_sting, .9)
    c.at(40, lambda: sfx.choir([62, 66, 69], 1.6) * .5)
    return c


def c_slain():
    """over the knight's shoulder: the ghostly blade, and the chill takes him"""
    c = Clip('SLAIN')
    cm = cam((8, 26, HZ + 26), (0, 6, HZ - 2))
    for i in T(42):
        k = seg(i, 0, 6)
        p = mix(dict(GUARD, mouth='yell', brow='scared', sword=None), STAGGER, k) if i < 10 else mix(STAGGER, LIE, seg(i, 10, 18))
        y = None if i < 10 else lerp(R.ground_y(STAGGER), 3, seg(i, 10, 18))
        hz = HZ - 4 * seg(i, 0, 18)
        holder = {}
        def h(cv, cm, p=p, y=y, hz=hz):
            holder['sil'] = hero3(cv, cm, 0, hz, p, 90, y=y)
        cv = shoot(cm, i, [((0, 10, hz), h), ghost(HZ + 10, i, KN(lerp(120, 50, k), 14))])
        if i >= 4 and holder.get('sil') is not None:                # the chill: he goes pale and ghostly
            cv.apply(holder['sil'], 'GB8' if i > 10 else 'GB4')
        fadeout(cv, i, 20, 12)
        c.add(cv)
    c.at(0, lambda: sfx.whoosh(.4), 1.0)
    c.at(2, lambda: sfx.voice(480, 220, 1.0, 'a', 'o', .3), .9)
    c.at(6, lambda: sfx.moan(2.0), .8)
    c.at(20, death_sting, .9)
    return c


def clips():
    return [c_knight('KNIGHT'), c_knight('KNIGHT_S', sword=True), c_dodge(), c_win(), c_slain()]
