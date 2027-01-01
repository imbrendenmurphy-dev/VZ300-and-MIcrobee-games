"""One button at a time: does jump only jump, and fire only fire?  Joystick and keys, on each kind of joystick interface.   py tests/buttons.py"""
import sys, os, subprocess; sys.path.insert(0, 'tests')
if len(sys.argv) < 2:
    from concurrent.futures import ThreadPoolExecutor
    T = [(i, k) for i in ('split', 'cross') for k in ('J1ARM', 'J1FIRE', 'SPACE', 'S')] + [('noise', 'SPACE'), ('noise', 'S'), ('off', 'SPACE'), ('off', 'S')]
    with ThreadPoolExecutor(6) as ex: r = [o.stdout.strip() for o in ex.map(lambda t: subprocess.run([sys.executable, 'tests/buttons.py', *t], stdout=-1, stderr=-2, text=True), T)]
    print('\n'.join(r)); print('ALL RIGHT' if all(q.endswith(' ok') for q in r) else 'NOT RIGHT'); sys.exit()
from ride import *
i, k = sys.argv[1:]; z = VZ(['sdspc 64', 'sdlat 6000 500', 'joyif ' + i], 'b_%s_%s' % (i, k)); d = z.begin((1, *REG[1].cradles[0]), 0, 7); z('frames 40'); held = shot = 0; y0 = z.on()['hy']; top = y0
n = SYM['SSIZE'] if 'SSIZE' in SYM else 8; z('down ' + k)
for q in range(16):
    z('frames 2'); held |= z.peek('held')[0]; shot |= any(z.peek('shots', 4 * n)[0::n]); y = z.peek('hy', 2); top = min(top, y[0] | y[1] << 8)
z('up ' + k); jump = k in ('J1ARM', 'SPACE'); fires, jumps = bool(held & 16), bool(held & 32)
print('joyif %-6s %-7s fire bit %d, jump bit %d, shot seen %d, rose %2d rows; errors %d %s' % (i, k, fires, jumps, shot, y0 - top, z.peek('errors')[0], 'ok' if (fires, jumps, bool(shot), y0 - top > 4) == (not jump, jump, not jump, jump) else 'WRONG')); z.p.kill()
