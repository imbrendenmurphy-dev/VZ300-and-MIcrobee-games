"""10. The bridge: the princess runs ahead and is across before the span crumbles.  The hero must leap
(right), and leap again from the crumbling landing (right)."""
from common import *

from stage import *

G0, G1 = S3.GAP
EDGE = G0 - 2.0                 # where he skids to a stop
PZ = G1 + 26.0                  # where she waits on the far side
PK = 0.9
PFN = None


def her_at(cm, cv, a):
    """a: (z, pose, heading, sway)"""
    z, pose, hd = a[0], a[1], a[2]
    sway = a[3] if len(a) > 3 else 0.0
    S3.billboard(cv, cm, (0.5, 16.5 * PK, z), cast.princess, PK, heading=hd, pose=pose, rim=('R', 'lrb'), sway=sway)


def frame(cm, i, hz, pose, yaw=270, y=None, lip=0.0, lip2=0.0, deb=(), hero_on=True, hs=1.0, hx=0.0):
    cv = S3.abyss(cm, i)
    items = [((0, -2, 0), lambda: S3.span(cv, cm, S3.SPAN[0], S3.SPAN[1], i, lip, lip2))]
    if PFN is not None:
        a = PFN(i)
        if a:
            items.append(((0, 10, a[0]), lambda: her_at(cm, cv, a)))
    if hero_on:
        items.append(((hx, 10, hz), lambda: hero3(cv, cm, hx, hz, pose, yaw, y=y, s=hs)))
    draw_sorted(cm, items)
    S3.debris(cv, cm, deb)
    return cv


def bed_abyss(c, n):
    bed(c, n, 'abyss')


def p_run(i):
    """she is ahead of him and over the span before it goes; then she turns and calls"""
    if i < 22:
        ph = i * math.pi / 3.5
        return (lerp(10, PZ, i / 22.0), dict(run_pose(ph), lean=10, cape=50), (0, 1), math.sin(ph))
    wave = math.sin(i * 0.9) * 20
    return (PZ, dict(STAND, sh_f=150 + wave, el_f=-20, sh_b=-140, el_b=20, mouth='open'), (0, -1))


def p_leap(i):
    if i < 16:
        return (PZ, dict(STAND, sh_f=120, el_f=-10, sh_b=-120, el_b=10, mouth='open'), (0, -1))
    return (PZ, dict(STAND, sh_f=80, el_f=-40, sh_b=60, el_b=-50, mouth='open'), (0, -1))


def p_fall(i):
    return (PZ, dict(STAND, sh_f=175, el_f=-150, sh_b=170, el_b=-150, head=15, mouth='open'), (0, -1))


def p_safe(i):
    if i < 8:
        return (PZ, dict(STAND, sh_f=60, el_f=-40), (0, -1))
    ph = i * math.pi / 3.5
    return (PZ + (i - 8) * 2.0, dict(run_pose(ph), lean=10, cape=50), (0, 1), math.sin(ph))


def c_run():
    global PFN
    PFN = p_run
    c = Clip('RUN', win=26, moves={RIGHT | UP: 'LEAP'}, wrong='FALL1', miss='FALL1', flags=CHECKPOINT)
    n = 42
    z = -20.0
    steps = []
    for i in T(n):
        lip = 0.0 if i < 18 else min(2.0, (i - 18) * 0.3)
        deb = []
        if i >= 18:
            k = i - 18
            deb = [(1, -2 - k * 1.4 - 0.1 * k * k, G0 + 1, 1.5), (-2, -4 - k * 1.8, G0 - 1, 1.2), (2, -6 - k * 2.2, G1 + 1, 1.0)]
        if i < 26:
            pose = run_pose(i * math.pi / 4)
            if beat(i, 4): steps.append(i)
            if i >= 22:
                pose = mix(pose, TEETER, (i - 21) / 5)
            z = min(EDGE, z + (2.6 if i < 22 else 1.2))
        else:
            wob = math.sin((i - 26) * 0.9) * 25
            pose = dict(TEETER)
            pose['sh_f'] += wob; pose['sh_b'] -= wob; pose['lean'] = 28 + math.sin((i - 26) * 0.9) * 6
        if i < 14:                                  # high and wide over the abyss: the two of them on the long span
            cm = cam((46, 36, z - 10), (0, -6, z + 18))
        elif i < 22:                                # from beneath the span: stones break away and fall past us
            cm = cam((10, -26, G0 - 18), (0, 0, G0))
        else:                                       # behind him at the brink: the gap, her on the far side
            cm = cam((-4, 12, EDGE - 22), (0, 4, PZ))
        cv = frame(cm, i, z, pose, lip=lip, deb=deb)
        shake(cv, jolt(i) if 18 <= i < 24 else 0)
        c.add(cv)
    bed_abyss(c, n)
    footsteps(c, steps)
    c.at(18, sfx.crack, 1.2)
    c.at(18, lambda: sfx.rumble(1.2) * 1.2)
    c.at(22, lambda: sfx.noise(.25, 300, 3000) * np.linspace(1, 0, int(.25 * sfx.SR)) * .6)   # the skid
    c.at(26, lambda: sfx.tremolo([62, 65, 68], 0.7), .7)
    c.at(26, lambda: sfx.voice(380, 300, .5, 'o', 'a', .2), 1.0)
    c.at(33, sfx.crack, .8)
    return c


def c_leap():
    global PFN
    PFN = p_leap
    c = Clip('LEAP', win=24, moves={RIGHT | UP: 'SAFE'}, wrong='FALL2', miss='FALL2')
    fr = []
    z = EDGE
    for i in T(3):                              # crouch
        k = (i + STEP) / 3
        fr.append((z, None, mix(TEETER, CROUCH, ease(k)), 0.0))
    z0, z1, n = EDGE, G1 + 4, 13
    for i in T(n):
        k = (i + STEP) / n
        if k < 0.2: p = mix(CROUCH, TAKEOFF, k / 0.2)
        elif k < 0.6: p = mix(TAKEOFF, AIR, (k - 0.2) / 0.4)
        else: p = mix(AIR, REACH, (k - 0.6) / 0.4)
        y = lerp(R.ground_y(CROUCH), R.ground_y(LAND), k) + 12 * 4 * k * (1 - k)
        fr.append((lerp(z0, z1, k), y, p, 0.0))
    for i in T(4):
        k = (i + STEP) / 4
        fr.append((z1 + k * 2, None, mix(REACH, LAND, ease(k)), k * 1.5))
    for i in T(16):                             # staggering, the edge crumbling at his heels
        k = (i + STEP) / 16
        wob = math.sin(k * math.pi * 4) * 14
        p = mix(LAND, STAGGER, min(1, k * 3))
        p['sh_f'] += wob; p['sh_b'] -= wob
        fr.append((z1 + 2 - 2 * math.sin(min(1, k * 2) * math.pi / 2), None, p, 1.5 + k * 1.5))
    for q, (hz, y, p, l2) in enumerate(fr):
        i = q * STEP
        if i < 3:
            cm = cam((-4, 12, EDGE - 22), (0, 4, PZ))
        elif i < 16:                                # from below, beside the gap: he sails over us against the glow
            cm = cam((16, -12, (G0 + G1) / 2 - 4), (0, 10, (G0 + G1) / 2))
        else:                                       # low and close on his heels as the edge goes
            cm = cam((11, 3, G1 - 8), (0, 4, G1 + 4))
        deb = [(0, -2 - (i - 16) * 1.5, G1 + 1, 1.4)] if i >= 20 else []
        cv = frame(cm, i, hz, p, y=y, lip=2, lip2=l2, deb=deb, yaw=270 if i < 20 else 265)
        fr[q] = cv
    for cv in fr:
        c.add(cv)
    bed_abyss(c, len(fr) * STEP)
    c.at(0, lambda: sfx.thud(.6))
    c.at(3, lambda: sfx.voice(300, 420, .22, 'h', 'u', 0), 1.0)
    c.at(3, lambda: sfx.whoosh(.55), 1.0)
    c.at(16, lambda: sfx.thud(1.4))
    c.at(16, sfx.crack, 1.0)
    c.at(18, lambda: sfx.crash(1.0) * .7)
    c.at(20, lambda: sfx.voice(330, 260, .9, 'o', 'a', .4), .9)
    c.at(20, lambda: sfx.tremolo([63, 66, 69], 0.7), .7)
    return c


def fall_frames(c, z0, pose0, n_break=6, lip0=2.0, lip2=0.0, side='near'):
    """the edge gives way and he drops away into the glow, seen from straight above"""
    i = 0
    y0 = R.ground_y(pose0)
    cm = cam((3, 24, z0 - 16), (0, 0, z0 + 2))
    for j in T(n_break):
        k = (j + STEP) / n_break
        p = mix(pose0, FLAIL, k)
        lip = lip0 + (k * 10 if side == 'near' else 0)
        l2 = lip2 + (k * 10 if side == 'far' else 0)
        deb = [(2, -j * 2, z0 + 1, 2), (-3, -2 - j * 3, z0 - 2, 1.6)]
        c.add(shake(frame(cm, i, z0, p, y=y0 - k * 2, lip=lip, lip2=l2, deb=deb), jolt(j))); i += STEP
    lip_n = lip0 + (10 if side == 'near' else 0)
    lip_f = lip2 + (10 if side == 'far' else 0)
    down = cam((0.5, 40, z0 - 0.5), (0, -100, z0))
    v, y = 0.0, y0 - 2
    for j in T(24):
        v += 0.9 * STEP
        y -= v * STEP
        spin = math.sin(j * 0.6) * 20
        p = dict(FLAIL); p['sh_f'] += spin; p['sh_b'] -= spin; p['lean'] = -30 - j * 6
        c.add(frame(down, i, z0, p, y=y, lip=lip_n, lip2=lip_f, yaw=j * 25)); i += STEP
    for j in T(16):                                 # the abyss flares, then the dark
        cv = frame(down, i, z0, None, lip=lip_n, lip2=lip_f, hero_on=False)
        if j < 3:
            cv.px[cv.px == NAMES['R']] = NAMES['Y']
        fade(cv, j / 10.0)
        c.add(cv); i += STEP


def c_fall1():
    global PFN
    PFN = p_fall
    c = Clip('FALL1')
    p = dict(TEETER)
    fall_frames(c, EDGE, p, side='near', lip0=2)
    n = c.n
    bed_abyss(c, n)
    c.at(0, sfx.crack, 1.2)
    c.at(1, lambda: sfx.crash(1.4))
    c.at(5, lambda: sfx.voice(700, 220, 1.3, 'a', 'o', .3), 1.0)
    c.at(30, death_sting, .9)
    return c


def c_fall2():
    global PFN
    PFN = p_fall
    c = Clip('FALL2')
    fall_frames(c, G1 + 4, STAGGER, side='far', lip0=2, lip2=3)
    n = c.n
    bed_abyss(c, n)
    c.at(0, sfx.crack, 1.2)
    c.at(1, lambda: sfx.crash(1.4))
    c.at(4, lambda: sfx.voice(620, 200, 1.3, 'a', 'o', .3), 1.0)
    c.at(30, death_sting, .9)
    return c


def c_safe():
    """in front of them on the far span: he finds his feet; they run at us and past"""
    global PFN
    PFN = p_safe
    c = Clip('SAFE', miss='GARG')
    fr = []
    steps = []
    z = G1 + 4
    for i in T(25):
        if i < 7:
            p, yaw = mix(STAGGER, STAND, ease((i + STEP) / 7)), 270
        else:
            p, yaw = run_pose(i * math.pi / 4), 270
            z += 2.6
            if beat(i, 4, 3): steps.append(i)
        cm = cam((6, 9, PZ + 40), (0, 10, G1 + 8))
        fr.append(frame(cm, i, z, p, yaw=yaw, lip=2, lip2=3))
    for cv in fr:
        c.add(cv)
    bed_abyss(c, len(fr) * STEP)
    c.at(0, lambda: sfx.brass([62, 66, 69], .5), .7)
    c.at(10, lambda: sfx.brass([64, 67, 71], .9), .7)
    footsteps(c, steps)
    return c




def clips():
    run = c_run()
    run.at(26, lambda: sfx.say('Jump!', 'Zira', 0, 1.0), 1.0)
    leap = c_leap()
    f1 = c_fall1(); f1.at(8, lambda: sfx.say('No!', 'Zira', 0, 1.0), .9)
    f2 = c_fall2(); f2.at(8, lambda: sfx.say('No!', 'Zira', 0, 1.0), .9)
    safe = c_safe()
    return [run, leap, f1, f2, safe]
