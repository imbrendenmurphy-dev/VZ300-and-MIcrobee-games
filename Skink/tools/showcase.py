"""showcase.py - the pictures and the GIF in showcase/, all from the real program.

    py build.py --fulltest                      (build/SKFULL.VZ plays the whole solution)
    py tools/showcase.py path/to/vzemu.exe

vzemu is VZonPC's headless emulator.  The cavern pictures are moments of the
solution run at normal speed; the numbers are fields (1/50 s) after its first
picture.  Needs Pillow.
"""
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, 'build')
OUT = os.path.join(ROOT, 'showcase')
TMP = os.path.join(BUILD, 'showcase')
sys.path.insert(0, HERE)

ATTRACT = [('01_title', 250), ('02_the_tale', 1300), ('03_who_is_who', 1900),
           ('04_who_is_who_2', 2500), ('05_how_to_play', 3050), ('06_greatest_explorers', 3500)]
GAME = [('02_root_cellar', 1080), ('03_moss_garden', 2280), ('04_ice_gallery', 6720),
        ('05_ember_forge', 9000), ('06_crystal_vault', 11520), ('07_the_warrens', 12900),
        ('08_fungus_fen', 19440), ('09_gloom_nest', 21060), ('10_the_heart', 22560),
        ('11_deep_wells', 25680), ('12_gold_hall', 26640), ('13_frozen_falls', 27960),
        ('14_spirit_shrine', 30000), ('20_the_sun_rises', 34500)]
# GIF scenes of the solution run: first field, frames (25 a second)
SCENES = [(2300, 85), (6470, 75), (8890, 110), (11440, 90), (12720, 75), (19230, 75)]
ENDING = (34480, 60)


def run(emu, lines):
    path = os.path.join(TMP, 'script.txt')
    with open(path, 'w') as f:
        f.write('\n'.join(lines))
    subprocess.run([emu, path], cwd=BUILD, check=True, capture_output=True)


def symbols():
    with open(os.path.join(BUILD, 'skink.vzsym')) as f:
        return {l.split()[1]: int(l.split()[0], 16) for l in f if len(l.split()) == 2}


def main():
    emu = os.path.abspath(sys.argv[1])
    for d in (OUT, TMP):
        os.makedirs(d, exist_ok=True)
    sy = symbols()
    s = ['vz SKINK.VZ']
    at = 0
    gif = []

    def wait(to):
        nonlocal at
        if to > at:
            s.append('frames %d' % (to - at))
            at = to

    def scene(tag, first, n):
        nonlocal at
        wait(first)
        s.append('shots showcase/%s_ %d 2' % (tag, n))
        at += 2 * n
        gif.append((tag, n))

    # the title pages
    scene('title', 120, 65)
    for name, t in ATTRACT:
        wait(t)
        s.append('screen ../showcase/attract_%s.png 2' % name)
    run(emu, s)
    # the start of a game, the status pages, the time trials
    import solve
    with open(os.path.join(BUILD, 'trials.json')) as f:
        log = json.load(f)[4][2]
    with open(os.path.join(TMP, 'replay.bin'), 'wb') as f:
        f.write(solve.save(log))
    run(emu, ['vz SKINK.VZ', 'frames 100', 'tap SPACE 4', 'frames 150', 'down P', 'frames 50', 'up P',
              'screen ../showcase/game_01_sunlit_hollow.png 2',
              'tap SPACE 4', 'frames 40', 'screen ../showcase/game_15_world_status.png 2',
              'tap SPACE 4', 'frames 40', 'screen ../showcase/game_16_cavern_table.png 2'])
    run(emu, ['vz SKINK.VZ', 'frames 120', 'tap T 6', 'frames 40'] + ['tap A 3', 'frames 6'] * 4 +
        ['screen ../showcase/game_17_time_trials.png 2', 'tap SPACE 4', 'until $%04X 600' % sy['play'],
         'bin showcase/replay.bin $7980', 'poke $%04X $80' % sy['replay_ptr'],
         'poke $%04X $79' % (sy['replay_ptr'] + 1), 'poke $%04X 0' % sy['replay_cnt'],
         'frames 420', 'screen ../showcase/game_18_trial_clock.png 2',
         'until $%04X 9000' % sy['trial_won'], 'frames 40', 'screen ../showcase/game_19_new_best.png 2'])
    # the solution, from its first picture
    full = ['vz SKFULL.VZ', 'until $%04X 2000' % sy['draw_frame'], 'poke $%04X 0' % sy['turbo'],
            # a replay leaves the play clock alone: 5609 ticks are 11 min 13 s
            'poke $%04X 11' % (sy['ptime'] + 1), 'poke $%04X 13' % (sy['ptime'] + 2)]
    s, at = list(full), 0
    for name, t in GAME:
        wait(t)
        s.append('screen ../showcase/game_%s.png 2' % name)
    run(emu, s)
    s, at = list(full), 0
    for first, n in SCENES + [ENDING]:
        scene('s%d' % first, first, n)
    run(emu, s)

    frames = [Image.open(os.path.join(TMP, '%s_%03d.png' % (tag, i))).convert('RGB')
              for tag, n in gif for i in range(n)]
    cols = sorted({c for f in frames[::10] for _, c in f.getcolors(4096)})
    pal = Image.new('P', (1, 1))
    pal.putpalette([v for c in cols for v in c] + [0] * (768 - 3 * len(cols)))
    frames = [f.resize((512, 384), Image.NEAREST).quantize(palette=pal, dither=Image.Dither.NONE)
              for f in frames]
    path = os.path.join(OUT, 'showcase.gif')
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=40, loop=0, optimize=False)
    print('%d frames, %d colours, %.1f s, %d KB' % (len(frames), len(cols), len(frames) / 25,
                                                    os.path.getsize(path) // 1024))


main()
