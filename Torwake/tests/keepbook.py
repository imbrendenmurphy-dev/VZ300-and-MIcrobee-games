"""KEEPBOOK.BAT: does it carry an old book over, and nothing else, and refuse what does not fit?   py tests/keepbook.py"""
import os, shutil, subprocess
S = 196 * 512; D = 'build/t/keep dir'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D + '/old'); [shutil.copy('release/TORWAKE.' + x, D) for x in ('DAT', 'VZ')]; shutil.copy('release/TORWAKE.DAT', D + '/old'); shutil.copy('KEEPBOOK.BAT', D); P = os.path.abspath
def bat(*a): r = subprocess.run('cmd /s /c ""%s" %s"' % (P(D + '/KEEPBOOK.BAT'), ' '.join('"%s"' % x for x in a)), stdout=-1, stderr=-2, text=True, env=dict(os.environ, NOPAUSE='1')); return r.stdout.strip()
b0 = open(D + '/TORWAKE.DAT', 'rb').read(); same = lambda: open(D + '/TORWAKE.DAT', 'rb').read() == b0; OLD = P(D + '/old/TORWAKE.DAT')
def book():
    V = {v[1]: int(v[0], 16) for v in (l.split() for l in open('build/main.sym')) if len(v) == 2}; q = bytearray(512); q[:8] = b0[S:S + 8]; q[8] = 1; q[9] = 3
    for k, v in (('quest', 2), ('lifemax', 4), ('restx', 0xA4), ('restx+', 1), ('resty', 0x52), ('resty+', 2)): q[10 + V[k.rstrip('+')] + (k[-1] == '+') - V['sv0']] = v
    e, d = 0x17, 0x5A
    for x in q[:510]: e = (x + e) & 255; t = (e + d) & 255; d = (t << 1 | t >> 7) & 255
    q[510] = e; q[511] = d; return q
for a in ((), (OLD,), (P(D + '/TORWAKE.DAT'),), (P('old/v1.0/release/TORWAKE.DAT'),), (P('README.md'),)): print('refuses:', bat(*a), '| unchanged', same())
x = bytearray(b0); x[S + 1024:S + 1536] = book(); open(OLD, 'wb').write(x); print(bat(OLD)); n = open(D + '/TORWAKE.DAT', 'rb').read(); print('only the books changed:', n == bytes(x), '; the old file as it was:', open(OLD, 'rb').read() == bytes(x))
c = ['sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'crash $7800', 'sd ' + D, 'vz %s/TORWAKE.VZ' % D, 'until OV_TITLE 3000', 'frames 60', 'tap SPACE 8', 'frames 60', 'tap A 6', 'frames 12', 'screen build/t/keep0.png', 'tap SPACE 8', 'frames 90', 'peek quest', 'screen build/t/keep.png']
open('build/t/keep.txt', 'w').write('\n'.join(c) + '\n'); o = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/keep.txt'], stdout=-1, stderr=-2, text=True).stdout; print('KEPT' if 'quest' in o and o.split('quest ')[1].split()[1] == '02' else 'BAD ' + o[-300:]); shutil.rmtree(D)
