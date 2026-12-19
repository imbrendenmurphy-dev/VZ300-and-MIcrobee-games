"""14. The dawn: the Sunstone blazes, the wyrm recoils into the deep, and the sun rises over the castle.
The princess stands with the hero as the kingdom wakes."""
from stage import *

PK = 0.9
SUN = (0.0, 0.0, 1.0)


def blaze(i):
    """in the lair: he thrusts the stone up; the light bursts and the wyrm recoils into the dark"""
    import s12_wyrm as WY
    k = seg(i, 2, 22)
    p = mix(WY.STONE_POSE, dict(HOLDUP, mouth='yell'), seg(i, 0, 4))
    head = WY.head_at(rise=4 + 20 * ease(k), reach=lerp(0.72, 0.0, ease(k)), tz=30)
    if i < 12:                                    # low beside him, the jaws over him
        cm = cam((10, 3, 6), (20, 30, 66))
    else:                                         # high behind: the wyrm reels back from the light
        cm = cam((-20, 30, -20), (20, 20, 60))
    cv = WY.shoot(cm, i, head, [WY.him(30, p, 280, hold='stone', t=i)], eye='open' if i < 8 else 'shut',
                  jaw=lerp(1.0, 0.6, k), stone_on=False)
    hx, hy, hz = R.LAST.get('hand', (0, 20, 30))
    sx, sy, _, _, z = S3.place(cm, (hx, hy, hz))
    paint.light_burst(cv, sx, sy - 2, ease(seg(i, 2, 24)))
    return cv


def sunrise(c, i, sun_el, light):
    """the world outside at dawn: the sky warming from the horizon up, the sun climbing behind the castle"""
    cv = Canvas('B')
    hi = lerp(0.25, 0.6, light)
    S3.sky(cv, c, 'BRRYY' if light > 0.5 else 'BBRRY', lo=-0.02, hi=hi, stars=light < 0.45, t=i)
    S3.moon(cv, c, (0.08, sun_el, 1.0), r=0.12)
    S3.mountains(cv, c, 'BR4' if light < 0.6 else 'RB4')
    S3.far_castle(cv, c, (-0.12, 0.08, 1.0), 0.12, i)
    S3.ground(cv, c, stops='BBRRG' if light > 0.6 else 'BBRR', tex='grass', near=10, far=200, mist=True)
    return cv


def pair(cv, c, i, cape=0.0):
    """the two of them on the hill, looking out at the sunrise (+z)"""
    items = [((-4, 10, 0), lambda: hero3(cv, c, -4, 0, dict(STAND, head=-10, cape=40 + cape), 270, rim=('Y', 'tr'))),
             ((5, 10, 1), lambda: S3.billboard(cv, c, (5, 16.5 * PK, 1), cast.princess, PK, heading=(0.2, 1),
                                               pose=dict(STAND, sh_f=-30, el_f=40, sh_b=60, el_b=-40, head=-15, cape=40 + cape),
                                               rim=('Y', 'tr')))]
    draw_sorted(c, items)


def clips():
    c = Clip('DAWN', miss='TITLE')
    for i in T(236):
        if i < 26:
            cv = blaze(i)
        elif i < 40:
            cv = Canvas('Y')
            fade(cv, seg(i, 32, 40) * 0.5, 'R')
        else:
            j = i - 40
            light = lerp(0.3, 1.0, seg(j, 0, 150))
            sun = lerp(48, 24, ease(seg(j, 0, 160)))
            cape = 6 * math.sin(i * 0.3)
            if j < 60:                                      # the painted dawn: the wide view over the kingdom
                cv = paint.dawn(i, sun, hero=True, light=light)
                cast.princess(cv, 40, 47 - 16.5 * 1.1 * ASPECT - 1 - 2, dict(STAND, sh_f=-30, el_f=40, sh_b=60, el_b=-40, head=-15, cape=40 + cape),
                              1.1, -1, rim=('Y', 'tr'))
            elif j < 120:                                   # low behind them: the sun climbs behind the castle
                cm = cam((lerp(-16, -8, seg(j, 60, 120)), 6, -44), (0, 16, 60))
                cv = sunrise(cm, i, lerp(0.0, 0.14, seg(j, 0, 160)), light)
                pair(cv, cm, i, cape)
            else:                                           # in front of them, the light on their faces; then the end
                cm = cam((10, 9, 34), (0, 13, 0))
                cv = Canvas('B')
                S3.sky(cv, cm, 'RRYYY', lo=-0.02, hi=0.5, stars=False)
                S3.ground(cv, cm, stops='BRRY', tex='grass', near=10, far=200, mist=True)
                pair(cv, cm, i, cape)
                if j >= 150:
                    letters.display(cv, "THE END", y=3, sparkle=(j - 150) * 4 - 10)
            if j < 12:
                fade(cv, (1 - j / 12.0) * 0.75, 'Y')
            fadeout(cv, i, 228, 8)
        c.add(cv)
    c.at(0, lambda: sfx.shimmer(2.0, 1.0, 72))
    c.at(0, lambda: sfx.choir([62, 69, 74], 2.0), .8)
    c.at(4, lambda: sfx.roar(2.2) * .9)
    c.at(14, lambda: sfx.noise(1.2, 3000, 7000) * np.linspace(0, 1, int(1.2 * sfx.SR)) * .5)
    c.at(26, lambda: sfx.chime([86, 90, 93, 98], 2.4) * .6)
    c.at(40, lambda: sfx.melody(sfx.THEME, .36) * .7)
    c.at(40, lambda: sfx.choir([50, 57, 62], 5.0, 'a') * .35)
    c.at(50, lambda: sfx.say('The Sunstone blazed, and the wyrm fled into the deep. '
                             'Light returned to the kingdom.', 'David', 1, .9), 1.0)
    c.at(190, lambda: sfx.brass([50, 57, 62, 66], 2.4), .8)
    c.at(190, lambda: sfx.timp(38, 1.4))
    return [c]
