"""The attract sequence: after the title, left alone, the game shows itself off.

  A_TALE     the story so far (a storybook page)
  A_DEMO1    extracts: the portcullis, the crushing hall (their move signs as in the game)
  A_HOWTO    how to play: the signs, then the controls
  A_DEMO2    extracts: the chasm, the gargoyles
  A_ITEMS    the treasures and what they are for; lives
  A_DEMO3    extracts: the wolf on the road, the wyrm's fire
  A_CREDITS  what it is and what it runs on; then the title again

Fire starts a game at any point.  The extracts borrow the game's own pictures and sound.
"""
from common import *

NEEDS_FILM = True
L = letters
FOOT_Y = 55


def page(t, title=None):
    """a storybook page: deep blue, a gilt rule with Sunstone corner studs, the heading in display capitals"""
    cv = Canvas('B')
    cv.px[0, :] = cv.px[63, :] = NAMES['R']
    cv.px[:, 0] = cv.px[:, 127] = NAMES['R']
    cv.px[1, 1:127] = cv.px[62, 1:127] = NAMES['Y']
    cv.px[1:63, 1] = cv.px[1:63, 126] = NAMES['Y']
    for cx, cy in ((3, 2), (124, 2), (3, 61), (124, 61)):
        d = np.hypot(XX - cx, (YY - cy) * 1.5)
        cv.px[d < 3.2] = NAMES['B']
        cv.px[d < 2.4] = NAMES['R']
        cv.px[d < 1.2 + 0.4 * ((t // 6) % 2)] = NAMES['Y']
    if title:
        L.display(cv, title, y=3, sparkle=(t * 4) % 200 - 30)
    return cv


def footer(cv, t, y=FOOT_Y, on=None):
    if on is None:
        on = (t // 16) % 2 == 0
    if on:
        L.book(cv, 'press FIRE to play', None, y, 'Y', shadow=None, outline='B')
    return cv


def reveal(cv, lines, y0, t, t0, per=10, pitch=9, colour='Y'):
    """book lines written in one after another from picture t0, each wiping in left to right"""
    tmp = Canvas('B'); tmp.px[:] = cv.px
    L.book_lines(tmp, lines, y0, pitch, colour=colour, shadow='R')
    for k, ln in enumerate(lines):
        w = L.book_width(ln); x0 = (W - w) // 2
        rx = x0 + int((w + 2) * clamp01((t - t0 - k * per) / float(per)))
        y = y0 + k * pitch
        cv.px[y:y + 10, :rx] = tmp.px[y:y + 10, :rx]
    return cv


PAGE = 1.5          # the info pages are held this much longer again than the story's own stretch


def TP(n):
    """page time 0..n, slowed by PAGE"""
    return [q / PAGE for q in T(n * PAGE)]


def attract(name, nxt):
    return Clip(name, win=0, moves={FIRE: 'PROLOGUE'}, miss=nxt, signs=False)


def music_bed(c, n, kind):
    at = c.at
    c = type('PageCues', (), {'at': staticmethod(lambda t, fn, g=1.0: at(t * PAGE, fn, g))})()
    d = n * PAGE * S / FPS
    if kind == 'tale':
        c.at(0, lambda: sfx.choir([50, 57, 62], min(d, 8.0)) * .35)
        c.at(6, lambda: sfx.melody(sfx.THEME, .42, 'harp'), .6)
        c.at(120, lambda: sfx.choir([48, 55, 60], min(d - 4.8, 4.5)) * .3)
        c.at(130, lambda: sfx.harp([62, 66, 69, 74], .14, 2.0), .5)
    elif kind == 'howto':
        for k in range(0, n, 25):
            c.at(k, lambda: sfx.timp(45, .4) * .25)
        c.at(0, lambda: sfx.harp([57, 62, 66, 69], .1, 1.6), .4)
        c.at(120, lambda: sfx.harp([55, 59, 62, 67], .1, 1.6), .4)
    elif kind == 'items':
        c.at(0, lambda: sfx.shimmer(1.5, .6, 84), .5)
        c.at(0, lambda: sfx.choir([57, 64], min(d, 8.0)) * .25)
    elif kind == 'credits':
        c.at(0, lambda: sfx.melody(sfx.THEME, .3), .8)
        c.at(0, lambda: sfx.timp(38))


# ---------------------------------------------------------------- the pages
TALE = (("Darkness lies on the land.", "The great wyrm has stolen", "the Sunstone, the light", "of the kingdom."),
        ("Into its castle, Wyrmhold,", "goes one young hero", "with a red cape and", "a brave heart."))


def c_tale():
    c = attract('A_TALE', 'A_DEMO1')
    n = 230
    for i in TP(n):
        pg, t0 = (0, 4) if i < 115 else (1, 119)
        cv = page(i, 'THE TALE')
        reveal(cv, TALE[pg], 17, i, t0, per=12)
        footer(cv, i, on=i >= 60 and (i // 16) % 2 == 0)
        fadein(cv, i, 6)
        if 108 <= i < 115:
            fade(cv, (i - 108) / 7.0)
        elif 115 <= i < 119:
            fade(cv, 1 - (i - 115) / 4.0)
        fadeout(cv, i, n - 6, 6)
        c.add(cv)
    music_bed(c, n, 'tale')
    return c


def c_howto():
    """the signs, one at a time at their places; then the controls"""
    c = attract('A_HOWTO', 'A_DEMO2')
    n = 240
    show = [('L', 4), ('U', 34), ('R', 64), ('F', 94)]
    for i in TP(n):
        if i < 124:
            cv = page(i, 'HOW TO PLAY')
            for mv, t0 in show:
                j = i - t0
                if 0 <= j < 30:
                    lead = 12
                    L.cue(cv, mv, min(1.0, (j + STEP) / 4.0), i, j >= lead, 1 - (j - lead) / 18.0,
                          pos=(64, 50) if mv in 'FU' else None)
                    if j == lead:
                        pass
            ph = (i - 4) % 30
            if ph < 12:
                L.book_lines(cv, ("A sign shows", "the move to make."), 19, 9, colour='Y', shadow='R')
            else:
                L.book_lines(cv, ("When it throbs,", "make it - before", "its bar runs out!"), 19, 9, colour='Y', shadow='R')
            if 110 <= i:
                fade(cv, (i - 110) / 14.0)
        else:
            j = i - 124
            cv = page(i, 'CONTROLS')
            rows = (('U', 'Q', 'up'), ('D', 'A', 'down'), ('L', 'M', 'left'), ('R', ',', 'right'))
            for k, (mv, key, word) in enumerate(rows):
                col, row = k % 2, k // 2
                bx, by = 14 + col * 60, 22 + row * 13
                if j >= 4 + k * 6:
                    L.cue(cv, mv, min(1.0, (j - 3 - k * 6) / 4.0), i, (j // 12) % 4 == k, None, pos=(bx, by))
                    L.book(cv, key, bx + 11, by - 3, 'Y', shadow='R')
                    L.book(cv, word, bx + 19, by - 3, 'G', shadow='B')
            if j >= 30:
                L.cue(cv, 'F', min(1.0, (j - 29) / 4.0), i, (j // 12) % 2 == 0, None, pos=(14, 48))
                L.book(cv, 'SPACE', 25, 45, 'Y', shadow='R')
                L.book(cv, 'or joystick', 56, 45, 'G', shadow='B')
            fadein(cv, j, 5)
            footer(cv, i, y=FOOT_Y + 1, on=False)
            fadeout(cv, i, n - 6, 6)
        c.add(cv)
    music_bed(c, n, 'howto')
    return c


def _sword(cv, x, y, t):
    blade = Canvas.capsule(x, y + 7, x, y - 7, 1.1, 0.5)
    guard = Canvas.capsule(x - 4, y + 4, x + 4, y + 4, 0.8)
    grip = Canvas.capsule(x, y + 5, x, y + 9, 0.8)
    pommel = Canvas.ellipse(x, y + 9.5, 1.3)
    cv.outline(blade | guard | grip | pommel, 'B')
    cv.px[blade] = NAMES['Y']
    cv.px[guard | pommel] = NAMES['R']
    cv.px[grip] = NAMES['B']
    cast.enchant(cv, blade, t)


def _blessing(cv, x, y, t):
    d = np.hypot(XX - x, (YY - y) * 1.5)
    ang = np.arctan2((YY - y) * 1.5, XX - x)
    rays = d < 4 + 3 * (0.5 + 0.5 * np.cos(6 * ang + t * 0.3))
    cv.px[rays] = NAMES['R']
    cv.px[d < 4] = NAMES['Y']
    cv.px[d < 1.6] = NAMES['G']


ITEMS = (('sword', ("The magic sword", "strikes what a", "plain blade cannot.")),
         ('shield', ("The knight's", "shield turns a", "gargoyle's claws.")),
         ('ruby', ("The goblin's ruby", "draws out poison.")),
         ('key', ("The golden key", "opens the cell", "of the princess.")),
         ('bless', ("Her blessing gives", "back every life", "you have lost.")))
TX = 34
for _w, _ls in ITEMS:
    for _l in _ls:
        assert TX + letters.book_width(_l) <= 123, _l


def c_items():
    c = attract('A_ITEMS', 'A_DEMO3')
    n = 240
    per = 40
    for i in TP(n):
        k = int(i // per)
        j = i % per
        if k < len(ITEMS):
            cv = page(i, 'TREASURES')
            what, lines = ITEMS[k]
            ix, iy = 18, 34
            pop = ease(clamp01((j + STEP) / 6.0))
            halo = np.hypot(XX - ix, (YY - iy) * 1.5) < 11 * pop
            cv.apply(halo, 'BR6')
            if pop > 0.5:
                if what == 'sword':
                    _sword(cv, ix, iy - 1, i)
                elif what == 'shield':
                    cast.shield(cv, ix, iy, 1.5, glow=0.5 + 0.5 * math.sin(i * 0.4))
                elif what == 'ruby':
                    cast.ruby_gem(cv, ix, iy, glow=0.6 + 0.4 * math.sin(i * 0.5), t=i)
                elif what == 'key':
                    cast.key(cv, ix - 3, iy, 1.4, glint=(i // 3) % 2)
                else:
                    _blessing(cv, ix, iy, i)
            for m, ln in enumerate(lines):
                tmp = Canvas('B'); tmp.px[:] = cv.px
                L.book(tmp, ln, 34, 20 + m * 9, 'Y', shadow='R')
                rx = 34 + int((L.book_width(ln) + 2) * clamp01((j - 4 - m * 6) / 8.0))
                cv.px[20 + m * 9:30 + m * 9, :rx] = tmp.px[20 + m * 9:30 + m * 9, :rx]
            if k == 0:
                fadein(cv, j, 5)
            if j >= per - 4:
                fade(cv, (j - per + 4) / 4.0)
            elif j < 3 and k:
                fade(cv, 1 - j / 3.0)
        else:
            cv = page(i, 'THREE LIVES')
            reveal(cv, ("A wrong move costs", "a life, and the scene", "plays again."), 19, j, 3, per=8)
            for h in range(3):                       # three Sunstone lives
                hx = 52 + h * 12
                _blessing(cv, hx, 52, i + h * 7) if j > 30 + h * 3 else None
            if j < 3:
                fade(cv, 1 - j / 3.0)
            fadeout(cv, i, n - 6, 6)
        c.add(cv)
        if beat(i * PAGE, per * PAGE):
            c.at(i * PAGE, lambda: sfx.harp([69, 74, 78, 81], .07, 1.2), .45)
    music_bed(c, n, 'items')
    return c


def c_credits():
    c = attract('A_CREDITS', 'TITLE')
    n = 200
    for i in TP(n):
        cv = page(i)
        L.logo(cv, y=4, t=i)
        if i < 100:
            reveal(cv, ("An animated adventure", "for the VZ200 and VZ300", "with a BennVenn SD card"), 24, i, 8, per=10)
        else:
            reveal(cv, ("Pictures and sound", "streamed from the card", "25 times a second"), 24, i, 104, per=10)
            if i < 104:
                fade(cv, 1 - (i - 100) / 4.0)
        if 94 <= i < 100:
            fade(cv, (i - 94) / 6.0)
        footer(cv, i, y=FOOT_Y + 1, on=False)
        fadein(cv, i, 6)
        fadeout(cv, i, n - 8, 8)
        c.add(cv)
    music_bed(c, n, 'credits')
    return c


# ---------------------------------------------------------------- extracts from the story
def c_demo(name, nxt, parts, film):
    """parts: (clip name, first picture, last picture or None), cut together; 'press FIRE to play' flashes"""
    lib = {c.name: c for c in film}
    c = attract(name, nxt)
    for src, p0, p1 in parts:
        s = lib[src]
        c.borrow(s, p0, len(s.frames) if p1 is None else p1, .9)
    for p in range(len(c.frames)):
        cv = unbytes(c.frames[p])
        if p < 6:
            fade(cv, 1 - p / 6.0)
        fadeout(cv, p, len(c.frames) - 6, 6)
        footer(cv, p, y=FOOT_Y + 1, on=(p // 20) % 2 == 0 and 6 <= p < len(c.frames) - 6)
        c.frames[p] = cv.vzbytes()
    return c


def clips(film):
    """after the rest of the film (the extracts borrow its pictures)"""
    lib = {c.name: c for c in film}
    win = lambda nm, extra=4: lib[nm].win + extra
    d1 = c_demo('A_DEMO1', 'A_HOWTO', [('PORTC', 0, win('PORTC')), ('DASH', 0, None), ('HALL', 0, win('HALL')),
                                       ('THROUGH', 0, None)], film)
    d2 = c_demo('A_DEMO2', 'A_ITEMS', [('RUN', 0, win('RUN')), ('LEAP', 0, win('LEAP')), ('SAFE', 0, P(20)),
                                       ('GARG', P(8), win('GARG')), ('G_DODGE', 0, P(40))], film)
    d3 = c_demo('A_DEMO3', 'A_CREDITS', [('JOURNEY', P(136), win('JOURNEY')), ('EVADE', 0, P(30)),
                                         ('STEAL', P(30), win('STEAL')), ('DODGE', 0, P(46))], film)
    return [c_tale(), d1, c_howto(), d2, c_items(), d3, c_credits()]
