"""Frames a second over the five attract demos (the same play every time), in
uBonPC, and that each ends as it should.  py tools/ubbench.py [DISK SYMDIR]"""
import os, re, subprocess, sys, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
if len(sys.argv) > 2:
    os.environ['BIXDISK'], os.environ['BIXSYM'] = sys.argv[1], sys.argv[2]
import demo
import demosearch as D

END = [(777, 3, 9), (821, 3, 15), (866, 3, 31), (840, 3, 9), (955, 3, 18)]     # x, health, stars


def go(k):
    st, seq = demo.DEMOS[k]
    c = D.start(st, seq) + ['until $%04X 900' % D.sym['e_frame'], 'fields 12', 'tmark $%04X' % D.sym['curlist'], 'field',
                            'untilmem $%04X 165 3000' % D.sym['nmend'], 'field', 'tstats'] + D.peeks()
    f = D.WORK
    f.mkdir(parents=True, exist_ok=True)
    f = f / ('bench%d.txt' % k)
    f.write_text('\n'.join(['disk ' + D.DISK, 'typeat A> BIX' + chr(92) + 'r', 'seconds 50'] + c) + '\n')
    o = subprocess.run([D.EMU, str(f)], cwd=D.ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
    F = [int(m) for m in re.findall(r'^field (\d+),', o, re.M)]
    n = int(re.search(r'\((\d+) frames\)', o).group(1))
    h = re.search(r'fields per frame:(.*)\(', o).group(1).split()
    return n, F[1] - F[0], ' '.join(h), D.parse(o)[-1]


if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex:
        R = list(ex.map(go, range(5)))
    for k, (n, f, h, r) in enumerate(R):
        print('%d-1: %.1f fps   %s%s' % (k + 1, 50.08 * n / f, h, '' if (r['x'], r['hp'], r['stars']) == END[k] else '   ENDS WRONG %s' % r))
    print('all: %.2f fps' % (50.08 * sum(r[0] for r in R) / sum(r[1] for r in R)))
