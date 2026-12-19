"""11. The wyrm's guardians: two gargoyles flank the vault's door.  One wakes and springs.
Leap aside (left) - or, with the shield, block it (down) and it shatters."""
from common import *
import shots

from stage import *

GK = 1.3                       # a gargoyle's size
PK = 0.9
HZ = 34.0                      # where he stops between the plinths
QZ = HZ - 16                   # the princess hangs back by the wall
(LX, LZ), (RX, RZ) = S3.PLINTHS
PH = S3.PLINTH_H


def garg(x, z, face_dx, y=PH, **kw):
    """a gargoyle at world (x, y, z) facing across the hall (face_dx +1: toward +x)"""
    def f(cv, cm):
        hd = (face_dx, -0.6)
        return S3.billboard(cv, cm, (x, y, z), cast.gargoyle, GK, heading=hd, **kw)
    return ((x, y + 8, z), f)


def him(z, pose, yaw, x=0.0, **kw):
    return ((x, 10, z), lambda cv, cm: hero3(cv, cm, x, z, pose, yaw, **kw))


def her(z, pose, x=-17.0, heading=(0.5, 1)):
    return ((x, 12, z), lambda cv, cm: S3.billboard(cv, cm, (x, 16.5 * PK, z), cast.princess, PK, heading=heading, pose=pose, rim=('Y', 'tr')))


def shoot(cm, i, things, **kw):
    return S3.vault3(cm, i, items=[(pt, (lambda f=f: lambda cv: f(cv, cm))()) for pt, f in things], **kw)


WATCH = dict(STAND, sh_f=60, el_f=-80, sh_b=40, el_b=-80, head=-10)


def c_garg(name, share=None, shield=False):
    moves = {LEFT: 'G_DODGE'}
    if shield:
        moves[DOWN] = 'G_BLOCK'
    c = Clip(name, win=42, moves=moves, wrong='CLAWED', miss='CLAWED', flags=CHECKPOINT,
             test=0 if shield else SHIELD, alt=None if shield else 'GARG_S', share=share)
    if share:
        return c
    steps = []
    for i in T(62):
        if 26 <= i < 34:
            cv = shots.gargoyle_eyes(i, seg(i, 27, 33), seg(i, 28, 34))
            c.add(cv); continue
        if i < 34:
            g2 = garg(RX, RZ, -1, t=i)
        else:
            k = seg(i, 44, 62)
            g2 = garg(lerp(RX, 4, ease(k)), lerp(RZ, HZ + 6, ease(k)), -1, y=PH + 6 * math.sin(k * math.pi) - PH * k,
                      wake=1.0, wings=seg(i, 34, 42), lunge=k * 0.4, crack=0.2, t=i)
        g1 = garg(LX, LZ, 1)
        if i < 26:
            ph = i * math.pi / 5
            if beat(i, 5): steps.append(i)
            hz = lerp(-12, HZ, i / 26.0)
            th = [him(hz, walk_pose(ph), 270), her(hz - 8, walk_pose(ph + 1), x=8, heading=(0, 1))]
        else:
            th = [him(HZ, dict(GUARD, brow='scared', head=-15, sword=None), 280), her(QZ, WATCH)]
        if i < 14:                                  # from the doorway, low: they come up the hall toward us
            cm = cam((4, 5, 66), (0, 12, 0))
        elif i < 26:                                # behind them: the great door, a gargoyle either side
            cm = cam((-8, 16, hz - 40), (2, 14, 70))
        elif i < 44:                                # beneath it, looking up as the wings unfold
            cm = cam((6, 3, RZ - 30), (RX, 16, RZ))
        else:                                       # past his shoulder as it springs at him
            cm = cam((-8, 15, HZ - 24), (6, 12, RZ - 6))
        cv = shoot(cm, i, th + [g1, g2])
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 62, 'lair')
    footsteps(c, steps, .6)
    c.at(26, lambda: sfx.crack(1.0))
    c.at(27, lambda: sfx.noise(1.0, 100, 1500) * .5)
    c.at(28, lambda: sfx.brass([49, 52, 58], .8), .8)
    c.at(34, lambda: sfx.growl(1.2), 1.0)
    c.at(36, lambda: sfx.whoosh(.5, up=True), .7)
    c.at(44, lambda: sfx.voice(300, 900, .8, 'a', 'i', .9) * .7)                # a stone shriek
    return c


def c_dodge():
    """from high above: he springs aside and it smashes itself on the flags"""
    c = Clip('G_DODGE', miss='SNEAK')
    cm = cam((10, 46, HZ - 14), (0, 0, HZ + 8))
    for i in T(46):
        th = [garg(LX, LZ, 1, crack=seg(i, 10, 16) if False else 0.0), her(QZ, WATCH)]
        rub = ()
        if i < 10:
            k = i / 10.0
            th.append(garg(lerp(4, -2, k), lerp(HZ + 6, HZ, k), -1, y=lerp(4, 0, k), wake=1, wings=1, lunge=0.6, crack=0.3))
            th.append(him(HZ, mix(TAKEOFF, LAND, k), 180, x=-12 * k, y=R.ground_y(LAND) + 8 * math.sin(k * math.pi)))
        else:
            rub = ((0, HZ, seg(i, 10, 18)),)
            if i < 28:
                th.append(him(HZ, mix(LAND, STAND, seg(i, 10, 16)), 0, x=-12))
            else:
                th.append(him(lerp(HZ, 60, seg(i, 28, 44)), walk_pose(i * math.pi / 5), 270, x=-12 + 12 * seg(i, 28, 44)))
        cv = shoot(cm, i, th, rubble=rub)
        shake(cv, jolt(i) if 10 <= i < 16 else 0)
        fadeout(cv, i, 38, 8)
        c.add(cv)
    bed(c, 46, 'lair')
    c.at(0, lambda: sfx.whoosh(.4), 1.0)
    c.at(10, lambda: sfx.crash(1.4), 1.3)
    c.at(28, win_sting, .8)
    return c


def c_block():
    """low in front of him: the shield takes the blow; the gargoyle cracks and falls apart"""
    c = Clip('G_BLOCK', miss='SNEAK')
    cm = cam((12, 5, HZ - 22), (2, 13, HZ + 4))
    for i in T(46):
        th = [her(QZ, WATCH), garg(LX, LZ, 1)]
        if i < 6:
            th.append(garg(3, HZ + 7, -1, y=6, wake=1, wings=1, lunge=0.5, crack=seg(i, 3, 6)))
        elif i < 20:
            th.append(garg(4, HZ + 8, -1, y=6 - 6 * seg(i, 6, 14) ** 2, wake=0.3, wings=1 - seg(i, 6, 12), lunge=0.4, crack=1))
        p = BLOCK if i < 24 else walk_pose(i * math.pi / 5)
        hz = HZ if i < 24 else lerp(HZ, 60, seg(i, 24, 44))
        th.append(him(hz, p, 270 if i >= 24 else 280, shieldon=i < 24))
        cv = shoot(cm, i, th, rubble=((4, HZ + 8, seg(i, 12, 20)),) if i >= 12 else ())
        shake(cv, jolt(i) if 4 <= i < 9 else 0)
        fadeout(cv, i, 38, 8)
        c.add(cv)
    bed(c, 46, 'lair')
    c.at(4, lambda: sfx.clank(1.4, .7))
    c.at(4, lambda: sfx.crack(1.2))
    c.at(12, lambda: sfx.crash(1.2), 1.2)
    c.at(24, win_sting, .8)
    return c


def c_clawed():
    """from the floor: it carries him up into the dark"""
    c = Clip('CLAWED')
    cm = cam((8, 3, HZ - 20), (0, 26, HZ + 4))
    for i in T(42):
        rise = seg(i, 6, 22)
        th = [her(QZ, dict(STAND, sh_f=175, el_f=-150, sh_b=170, el_b=-150, head=15, mouth='open')),
              garg(2, HZ + 3, -1, y=6 + 40 * rise, wake=1, wings=0.6 + 0.4 * abs(math.sin(i * 0.8)), lunge=0.5),
              him(HZ, dict(FLAIL, mouth='yell'), 280, y=R.ground_y(FLAIL) + 40 * rise)]
        cv = shoot(cm, i, th)
        fadeout(cv, i, 22, 12)
        c.add(cv)
    c.at(0, lambda: sfx.growl(.8), 1.0)
    c.at(2, lambda: sfx.voice(560, 250, 1.2, 'a', 'o', .3), .9)
    for k in range(6, 22, 4):
        c.at(k, lambda: sfx.whoosh(.25), .7)
    c.at(10, lambda: sfx.say('No!', 'Zira', 0, 1.0), .9)
    c.at(22, death_sting, .9)
    return c


def clips():
    return [c_garg('GARG'), c_garg('GARG_S', shield=True), c_dodge(), c_block(), c_clawed()]
