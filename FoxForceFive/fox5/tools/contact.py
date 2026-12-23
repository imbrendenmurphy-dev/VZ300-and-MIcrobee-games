"""py game/tools/contact.py out.png columns shot.png ...   several screenshots on one sheet"""
import sys
from PIL import Image
I = [Image.open(f).convert('RGB') for f in sys.argv[3:]]; c = int(sys.argv[2]); w, h = max(i.width for i in I) + 4, max(i.height for i in I) + 4; S = Image.new('RGB', (c * w, -(-len(I) // c) * h))
for k, i in enumerate(I): S.paste(i, (k % c * w, k // c * h))
S.save(sys.argv[1])
