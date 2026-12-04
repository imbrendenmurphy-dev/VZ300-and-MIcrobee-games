"""prof.py ROOM X Y [keys] - T-states a frame by routine in a room"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools')); import ube
S = ube.syms(); A = lambda n, o=0: '0x%04X' % (S[n] + o)
r, x, y = map(int, sys.argv[1:4]); keys = sys.argv[4:]
print(ube.go('poke %s 1\npoke %s %d\npoke %s 0\npoke %s %d\npoke %s 0\npoke %s %d\npoke %s 0\npoke %s 1\nframes 130\n' % (A('have_lantern'), A('rs_room'), r, A('rs_x'), A('rs_x', 1), x, A('rs_y'), A('rs_y', 1), y, A('rs_state'), A('respawn'))
  + ''.join('down %s\n' % k for k in keys) + 'tmark %s\nprof 1\nframes 100\ntstats\nprofsave build/prof.txt\n' % A('frameno'))[-300:])
print('\n'.join((ube.ROOT / 'build/prof.txt').read_text().splitlines()[:26]))
