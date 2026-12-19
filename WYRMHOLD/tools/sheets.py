"""py tools/sheets.py [scene words]   contact sheets of clips (every 3rd picture) in build/sheets"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film

out = os.path.join(HERE, '..', 'build', 'sheets'); os.makedirs(out, exist_ok=True)
pal = np.array([(0x30, 0xD2, 0x00), (0xC1, 0xE5, 0x00), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)], np.uint8)
step = 3
for c in film.make(sys.argv[1:] or None):
    if c.share:
        continue
    ims = []
    for f in c.frames[::step]:
        b = np.frombuffer(f, np.uint8).reshape(64, 32)
        px = np.stack([(b >> 6) & 3, (b >> 4) & 3, (b >> 2) & 3, b & 3], -1).reshape(64, 128)
        ims.append(Image.fromarray(pal[px].repeat(3, 0).repeat(2, 1)))
    cols = 8; rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (cols * 260, rows * 196), (20, 20, 20))
    for j, im in enumerate(ims): sh.paste(im, ((j % cols) * 260, (j // cols) * 196))
    sh.save(os.path.join(out, c.name + '.png'))
