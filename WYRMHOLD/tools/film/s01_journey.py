"""1. The journey, staged in depth.  PROLOGUE: we fly in over the moonlit forest toward the castle on its crag
and crane down to the road as the narrator sets the tale (fire skips it).  JOURNEY: walking with him, from
in front and behind; a howl, eyes in the pines, the wolf head-on, then bursting from the trees at him.
Left: dive aside (seen from above, it sails over).  Right: stand and face it."""
from common import *
import shots
from stage import *

LINES = ('Darkness has fallen on the kingdom. The great wyrm has stolen the Sunstone.',
         'And the princess who followed it into the mountains has not returned.')
SPLIT = 236                         # the prologue is two clips (a clip holds fewer than 255 pictures)
HX, HZ = 0.0, 150.0                 # where he stops on the road when the wolf comes
WOLF_FROM = (-36.0, 186.0)          # out of the pines on the left, ahead of him


def prologue(part):
    name = 'PROLOGUE' if part == 0 else 'PROLOGUE2'
    c = Clip(name, win=0, moves={FIRE: 'JOURNEY'}, miss='PROLOGUE2' if part == 0 else 'JOURNEY', signs=False)
    n = 470
    for i in (T(0, SPLIT) if part == 0 else T(SPLIT, n)):
        if i < 200:                                                  # flying in high over the trees
            cm = glide(i, 0, 200, [((60, 110, -220), (0, 40, 400)), ((20, 80, -80), (0, 20, 300)), ((0, 60, 0), (0, 10, 200))])
            hz = None
        elif i < 330:                                                # down through the pines to the road
            cm = glide(i, 200, 330, [((0, 60, 0), (0, 10, 200)), ((-6, 26, 40), (0, 6, 140)), ((-8, 10, 60), (0, 10, 130))])
            hz = 90 + (i - 200) * 0.22
        else:                                                        # low on the road, he walks past us
            k = seg(i, 330, n)
            hz = 90 + 130 * 0.22 + (i - 330) * 0.22
            cm = cam((lerp(-10, 8, k), 6, hz + 22 - 30 * k), (0, 12, hz))
        cv = night(cm, i, trees=WOODS if i < 260 else TREES)
        if hz is not None:
            hero3(cv, cm, ROAD_X(hz), hz, walk_pose(i * math.pi / 6), 272 if i < 330 else lerp(272, 262, seg(i, 330, n)))
        fadein(cv, i, 16)
        if i >= 330 and i > n - 6:
            fade(cv, (i - (n - 6)) / 6.0)
        c.add(cv)
    m = c.n
    bed(c, m, 'night')
    if part == 0:
        c.at(0, lambda: sfx.melody(sfx.THEME, .34) * .5)
        c.at(10, lambda: sfx.say(LINES[0], 'David', 1, .9), 1.0)
    else:
        c.at(4, lambda: sfx.say(LINES[1], 'David', 1, .9), 1.0)
        for k in range(0, int(m), 6):
            c.at(k, sfx.thud, .3)
    return c


def ROAD_X(z):
    """the road's centre at z"""
    for (ax, az), (bx, bz) in zip(ROAD, ROAD[1:]):
        if az <= z <= bz:
            return lerp(ax, bx, (z - az) / (bz - az))
    return 0.0


def wolf_path(j):
    """the wolf's charge: from the pines to him, over 22 pictures; (x, z, lift, leap)"""
    k = seg(j, 0, 22)
    x, z = lerp(WOLF_FROM[0], HX - 9, k), lerp(WOLF_FROM[1], HZ + 6, k)
    lp = seg(j, 10, 20)
    return x, z, 7 * math.sin(lp * math.pi * 0.8), lp


def journey():
    c = Clip('JOURNEY', win=164, moves={LEFT: 'EVADE', RIGHT: 'STAND'}, wrong='MAULED', miss='MAULED', flags=CHECKPOINT)
    steps = []
    for i in T(192):
        z = lerp(110, HZ, min(1.0, i / 150.0))
        x = ROAD_X(z)
        p = walk_pose(i * math.pi / 6)
        if i < 150 and beat(i, 6):
            steps.append(i)
        if i < 56:                                     # walking toward us, the camera backing away ahead of him
            cm = cam((x + 8, 12, z + 40), (x, 13, z))
            cv = night(cm, i)
            hero3(cv, cm, x, z, p, 255)
        elif i < 100:                                  # behind him, low: the road and the castle ahead
            cm = cam((x - 6, 9, z - 30), (x + 2, 14, z + 60))
            cv = night(cm, i, rustle=(-22, z + 30) if i > 80 else None)
            hero3(cv, cm, x, z, p, 268)
        elif i < 150:                                  # side on, tracking with him; the pines on the left stir
            cm = cam((x + 40, 12, z + 4), (x, 12, z + 6))
            cv = night(cm, i, rustle=(-22, z + 20) if i > 110 else None)
            hero3(cv, cm, x, z, p, 268)
        elif i < 160:                                  # he stops; over his shoulder, eyes in the dark
            p = mix(walk_pose(150 * math.pi / 6), dict(STAND, head=-20, brow='scared'), seg(i, 150, 156))
            cm = cam((HX + 9, 17, HZ - 22), (-26, 9, 186))
            cv = night(cm, i, rustle=WOLF_FROM, eyes=(WOLF_FROM[0] + 2, 8, WOLF_FROM[1]))
            hero3(cv, cm, HX, HZ, p, 235)
        elif i < 170:                                  # head-on: it comes straight at us
            cv = shots.wolf_front(i, 0.15 + 0.6 * seg(i, 160, 170), 0.3 + 0.5 * seg(i, 160, 170))
            letterbox(cv)
        else:                                          # low and wide: it bursts from the trees at him
            j = i - 170
            cm = cam((HX + 30, 5, HZ - 22), (HX - 10, 12, HZ + 14))
            cv = night(cm, i)
            wx, wz, lift, lp = wolf_path(j)
            items = [((HX, 10, HZ), lambda: hero3(cv, cm, HX, HZ, dict(STAND, head=-10, brow='scared', mouth='open', sh_f=60, el_f=60), 200)),
                     ((wx, 8, wz), lambda: wolf3(cv, cm, wx, wz, (HX - wx, HZ - wz), lift, ph=i * 0.9, leap=lp, jaw=0.4 + 0.6 * lp))]
            draw_sorted(cm, items)
        c.add(cv)
    bed(c, 192, 'night')
    footsteps(c, steps, .5)
    c.at(112, lambda: sfx.howl(1.8), .7)
    c.at(150, lambda: sfx.tremolo([57, 60, 63], 1.2), .5)
    c.at(160, lambda: sfx.growl(1.0), 1.0)
    c.at(160, lambda: sfx.brass([49, 55, 58], .6), .8)
    c.at(176, lambda: sfx.growl(.7), .9)
    for k in range(170, 192, 3):
        c.at(k, sfx.thud, .5)
    return c


def evade():
    """from above: he throws himself aside; it sails over where he stood and away into the dark"""
    c = Clip('EVADE', miss='GATE')
    for i in T(36):
        if i < 20:
            cm = cam((HX + 4, 70, HZ - 8), (HX - 2, 0, HZ + 2))
        else:
            cm = cam((HX + 26, 10, HZ - 26), (HX + 6, 10, HZ + 10))
        cv = night(cm, i + 192)
        k = seg(i, 0, 10)
        if i < 10:
            p, hx, y = mix(DIVE, DUCK, k), HX + lerp(0, 9, ease(k)), lerp(8, R.ground_y(DUCK), k)
        elif i < 22:
            p, hx, y = mix(DUCK, STAND, seg(i, 14, 22)), HX + 9, None
        else:
            p, hx, y = walk_pose(i * math.pi / 6), HX + 9 + 3 * seg(i, 22, 36), None
        items = [((hx, 8, HZ), lambda: hero3(cv, cm, hx, HZ + 4 * seg(i, 22, 36), dict(p, cape=60), 0 if i < 22 else 285, y=y))]
        if i < 18:
            q = seg(i, 0, 18)
            wx, wz = lerp(HX - 9, HX + 30, q), lerp(HZ + 6, HZ - 30, q)
            items.append(((wx, 8, wz), lambda: wolf3(cv, cm, wx, wz, (1, -1.1), 14 * math.sin(q * math.pi), ph=i, leap=1 - seg(i, 10, 18), jaw=0.8)))
        draw_sorted(cm, items)
        fadeout(cv, i, 30, 6)
        c.add(cv)
    bed(c, 36, 'night')
    c.at(0, lambda: sfx.whoosh(.4), .9)
    c.at(2, lambda: sfx.voice(300, 420, .25, 'h', 'u', 0), .8)
    c.at(12, lambda: sfx.howl(.6) * .8)
    c.at(16, win_sting, .8)
    return c


def stand():
    """low, in front of him: he plants his feet and roars; the wolf checks, tumbles and slinks off"""
    c = Clip('STAND', miss='GATE')
    cm = cam((HX + 16, 4, HZ + 34), (HX - 4, 13, HZ))
    for i in T(36):
        cv = night(cm, i + 192)
        p = mix(STAND, GUARD, seg(i, 0, 3)) if i < 24 else mix(GUARD, walk_pose(i * math.pi / 6), seg(i, 24, 28))
        p = dict(p, mouth='yell' if 2 < i < 10 else 'shut', sword=None)
        hz = HZ if i < 26 else HZ + 14 * seg(i, 26, 36)
        items = [((HX, 10, hz), lambda: hero3(cv, cm, HX, hz, p, 240 if i < 26 else 265))]
        if i < 8:
            wx, wz = HX - 9 - i * 1.2, HZ + 6 + i * 1.5
            items.append(((wx, 8, wz), lambda: wolf3(cv, cm, wx, wz, (1, -0.6), 8 - i, ph=i, leap=1 - i / 8.0, jaw=1.0)))
        elif i < 26:
            wx, wz = HX - 18 - (i - 8) * 2.5, HZ + 16 + (i - 8) * 2
            items.append(((wx, 8, wz), lambda: wolf3(cv, cm, wx, wz, (-1, 0.6), ph=i * 1.1, jaw=0.2, snarl=False)))
        draw_sorted(cm, items)
        fadeout(cv, i, 30, 6)
        c.add(cv)
    bed(c, 36, 'night')
    c.at(0, lambda: sfx.clank(1.0, 1.4))
    c.at(2, lambda: sfx.voice(220, 260, .5, 'a', 'o', .2), .9)
    c.at(5, lambda: sfx.howl(.5) * .9)
    c.at(12, win_sting, .8)
    return c


def mauled():
    """over the wolf's shoulder as it bears him down"""
    c = Clip('MAULED')
    for i in T(42):
        cm = cam((HX - 26, 18, HZ + 24), (HX, 6, HZ))
        cv = night(cm, i + 192)
        k = seg(i, 0, 8)
        p = mix(dict(STAND, mouth='yell', brow='scared'), FLAIL, k) if i < 8 else mix(FLAIL, LIE, seg(i, 8, 14))
        y = None if i < 8 else lerp(R.ground_y(FLAIL), 3, seg(i, 8, 14))
        wx, wz = lerp(HX - 9, HX - 3, k), lerp(HZ + 6, HZ + 1, k)
        draw_sorted(cm, [((HX, 8, HZ), lambda: hero3(cv, cm, HX, HZ, p, 120, y=y)),
                         ((wx, 8, wz), lambda: wolf3(cv, cm, wx, wz, (1, -0.4), 4 * (1 - seg(i, 8, 14)), ph=i * 0.3, leap=1 - k * 0.6,
                                                     jaw=1.0 if i % 4 < 2 else 0.4))])
        shake(cv, jolt(i) if 6 < i < 16 else 0)
        fadeout(cv, i, 18, 12)
        c.add(cv)
    bed(c, 42, 'night')
    c.at(0, lambda: sfx.growl(1.2), 1.1)
    c.at(1, lambda: sfx.voice(500, 250, .9, 'a', 'o', .3), .9)
    c.at(6, sfx.thud, 1.2)
    c.at(18, death_sting, .9)
    return c


def clips():
    return [prologue(0), prologue(1), journey(), evade(), stand(), mauled()]
