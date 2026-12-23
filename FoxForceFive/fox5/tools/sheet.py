"""py tools/sheet.py out.png cols a.png b.png ...   screenshots side by side"""
import sys
from PIL import Image
o, c, *f = sys.argv[1:]; c = int(c); L = [Image.open(x).convert('RGB') for x in f]; w, h = L[0].size; I = Image.new('RGB', (c * (w + 4), -(-len(L) // c) * (h + 4)))
for i, m in enumerate(L): I.paste(m, (i % c * (w + 4), i // c * (h + 4)))
I.save(o)
