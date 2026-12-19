"""py sheet.py -> out/sheet.png: every scene's PNG in a grid."""
import os, glob
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__))
import sys
names=sys.argv[1:]
files=[os.path.join(here,'out',n+'.png') for n in names] if names else sorted(glob.glob(os.path.join(here,'out','*.png')))
files=[f for f in files if not f.endswith('sheet.png')]
ims=[Image.open(f) for f in files]
cols=2; rows=(len(ims)+1)//2
sh=Image.new('RGB',(cols*520,rows*392),(20,20,20))
for i,im in enumerate(ims): sh.paste(im,((i%cols)*520+4,(i//cols)*392+4))
sh.save(os.path.join(here,'out','sheet.png'))
