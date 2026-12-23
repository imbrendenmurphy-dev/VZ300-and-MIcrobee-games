#!/usr/bin/env python3
"""showcase/: attract_*.png, game_*.png and showcase.gif, from the running game in ../VZonPC/vzemu.exe.

  py tools/showcase.py          play the scenes (about 40 s), then make the pictures and the GIF
  py tools/showcase.py --keep   use the captures already in build/show

The fights are the game's own demonstration mode with the fighters and arena chosen here, so the same seed gives the
same fight every time.  AFTER CHANGING THE GAME the moments picked below move: look at the results.
"""
import glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tests'))
from run import *
from PIL import Image
D = 'build/show'; O = 'showcase'; os.makedirs(D, exist_ok=True); os.makedirs(O, exist_ok=True)
FINISH = [('DOWN', 'RIGHT'), ('LEFT', 'RIGHT')]


def shot(n): return ['screen %s/%s.png 1' % (D, n)]
def clip(n, count): return ['shots %s/%s_ %d 2' % (D, n, count)]


def fight(i, j, s):
    a = FILM + poke(SYM['idle_ticks'], 0xF0) + poke(SYM['idle_ticks'] + 1, 1) + ['until $%X 900' % SYM['fight_it']]
    a += poke(SYM['sel_p1'], i) + poke(SYM['sel_p2'], j) + poke(SYM['sel_stage'], s) + poke(SYM['seed'], 17 + i * 9 + j) + ['frames 60'] + shot('vs%d' % s)
    return 'c%d' % s, a + wait('ov_cur', 1) + wait(P1 + ST, 11) + wait(P1 + ST, 0, 1200) + clip('c%d' % s, 600)


def finish(n):
    d, e = FINISH[n]
    a = FILM + to_fight(right=n) + still() + end_round(1) + next_round() + still() + ['frames 10'] + close() + poke(P2 + HP, 1) + ['tap J1FIRE 3', 'frames 4'] + wait('fin_msg', 1, 60) + ['frames 6']
    a += ['down J1' + d, 'frames 8', 'up J1' + d, 'frames 5', 'tap J1%s 5' % e, 'frames 3', 'down J1FIRE', 'down J1ARM', 'frames 4', 'up J1FIRE', 'up J1ARM'] + clip('f%d' % n, 110)
    return 'f%d' % n, a + wait('ov_cur', 0, 900) + ['frames 230'] + shot('res%d' % n)


def menus():
    a = FILM + ['tap J1FIRE 4', 'frames 90'] + shot('sel0')
    for i in range(1, 8): a += ['tap J1RIGHT 4', 'frames 30'] + shot('sel%d' % i)
    a += ['tap J1FIRE 4', 'frames 26'] + clip('map', 80)
    return 'menus', a


def keys(): return 'keys', FILM + poke(SYM['idle_ticks'], 0x20) + poke(SYM['idle_ticks'] + 1, 1) + ['until $%X 300' % SYM['att_keys'], 'frames 60'] + shot('keys')


def capture():
    jobs = [('film', clip('film', 600)), menus(), keys(), finish(0), finish(1)] + [fight(*p) for p in ((0, 7, 0), (6, 1, 1), (4, 2, 2), (5, 3, 3), (2, 4, 4), (1, 5, 5), (7, 6, 6), (3, 7, 7), (0, 8, 8))]
    with ThreadPoolExecutor(4) as ex:
        for (n, _), (rc, _, o) in zip(jobs, ex.map(lambda j: run('show_' + j[0], j[1], BOOT), jobs)):
            if rc: sys.exit('%s failed\n%s' % (n, o[-600:]))


def load(n): return Image.open('%s/%s.png' % (D, n)).convert('RGB')


STILLS = dict(
    attract_01_globe='film_064', attract_02_flick='film_144', attract_03_dusty='film_168', attract_04_nikos='film_192', attract_05_hana='film_216',
    attract_06_amun='film_240', attract_07_sigrun='film_264', attract_08_lupe='film_288', attract_09_ravi='film_312', attract_10_film_fight='film_328',
    attract_11_film_kick='film_352', attract_12_stranger='film_432', attract_13_the_boss='film_448', attract_14_logo='film_520', attract_15_title='film_592',
    attract_16_controls='keys', attract_17_demo_versus='vs5', attract_18_demo_fight='c5_020',
    game_01_select='sel3', game_02_world_map='map_048', game_03_versus='vs4', game_04_never_never_station='c0_280', game_05_main_street='c1_040',
    game_06_oia_cliffs='c2_080', game_07_snow_temple='c3_280', game_08_nile_by_night='c4_100', game_09_harbour_throw='c5_160', game_10_mercado='c6_500',
    game_11_palace_of_winds='c7_180', game_12_big_top='c8_120', game_13_knock_out='c5_410', game_14_finisher='f0_050', game_15_perfect='f1_095', game_16_result='res1')


def stills():
    for f in glob.glob(O + '/attract_*.png') + glob.glob(O + '/game_*.png'): os.remove(f)
    for n, s in STILLS.items(): im = load(s); im.resize((im.width * 3, im.height * 3), 0).quantize(16).save('%s/%s.png' % (O, n), optimize=True)


def sheet(kind, cols=4):
    fs = sorted(glob.glob('%s/%s_[0-9]*.png' % (O, kind))); im = Image.new('RGB', (cols * 260 - 4, -(-len(fs) // cols) * 196 - 4))
    for k, f in enumerate(fs): im.paste(Image.open(f).convert('RGB').resize((256, 192), 0), (k % cols * 260, k // cols * 196))
    im.quantize(16).save('%s/%s_sheet.png' % (O, kind), optimize=True)


def gif():
    seq = []                                                                # (picture, hundredths of a second)
    def go(n, a, b, steady=False):
        last = None
        for i in range(a, b):
            im = load('%s_%03d' % (n, i))
            if steady and last and im.getpixel((2, 2)) != last.getpixel((2, 2)): im = last       # leave out the knock-out's flashing
            seq.append((im, 4)); last = im
    def hold(n, t): seq.append((load(n), t))
    for a, b in ((34, 66), (126, 146), (150, 170), (198, 218), (246, 266), (318, 342), (424, 454), (476, 552)): go('film', a, b)
    hold('film_592', 100)
    for i in range(8): hold('sel%d' % i, 32)
    go('map', 6, 76); hold('vs3', 100); go('c3', 16, 100); go('c1', 14, 86); go('c7', 160, 217); go('c5', 146, 190); hold('vs8', 90); go('c8', 84, 132)
    go('f0', 0, 76, True); hold('res0', 180); hold('film_592', 200)
    cols = []; out = []; t = []
    for im, d in seq:                                                       # one palette of the machine's own colours; joined where nothing moved
        for _, c in im.getcolors(256):
            if c not in cols: cols.append(c)
        if out and out[-1].tobytes() == im.tobytes(): t[-1] += d
        else: out.append(im); t.append(d)
    pal = Image.new('P', (1, 1)); pal.putpalette((sum(map(list, cols), []) + [0] * 768)[:768])
    fr = [im.quantize(palette=pal, dither=0).resize((im.width * 2, im.height * 2), 0) for im in out]
    fr[0].save(O + '/showcase.gif', save_all=True, append_images=fr[1:], duration=[d * 10 for d in t], loop=0, optimize=False, disposal=1)
    print('showcase.gif: %d pictures, %.1f s, %d colours, %.2f MB' % (len(fr), sum(t) / 100, len(cols), os.path.getsize(O + '/showcase.gif') / 1e6))


if '--keep' not in sys.argv: capture()
stills(); sheet('attract'); sheet('game'); gif()
