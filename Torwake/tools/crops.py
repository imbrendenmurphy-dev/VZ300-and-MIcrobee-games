"""py tools/crops.py out.png age x,y x,y ...: the land as the screen shows it, x, y in the middle"""
import sys, numpy as np; sys.path.insert(0, 'tools'); from PIL import Image
import importlib.util; PAL = [np.array([[27, 203, 24], [238, 236, 82], [42, 38, 204], [190, 28, 20]], np.uint8), np.array([[240, 240, 230], [30, 200, 170], [205, 50, 200], [235, 110, 25]], np.uint8)]
z = np.load('build/land.npz')['img']; n = len(sys.argv) - 3; S = Image.new('RGB', (4 * 390, -(-n // 4) * 258))
for k, a in enumerate(sys.argv[3:]):
    q = a.split(','); g = int(q[2]) if len(q) > 2 else int(sys.argv[2]); x, y = max(0, int(q[0]) - 64), max(0, int(q[1]) - 32); S.paste(Image.fromarray(PAL[g][z[g][y:y + 56, x:x + 128]]).resize((384, 252), 0), (k % 4 * 390, k // 4 * 258))
S.save(sys.argv[1])
