"""Is the way the sound goes kept when the machine is switched off?  And does a game begun and saved leave it alone?   py tests/kept.py"""
import subprocess, shutil, re, os
d = 'build/t/sd_kept'; shutil.rmtree(d, True); shutil.copytree('release', d, ignore=shutil.ignore_patterns('*.zip')); tap = lambda k: ['down ' + k, 'frames 6', 'up ' + k]
def go(s):
    open('build/t/kept.txt', 'w').write('\n'.join(['sdsave on', 'sdstrict on', 'sdspc 64', 'sdlat 6000 500', 'crash $7800', 'sd ' + d, 'vz %s/HALCYON.VZ' % d] + s + ['peek $7A00 8', 'sdwrites']) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/kept.txt'], stdout=-1, stderr=-2, text=True).stdout
    return int(re.findall(r'7A00:((?: [0-9A-Fa-f]{2})+)', r)[-1].split()[7], 16), r[-300:]
a = go(['frames 300']); b = go(['frames 300'] + tap('SPACE') + ['frames 60'] + tap('S') + ['frames 60'] + tap('2') + ['frames 120']); c = go(['frames 300']); e = go(['frames 300'] + tap('SPACE') + ['frames 60'] + tap('S') + ['frames 60'] + tap('3') + ['frames 120']); f = go(['frames 300'])
print([hex(q[0]) for q in (a, b, c, e, f)], b[1]); shutil.rmtree(d); assert [q[0] for q in (a, b, c, e, f)] == [0x21, 6, 6, 0x27, 0x27]; print('kept')
