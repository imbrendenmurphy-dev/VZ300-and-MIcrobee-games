"""The title: the wyrm crosses the moon over the castle; the name is drawn in as the narrator speaks it.
Fire starts a new game; left alone, the attract sequence follows (s15_attract)."""
from common import *


def clips():
    c = Clip('TITLE', win=0, moves={FIRE: 'PROLOGUE'}, miss='A_TALE', signs=False)
    n = 200
    for i in T(n):
        cv = scenes.title(i, dragon_x=-30 + i * 0.85, word=False)
        if i >= 60:
            lg = Canvas('G'); lg.px[:] = cv.px
            letters.logo(lg, y=40, t=i)
            rx = int(lerp(-4, 132, ease(seg(i, 60, 84))))
            cv.px[:, :max(0, rx)] = lg.px[:, :max(0, rx)]
            if i < 86 and 0 <= rx < W:                  # the glint at the pen's edge
                cv.px[40:55, max(0, rx - 1):rx + 1][cv.px[40:55, max(0, rx - 1):rx + 1] == NAMES['Y']] = NAMES['G']
        if i >= 100 and (i // 16) % 2 == 0:
            cv.px[56:] = NAMES['B']
            letters.book(cv, 'press FIRE to play', None, 56, 'Y', shadow='R')
        c.add(cv)
    c.at(0, lambda: sfx.wind(n * S / FPS) * .4)
    c.at(0, lambda: sfx.roll(1.3, 38) * .9)
    c.at(30, lambda: sfx.melody(sfx.THEME, .3), .9)
    c.at(30, lambda: sfx.timp(38))
    c.at(60, lambda: sfx.shimmer(1.0, .5, 88), .5)
    c.at(66, lambda: sfx.timp(33, 1.2))
    c.at(86, lambda: sfx.say('Wyrmhold.', 'David', -4, .78), 1.0)
    c.at(150, lambda: sfx.roar(1.6) * .5)
    return c,
