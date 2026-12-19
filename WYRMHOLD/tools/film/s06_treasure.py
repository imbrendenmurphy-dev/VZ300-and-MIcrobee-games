"""6. The treasure chamber: the great chest is a mimic.  Leap back (left) - or, with the enchanted
sword, strike (fire) and win the golden key."""
from common import *

from stage import *

HZ = 24.0                     # where he stands before the chest
MZ = 46.0                     # the chest
MW = 24.0


def scene(cm, i, items):
    return S3.treasury3(cm, i, items)


def chest(z, **kw):
    return ((0, 4, z), lambda cv, cm: S3.mimic3(cv, cm, 0, z, MW, **kw))


def shoot(cm, i, hero_item, chest_item):
    items = []
    if hero_item: items.append((hero_item[0], (lambda f=hero_item[1]: lambda cv: f(cv, cm))()))
    if chest_item: items.append((chest_item[0], (lambda f=chest_item[1]: lambda cv: f(cv, cm))()))
    return S3.treasury3(cm, i, items)


def him(z, pose, yaw, **kw):
    return ((0, 10, z), lambda cv, cm: hero3(cv, cm, 0, z, pose, yaw, **kw))


def c_treasure(name, share=None, sword=False):
    moves = {LEFT: 'MIM_ESC'}
    if sword:
        moves[FIRE] = 'MIM_WIN'
    c = Clip(name, win=40, moves=moves, wrong='BITTEN', miss='BITTEN', flags=CHECKPOINT,
             test=0 if sword else SWORD, alt=None if sword else 'TREASURE_S', share=share)
    if share:
        return c
    steps = []
    for i in T(66):
        if i < 28:
            p = walk_pose(i * math.pi / 5); z = lerp(-6, HZ, i / 28.0)
            if beat(i, 5): steps.append(i)
        elif i < 36:
            p = dict(STAND, sh_f=lerp(20, 80, seg(i, 28, 34)), el_f=-10, mouth='open'); z = HZ
        else:
            p = dict(GUARD, brow='scared', mouth='open' if i < 44 else 'shut', sword=None); z = HZ
        tilt = math.sin(i * 2.1) * 1.5 if 30 <= i < 36 else 0
        opn = seg(i, 40, 50) if i < 50 else 0.75 + 0.25 * math.sin(i * 1.1)
        mz = MZ if i < 50 else MZ - 10 * seg(i, 50, 66)
        hop = 2 * abs(math.sin(i * 0.8)) if i >= 50 else 0
        ch = chest(mz, lift=hop, open_=opn, t=i, eyes=seg(i, 36, 40), tongue=seg(i, 46, 52), tilt=tilt + (math.sin(i) if i > 50 else 0))
        if i < 14:                                  # high over the hoard as he comes in
            cm = glide(i, 0, 14, [((22, 34, -8), (0, 4, 40)), ((14, 30, -10), (0, 4, 44))])
        elif i < 28:                                # low behind him: the great chest ahead, its lock glinting
            cm = cam((-6, 7, z - 24), (0, 8, MZ))
        elif i < 36:                                # close on the chest: something stirs
            cm = cam((3, 6, MZ - 22 + 3 * seg(i, 28, 36)), (0, 5, MZ))
        elif i < 50:                                # past his shoulder as its eyes open and the lid lifts
            cm = cam((-9, 14, HZ - 20), (0, 6, MZ))
        else:                                       # at floor level: it comes hopping at us
            cm = cam((10, 2, HZ - 10), (0, 10, MZ))
        cv = shoot(cm, i, him(z, p, 270) if not (28 <= i < 36) else None, ch)
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 66, 'dungeon')
    footsteps(c, steps, .6)
    c.at(0, lambda: sfx.harp([74, 78, 81, 86], .12, 1.6) * .5)
    c.at(30, lambda: sfx.noise(.3, 200, 1500) * .3)
    c.at(36, lambda: sfx.brass([49, 55, 58], .6), .8)
    c.at(40, lambda: sfx.growl(1.0), 1.0)
    for k in range(50, 66, 5):
        c.at(k, sfx.chomp, .8)
    return c


def c_esc():
    """from above: he springs back from the jaws and runs for the door"""
    c = Clip('MIM_ESC', miss='KNIGHT')
    cm = cam((14, 40, HZ - 12), (0, 0, HZ + 10))
    for i in T(38):
        if i < 10:
            k = i / 10.0
            h = him(lerp(HZ, HZ - 14, k), mix(TAKEOFF, LAND, k), 270, y=R.ground_y(LAND) + 9 * math.sin(k * math.pi))
        elif i < 18:
            h = him(HZ - 14, mix(LAND, STAND, seg(i, 10, 16)), 270)
        else:
            h = him(lerp(HZ - 14, -14, seg(i, 18, 34)), run_pose(i * math.pi / 4), 120)
        opn = 1.0 - seg(i, 2, 6) if i < 12 else 0.4 + 0.4 * math.sin(i * 1.3)
        cv = shoot(cm, i, h, chest(MZ - 12, open_=max(0, opn), t=i, eyes=1, tongue=0.6 if i > 12 else 0, tilt=math.sin(i * 1.7) * 2))
        fadeout(cv, i, 30, 8)
        c.add(cv)
    bed(c, 38, 'dungeon')
    c.at(0, lambda: sfx.voice(300, 400, .3, 'h', 'a', 0), .8)
    c.at(5, sfx.chomp, 1.2)
    c.at(14, lambda: sfx.growl(.6), .8)
    c.at(18, win_sting, .7)
    return c


def c_win():
    """three-quarter: the stroke, the chest dies; low and close as the golden key rises from it"""
    c = Clip('MIM_WIN', miss='KNIGHT', give=KEY)
    for i in T(58):
        if i < 6:
            p = mix(SLASH0, SLASH1, ease(i / 5.0)); z = HZ
        elif i < 30:
            p = mix(SLASH1, STAND, seg(i, 8, 14)); z = HZ
        elif i < 44:
            p = walk_pose(i * math.pi / 5); z = lerp(HZ, HZ + 8, seg(i, 30, 40))
        else:
            p = HOLDUP; z = HZ + 8
        dead = seg(i, 6, 16)
        opn = 0.9 - 0.8 * dead if i < 18 else 0.1 + 0.25 * seg(i, 18, 26)
        ch = chest(MZ - 12, open_=opn, t=i if i < 6 else 0, eyes=1 - seg(i, 16, 22), tongue=0.8 * dead if i < 18 else 0.0, dead=dead, tilt=dead * 2)
        if i < 20:
            cm = cam((22, 14, HZ - 14), (0, 8, MZ - 8))
        elif i < 40:
            cm = cam((6, 3, MZ - 34), (0, 12, MZ - 12))
        else:
            cm = cam((10, 5, HZ - 22), (0, 16, HZ + 8))
        cv = shoot(cm, i, him(z, p, 270 if i < 40 else 100, glow_sword=i < 30, t=i, hold='key' if i >= 40 else None), ch if i < 40 else None)
        if 20 <= i < 40:
            kx, ky, kk, _, kz = S3.place(cm, (0, lerp(6, 16, seg(i, 20, 30)), MZ - 12))
            if kz > 1:
                cast.key(cv, kx, ky, 0.9 * kk, glint=(i // 3) % 2)
        shake(cv, jolt(i) if 6 <= i < 10 else 0)
        fadeout(cv, i, 52, 6)
        c.add(cv)
    bed(c, 58, 'dungeon')
    c.at(0, lambda: sfx.whoosh(.3), 1.0)
    c.at(2, lambda: sfx.clank(1.2, 1.3))
    c.at(3, lambda: sfx.growl(.8) * .8)
    c.at(14, lambda: sfx.voice(140, 90, .8, 'o', 'u', .5), .8)                 # it expires with a groan
    c.at(20, lambda: sfx.noise(.6, 150, 900) * .3)
    c.at(26, lambda: sfx.shimmer(1.2, .7, 88))
    c.at(40, item_sting, .9)
    return c


def c_bitten():
    """through his eyes: the jaws come at the lens; then from above, the chest chewing, shut"""
    c = Clip('BITTEN')
    for i in T(42):
        if i < 5:
            cm = cam((0, 16, HZ - 2), (0, 6, MZ))
            cv = shoot(cm, i, None, chest(lerp(MZ, HZ + 6, seg(i, 0, 5)), lift=3, open_=1.0, t=i, eyes=1))
        else:
            cm = cam((10, 34, HZ - 14), (0, 0, HZ + 6))
            opn = 0.0 if i < 26 else 0.15 * (P(i) % 2)
            cv = shoot(cm, i, None, chest(HZ + 2, open_=opn, t=i, eyes=1 if i < 28 else 0.15, tilt=math.sin(i * 2.5) * 3 if 6 <= i < 24 else 0))
        shake(cv, jolt(i) if 5 <= i < 20 and i % 4 < 2 else 0)
        fadeout(cv, i, 26, 12)
        c.add(cv)
    c.at(0, lambda: sfx.voice(500, 300, .5, 'a', 'o', .3), .9)
    for k in (5, 10, 15):
        c.at(k, sfx.chomp, 1.1)
    c.at(22, lambda: sfx.voice(110, 80, .6, 'o', 'u', .8), 1.0)                  # a burp
    c.at(26, death_sting, .9)
    return c


def clips():
    return [c_treasure('TREASURE'), c_treasure('TREASURE_S', sword=True), c_esc(), c_win(), c_bitten()]
