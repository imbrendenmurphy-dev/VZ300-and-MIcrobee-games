"""2. The castle gate: a skeletal guardian claws up out of the flagstones (strike: fire);
then the portcullis drops (go through: up)."""
from common import *
import shots

from stage import *

GZ = S3.GATE_Z
HZ = GZ - 22                 # where he faces the skeleton
SZ = GZ - 8                  # where it claws up
SK = 1.05


def skel(cv, cm, x, z, pose, rise=1.0, crumble=0.0, eyes=True, heading=(0, -1)):
    return S3.billboard(cv, cm, (x, 16.5 * SK, z), cast.skeleton, SK, heading=heading, pose=pose, rise=rise, crumble=crumble, eyes=eyes)


SK_SWING = lambda k: dict(sword=lerp(200, 70, k), sh_f=lerp(200, 80, k), el_f=lerp(-20, 0, k), lean=lerp(-6, 18, k),
                          hip_f=25, kn_f=-15, hip_b=-20, kn_b=-10)


def c_gate():
    c = Clip('GATE', win=44, moves={FIRE: 'PORTC'}, wrong='SKELKILL', miss='SKELKILL', flags=CHECKPOINT)
    steps = []
    for i in T(64):
        if i < 26:
            p = walk_pose(i * math.pi / 5)
            if beat(i, 5): steps.append(i)
            z = lerp(-14, HZ, i / 26.0)
            if i < 14:                                     # low behind him, the wall towering over the road
                cm = cam((4, 3, z - 26), (0, 34, GZ))
                cv = S3.gate(cm, i)
                hero3(cv, cm, 0, z, p, 270)
            else:                                          # three-quarter front as he comes up to it
                cm = cam((22, 12, HZ + 14), (0, 12, z))
                cv = S3.gate(cm, i)
                hero3(cv, cm, 0, z, p, 250)
            fadein(cv, i, 6)
        elif i < 34:
            cv = shots.bone_hand(i, seg(i, 26, 34) * 1.1)
        else:                                              # over his shoulder: it rises between him and the gate
            p = mix(STAND, GUARD, seg(i, 34, 40))
            p = dict(p, brow='scared', mouth='open' if i < 40 else 'shut')
            rise = ease(seg(i, 34, 44))
            sz = SZ - 9 * ease(seg(i, 46, 58))
            sk = SK_SWING(0) if i < 58 else SK_SWING(seg(i, 58, 64) * 0.5)
            if i < 46:
                sk = dict(sk, sword=150, sh_f=150)
            if 46 <= i < 58:
                sk = dict(sk, **{k: v for k, v in walk_pose(i * math.pi / 4).items() if k.startswith(('hip', 'kn'))})
            push = 4 * seg(i, 44, 64)
            cm = cam((-15, 18 - push * 0.5, HZ - 36 + push), (6, 13, SZ))
            cv = S3.gate(cm, i)
            draw_sorted(cm, [((0, 10, HZ), lambda: hero3(cv, cm, 0, HZ, p, 280)),
                             ((6, 10, sz), lambda: skel(cv, cm, 6, sz, sk, rise=rise, heading=(-0.4, -1)))])
        c.add(cv)
    bed(c, 64, 'night')
    footsteps(c, steps, .6)
    c.at(26, lambda: sfx.rumble(1.0), 1.0)
    c.at(28, lambda: sfx.rattle(1.2), 1.0)
    c.at(30, sfx.crack, 1.0)
    c.at(34, lambda: sfx.brass([49, 55, 58], .7), .8)
    c.at(36, lambda: sfx.rattle(.8), .9)
    c.at(44, lambda: sfx.tremolo([60, 63, 66], 1.0), .6)
    for k in range(46, 58, 4):
        c.at(k, lambda: sfx.rattle(.15), .7)
    return c


def c_portc():
    c = Clip('PORTC', win=32, moves={UP: 'DASH'}, wrong='CRUSH', miss='CRUSH')
    for i in T(56):
        if i < 6:
            p = mix(SLASH0, SLASH1, ease(i / 5.0)); z = HZ
        elif i < 18:
            p = mix(SLASH1, STAND, seg(i, 8, 16)); z = HZ
        elif i < 32:
            p = walk_pose(i * math.pi / 5); z = lerp(HZ, GZ - 4, seg(i, 18, 32))
        else:
            p = dict(STAND, head=-35, brow='scared', mouth='open'); z = GZ - 4
        drop = 0.0 if i < 34 else (0.06 if i < 38 else 0.06 + 0.84 * seg(i, 38, 56) ** 2)
        if i < 18:                                         # side on: the stroke, the bones fly apart
            cm = cam((30, 10, HZ - 2), (0, 12, HZ + 6))
            cv = S3.gate(cm, i, drop)
            draw_sorted(cm, [((0, 10, z), lambda: hero3(cv, cm, 0, z, p, 0 if False else 285, )),
                             ((2, 10, SZ), lambda: skel(cv, cm, 2, SZ - 9, SK_SWING(0.5), crumble=seg(i, 3, 18), eyes=i < 4))])
        elif i < 32:                                       # behind him as he walks into the arch
            cm = cam((-5, 9, z - 26), (0, 14, GZ + 10))
            cv = S3.gate(cm, i, drop)
            hero3(cv, cm, 0, z, p, 272)
        else:                                              # beneath it, looking up past him at the spikes
            cm = cam((12, 2, GZ - 26), (0, 25, GZ))
            cv = S3.gate(cm, i, drop)
            hero3(cv, cm, 0, z, p, 110)
        shake(cv, 1 if 34 <= i < 37 else 0)
        c.add(cv)
    bed(c, 56, 'night')
    c.at(0, lambda: sfx.whoosh(.3), .9)
    c.at(2, sfx.crack, 1.0)
    c.at(3, lambda: sfx.rattle(1.0), 1.2)
    c.at(10, lambda: sfx.brass([62, 66, 69], .4), .5)
    c.at(34, lambda: sfx.clank(1.2, .6))
    c.at(35, lambda: sfx.rattle(.6) * .6)
    c.at(38, lambda: sfx.noise(1.0, 200, 2000) * np.linspace(.2, 1, int(1.0 * sfx.SR)) * .6)     # chains running out
    c.at(38, lambda: sfx.tremolo([62, 65, 68], .9), .6)
    return c


def c_dash():
    """from inside the passage: he runs at us and it slams down behind him"""
    c = Clip('DASH', miss='HALL')
    cm = cam((3, 9, GZ + 40), (0, 11, GZ - 10))
    for i in T(32):
        drop = min(1.0, 0.6 + 0.4 * seg(i, 0, 6))
        cv = S3.gate(cm, i, drop, dust=1.0 if 6 <= i < 14 else 0.0)
        z = lerp(GZ - 4, GZ + 34, seg(i, 0, 24))
        if i < 26:
            hero3(cv, cm, 0, z, run_pose(i * math.pi / 4), 90)
        shake(cv, jolt(i) if 6 <= i < 10 else 0)
        fadeout(cv, i, 22, 10)
        c.add(cv)
    c.at(0, lambda: sfx.voice(300, 400, .3, 'h', 'a', 0), .9)
    c.at(6, lambda: sfx.crash(1.0), 1.2)
    c.at(6, lambda: sfx.clank(1.0, .5))
    c.at(12, win_sting, .8)
    return c


def c_crush():
    c = Clip('CRUSH')
    cm = cam((-8, 7, GZ - 30), (0, 14, GZ))
    for i in T(40):
        drop = min(1.0, 0.9 + 0.1 * seg(i, 0, 2))
        cv = S3.gate(cm, i, drop, dust=1.0 if i < 12 else 0)
        if i < 2:
            hero3(cv, cm, 0, GZ - 4, dict(STAND, head=-35, brow='scared', mouth='yell'), 250)
        shake(cv, jolt(i) if i < 6 else 0)
        fadeout(cv, i, 16, 12)
        c.add(cv)
    c.at(0, lambda: sfx.crash(1.2), 1.3)
    c.at(0, lambda: sfx.clank(1.0, .5))
    c.at(16, death_sting, .9)
    return c


def c_skelkill():
    """over the skeleton's shoulder as its blade comes down"""
    c = Clip('SKELKILL')
    cm = cam((10, 20, SZ + 16), (0, 6, HZ - 2))
    for i in T(42):
        k = seg(i, 0, 6)
        p = mix(GUARD, STAGGER, k) if i < 8 else mix(STAGGER, LIE, seg(i, 8, 16))
        p = dict(p, mouth='yell') if i < 12 else p
        y = None if i < 8 else lerp(R.ground_y(STAGGER), 3, seg(i, 8, 16))
        cv = S3.gate(cm, i)
        hz = HZ - 6 * seg(i, 0, 16)
        draw_sorted(cm, [((0, 10, hz), lambda: hero3(cv, cm, 0, hz, p, 90, y=y)),
                         ((3, 10, SZ - 9), lambda: skel(cv, cm, 3, SZ - 9, SK_SWING(min(1, 0.5 + k))))])
        fadeout(cv, i, 20, 12)
        c.add(cv)
    c.at(0, lambda: sfx.whoosh(.3), 1.0)
    c.at(3, sfx.thud, 1.3)
    c.at(3, lambda: sfx.voice(500, 250, .8, 'a', 'o', .3), .9)
    c.at(12, lambda: sfx.rattle(1.0), 1.0)
    c.at(20, death_sting, .9)
    return c


def clips():
    return [c_gate(), c_portc(), c_skelkill(), c_crush(), c_dash()]
