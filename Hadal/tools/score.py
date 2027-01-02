"""What is heard in the game: the sea and what is in it, no tune.  Whales, sonar and its echo, hulls that creak, chains, bubbles, vents, ice, engines, a heart.  It is written here and
goes on to the card with the film: every picture carries what is to be heard in its first 20 ms and in its second (a pitch and one of eight waves each), so every scene has the
sounds of what is seen in it, and they take no memory.  One thing sounds at a time; what makes it rich is that they weave: an echo is heard between two drips, a bubble goes up while
the hull settles.  Nothing is held but the call of a whale, and there is never more than half a second of nothing.
The effects of the game (guns, hits, wrecks) are at the end: FX, steps of 20 ms too, and every one is played a little higher or lower at random (src/main.asm, snd).
py tools/score.py [film or mile+film, as 1t] -> how full each scene is; and a recording, build/scape_*.wav"""
import numpy as np
RATE = 3546900 / 512; FIELD2 = 2 * 70680 / 3546900                                         # steps of the wave a second; a picture lasts so long
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
SCALE = [50, 53, 55, 57, 60, 62, 65, 67, 69, 72, 74, 77, 79, 81, 84, 86, 89, 91]            # D minor, five notes: whatever meets, agrees
# ---------------------------------------------------------------- what is in the sea.  Each gives steps of 20 ms: None, (note, loudness 1 to 4, 1 the loudest) or ('n' loud, 'h' thin, 'w' faint noise, steps a second)
def glide(a, b, n, env, vib=0., rate=.55): t = np.linspace(0, 1, n); return [(a + (b - a) * (3 * u * u - 2 * u ** 3) + vib * np.sin(k * rate), int(round(np.interp(u, (0, .25, .7, 1), env)))) for k, u in enumerate(t)]
def echo(v, gap, times, less=1):
    out = list(v)
    for k in range(times): out += [None] * gap + [None if e is None else (e[0], min(4, e[1] + less * (k + 1))) if not isinstance(e[0], str) else ('w', e[1]) for e in v[:max(2, len(v) - 2 * k - 1)]]
    return out
def ping(r, hi=0): n = float(r.choice([74, 77, 81])) + hi; return echo([(n, 1), (n, 1), (n, 2), (n, 2), (n, 3)], 9, 3)
def drip(r): n = float(r.choice(SCALE[7:15])); return echo([(n - 5, 2), (n, 1), (n, 2)], 5, 2)
def drops(r): a = int(r.integers(8, 14)); v = [[(SCALE[a + q] - 4., 3), (float(SCALE[a + q]), 2)] for q in r.permutation([0, 2, -2, 3])[:int(r.integers(2, 5))]]; return sum((q + [None] * int(r.integers(1, 5)) for q in v), [])
def bubbles(r):
    out = []; n = r.uniform(58, 68); k = int(r.integers(4, 9))
    for q in range(k): out += [(n - 3, 3), (n + 1.5, 2), (n + 5, 3)] + [None] * max(0, 4 - q // 2 + int(r.integers(-1, 2))); n += r.uniform(.5, 3)
    return out
def boil(r): return sum(([(q, 2 + int(r.integers(0, 2))), (q + 4, 3)] + [None] * int(r.integers(0, 2)) for q in r.uniform(50, 72, int(r.integers(8, 15)))), [])
def whale(r): a = r.uniform(57, 64); return glide(a, a + r.choice([7, 9, -5]), int(r.integers(16, 26)), (4, 2, 2, 3), .35) + glide(a + r.uniform(3, 6), a - 6, int(r.integers(14, 24)), (3, 2, 3, 4), .5, .7)
def calls(r): a = r.uniform(72, 78); return sum((glide(a + q, a + q + z, 6, (3, 2, 2, 4)) + [None] * int(r.integers(2, 5)) for q, z in zip(r.uniform(-4, 4, 4), r.choice([5, -5, 7], 4))), [])
def groan(r): a = r.uniform(38, 43); return glide(a, a + 3, 12, (3, 1, 1, 2), .6, 1.9) + glide(a + 2, a - 5, int(r.integers(12, 20)), (2, 1, 2, 4), .8, 1.6)
def creak(r):
    out = []; n = r.uniform(46, 56); g = 0.
    for k in range(int(r.integers(7, 13))): out += [(n, 1 if k % 3 else 2)] + [None] * int(g); n += r.uniform(-.6, 1.3); g = abs(3.2 * np.sin(k * .45 + 1.2))
    return out
def clang(r): n = float(r.choice([62, 65, 69])); return [('n', 5200), (n + 17.5, 1), (n, 1), (n + 17.5, 1), (n, 2), (n + 17.5, 2), (n, 2), (n + 17.5, 3), (n, 3), None, (n + 17.5, 3), (n, 4), None, None, (n + 17.5, 4), (n, 4)]
def far(r): return [('n', 1300), ('n', 1000), ('n', 800), (31., 1), ('n', 600), (29., 1), ('n', 460), (28., 2), ('w', 900), ('w', 700), (27., 3), ('w', 600), ('w', 500)]
def chain(r): return sum(([(float(q), 2), ('h', 3000)] + [None] * int(r.integers(1, 4)) for q in r.choice([79, 82, 84.5], int(r.integers(4, 8)))), [])
def bell(r): n = float(r.choice([69, 74])); return echo([(n + 12, 1), (n, 1), (n + 12, 2), (n, 2), (n, 2), (n + 12, 3), (n, 3), (n, 4)], 14, 1)
def heart(r): return [(38., 1), (34., 1), (32., 1), (31., 2), None, None, None, None, (36., 1), (33., 2), (31., 2)]
def surge(r): n = int(r.integers(14, 24)); return [('w' if u < .25 or u > .7 else 'h', 700 + 1500 * np.sin(np.pi * u)) for u in np.linspace(.02, .98, n)]
def steam(r): n = int(r.integers(8, 15)); return [('h' if k < n - 4 else 'w', 5200 - 150 * k) for k in range(n)]
def rumble(r): return [q for k in range(int(r.integers(6, 10))) for q in (('n' if k % 3 == 0 else 'w', 420 + 60 * float(r.random())), (float(28 + r.uniform(0, 3)), 2 if k < 5 else 3))]
def chime(r): a = int(r.integers(9, 13)); return sum(([(float(SCALE[a + q] + 5), 1 + (k > 0)), (float(SCALE[a + q] + 5), 2), (float(SCALE[a + q] + 5), 3)] + [None] * int(r.integers(0, 3)) for k, q in enumerate(r.permutation([0, 1, 2, 4])[:3 + int(r.integers(0, 2))])), [])
def crack(r): return [('n', 6900), (r.uniform(88, 94), 1), ('h', 5000), None, (r.uniform(84, 90), 2), None, None, ('h', 6000), (r.uniform(80, 86), 2), None, ('w', 3000), None, None, None, (r.uniform(76, 84), 3), ('w', 2500)]
def piston(r): return sum(([('n', 1600), (33., 1), (30., 1), None, ('h', 4200), None] + [None] * 3 for _ in range(3)), [])
def servo(r): a = r.uniform(55, 62); return glide(a, a + 11, 9, (3, 2, 2, 2)) + [(a + 11, 2), (a + 11, 3), None, None] + glide(a + 11, a + 4, 6, (2, 2, 3, 3))
def rivet(r): return sum(([('n', 4800), (66. + 12 * (k % 2), 1), (54., 2), None, None] for k in range(int(r.integers(2, 5)))), [])
def gulp(r): return glide(50, 38, 6, (2, 1, 1, 2)) + [None] * 2 + glide(41, 55, 5, (2, 2, 3, 3)) + [(60., 3), None, (63., 3), (66., 4)]
def roar(r): a = r.uniform(33, 36); return [q for k in range(int(r.integers(8, 13))) for q in ((a + 4 * np.sin(k * .5), 1), ('n', 900 + 500 * np.sin(k * .5)))] + [('n', 700), ('w', 700), (30., 2), ('w', 500)]
def alarm(r): return sum(([(69., 2), (69., 2), (69., 3), None, (63., 2), (63., 2), (63., 3), None] for _ in range(2)), [])
def scratch(r): return sum(([(q, 2), (q - 3, 2), ('h', 4000)] for q in r.uniform(70, 82, int(r.integers(3, 6)))), [])
# ---------------------------------------------------------------- scenes: what lives there and how often; the gaps between, in 20 ms
S = dict(
 sea=('whale 2 bubbles 4 ping 3 drip 3 drops 3 creak 1 surge 2 calls 2 bell 1', 6, 22), gut=('heart 6 gulp 4 groan 2 bubbles 3 drops 2 boil 1', 5, 18), wrecks=('creak 4 groan 3 clang 2 drip 3 ping 3 chain 3 bubbles 3 far 1 surge 1', 6, 22),
 vents=('boil 5 rumble 3 steam 2 bubbles 4 far 2 drops 3 groan 1', 5, 17), ice=('chime 5 crack 3 drip 4 drops 3 calls 2 surge 1 creak 1 ping 1', 6, 22), works=('piston 5 rivet 4 servo 4 steam 2 clang 3 chain 2 drops 2 alarm 1', 4, 14),
 deep=('groan 4 heart 3 ping 3 far 2 whale 2 bubbles 3 drip 2 roar 1 creak 2', 6, 22), near=('heart 5 ping 2 far 2 groan 1', 4, 10), after=('bubbles 4 chime 3 whale 2 drip 3 surge 1', 7, 20), calm=('bubbles 3 whale 2 bell 2 drip 3 surge 3 ping 2 drops 2', 6, 20),
 fight0=('heart 4 scratch 4 calls 2 alarm 1 roar 1 bubbles 2', 3, 10), fight1=('roar 3 clang 3 heart 4 chain 3 creak 2', 3, 10), fight2=('roar 3 boil 4 heart 4 rumble 2 scratch 2', 3, 10), fight3=('crack 4 heart 4 chime 2 calls 3 roar 1', 3, 10), fight4=('piston 5 alarm 3 servo 3 rivet 3 heart 2', 3, 9), fight5=('roar 5 heart 5 groan 3 far 2 whale 1', 2, 9))
def scene(name, n, seed, tight=1., still_=20):
    """n steps of 20 ms.  Nothing comes twice running, and what was heard least is likeliest.  still_: after so much of nothing, a drip"""
    who, lo, hi = S[name]; who = who.split(); names = who[::2]; w = np.array([float(q) for q in who[1::2]]); r = np.random.default_rng([seed, *map(ord, name)]); out = [None] * int(r.integers(2, 9)); owed = w.copy(); last = -1
    while len(out) < n:
        p = np.maximum(owed, .01) ** 1.5; p[last] = 0 if last >= 0 else p[last]; k = int(r.choice(len(w), p=p / p.sum())); last = k; owed += w / w.sum(); owed[k] -= 1.5; out += globals()[names[k]](r); out += [None] * int(r.uniform(lo, hi) * tight)
    out = out[:n]; out[-2:] = [None] * 2; still = 0
    for q in range(n):                                                                     # (a drip, where nothing would be heard for too long)
        still = still + 1 if out[q] is None else 0
        if still == still_ and q + 6 < n and not any(out[q:q + 5]): out[q:q + 3] = [(float(SCALE[8 + q % 5]) - 4, 3), (float(SCALE[8 + q % 5]), 2), (float(SCALE[8 + q % 5]), 3)]; still = 0
    return out
def pictures(out): return list(zip(out[::2], out[1::2]))
# The miles whose creatures have voices (0.19 mile one, 0.20 all): there the sea is thinner (`OPEN`), and leaves them room
VOICED = {0, 1, 2, 3, 4, 5}; OPEN = dict(sea=('whale 3 bubbles 3 ping 3 drip 2 drops 1 creak 1 surge 3 calls 2 bell 1', 14, 40), gut=('heart 6 gulp 4 groan 2 bubbles 2 drops 1 boil 1', 11, 32),
 wrecks=('creak 4 groan 3 clang 2 drip 2 ping 3 chain 3 bubbles 2 far 1 surge 2', 14, 40), vents=('boil 4 rumble 3 steam 2 bubbles 3 far 2 drops 1 groan 1', 12, 34), ice=('chime 4 crack 3 drip 3 drops 1 calls 2 surge 2 creak 1 ping 1', 14, 40),
 works=('piston 4 rivet 3 servo 3 steam 2 clang 3 chain 2 drops 1 alarm 1', 11, 32), deep=('groan 4 heart 3 ping 3 far 2 whale 3 bubbles 2 drip 1 roar 1 creak 2', 14, 40)); S.update({k + '_': v for k, v in OPEN.items()})
# ---------------------------------------------------------------- where: a mile's scenes from the film each begins with
MILE = [[('a', 'sea'), ('GUT', 'gut'), ('OUT', 'sea')], [('a', 'wrecks')], [('a', 'vents')], [('a', 'ice')], [('a', 'works')], [('a', 'deep')]]
def arrange(segs, extra, lens, m):
    """-> film -> what is heard, picture by picture"""
    out = {}; at = {}; t = 0; ways = []
    for q in segs:
        n = q[-1]; c = q[1:-1] if q[0] in ('fork', 'dark') else q[:1]; c = [c[0], c[0] + '+'] if q[0] == 'dark' else list(c); at[c[0]] = t; ways.append((c, t, n)); t += n
    total = at['b'] + 72; tl = []; plan = [(at.get(c, 0) if c in at else at['t'] + extra[c], nm) for c, nm in MILE[m]]
    for k, (a, nm) in enumerate(plan):
        end = plan[k + 1][0] if k + 1 < len(plan) else total; n = end - a
        for h in range(3): q = n * (h + 1) // 3 - n * h // 3; tl += pictures(scene(nm + '_' if m in VOICED else nm, 2 * q, 100 * m + 10 * k + h, 1.15 - .1 * h if m in VOICED else 1.15 - .2 * h, 48 if m in VOICED else 20))      # (fuller towards the end)
    tl = tl[:total] + pictures(scene('near', 2 * (dict(lens)['b'] - 72), m))
    for c, a, n in ways:
        for q in c: out[q] = tl[a:a + n]
    for k, (c, n) in enumerate(lens):
        if c in '123': out[c] = pictures(scene('fight%d' % m, 2 * n, 7 * m + int(c), 1.2 - .2 * int(c)))
        if c == 'x': out[c] = [(None, None)] * (n - 288 if n > 300 else n // 3); out[c] = (out[c] + pictures(scene('after', 576, m)))[:n]
    return out
def outtest(n):
    BARS = [(38, (50, 53, 57)), (34, (50, 53, 58)), (41, (48, 53, 57)), (36, (48, 52, 55)), (38, (50, 53, 57))]
    """for the test screens of the sound outputs (outs.py), where the card is too slow for recorded sound"""
    out = [None] * n
    for q, m in ((0, 45), (30, 69), (60, 93)): out[2 * q + 4:2 * q + 54] = [(float(m), 1)] * 50
    out[184:266] = [(float(40 + 5 * (k // 7)), 1) for k in range(82)]
    for k in range(5): out[272 + 10 * k:278 + 10 * k] = [('n', 5000.), ('n', 3000.), (57., 1), (50., 1), (45., 2), (40., 3)]
    for k, m in enumerate((57, 62, 65, 69, 65, 74, 72, 69, 70, 74, 77, 81, 77, 74, 69, 62)): out[392 + 12 * k:398 + 12 * k] = [(m - 4., 2), (float(m), 1), (float(m), 1), (float(m), 2), (float(m), 3), (float(m), 4)]
    for k in range(80): b = BARS[k * 3 // 48 % 5]; out[600 + 6 * k:605 + 6 * k] = [(float((b[1] + (b[0] + 24,))[k % 4] + 12 * (k // 4 % 2)), 1 + (q > 2)) for q in range(5)]     # (this way there is one voice at a time: they take turns)
    return out[:n]
CINE = dict(title='calm', log='calm', open='sea', end='after', harbour='calm', boat='works', chart='deep', kit='ice', intro='deep', howto='sea', hum='deep', wardens='gut', cont='gut', over='gut', all='after', **{'gone%d' % m: 'after' for m in range(1, 7)})
# ---------------------------------------------------------------- the effects, in steps of 20 ms: q a hard square note, t1 to t4 round ones by loudness, n noise, h thin noise, w faint noise; the frequency (of noise: steps a second); - nothing
FX = dict(
 HIT=['t1 1500 t1 950 t2 640 t3 420'],
 GONE=['n 6500 n 4600 q 300 n 3000 q 190 n 1900 q 130 n 1300 w 1200 w 800', 'n 6500 n 3200 q 240 t1 330 t1 480 t2 700 - t1 420 t2 610 t3 880 - t2 760 t3 1100 -', 'n 6500 q 900 q 380 n 3600 q 760 q 310 n 1900 q 640 t2 270 w 1300 t3 560 w 800', 'q 820 q 590 q 400 n 4200 n 3000 q 170 n 1900 q 120 n 1200 q 85 w 1000 w 600'],
 HURT=['n 6900 n 5200 q 210 n 4000 q 160 n 3000 q 120 n 2200 q 520 q 92 q 470 n 1500 t1 420 w 1000 t2 380 w 700'],
 BOOM=['n 6900 n 6200 n 5000 q 120 n 4000 n 3400 q 95 n 2900 n 2500 q 74 n 2100 n 1800 q 62 n 1500 n 1300 q 54 n 1100 n 960 t1 48 n 800 h 900 w 900 t2 44 w 760 w 640 t3 42 w 520 w 440'],
 SPIT=['t1 2000 t1 1350 t1 930 t2 640 t2 450 t3 320'],
 SNAP=['n 4400 q 160 q 230 n 2200 q 118 t1 330 q 104 n 1300 t2 240 w 900 t2 90 w 600'],
 WARN=['t1 300 q 330 q 380 q 440 q 520 q 610 q 700 q 700 - - t1 300 q 330 q 380 q 440 q 520 q 610 q 700 q 700 - - t1 300 q 330 q 380 q 440 q 520 q 610 q 700 q 700 t2 700 t3 700'],
 START=['t2 420 t1 610 t2 880 - t2 540 t1 780 t2 1150 - t2 700 t1 1020 t2 1500 - - t1 1750 t1 1750 t2 1750 t2 1750 t3 1750 - - - t3 1750 t3 1750 t4 1750 - - t4 1750 t4 1750'],
 GLANCE=['t1 2600 q 1900 t1 2600 t2 1900 t2 2600 t3 1900'],
 BEAT=['q 74 q 58 t1 50 t1 46 - - - - q 62 t1 52 t2 46 -'],
 POD=['t1 780 t2 780 t1 980 t2 980 t1 1170 t3 780 t1 1560 t2 1560 t3 1170 t1 2350 t1 2350 t2 2350 t3 1560 t3 2350 - t4 2350'],
 PING=['q 1560 t1 1560 t1 1560 t1 1560 t2 1560 t2 1560 t3 1560 - - - - t2 1560 t2 1560 t3 1560 t3 1560 - - - - - t3 1560 t4 1560 t4 1560 - - - - t4 1560 t4 1560 -'],
 BHIT=['q 660 q 1750 n 4600 q 640 t1 1750 q 330 t2 1700 t3 640'],
 FOE=['t3 420 t2 560 t2 760 t3 560 t4 420 -'],
 TICK=['t2 1300 t3 1300'],
 FOUND=['t1 880 t2 880 t1 1175 t2 1175 t1 1480 t2 1480 t1 1760 t2 1760 t1 2350 t2 2350 - t2 1175 t2 1480 t2 1760 t2 2350 t3 2350 - t3 1480 t3 1760 t3 2350 - t4 1760 t4 2350 -'],
 SONG=['t4 190 t3 200 t3 215 t2 235 t2 260 t2 290 t2 320 t2 350 t2 370 t2 380 t2 380 t2 370 t2 350 t3 325 t3 300 t3 270 t3 240 t4 215 - - - - t4 280 t3 300 t3 330 t3 370 t3 420 t3 470 t3 520 t3 550 t3 560 t4 550 t4 520 t4 480'],
 PFFT=['q 104 q 210 q 96 q 190 q 88 n 900 q 176 q 82 q 160 q 76 n 800 q 148 q 70 q 132 q 64 q 118 q 60 q 104 t1 56 t1 92 t2 52 - t1 60 t1 98 t2 54'],
 CHIME=['t1 2350 t1 2350 t2 2350 t3 2350 t1 1760 t1 1760 t2 1760 t2 1760 t3 1760 t3 1760 - - t2 2350 t3 2350 t2 1760 t2 1760 t3 1760 t3 1760'])      # (a lost lantern: a ship's bell)
FXORDER = 'HIT GONE HURT BOOM SPIT SNAP WARN START GLANCE BEAT POD PING BHIT FOE TICK FOUND SONG CHIME PFFT'.split(); RANK = dict(SHOT=2, HIT=1, GONE=4, HURT=9, BOOM=8, SPIT=1, SNAP=5, WARN=6, START=7, GLANCE=3, BEAT=3, POD=8, PING=8, BHIT=6, FOE=0, TICK=1, FOUND=8, SONG=5, CHIME=7, PFFT=9)
# What the creatures say: soft, brief, each its own, and only while one of them is alive (`voice` in src/game.asm).  Three groups, as in tools/foes.py: quick, slow, big
VOICE = [dict(darter='t3 560 t2 760 t4 620 - - t3 620 t3 840 t4 700', ribbon='t3 250 t3 290 t2 340 t2 390 t3 340 t3 290 t4 250', krill='h 5200 - - h 5200 - h 4200 - - h 5200', skate='w 900 w 1500 h 2000 h 1600 w 1100 w 700',
  cutlass='h 6000 t3 1900 t4 2200 - - h 6000 t4 1900', torpedo='t3 190 t3 215 t3 190 t3 215 t3 240 t4 215 t4 240', sawfish='h 3400 - h 2600 - h 3400 - h 2600 - w 2000', cinder='w 3000 h 4200 - w 2600 - h 5200 - w 2000',
  dart='t3 1320 t3 1760 t4 2350 - - t4 2350', comet='t3 2350 t3 2000 t3 1700 t4 1450 t4 1230 t4 1050', bit='t3 330 h 2400 t3 370 h 2600 t3 330 h 2400 t4 290', larva='t3 480 t3 410 t2 350 t3 410 - t4 480 t4 410'),
 dict(jelly='t3 130 t2 165 t2 200 t2 230 t3 200 t4 165 - - t4 150 t4 185', puffer='w 1200 t3 150 t2 175 t2 205 t2 240 t3 280 w 2000 w 1400', angler='t2 86 t2 80 t2 75 t3 70 - - t3 1180 t3 1180 t4 1180', urchin='t3 1480 - t3 1980 - - t3 1320 - t4 1760',
  mine='t2 880 t3 880 - - - - - - t3 880 t4 880', turret='h 2600 - t3 210 t3 235 t3 260 - h 2600', crablet='h 3600 - h 3000 - - h 3600 - h 3000 - - h 3600', ember='w 1500 h 2200 w 1900 t3 120 w 1400 t4 105 w 900', nautilus='t3 220 t2 260 t2 310 t3 260 - - t4 310 t4 370',
  prism='t3 1760 t4 2640 t3 1760 - - - t4 2350 t4 3100 - ', rotor='t3 100 - t3 112 - t3 100 - t3 112 - t4 100', eyebot='t3 620 t3 620 - t3 930 - - t4 930', skull='t2 110 t2 98 t2 88 - h 1800 - h 1800 - h 1500'),
 dict(manta='w 600 h 800 h 1000 w 800 t2 74 t2 66 t2 60 t3 54 - - w 500 w 700', gunboat='t2 62 h 900 t2 62 h 900 t2 66 h 1000 t2 62 h 900 t3 58 w 800', salamander='w 1000 h 1500 h 1900 h 1500 w 1000 t2 92 t2 80 t2 70 t3 62', star='t3 1050 t3 1400 t2 1050 t3 1400 - - t4 1050 t4 1400 - t4 1050',
  crane='t2 150 t2 170 t2 190 t2 215 h 2600 - - t3 110 h 1600 w 1000', squid='w 700 w 1100 h 1600 h 2000 w 1500 w 900 - t2 120 t2 100 t3 84')]
FXORDER.append('VOICE'); FX['VOICE'] = ['-']; RANK['VOICE'] = 0; VBASE = [sum(map(len, VOICE[:k])) for k in range(3)]      # (all of them are one effect, that gives way to any other)
def voiceinc():
    n = [q for v in VOICE for q in v]; return 'V_QUICK equ %d\nV_SLOW equ %d\nV_BIG equ %d\n' % tuple(VBASE) + 'voicetab: dw ' + ','.join('vo_' + q for q in n) + '\n' + '\n'.join('vo_%s: db %s' % (q, ','.join(map(str, fxcode(t)))) for v in VOICE for q, t in v.items()) + '\n'
def voice(m, t, on, kid, big):
    """does one of them speak at picture t of a scene?  -> what the picture carries: 32 a quick one, 64 a slow one, 96 the big one, and which.  They take turns, half a second apart"""
    import foes
    if m not in VOICED: return 0
    q = t % 48; g = 1 if q == 4 or q == 28 and t // 48 % 2 else 2 if q == 16 else 3 if q in (10, 34) else 0
    if big: return 96 | m if g == 3 else 0
    if g not in (1, 2) or not on[g - 1]: return 0
    return 32 * g | list(VOICE[g - 1]).index((foes.QUICK, foes.SLOW)[g - 1][m][kid[g - 1]].__name__)
FXP = [0.] + [40 * 1.155 ** k for k in range(33)]                                          # the pitches of the effects; for noise 32 times lower
def fxbyte(w, f):
    if w == '-': return 6 << 5
    wave = dict(q=0, n=1, h=2, t1=3, t2=4, t3=5, t4=6, w=7)[w]; f = f / 8 if w in 'nhw' else f; k = 1 + int(np.argmin([abs(np.log(p / f)) for p in FXP[1:32]])); return wave << 5 | k
def fxcode(t):
    v = t.split(); b = []; i = 0
    while i < len(v): (b.append(fxbyte('-', 0)), i := i + 1) if v[i] == '-' else (b.append(fxbyte(v[i], float(v[i + 1]))), i := i + 2)
    return b + [6 << 5] * (len(b) % 2) + [0]
def fxinc():
    db = lambda b: ' db ' + ','.join(map(str, b)); return 'FXP:\n' + '\n'.join(' dw %d' % round(f / RATE * 65536) for f in FXP) + '\nfxrank: db %d' % 0 + ''.join(',%d' % RANK[q] for q in ['SHOT'] + FXORDER) + '\nsfxtab: dw fx_shot' + ''.join(',fx_%s' % q.lower() for q in FXORDER) + '\nfx_gones: dw ' + ','.join('fx_gone%d' % k for k in range(4)) + '\n' + '\n'.join('fx_%s:%s' % (q.lower(), ''.join('\nfx_%s%d:%s' % (q.lower(), k, db(fxcode(t))) for k, t in enumerate(FX[q]))) for q in FXORDER) + '\n'
# ---------------------------------------------------------------- into pitches and waves
# the round tone has three levels: up, rest, down, rest.  The wider up and down are, the louder.  Rest is where silence is, so a note begins and ends without a click
WIDTH = (0, 1 / 3, 1 / 6, 1 / 11, 1 / 22)
class Bank:
    def __init__(s):
        x = np.arange(256) / 256; r = np.random.default_rng(5).random(256); s.waves = []; s.pitch = [(0, 0)]; s.pk = {}
        s.raw(x < .5, x < .5); s.raw(r < .5, r < .5); s.raw(r < .84, r < .16)      # square, noise, thin noise
        for w in WIDTH[1:]: s.raw(abs(x - .75) >= w / 2, abs(x - .25) < w / 2)
        s.raw(r < .93, r < .07)                                                           # and faint noise
    def raw(s, a, b): a[0] = True; b[0] = False; n = lambda v: v.reshape(64, 4) @ np.array([8, 4, 2, 1]); s.waves.append((n(a) * 16 + n(b)).astype(np.uint8).tobytes())
    def freq(s, f):
        k = round(float(f), 3)
        if k not in s.pk: s.pk[k] = len(s.pitch); s.pitch.append((round(f / RATE * 65536), 0))
        return s.pk[k]
    def half(s, e):
        if e is None: return 0, 6                                                          # stands still at rest
        if isinstance(e[0], str): return s.freq(2 ** (round(np.log2(e[1] / 256) * 4) / 4)), dict(n=1, h=2, w=7)[e[0]]
        f = hz(round(e[0] * 3) / 3); v = e[1]                                              # (thirds of a semitone)
        while v > 1 and WIDTH[v] * RATE / f < .9: v -= 1                                   # narrower than the time between two ticks it would be heard only now and then
        return s.freq(f), 2 + v
    def code(s, e): (p, v), (q, w) = map(s.half, e); return p, v | w << 4, q
    def include(s):
        """-> pitches; the waves; the table that makes latch bytes of waves, for either set of colours"""
        db = lambda b: ' db ' + ','.join(map(str, b)); assert len(s.pitch) < 256 and len(s.waves) == 8
        return 'WV_SQ equ 0\nWV_NOISE equ 1\nWV_SOFT equ 4\nPITCH:\n' + '\n'.join(' dw %d' % q for q, _ in s.pitch) + '\n', '\n'.join(map(db, s.waves)) + '\n', '\n'.join(map(db, np.frombuffer(wtab(0), np.uint8).reshape(8, 256))) + '\n'
def wtab(out):
    """latch bytes of waves, for either set of colours: down, rest, up.  The VZ300's cassette socket is high or low only: down is rest there, and up is twice as far, so a note is as loud"""
    lv = ((0x28, 8, 9), (8, 8, 14), (0x28, 8, 15))[out]; return bytes(c ^ lv[(a >> (7 - k) & 1) + (a >> (3 - k) & 1)] for c in (0, 16) for k in range(4) for a in range(256))
def everything():
    """-> bank, {(mile, film): [(pitch, wave)]}"""
    import stages as St, reel, cine
    B = Bank(); out = {}
    for c, n in cine.CLIPS:
        if c[:4] != 'demo': out[-1, c] = [B.code(e) for e in pictures(outtest(2 * n) if c in ('spk', 'tap', 'duo') else scene(CINE[c], 2 * n, len(c)))]
    for m, M in enumerate(St.MODS):
        for c, v in arrange(M.SEGS, dict(GUT=reel.at(0, 't', 330), OUT=reel.at(0, 't', 750)), M.LENS, m).items(): out[m, c] = [B.code(e) for e in v]
    import road
    for m in road.MILES: out[m, 'w'] = [B.code(e) for e in pictures(scene('calm', 2 * road.LEN, 50 + m))]
    for c, n in cine.CLIPS:                                                                # a piece of the game has the sounds that were heard there
        if c[:4] == 'demo': out[-1, c] = out[-1, 'title'][:n] if cine.DEMO is None else [out[int(q[0]), q[1]][int(q[2])] for q in (v.split('|') for v in cine.DEMO['src' + c[4:]])]
    return B, out
def render(B, seq, sr=44100):
    """what an ideal speaker would play of it"""
    y = []; ph = 0.; n = int(round(RATE * FIELD2 / 2))
    for p, w, q in seq:
        for p_, w_ in ((p, w & 15), (q, w >> 4)):
            st = B.pitch[p_][0]; W = np.unpackbits(np.frombuffer(B.waves[w_], np.uint8)).reshape(64, 2, 4); lv = (W[:, 0].reshape(-1).astype(int) + W[:, 1].reshape(-1) - 1)
            k = ((ph + st * np.arange(1, n + 1)).astype(np.int64) & 65535) >> 8; y.append(lv[k]); ph = (ph + st * n) % 65536
    y = np.concatenate(y); t = np.arange(int(len(y) / RATE * sr)); return y[np.minimum((t * RATE / sr).astype(int), len(y) - 1)]
def fxwave(name, k=0):
    """an effect as the game plays it, 6,927 a second"""
    B = Bank(); W = [np.unpackbits(np.frombuffer(w, np.uint8)).reshape(64, 2, 4) for w in B.waves]; W = [w[:, 0].reshape(-1).astype(int) + w[:, 1].reshape(-1) - 1 for w in W]; y = []; ph = 0.; n = 138
    for b in fxcode(FX[name][k])[:-1]: w, p = b >> 5, b & 31; st = FXP[p] / RATE * 65536 / (32 if w in (1, 2, 7) else 1); y.append(W[w][((ph + st * np.arange(1, n + 1)).astype(int) & 65535) >> 8]); ph = (ph + st * n) % 65536
    return np.concatenate(y)
if __name__ == '__main__':
    import sys, wave
    B, o = everything(); print(len(B.pitch), 'pitches', len(B.waves), 'waves')
    for k, v in o.items():
        c = [(p, w & 15) for p, w, q in v] + [(q, w >> 4) for p, w, q in v]; c = [(q, z) for p, w, q_ in v for q, z in ((p, w & 15), (q_, w >> 4))]; on = [p > 0 for p, _ in c]; gaps = ''.join(' ' if x else '.' for x in on).split(); print('%-14s %5.0f s, sounding %2.0f%%, %.1f strikes a second, longest nothing %3d ms; noise %2.0f%%, faint %2.0f%%' % (k, len(v) * .04, 100 * np.mean(on), len(gaps) / (len(v) * .04), 20 * max(map(len, gaps), default=0), 100 * np.mean([w in (1, 2, 7) for p, w in c if p]), 100 * np.mean([w >= 5 for p, w in c if p])))
    def save(f, y): w = wave.open(f, 'w'); w.setparams((1, 2, 44100, 0, 'NONE', '')); w.writeframes((np.asarray(y) * 14000).astype(np.int16).tobytes()); w.close()
    for a in sys.argv[1:]: save('build/scape_%s.wav' % a, render(B, o[(int(a[0]) - 1, a[1:]) if a[0].isdigit() else (-1, a)]))
