"""soak.py - random keys in every region with a crash check, and no video RAM touched while a picture is drawn"""
import sys, re; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools')); import ube
c = 'crash\nwaits\n'
for k, (r, x, y) in enumerate(((1, 30, 48), (3, 8, 40), (11, 8, 32), (22, 8, 32), (24, 8, 32), (31, 8, 44), (33, 8, 44), (36, 8, 36), (51, 118, 44), (54, 90, 48))):
    c += 'poke rs_room %d\npoke rs_x+1 %d\npoke rs_y+1 %d\npoke rs_state 0\npoke have_grapnel 1\npoke respawn 1\nframes 100\n' % (r, x, y)
    c += 'rand 3000 %d O,P,Q,A,SPACE,RET,SPACE,P,M\nrelease\nframes 100\npeek nfull 1\n' % (k + 1)
o = ube.go(c + 'waits\nscreen build/soak.png\nregs\n')
print('\n'.join(l for l in o.splitlines() if re.search('wait|CRASH|error|nfull', l)))
