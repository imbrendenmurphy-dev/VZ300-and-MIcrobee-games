"""py tools/grid.py out.png cols a.png b.png ...: pictures side by side"""
import sys; from PIL import Image
f = sys.argv[3:]; c = int(sys.argv[2]); i = [Image.open(x).convert('RGB') for x in f]; w, h = i[0].size; s = Image.new('RGB', (c * (w + 6), -(-len(i) // c) * (h + 6)))
for k, x in enumerate(i): s.paste(x, (k % c * (w + 6), k // c * (h + 6)))
s.save(sys.argv[1])
