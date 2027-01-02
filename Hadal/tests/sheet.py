"""py tests/sheet.py out.png columns a.png b.png ..."""
import sys; from PIL import Image
n = int(sys.argv[2]); a = [Image.open(f).convert('RGB') for f in sys.argv[3:]]; w, h = a[0].size; o = Image.new('RGB', ((w + 4) * n, (h + 4) * -(-len(a) // n)))
for i, q in enumerate(a): o.paste(q, (i % n * (w + 4), i // n * (h + 4)))
o.save(sys.argv[1])
