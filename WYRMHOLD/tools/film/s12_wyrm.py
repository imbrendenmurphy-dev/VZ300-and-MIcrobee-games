"""12-13. The sleeping wyrm and its waking.  Creep in; when its eye twitches, freeze (down).  Take the
Sunstone; when the jaws fill with fire, dive behind the chest (left or down).  Then the wyrm lunges:
raise the Sunstone (fire)."""
from common import *

from stage import *

REST = (60.0, 9.0, 72.0)         # the head (its jaw hinge) laid down on the hoard, asleep
HEAD_TO = (-1.0, -0.45)          # its snout points across the cave, the stone before its nostrils
SX, SY, SZ = S3.STONE3


def head_at(rise=0.0, reach=0.0, tz=32.0):
    """where the head is: raised by `rise`, lunging toward a hero at z `tz` by `reach` 0..1"""
    x, y, z = REST
    y += rise
    if reach:
        x = lerp(x, 60.0, reach)
        y = lerp(y, 14.0, reach)
        z = lerp(z, tz + 28, reach)
    return (x, y, z)


def shoot(cm, i, head, things=(), **kw):
    """lair() but with the wyrm's parts sorted in among everything else"""
    jaw = kw.pop('jaw', 0.0); eye = kw.pop('eye', 'shut'); throat = kw.pop('throat', 0.0)
    stone_on = kw.pop('stone_on', True); flames = kw.pop('flames', None); show_head = kw.pop('show_head', True)
    box = {}
    def items_for(cv):
        its = [(pt, (lambda f=f: lambda: f(cv, cm))()) for pt, f in things]
        if stone_on:
            its.append(((SX, SY, SZ), lambda: S3.sunstone3(cv, cm, (SX, SY, SZ), i)))
        its += S3.wyrm_items(cm, cv, head, HEAD_TO, jaw, eye, throat, t=i, show_head=show_head)
        return its
    cv = S3.lair3(cm, i, items=[], deferred=items_for, **kw)
    if flames is not None:
        reach, tx, tz = flames
        mx, my, k = S3.mouth_of(cm, head, HEAD_TO)
        p = cm.proj((tx, 4, tz))
        scenes.flame_blast(cv, mx, my, i, reach, p[0] - mx, p[1] - my, max(0.5, min(1.6, k * 1.2)))
    return cv


def him(z, pose, yaw=270, x=-3.0, **kw):
    return ((x, 10, z), lambda cv, cm: hero3(cv, cm, x, z, pose, yaw, **kw))


def c_sneak():
    c = Clip('SNEAK', win=44, moves={DOWN: 'STEAL'}, wrong='WOKEN', miss='WOKEN', flags=CHECKPOINT)
    for i in T(66):
        if 40 <= i < 46:
            cv = paint.eye_ecu(i, open_=0.25 * abs(math.sin((i - 40) * 0.9)), slit=5)
            letterbox(cv)
            c.add(cv); continue
        z = lerp(-6, 28, seg(i, 0, 40))
        p = TIPTOE(i * math.pi / 8) if i < 40 else TIPTOE(40 * math.pi / 8)
        eye = 'shut' if i < 46 else ('half' if (i // 4) % 2 else 'shut')
        if i < 16:                                  # high and wide: a small figure on the gold, the coils beyond
            cm = cam((-40, 36, 0), (14, 14, 70))
        elif i < 30:                                # low behind him: the sleeping head looms ahead
            cm = cam((-14, 10, z - 28), (10, 14, 70))
        else:                                       # from beside the head, looking back at him coming
            cm = cam((54, 7, -18), (22, 10, 42))
        cv = shoot(cm, i, REST, [him(z, p)], eye=eye)
        fadein(cv, i, 8)
        c.add(cv)
    bed(c, 66, 'lair')
    for k in range(0, 66, 30):
        c.at(k, lambda: sfx.breath(1.4) * .9)
    c.at(0, lambda: sfx.harp([74, 78, 81, 86, 90], .15, 2.0) * .35)
    for k in range(16, 66, 12):
        c.at(k, sfx.heart, .7)
    c.at(40, lambda: sfx.growl(.6) * .6)
    c.at(40, lambda: sfx.tremolo([61, 64, 67], 1.0), .5)
    return c


def c_steal():
    c = Clip('STEAL', win=74, moves={LEFT | DOWN: 'DODGE'}, wrong='BURN', miss='BURN')
    for i in T(112):
        if 36 <= i < 46:
            cv = paint.eye_ecu(i, open_=ease(seg(i, 36, 40)), slit=lerp(6, 1.6, seg(i, 38, 46)), look=-0.6)
            c.add(cv); continue
        if 46 <= i < 54:
            cv = paint.face_cu(i, fear=1.0, mouth=seg(i, 47, 50), look=1.0)
            c.add(cv); continue
        kw = dict(eye='shut')
        if i < 14:                                  # frozen, low from the side, the head just beyond
            z, p, hold = 28, dict(DUCK, head=-10), None
            kw['eye'] = 'half' if i < 6 else 'shut'
            cm = cam((-30, 6, 18), (14, 14, 60))
            head = REST
        elif i < 30:                                # over his shoulder, creeping up to the stone
            z, p, hold = lerp(28, 36, seg(i, 14, 30)), TIPTOE(i * math.pi / 8), None
            cm = cam((-12, 10, z - 26), (4, 6, 52))
            head = REST
        elif i < 36:                                # low beside the stone: he lifts it
            z, p = 36, mix(DUCK, dict(HOLDUP, sh_f=120), seg(i, 30, 35))
            hold = 'stone' if i >= 32 else None
            kw['stone_on'] = i < 32
            cm = cam((-20, 4, 52), (-2, 8, 36))
            head = REST
        else:                                       # low behind him: the head rises over him, the jaws fill with fire
            k = seg(i, 54, 74)
            z = lerp(36, 30, ease(k))
            p = mix(dict(HOLDUP, sh_f=120), dict(GUARD, sword=None, sh_f=90, el_f=-40), seg(i, 54, 60))
            hold = 'stone'
            head = head_at(rise=30 * ease(seg(i, 54, 70)))
            kw = dict(eye='open', jaw=seg(i, 60, 90), throat=seg(i, 66, 90), stone_on=False,
                      chest_flash=(1 if (i // 3) % 2 == 0 else 2) if i >= 74 else 0)
            cm = cam((10, 3, z - 24), (20, 34, 70))
        cv = shoot(cm, i, head, [him(z, p, hold=hold, t=i)], **kw)
        c.add(cv)
    bed(c, 112, 'lair')
    c.at(0, sfx.heart, .8)
    c.at(14, lambda: sfx.breath(1.4) * .8)
    c.at(32, item_sting, .7)
    c.at(36, lambda: sfx.brass([49, 55, 58], .8), 1.0)
    c.at(36, lambda: sfx.timp(33, 1.0))
    c.at(46, lambda: sfx.voice(400, 700, .5, 'a', 'a', .3), .9)
    c.at(54, lambda: sfx.roar(1.8), 1.0)
    c.at(56, lambda: sfx.tremolo([61, 64, 67], 2.0), .6)
    c.at(80, lambda: sfx.whoosh(.7, up=True) * .8)
    return c


def c_burn(name='BURN', share=None):
    c = Clip(name, share=share)
    if share:
        return c
    for i in T(46):
        if i < 22:
            cv = scenes.fire(t=i, reach=min(1.0, (i + STEP) / 8), hero='recoil')
        else:
            k = min(1.0, (i - 22) / 16)
            cv = scenes.fire(t=i, reach=max(0, 1 - (i - 22) / 5), hero='char', char=k, fade_out=max(0, (i - 38) / 8))
        c.add(cv)
    c.at(0, lambda: sfx.fire(1.1), 1.2)
    c.at(0, lambda: sfx.roar(1.0) * .6)
    c.at(2, lambda: sfx.voice(560, 700, .7, 'a', 'a', .5), .9)
    c.at(22, lambda: sfx.noise(1.2, 1500, 6000) * .15)
    c.at(26, death_sting, .9)
    return c


def c_dodge():
    """he dives behind the chest; the fire breaks over it"""
    c = Clip('DODGE', miss='LUNGE')
    CX, _, CZ = S3.CHEST3
    up = head_at(rise=30)
    for i in T(50):
        kw = dict(eye='open', jaw=1.0, throat=1.0, stone_on=False)
        if i < 7:                                   # high from the side as he dives
            k = (i + STEP) / 7
            p = mix(dict(GUARD, sword=None), DIVE, ease(k))
            th = [him(lerp(30, CZ - 6, k), p, 200, x=lerp(-3, CX, k), y=R.ground_y(DIVE) + 6 * math.sin(k * math.pi))]
            cm = cam((-44, 28, 6), (-2, 8, 40))
        elif i < 34:                                # low behind him: fire pours over the chest
            reach = min(1.0, (i - 6) / 7) if i < 28 else max(0.0, 1 - (i - 27) / 6)
            th = [him(CZ - 6, DUCK, 90, x=CX)]
            kw['flames'] = (reach, CX + 2, CZ - 2)
            cm = cam((-30, 6, CZ - 30), (0, 12, 50))
        else:                                       # he rises with the stone, the jaws closing
            k = (i - 33) / 16.0
            p = mix(DUCK, dict(HOLDUP, sh_f=110), ease(k))
            th = [him(lerp(CZ - 6, 30, ease(k)), p, 280, x=lerp(CX, -4, ease(k)), hold='stone' if k >= 0.5 else None, t=i)]
            kw.update(jaw=max(0.2, 1 - k), throat=max(0, 1 - 2 * k))
            up = head_at(rise=30 - 26 * k)
            cm = cam((-30, 6, CZ - 30), (0, 12, 50))
        c.add(shoot(cm, i, up, th, **kw))
    c.at(0, lambda: sfx.whoosh(.35, up=False), .9)
    c.at(6, lambda: sfx.fire(1.1), 1.2)
    c.at(6, lambda: sfx.roar(1.1) * .5)
    c.at(7, lambda: sfx.thud(1.0))
    c.at(36, lambda: sfx.growl(1.2), .9)
    return c


STONE_POSE = dict(HOLDUP, sh_f=110, el_f=-30)


def c_lunge():
    c = Clip('LUNGE', win=42, moves={FIRE: 'DAWN'}, wrong='EATEN', miss='EATEN', flags=CHECKPOINT)
    HZ2 = 30
    for i in T(66):
        if 8 <= i < 22:
            cv = paint.eye_ecu(i, open_=1.0, slit=lerp(3.5, 1.2, seg(i, 8, 20)), look=math.sin(i * 0.35))
            c.add(cv); continue
        if 22 <= i < 30:
            cv = paint.face_cu(i, fear=lerp(0.4, 1.0, seg(i, 22, 28)), mouth=0.0, look=1.0, sweat=1)
            c.add(cv); continue
        if i < 8:
            reach, jaw = 0.0, 0.2
        elif i < 38:
            reach, jaw = -0.15 * seg(i, 30, 38), 0.5 * seg(i, 30, 38)
        else:
            reach, jaw = 0.72 * ease(seg(i, 40, 66)), 0.5 + 0.5 * seg(i, 38, 46)
        head = head_at(rise=4, reach=max(0, reach), tz=HZ2)
        p = dict(STONE_POSE, brow='scared', mouth='open' if i > 40 else 'shut')
        if i < 8:                                   # down past the wyrm's horns at the small figure with the stone
            cm = cam((-20, 30, -20), (20, 20, 60))
        else:                                       # low beside him: the jaws come down at us both
            cm = cam((56, 8, -16), (26, 14, 44))
        cv = shoot(cm, i, head, [him(HZ2, p, 280, hold='stone', t=i)], eye='open', jaw=jaw, stone_on=False)
        fadein(cv, i, 6)
        c.add(cv)
    bed(c, 66, 'lair')
    c.at(0, lambda: sfx.growl(1.5), .9)
    c.at(8, lambda: sfx.breath(1.0) * 1.2)
    c.at(8, lambda: sfx.tremolo([58, 61, 64], 2.2), .5)
    c.at(22, sfx.heart, 1.0)
    c.at(26, sfx.heart, 1.0)
    c.at(38, lambda: sfx.roar(1.6), 1.1)
    c.at(40, lambda: sfx.brass([49, 52, 55, 58], 1.2), .8)
    return c


def c_eaten():
    c = Clip('EATEN')
    HZ2 = 30
    cm = cam((64, 26, -24), (26, 10, 44))
    for i in T(44):
        reach = 0.72 + 0.12 * seg(i, 0, 4) - 0.6 * seg(i, 14, 34)
        jaw = 1.0 if i < 4 else 0.0
        eye = 'open' if i < 16 else ('half' if i < 22 else 'shut')
        p = dict(STONE_POSE, mouth='yell', brow='scared')
        head = head_at(rise=4, reach=reach, tz=HZ2)
        th = [him(HZ2, p, 280, hold='stone', t=i)] if i < 4 else []
        cv = shoot(cm, i, head, th, eye=eye, jaw=jaw, stone_on=False)
        shake(cv, jolt(i) if 4 <= i < 9 else 0)
        fadeout(cv, i, 24, 12)
        c.add(cv)
    c.at(0, lambda: sfx.voice(540, 300, .5, 'a', 'o', .3), .9)
    c.at(4, sfx.chomp, 1.4)
    c.at(12, lambda: sfx.voice(90, 60, .7, 'o', 'u', .6), 1.0)          # gulp
    c.at(24, death_sting, .9)
    return c


def clips():
    return [c_sneak(), c_steal(), c_burn('WOKEN', share='BURN'), c_burn(), c_dodge(), c_lunge(), c_eaten()]
