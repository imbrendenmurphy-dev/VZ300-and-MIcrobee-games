"""compare the playfield in VRAM with tools/world.py's picture, at several points of each zone"""
import sys, subprocess, re, numpy as np
sys.path.insert(0, 'tools')
sys.argv = [sys.argv[0]]
import world
import os
EMU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'VZonPC', 'vzemu.exe')  # VZonPC beside the game
for lv in range(len(world.LEVELS)):
    w = world.LEVELS[lv](); w.draw()
    cmds = ['sym build/zaxis.sym', 'vz build/ZAXIS.VZ', 'frames 60', 'tap SPACE 4', 'frames 40',
            'poke lives 5', 'poke level %d' % lv, 'poke s_dead 1', 'frames 20', 'poke demo 1']
    for i in range(5):
        cmds += ['frames 297', 'poke demo_ptr 0', 'poke demo_ptr+1 0', 'until render 10', 'until hud_draw 10',
                 'peekw scroll', 'peek cam_x', 'dumpvram test/v%d.bin' % i]
    out = subprocess.run([EMU, '-e', '; '.join(cmds)], capture_output=True, text=True)
    txt = out.stdout + out.stderr
    sc = [int(x) for x in re.findall(r'scroll = (\d+)', txt)]
    cams = [int(x, 16) for x in re.findall(r'cam_x [0-9A-F]{4}: ([0-9A-F]{2})', txt)]
    res = []
    for i in range(5):
        v = np.fromfile('test/v%d.bin' % i, dtype=np.uint8)[:2048].reshape(64, 32)
        px = np.stack([(v >> 6) & 3, (v >> 4) & 3, (v >> 2) & 3, v & 3], axis=2).reshape(64, 128)
        img = world.screen_at(w.P, sc[i], cams[i])
        d = (px[8:] != img[8:]).sum()
        res.append('%d@%d/%d:%d' % (i, sc[i], cams[i], d))
    print('zone', lv + 1, ' '.join(res))
