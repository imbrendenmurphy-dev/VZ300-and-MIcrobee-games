"""py tests/sheet.py OUT.png COLUMNS PICTURE ...   one sheet of pictures, 2x"""
import sys
from PIL import Image
p = [Image.open(f).convert('RGB') for f in sys.argv[3:]]; n = int(sys.argv[2]); w, h = p[0].size; k = 2 if w < 300 else 1
s = Image.new('RGB', (n * (w * k + 6), -(-len(p) // n) * (h * k + 6)))
for i, q in enumerate(p): s.paste(q.resize((w * k, h * k), 0), (i % n * (w * k + 6), i // n * (h * k + 6)))
s.save(sys.argv[1])
