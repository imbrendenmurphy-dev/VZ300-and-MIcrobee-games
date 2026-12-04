"""shots.py - the pictures in screenshots/"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools')); import ube
from PIL import Image
def at(r, x, y): return 'poke rs_room %d\npoke rs_x+1 %d\npoke rs_y+1 %d\npoke rs_state 0\npoke respawn 1\nframes 220\n' % (r, x, y)
def sh(n, v='colour'): return 'screen screenshots/%s.png 1 %s picture\n' % (n, v)
(ube.ROOT / 'screenshots').mkdir(exist_ok=True)
c = sh('title') + ube.NEW + 'poke have_lantern 1\npoke have_grapnel 1\npoke stones 2\npoke treasures 5\n'
c += at(1, 30, 48) + 'down P\nframes 14\n' + sh('landing') + 'up P\n'
c += at(3, 44, 40) + 'down P\ntap SPACE 12\nframes 12\nframes 40\n' + sh('crossing') + sh('crossing_mono', 'mono') + 'up P\n'
c += at(5, 8, 40) + 'down P\nframes 10\n' + sh('thunder_falls') + 'up P\n'
c += at(11, 8, 32) + sh('high_nest') + at(25, 8, 32) + sh('crystal_grotto')
c += at(33, 24, 44) + 'down P\ndown SPACE\nframes 12\nup SPACE\nframes 24\n' + sh('drowned_steps') + 'up P\n'
c += at(36, 8, 36) + sh('jade_sun') + at(51, 118, 44) + sh('ore_shaft')
c += 'tap RETURN 4\nframes 20\n' + ''.join('poke visited+%d 255\n' % k for k in range(8)) + 'tap W 5\nframes 60\n' + sh('map') + 'tap SPACE 4\nframes 60\ntap RETURN 4\nframes 20\ntap X 5\nframes 120\npoke attract_n 3\nframes 1200\n' + sh('cast')
print(ube.run(ube.boot() + c)[-160:])
names = ['landing', 'crossing', 'thunder_falls', 'high_nest', 'crystal_grotto', 'drowned_steps', 'jade_sun', 'ore_shaft', 'cast']
ims = [Image.open(ube.ROOT / ('screenshots/%s.png' % n)).convert('RGB') for n in names]; w, h = ims[0].size
s = Image.new('RGB', (w * 3 + 16, h * 3 + 16), (24, 24, 32))
for k, i in enumerate(ims): s.paste(i, (k % 3 * (w + 8), k // 3 * (h + 8)))
s.save(ube.ROOT / 'screenshots/contact_sheet.png'); print(s.size)
