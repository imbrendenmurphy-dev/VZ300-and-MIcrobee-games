"""5. The goblin's treasure: a thief offers a ruby.  Bargain (up), chase it (right: mind the trapdoor),
or let it go."""
from common import *
import shots

from stage import *

GK = 0.8                     # the goblin's size
HZ = 40.0                    # where he stands to talk; the trapdoor (64-76) lies between them
GZ = 86.0                    # where the goblin beckons from
TZ0, TZ1 = S3.TRAP[2], S3.TRAP[3]


def gob(cv, cm, x, z, pose, heading=(0, -1), y=0.0, **kw):
    return S3.billboard(cv, cm, (x, 16 * GK + y, z), cast.goblin, GK, heading=heading, pose=pose, **kw)


def scene(cm, i, items, trap=0.0):
    cv = S3.passage3(cm, i, trap)
    draw_sorted(cm, [(pt, (lambda f=f: f(cv))) for pt, f in items])
    return cv


def arc3(cv, cm, a, b, k, col, hgt=10):
    p = [lerp(a[j], b[j], k) for j in range(3)]
    p[1] += hgt * math.sin(k * math.pi)
    x, y, z = cm.proj(p)
    if z > 1:
        r = max(1.0, cm.f * 0.6 / z)
        cv.px[Canvas.ellipse(x, y, r, r)] = NAMES[col]
        cv.plot(x - 1, y - 1, 'Y')


def scuttle(ph):
    return dict(run_pose(ph), lean=30, sh_f=150, el_f=-20)


BECKON = lambda t: dict(STAND, lean=8, sh_f=150, el_f=-20 - 20 * math.sin(t * 0.6), sh_b=-60, el_b=-60, hip_f=25, kn_f=-30, hip_b=-20, kn_b=-30)


def c_goblin():
    c = Clip('GOBLIN', win=44, wend=64, moves={UP: 'BARGAIN', RIGHT: 'CHASE'}, miss='TREASURE', flags=CHECKPOINT)
    steps = []
    for i in T(84):
        if 30 <= i < 44:
            cv = shots.goblin_cu(i, grin=0.6 + 0.4 * math.sin(i * 0.7) ** 2, wink=36 <= i < 39)
            c.add(cv); continue
        if i < 24:
            p = walk_pose(i * math.pi / 5); z = lerp(0, HZ, i / 24.0)
            if beat(i, 5): steps.append(i)
        elif i < 64:
            p = dict(STAND, head=-5, mouth='open' if 24 <= i < 30 else 'shut'); z = HZ
        else:
            p = walk_pose(i * math.pi / 5); z = lerp(HZ, HZ + 14, seg(i, 70, 84))
        items = [((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, 270))]
        if 24 <= i < 30:
            gz = lerp(140, GZ, seg(i, 24, 30))
            items.append(((2, 8, gz), lambda cv: gob(cv, cm, 2, gz, scuttle(i), (0, -1), ruby=False)))
        elif 30 <= i < 64:
            items.append(((2, 8, GZ), lambda cv: gob(cv, cm, 2, GZ, BECKON(i), (0, -1), ruby_glow=0.6 + 0.4 * math.sin(i * 0.4))))
        elif i >= 64:
            gz = GZ if i < 70 else lerp(GZ, 160, seg(i, 70, 82))
            gp = dict(STAND, lean=-10, head=-20) if i < 70 else scuttle(i)
            items.append(((2, 8, gz), lambda cv: gob(cv, cm, 2, gz, gp, (0, -1) if i < 70 else (0.3, 1), grin=1.0)))
        if i < 24:                                  # behind him down the long passage
            cm = cam((-4, 12, z - 30), (1, 9, z + 50))
        elif i < 30:                                # at floor level, it comes scuttling out of the dark at us
            cm = cam((5, 2, GZ - 20), (1, 6, GZ + 30))
        else:                                       # over his shoulder: the goblin, the trapdoor between them
            cm = cam((-9, 17, HZ - 30), (3, 6, GZ - 10))
        cv = scene(cm, i, items)
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 84, 'dungeon')
    footsteps(c, steps, .6)
    c.at(24, sfx.cackle, .9)
    c.at(30, lambda: sfx.say('A ruby for a shiny coin? Hee hee!', 'David', 2, 1.55), 1.0)
    c.at(30, lambda: sfx.harp([69, 72, 76, 81], .1, 1.2) * .5)
    c.at(64, lambda: sfx.voice(500, 300, .4, 'u', 'u', .8), .8)                    # a rude noise
    c.at(70, sfx.cackle, .7)
    return c


def c_bargain():
    """side on and low: a coin spins over the trapdoor, the ruby flies back"""
    c = Clip('BARGAIN', miss='TREASURE', give=RUBY)
    cm = cam((34, 8, (HZ + GZ) / 2), (0, 11, (HZ + GZ) / 2))
    for i in T(42):
        p = dict(STAND, sh_f=lerp(30, 120, seg(i, 0, 4)) if i < 10 else (150 if i >= 20 else 60), el_f=-10)
        items = [((0, 10, HZ), lambda cv: hero3(cv, cm, 0, HZ, p, 270, hold='ruby' if i >= 20 else None, t=i))]
        if i < 22:
            items.append(((2, 8, GZ), lambda cv: gob(cv, cm, 2, GZ, BECKON(i), (0, -1), ruby=i < 10, ruby_glow=0.5)))
        else:
            gz = lerp(GZ, 160, seg(i, 22, 36))
            items.append(((2, 8, gz), lambda cv: gob(cv, cm, 2, gz, scuttle(i), (0, 1), ruby=False)))
        cv = scene(cm, i, items)
        if i < 10:
            arc3(cv, cm, (0, 20, HZ + 3), (2, 14, GZ - 3), seg(i, 1, 10), 'Y')
        elif i < 20:
            arc3(cv, cm, (2, 14, GZ - 3), (0, 20, HZ + 3), seg(i, 10, 20), 'R')
        fadeout(cv, i, 34, 8)
        c.add(cv)
    bed(c, 42, 'dungeon')
    c.at(1, lambda: sfx.chime([93], .4) * .6)
    c.at(10, lambda: sfx.chime([88], .4) * .6)
    c.at(20, item_sting, .9)
    c.at(22, sfx.cackle, .7)
    return c


def c_chase():
    """from beyond the trapdoor, low: he runs at us after it and the floor drops away in front of him"""
    c = Clip('CHASE', win=12, moves={UP: 'CATCH'}, wrong='PIT', miss='PIT')
    cm = cam((7, 7, TZ1 + 24), (-1, 6, HZ))
    for i in T(30):
        trap = seg(i, 14, 18)
        if i < 14:
            p = run_pose(i * math.pi / 4); z = lerp(HZ, TZ0 - 2, i / 14.0)
        else:
            p = dict(TEETER, sh_f=TEETER['sh_f'] + math.sin(i * 0.9) * 25); z = TZ0 - 2
        gz = lerp(GZ, 92, seg(i, 0, 12))
        gp = scuttle(i) if i < 12 else dict(STAND, lean=-10)
        cv = scene(cm, i, [((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, 90)),
                           ((-8, 8, gz), lambda cv: gob(cv, cm, -8, gz, gp, (0.2, 1) if i < 12 else (0.3, -1), grin=1.0))], trap)
        c.add(cv)
    bed(c, 30, 'dungeon')
    footsteps(c, range(0, 14, 3), .6)
    c.at(0, sfx.cackle, .8)
    c.at(14, lambda: sfx.clank(1.0, .5))
    c.at(14, sfx.crack, 1.0)
    c.at(15, lambda: sfx.tremolo([62, 65, 68], .7), .6)
    c.at(16, lambda: sfx.voice(380, 300, .5, 'o', 'a', .2), .9)
    return c


def c_catch():
    """side on: the leap over the open pit, and he has it by the collar"""
    c = Clip('CATCH', miss='TREASURE', give=RUBY)
    cm = cam((40, 12, 84), (0, 6, 86))
    for i in T(44):
        if i < 12:
            k = i / 12.0
            p = mix(TAKEOFF, AIR, k * 2) if k < 0.5 else mix(AIR, REACH, k * 2 - 1)
            z, y = lerp(TZ0 - 2, 98, k), R.ground_y(TAKEOFF) + 12 * math.sin(k * math.pi)
        elif i < 16:
            p, z, y = mix(REACH, LAND, seg(i, 12, 16)), 98, None
        else:
            p, z, y = dict(STAND, sh_f=lerp(80, 165, seg(i, 22, 28)), el_f=-10), 98, None
        items = [((0, 10, z), lambda cv: hero3(cv, cm, 0, z, p, 270, y=y, hold='ruby' if i >= 22 else None, t=i))]
        if i < 22:
            items.append(((0, 8, 112), lambda cv: gob(cv, cm, 0, 112, dict(FLAIL, lean=-20), (0, -1), y=2 if 16 <= i < 22 else 0, grin=0.0, ruby=i < 20)))
        else:
            gz = lerp(112, 160, seg(i, 22, 32))
            items.append(((0, 8, gz), lambda cv: gob(cv, cm, 0, gz, scuttle(i), (0, 1), ruby=False, grin=0.0)))
        cv = scene(cm, i, items, 1.0)
        fadeout(cv, i, 36, 8)
        c.add(cv)
    bed(c, 44, 'dungeon')
    c.at(0, lambda: sfx.voice(300, 420, .3, 'h', 'u', 0), .9)
    c.at(0, lambda: sfx.whoosh(.5), .9)
    c.at(12, sfx.thud, 1.2)
    c.at(16, lambda: sfx.voice(900, 1300, .4, 'e', 'i', .2), .8)
    c.at(22, item_sting, .9)
    return c


def c_pit():
    c = Clip('PIT')
    for i in T(44):
        if i < 6:                                   # from above as the floor goes from under him
            cm = cam((4, 34, TZ0 - 12), (0, -10, TZ0 + 6))
            p = mix(TEETER, FLAIL, i / 6.0)
            cv = scene(cm, i, [((0, 10, TZ0 + 2), lambda cv: hero3(cv, cm, 0, TZ0 + 2, p, 270, y=R.ground_y(TEETER) - i * i * 0.8))], 1.0)
        else:
            cv = shots.pit_down(i, seg(i, 6, 30), goblin_peek=i > 14)
            fadeout(cv, i, 30, 10)
        c.add(cv)
    c.at(0, lambda: sfx.voice(650, 200, 1.4, 'a', 'o', .3), 1.0)
    c.at(0, lambda: sfx.whoosh(1.2, up=False), .8)
    c.at(16, sfx.cackle, .9)
    c.at(28, lambda: sfx.crash(.6) * .5)
    c.at(30, death_sting, .9)
    return c


def clips():
    return [c_goblin(), c_bargain(), c_chase(), c_catch(), c_pit()]
