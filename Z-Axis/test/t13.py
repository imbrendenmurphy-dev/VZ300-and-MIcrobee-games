"""The flight school and the difficulty ramp.
1. A pilot that uses the keys only flies the flight school at the start of Zone 1:
   it should get through with no ship lost, see all five tips, and gain fuel from the cells.
2. The same autopilot, invulnerable, cruises the Rampart's deck twice: at Zone 1's ease (3)
   and at full strength (ease 0, as the game was): count the shells fired at it."""
import subprocess, re, sys
import os
EMU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'VZonPC', 'vzemu.exe')  # VZonPC beside the game

def start():
    global p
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
    if 'trap' in t.lower():
        print('!!', t)
    return t

def peek(a, n=1):
    t = cmd('peek %s %d' % (a, n))
    m = re.search(r': ([0-9A-F ]+)', t)
    return [int(x, 16) for x in m.group(1).split()]

def peekw(a):
    return int(re.search(r'= (\d+)', cmd('peekw ' + a)).group(1))

held = set()
def keys(want):
    for k in list(held - want):
        cmd('up ' + k)
        held.discard(k)
    for k in want - held:
        cmd('down ' + k)
        held.add(k)

def plan(a):
    """(height, lateral) wanted with the ship at along a, in the flight school"""
    if a < 118:
        return 8, 80
    if a < 150:
        return 3, 80                 # the cells: low, firing
    if a < 232:
        return 15, 80                # over the low wall
    if a < 250:
        return 5, 80                 # through the door
    if a < 300:
        return 2, 80                 # low, in line with the gun: shoot it
    return 2, 104                    # then out of line of anything it sent

def fly(steps, planf, report=None):
    lost = 0
    seen = []
    dead_was = 0
    for step in range(steps):
        sc = peekw('scroll')
        a = sc + 12
        h, lx = planf(a)
        s = peek('s_lx', 1)[0], peek('s_h', 1)[0]
        want = {'SPACE'}
        if s[1] < h:
            want.add('Q')
        elif s[1] > h:
            want.add('A')
        if s[0] < lx - 1:
            want.add('P')
        elif s[0] > lx + 1:
            want.add('O')
        keys(want)
        cmd('frames 1')
        d = peek('s_dead')[0]
        if d and not dead_was:
            lost += 1
            print('  ship lost at along', a, 'h', s[1], 'lx', s[0])
        dead_was = d
        m = peekw('msg_ptr')
        if peek('msg_t')[0] and (not seen or seen[-1] != m):
            seen.append(m)
        if report:
            report(step, a)
    return lost, seen

# ---------------------------------------------------------------- 1. the school
start()
for c in ['sym build/zaxis.sym', 'romtrap', 'vz build/ZAXIS.VZ', 'until title 200', 'frames 30', 'tap SPACE 4',
          'frames 2']:
    cmd(c)
print('ease', peek('ease')[0], 'lives', peek('lives')[0], 'fuel per unit', peek('fuel_rl')[0], 'frames')
tips = {peekw('tips+%d' % (2 * i)): i for i in range(5)}
fuel0 = None
lost, seen = fly(720, plan)
fuel = peek('fuel')[0]
shown = [tips[m] for m in seen if m in tips]
print('school: ships lost', lost, '| tips shown', shown, '| fuel', fuel, 'of 64 | score',
      ''.join('%02X' % b for b in peek('score', 3)), '| along', peekw('scroll') + 12)
ok = lost == 0 and shown == [0, 1, 2, 3, 4]
keys(set())
p.kill()

# ---------------------------------------------------------------- 2. shells, gentle and full strength
def cruise(loop):
    start()
    for c in ['sym build/zaxis.sym', 'romtrap', 'vz build/ZAXIS.VZ', 'until title 200', 'frames 30',
              'poke loop_n %d' % loop, 'tap SPACE 4', 'frames 40', 'poke loop_n %d' % loop,
              'poke checkpoint 64', 'poke checkpoint+1 1', 'poke s_dead 1', 'frames 60', 'poke s_inv 255']:
        cmd(c)
    e = peek('ease')[0]
    fired = [0]
    last = [set()]
    def rep(step, a):
        if step % 100 == 0:
            cmd('poke s_inv 255')
            cmd('poke fuel 64')
        sh = peek('shells', 5 * 8)
        now = set(i for i in range(5) if sh[i * 8 + 3] in (47, 48))
        fired[0] += len(now - last[0])
        last[0] = now
    fly(1600, lambda a: (6 + 6 * ((a // 64) & 1), 40 + 80 * ((a // 128) & 1)), rep)
    p.kill()
    return e, fired[0]

for loop in (0, 1):
    e, n = cruise(loop)
    print('Rampart, 1600 frames from the end of the school, ease %d: %d shells fired' % (e, n))
print('PASS' if ok else 'FAIL')
