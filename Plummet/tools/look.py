"""A sheet of a section's pictures.   SECTION=n py tools/look.py OUT.png [phase]"""
import sys; sys.path.insert(0,'tools')
from course import *; from PIL import Image
ph = int(sys.argv[2]) if len(sys.argv)>2 else 3; n = 16 if not TITLE else 4; S = Image.new('RGB',(4*260,(n//4)*172))
for k in range(n): S.paste(pil(render(int((NCAM-1)*k/(n-1)) if not TITLE else 0, (ph+k)%16 if not TITLE else k*4)),(k%4*260,k//4*172))
S.save(sys.argv[1]); print(SEC, NCAM)
