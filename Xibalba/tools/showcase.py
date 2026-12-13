#!/usr/bin/env python3
"""showcase/: gameplay and attract pictures and showcase.gif, from the released game running in
VZonPC's vzemu.  Scenes start by jumping to a screen; after that the keys are pressed like a player's."""
import os, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from demo import DAY, DARK

ROOT = Path(__file__).resolve().parents[1]
EMU = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / 'Documents/VZonPC/vzemu.exe'
OUT = ROOT / 'showcase'
OUT.mkdir(exist_ok=True)
KEY = {'U': 'Q', 'D': 'A', 'L': 'O', 'R': 'P', 'F': 'SPACE'}
routes = {}
for x in DAY + DARK:
    if isinstance(x, int): cur = routes.setdefault(x, [])
    else: cur.append(x)
STILLS, CLIPS, script = [], {}, []
def do(*s): script.extend(s)
def still(n): STILLS.append(n); do('screen %s.png 2' % n)
def shot(clip):
    CLIPS[clip] = CLIPS.get(clip, 0) + 1
    do('screen %s_%d.png 1' % (clip, CLIPS[clip]))
def fields(clip, n, every=3):
    for _ in range(n // every): do('frames %d' % every); shot(clip)
def go(room, x=8, hearts=3, score=0, treas=0, lives=3):
    """cut to a screen; the game's frame count starts again, so each scene plays the same every time"""
    do('poke hearts %d' % hearts, 'poke lives %d' % lives, 'poke treas_n %d' % treas,
       'poke score %d' % (score // 10000 // 10 * 16 + score // 10000 % 10),
       'poke score+1 %d' % (score // 1000 % 10 * 16 + score // 100 % 10), 'poke hud_dirty 1',
       'poke warp_to %d' % room, 'poke warp 1', 'untilmem warp 0 20', 'poke frames 0', 'poke frames+1 0',
       'poke h_x %d' % x, 'poke h_y 37', 'poke h_st 0', 'poke h_dir 0', 'poke h_inv 0')
def play(steps, clip=None, stills={}, skip=0, stop=None):
    """steps: (keys, game frames).  stills: {frame: name}"""
    f = 0; held = ''
    for keys, n in steps:
        for k in held:
            if k not in keys: do('up ' + KEY[k])
        for k in keys:
            if k not in held: do('down ' + KEY[k])
        held = keys
        for _ in range(n):
            f += 1
            do('untilmem frames %d 30' % (f & 255))
            if clip and f >= skip and f % 3 == 0 and (stop is None or f < stop): shot(clip)
            if f in stills: still(stills[f])
    for k in held: do('up ' + KEY[k])

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    for f in ('XIBALBA.VZ', 'XIBDATA.DAT', 'XIBSCORE.DAT'): (tmp / f).write_bytes((ROOT / 'release' / f).read_bytes())
    (tmp / 'x.sym').write_text((ROOT / 'build/xibalba.sym').read_text())
    do('sd .', 'sym x.sym', 'vz XIBALBA.VZ', 'until title.loop 300', 'frames 40', 'snap title')
    # ------------------------------------------------ attract
    still('attract_01_title')
    fields('g_title', 100)
    do('until play 2000', 'frames 560'); still('attract_02_demo_jungle')
    do('until instructions 4000', 'frames 60'); still('attract_03_how_to_play')
    do('until score_page 4000', 'frames 60'); still('attract_04_high_scores')
    do('until play 4000', 'frames 130'); still('attract_05_demo_lake')
    do('frames 330'); still('attract_06_demo_ruins')
    do('frames 350'); still('attract_07_demo_sunset')
    do('until title 2000', 'until play 6000', 'frames 130'); still('attract_08_demo_night')
    do('frames 250'); still('attract_09_demo_volcano')
    do('frames 380'); still('attract_10_demo_highlands')
    # ------------------------------------------------ the game
    do('restore title', 'tap SPACE 4', 'until play 100', 'frames 60')
    go(3); play([('', 40), ('R', 16), ('RF', 2), ('R', 18), ('F', 2), ('R', 8)], None, {74: 'game_01_jungle'})
    go(42, 8, 3, 4500, 1); play(routes[42], 'g_lake', {120: 'game_02_lake'}, 20)
    go(42, 14, 3, 4500, 1)
    play([('R', 30), ('', 90)], 'g_dunk', {38: 'game_03_splash', 68: 'game_04_thrown_back'}, 6)
    go(6, 8, 2, 10000, 2)
    play([('R', 45), ('', 8), ('R', 40), ('', 22), ('L', 33), ('', 4), ('U', 40), ('', 12)], 'g_fruit',
         {70: 'game_05_tunnel_fruit', 163: 'game_06_ladder'}, 6)
    go(66, 8, 3, 12500, 3); play(routes[66], 'g_ruins', {100: 'game_07_ruins'}, 20, 190)
    go(100, 8, 3, 17000, 4); play(routes[100], 'g_sunset', {102: 'game_08_crocodiles_at_sunset'}, 20)
    go(128, 8, 3, 24000, 6); play(routes[128], 'g_night', {100: 'game_09_night'}, 20)
    go(190, 8, 2, 31000, 8); play(routes[190], 'g_volcano', {100: 'game_10_volcano'}, 20, 190)
    go(227, 8, 2, 38500, 11); play(routes[227], 'g_highland', {110: 'game_11_highlands'}, 20)
    go(103, 8, 3, 21000, 5); play([('R', 16), ('RF', 2), ('R', 22)], None, {34: 'game_12_rolling_logs'})
    go(39, 20, 3, 7500, 2); play([('R', 24), ('RF', 2), ('R', 12)], None, {36: 'game_13_cobra'})
    do(*['poke visited+%d 1' % i for i in list(range(0, 78)) + list(range(206, 256))],
       *['poke treas_got+%d 1' % i for i in range(0, 8)])
    go(77, 8, 3, 38500, 9); do('frames 20', 'tap RETURN 4', 'frames 20'); still('game_14_map'); fields('g_map', 6)
    do('tap RETURN 4', 'frames 20')
    go(5, 1, 3, 96000, 31, 4)
    do('poke treas_got+0 0', 'poke time_m 4'); do(*['poke treas_got+%d 0' % i for i in range(32)])
    go(5, 1, 3, 96000, 31, 4)
    do('down P', 'until victory 120', 'up P', 'frames 3'); fields('g_end', 260); still('game_15_ending')
    do('until new_high 2500', 'frames 12')
    for k in 2, 0, 0: do(*['tap P 3', 'frames 4'] * k, 'frames 8', *(['screen game_16_initials.png 2'] if k == 2 else []), 'tap SPACE 3', 'frames 8')
    STILLS.append('game_16_initials')
    do('until hs_save 100', 'frames 40'); still('game_17_high_scores'); fields('g_saved', 6)
    do('snow')
    (tmp / 's.txt').write_text('\n'.join(script))
    run = subprocess.run([str(EMU), 's.txt'], cwd=tmp, capture_output=True, text=True, timeout=900)
    for l in (run.stdout + run.stderr).splitlines():
        if 'NOT' in l or 'rror' in l or 'snow' in l: print(l)
    for f in OUT.glob('*.png'): f.unlink()
    for n in STILLS:
        Image.open(tmp / (n + '.png')).convert('RGB').quantize(16, dither=0).save(OUT / (n + '.png'), optimize=True)
    GIF = [('g_title', 60), ('g_lake', 60), ('g_ruins', 60), ('g_dunk', 60), ('g_fruit', 60), ('g_sunset', 60),
           ('g_night', 60), ('g_volcano', 60), ('g_highland', 60), ('g_map', 1000), ('g_end', 60), ('g_saved', 1400)]
    frames, times, pal = [], [], {}
    for n, ms in GIF:
        for i in range(1, CLIPS[n] + 1):
            im = Image.open(tmp / ('%s_%d.png' % (n, i))).convert('RGB')
            for _, c in im.getcolors(256): pal.setdefault(c, len(pal))
            if frames and im.tobytes() == frames[-1].tobytes(): times[-1] += ms
            else: frames.append(im); times.append(ms)
        times[-1] += 300
    assert len(pal) <= 32
    p = Image.new('P', (1, 1)); flat = [v for c in pal for v in c]
    p.putpalette(flat + flat[:3] * (256 - len(pal)))
    sm = [im.quantize(palette=p, dither=0).resize((512, 384), 0) for im in frames]
    sm[0].save(OUT / 'showcase.gif', save_all=True, append_images=sm[1:], duration=times, loop=0, optimize=False, disposal=1)
    print(len(sm), 'frames', sum(times) / 1000, 's', (OUT / 'showcase.gif').stat().st_size // 1024, 'KB')
