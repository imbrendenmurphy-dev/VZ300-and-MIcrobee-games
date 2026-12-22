"""sheet.py out.png cols a.png b.png ...: a contact sheet"""
import sys
from PIL import Image
o, c, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
I = [Image.open(x).convert('RGB') for x in f]
w, h = I[0].size
S = Image.new('RGB', (w * c + 4 * (c - 1), (h + 4) * ((len(I) + c - 1) // c)))
for i, m in enumerate(I): S.paste(m, ((i % c) * (w + 4), (i // c) * (h + 4)))
S.save(o)
