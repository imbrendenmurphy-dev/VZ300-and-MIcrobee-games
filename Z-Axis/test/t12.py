"""Zone 5: fly to the Heart and fight it with a bot that follows its glow.
vzemu -i: read the Heart's place, put the ship in line, fire; report the fight."""
import subprocess, re, sys
import os
EMU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'VZonPC', 'vzemu.exe')  # VZonPC beside the game
p = subprocess.Popen([EMU, '-i'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, bufsize=1)

def cmd(c):
    p.stdin.write(c + '\n')
    p.stdin.flush()
    out = []
    while True:
        l = p.stdout.readline()
        if not l or l.strip() == '.':
            break
        out.append(l)
    t = ''.join(out)
    if 'trap' in t.lower() or 'crash' in t.lower():
        print('!!', t)
    return t

def peek(a, n=1):
    t = cmd('peek %s %d' % (a, n))
    m = re.search(r': ([0-9A-F ]+)', t)
    return [int(x, 16) for x in m.group(1).split()]

def peekw(a):
    return int(re.search(r'= (\d+)', cmd('peekw ' + a)).group(1))

inv = '--inv' in sys.argv
cp = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1204
for c in ['sym build/zaxis.sym', 'romtrap', 'vz build/ZAXIS.VZ', 'frames 60', 'tap SPACE 4', 'frames 40',
          'poke lives 9', 'poke level 4', 'poke checkpoint %d' % (cp & 255), 'poke checkpoint+1 %d' % (cp >> 8),
          'poke s_dead 1', 'frames 120']:
    cmd(c)
print('level', peek('level')[0], 'scroll', peekw('scroll'))
cmd('down SPACE')
shot = 0
for step in range(1400):
    o = peek('objs', 224)
    heart = None
    plates = []
    for k in range(14):
        q = o[k * 16:(k + 1) * 16]
        if q[0] == 22:
            heart = q
        if q[0] == 23:
            plates.append(q)
    sc = peekw('scroll')
    if heart:
        cmd('poke s_lx %d' % heart[4])
        cmd('poke s_h %d' % min(heart[5] + 4, 26))
    else:
        cmd('poke s_lx 80')
        cmd('poke s_h 14')
    cmd('poke fuel 60')
    if inv:
        cmd('poke s_inv 200')
    cmd('frames 2')
    if step % 50 == 0 or (heart is None and step % 10 == 0 and sc > 1300):
        lv = peek('lives')[0]
        print(step, 'scroll', sc, 'lives', lv, 'level', peek('level')[0], 'boss', peek('boss')[0],
              'heart' if heart else '-', heart and 'lx%d h%d hp%d st%d t%d a%d' % (heart[4], heart[5], heart[8], heart[1], heart[6], heart[2] + 256 * heart[3]),
              ' '.join('p%d:a%d lx%d st%d' % (q[10], q[2] + 256 * q[3], q[4], q[1]) for q in plates))
    if step in (200, 260, 320):
        cmd('screen test/heart_%d.png 2' % step)
    if peek('level')[0] == 0 and step > 50:
        print('next level at step', step, 'loop', peek('loop_n')[0], 'msg on')
        cmd('frames 120')
        cmd('screen test/heart_won.png 2')
        break
cmd('up SPACE')
cmd('quit')
