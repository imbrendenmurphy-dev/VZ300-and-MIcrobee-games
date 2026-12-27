"""The four paintings of places where something moves, side by side -> build/t/living.png   py tests/living.py"""
import numpy as np, sys, os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import paint as P; from PIL import Image
I = np.load('build/land.npz'); I = [I['img5_0'], I['img5_1']]; L = [(250, 24), (560, 24), (840, 150), (330, 190), (60, 170), (0, 290)]; o = Image.new('RGB', (4 * 390, len(L) * 256))
for j, (x, y) in enumerate(L):
    for k in range(4): o.paste(Image.fromarray(P.PAL[0][I[0][k][y:y + 84, x:x + 192]]).resize((384, 252), 0), (k * 390, j * 256))
o.save('build/t/living.png')
