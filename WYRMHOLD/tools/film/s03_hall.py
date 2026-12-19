"""3. The crusher hall, staged in depth.  We follow him into a long torchlit hall; a low angle up at the block
in the ceiling as its chains groan; behind him as it drops and the arch in the right wall glimmers.
Right: a dive through the arch, seen from the passage beyond as the block slams down behind him."""
from common import *
import rig3d as R
import sets3d as S3


def follow(i, z, pose, crush=0.0, flash=0, dust=0.0, back=34, high=20, yaw=272):
    cam = R.Cam((3, high, z - back)).look_at((2, 14, z + 30))
    cv = S3.hall(cam, i, crush=crush, flash=flash)
    S3.block(cv, cam, crush, i, dust=dust)
    R.hero(cv, cam, (0, R.ground_y(pose), z), pose, yaw)
    return cv


def c_hall():
    c = Clip('HALL', win=34, moves={RIGHT: 'THROUGH'}, wrong='SQUASH', miss='SQUASH', flags=CHECKPOINT)
    steps = []
    for i in T(52):
        if i < 16:                                      # we follow him in, high and wide
            p = walk_pose(i * math.pi / 5)
            if beat(i, 5): steps.append(i)
            cv = follow(i, lerp(-4, 16, i / 16.0), p, back=84, high=34)
        elif i < 28:                                    # low, looking up: the block, the chains straining
            cam = R.Cam((2, 3, 16)).look_at((0, 40, 46))
            jit = 0.012 * abs(math.sin(i * 2.7)) if i >= 20 else 0.0
            cv = S3.hall(cam, i, crush=jit)
            S3.block(cv, cam, jit, i, dust=0.3 if i >= 20 else 0.0)
        elif i < 34:                                    # behind him; he has stopped beneath it, looking up
            p = dict(walk_pose(28 * math.pi / 5), head=-25, brow='scared')
            cv = follow(i, 26 + (i - 28) * 0.8, p, dust=0.3, back=60, high=26)
        else:                                           # it falls; the arch glimmers
            crush = 0.85 * seg(i, 34, 52) ** 2
            p = dict(STAND, head=-40, brow='scared', mouth='yell', sh_f=150, el_f=-30)
            cv = follow(i, 31, p, crush=crush, flash=1 if (i // 3) % 2 == 0 else 2, dust=0.6, back=52, high=12, yaw=290)
            shake(cv, jolt(i) if i < 38 else 0)
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 52, 'dungeon')
    footsteps(c, steps, .6)
    c.at(20, lambda: sfx.noise(.6, 300, 1500) * np.linspace(1, 0, int(.6 * sfx.SR)) * .4)      # grit trickles
    c.at(18, lambda: sfx.voice(150, 120, .8, 'u', 'o', .6) * .4)                                 # the chains groan
    c.at(34, sfx.crack, 1.3)
    c.at(34, lambda: sfx.clank(1.0, .7))
    c.at(35, lambda: sfx.tremolo([62, 65, 68], .8), .6)
    c.at(36, lambda: sfx.whoosh(.7, up=False), .8)
    return c


def c_through():
    c = Clip('THROUGH', miss='ARMOURY')
    cam = R.Cam((96, 12, 50)).look_at((0, 10, 50))
    for i in T(36):
        crush = min(1.0, 0.85 + 0.15 * seg(i, 0, 3))
        cv = S3.hall(cam, i, crush=crush, right_wall=False)
        S3.block(cv, cam, crush, i, dust=1.0 if 3 <= i < 16 else 0.0)
        S3.passage(cv, cam, i)
        if i < 8:                                       # the dive, through the arch towards us
            k = i / 8.0
            p = DIVE
            R.hero(cv, cam, (lerp(6, 30, k), 5 + 5 * math.sin(k * math.pi), 50), p, 0)
        elif i < 18:
            p = mix(DUCK, STAND, seg(i, 11, 18))
            R.hero(cv, cam, (32, R.ground_y(p), 50), p, 0)
        else:                                           # up and running, past us down the passage
            p = run_pose(i * math.pi / 4)
            R.hero(cv, cam, (lerp(32, 70, seg(i, 18, 36)), R.ground_y(p), 50 + 3 * seg(i, 18, 36)), p, 12)
        shake(cv, jolt(i) if 3 <= i < 8 else 0)
        fadeout(cv, i, 28, 8)
        c.add(cv)
    bed(c, 36, 'dungeon')
    c.at(0, lambda: sfx.voice(300, 420, .3, 'h', 'a', 0), .8)
    c.at(3, lambda: sfx.crash(1.0), 1.3)
    c.at(4, lambda: sfx.thud(1.6))
    c.at(14, win_sting, .8)
    return c


def c_squash():
    c = Clip('SQUASH')
    cam = R.Cam((0, 5, 14)).look_at((0, 26, 48))
    p = dict(STAND, head=-40, mouth='yell', brow='scared', sh_f=160, el_f=-20, sh_b=150, el_b=-20, spread=30)
    for i in T(38):
        crush = min(1.0, 0.85 + 0.15 * seg(i, 0, 3))
        cv = S3.hall(cam, i, crush=crush)
        S3.block(cv, cam, crush, i, dust=1.0 if i < 14 else 0.0)
        if i < 3:
            R.hero(cv, cam, (0, R.ground_y(p), 46), p, 92)
        shake(cv, jolt(i) if 2 <= i < 8 else 0)
        fadeout(cv, i, 16, 12)
        c.add(cv)
    c.at(0, lambda: sfx.crash(1.2), 1.3)
    c.at(1, lambda: sfx.thud(1.8))
    c.at(16, death_sting, .9)
    return c


def clips():
    return [c_hall(), c_through(), c_squash()]
