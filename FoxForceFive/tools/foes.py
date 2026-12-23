"""The enemy line-up for the storyboard -> concept/panels/foe_*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *; from r3d import rgb; from PIL import Image
for n, m, d, y, s, off in (('starling', STAR, 5.5, 205, 1, 0), ('shrike', SHR, 7.5, 205, 0, 0), ('rook', ROOK, 11, 208, 0, 0), ('heron', LEGS[1], 17, 205, 1, 5.4), ('turret', TUR, 7, 25, 0, 1), ('talon', TAL, 8, 200, 1, 0), ('condor', CON, 165, 215, 0, 0)):
    p = view(s, None, False); c = Cam((0, off + d * .22, -d), look=(0, off, 0), cy=32); stars(p, c, 'W' if s else 'YG', .5); draw(p, c, m, R=rot(y), swap=S if s else None, amb=.3); Image.fromarray(rgb(p.a, p.css, 1)).save('concept/panels/foe_%s.png' % n)
