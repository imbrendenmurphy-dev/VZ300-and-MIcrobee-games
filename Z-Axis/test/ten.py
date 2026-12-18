"""watch the new enemies: types and states in the object slots over time"""
import subprocess, re, sys
import os
EMU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'VZonPC', 'vzemu.exe')  # VZonPC beside the game
NAMES = {1:'gun',2:'fuel',3:'dish',4:'silo',5:'fighter',6:'zap',7:'warden',8:'mine',9:'sat',10:'boom',13:'tank',14:'hunter',15:'vent',16:'orb',17:'cannon',18:'pzap',19:'sweep',20:'layer',21:'beacon'}
def run(level, cp, lx, h, steps, every, inv=True, label=''):
    c = ['sym build/zaxis.sym', 'romtrap', 'vz build/ZAXIS.VZ', 'frames 60', 'tap SPACE 4', 'frames 40',
         'poke lives 9', 'poke level %d' % level, 'poke checkpoint %d' % (cp & 255), 'poke checkpoint+1 %d' % (cp >> 8),
         'poke s_dead 1', 'frames 120']
    for i in range(steps):
        c += ['poke s_lx %d' % lx, 'poke s_h %d' % h, 'poke fuel 60']
        if inv:
            c += ['poke s_inv 200']
        c += ['frames %d' % every, 'peekw scroll', 'peek lives', 'peek objs 224']
        if i == steps // 2:
            c += ['screen test/en_%s.png 2' % label]
    out = subprocess.run([EMU, '-e', '; '.join(c)], capture_output=True, text=True)
    t = out.stdout + out.stderr
    sc = re.findall(r'scroll = (\d+)', t)
    lv = re.findall(r'lives [0-9A-F]+: ([0-9A-F]+)', t)
    ob = re.findall(r'objs [0-9A-F]+: ([0-9A-F ]+)', t)
    print('==', label, 'trap' if 'ROM' in t and 'trap' in t.lower() else '')
    for s_, l_, o in zip(sc, lv, ob):
        b = [int(x, 16) for x in o.split()]
        objs = []
        for k in range(14):
            q = b[k * 16:(k + 1) * 16]
            if q[0]:
                objs.append('%s@%d lx%d h%d st%d d%d hp%d' % (NAMES.get(q[0], q[0]), q[2] + 256 * q[3], q[4], q[5], q[1], q[9], q[8]))
        print(s_, 'lives', int(l_, 16), '|', '; '.join(o_ for o_ in objs if not o_.startswith(('beacon', 'fuel', 'gun', 'dish'))))
lab = sys.argv[1] if len(sys.argv) > 1 else 'all'
if lab in ('hunt', 'all'):
    run(0, 1328, 80, 12, 8, 12, inv=False, label='hunt')
if lab in ('layer', 'all'):
    run(0, 1398, 80, 20, 10, 16, label='layer')
if lab in ('tank', 'all'):
    run(0, 648, 80, 20, 6, 10, label='tank')
if lab in ('vent', 'all'):
    run(2, 400, 80, 4, 24, 4, inv=False, label='vent')
if lab in ('pzap', 'all'):
    run(3, 880, 80, 20, 8, 12, label='pzap')
if lab in ('orb', 'all'):
    run(1, 680, 80, 20, 6, 10, label='orb')
