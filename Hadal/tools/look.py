"""py tools/look.py MILE out.png film FROM TO STEP [film FROM TO STEP ...]   a look at some pictures of the finished films, with what is solid and where a boss is weak drawn on if SOLID=1"""
import sys, os, numpy as np, stages
from paint import *
a = sys.argv[3:]; f, c = [], []
for k in range(0, len(a), 4):
    for i in range(*(int(v) for v in a[k + 1:k + 4])):
        im, s, cs, b = stages.reel.one(int(sys.argv[1]) - 1, a[k], i); im = im.copy()
        if os.environ.get('SOLID'):
            im[s & ((X + Y) % 2 < 1)] = 3
            if b[0] < 255: im[b[1]:b[3] + 1, [b[0], b[2]]] = 1; im[[b[1], b[3]], b[0]:b[2] + 1] = 1
        f.append(im); c.append(cs)
png(f, c, sys.argv[2], int(os.environ.get('COLS', 6)), 1)
