"""py tools/sheet.py out.png columns shot.png ..."""
import sys; from PIL import Image
l = [Image.open(f).convert('RGB') for f in sys.argv[3:]]; n = int(sys.argv[2]); w, h = l[0].size; o = Image.new('RGB', (n * (w + 6) - 6, -(-len(l) // n) * (h + 6) - 6))
for i, a in enumerate(l): o.paste(a, (i % n * (w + 6), i // n * (h + 6)))
o.save(sys.argv[1])
