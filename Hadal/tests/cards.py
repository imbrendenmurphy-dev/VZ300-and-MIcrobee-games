"""Pictures in 200 fields at the title and in flight (100 is all there can be), for cards of several speeds."""
import subprocess, os, sys, re
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def one(a):
    spi, lat, gap = a; f = 'build/t/cd_%d_%d_%d.txt' % a; open(f, 'w').write('\n'.join(['sdsave off', 'sdstrict on', 'sdspc 64', 'sdlat %d %d' % (lat, gap), 'sdspi %d' % spi, 'sd release', 'sym build/main.sym', 'vz release/HADAL.VZ', 'until reel.shown 9000', 'frames 200', 'peek cu 2', 'peek ru 2', 'frames 200', 'peek cu 2', 'peek ru 2', 'peek rlate 1', 'poke reach 6', 'poke mile0 2', 'frames 30', 'tap SPACE 4', 'frames 200', 'peek cu 2', 'frames 200', 'peek cu 2', 'peek rmode 1']) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; c = [int(q[3:], 16) << 8 | int(q[:2], 16) for q in re.findall(r'(?m)^cu \w+: (\w\w \w\w)', o)]; r = [int(q[3:], 16) << 8 | int(q[:2], 16) for q in re.findall(r'(?m)^ru \w+: (\w\w \w\w)', o)]; return 'port %2d T, answer %5d T, between %4d T: loop %s, title %s, flight %d' % (*a, re.findall(r'rmode \w+: (\w+)', o)[0], '%d with recorded sound, %s left out (67 is all)' % (r[1] - r[0], re.findall(r'rlate \w+: (\w+)', o)[0]) if r[1] != r[0] else c[1] - c[0], c[3] - c[2])
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex: print('\n'.join(ex.map(one, [(s, l, g) for s in (13, 14, 20) for l, g in ((0, 0), (6000, 500), (12000, 900), (30000, 1500))])))
