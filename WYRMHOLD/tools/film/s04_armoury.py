"""4. The haunted armoury: a suit of armour swings its axe (duck: down).  Above, an enchanted sword
glows on its rack: take it (up), or slip away."""
from common import *
import shots

from stage import *

AK = 1.15                    # the armour's size
HZ = 30.0                    # where he stands when it comes for him
AZ0, AZ1 = 50.0, 40.0        # the armour's place by the back wall, and where it swings from
TWIN = (-15.0, 52.0)         # its silent twin


def armour3(cv, cm, x, z, pose, heading=(0, -1), **kw):
    return S3.billboard(cv, cm, (x, 16.5 * AK, z), cast.armour, AK, heading=heading, pose=pose, **kw)


def room3(cm, i, sword=True, items=()):
    cv = S3.armoury(cm, i, sword)
    tw = [((TWIN[0], 10, TWIN[1]), lambda cv: armour3(cv, cm, TWIN[0], TWIN[1], dict(STAND, sword=170, sh_f=170, el_f=-40), (1, 0), eyes=False))]
    draw_sorted(cm, [(pt, (lambda f=f: f(cv))) for pt, f in tw + list(items)])
    return cv


AX_POSE = lambda a, lean=0: dict(STAND, sword=a, sh_f=a - 10, el_f=-15, lean=lean, hip_f=30, kn_f=-20, hip_b=-25, kn_b=-10)


def c_armoury():
    c = Clip('ARMOURY', win=44, moves={DOWN: 'ARM2'}, wrong='CLEAVED', miss='CLEAVED', flags=CHECKPOINT)
    steps = []
    for i in T(64):
        if i < 30:
            p = walk_pose(i * math.pi / 5); z = lerp(-4, HZ, i / 30.0)
            if beat(i, 5): steps.append(i)
        else:
            p = dict(GUARD if i > 40 else STAND, head=-10, brow='scared', mouth='open' if i > 50 else 'shut', sword=None); z = HZ
        az = AZ0 if i < 34 else lerp(AZ0, AZ1, seg(i, 34, 46))
        a = 160 if i < 46 else (lerp(160, 225, seg(i, 46, 54)) if i < 54 else lerp(225, 110, seg(i, 54, 64)))
        ap = AX_POSE(a, -8 if i < 54 else 10)
        if 34 <= i < 46:
            ap.update({k: v for k, v in walk_pose(i * math.pi / 4).items() if k.startswith(('hip', 'kn'))})
        if i < 16:                                  # high in the corner as he comes in
            cm = cam((18, 32, -8), (0, 6, 34))
        elif i < 30:                                # low behind him: the rack, the suits of armour waiting
            cm = cam((-7, 10, z - 32), (2, 16, 56))
        elif i < 34:                                # push in on the armour: its visor lights
            k = seg(i, 30, 34)
            cm = cam((lerp(14, 9, k), 24, AZ0 - lerp(20, 13, k)), (0, 25, AZ0))
        elif i < 46:                                # over his shoulder as it clanks toward him
            cm = cam((-14, 17, HZ - 30), (3, 14, AZ0))
        else:                                       # low by his feet, looking up at the axe going up
            cm = cam((12, 2, HZ - 8), (0, 26, AZ1))
        hy = 270 if i < 30 else 272
        cv = room3(cm, i, items=[((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, hy)),
                                  ((0, 10, az), lambda cv: armour3(cv, cm, 0, az, ap, eyes=i >= 30))])
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 64, 'dungeon')
    footsteps(c, steps, .6)
    c.at(30, lambda: sfx.clank(1.0, .8))
    c.at(30, lambda: sfx.brass([49, 55, 58], .6), .7)
    for k in range(34, 46, 4):
        c.at(k, lambda: sfx.clank(.6, .5))
    c.at(46, lambda: sfx.tremolo([60, 63, 66], 1.0), .6)
    c.at(54, lambda: sfx.whoosh(.4), .9)
    return c


def c_arm2():
    c = Clip('ARM2', win=16, wend=40, moves={UP: 'TAKE'}, miss='GOBLIN')
    for i in T(66):
        if 8 <= i < 16:
            cv = shots.sword_insert(i, 0.6 + 0.4 * seg(i, 8, 12))
            letterbox(cv)
            c.add(cv); continue
        a = lerp(110, 30, seg(i, 0, 4)) if i < 8 else 30
        tug = math.sin(i * 0.8) * 6 if i >= 16 else 0
        ap = AX_POSE(a, 18 + tug)
        if i < 40:
            p, z, yaw = dict(DUCK, head=-30 if i >= 16 else -5), HZ, 272
        else:
            p, z, yaw = run_pose(i * math.pi / 4), lerp(HZ, -8, seg(i, 40, 60)), 95
        if i < 8:                                   # at floor level: the axe goes over him
            cm = cam((16, 1.5, HZ - 2), (0, 8, HZ + 6))
        elif i < 40:                                # high: the axe bitten into the flags, it tugs; the sword above
            cm = cam((10, 40, HZ - 18), (0, 10, 50))
        else:                                       # he runs at us and past
            cm = cam((6, 10, -24), (0, 12, HZ))
        cv = room3(cm, i, items=[((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, yaw)),
                                  ((0, 10, AZ1), lambda cv: armour3(cv, cm, 0, AZ1, ap))])
        fadeout(cv, i, 58, 8)
        c.add(cv)
    bed(c, 66, 'dungeon')
    c.at(0, lambda: sfx.whoosh(.4), .9)
    c.at(4, lambda: sfx.clank(1.2, .9))
    c.at(4, lambda: sfx.thud(1.4))
    c.at(8, lambda: sfx.shimmer(1.2, .8, 80))
    c.at(8, lambda: sfx.choir([62, 69], 1.0) * .5)
    for k in range(16, 40, 6):
        c.at(k, lambda: sfx.clank(.5, .7))
    return c


def c_take():
    c = Clip('TAKE', miss='GOBLIN', give=SWORD)
    for i in T(50):
        if 6 <= i < 12:
            cv = shots.sword_insert(i, 1.0, seg(i, 6, 11))
            letterbox(cv)
            c.add(cv); continue
        if i < 6:                                   # from below: he springs for the rack
            p, z, y = dict(TAKEOFF, sh_f=170, el_f=-5), lerp(HZ, 52, i / 6.0), 10 + 8 * math.sin(i / 6.0 * math.pi * 0.5)
            cm = cam((14, 3, 22), (0, 22, 56))
            yaw, glow = 272, False
        else:                                       # three-quarter: he turns with the blade lit and cuts it down
            z, y, yaw, glow = 52 - 12 * seg(i, 12, 18), None, 270, True
            if i < 18: p = mix(LAND, SWORD_UP, seg(i, 12, 18))
            elif i < 24: p = SWORD_UP
            elif i < 30: p = mix(SLASH0, SLASH1, seg(i, 24, 29))
            elif i < 40: p = SLASH1
            else: p, z, yaw = run_pose(i * math.pi / 4), lerp(40, 8, seg(i, 40, 50)), 120
            cm = cam((20, 14, 14), (0, 14, 36))
            if i >= 18 and yaw == 270:
                yaw = 260
        if i < 26:
            a = 30 if i < 14 else lerp(30, 215, seg(i, 14, 22))
            arm = lambda cv: armour3(cv, cm, 0, AZ1 - 8 * seg(i, 14, 24), AX_POSE(a, 8), heading=(0, 1))
        else:
            arm = lambda cv: armour3(cv, cm, 0, AZ1 - 8, AX_POSE(215, 8), heading=(0, 1), crumble=seg(i, 26, 40))
        cv = room3(cm, i, sword=i < 6, items=[((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, yaw, y=y, glow_sword=glow, t=i)),
                                               ((0, 10, AZ1 - 6), arm)])
        c.add(cv)
    bed(c, 50, 'dungeon')
    c.at(0, lambda: sfx.voice(300, 400, .3, 'h', 'a', 0), .8)
    c.at(6, item_sting, .9)
    c.at(14, lambda: sfx.clank(1.0, .8))
    c.at(24, lambda: sfx.whoosh(.3), 1.0)
    c.at(26, lambda: sfx.clank(1.2, 1.1))
    for k in range(28, 42, 3):
        c.at(k, lambda: sfx.clank(.7, .6 + (k % 5) * .1))
    c.at(40, win_sting, .8)
    return c


def c_cleaved():
    """from high above as the blow throws him across the floor"""
    c = Clip('CLEAVED')
    cm = cam((6, 44, HZ - 14), (0, 0, HZ + 4))
    for i in T(40):
        k = seg(i, 0, 6)
        p = mix(dict(GUARD, mouth='yell', sword=None), FLAIL, k) if i < 8 else mix(FLAIL, LIE, seg(i, 8, 16))
        z = HZ - 14 * seg(i, 0, 14)
        y = R.ground_y(p) + 6 * math.sin(seg(i, 0, 14) * math.pi) if i < 14 else 3
        cv = room3(cm, i, items=[((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, 272, y=y)),
                                  ((0, 10, AZ1), lambda cv: armour3(cv, cm, 0, AZ1, AX_POSE(lerp(110, 40, k), 10)))])
        fadeout(cv, i, 18, 12)
        c.add(cv)
    c.at(0, lambda: sfx.clank(1.3, .9))
    c.at(1, lambda: sfx.voice(520, 240, .9, 'a', 'o', .3), .9)
    c.at(12, sfx.thud, 1.3)
    c.at(18, death_sting, .9)
    return c


def clips():
    return [c_armoury(), c_cleaved(), c_arm2(), c_take()]
