"""8. The poisoned fountain: weary, he kneels by a glowing basin.  Drink (down) - the water is poisoned,
but a potion glints on the rim (up) and the ruby, if he has it, purifies him.  Either way he is
restored.  Or leave it and walk on."""
from common import *

from stage import *

BX, BZ, BR = S3.BASIN
KZ = BZ - BR - 4.0             # where he kneels, on the near side of the basin


def him(z, pose, yaw, x=0.0, **kw):
    holder = kw.pop('holder', None)
    def f(cv, cm):
        sil = hero3(cv, cm, x, z, pose, yaw, **kw)
        if holder is not None: holder['sil'] = sil
    return ((x, 10, z), f)


def shoot(cm, i, things, **kw):
    return S3.grotto(cm, i, items=[(pt, (lambda f=f: lambda cv: f(cv, cm))()) for pt, f in things], **kw)


def sick(cv, holder, spec):
    if holder.get('sil') is not None:
        cv.apply(holder['sil'] & ~cast.edge(holder['sil']), spec)


def c_fountain():
    c = Clip('FOUNTAIN', win=42, wend=68, moves={DOWN: 'POISON'}, miss='PRINCESS', flags=CHECKPOINT)
    for i in T(92):
        if i < 34:
            p = dict(walk_pose(i * math.pi / 7), lean=14, head=10, brow='scared'); z = lerp(-14, KZ, i / 34.0)
        elif i < 42:
            p = mix(STAND, KNEEL, seg(i, 34, 40)); z = KZ
        elif i < 68:
            p = dict(KNEEL, head=20 + 5 * math.sin(i * 0.2)); z = KZ
        elif i < 76:
            p = mix(KNEEL, STAND, seg(i, 68, 74)); z = KZ
        else:
            p = walk_pose(i * math.pi / 5); z = KZ
        x = 0.0 if i < 76 else lerp(0, 40, seg(i, 76, 92))
        yaw = 270 if i < 76 else 0
        if i < 20:                                  # from high up by the crack in the roof, sinking down
            cm = glide(i, 0, 20, [((6, 80, 10), (0, 0, 40)), ((10, 46, -10), (0, 4, 36))])
        elif i < 34:                                # low behind him: the glow ahead
            cm = cam((-5, 7, z - 24), (0, 10, BZ))
        elif i < 42:                                # side on as he sinks to his knees
            cm = cam((30, 9, KZ), (0, 8, KZ + 4))
        elif i < 68:                                # across the water at him: his face lit from below; the potion on the rim
            cm = cam((16, 8, BZ + 14), (0, 7, KZ))
        else:
            cm = cam((-24, 12, KZ - 20), (10, 8, KZ + 6))
        cv = shoot(cm, i, [him(z, p, yaw, x=x)], glint=42 <= i < 68)
        fadein(cv, i, 8)
        c.add(cv)
    bed(c, 92, 'garden')
    for k in range(0, 34, 7):
        c.at(k, sfx.thud, .4)
    c.at(10, lambda: sfx.breath(1.4) * .6)
    c.at(30, lambda: sfx.harp([69, 72, 76, 79, 84], .14, 2.0) * .5)
    c.at(42, lambda: sfx.choir([69, 76], 2.0, 'o') * .25)
    return c


def c_poison(name, share=None):
    c = Clip(name, win=26, moves={UP: 'CURED'}, wrong='POISONED', miss='POISONED', test=RUBY, alt='POISON_R')
    for i in T(52):
        poison = seg(i, 8, 14)
        if i < 8:
            p = mix(KNEEL, DRINK, seg(i, 0, 4))
        elif i < 22:
            p = mix(DRINK, CHOKE, seg(i, 8, 12))
            p = dict(p, lean=p['lean'] + math.sin(i * 1.5) * 6)
        else:
            p = dict(mix(CHOKE, dict(DRINK, lean=70, head=-10), seg(i, 22, 30)), sh_f=lerp(70, 40, seg(i, 30, 52)))
        holder = {}
        if i < 22:                                  # side on, close: he drinks, the water turns
            cm = cam((20, 8, KZ + 2), (0, 8, KZ + 2))
        else:                                       # from above: he slumps over the rim, the potion glints within reach
            cm = cam((14, 30, KZ - 8), (2, 2, KZ + 4))
        cv = shoot(cm, i, [him(KZ, p, 270, holder=holder)], poison=poison, glint=i >= 22)
        if i >= 12:
            sick(cv, holder, 'GY4' if i % 6 < 3 else 'GB4')
        c.add(cv)
    bed(c, 52, 'garden')
    c.at(2, lambda: sfx.water(.6) * 1.5)
    c.at(8, lambda: sfx.voice(200, 170, .4, 'o', 'u', .9), .9)
    c.at(12, lambda: sfx.voice(260, 180, .5, 'a', 'u', 1.0), .9)
    c.at(10, lambda: sfx.tremolo([56, 59, 62], 1.6), .5)
    c.at(22, lambda: sfx.chime([93, 98], .8) * .6)
    c.at(26, sfx.heart, .9)
    c.at(40, sfx.heart, .9)
    return c


def c_poison_r():
    c = Clip('POISON_R', miss='PRINCESS', flags=REFILL)
    for i in T(54):
        poison = seg(i, 8, 14) * (1 - seg(i, 22, 32))
        if i < 8:
            p = mix(KNEEL, DRINK, seg(i, 0, 4))
        elif i < 22:
            p = mix(DRINK, CHOKE, seg(i, 8, 12))
        elif i < 38:
            p = mix(CHOKE, KNEEL, seg(i, 26, 34))
        else:
            p = mix(KNEEL, HOLDUP, seg(i, 38, 44))
        holder = {}
        cm = cam((20, 8, KZ + 2), (0, 8, KZ + 2)) if i < 18 else cam((6, 4, KZ - 26), (0, 14, KZ))
        cv = shoot(cm, i, [him(KZ, p, 270 if i < 18 else 95, holder=holder, hold='ruby' if i >= 18 else None, t=i)], poison=poison)
        if 12 <= i < 30:
            sick(cv, holder, 'GB4')
        if 18 <= i < 40 and R.LAST.get('hand') is not None:
            hx, hy, hz = cm.proj(R.LAST['hand'])
            if hz > 1:
                cast.ruby_gem(cv, hx, hy, glow=min(1, seg(i, 18, 24)) * (1 - seg(i, 34, 40)), t=i)
        fadeout(cv, i, 48, 6)
        c.add(cv)
    bed(c, 54, 'garden')
    c.at(8, lambda: sfx.voice(200, 170, .4, 'o', 'u', .9), .9)
    c.at(18, lambda: sfx.shimmer(1.6, .9, 76))
    c.at(18, lambda: sfx.choir([61, 64, 69], 1.6) * .5)
    c.at(38, win_sting, .8)
    return c


def c_cured():
    c = Clip('CURED', miss='PRINCESS', flags=REFILL)
    for i in T(46):
        if i < 6:
            p = dict(DRINK, lean=70, sh_f=lerp(40, 70, i / 6.0), el_f=-20)
        elif i < 16:
            p = mix(dict(DRINK, lean=60), dict(KNEEL, sh_f=150, el_f=-150, head=-20), seg(i, 6, 12))
        else:
            p = mix(KNEEL, HOLDUP, seg(i, 20, 28))
        holder = {}
        cm = cam((14, 30, KZ - 8), (2, 2, KZ + 4)) if i < 6 else cam((5, 3, KZ - 24), (0, 14, KZ))
        cv = shoot(cm, i, [him(KZ, p, 270 if i < 6 else 95, holder=holder, hold='potion' if 4 <= i < 16 else None)],
                   poison=1.0 - seg(i, 14, 24), potion=i < 6)
        if i < 12:
            sick(cv, holder, 'GB4')
        if 14 <= i < 34:
            sx, sy, k, _, zz = S3.place(cm, (0, 14, KZ))
            for j in range(8):
                a = j * 0.8 + i * 0.4
                cv.plot(sx + math.cos(a) * (6 + (i - 14) * 0.3) * k * 0.5, sy + math.sin(a) * 6 * k * 0.5, 'Y')
        fadeout(cv, i, 40, 6)
        c.add(cv)
    bed(c, 46, 'garden')
    c.at(4, lambda: sfx.noise(.4, 600, 3000) * .3)
    c.at(14, lambda: sfx.shimmer(1.4, .9, 80))
    c.at(16, lambda: sfx.choir([62, 66, 69], 1.4) * .4)
    c.at(28, win_sting, .8)
    return c


def c_poisoned():
    c = Clip('POISONED')
    cm = cam((4, 44, KZ - 6), (0, 0, KZ + 2))
    for i in T(40):
        p = mix(dict(DRINK, lean=70, head=-10), LIE, seg(i, 0, 10))
        holder = {}
        y = None if i < 4 else lerp(R.ground_y(DRINK), 3, seg(i, 4, 10))
        cv = shoot(cm, i, [him(KZ, p, 270, holder=holder, y=y)], poison=1.0)
        sick(cv, holder, 'GB8')
        fadeout(cv, i, 14, 14)
        c.add(cv)
    c.at(0, sfx.heart, .8)
    c.at(10, sfx.heart, .5)
    c.at(4, lambda: sfx.voice(220, 140, 1.0, 'a', 'u', .6), .8)
    c.at(14, death_sting, .9)
    return c


def clips():
    return [c_fountain(), c_poison('POISON'), c_poison_r(), c_cured(), c_poisoned()]
