#!/usr/bin/env python3
"""Pre-renders V-MAX's circuits (tools/tracks.py lists them).  GW_TRACK in the environment picks one, from 0.
py render_game.py --film out.bin       the whole lap
py render_game.py --preview out.png    a contact sheet (FROM, TO: pictures)
py render_game.py --map out.png        the plan and the heights
A picture is 2048 bytes: 16 strips of 2 bytes x 64 rows (virtual rows 8..71). The last row of the strips holds
32 bytes of race data instead of picture (the program copies row 70 over it):
  0-9    screen x of the road's middle, from the centre, at 10 distances ahead of the ship (signed)
  10-19  screen row of the road there
  20-21  bit k set = the road at distance k can be seen
  22     bend, -16..16    23  boost pad under the ship: 0 none, 1 left, 2 middle, 3 right    24  1 in a tunnel, 2 under a gantry
  25     recharge lane under the ship, as 23
  26-30  how far the road is turned about its middle at those distances, seen from the ship: 4 bits each (the first
         in the low half), signed, 11.25 degrees a step, + = its right side up"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tracks

D = 1.6                       # metres a picture
W, H, SS = 128, 64, 3
ROW0 = 8                      # virtual row of the first stored row
HORIZON = 27                  # virtual row of the horizon on the flat
FX = 78.0; FY = FX * 2 / 3    # VZ pixels are 2 wide x 3 high
CAMH = 3.4; NEAR = 0.6; FAR = 330.0
G, Y, B, R = 0, 1, 2, 3        # colour set 0: green, yellow, blue, red
BU, CY, MG, OR = 0, 1, 2, 3    # colour set 1: buff, cyan, magenta, orange
TRACK = int(os.environ.get('GW_TRACK', '0'))
SPEC = tracks.T[TRACK]; COLOURS = SPEC['colours']; N = SPEC['n']; LAP = N * D

# ---------------------------------------------------------------- materials: (colour a, colour b, b's share in 16ths)
MAT = []
def mat(a, b=0, n=0, w=1.0):
    MAT.append((a, b, n, w)); return len(MAT) - 1
SKY = [mat(B, R, n) for n in (0, 1, 2, 4, 6, 9)]
HILL = mat(B, B, 0); GROUND = [mat(B, G, 3), mat(B, G, 6)]
ROAD = [mat(G, G, 0), mat(G, B, 2)]; JOINT = mat(B, G, 4, 1.6); PAD = mat(R, R, 0, 1.3); CHK = [mat(Y, Y, 0), mat(B, B, 0)]
LINE = mat(Y, Y, 0, 1.8); DASH = mat(Y, Y, 0, 1.8)
RAIL = [mat(Y, Y, 0, 1.6), mat(R, R, 0, 1.6)]
WALL = mat(R, R, 0); SKIRT = mat(B, R, 5)
BLD_A = mat(R, R, 0); BLD_B = mat(R, B, 7); WIN = mat(Y, R, 4, 1.2)
TW = [mat(B, R, 8), mat(B, R, 5)]; TC = [mat(B, R, 2), mat(B, B, 0)]; LAMP = mat(Y, Y, 0, 2.2)
ARCH = mat(Y, Y, 0, 1.3); ARCH2 = mat(R, R, 0, 1.3)
UPS = (14, 10, 7, 4, 2)         # rows above the horizon where each sky band starts
SUN = None                      # (heading, rows up, radius), material
GM = {}                         # the ground map's materials
if TRACK == 1:      # ---- canyon: cyan sky, orange rock with magenta shade, buff road
    SKY = [mat(CY, BU, n) for n in (0, 1, 3, 5, 8, 11)]; SUN = (1.2, 12, 5, mat(BU, BU, 0, 1.3))
    HILL = mat(MG, OR, 8); GROUND = [mat(OR, OR, 0), mat(OR, MG, 3)]
    ROAD = [mat(BU, BU, 0), mat(BU, MG, 2)]; JOINT = mat(MG, BU, 5, 1.6); PAD = mat(MG, MG, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(CY, CY, 0, 1.8); DASH = mat(OR, OR, 0, 1.8)
    RAIL = [mat(CY, CY, 0, 1.6), mat(MG, MG, 0, 1.6)]
    WALL = mat(MG, MG, 0); SKIRT = mat(OR, MG, 8)
    ROCK = [mat(OR, OR, 0), mat(OR, MG, 4), mat(OR, MG, 8), mat(MG, OR, 4), mat(MG, MG, 0, 1.2)]
    TW = [mat(MG, OR, 7), mat(MG, OR, 4)]; TC = [mat(MG, OR, 2), mat(MG, MG, 0)]; LAMP = mat(BU, BU, 0, 2.2)
    ARCH = mat(OR, OR, 0, 1.3); ARCH2 = mat(CY, CY, 0, 1.3)
    GM = {'crack': mat(OR, MG, 6), 'river': mat(CY, CY, 0), 'sand': mat(OR, BU, 4)}
if TRACK == 2:      # ---- coast: a red and yellow sunset over a blue sea
    SKY = [mat(R, R, 0), mat(R, Y, 2), mat(R, Y, 4), mat(R, Y, 7), mat(Y, R, 6), mat(Y, R, 3)]; UPS = (16, 13, 10, 6, 3)
    SUN = (4.0, 6, 6, mat(Y, Y, 0, 1.3))
    HILL = mat(B, R, 6); GROUND = [mat(B, B, 0), mat(B, G, 3)]
    ROAD = [mat(G, G, 0), mat(G, B, 2)]; JOINT = mat(B, G, 4, 1.6); PAD = mat(R, R, 0, 1.3); CHK = [mat(Y, Y, 0), mat(B, B, 0)]
    LINE = mat(Y, Y, 0, 1.8); RAIL = [mat(Y, Y, 0, 1.6), mat(B, B, 0, 1.6)]
    WALL = mat(B, B, 0); SKIRT = mat(Y, R, 5)
    ROCK = [mat(R, R, 0), mat(R, B, 6), mat(B, R, 5), mat(B, B, 0), mat(B, B, 0)]
    TW = [mat(R, B, 8), mat(B, R, 5)]; TC = [mat(B, R, 3), mat(B, B, 0)]
    GM = {'sand': mat(Y, Y, 0), 'dune': mat(Y, G, 5), 'grass': mat(G, B, 4), 'wood': mat(B, G, 6), 'glint': mat(B, Y, 4), 'surf': mat(B, G, 6)}
if TRACK == 3:      # ---- polar night: magenta sky, buff snow, cyan ice road
    SKY = [mat(MG, MG, 0)] * 4 + [mat(MG, CY, 2), mat(MG, CY, 5)]
    HILL = mat(BU, CY, 4); GROUND = [mat(BU, BU, 0), mat(BU, CY, 3)]
    ROAD = [mat(CY, CY, 0), mat(CY, MG, 2)]; JOINT = mat(BU, CY, 5, 1.6); PAD = mat(MG, MG, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(BU, BU, 0, 1.8); DASH = mat(BU, BU, 0, 1.8)
    RAIL = [mat(OR, OR, 0, 1.6), mat(BU, BU, 0, 1.6)]
    WALL = mat(MG, MG, 0); SKIRT = mat(MG, BU, 6)
    ROCK = [mat(BU, BU, 0), mat(BU, CY, 5), mat(CY, BU, 4), mat(CY, MG, 5), mat(MG, MG, 0, 1.1)]
    TW = [mat(CY, BU, 6), mat(CY, MG, 4)]; TC = [mat(CY, MG, 7), mat(MG, CY, 4)]; LAMP = mat(OR, OR, 0, 2.2)
    ARCH = mat(OR, OR, 0, 1.3); ARCH2 = mat(BU, BU, 0, 1.3)
    GM = {'lake': mat(CY, BU, 5), 'drift': mat(BU, CY, 4), 'shade': mat(BU, MG, 2)}
    AURORA = [mat(CY, MG, 8), mat(MG, CY, 5)]; STAR = mat(BU, BU, 0, 4)
if TRACK == 4:      # ---- harbour at night: moonlit water, quays, red and yellow steel
    SKY = [mat(B, B, 0)] * 3 + [mat(B, R, 2), mat(B, R, 4), mat(B, R, 7)]; UPS = (16, 12, 8, 5, 2); SUN = (.5, 15, 5, mat(Y, Y, 0, 1.3))
    STAR = mat(Y, Y, 0, 4); HILL = mat(R, B, 6); GROUND = [mat(B, B, 0), mat(B, G, 4)]
    TW = [mat(B, G, 7), mat(B, G, 4)]; TC = [mat(B, G, 2), mat(B, B, 0)]
    GM = {'quay': mat(B, R, 5), 'slab': mat(B, R, 8), 'glint': mat(B, Y, 4), 'swell': mat(B, G, 3)}
    BOX = [mat(R, R, 0), mat(Y, Y, 0), mat(G, B, 3), mat(R, B, 6), mat(Y, R, 6)]; EDGE = mat(B, B, 0, 1.4); STEEL = [mat(Y, Y, 0, 1.5), mat(R, R, 0, 1.5)]
LANE = [mat(Y, Y, 0, 1.4), mat(B, B, 0, 1.4)]           # the recharge lane's bars
if TRACK == 1: LANE = [mat(CY, CY, 0, 1.4), mat(MG, MG, 0, 1.4)]
if TRACK == 3: LANE = [mat(OR, OR, 0, 1.4), mat(BU, BU, 0, 1.4)]
if TRACK == 5:      # ---- a station in orbit: blue space, stars, a green and yellow world below
    SKY = [mat(B, B, 0)] * 6; STAR = mat(Y, Y, 0, 4); GROUND = [mat(B, B, 0), mat(B, B, 0)]; HILL = mat(B, B, 0)
    PLANET = [mat(G, G, 0), mat(G, Y, 6), mat(Y, G, 5), mat(G, B, 6), mat(B, G, 5), mat(Y, Y, 0)]
    TW = [mat(R, B, 6), mat(B, R, 6)]; TC = [mat(B, R, 3), mat(R, B, 5)]; STEEL = [mat(R, R, 0, 1.2), mat(R, B, 7, 1.2), mat(Y, Y, 0, 1.4), mat(B, G, 6)]
if TRACK == 6:      # ---- jungle: blue sky, green canopy, a yellow stone road
    SKY = [mat(B, B, 0), mat(B, B, 0), mat(B, G, 1), mat(B, G, 3), mat(B, G, 5), mat(B, G, 7)]; UPS = (16, 12, 9, 6, 3); SUN = (2.2, 13, 5, mat(Y, Y, 0, 1.3))
    HILL = mat(G, B, 6); GROUND = [mat(G, G, 0), mat(G, B, 4)]
    ROAD = [mat(Y, Y, 0), mat(Y, R, 2)]; JOINT = mat(Y, R, 6, 1.6); CHK = [mat(R, R, 0), mat(B, B, 0)]
    LINE = mat(B, B, 0, 1.8); DASH = mat(R, R, 0, 1.6); RAIL = [mat(R, R, 0, 1.6), mat(B, B, 0, 1.6)]; WALL = mat(B, B, 0); SKIRT = mat(R, B, 6)
    LANE = [mat(B, B, 0, 1.4), mat(G, G, 0, 1.4)]
    ROCK = [mat(R, B, 3), mat(R, B, 7), mat(B, R, 6), mat(B, R, 3), mat(B, B, 0)]
    TW = [mat(R, B, 7), mat(B, R, 5)]; TC = [mat(B, R, 3), mat(B, B, 0)]; ARCH = mat(R, R, 0, 1.3); ARCH2 = mat(Y, Y, 0, 1.3)
    GM = {'grass': mat(G, B, 3), 'wood': mat(G, B, 7), 'deep': mat(B, G, 6), 'river': mat(B, B, 0), 'clear': mat(G, Y, 5)}
    LEAF = [mat(G, B, 3), mat(G, B, 7), mat(B, G, 5), mat(G, Y, 4)]; STONE = [mat(Y, R, 5), mat(R, Y, 5), mat(R, B, 5), mat(B, R, 4)]
if TRACK == 7:      # ---- a volcano: orange glow, magenta rock, lava
    SKY = [mat(OR, MG, 6), mat(OR, MG, 4), mat(OR, MG, 2), mat(OR, OR, 0), mat(OR, BU, 3), mat(OR, BU, 6)]; UPS = (17, 13, 10, 7, 3); SUN = None
    HILL = mat(MG, MG, 0); GROUND = [mat(MG, MG, 0), mat(MG, OR, 3)]
    ROAD = [mat(BU, BU, 0), mat(BU, CY, 3)]; JOINT = mat(BU, CY, 6, 1.6); PAD = mat(OR, OR, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(CY, CY, 0, 1.8); DASH = mat(CY, CY, 0, 1.8); RAIL = [mat(CY, CY, 0, 1.6), mat(MG, MG, 0, 1.6)]; WALL = mat(OR, OR, 0); SKIRT = mat(MG, OR, 5)
    LANE = [mat(CY, CY, 0, 1.4), mat(MG, MG, 0, 1.4)]
    ROCK = [mat(MG, OR, 3), mat(MG, OR, 6), mat(MG, MG, 0), mat(OR, MG, 6), mat(MG, MG, 0, 1.2)]
    TW = [mat(MG, OR, 7), mat(MG, OR, 4)]; TC = [mat(MG, OR, 2), mat(MG, MG, 0)]; LAMP = mat(BU, BU, 0, 2.2); ARCH = mat(OR, OR, 0, 1.3); ARCH2 = mat(CY, CY, 0, 1.3)
    GM = {'lava': mat(OR, OR, 0, 1.2), 'hot': mat(BU, OR, 4, 1.2), 'crust': mat(OR, MG, 6)}; SMOKE = mat(MG, BU, 5); EMBER = mat(OR, OR, 0, 3)
SPACE = TRACK == 5 or bool(SPEC.get('space'))
if TRACK == 8:      # ---- a ribbon above the clouds: cyan sky, buff clouds, magenta and orange towers
    SKY = [mat(CY, CY, 0), mat(CY, BU, 1), mat(CY, BU, 3), mat(CY, BU, 6), mat(BU, CY, 5), mat(BU, OR, 3)]; UPS = (17, 13, 9, 5, 2); SUN = (2.6, 9, 6, mat(OR, OR, 0, 1.3))
    HILL = mat(BU, MG, 3); GROUND = [mat(BU, CY, 5), mat(BU, BU, 0)]
    ROAD = [mat(BU, BU, 0), mat(BU, MG, 2)]; JOINT = mat(BU, MG, 6, 1.6); PAD = mat(MG, MG, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(OR, OR, 0, 1.8); DASH = mat(OR, OR, 0, 1.8); RAIL = [mat(MG, MG, 0, 1.6), mat(OR, OR, 0, 1.6)]; WALL = mat(MG, MG, 0); SKIRT = mat(MG, OR, 6)
    LANE = [mat(CY, CY, 0, 1.4), mat(MG, MG, 0, 1.4)]; LAMP = mat(OR, OR, 0, 2.2); ARCH = mat(OR, OR, 0, 1.3); ARCH2 = mat(MG, MG, 0, 1.3)
    GM = {'puff': mat(BU, BU, 0), 'shade': mat(CY, BU, 5), 'deep': mat(CY, MG, 4)}; STEEL = [mat(MG, MG, 0, 1.2), mat(MG, OR, 6, 1.2), mat(OR, OR, 0, 1.4), mat(CY, MG, 6)]; PUFF = [mat(BU, BU, 0), mat(BU, CY, 4), mat(CY, BU, 6)]
if TRACK == 9:      # ---- under the sea: light from above, coral, domes, glass tubes
    SKY = [mat(G, B, 4), mat(B, G, 8), mat(B, G, 4), mat(B, B, 0), mat(B, B, 0), mat(B, B, 0)]; UPS = (19, 16, 13, 7, 4)
    HILL = mat(B, G, 4); GROUND = [mat(B, B, 0), mat(B, G, 4)]; TW = [mat(B, G, 4), mat(B, G, 1)]; TC = [mat(B, G, 6), mat(B, G, 2)]; LAMP = mat(Y, Y, 0, 2.2)
    ROAD = [mat(G, G, 0), mat(G, B, 2)]; SKIRT = mat(B, R, 6); GM = {'sand': mat(B, G, 8), 'coral': mat(R, R, 0), 'glow': mat(B, G, 8)}
    CORAL = [mat(R, R, 0, 1.2), mat(Y, Y, 0, 1.2), mat(R, B, 6), mat(G, B, 3), mat(Y, R, 6)]; WEED = [mat(G, G, 0), mat(G, B, 5)]; WHALE = [mat(R, R, 0), mat(R, B, 7), mat(Y, Y, 0)]; STAR = mat(Y, B, 4, 3)
if TRACK == 10:     # ---- round a sun: magenta space, an orange star filling the sky, cyan collectors
    SKY = [mat(MG, MG, 0)] * 6; STAR = mat(BU, BU, 0, 4); GROUND = [mat(MG, MG, 0), mat(MG, MG, 0)]; HILL = mat(MG, MG, 0)
    PLANET = [mat(OR, OR, 0), mat(OR, BU, 6), mat(BU, OR, 4), mat(OR, MG, 5), mat(OR, MG, 3), mat(BU, BU, 0)]
    ROAD = [mat(BU, BU, 0), mat(BU, CY, 3)]; JOINT = mat(BU, MG, 6, 1.6); PAD = mat(MG, MG, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(OR, OR, 0, 1.8); DASH = mat(OR, OR, 0, 1.8); RAIL = [mat(CY, CY, 0, 1.6), mat(OR, OR, 0, 1.6)]; WALL = mat(MG, MG, 0); SKIRT = mat(CY, MG, 6)
    LANE = [mat(CY, CY, 0, 1.4), mat(MG, MG, 0, 1.4)]; TW = [mat(CY, MG, 7), mat(MG, CY, 5)]; TC = [mat(MG, CY, 3), mat(MG, MG, 0)]; LAMP = mat(BU, BU, 0, 2.2); ARCH = mat(CY, CY, 0, 1.3); ARCH2 = mat(OR, OR, 0, 1.3)
    STEEL = [mat(CY, CY, 0, 1.2), mat(CY, MG, 7, 1.2), mat(BU, BU, 0, 1.4), mat(CY, BU, 6)]
if TRACK == 11:     # ---- at the edge of a nova: nebulae, a dying star with its disc, gates.  A cyan road
    SKY = [mat(MG, MG, 0)] * 6; STAR = mat(BU, BU, 0, 4); GROUND = [mat(MG, MG, 0), mat(MG, MG, 0)]; HILL = mat(MG, MG, 0); NEB = [mat(MG, OR, 3), mat(MG, OR, 6), mat(OR, MG, 5), mat(MG, CY, 4)]
    PLANET = [mat(MG, MG, 0), mat(BU, BU, 0), mat(OR, BU, 6), mat(OR, OR, 0), mat(MG, OR, 6), mat(BU, BU, 0)]
    ROAD = [mat(CY, CY, 0), mat(CY, MG, 2)]; JOINT = mat(CY, MG, 6, 1.6); PAD = mat(MG, MG, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(BU, BU, 0, 1.8); DASH = mat(BU, BU, 0, 1.8); RAIL = [mat(OR, OR, 0, 1.6), mat(BU, BU, 0, 1.6)]; WALL = mat(MG, MG, 0); SKIRT = mat(MG, OR, 6)
    LANE = [mat(OR, OR, 0, 1.4), mat(BU, BU, 0, 1.4)]; TW = [mat(OR, MG, 7), mat(MG, OR, 5)]; TC = [mat(MG, OR, 3), mat(MG, MG, 0)]; LAMP = mat(BU, BU, 0, 2.2); ARCH = mat(BU, BU, 0, 1.3); ARCH2 = mat(OR, OR, 0, 1.3)
    STEEL = [mat(OR, OR, 0, 1.2), mat(OR, MG, 7, 1.2), mat(BU, BU, 0, 1.4), mat(MG, CY, 6)]
if TRACK == 12:     # ---- a foundry at night: red sky, blue iron, yellow metal
    SKY = [mat(B, R, 5), mat(R, B, 5), mat(R, R, 0), mat(R, Y, 2), mat(R, Y, 5), mat(Y, R, 7)]; UPS = (17, 13, 9, 5, 2)
    HILL = mat(B, B, 0); GROUND = [mat(B, B, 0), mat(B, R, 4)]; TW = [mat(B, R, 9), mat(B, R, 5)]; TC = [mat(B, R, 2), mat(B, B, 0)]; WALL = mat(B, B, 0); SKIRT = mat(B, R, 7); RAIL = [mat(Y, Y, 0, 1.6), mat(B, B, 0, 1.6)]
    GM = {'slag': mat(R, B, 5), 'melt': mat(Y, Y, 0), 'hot': mat(Y, R, 6), 'plate': mat(B, G, 4)}; BOX = [mat(B, B, 0), mat(B, R, 5), mat(B, B, 0), mat(B, R, 7), mat(B, B, 0)]; EDGE = mat(B, B, 0, 1.4); STEEL = [mat(B, B, 0, 1.5), mat(B, R, 5, 1.5), mat(Y, Y, 0, 1.4), mat(B, G, 6)]
if TRACK == 13:     # ---- a white desert of mirrors: orange sky, a magenta moon, a cyan road
    SKY = [mat(OR, OR, 0), mat(OR, BU, 2), mat(OR, BU, 4), mat(OR, BU, 7), mat(BU, OR, 6), mat(BU, OR, 3)]; UPS = (17, 13, 10, 6, 3); SUN = (1.0, 13, 7, mat(MG, MG, 0, 1.3))
    HILL = mat(BU, MG, 5); GROUND = [mat(BU, BU, 0), mat(BU, OR, 4)]
    ROAD = [mat(CY, CY, 0), mat(CY, MG, 2)]; JOINT = mat(CY, MG, 6, 1.6); PAD = mat(MG, MG, 0, 1.3); CHK = [mat(BU, BU, 0), mat(MG, MG, 0)]
    LINE = mat(BU, BU, 0, 1.8); DASH = mat(BU, BU, 0, 1.8); RAIL = [mat(MG, MG, 0, 1.6), mat(OR, OR, 0, 1.6)]; WALL = mat(MG, MG, 0); SKIRT = mat(OR, BU, 5)
    LANE = [mat(OR, OR, 0, 1.4), mat(BU, BU, 0, 1.4)]; TW = [mat(CY, BU, 6), mat(CY, MG, 4)]; TC = [mat(CY, MG, 7), mat(MG, CY, 4)]; LAMP = mat(BU, BU, 0, 2.2); ARCH = mat(MG, MG, 0, 1.3); ARCH2 = mat(OR, OR, 0, 1.3)
    GM = {'dune': mat(BU, OR, 5), 'crest': mat(OR, BU, 6), 'glass': mat(CY, BU, 5)}; STEEL = [mat(CY, CY, 0, 1.2), mat(MG, MG, 0, 1.2), mat(BU, BU, 0, 1.4), mat(MG, OR, 6)]
if TRACK == 14:     # ---- inside the machine: a green grid on blue, glowing blocks
    SKY = [mat(B, B, 0)] * 4 + [mat(B, G, 2), mat(B, G, 5)]; UPS = (16, 12, 8, 5, 2); STAR = mat(G, G, 0, 4)
    HILL = mat(B, G, 7); GROUND = [mat(B, B, 0), mat(B, B, 0)]; GM = {'line': mat(G, G, 0, 1.5), 'node': mat(Y, Y, 0), 'dim': mat(B, R, 5)}; SKIRT = mat(B, G, 5)
    TW = [mat(B, G, 7), mat(B, G, 3)]; TC = [mat(B, G, 5), mat(B, B, 0)]; ARCH2 = mat(G, G, 0, 1.3); CORE = [mat(B, R, 4), mat(R, B, 5), mat(G, G, 0, 1.5), mat(Y, Y, 0, 1.6), mat(R, R, 0)]
UNDER = [WALL, SKIRT]; BEAM = RAIL[1]
CLOUD = {0: mat(B, R, 3), 1: mat(CY, BU, 9), 2: mat(R, Y, 9), 3: mat(MG, CY, 4), 4: mat(B, R, 5), 5: None, 6: mat(B, G, 8), 7: mat(MG, OR, 4), 8: mat(BU, BU, 0), 12: mat(B, R, 6), 13: mat(BU, OR, 5)}.get(TRACK)
if TRACK == 0: STAR = mat(Y, Y, 0, 4)
PLAIN = {c: mat('GYBR'.index(c), 'GYBR'.index(c), 0, w) for c, w in (('G', 1.3), ('Y', 1.3), ('B', 1.15), ('R', 1.3))}; EDGEM = mat(2, 2, 0, .9)      # the films' craft
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
MA = np.array([m[0] for m in MAT]); MB = np.array([m[1] for m in MAT])
MN = np.array([m[2] for m in MAT]); MW = np.array([m[3] for m in MAT])

# ---------------------------------------------------------------- the circuit: closed Catmull-Rom, then loops, rolls and banking
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)
CP = SPEC['cp']; NCP = len(CP); PER = 200; FINE = .5
def base():
    p = np.array(CP, float); u = np.arange(NCP * PER) / PER; i = u.astype(int); t = (u - i)[:, None]
    a, b, c, d = (p[(i + k) % NCP] for k in (-1, 0, 1, 2))
    return u, .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
LOOPW = 13.0
def build(sc):
    u, P = base(); P = P * [sc, sc, 1]; P[:, 2] = P[:, 2] if TRACK == 5 or SPEC.get('space') else 4 + (P[:, 2] - 4) * SPEC.get('high', 1.5)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]); tot = s[-1]; s = s[:-1]
    f = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) * [1, 1, 0]; f = unit(f); right = np.stack([f[:, 1], -f[:, 0], 0 * u], -1)
    off = np.zeros(len(u)); cuts = []
    for k, wave in (('esses', 200), ('humps', 165)):        # side to side, and up and down
        for u0, u1, amp in SPEC.get(k, []):
            t = (u - u0) / (u1 - u0); on = (t > 0) & (t < 1); L = np.interp(u1, u, s) - np.interp(u0, u, s); n = max(1, round(L / wave))
            v = np.where(on, amp * smooth(np.minimum(t, 1 - t) * n * 2), 0) * np.sin(2 * math.pi * n * np.clip(t, 0, 1))
            if k == 'esses': off += v
            else: P[:, 2] += np.abs(v) * 1.6 if amp < 0 else v + amp * .8 * smooth(np.minimum(t, 1 - t) * 4) * on
    for lu, r, side in SPEC['loops']:
        r = r * 1.15; k0 = int(lu * PER); dx = .3 * math.pi * r * 2 * .5; k1 = int(np.searchsorted(s, s[k0] + dx)); a = LOOPW / 2 * side
        off -= a * smooth((s - s[k0] + 80) / 80) * (s <= s[k0]); off += a * smooth((s[k1] + 80 - s) / 80) * (s >= s[k1]); cuts.append((k0, k1, r, side))
    P = P + right * off[:, None]
    out = []; up = []; uu = []; free = []; last = 0
    for k0, k1, r, side in sorted(cuts):
        out.append(P[last:k0]); up.append(np.tile([0, 0, 1.], (k0 - last, 1))); uu.append(u[last:k0]); free.append(np.zeros(k0 - last))
        A, E = P[k0 - 1], P[k1]; h = f[k0]; n = 400; ph = (np.arange(n) + .5) / n * 2 * math.pi; rr = r * (1 + .3 * (1 + np.cos(ph)))
        x = np.cumsum(rr * np.cos(ph)) * 2 * math.pi / n; z = np.cumsum(rr * np.sin(ph)) * 2 * math.pi / n
        q = A + x[:, None] * h + z[:, None] * np.array([0, 0, 1.]); lin = (np.arange(n) + 1) / (n + 1)
        q += (E - q[-1])[None] * np.where(True, smooth(lin), 0)[:, None]
        out.append(q); up.append(-np.sin(ph)[:, None] * h + np.cos(ph)[:, None] * np.array([0, 0, 1.])); uu.append(np.full(n, u[k0]) + lin * (u[k1] - u[k0])); free.append(np.ones(n)); last = k1
    out.append(P[last:]); up.append(np.tile([0, 0, 1.], (len(u) - last, 1))); uu.append(u[last:]); free.append(np.zeros(len(u) - last))
    P = np.vstack(out); U = np.vstack(up); uu = np.concatenate(uu); free = np.concatenate(free)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
    return s, P, U, uu, free
lo, hi = .3, 3
for _ in range(22):
    SC = (lo + hi) / 2
    if build(SC)[0][-1] > LAP: hi = SC
    else: lo = SC
s_, P_, U_, u_, f_ = build(SC); NF = int(round(LAP / FINE)); sf = np.arange(NF) * FINE * s_[-1] / LAP
def smear(a, w):
    k = np.ones(w) / w; p = w // 2 + 1; e = np.vstack([a[-p:], a, a[:p]]); return np.stack([np.convolve(e[:, j], k, 'same') for j in range(a.shape[1])], -1)[p:-p]
ring = lambda a: np.concatenate([a, a[:1]])
PF = np.stack([np.interp(sf, s_, ring(P_[:, k])) for k in range(3)], -1); PF = smear(PF, 9)
UF = np.stack([np.interp(sf, s_, ring(U_[:, k])) for k in range(3)], -1)
UU = np.interp(sf, s_, np.concatenate([u_, [NCP]])); INLOOP = np.interp(sf, s_, ring(f_)) > .5
TF = unit(np.roll(PF, -4, 0) - np.roll(PF, 4, 0)); UF = smear(UF, 13); UF = unit(UF - TF * (UF * TF).sum(1)[:, None]); RF = np.cross(TF, UF)
def fine(u): return int(np.argmin(abs(UU - u)))
yw = np.unwrap(np.arctan2(TF[:, 0], TF[:, 1])); turn = (np.roll(yw, -30) - np.roll(yw, 30) + math.pi) % (2 * math.pi) - math.pi      # over 30 m
wild = INLOOP.astype(float); ROLL = np.zeros(NF)
for u0, length, sg in SPEC['rolls']:
    a = fine(u0); n = int(length * 1.45 / FINE); t = np.arange(n) / n; e = .16
    rate = np.minimum(1, np.minimum(t, 1 - t) / e); ang = np.cumsum(rate); ang = ang / ang[-1] * 2 * math.pi * sg
    ROLL[(a + np.arange(n)) % NF] = ang; wild[(a + np.arange(n)) % NF] = 1
calm = 1 - np.clip(smear(np.repeat(wild[:, None], 1, 1), 121)[:, 0] * 2.2, 0, 1)
bk = np.clip(turn / .30, -1, 1) * math.radians(SPEC['bank']); BANK = smear((bk * calm)[:, None], 81)[:, 0]
TH = BANK + ROLL; UB = UF * np.cos(TH)[:, None] + RF * np.sin(TH)[:, None]; RB = RF * np.cos(TH)[:, None] - UF * np.sin(TH)[:, None]; UF, RF = UB, RB
def pick(a, s):
    x = np.mod(np.asarray(s, float), LAP) / FINE; i = x.astype(int); t = (x - i)[..., None]
    return a[i % NF] * (1 - t) + a[(i + 1) % NF] * t
def at(s): return pick(PF, s)
def tangent(s): return unit(pick(TF, s))
def upat(s): return unit(pick(UF, s))
def rightat(s): return unit(pick(RF, s))

SL = 4.0; NS = int(round(LAP / SL)); S = np.arange(NS) * SL                 # cross-sections, 4 m apart
C = at(S); T = tangent(S); U3 = upat(S); R3 = rightat(S); SU = UU[(S / FINE).astype(int)]
RT = R3[:, :2] / np.maximum(.3, np.linalg.norm(R3[:, :2], axis=1, keepdims=True))
WILD = (wild[(S / FINE).astype(int)] > .5)
def sec(u): return int(np.argmin(abs(SU - u)))
def spans(k):
    return [(sec(a), sec(b) if b < NCP else NS) for a, b in SPEC.get(k, [])]
HW = 4.3
PROF = {'gl': (-8, None), 'ol': (-5.5, 1.4), 'ml': (-5.0, .75), 'el': (-HW, 0), 'll': (-HW + .5, 0), 'd0': (-.16, 0),
        'd1': (.16, 0), 'lr': (HW - .5, 0), 'er': (HW, 0), 'mr': (5.0, .75), 'or': (5.5, 1.4), 'gr': (8, None),
        'p10': (-2.9, 0), 'p11': (-.9, 0), 'p20': (-1, 0), 'p21': (1, 0), 'p30': (.9, 0), 'p31': (2.9, 0),
        'v10': (-3.5, 0), 'v11': (-1.0, 0), 'v20': (-1.25, 0), 'v21': (1.25, 0), 'v30': (1.0, 0), 'v31': (3.5, 0),
        't0': (-5.6, 0), 't1': (-5.6, 4.2), 't2': (-3.2, 6.6), 't3': (3.2, 6.6), 't4': (5.6, 4.2), 't5': (5.6, 0),
        'a0': (-6.8, 0), 'a1': (-6.8, 4.8), 'a2': (-3.8, 7.9), 'a3': (3.8, 7.9), 'a4': (6.8, 4.8), 'a5': (6.8, 0),
        'ul': (-5.5, .1), 'ur': (5.5, .1), 'vl': (-3, -1.1), 'vr': (3, -1.1),
        'l0': (-.9, 6.55), 'l1': (.9, 6.55), 'w0': (-5.5, 2.3), 'w1': (-5.5, 2.8), 'w2': (5.5, 2.3), 'w3': (5.5, 2.8)}
for k, v in {'c0': (7, None), 'c1': (8.5, 0), 'c2': (10, 0), 'c3': (12, 0), 'c4': (24, 0)}.items():   # cliffs, heights below
    PROF['L' + k] = (-v[0], v[1]); PROF['R' + k] = v
KEYS = list(PROF); KI = {k: i for i, k in enumerate(KEYS)}
XS = np.zeros((NS, len(KEYS), 3))
for k, (o, h) in PROF.items():
    XS[:, KI[k]] = C + R3 * o + U3 * (h or 0)
    if h is None: XS[:, KI[k], 2] = 0
TUN = spans('tunnels'); CLIFF = spans('cliffs'); OPEN = spans('open')
BRIDGE = [tuple(map(sec, SPEC['bridge']))] if 'bridge' in SPEC else []; STACKS = spans('stacks')
if BRIDGE: a, b = BRIDGE[0]; TOWERS = {a + (b - a) // 5, b - (b - a) // 5}
def inside(l): 
    v = np.zeros(NS, bool)
    for a, b in l: v[a:b] = True
    return v.tolist()
IS_T, IS_C, IS_B, IS_S = inside(TUN), inside(CLIFF), inside(BRIDGE), inside(STACKS)
IS_O = (np.array(inside(OPEN)) | WILD).tolist()
def bridge(i): return IS_B[i % NS]
def stacks(i): return IS_S[i % NS]
def cliff(i): return IS_C[i % NS] and not IS_O[i % NS] and not IS_B[i % NS]
def tunnel(i): return IS_T[i % NS]
def deck(i): return IS_O[i % NS] and not IS_B[i % NS]
if BRIDGE:          # the main cables: high at the towers, low between them
    t0, t1 = sorted(TOWERS); CAB = {}
    for i in range(*BRIDGE[0]):
        d = (i - t0) / (t1 - t0); CAB[i] = 4.5 + 21 * (2 * d - 1) ** 2 if 0 <= d <= 1 else 25.5 - 23 * min(1, (t0 - i) / 32 if d < 0 else (i - t1) / 32)
def levels(i, side):                    # how many containers high the wall is here: one is 4 sections long
    return random.Random(i // 4 * 2 + side + 99).choice((2, 3, 3, 4, 5))
if CLIFF:
    cr = np.random.RandomState(7)
    for side in 'LR':
        h = np.interp(np.arange(NS), np.arange(NS // 6 + 2) * 6, cr.uniform(9, 24 if TRACK in (1, 7) else 15, NS // 6 + 2)) + cr.uniform(-1.2, 1.2, NS)
        for a, b in CLIFF:
            for i in range(a, min(NS, b + 1)):
                e = min(1, .25 + (i - a) / 8) * min(1, .25 + (b - i) / 8)
                for k, v in (('c1', .34), ('c2', .68), ('c3', 1), ('c4', .9)): XS[i, KI[side + k], 2] = C[i, 2] * (.5 if k == 'c1' else 1) + h[i] * v * e
# ---- pads, gantries and the recharge lane
LANE0, LANE1 = 9, 9 + 44                        # sections: 40 m after the line, 176 m long
LANES = {i: SPEC['lane'] for i in range(LANE0, LANE1)}; GAP = SPEC.get('pad_gap', (52, 76))
rnd = random.Random(SPEC['seed']); PADS = {}; k = LANE0 + 12; PADS[k] = {1: 3, 2: 3, 3: 1}[SPEC['lane']]        # charge, or boost?
k = LANE1 + 16; ls = 2
while k < NS - 30:
    if not WILD[k:k + 12].any(): ls = rnd.choice([v for v in (1, 2, 3) if v != ls]); PADS[k] = ls
    k += rnd.randrange(*GAP)
def pad_at(i): return next((v for k, v in PADS.items() if k <= i < k + 4), 0)
if 'bars' in SPEC:          # beside the way from one pad to the next: power, or speed?
    ev, ln2 = SPEC['bars']; k = LANE1 + ev // 2
    while k < NS - 30:
        near = {v for q, v in PADS.items() if k - 6 <= q < k + ln2 + 6}; c = [v for v in (1, 2, 3) if v not in near]
        if c and not WILD[k:k + ln2].any(): v = rnd.choice(c); LANES.update({i: v for i in range(k, k + ln2)}); k += ev
        else: k += 3
def lane_at(i): return LANES.get(i, 0)
GANTRY = {1}; k = 90
while k < NS - 40:
    if not (IS_T[k] or WILD[k] or IS_B[k] or IS_S[k]): GANTRY.add(k)
    k += rnd.randrange(85, 150)
RINGS = {i for i in range(NS) if WILD[i] and not IS_T[i] and i % 14 == 0 and abs(ROLL[int(i * SL / FINE)]) > 0}       # hoops round a roll

def heard(i): return 1 if tunnel(i) else 2 if i in GANTRY or i in RINGS else 0      # for the sound: in a tunnel, under a gantry
def yaw(v): return math.atan2(v[0], v[1])
def bend(s):
    a, b = s + 2, s + 24; t1, t2, r = tangent(a), tangent(b), rightat(a); return math.atan2(float(t2 @ r), float(t2 @ t1))

def scatter(n, seed, lo, hi, wr, hr, kind, gap=10, ok=lambda c: True, apart=1.0):
    """n things beside the track: (centre, half width, height, seed, kind)"""
    rnd = random.Random(seed); out = []
    for _ in range(n * 6):
        if len(out) >= n: break
        i = rnd.randrange(NS); side = rnd.choice((-1, 1)); off = rnd.uniform(lo, hi)
        c = C[i, :2] + RT[i] * side * off; w = rnd.uniform(*wr)
        if np.min(np.linalg.norm(C[:, :2] - c, axis=1)) < w + gap or not ok(c): continue
        if any(math.hypot(*(b[0] - c)) < (b[1] + w) * apart for b in out + BLD): continue
        out.append((c, w, rnd.uniform(*hr), rnd.randrange(1 << 30), kind))
    return out

# ---------------------------------------------------------------- the ground map: 2 m squares
GC = 2.0; G0 = C[:, :2].min(0) - 420; GS = ((C[:, :2].max(0) + 420 - G0) / GC).astype(int)
GMAP = np.full((GS[1], GS[0]), GROUND[0], np.uint8)
def noise(cell, seed):
    g = Image.fromarray((np.random.RandomState(seed).rand(GS[1] // cell + 2, GS[0] // cell + 2) * 255).astype(np.uint8))
    return np.asarray(g.resize((int(GS[0]), int(GS[1])), Image.BICUBIC))
def near_track(d, fill=False):
    im = Image.new('L', (int(GS[0]), int(GS[1]))); dr = ImageDraw.Draw(im); p = [tuple((q - G0) / GC) for q in C[:, :2]]
    if fill: dr.polygon(p, fill=255)
    dr.line(p + p[:1], fill=255, width=int(2 * d / GC), joint='curve')
    return np.asarray(im) > 0
def ground_is(c, *ms):
    x, y = ((c - G0) / GC).astype(int)
    return 0 <= x < GS[0] and 0 <= y < GS[1] and GMAP[y, x] in ms
if TRACK == 1:
    n = noise(14, 1); GMAP[n > 165] = GM['sand']; n = noise(5, 2); GMAP[abs(n.astype(int) - 128) < 12] = GM['crack']
    yy, xx = np.mgrid[0:GS[1], 0:GS[0]]; GMAP[abs(yy - GS[1] * .52 - 26 * np.sin(xx / 34)) < 5] = GM['river']
if TRACK == 2:
    n = noise(5, 3); GMAP[n > 190] = GM['glint']
    GMAP[near_track(50, True)] = GM['surf']; GMAP[near_track(44, True)] = GM['sand']; land = near_track(26, True)
    GMAP[land] = GM['dune']; n = noise(10, 4); GMAP[land & (n > 95)] = GM['grass']; GMAP[land & (n > 165)] = GM['wood']
if TRACK == 3:
    n = noise(16, 5); GMAP[n > 160] = GM['lake']; n = noise(6, 6); GMAP[n > 180] = GM['drift']; GMAP[n < 62] = GM['shade']

if TRACK == 4:
    n = noise(4, 8); GMAP[n > 188] = GM['glint']; GMAP[n < 60] = GM['swell']
    im = Image.new('L', (int(GS[0]), int(GS[1]))); dr = ImageDraw.Draw(im)
    for i in range(NS):
        if not bridge(i): x, y = (C[i, :2] - G0) / GC; r = 21 if not stacks(i) else 14; dr.ellipse([x - r, y - r, x + r, y + r], fill=255)
    quay = np.asarray(im) > 0; GMAP[quay] = GM['quay']; n = noise(9, 9); GMAP[quay & (n > 140)] = GM['slab']

BLD = []
if TRACK == 0:
    rnd = random.Random(300)
    for _ in range(900):
        if len(BLD) >= 190: break
        i = rnd.randrange(NS); side = rnd.choice((-1, 1)); off = rnd.uniform(19, 85)
        c = C[i, :2] + RT[i] * side * off; w = rnd.uniform(5, 11)
        if np.min(np.linalg.norm(C[:, :2] - c, axis=1)) < w + 10: continue
        if any(math.hypot(*(b[0] - c)) < b[1] + w for b in BLD): continue
        BLD.append((c, w, rnd.uniform(12, 46), rnd.randrange(1 << 30), 'bld'))
if TRACK == 1:
    BLD += scatter(60, 1, 30, 150, (9, 24), (16, 44), 'mesa', 14)
    BLD += scatter(70, 2, 13, 40, (1.5, 3), (3, 7), 'rock', 9)
    BLD += scatter(60, 3, 11, 30, (1, 1.4), (4, 7), 'cactus', 9)
if TRACK == 2:
    sea = (GROUND[0], GM['glint']); grow = (GM['dune'], GM['grass'], GM['wood'], GM['sand'])
    BLD += scatter(3, 4, 18, 42, (2.4, 2.6), (26, 32), 'light', 12, lambda c: ground_is(c, GM['sand'], GM['dune']))
    BLD += scatter(34, 5, 17, 60, (4, 6), (4.5, 7), 'house', 11, lambda c: ground_is(c, *grow))
    BLD += scatter(260, 6, 9.5, 30, (1, 1.5), (8, 13), 'palm', 7.5, lambda c: ground_is(c, *grow))
    BLD += scatter(40, 7, 60, 190, (6, 16), (8, 26), 'rock', 30, lambda c: ground_is(c, *sea))
if TRACK == 3:
    BLD += scatter(46, 8, 34, 150, (12, 30), (18, 52), 'rock', 16)
    BLD += scatter(150, 9, 11, 50, (1.6, 2.8), (6, 12), 'pine', 9)
    BLD += scatter(30, 10, 14, 40, (2, 4), (3, 6), 'rock', 9)

if TRACK == 4:
    land = lambda c: ground_is(c, GM['quay'], GM['slab']); sea = lambda c: not land(c)
    quiet = lambda c: not stacks(int(np.argmin(np.linalg.norm(C[:, :2] - c, axis=1))))
    BLD += [(C[i, :2] + RT[i] * 8.2 * (1 if i // 10 & 1 else -1), .4, 8.5, 0, 'lamp') for i in range(5, NS, 10) if not bridge(i) and not tunnel(i) and not stacks(i) and i not in GANTRY]
    BLD += scatter(20, 11, 20, 34, (8, 10), (30, 40), 'crane', 10, lambda c: quiet(c), .8)
    BLD += scatter(46, 12, 14, 36, (4.5, 6.5), (6, 14), 'stack', 9, lambda c: land(c) and quiet(c))
    BLD += scatter(22, 13, 18, 38, (6, 9), (7, 11), 'tank', 10, lambda c: land(c) and quiet(c))
    BLD += scatter(40, 14, 18, 40, (6, 11), (10, 30), 'bld', 10, lambda c: land(c) and quiet(c))
    BLD += scatter(14, 15, 18, 60, (1.2, 1.6), (26, 38), 'flare', 12, land)
    BLD += scatter(34, 16, 46, 190, (20, 32), (14, 20), 'ship', 34, sea, .8)

if TRACK == 0:
    n = noise(12, 21); GMAP[n > 150] = GROUND[1]
if TRACK == 6:
    n = noise(9, 22); GMAP[n > 128] = GM['wood']; GMAP[n > 180] = GM['deep']; n = noise(16, 23); GMAP[n > 190] = GM['clear']
    yy, xx = np.mgrid[0:GS[1], 0:GS[0]]; GMAP[abs(yy - GS[1] * .45 - 40 * np.sin(xx / 48) - 14 * np.sin(xx / 17)) < 8] = GM['river']; GMAP[near_track(16) & (GMAP != GM['river'])] = GM['clear']
    BLD += scatter(9, 31, 40, 120, (20, 30), (30, 46), 'pyramid', 16)
    BLD += scatter(16, 32, 14, 24, (3.4, 4.4), (9, 12), 'head', 9)
    BLD += scatter(330, 33, 10, 60, (4, 7.5), (10, 21), 'tree', 7.5, lambda c: not ground_is(c, GM['river']), .55)
    BLD += scatter(90, 34, 8.5, 20, (1, 1.5), (7, 11), 'palm', 7)
if TRACK == 7:
    n = noise(6, 24); GMAP[abs(n.astype(int) - 128) < 16] = GM['crust']; GMAP[abs(n.astype(int) - 128) < 6] = GM['lava']; n = noise(18, 25); GMAP[n > 172] = GM['lava']; GMAP[n > 200] = GM['hot']
    BLD += scatter(9, 41, 120, 260, (60, 95), (70, 120), 'volcano', 34, apart=.7)
    BLD += scatter(110, 42, 11, 60, (3, 8), (7, 26), 'rock', 9)
    BLD += scatter(26, 43, 13, 44, (1.6, 2.4), (9, 16), 'fount', 9)
if TRACK == 8:
    n = noise(22, 61); m = noise(9, 62); v = n * .65 + m * .35; GMAP[v > 118] = GM['puff']; GMAP[v < 96] = GM['shade']; GMAP[v < 74] = GM['deep']
    BLD += scatter(60, 63, 26, 150, (5, 11), (52, 118), 'spire', 16)
    rs = random.Random(64)
    for k in range(80):
        i = rs.randrange(NS); side = rs.choice((-1, 1)); kd = rs.choice(('airship', 'cloud', 'cloud', 'island')); w = {'airship': 14, 'cloud': 16, 'island': 11}[kd] * rs.uniform(.7, 1.3); c = C[i, :2] + RT[i] * side * rs.uniform(26, 130)
        if np.min(np.linalg.norm(C[:, :2] - c, axis=1)) < w + 12 or any(math.hypot(*(b[0] - c)) < (b[1] + w) for b in BLD): continue
        BLD.append((c, w, w * .5, rs.randrange(1 << 30), kd, C[i, 2] + rs.uniform(-20, 22)))
if TRACK == 9:
    n = noise(9, 65); GMAP[n > 158] = GM['sand']; GMAP[n < 70] = GROUND[1]; n = noise(5, 66); GMAP[n > 212] = GM['coral']; GMAP[near_track(13)] = GM['glow']
    BLD += scatter(24, 67, 22, 60, (9, 15), (9, 15), 'dome', 9); BLD += scatter(150, 68, 10, 46, (2, 5), (4, 11), 'coral', 7.5); BLD += scatter(110, 69, 9, 40, (1, 2), (9, 20), 'weed', 7.5); BLD += scatter(40, 70, 12, 40, (1.4, 2), (24, 34), 'bubble', 8)
    rs = random.Random(71)
    for k in range(60):
        i = rs.randrange(NS); side = rs.choice((-1, 1)); c = C[i, :2] + RT[i] * side * rs.uniform(24, 70); w = rs.uniform(12, 19)
        if np.min(np.linalg.norm(C[:, :2] - c, axis=1)) < w + 7: continue
        BLD.append((c, w, w * .5, rs.randrange(1 << 30), 'whale', C[i, 2] + rs.uniform(9, 24)))
if TRACK == 12:
    n = noise(6, 72); GMAP[n > 165] = GM['slag']; GMAP[n < 80] = GM['plate']; n = noise(20, 73); GMAP[abs(n.astype(int) - 128) < 7] = GM['hot']; GMAP[abs(n.astype(int) - 128) < 3] = GM['melt']; GMAP[near_track(12)] = GROUND[0]
    BLD += scatter(60, 74, 16, 80, (2.4, 4), (30, 58), 'chimney', 10); BLD += scatter(40, 75, 18, 50, (9, 14), (12, 22), 'mill', 10); BLD += scatter(36, 76, 14, 40, (6, 9), (8, 13), 'tank', 9); BLD += scatter(20, 77, 20, 40, (8, 10), (28, 38), 'crane', 10); BLD += scatter(30, 78, 14, 40, (4, 6), (16, 22), 'ladle', 9)
if TRACK == 13:
    n = noise(12, 79); GMAP[n > 142] = GM['dune']; GMAP[n > 172] = GM['crest']; n = noise(15, 80); GMAP[n > 184] = GM['glass']
    BLD += scatter(150, 81, 11, 70, (3, 5), (7, 10), 'mirror', 8); BLD += scatter(18, 82, 24, 80, (9, 16), (10, 16), 'dome', 10); BLD += scatter(12, 83, 30, 90, (3, 4), (44, 62), 'beacon', 12); BLD += scatter(30, 84, 14, 60, (2, 4), (9, 22), 'shard', 9)
if TRACK == 14:
    yy, xx = np.mgrid[0:GS[1], 0:GS[0]]; GMAP[(yy % 9 == 0) | (xx % 9 == 0)] = GM['line']; GMAP[(yy % 9 == 0) & (xx % 9 == 0)] = GM['node']; n = noise(20, 85); GMAP[(n > 160) & (GMAP == GROUND[0])] = GM['dim']
    BLD += scatter(170, 86, 15, 85, (4, 9), (8, 46), 'core', 10); BLD += scatter(40, 87, 12, 30, (1, 1.4), (10, 16), 'node', 8)
if TRACK in (10, 11):
    rs = random.Random(88 + TRACK); GMAP[:] = GROUND[0]
    for k in range(230 if TRACK == 10 else 170):
        i = rs.randrange(NS); side = rs.choice((-1, 1)); kd = rs.choice(('panel', 'panel', 'module', 'dish', 'rockf') if TRACK == 10 else ('rockf', 'rockf', 'module', 'shard', 'gate', 'dish')); w = rs.uniform(4, 9); c = C[i, :2] + RT[i] * side * rs.uniform(20, 80)
        if np.min(np.linalg.norm(C[:, :2] - c, axis=1)) < w * 2 + 11 or any(math.hypot(*(b[0] - c)) < (b[1] + w) * 1.3 for b in BLD): continue
        BLD.append((c, w, rs.uniform(10, 34), rs.randrange(1 << 30), kd, C[i, 2] + rs.uniform(-26, 18)))
if TRACK == 5:
    GMAP[:] = GROUND[0]
    rs = random.Random(51)
    for k in range(70):
        i = rs.randrange(NS); side = rs.choice((-1, 1)); c = C[i, :2] + RT[i] * side * rs.uniform(24, 90); w = rs.uniform(3, 9)
        if np.min(np.linalg.norm(C[:, :2] - c, axis=1)) < w * 2 + 12 or any(math.hypot(*(b[0] - c)) < (b[1] + w) * 1.4 for b in BLD): continue
        BLD.append((c, w, rs.uniform(10, 46), rs.randrange(1 << 30), rs.choice(('module', 'module', 'dish', 'rockf')), C[i, 2] + rs.uniform(-34, 26)))
if TRACK in (0, 4):         # more of the city where the track is longer
    pass

def clip(p):
    out = []
    for i in range(len(p)):
        a, b = p[i - 1], p[i]
        ia, ib = a[2] >= NEAR, b[2] >= NEAR
        if ia != ib:
            t = (NEAR - a[2]) / (b[2] - a[2]); out.append([a[k] + (b[k] - a[k]) * t for k in range(3)])
        if ib: out.append(b)
    return out

SHIPZ = 5.7                                 # metres from the camera to the player's ship
KNOTS = (0, 2, 4, 7, 12, 20, 32, 50, 80, 120)   # pictures ahead of it
ROADM = set(ROAD) | {LINE, DASH, JOINT, PAD, *CHK, *LANE}
# ---- the sky: which way each point of the picture looks, and what is there
XX, YY = np.meshgrid((np.arange(W * SS) + .5) / SS - W / 2, HORIZON - ROW0 - (np.arange(H * SS) + .5) / SS)
VX = (XX / FX)[..., None]; VY = (YY / FY)[..., None]
CN = np.asarray(Image.fromarray((np.random.RandomState(77).rand(40, 40) * 255).astype(np.uint8)).resize((400, 400), Image.BICUBIC)).astype(int)
def hills(a):
    if TRACK == 1: return 1.5 + 3.2 * (np.sin(3 * a + 1) > .1) + 2.6 * (np.sin(5 * a) > .55) + .8 * (np.sin(14 * a) > 0)
    if TRACK == 2: return 2.6 * np.sin(2 * a + 2) - .9 + .6 * np.sin(11 * a)
    if TRACK == 3: return 2.4 + 3.4 * abs((a * 2.2) % 1 - .5) * 2 + 2.6 * abs((a * 5.1 + .3) % 1 - .5) + 1.2 * abs((a * 11.3) % 1 - .5)
    if TRACK == 4: return .8 + 3.2 * (np.sin(23 * a) > .2) * (np.sin(5 * a + 1) > -.3) + 2.4 * (np.sin(41 * a + 1) > .6) + 1.6 * (np.sin(61 * a) > .5)
    if TRACK == 6: return 2.4 + 1.5 * np.sin(4 * a) + abs(np.sin(26 * a)) * 1.0 + .6 * np.sin(9 * a + 1)
    if TRACK == 7: return 1.6 + 6 * np.clip(1 - abs((a * 1.27) % 1 - .5) * 5, 0, 1) + 3.4 * np.clip(1 - abs((a * 2.07 + .3) % 1 - .5) * 4, 0, 1) + .5 * np.sin(31 * a)
    return 3.2 + 1.8 * np.sin(3 * a + 1) + 1.4 * np.sin(7 * a) + .9 * np.sin(17 * a + 2) + .5 * np.sin(31 * a)
st = np.random.RandomState(5); v = st.normal(size=({0: 260, 3: 420, 4: 330, 5: 620, 7: 0, 9: 150, 10: 420, 11: 620, 14: 260}.get(TRACK, 0), 3)); STARS = unit(v) if len(v) else v
if not SPACE and len(STARS): STARS = STARS[STARS[:, 2] > .09]
PDIR = unit(np.array({10: [.8, .5, .16], 11: [-.5, .8, .3]}.get(TRACK, [.55, .6, -.62]))); PSIZE = math.radians({10: 40, 11: 15}.get(TRACK, 47)); PX = unit(np.cross(PDIR, [0, 0, 1.])); PY = np.cross(PX, PDIR)
def backdrop(M, cam, f):
    d = VX * M[0] + VY * M[1] + M[2]; hd = np.hypot(d[..., 0], d[..., 1]); el = d[..., 2] / np.maximum(hd, 1e-6) * FY      # rows above the horizon
    im = np.full(el.shape, SKY[0], np.uint8)
    if TRACK == 5:                      # no ground, a world below
        q = unit(d); c = q @ PDIR; r = np.arccos(np.clip(c, -1, 1)) / PSIZE; on = r < 1
        if on.any():
            z = np.sqrt(np.maximum(0, 1 - r * r)); x = (q @ PX) / math.sin(PSIZE); y = (q @ PY) / math.sin(PSIZE)
            n = CN[(np.clip(y * 190 + 200, 0, 399)).astype(int), (np.clip((x + .25 * z) * 150 + 200 + f * .02, 0, 399)).astype(int)] + 34 * np.sin(y * 13 + x * 2)
            m = np.select([n > 176, n > 150, n > 118, n > 96], [PLANET[2], PLANET[1], PLANET[0], PLANET[3]], PLANET[4]); shade = x * .75 + y * .5 + z * .25 < -.42; m = np.where(shade, PLANET[4], m); m = np.where(r > .985, PLANET[5], m)
            im[on] = m[on]
        ring = (abs(r - 1.22) < .035) | (abs(r - 1.31) < .02); im[ring & ((q @ PY) < .2)] = PLANET[3]
        return im
    if TRACK in (10, 11):               # no ground, a sun or what is left of one
        q = unit(d); c = q @ PDIR; r = np.arccos(np.clip(c, -1, 1)) / PSIZE; x = (q @ PX) / math.sin(PSIZE); y = (q @ PY) / math.sin(PSIZE)
        n = CN[(np.clip(q[..., 2] * 110 + 200, 0, 399)).astype(int), ((np.arctan2(q[..., 0], q[..., 1]) + math.pi) / 2 / math.pi * 799).astype(int) % 400]
        if TRACK == 11:
            for k, v in ((186, 0), (200, 1), (222, 2)): im[n > k] = NEB[v]
            im[(n < 42)] = NEB[3]
            e = np.hypot(x, y * 4.2 + x * .9); fr = c > .3                      # its tilted disc, and the hole in the middle
            for lim, m in ((3.4, 4), (2.6, 3), (1.9, 2), (1.35, 1)): im[fr & (e < lim)] = PLANET[m]
            im[r < .78] = PLANET[1]; im[r < .64] = PLANET[0]; im[fr & (e < 2.2) & (y * 4.2 + x * .9 < 0) & (abs(y * 4.2 + x * .9) < .9) & (r < .78)] = PLANET[2]
        else:
            on = (r < 1) & (c > 0); w = np.maximum(0, 1 - r * r) ** .5
            b2 = CN[(np.clip(y * 62 + 200, 0, 399)).astype(int), (np.clip((x + .25 * w) * 62 + 200 + 26 * math.sin(f * .01), 0, 399)).astype(int)]
            m = np.select([b2 > 186, b2 > 160, b2 < 62], [PLANET[2], PLANET[1], PLANET[3]], PLANET[0]); m = np.where(r > .97, PLANET[5], m); im[on] = m[on]
            a = np.arctan2(y, x); g = r - 1 - .05 * (1 + np.sin(a * 23 + f * .05)) - .10 * np.maximum(0, np.sin(a * 5 + 1)) ** 4; im[(r >= 1) & (g < 0) & (c > 0)] = PLANET[0]; im[(g >= 0) & (g < .13) & (c > 0)] = PLANET[4]
        return im
    for k, up in enumerate(UPS): im[el < up] = SKY[k + 1]
    hdg = np.arctan2(d[..., 0], d[..., 1])
    if CLOUD is not None:
        far = 60 / np.maximum(el, 6); a = CN[((d[..., 0] / np.maximum(d[..., 2], .08) * 34 + 200).astype(int)) % 400, ((d[..., 1] / np.maximum(d[..., 2], .08) * 60 + 200).astype(int)) % 400]
        im[(a > 158) & (el > 13)] = CLOUD
    if TRACK == 3:
        for m, bs, amp in ((AURORA[1], 13, 3.0), (AURORA[0], 15, 2.4)):
            c2 = bs + amp * np.sin(2 * hdg + .6) + 1.3 * np.sin(9 * hdg); t2 = np.maximum(0, 2.6 * np.sin(3 * hdg + bs)) * (1.5 if m == AURORA[1] else .7); im[abs(el - c2) < t2] = m
    if SUN:
        dh = (hdg - SUN[0] + math.pi) % (2 * math.pi) - math.pi; im[(dh * FX / (SUN[2] * 1.5)) ** 2 + ((el - SUN[1]) / SUN[2]) ** 2 < 1] = SUN[3]
    im[el < np.maximum(hills(hdg), .4 if TRACK != 2 else 0)] = HILL
    gd = el < 0; im[gd] = GROUND[0]
    t = cam[2] / np.maximum(-d[..., 2], 1e-4); gx = ((cam[0] + d[..., 0] * t - G0[0]) / GC); gy = ((cam[1] + d[..., 1] * t - G0[1]) / GC)
    good = gd & (gx >= 0) & (gy >= 0) & (gx < GS[0]) & (gy < GS[1]) & (t * np.sqrt((d * d).sum(-1)) < 1100); im[good] = GMAP[gy[good].astype(int), gx[good].astype(int)]
    return im

ARC = int(FAR / SL)
LOOPEND = np.zeros(NS, int)                 # how much further round to look, past a loop ahead
for i in range(NS): LOOPEND[i] = int(sum(INLOOP[(np.arange(i, i + ARC) % NS * int(SL / FINE))]))
def frame_ids(f, view=None, craft=(), zoom=1.0, clear=0):
    """view, craft: for the films (tools/shots.py), a camera anywhere (place, axes) and craft (place, axes, colours, faces, flame)"""
    s = f * D; us = upat(s + SHIPZ - 3); cam = at(s - 3.0) + us * CAMH; fw = tangent(s + 5.0).copy()
    lv = max(0, us[2]) ** 2; fw[2] *= 1 - .2 * lv; fw = unit(fw)
    rt = unit(np.cross(fw, us)); M = np.stack([rt, np.cross(rt, fw), fw])
    if view: cam, M = view
    im = Image.fromarray(backdrop(M * [[1], [1], [zoom]], cam, f)); FX, FY = globals()['FX'] * zoom, globals()['FY'] * zoom; dr = ImageDraw.Draw(im)
    def sx(x): return (W / 2 + x) * SS
    def syy(y): return (HORIZON - ROW0 - y) * SS
    def poly(p3, m):
        p3 = [list(q) for q in p3]
        if all(q[2] >= NEAR for q in p3): p = p3
        else:
            p = clip(p3)
            if len(p) < 3: return
        dr.polygon([(max(-4000, min(4000, sx(q[0] / q[2] * FX))), max(-4000, min(4000, syy(q[1] / q[2] * FY)))) for q in p], fill=m)
    if len(STARS):
        for q in STARS @ M.T:
            if q[2] < .3: continue
            x, y = int(W / 2 + q[0] / q[2] * FX) * SS, int(HORIZON - ROW0 - q[1] / q[2] * FY) * SS
            if 0 <= x < W * SS and 0 <= y < H * SS and im.getpixel((x, y)) in (SKY[0], SKY[1]): dr.rectangle([x, y, x + SS - 1, y + SS - 1], fill=STAR)
    # everything far to near
    items = []
    i0 = int(math.floor((s - 3.0) / SL)); nseg = ARC + int(LOOPEND[i0 % NS])
    if view: i0, nseg = 0, NS
    idx = np.arange(i0 - 1, i0 + nseg + 1) % NS
    V = (XS[idx] - cam) @ M.T; mid = (C[idx][:-1] + C[idx][1:]) / 2 - cam; dd = np.linalg.norm(mid, axis=1)
    for j in range(nseg + 1):
        if (j > 4 or view) and dd[j] > FAR: continue
        if view and (V[j, KI['el'], 2] < -9 and V[j, KI['er'], 2] < -9): continue
        items.append((j * .5 if j < 4 and not view else float(dd[j]), 0, j))
    for q in craft: items.append((max(.01, float(np.linalg.norm(q[0] - cam)) - 3.2), 2, q))
    for b in BLD:
        c, w, h, sd, kd = b[:5]; z0 = b[5] if len(b) > 5 else 0
        dx, dy = c[0] - cam[0], c[1] - cam[1]; r = math.hypot(dx, dy)
        lim = FAR if kd not in ('volcano', 'pyramid') else 620
        if r > lim or r < w * 1.2 or r < clear and kd not in ('palm', 'lamp'): continue
        v = M @ np.array([dx, dy, z0 + h / 2 - cam[2]]); sz = w + h
        if v[2] < 1 - (0 if h < 30 else sz) or abs(v[0]) > max(v[2], 0) * 1.1 + sz: continue
        items.append((r, 1, (c, w, h, sd, kd, z0)))
    items.sort(key=lambda t: -t[0])
    UPV = M @ np.array([0, 0, 1.])
    for dist, kind, o in items:
        if kind == 2:
            pos, Rm, col, faces, flame = o; fs = []
            for pts, m in faces + flame:
                p = ((np.array(pts) * 1.5) @ Rm + pos - cam) @ M.T
                if (p[:, 2] < .4).any(): continue
                n = np.cross(p[1] - p[0], p[2] - p[0]); fs.append((-p[:, 2].mean(), p, m if len(m) == 1 else m[0]))
            fs.sort(key=lambda t: t[0]); XYS = [[(sx(q[0] / q[2] * FX), syy(q[1] / q[2] * FY)) for q in p] for _, p, m in fs]
            for xy in XYS: dr.line(xy + xy[:2], fill=EDGEM, width=2 * SS, joint='curve')
            for xy, (_, p, m) in zip(XYS, fs): dr.polygon(xy, fill=PLAIN[col.get(m, m)])
            continue
        if kind:
            c, w, h, sd, kd, zb = o
            if kd != 'bld':
                base = M @ np.array([c[0] - cam[0], c[1] - cam[1], zb - cam[2]]); hx, hy = (c[0] - cam[0]) / dist, (c[1] - cam[1]) / dist; RHV = M @ np.array([hy, -hx, 0])
                def bb(pts, m): poly([base + x * RHV + y * UPV for x, y in pts], m)     # upright, turned to the camera
                r2 = random.Random(sd)
                if kd == 'rock':
                    a1, a2, a3 = r2.uniform(-.5, 0), r2.uniform(.45, .7), r2.uniform(.5, .8); tp = a1 * w * .5
                    bb([(-w, 0), (-w * .7, h * a2), (tp, h), (tp + w * .12, h * .6), (tp - w * .1, 0)], ROCK[0])
                    bb([(tp - w * .1, 0), (tp + w * .12, h * .6), (tp, h), (w * .55, h * a3), (w, 0)], ROCK[2])
                    if TRACK == 3: bb([(w * .55, h * a3), (w, 0), (w * .35, 0)], ROCK[3])
                elif kd == 'cactus':
                    t = .3
                    bb([(-t, 0), (-t, h), (t, h), (t, 0)], ROCK[4]); bb([(-1.5, h * .4), (-1.5, h * .75), (-1, h * .75), (-1, h * .5), (0, h * .5), (0, h * .4)], ROCK[4])
                    bb([(1.5, h * .5), (1.5, h * .85), (1, h * .85), (1, h * .6), (0, h * .6), (0, h * .5)], ROCK[4])
                elif kd == 'palm':
                    ln = r2.uniform(-1.2, 1.2)
                    bb([(-.25, 0), (ln - .2, h), (ln + .2, h), (.25, 0)], WALL)
                    for ax, ay in ((-3.4, -.6), (-2.6, 1.1), (0, 1.8), (2.6, 1.1), (3.4, -.6), (-1.8, -1.6), (1.8, -1.6)):
                        bb([(ln, h + .25), (ln + ax * .55, h + ay * .5 + .75), (ln + ax, h + ay), (ln + ax * .5, h + ay * .4 - .1)], GM['wood'] if ay < 0 else GM['grass'])
                elif kd == 'pine':
                    for u0, u1, ww in ((.15, .6, 1), (.4, .8, .78), (.62, 1, .55)): bb([(-w * ww, h * u0), (0, h * u1), (w * ww, h * u0)], ROCK[4])
                    bb([(-w * .5, h * .72), (0, h), (w * .1, h * .74)], ROCK[0])
                elif kd == 'light':
                    for k in range(6):
                        wa, wb = w * (1 - k * .08), w * (1 - (k + 1) * .08)
                        bb([(-wa, h * k / 7), (-wb, h * (k + 1) / 7), (wb, h * (k + 1) / 7), (wa, h * k / 7)], LINE if k & 1 else WIN if 0 else PAD)
                    bb([(-w * .7, h * 6 / 7), (-w * .7, h * .95), (w * .7, h * .95), (w * .7, h * 6 / 7)], LAMP); bb([(-w * .8, h * .95), (0, h * 1.06), (w * .8, h * .95)], WALL)
                elif kd == 'house':
                    bb([(-w, 0), (-w, h * .6), (w, h * .6), (w, 0)], LINE); bb([(-w * 1.15, h * .6), (-w * .7, h), (w * .7, h), (w * 1.15, h * .6)], PAD)
                    for u in (-.6, .25): bb([(w * u, h * .2), (w * u, h * .45), (w * (u + .35), h * .45), (w * (u + .35), h * .2)], WALL)
                elif kd == 'lamp':
                    bb([(-.16, 0), (-.16, h), (.16, h), (.16, 0)], EDGE); bb([(-.9, h - .1), (-.9, h + .6), (.9, h + .6), (.9, h - .1)], LAMP)
                elif kd == 'crane':
                    m = STEEL[sd & 1]; s2 = 1 if sd & 2 else -1; B2 = lambda p: bb([(x * s2, y) for x, y in p], m)
                    for x in (-w * .55, w * .55): B2([(x - .7, 0), (x - .5, h * .72), (x + .5, h * .72), (x + .7, 0)])
                    B2([(-w * .6, h * .38), (-w * .6, h * .42), (w * .6, h * .42), (w * .6, h * .38)]); B2([(-w * 1.3, h * .68), (-w * 1.3, h * .74), (w * 2.3, h * .74), (w * 2.3, h * .70)])
                    B2([(w * .3, h * .72), (w * .5, h), (w * .62, h), (w * .55, h * .72)]); B2([(w * .5, h), (w * 2.2, h * .74), (w * 2.1, h * .73), (w * .5, h * .96)]); B2([(w * .5, h), (-w * 1.2, h * .74), (-w * 1.1, h * .73), (w * .5, h * .96)])
                    x = w * (1.1 + (sd >> 3 & 7) * .12) * s2; y = h * (.3 + (sd >> 6 & 7) * .04); bb([(x - .15, y), (x - .15, h * .7), (x + .15, h * .7), (x + .15, y)], m)
                    bb([(x - 3, y - 2.6), (x - 3, y), (x + 3, y), (x + 3, y - 2.6)], BOX[(sd >> 9) % 3]); bb([(w * 2.15 * s2 - .8, h * .74), (w * 2.15 * s2 - .8, h * .78), (w * 2.15 * s2 + .8, h * .78), (w * 2.15 * s2 + .8, h * .74)], LAMP)
                elif kd == 'tank':
                    bb([(-w, 0), (-w, h), (w, h), (w, 0)], BOX[3]); bb([(-w * .75, 0), (-w * .75, h), (w * .1, h), (w * .1, 0)], BOX[0])
                    bb([(-w, h), (-w * .5, h * 1.16), (w * .5, h * 1.16), (w, h)], BOX[0]); bb([(-w, h * .72), (-w, h * .84), (w, h * .84), (w, h * .72)], LINE)
                elif kd == 'flare':
                    bb([(-w, 0), (-w * .5, h), (w * .5, h), (w, 0)], BOX[0])
                    for u in (.3, .6): bb([(-w, h * u), (-w, h * u + 1), (w, h * u + 1), (w, h * u)], LINE)
                    k = (f // 2 + sd) % 3 - 1; bb([(-w * 1.2, h), (-w * 1.5, h + 2.5), (k * 1.2, h + 7), (w * 1.5, h + 2.8), (w * 1.2, h)], LAMP)
                elif kd == 'ship':
                    s2 = 1 if sd & 1 else -1; B2 = lambda p, m: bb([(x * s2, y) for x, y in p], m)
                    B2([(-w, 0), (-w * 1.06, h * .42), (w * 1.12, h * .5), (w * .92, 0)], BOX[0]); B2([(-w * 1.05, h * .34), (-w * 1.06, h * .42), (w * 1.12, h * .5), (w * 1.07, h * .41)], LINE)
                    B2([(-w * .9, h * .42), (-w * .9, h), (-w * .5, h), (-w * .5, h * .42)], BOX[4] if sd & 4 else LINE); B2([(-w * .86, h * .78), (-w * .86, h * .9), (-w * .54, h * .9), (-w * .54, h * .78)], WALL if 0 else EDGE)
                    B2([(-w * .78, h), (-w * .76, h * 1.28), (-w * .64, h * 1.28), (-w * .62, h)], BOX[0])
                    for k in range(5):
                        x = -w * .4 + k * w * .25; y = h * (.62 + .12 * (sd >> (k + 4) & 1)); B2([(x, h * .43), (x, y), (x + w * .22, y), (x + w * .22, h * .43)], BOX[(sd >> k) % 5])
                elif kd == 'stack':
                    q = [np.array([c[0] + x * w, c[1] + y * w]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs = []
                    for e in range(4):
                        a, b = q[e], q[(e + 1) % 4]; m = (a + b) / 2
                        if np.dot(m - c, cam[:2] - m) > 0: fs.append((-np.hypot(*(m - cam[:2])), e, a, b))
                    for _, e, a, b in sorted(fs, key=lambda t: t[0]):
                        P = lambda u, z: M @ (np.array([*(a + (b - a) * u), z]) - cam); n2 = 1 if e & 1 else 2
                        for z in range(int(h / 2.8)):
                            for u in range(n2):
                                mm = BOX[random.Random(sd + z * 7 + (u if n2 > 1 else 0)).randrange(5)]
                                poly([P(u / n2, z * 2.8), P(u / n2, z * 2.8 + 2.8), P((u + 1) / n2, z * 2.8 + 2.8), P((u + 1) / n2, z * 2.8)], mm)
                                if dist < 110: poly([P(u / n2, z * 2.8), P(u / n2, z * 2.8 + .5), P((u + 1) / n2, z * 2.8 + .5), P((u + 1) / n2, z * 2.8)], EDGE)
                elif kd == 'mesa':
                    for ww, z0, z1 in ((1, 0, .62), (.74, .62, 1)):
                        q = [np.array([c[0] + x * w * ww, c[1] + y * w * ww]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs = []
                        for e in range(4):
                            a, b = q[e], q[(e + 1) % 4]; m = (a + b) / 2
                            if np.dot(m - c, cam[:2] - m) > 0: fs.append((-np.hypot(*(m - cam[:2])), e, a, b))
                        for _, e, a, b in sorted(fs, key=lambda t: t[0]):
                            P = lambda u, z: M @ (np.array([*(a + (b - a) * u), z * h]) - cam); sh = 2 if e & 1 else 0
                            poly([P(0, z0), P(0, z1), P(1, z1), P(1, z0)], ROCK[sh])
                            for zz in (z0 + .18, z0 + .33): poly([P(0, zz), P(0, zz + .07), P(1, zz + .07), P(1, zz)], ROCK[sh + 1])
                elif kd == 'tree':
                    g = r2.randrange(2); bb([(-.35, 0), (-.25, h * .6), (.25, h * .6), (.35, 0)], STONE[3])
                    for x, y, q, m in ((0, .62, 1, 2), (-.42, .55, .62, 1), (.45, .58, .6, 1), (-.1, .78, .72, g), (.12, .86, .42, 3 if g else 0)):
                        bb([(x * w + q * w * math.cos(k * math.pi / 4), y * h + q * w * .72 * math.sin(k * math.pi / 4)) for k in range(8)], LEAF[m])
                elif kd == 'head':
                    bb([(-w, 0), (-w * 1.05, h * .7), (-w * .7, h), (w * .7, h), (w * 1.05, h * .7), (w, 0)], STONE[1]); bb([(w * .35, 0), (w * .45, h), (w * .7, h), (w * 1.05, h * .7), (w, 0)], STONE[2])
                    bb([(-w * .8, h * .62), (-w * .8, h * .74), (w * .8, h * .74), (w * .8, h * .62)], STONE[3])
                    for x in (-.45, .45): bb([(w * (x - .2), h * .5), (w * (x - .2), h * .62), (w * (x + .2), h * .62), (w * (x + .2), h * .5)], WALL)
                    bb([(-w * .16, h * .3), (-w * .1, h * .62), (w * .1, h * .62), (w * .2, h * .3)], STONE[0]); bb([(-w * .5, h * .14), (-w * .5, h * .22), (w * .5, h * .22), (w * .5, h * .14)], WALL)
                elif kd == 'pyramid':
                    n = 5
                    for k in range(n):
                        wa = w * (1 - k / (n + .6)); z0, z1 = h * k / n, h * (k + 1) / n; q = [np.array([c[0] + x * wa, c[1] + y * wa]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        if z1 < cam[2]: poly([M @ (np.array([*p, z1]) - cam) for p in q], STONE[0])
                        for e in range(4):
                            a, b = q[e], q[(e + 1) % 4]; m = (a + b) / 2
                            if np.dot(m - c, cam[:2] - m) > 0:
                                P = lambda u, z: M @ (np.array([*(a + (b - a) * u), z]) - cam)
                                poly([P(0, z0), P(0, z1), P(1, z1), P(1, z0)], STONE[2 if e & 1 else 0]); poly([P(0, z0), P(0, z0 + h * .035), P(1, z0 + h * .035), P(1, z0)], STONE[3])
                                x = .09 * w / wa; poly([P(.5 - x, z0), P(.5 - x, z1), P(.5 + x, z1), P(.5 + x, z0)], STONE[1 if e & 1 else 3])
                        if z1 >= cam[2] and k == n - 1: bb([(-w * .16, h), (-w * .16, h * 1.16), (w * .16, h * 1.16), (w * .16, h)], STONE[1])
                elif kd == 'volcano':
                    t = w * .2; bb([(-w, 0), (-t * 1.7, h * .7), (-t, h), (t, h), (t * 1.8, h * .66), (w, 0)], ROCK[2]); bb([(t * .3, h), (t, h), (t * 1.8, h * .66), (w, 0), (w * .3, 0)], ROCK[1])
                    bb([(-t * .8, h), (-t * .5, h * .7), (-t * .9, h * .45), (-t * .2, h * .2), (0, h * .47), (t * .1, h * .74), (t * .8, h)], GM['lava'])
                    k = (f // 3 + sd) % 5; bb([(-t * .7, h), (-t * (1 + k * .1), h * 1.12), (0, h * (1.2 + k * .025)), (t * (1.1 - k * .08), h * 1.1), (t * .7, h)], GM['hot'])
                    for q in range(5):
                        y = ((f / 150 + q / 5 + sd % 7 / 7) % 1); x = (q - 2) * .5 * t + y * w * .3; rr = t * (.7 + y * 1.5); bb([(x + rr * math.cos(a * math.pi / 4), h * (1.2 + y * .7) + rr * .6 * math.sin(a * math.pi / 4)) for a in range(8)], SMOKE)
                elif kd == 'fount':
                    bb([(-w * 1.4, 0), (-w * .5, h * .22), (w * .5, h * .22), (w * 1.4, 0)], ROCK[2]); k = (f / 14 + sd % 9 / 9) % 1; y = h * (.35 + .65 * math.sin(k * math.pi))
                    bb([(-w * .4, h * .2), (-w * .25, y * .8), (0, y), (w * .3, y * .75), (w * .4, h * .2)], GM['lava']); bb([(-w * .15, h * .2), (0, y * .8), (w * .15, h * .2)], GM['hot'])
                elif kd == 'spire':         # a tower through the clouds
                    bb([(-w, 0), (-w * .55, h * .8), (-w * .1, h), (w * .1, h), (w * .55, h * .8), (w, 0)], STEEL[0]); bb([(w * .1, 0), (w * .1, h), (w * .55, h * .8), (w, 0)], STEEL[1]); bb([(-.25, h), (0, h * 1.14), (.25, h)], STEEL[2])
                    for k in range(5): y = h * (.42 + k * .09); bb([(-w * .5, y), (-w * .5, y + 1.6), (w * .4, y + 1.6), (w * .4, y)], STEEL[2])
                    bb([(-w * 1.5, h * .7), (-w * 1.2, h * .74), (w * 1.2, h * .74), (w * 1.5, h * .7), (w, h * .67), (-w, h * .67)], STEEL[3])
                elif kd == 'airship':
                    s2 = 1 if sd & 1 else -1; x0 = 10 * math.sin(f / 90 + sd % 7); B2 = lambda p, m: bb([(x * s2 + x0, y) for x, y in p], m)
                    B2([(w * math.cos(k * math.pi / 6), h * .55 * math.sin(k * math.pi / 6) + h) for k in range(12)], STEEL[2]); B2([(w * math.cos(k * math.pi / 6), h * .55 * min(0, math.sin(k * math.pi / 6)) + h) for k in range(12)], STEEL[1])
                    B2([(-w * .95, h * .7), (-w * 1.25, h * 1.7), (-w * .6, h * 1.2)], STEEL[0]); B2([(-w * .3, h * .22), (-w * .24, h * .46), (w * .3, h * .46), (w * .36, h * .22)], STEEL[0])
                elif kd == 'cloud':
                    for x, y, q in ((-.6, .2, .4), (.55, .18, .45), (-.1, .45, .6), (.25, .3, .5)): bb([(w * (x + q * math.cos(k * math.pi / 5)), w * (y + q * .55 * math.sin(k * math.pi / 5))) for k in range(10)], PUFF[0 if y > .25 else 1])
                    bb([(-w * .95, w * .02), (-w * .5, w * .16), (w * .6, w * .16), (w * .98, w * .02), (0, -w * .12)], PUFF[2])
                elif kd == 'island':
                    bb([(-w, 0), (-w * .3, -h * 1.9), (w * .1, -h * 2.6), (w * .5, -h * 1.4), (w, 0)], STEEL[1]); bb([(-w, 0), (-w * .7, h * .3), (w * .7, h * .3), (w, 0)], STEEL[3]); bb([(-w * .3, h * .3), (-w * .2, h * 1.8), (w * .1, h * 1.8), (w * .2, h * .3)], STEEL[0]); bb([(w * .2, h * .3), (w * .3, h * 1.2), (w * .55, h * 1.2), (w * .6, h * .3)], STEEL[2])
                elif kd == 'dome':
                    A, B3, L3 = (CORAL[3], CORAL[1], LINE) if TRACK == 9 else (STEEL[0], STEEL[2], STEEL[1])
                    bb([(w * math.cos(k * math.pi / 8), h * math.sin(k * math.pi / 8)) for k in range(9)], A); bb([(w * (.55 + .3 * math.cos(k * math.pi / 8)), h * .72 * math.sin(k * math.pi / 8)) for k in range(9)][:9], B3 if TRACK == 9 else STEEL[3])
                    for u in (-.5, 0, .5): bb([(w * u - .3, 0), (w * u * .75 - .3, h * .95 * (1 - u * u) ** .5), (w * u * .75 + .3, h * .95 * (1 - u * u) ** .5), (w * u + .3, 0)], L3)
                    bb([(-w * 1.05, 0), (-w * 1.05, h * .12), (w * 1.05, h * .12), (w * 1.05, 0)], L3); bb([(-w * .16, h * .97), (0, h * 1.35), (w * .16, h * .97)], LAMP)
                elif kd == 'coral':
                    m = CORAL[sd % 5 if sd % 5 != 3 else 0]
                    for k in range(5): a1 = (k - 2) * .42 + r2.uniform(-.1, .1); l2 = h * r2.uniform(.6, 1); bb([(-w * .12, 0), (math.sin(a1) * l2 * .5 - w * .14, math.cos(a1) * l2 * .5), (math.sin(a1) * l2 - w * .2, math.cos(a1) * l2), (math.sin(a1) * l2 + w * .2, math.cos(a1) * l2), (math.sin(a1) * l2 * .5 + w * .14, math.cos(a1) * l2 * .5), (w * .12, 0)], m)
                elif kd == 'weed':
                    for k in (-1, 0, 1): x = k * w; q2 = [(x + math.sin(z * 4 + f * .06 + sd % 9 + k) * w * .7 * z, h * z * (1 - abs(k) * .25)) for z in (0, .25, .5, .75, 1)]; bb([(a1 - .45 * (1 - i2 * .2), b1) for i2, (a1, b1) in enumerate(q2)] + [(a1 + .45 * (1 - i2 * .2), b1) for i2, (a1, b1) in reversed(list(enumerate(q2)))], WEED[k & 1])
                elif kd == 'bubble':
                    for k in range(7): z = (f / 110 + k / 7 + sd % 11 / 11) % 1; rr = .5 + z * w * .8; x = math.sin(z * 9 + sd) * w; bb([(x + rr * math.cos(a1 * math.pi / 3), h * z + rr * math.sin(a1 * math.pi / 3)) for a1 in range(6)], LINE if k % 3 else WEED[0])
                elif kd == 'whale':
                    s2 = 1 if sd & 1 else -1; x0 = 14 * math.sin(f / 160 + sd % 7); tl2 = math.sin(f * .09 + sd) * h * .35; B2 = lambda p, m: bb([(x * s2 + x0, y) for x, y in p], m)
                    B2([(w, h * .5), (w * .8, h * .95), (w * .2, h * 1.1), (-w * .5, h * .75), (-w * 1.0, h * .6 + tl2), (-w * .5, h * .42), (w * .1, h * .1), (w * .8, h * .15)], WHALE[0]); B2([(w * .98, h * .42), (w * .3, h * .3), (-w * .3, h * .42), (w * .1, h * .1), (w * .8, h * .15)], WHALE[2])
                    B2([(-w * .95, h * .6 + tl2), (-w * 1.4, h * .95 + tl2 * 1.4), (-w * 1.2, h * .6 + tl2 * 1.2), (-w * 1.4, h * .3 + tl2 * 1.4)], WHALE[0]); B2([(w * .3, h * .3), (0, -h * .35), (w * .1, h * .25)], WHALE[1]); B2([(w * .66, h * .55), (w * .66, h * .66), (w * .76, h * .66), (w * .76, h * .55)], LINE)
                elif kd == 'chimney':
                    bb([(-w * 1.2, 0), (-w * .7, h), (w * .7, h), (w * 1.2, 0)], STEEL[0]); bb([(-w * .8, h * .86), (-w * .76, h * .93), (w * .76, h * .93), (w * .8, h * .86)], STEEL[2]); bb([(-w * .95, h * .5), (-w * .93, h * .54), (w * .93, h * .54), (w * .95, h * .5)], STEEL[1])
                    if sd % 3 == 0: k = (f // 3 + sd) % 3 - 1; bb([(-w * .7, h), (-w * .9, h + 4), (k * 1.6, h + 12), (w * .9, h + 4.5), (w * .7, h)], STEEL[2]); bb([(-w * .35, h), (k * .8, h + 7), (w * .35, h)], ROAD[0])
                    else:
                        for q in range(4): y = (f / 130 + q / 4 + sd % 7 / 7) % 1; rr = w * (.8 + y * 2.2); bb([(y * 9 + rr * math.cos(a1 * math.pi / 4), h + 3 + y * 22 + rr * .7 * math.sin(a1 * math.pi / 4)) for a1 in range(8)], STEEL[1])
                elif kd == 'mill':
                    bb([(-w, 0), (-w, h * .7), (-w * .6, h), (-w * .6, h * .7), (-w * .2, h), (-w * .2, h * .7), (w * .2, h), (w * .2, h * .7), (w * .6, h), (w * .6, h * .7), (w, h), (w, 0)], STEEL[0])
                    for k in range(4): x = w * (-.85 + k * .45); bb([(x, h * .28), (x, h * .55), (x + w * .28, h * .55), (x + w * .28, h * .28)], STEEL[2] if (sd >> k) & 1 or (f // 9 + k + sd) % 5 == 0 else GM['hot'])
                    bb([(-w * .3, 0), (-w * .3, h * .2), (w * .3, h * .2), (w * .3, 0)], GM['melt'])
                elif kd == 'ladle':         # metal pouring
                    for x in (-w * 1.2, w * 1.2): bb([(x - .5, 0), (x - .5, h), (x + .5, h), (x + .5, 0)], STEEL[0])
                    bb([(-w * 1.3, h - 1), (-w * 1.3, h), (w * 1.3, h), (w * 1.3, h - 1)], STEEL[0]); bb([(-w * .6, h * .55), (-w * .75, h * .85), (w * .75, h * .85), (w * .6, h * .55)], STEEL[1]); bb([(-w * .7, h * .8), (-w * .72, h * .87), (w * .72, h * .87), (w * .7, h * .8)], STEEL[2])
                    k = .25 * math.sin(f * .4 + sd); bb([(w * .55, h * .82), (w * .8 + k, h * .5), (w * .75 + k, 0), (w * 1.05 + k, 0), (w * 1.0, h * .55), (w * .72, h * .87)], STEEL[2])
                    for q in range(5): a1 = (f * .7 + q * 77 + sd) % 10; bb([(w * .9 + (q - 2) * a1 * .5, a1 * (1.4 - a1 * .12) + .1), (w * .9 + (q - 2) * a1 * .5, a1 * (1.4 - a1 * .12) + .8), (w * .9 + (q - 2) * a1 * .5 + .7, a1 * (1.4 - a1 * .12) + .4)], LINE)
                elif kd == 'mirror':
                    bb([(-.3, 0), (-.3, h * .5), (.3, h * .5), (.3, 0)], STEEL[1]); k = r2.uniform(-.5, .5); bb([(-w, h * .3), (-w + k, h), (w + k, h), (w, h * .3)], STEEL[0])
                    z = (f / 70 + sd % 13 / 13) % 1.6; 
                    if z < 1: bb([(-w + 2 * w * z, h * .3), (-w + 2 * w * z + k, h), (min(w, -w + 2 * w * z + w * .45) + k, h), (min(w, -w + 2 * w * z + w * .45), h * .3)], STEEL[2])
                    bb([(-w, h * .3), (-w, h * .36), (w, h * .36), (w, h * .3)], STEEL[1])
                elif kd == 'beacon':        # the light all the mirrors make
                    bb([(-w, 0), (-w * .5, h), (w * .5, h), (w, 0)], STEEL[1]); bb([(-w * 1.2, h), (-w * 1.4, h * 1.12), (w * 1.4, h * 1.12), (w * 1.2, h)], STEEL[0]); k = 1 + .25 * math.sin(f * .3 + sd)
                    for a1 in range(6): t2 = a1 * math.pi / 3 + f * .01; bb([(math.cos(t2 + .16) * w, h * 1.2 + math.sin(t2 + .16) * w), (math.cos(t2) * w * 4.2 * k, h * 1.2 + math.sin(t2) * w * 4.2 * k), (math.cos(t2 - .16) * w, h * 1.2 + math.sin(t2 - .16) * w)], STEEL[2])
                    bb([(math.cos(a1 * math.pi / 5) * w * 1.3, h * 1.2 + math.sin(a1 * math.pi / 5) * w * 1.3) for a1 in range(10)], STEEL[2])
                elif kd == 'shard':
                    bb([(-w * .8, 0), (-w * .3, h), (w * .1, h * .7), (w * .7, 0)], STEEL[0]); bb([(w * .1, 0), (-w * .3, h), (w * .1, h * .7), (w * .7, 0)], STEEL[3]); bb([(w * .3, 0), (w * .75, h * .55), (w * 1.1, 0)], STEEL[2])
                elif kd == 'core':          # a block with its lights running
                    m = sd % 3; bb([(-w, 0), (-w, h), (w, h), (w, 0)], CORE[m % 2]); e = .35 + dist * .004
                    for x0, y0, x1, y1 in ((-w, 0, -w + e, h), (w - e, 0, w, h), (-w, h - e, w, h)): bb([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], CORE[2 if m else 3])
                    for k in range(int(h / 6)): x = w * (((sd >> k) % 7) / 7 * 1.3 - .8); on = (f // 6 + (sd >> k)) % 4; bb([(x, k * 6 + 2), (x, k * 6 + 3.4), (x + w * (.3 + on * .18), k * 6 + 3.4), (x + w * (.3 + on * .18), k * 6 + 2)], CORE[3 if on < 3 else 2])
                elif kd == 'node':
                    bb([(-.2, 0), (-.2, h), (.2, h), (.2, 0)], CORE[2]); y = (f / 40 + sd % 9 / 9) % 1 * h; bb([(-.8, y), (0, y + 1.1), (.8, y), (0, y - 1.1)], CORE[3]); bb([(-w * 1.6, h), (0, h + w * 1.6), (w * 1.6, h), (0, h - w * 1.6)], CORE[3])
                elif kd == 'panel':
                    bb([(-w * 2.2, h * .2), (-w * 1.9, h), (w * 1.9, h), (w * 2.2, h * .2)], STEEL[0])
                    for u in (-.5, 0, .5): bb([(w * 2.1 * u - .25, h * .2), (w * 1.9 * u - .25, h), (w * 1.9 * u + .25, h), (w * 2.1 * u + .25, h * .2)], WALL)
                    bb([(-w * 2.1, h * .57), (-w * 2.1, h * .62), (w * 2.1, h * .62), (w * 2.1, h * .57)], WALL); z = (f / 90 + sd % 13 / 13) % 1.5
                    if z < 1: bb([(w * (-1.9 + 3.4 * z), h * .2), (w * (-1.8 + 3.2 * z), h), (w * (-1.5 + 3.2 * z), h), (w * (-1.6 + 3.4 * z), h * .2)], STEEL[2])
                    bb([(-.5, -h * .3), (-.5, h * .2), (.5, h * .2), (.5, -h * .3)], STEEL[1])
                elif kd == 'gate':          # a broken ring
                    rr = w * 1.5; g2 = f * .012 + sd % 7
                    for a1 in range(9):
                        t0, t1 = g2 + a1 * .6, g2 + a1 * .6 + .5; bb([(rr * math.cos(t0), h + rr * math.sin(t0)), (rr * math.cos(t1), h + rr * math.sin(t1)), (rr * .72 * math.cos(t1), h + rr * .72 * math.sin(t1)), (rr * .72 * math.cos(t0), h + rr * .72 * math.sin(t0))], STEEL[2 if a1 % 3 == 0 else a1 & 1])
                elif kd == 'module':
                    bb([(-w, 0), (-w, h * .5), (w, h * .5), (w, 0)], STEEL[0]); bb([(w * .3, 0), (w * .3, h * .5), (w, h * .5), (w, 0)], STEEL[1])
                    for k in range(1, int(h / 5)): bb([(-w * .8, k * 2.4), (-w * .8, k * 2.4 + .9), (w * .1, k * 2.4 + .9), (w * .1, k * 2.4)], STEEL[2])
                    bb([(-.4, h * .5), (-.3, h), (.3, h), (.4, h * .5)], STEEL[2]); bb([(-w * 2.4, h * .7), (-w * 2.4, h * .9), (-w * .3, h * .9), (-w * .3, h * .7)], STEEL[3]); bb([(w * .3, h * .7), (w * .3, h * .9), (w * 2.4, h * .9), (w * 2.4, h * .7)], STEEL[3])
                    if f // 8 + sd & 3 == 0: bb([(-.8, h), (-.8, h + 1.4), (.8, h + 1.4), (.8, h)], LAMP)
                elif kd == 'dish':
                    bb([(-.6, -h * .4), (-.6, 0), (.6, 0), (.6, -h * .4)], STEEL[1]); bb([(w * 1.3 * math.cos(k * math.pi / 5), w * (1 + .9 * math.sin(k * math.pi / 5))) for k in range(10)], STEEL[2]); bb([(w * 1.0 * math.cos(k * math.pi / 5), w * (1.05 + .65 * math.sin(k * math.pi / 5))) for k in range(10)], STEEL[0]); bb([(-.5, w), (0, w * 2.1), (.5, w)], STEEL[2])
                elif kd == 'rockf':
                    q = [(w * r2.uniform(.7, 1.1) * math.cos(k * math.pi / 4), w * r2.uniform(.6, .9) * math.sin(k * math.pi / 4)) for k in range(8)]; bb(q, STEEL[1]); bb([(x * .55 - w * .2, y * .55 + w * .16) for x, y in q], STEEL[3])
                continue
            q = [np.array([c[0] + a * w, c[1] + b * w]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            fs = []
            for e in range(4):
                a, b = q[e], q[(e + 1) % 4]; m = (a + b) / 2; nrm = m - c
                if np.dot(nrm, cam[:2] - m) > 0: fs.append((-np.hypot(*(m - cam[:2])), e, a, b))
            for _, e, a, b in sorted(fs, key=lambda t: t[0]):
                P = lambda u, z: M @ (np.array([*(a + (b - a) * u), z]) - cam)
                poly([P(0, 0), P(0, h), P(1, h), P(1, 0)], BLD_A if e & 1 else BLD_B)
                if dist < 170:
                    r2 = random.Random(sd + e)
                    for zz in range(1, int(h / 5)):
                        for u in (.18, .58):
                            if r2.random() < .45: poly([P(u, zz * 5), P(u, zz * 5 + 2), P(u + .25, zz * 5 + 2), P(u + .25, zz * 5)], WIN)
            continue
        j = o; a, b = V[j], V[j + 1]; i = int(idx[j])
        if (a[[KI['el'], KI['er'], KI['ol'], KI['or'], KI['a2']], 2] < NEAR).all() and (b[[KI['el'], KI['er'], KI['ol'], KI['or'], KI['a2']], 2] < NEAR).all(): continue
        def q(k0, k1, m): poly([a[KI[k0]], a[KI[k1]], b[KI[k1]], b[KI[k0]]], m)
        alt = (i // 2) & 1; tn = tunnel(i); dk = deck(i); over = (cam - C[i]) @ U3[i] > .2 or j < 3 and not view
        if cliff(i) and not tn:
            if TRACK in (1, 7):     # flat layers of rock, with a shadowed crack now and then
                for sd2 in 'LR':
                    q(sd2 + 'c3', sd2 + 'c4', ROCK[0])
                    for k, (n0, n1) in enumerate((('c0', 'c1'), ('c1', 'c2'), ('c2', 'c3'))):
                        A0, A1, B0, B1 = a[KI[sd2 + n0]], a[KI[sd2 + n1]], b[KI[sd2 + n0]], b[KI[sd2 + n1]]
                        for t0, t1, m in ((0, .62, ROCK[0] if (i // 3 + k) % 4 else ROCK[2]), (.62, 1, ROCK[4] if k < 2 else ROCK[1])):
                            poly([A0 + (A1 - A0) * t0, A0 + (A1 - A0) * t1, B0 + (B1 - B0) * t1, B0 + (B1 - B0) * t0], m)
            else:
              for sd2 in 'LR':
                q(sd2 + 'c3', sd2 + 'c4', ROCK[0]); q(sd2 + 'c0', sd2 + 'c1', ROCK[3 if i % 3 else 2]); q(sd2 + 'c1', sd2 + 'c2', ROCK[1 if i % 5 else 2]); q(sd2 + 'c2', sd2 + 'c3', ROCK[2 if i % 4 else 0])
        if TRACK == 4 and stacks(i):        # a wall of containers each side
            for sd2, side, o in (('l', 0, -10.5), ('r', 1, 10.5)):
                j2 = (i + 1) % NS; n2 = levels(i, side); pr = levels(i - 1, side) if stacks(i - 1) else 0
                P = lambda n, oo, z: M @ (np.array([*(C[n, :2] + RT[n] * oo), z]) - cam)
                for z in range(n2):
                    mm = BOX[random.Random(i // 4 * 10 + z + side * 5).randrange(5)]; z0 = z * 3.4
                    poly([P(i, o, z0), P(i, o, z0 + 3.4), P(j2, o, z0 + 3.4), P(j2, o, z0)], mm); poly([P(i, o, z0), P(i, o, z0 + .5), P(j2, o, z0 + .5), P(j2, o, z0)], EDGE)
                    if i % 4 == 0: poly([P(i, o, z0), P(i, o, z0 + 3.4), P(i, o, z0 + 3.4) * .9 + P(j2, o, z0 + 3.4) * .1, P(i, o, z0) * .9 + P(j2, o, z0) * .1], EDGE)
                    if z >= pr: poly([P(i, o, z0 + .4), P(i, o, z0 + 3.4), P(i, o * 1.9, z0 + 3.4), P(i, o * 1.9, z0 + .4)], BOX[3])
        if bridge(i):                       # no banks: the deck hangs over the water
            h0, h1 = CAB[i], CAB.get(i + 1, CAB[i])
            for o in (-6.3, 6.3):
                P = lambda n, oo, z: M @ (np.array([*(C[n % NS, :2] + RT[n % NS] * oo), C[n % NS, 2] + z]) - cam)
                poly([P(i, o, h0), P(i, o, h0 + .7), P(i + 1, o, h1 + .7), P(i + 1, o, h1)], STEEL[0])
                if i % 3 == 0: poly([P(i, o - .12, 1), P(i, o - .12, h0), P(i, o + .12, h0), P(i, o + .12, 1)], STEEL[1])
                if i in TOWERS: poly([P(i, o - .9, -C[i, 2]), P(i, o - .7, 27), P(i, o + .7, 27), P(i, o + .9, -C[i, 2])], STEEL[1]); poly([P(i, o - .8, 27), P(i, o - .8, 28.2), P(i, o + .8, 28.2), P(i, o + .8, 27)], LAMP)
            if i in TOWERS:
                for z in (9.5, 17, 24): poly([P(i, -6.3, z), P(i, -6.3, z + 1.5), P(i, 6.3, z + 1.5), P(i, 6.3, z)], STEEL[1])
        elif dk:                            # a deck in the air: its sides, and legs to the ground
            if i % 12 == 0 and U3[i, 2] > .8 and C[i, 2] > 7 and not SPACE and not WILD[i]:
                P = lambda oo, z: M @ (np.array([*(C[i, :2] + RT[i] * oo + T[i, :2] * 0), z]) - cam)
                for o in (-4, 4): poly([P(o - .7, 0), P(o - .5, C[i, 2] - .6), P(o + .5, C[i, 2] - .6), P(o + .7, 0)], BEAM)
                poly([P(-4, C[i, 2] * .55), P(-4, C[i, 2] * .55 + 1), P(4, C[i, 2] * .55 + 1), P(4, C[i, 2] * .55)], BEAM)
        elif not tn: q('gl', 'ol', SKIRT); q('gr', 'or', SKIRT)
        if tn and not over: q('t0', 't1', TW[alt]); q('t4', 't5', TW[alt])
        if dk and not over:                 # seen from below
            if not tn: q('el', 'ol', RAIL[alt]); q('er', 'or', RAIL[alt])
            q('ul', 'vl', UNDER[1]); q('ur', 'vr', UNDER[1]); q('vl', 'vr', UNDER[alt])
            if i % 4 == 0: poly([a[KI['ul']], a[KI['ur']], a[KI['ur']] * .7 + b[KI['ur']] * .3, a[KI['ul']] * .7 + b[KI['ul']] * .3], BEAM)
            continue
        if tn:
            q('t0', 't1', TW[alt]); q('t4', 't5', TW[alt]); q('t1', 't2', TC[alt]); q('t3', 't4', TC[alt]); q('t2', 't3', TC[1])
            q('w0', 'w1', RAIL[0]); q('w2', 'w3', RAIL[0])
            if i % 4 < 2: q('l0', 'l1', LAMP)
        q('el', 'er', ROAD[0]); q('el', 'll', LINE if (i & 3) < 3 else RAIL[1]); q('lr', 'er', LINE if (i & 3) < 3 else RAIL[1])
        if i % 8 == 0: poly([a[KI['ll']], a[KI['lr']], a[KI['lr']] * .86 + b[KI['lr']] * .14, a[KI['ll']] * .86 + b[KI['ll']] * .14], JOINT)
        pd = pad_at(i); ln = lane_at(i)
        if i == 1:
            for k in range(8):
                A = lambda v, u: v[KI['el']] * (1 - u) + v[KI['er']] * u
                for h in (0, 1):
                    L = lambda u, t: A(a, u) * (1 - t) + A(b, u) * t
                    poly([L(k / 8, h * .3), L((k + 1) / 8, h * .3), L((k + 1) / 8, h * .3 + .3), L(k / 8, h * .3 + .3)], CHK[(k + h) & 1])
        if (i & 3) < 2 and ln != 2: q('d0', 'd1', DASH)
        if ln:                              # bars across it
            l, rr = 'v%d0' % ln, 'v%d1' % ln; q(l, rr, LANE[(i // 2) & 1])
            if (i // 2) & 1 == 0:           # a chevron cut out of the bright one
                l, rr = KI[l], KI[rr]; md = lambda v: (v[l] + v[rr]) / 2; poly([a[l], md(a * .45 + b * .55), a[rr], md(a)], LANE[1])
        if pd:
            l, rr = KI['p%d0' % pd], KI['p%d1' % pd]; mid = lambda v: (v[l] + v[rr]) / 2
            poly([a[l], a[rr], b[rr], b[l]], PAD)
            c = a * .45 + b * .55                                   # a bright arrowhead
            poly([a[l], mid(c), a[rr], mid(b)], LINE)
        if not tn:
            q('el', 'ml', WALL); q('mr', 'er', WALL); q('ml', 'ol', RAIL[alt]); q('mr', 'or', RAIL[alt])
        g = i in GANTRY or i in RINGS
        if g or tunnel(i) and not tunnel(i - 1):
            for n0, n1 in (('0', '1'), ('1', '2'), ('2', '3'), ('3', '4'), ('4', '5')):
                poly([a[KI['t' + n0]], a[KI['a' + n0]], a[KI['a' + n1]], a[KI['t' + n1]]], ARCH2 if g and n0 in '13' else ARCH)
    a = np.asarray(im)
    if view: return a, None
    # ---- race data
    mx, my, mask, tl = [], [], 0, []
    for k, g in enumerate(KNOTS):
        z = s + SHIPZ - 3.0 + g * D; p = M @ (at(z) - cam); r = M @ rightat(z)
        t = int(round(math.degrees(math.atan2(r[1], r[0])) / 11.25)); tl.append(max(-8, min(7, t)))
        if p[2] < .5: mx.append(0); my.append(0); continue
        x, y = p[0] / p[2] * FX, HORIZON - p[1] / p[2] * FY
        if not k and y > 60: y = 60 + (y - 60) * .16      # the player's craft stays on the picture where the road dips under it
        mx.append(max(-127, min(127, round(x)))); my.append(max(0, min(100, round(y))))
        px, py = int((W / 2 + x) * SS), int((y - ROW0) * SS)
        if abs(x) < 127 and 0 <= px < W * SS and any(0 <= q < H * SS and a[q, px] in ROADM for q in range(py - 3, py + 4)): mask |= 1 << k
    sc = int((s + SHIPZ - 3.0) / SL) % NS; tl = [v & 15 for v in tl]
    meta = bytes([v & 255 for v in mx] + my + [mask & 255, mask >> 8, int(BEND[f]) & 255, pad_at(sc), heard(sc), lane_at(sc)] + [tl[k] | tl[k + 1] << 4 for k in range(0, 10, 2)]).ljust(32, b'\0')
    return a, meta

def frame(f, **k):
    """-> 64x128 array of VZ colour codes, race data"""
    a, meta = frame_ids(f, **k)
    a = a.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H * W, SS * SS)
    cnt = np.zeros((H * W, len(MAT)), np.float32)
    for k in range(SS * SS): cnt[np.arange(H * W), a[:, k]] += 1
    m = (cnt * MW).argmax(1).reshape(H, W)
    by = np.tile(BAYER, (H // 4, W // 4))
    return np.where(by < MN[m], MB[m], MA[m]).astype(np.uint8), meta

def pack(p):
    b = (p[:, 0::4] << 6) | (p[:, 1::4] << 4) | (p[:, 2::4] << 2) | p[:, 3::4]      # 64 x 32
    return b.reshape(64, 16, 2).transpose(1, 0, 2).astype(np.uint8).tobytes()
def work(f):
    p, meta = frame(f); b = bytearray(pack(p))
    for k in range(16): b[k * 128 + 126:k * 128 + 128] = meta[k * 2:k * 2 + 2]
    return bytes(b)

RGB = np.array([[(0x30, 0xD2, 0), (0xC1, 0xE5, 0), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)],
                [(0xBF, 0xC8, 0xAD), (0x41, 0xAF, 0x71), (0xC8, 0x4E, 0xF0), (0xD4, 0x7F, 0)]], np.uint8)[COLOURS]
def pattern():
    b = bytearray(b'VZTILT01'); x = 0xACE1
    while len(b) < 2048:
        x ^= (x << 7) & 0xFFFF; x ^= x >> 9; x ^= (x << 8) & 0xFFFF; b.append(x & 255)
    return bytes(b)
def bends():
    r = np.array([bend(f * D) for f in range(N)]); r = np.convolve(np.concatenate([r[-12:], r, r[:12]]), np.ones(25) / 25, 'valid')
    return np.clip(np.round(r * 34), -16, 16).astype(int)
BEND = bends()

def film():
    with Pool() as p: return b''.join(p.map(work, range(N), 16))

if __name__ == '__main__':
    if '--film' in sys.argv: b = film(); open(sys.argv[-1], 'wb').write(b); sys.exit()
    if '--preview' in sys.argv:
        a0 = int(os.environ.get('FROM', 0)); a1 = int(os.environ.get('TO', N)); fs = [int(a0 + i * (a1 - a0) / 20) for i in range(20)]
        sheet = Image.new('RGB', (5 * 260, 4 * 196))
        for k, f in enumerate(fs):
            pp, me = frame(f)
            sheet.paste(Image.fromarray(RGB[pp]).resize((256, 192), 0), (k % 5 * 260, k // 5 * 196)); ImageDraw.Draw(sheet).text((k % 5 * 260 + 3, k // 5 * 196 + 2), '%d  u%.1f' % (f, UU[int(f * D / FINE)]), fill=(255, 255, 255))
        sheet.save(sys.argv[-1])
    if '--preview' in sys.argv or '--map' in sys.argv:
        fl = ~WILD; d2 = np.linalg.norm(C[:, None, :2] - C[None, :, :2], axis=2); far = np.abs(np.subtract.outer(np.arange(NS), np.arange(NS))); far = np.minimum(far, NS - far); d2[far <= 45] = 999; d2[~fl] = 999; d2[:, ~fl] = 999
        b2 = abs(BEND); k = np.unravel_index(d2.argmin(), d2.shape); print('track', TRACK, 'n', N, 'scale %.2f' % SC, 'closest approach %.0f m (u %.1f, %.1f)' % (d2.min(), SU[k[0]], SU[k[1]]), 'mean bend %.1f' % b2.mean(), 'over 11: %d%%' % (100 * (b2 > 11).mean()), 'slope %.2f' % abs(TF[~INLOOP, 2]).max(), 'pads', len(PADS), 'gantries', len(GANTRY))
    if '--map' in sys.argv:
        im = Image.new('RGB', (900, 700), 'white'); dr = ImageDraw.Draw(im); lo, hi = C[:, :2].min(0), C[:, :2].max(0); k = min(860 / (hi - lo)[0], 500 / (hi - lo)[1]); q = lambda p: (20 + (p[0] - lo[0]) * k, 520 - (p[1] - lo[1]) * k)
        for i in range(NS): dr.line([q(C[i]), q(C[(i + 1) % NS])], width=4, fill='red' if WILD[i] else 'black' if IS_T[i] else 'blue' if IS_O[i] else 'orange' if IS_C[i] else 'green'); dr.line([(20 + i * 860 / NS, 690), (20 + i * 860 / NS, 690 - C[i, 2])], fill='grey')
        for i in range(NCP): dr.text(q(C[sec(i)]), str(i), fill='black')
        im.save(sys.argv[-1])
