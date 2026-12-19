"""py render.py [scene ...]  ->  out/<scene>.png (4x6 per pixel = 512x384) and out/<scene>.bin (VZ 2K)."""
import os
import sys
from scenes import SCENES

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'out')
os.makedirs(out, exist_ok=True)

names = sys.argv[1:] or list(SCENES)
for n in names:
    cv = SCENES[n]()
    cv.rgb().save(os.path.join(out, n + '.png'))
    with open(os.path.join(out, n + '.bin'), 'wb') as f:
        f.write(cv.vzbytes())
    print(n)
