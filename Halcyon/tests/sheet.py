"""Pictures side by side.   py tests/sheet.py out.png in.png ..."""
import sys
from PIL import Image
f = [Image.open(p).convert('RGB') for p in sys.argv[2:]]; w, h = f[0].size; n = min(3, len(f)); o = Image.new('RGB', (n * (w + 6), -(-len(f) // n) * (h + 6)))
for i, p in enumerate(f): o.paste(p, (i % n * (w + 6), i // n * (h + 6)))
o.save(sys.argv[1])
