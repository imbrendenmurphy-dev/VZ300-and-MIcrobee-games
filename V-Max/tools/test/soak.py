"""py tools/test/soak.py   random keys through every page on several machines, then a launch through the real VZDOS and VZ-DECK."""
import os, random, shutil, subprocess
from boot import BOOT
from concurrent.futures import ThreadPoolExecutor
V = '../../VZonPC/vzemu.exe'
def run(name, lines):
    fn = 'build/soak_%s.txt' % name
    open(fn, 'w').write('\n'.join(lines) + '\n')
    r = subprocess.run([V, fn], capture_output=True, text=True); out = (r.stdout + r.stderr).split('\n')
    return [l.strip() for l in out if l.strip() and not l.startswith(('DOS open', 'loaded', 'SD card:', 'BennVenn', 'until'))]
def soak(a):
    random.seed(a[1])
    name, seed, extra = a
    L = ['sd release', 'sym build/crew.sym', 'sym build/extra.sym', 'sym build/glide.sym', 'sdlat 6000 500', 'sdsave off', *extra, 'crash', 'vz release/VMAX.VZ', *BOOT, 'frames 60', 'tap , 6', 'frames 20']
    for r in range(8):
        L += ['rand 900 %d RETURN,M,COMMA,Q,R,S' % (seed * 20 + r), 'rand 1200 %d RETURN,M,COMMA,Q,W' % (seed * 30 + r), 'rand 900 %d Q,M,COMMA,A,W' % (seed * 50 + r),
              'poke pdist $00', 'poke pdist+1 $3C', 'poke lap 3', 'rand 1500 %d RETURN,Q,COMMA,M' % (seed * 40 + r), 'peek mode', 'peek track', 'peek menu', 'poke pdist $00', 'poke pdist+1 6']
    out = run(name, L + ['peek errors', 'peek rmode', 'peek saveok', 'sdwrites'])
    return '%-10s modes and tracks seen: %s | %s' % (name, ' '.join(l.split()[-1] for l in out if l.startswith(('mode', 'track', 'menu'))), ' | '.join(l for l in out if not l.startswith(('mode', 'track', 'menu', 'VMAXREC'))) + ' | sectors written: ' + ' '.join(sorted(set(l.split('sector ')[1] for l in out if l.startswith('VMAXREC')))))
CASES = [('plain', 1, []), ('slowcard', 2, ['sdlat 20000 1000']), ('vz200', 3, ['machine vz200', 'banks200']), ('pieces', 4, ['sdfrag 80']), ('slowspi', 5, ['sdspi 15']), ('slowestspi', 6, ['sdspi 20']), ('joybus', 7, ['joyif bus']), ('joynoise', 8, ['joyif noise']), ('joyzeros', 9, ['joyif zeros'])]
with ThreadPoolExecutor(6) as ex:
    for s in ex.map(soak, CASES): print(s)

os.makedirs('build/card/VMAX', exist_ok=True)
for f in ('VZDOS.VZ', 'SHELL.VZ'): shutil.copy('../../VZonPC/SD/' + f, 'build/card/')
for f in ['VMAX.VZ', 'VMAXREC.DAT'] + ['VMAX%s.DAT' % i for i in '0123456789ABCDEFP']: shutil.copy('release/' + f, 'build/card/VMAX/')
print('\n'.join(run('vzdos', ['rom auto', 'joyif split', 'sd build/card', 'sym build/crew.sym', 'sym build/extra.sym', 'sym build/glide.sym', 'sdlat 6000 500', 'frames 500', 'tap RETURN 6', 'frames 150', 'tap SPACE 6',
    'frames 60', 'tap RETURN 6', *BOOT, 'crash', 'frames 100', 'wav build/dos.wav', 'frames 200', 'wavend', 'screen build/a0.png 2', 'tap J1RIGHT 6', 'frames 40', 'tap J1FIRE 6', 'frames 60', 'tap J1RIGHT 6', 'frames 40', 'screen build/a6.png 2', 'tap J1FIRE 6', 'frames 60',
    'tap J1FIRE 6', 'frames 300', 'down J1FIRE', 'frames 100', 'down J1ARM', 'frames 100', 'peek turbo', 'up J1ARM', 'screen build/a1.png 2', 'poke pdist $00', 'poke pdist+1 $3C', 'poke lap 3', 'frames 250', 'up J1FIRE', 'frames 200', 'tap J1FIRE 6',
    'frames 200', 'screen build/a2.png 2', 'tap J1FIRE 6', 'frames 80', 'screen build/a3.png 2', 'tap R 6', 'frames 120', 'screen build/a4.png 2', 'tap J1LEFT 6', 'frames 30', 'tap RETURN 6', 'frames 60',
    'screen build/a5.png 2', 'peek mode', 'peek errors'])))
