"""9. The princess, held behind an enchanted barrier.  She tells him why the wyrm took the Sunstone and
spends the last of her magic to make the barrier falter: step through (up) - or, with the golden key,
unlock it (fire).  Freed, she blesses him: his lives are restored."""
from common import *
import shots

S = 1.1
FL = sets.FLOOR
PS = 1.1
PY = FL - 16.5 * PS * ASPECT - 1
PX = 96
BX = (60, 80)


from stage import *

PK = 0.9                         # her size beside him
BZ = S3.BAR_Z
HZ, QZ = BZ - 12, BZ + 12        # where he stands, where she stands


def her(z, pose, heading=(0, -1), x=0.0, glow=0.0, sway=0.0):
    return ((x, 12, z), lambda cv, cm: S3.billboard(cv, cm, (x, 16.5 * PK, z), cast.princess, PK, heading=heading,
                                                     pose=pose, rim=('Y', 't'), glow=glow, sway=sway))


def him(z, pose, yaw, x=0.0, **kw):
    holder = kw.pop('holder', None)
    def f(cv, cm):
        sil = hero3(cv, cm, x, z, pose, yaw, **kw)
        if holder is not None: holder['sil'] = sil
    return ((x, 10, z), f)


def wide(cm, i, things, **kw):
    return S3.cell3(cm, i, items=[(pt, (lambda f=f: lambda cv: f(cv, cm))()) for pt, f in things], **kw)


HOLD_BARS = dict(STAND, sh_f=70, el_f=-90, sh_b=-30, el_b=-40)
ARMS_UP = dict(STAND, sh_f=150, el_f=-20, sh_b=-150, el_b=20, mouth='shut')


SPEAK = lambda i: dict(STAND, sh_f=60 + 20 * math.sin(i * 0.3), el_f=-50, sh_b=-20, el_b=-60, mouth='open' if (i // 3) % 2 else 'shut')

LINE1 = 'You came! The wyrm stole the Sunstone because its light is the one thing it fears.'
LINE2 = 'I have kept a spark of its magic. When the barrier falters, step through!'
PIC = 1 / 25.0


def lips(text):
    """the mouth for each picture of a spoken line: (openness 0..1, shape), from the voice itself"""
    y = sfx.say(text, 'Zira', -1, 1.0)
    n = int(len(y) / sfx.SR / PIC) + 1
    out = []
    step = int(sfx.SR * PIC)
    rms = np.array([np.sqrt(np.mean(y[k * step:(k + 1) * step] ** 2)) if k * step < len(y) else 0 for k in range(n)])
    rms = rms / (rms.max() + 1e-9)
    for k in range(n):
        seg_ = y[k * step:(k + 1) * step]
        zc = np.mean(np.abs(np.diff(np.sign(seg_)))) / 2 if len(seg_) > 1 else 0
        o = float(np.clip((rms[k] - 0.12) * 1.6, 0, 1))
        shape = 'e' if zc > 0.16 else ('o' if zc < 0.05 else 'a')
        out.append((o, shape))
    return out


def blink_at(i, every=43, ph=0):
    k = (i + ph) % every
    return 1.0 if k == 0 else (0.5 if k in (1, every - 1) else 0.0)


def say_cu(i, at, mo, **kw):
    """the close-up, lip-synced to the line that started at story time `at` (the voice runs in real pictures)"""
    k = P(i) - P(at)
    o, sh = mo[k] if 0 <= k < len(mo) else (0.0, 'm')
    return shots.princess_cu(i, mouth=o, shape=sh, blink=kw.pop('blink', blink_at(i)), **kw)


def say_ots(i, at, mo, **kw):
    k = P(i) - P(at)
    o, sh = mo[k] if 0 <= k < len(mo) else (0.0, 'm')
    return shots.princess_ots(i, mouth=o, shape=sh, **kw)


def c_princess():
    """he finds her; she tells him why the wyrm took the Sunstone"""
    c = Clip('PRINCESS', miss='PLEA')
    mo = lips(LINE1)
    AT = 26
    end = AT + len(mo) * STEP
    for i in T(end + 10):
        if i < 24:                              # over her shoulder, through the barrier: he comes in out of the dark
            pp = dict(STAND, head=10, sh_f=10, el_f=40, sh_b=-10, el_b=40) if i < 16 else SPEAK(i)
            p = walk_pose(i * math.pi / 5) if i < 20 else STAND
            hz = lerp(-14, HZ, seg(i, 0, 20))
            cm = cam((16, 22, QZ + 36), (-3, 10, HZ - 4))
            cv = wide(cm, i, [her(QZ, pp, (0.2, -1), x=9), him(hz, p, 90, x=-4)])
            fadein(cv, i, 8)
        elif i < AT + 30:                       # "You came!" - surprise, then she speaks to him
            sur = 1 - seg(i, AT + 14, AT + 24)
            cv = say_cu(i, AT, mo, brow=sur, look=lerp(-1.0, 0.6, seg(i, 24, 30)), dy=1 if i < 26 else 0)
        elif i < AT + 66:                       # over his shoulder
            cv = say_ots(i, AT, mo, nod=1.0 if AT + 56 <= i < AT + 62 else 0.0)
        elif i < AT + 104:                      # "...the one thing it fears": a downcast glance, then back up
            sad = seg(i, AT + 70, AT + 80) * (1 - seg(i, AT + 96, AT + 104))
            cv = say_cu(i, AT, mo, brow=-sad, down=sad, look=0.6 - 1.2 * sad, tear=(i - AT - 80) if AT + 82 <= i < AT + 100 else 0)
        else:                                   # high and wide across the barrier: she grips the bars of light
            cm = cam((30, 30, BZ - 10), (0, 8, BZ))
            cv = wide(cm, i, [her(QZ - 8, SPEAK(i) if i < end else HOLD_BARS, (0, -1)), him(HZ, dict(STAND, head=-4, brow='brave'), 270)])
        c.add(cv)
    bed(c, end + 10, 'dungeon')
    c.at(0, lambda: sfx.choir([57, 64], 3.0, 'o') * .2)
    c.at(AT, lambda: sfx.say(LINE1, 'Zira', -1, 1.0), 1.0)
    c.at(AT + 4, lambda: sfx.harp([62, 66, 69, 74, 69, 66], .3, 2.4) * .3)
    c.at(AT + 70, lambda: sfx.harp([57, 60, 64, 60], .4, 2.4) * .3)
    return c


def c_plea(name, share=None, key=False):
    """she spends her last spark of the Sunstone's magic; when the barrier falters, step through (or unlock it)"""
    moves = {UP: 'FREED'}
    if key:
        moves[FIRE] = 'FREED'
    mo = lips(LINE2)
    AT = 2
    GL = AT + len(mo) * STEP - 8                       # the barrier falters as she finishes
    c = Clip(name, win=GL + 14, moves=moves, wrong='ZAPPED', miss='ZAPPED', flags=CHECKPOINT,
             test=0 if key else KEY, alt=None if key else 'PLEA_K', share=share)
    if share:
        return c
    for i in T(GL + 50):
        if i < AT + 40:                         # close: the spark rises in her hand
            cv = say_cu(i, AT, mo, brow=0.3, hand=ease(seg(i, AT + 6, AT + 22)), look=0.4)
        elif i < AT + 64:                       # over his shoulder; he nods
            cv = say_ots(i, AT, mo, glow_=0.6, nod=1.0 if AT + 54 <= i < AT + 60 else 0.0)
        elif i < GL:
            cv = say_cu(i, AT, mo, brow=0.6, hand=1.0, look=0.8)
        else:
            g = seg(i, GL, GL + 14)                # low at his side: her arms go up, the barrier stutters
            cm = cam((-14, 4, HZ - 14), (2, 16, QZ))
            cv = wide(cm, i, [her(QZ - 6, ARMS_UP, (0, -1), glow=g), him(HZ, dict(STAND, head=-4, brow='brave'), 280)],
                      flicker=1.0 if i >= GL + 14 else 0.0, level=1.0 - 0.3 * g)
        c.add(cv)
    bed(c, GL + 50, 'dungeon')
    c.at(AT, lambda: sfx.say(LINE2, 'Zira', -1, 1.0), 1.0)
    c.at(AT + 8, lambda: sfx.shimmer(1.6, .6, 79))
    c.at(GL, lambda: sfx.shimmer(1.8, .9, 74))
    c.at(GL + 14, lambda: sfx.tremolo([62, 66, 69], 1.5), .5)
    for k in [GL + 14 + 5 * q for q in range(8)]:
        c.at(k, lambda: sfx.noise(.08, 2000, 6000) * .5)
    return c


def c_freed():
    c = Clip('FREED', miss='RUN', flags=REFILL, give=BLESS)
    for i in T(72):
        lvl = 1 - seg(i, 4, 12)
        if i < 12:                              # from her side: the barrier bursts into motes as he steps through
            cm = cam((12, 16, QZ + 36), (-2, 12, HZ))
            cv = wide(cm, i, [her(QZ, ARMS_UP, (0, -1), x=-10), him(lerp(HZ, BZ + 2, seg(i, 0, 12)), walk_pose(i * math.pi / 5), 90)],
                      level=lvl, burst=seg(i, 4, 12) * (1 - seg(i, 10, 12)) + 0.01)
        elif i < 46:                            # low three-quarter: he kneels, she lays her blessing on him
            bless = seg(i, 20, 30) * (1 - seg(i, 40, 46))
            pp = dict(STAND, sh_f=lerp(40, 160, seg(i, 14, 22)), el_f=-30, mouth='open' if 22 <= i < 34 else 'shut')
            cm = cam((28, 6, BZ - 14), (0, 13, BZ + 6))
            cv = wide(cm, i, [her(BZ + 10, pp, (0, -1), glow=bless), him(BZ + 2, dict(KNEEL, head=-10) if 18 <= i < 42 else STAND, 270)], level=0)
            sx, sy, k, _, zz = S3.place(cm, (0, 14, BZ + 2))
            for j in range(int(10 * bless)):
                a = j * 0.63 + i * 0.3
                cv.plot(sx + math.cos(a) * 8 * k * 0.6, sy + math.sin(a) * 7 * k * 0.6, 'Y')
        else:                                   # they run at us and out
            ph = i * math.pi / 4
            q = seg(i, 46, 70)
            cm = cam((6, 9, -22), (0, 12, BZ))
            cv = wide(cm, i, [him(lerp(BZ + 2, -18, q), run_pose(ph), 92, x=-3),
                              her(lerp(BZ + 8, -10, seg(i, 48, 72)), dict(run_pose(ph + 1), lean=10, cape=50), (0.1, -1), x=5, sway=math.sin(ph))], level=0)
        fadeout(cv, i, 64, 8)
        c.add(cv)
    bed(c, 72, 'dungeon')
    c.at(4, lambda: sfx.crash(.8) * .4)
    c.at(4, lambda: sfx.shimmer(1.6, 1.0, 80))
    c.at(20, lambda: sfx.choir([62, 66, 69, 74], 2.2), .6)
    c.at(22, lambda: sfx.say('Take my blessing.', 'Zira', -2, 1.0), 1.0)
    c.at(46, lambda: sfx.melody(sfx.THEME_SHORT, .3) * .8)
    return c


def c_zapped():
    """side on: he walks into the barrier and it throws him back"""
    c = Clip('ZAPPED')
    cm = cam((34, 12, BZ - 4), (0, 12, BZ - 4))
    for i in T(44):
        flare = 1 if 6 <= i < 14 else 0
        pp = dict(STAND, sh_f=170, el_f=-160, sh_b=170, el_b=-160, mouth='open') if i > 8 else HOLD_BARS
        holder = {}
        if i < 6:
            h = him(lerp(HZ, BZ - 2, i / 6.0), walk_pose(i * math.pi / 5), 270, holder=holder)
        else:
            k = seg(i, 6, 16)
            p = mix(FLAIL, LIE, seg(i, 12, 18))
            h = him(lerp(BZ - 2, HZ - 14, k), p, 270, holder=holder, y=lerp(R.ground_y(FLAIL), 3, seg(i, 12, 18)) + 8 * math.sin(k * math.pi))
        cv = wide(cm, i, [her(QZ, pp, (0, -1)), h])
        if flare:
            reg = cm.poly([(-24, 0, BZ), (24, 0, BZ), (24, 40, BZ), (-24, 40, BZ)])
            cv.px[reg & (((XX + YY + i) % 3) == 0)] = NAMES['Y']
        if i < 14 and holder.get('sil') is not None and i >= 6:
            cv.apply(holder['sil'], 'YG8')
        shake(cv, jolt(i) if 6 <= i < 12 else 0)
        fadeout(cv, i, 22, 14)
        c.add(cv)
    c.at(6, lambda: sfx.crash(.6), 1.0)
    c.at(6, lambda: sfx.noise(.6, 1500, 7000) * 1.2)
    c.at(7, lambda: sfx.voice(560, 260, .8, 'a', 'o', .4), .9)
    c.at(12, lambda: sfx.say('No!', 'Zira', 0, 1.0), 1.0)
    c.at(22, death_sting, .9)
    return c


def clips():
    return [c_princess(), c_plea('PLEA'), c_plea('PLEA_K', key=True), c_freed(), c_zapped()]
