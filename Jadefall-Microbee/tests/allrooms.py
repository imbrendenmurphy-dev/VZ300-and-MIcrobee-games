"""allrooms.py - start in every room (through the game's own respawn), let it run, take a
picture, measure frames a second, and watch for a crash.  -> build/rooms_N.png, a table"""
import sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import ube, rooms
from PIL import Image
S = ube.syms(); A = lambda n, o=0: '0x%04X' % (S[n] + o)
R = [r for p in sorted((ube.ROOT / 'data/world').glob('*.txt')) for r in rooms.parse(p)['rooms']]


def spot(r):
    """somewhere to stand: near a side Kit comes in by"""
    for x in list(range(1, 31)):
        for y in range(3, 14):
            c = r.map
            if c[y][x] in '#=C' and all(c[y - k][x] in '.TFo' for k in (1, 2, 3)): return x * 4 + 2, y * 4
    return 64, 40


c = 'poke %s 1\n' % A('have_lantern') if 'lit' in sys.argv else ''
for r in R:
    x, y = spot(r)
    c += 'poke %s %d\npoke %s 0\npoke %s %d\npoke %s 0\npoke %s %d\npoke %s 0\npoke %s 1\nframes 130\n' % (
        A('rs_room'), r.id, A('rs_x'), A('rs_x', 1), x, A('rs_y'), A('rs_y', 1), y, A('rs_state'), A('respawn'))
    c += 'tmark %s\nframes 200\ntstats\npeek %s 1\nscreen build/r%02d.png 1 colour native picture\n' % (A('frameno'), A('cur_room'), r.id)
o = ube.go(c); (ube.ROOT / 'build/allrooms.txt').write_text(o)
got = [int(v, 16) for v in re.findall(r'block 2 %s: ([0-9A-F]{2})\n' % A('cur_room')[2:], o)]
assert len(got) == len(R), len(got)
print([r.id for r, g in zip(R, got) if r.id != g] or 'every room was entered')
print('\n'.join(l for l in o.splitlines() if 'crash' in l.lower() or 'fps' in l.lower())[:6000])
ims = [Image.open(ube.ROOT / ('build/r%02d.png' % r.id)) for r in R]; w, h = ims[0].size
for s in range(0, len(ims), 9):
    sh = Image.new('RGB', (3 * w, 3 * h))
    for k, i in enumerate(ims[s:s + 9]): sh.paste(i, (k % 3 * w, k // 3 * h))
    sh.save(ube.ROOT / ('build/rooms_%d.png' % (s // 9)))
print(w, h)
