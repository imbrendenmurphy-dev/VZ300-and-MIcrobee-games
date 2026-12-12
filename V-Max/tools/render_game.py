#!/usr/bin/env python3
"""Pre-renders V-MAX's circuits. GW_TRACK in the environment picks one: 0 city, 1 canyon, 2 coast, 3 polar, 4 harbour.
py render_game.py --film out.bin       the whole lap
py render_game.py --preview out.png    a contact sheet
A picture is 2048 bytes: 16 strips of 2 bytes x 64 rows (virtual rows 8..71). The last row of the strips holds
32 bytes of race data instead of picture (the program copies row 70 over it):
  0-9    screen x of the road's middle, from the centre, at 10 distances ahead of the ship (signed)
  10-19  screen row of the road there
  20-21  bit k set = the road at distance k can be seen
  22     bend, -16..16    23  boost pad under the ship: 0 none, 1 left, 2 middle, 3 right    24  1 in a tunnel, 2 under a gantry"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw
from multiprocessing import Pool

N = 2040; D = 1.6; LAP = N * D
W, H, SS = 128, 64, 3
ROW0 = 8                      # virtual row of the first stored row
HORIZON = 27                  # virtual row of the horizon on the flat
FX = 78.0; FY = FX * 2 / 3    # VZ pixels are 2 wide x 3 high
CAMH = 3.4; NEAR = 0.6; FAR = 330.0
G, Y, B, R = 0, 1, 2, 3        # colour set 0: green, yellow, blue, red
BU, CY, MG, OR = 0, 1, 2, 3    # colour set 1: buff, cyan, magenta, orange
TRACK = int(os.environ.get('GW_TRACK', '0'))
COLOURS = (0, 1, 0, 1, 0)[TRACK]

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
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
MA = np.array([m[0] for m in MAT]); MB = np.array([m[1] for m in MAT])
MN = np.array([m[2] for m in MAT]); MW = np.array([m[3] for m in MAT])

# ---------------------------------------------------------------- the circuit: closed Catmull-Rom, x, y, height
CP = [(0, 0, 4), (0, 150, 4), (-60, 260, 8), (-30, 380, 16), (110, 420, 22), (200, 330, 18), (180, 200, 8), (270, 120, 4),
      (380, 190, 4), (390, 330, 10), (500, 420, 20), (630, 360, 26), (640, 220, 18), (540, 130, 8), (560, 0, 4),
      (660, -90, 4), (600, -220, 12), (450, -230, 18), (370, -130, 12), (250, -90, 5), (190, -200, 4), (60, -210, 4)]
if TRACK == 1:
    CP = [(0, 0, 6), (0, 140, 6), (50, 250, 14), (160, 290, 24), (230, 210, 30), (200, 110, 22), (290, 50, 14), (400, 110, 8),
          (380, 230, 8), (440, 340, 16), (570, 350, 26), (650, 250, 30), (600, 140, 20), (690, 40, 10), (660, -100, 6),
          (530, -130, 6), (450, -50, 12), (330, -70, 18), (290, -190, 14), (150, -220, 8), (40, -140, 6)]
if TRACK == 2:
    CP = [(0, 0, 5), (0, 180, 5), (-50, 300, 8), (20, 430, 14), (150, 440, 16), (230, 330, 10), (340, 290, 5), (440, 380, 5),
          (580, 400, 9), (680, 300, 13), (640, 170, 12), (700, 50, 6), (660, -100, 5), (530, -130, 7), (440, -40, 12), (330, -50, 14),
          (280, -180, 8), (130, -210, 5), (30, -130, 5)]
if TRACK == 3:
    CP = [(0, 0, 5), (0, 200, 5), (-40, 330, 12), (60, 440, 22), (190, 400, 28), (210, 270, 20), (310, 200, 10), (420, 270, 5),
          (430, 400, 8), (560, 460, 16), (660, 370, 24), (620, 230, 26), (500, 170, 16), (520, 50, 6), (640, -20, 5),
          (650, -170, 10), (510, -240, 18), (380, -170, 20), (250, -230, 10), (90, -210, 5)]
if TRACK == 4:
    CP = [(0, 0, 4), (0, 160, 4), (-50, 280, 4), (10, 400, 5), (150, 430, 5), (270, 370, 4), (300, 240, 4), (400, 170, 6), (520, 220, 14),
          (640, 290, 24), (770, 280, 26), (840, 170, 18), (820, 40, 8), (700, -10, 4), (640, -120, 4), (500, -150, 5), (420, -50, 5), (290, -20, 4),
          (240, -140, 4), (110, -210, 4), (10, -140, 4)]
def catmull(p, per=400):
    out = []; n = len(p)
    for i in range(n):
        a, b, c, d = (np.array(p[(i + k) % n], float) for k in (-1, 0, 1, 2))
        for t in np.arange(per) / per:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
pts = catmull(CP)
seg = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1); total = seg.sum()
pts[:, :2] *= LAP / total
seg = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1); total = seg.sum()
cum = np.concatenate([[0], np.cumsum(seg)]); ring = np.vstack([pts, pts[:1]])
def at(s):
    s = np.mod(np.asarray(s, float) / LAP, 1.0) * total
    return np.stack([np.interp(s, cum, ring[:, k]) for k in range(3)], -1)
def tangent(s):
    v = at(np.asarray(s) + 2.0) - at(np.asarray(s) - 2.0)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)

NS = 816; SL = LAP / NS        # cross-sections, about 4 m apart
S = np.arange(NS) * SL
C = at(S); T = tangent(S); RT = np.stack([T[:, 1], -T[:, 0]], -1); RT /= np.linalg.norm(RT, axis=1, keepdims=True)
HW = 4.3
PROF = {'gl': (-8, None), 'ol': (-5.5, 1.4), 'ml': (-5.0, .75), 'el': (-HW, 0), 'll': (-HW + .5, 0), 'd0': (-.16, 0),
        'd1': (.16, 0), 'lr': (HW - .5, 0), 'er': (HW, 0), 'mr': (5.0, .75), 'or': (5.5, 1.4), 'gr': (8, None),
        'p10': (-2.9, 0), 'p11': (-.9, 0), 'p20': (-1, 0), 'p21': (1, 0), 'p30': (.9, 0), 'p31': (2.9, 0),
        't0': (-5.6, 0), 't1': (-5.6, 4.2), 't2': (-3.2, 6.6), 't3': (3.2, 6.6), 't4': (5.6, 4.2), 't5': (5.6, 0),
        'a0': (-6.8, 0), 'a1': (-6.8, 4.8), 'a2': (-3.8, 7.9), 'a3': (3.8, 7.9), 'a4': (6.8, 4.8), 'a5': (6.8, 0),
        'l0': (-.9, 6.55), 'l1': (.9, 6.55), 'w0': (-5.5, 2.3), 'w1': (-5.5, 2.8), 'w2': (5.5, 2.3), 'w3': (5.5, 2.8)}
for k, v in {'c0': (7, None), 'c1': (8.5, 0), 'c2': (10, 0), 'c3': (12, 0), 'c4': (24, 0)}.items():   # cliffs, heights below
    PROF['L' + k] = (-v[0], v[1]); PROF['R' + k] = v
KEYS = list(PROF); KI = {k: i for i, k in enumerate(KEYS)}
XS = np.zeros((NS, len(KEYS), 3))
for k, (o, h) in PROF.items():
    XS[:, KI[k], :2] = C[:, :2] + RT * o
    XS[:, KI[k], 2] = 0 if h is None else C[:, 2] + h
TUN = [(150, 205), (470, 520)]
CLIFF = []
if TRACK == 1: TUN = [(236, 262), (560, 590)]; CLIFF = [(70, 235), (262, 330), (430, 559), (590, 700)]
if TRACK == 2: TUN = [(285, 318)]
if TRACK == 3: TUN = [(118, 165), (395, 420), (640, 690)]; CLIFF = [(220, 275), (520, 570)]
BRIDGE = []; STACKS = []
if TRACK == 4: TUN = [(505, 545)]; BRIDGE = [(268, 412)]; STACKS = [(62, 118), (590, 650)]; TOWERS = {300, 380}
def bridge(i): return any(a <= i < b for a, b in BRIDGE)
def stacks(i): return any(a <= i < b for a, b in STACKS)
if BRIDGE:          # the main cables: high at the towers, low between them
    t0, t1 = sorted(TOWERS); CAB = {}
    for i in range(*BRIDGE[0]):
        d = (i - t0) / (t1 - t0); CAB[i] = 4.5 + 21 * (2 * d - 1) ** 2 if 0 <= d <= 1 else 25.5 - 23 * min(1, (t0 - i) / 32 if d < 0 else (i - t1) / 32)
def levels(i, side):                    # how many containers high the wall is here: one is 4 sections long
    return random.Random(i // 4 * 2 + side + 99).choice((2, 3, 3, 4, 5))
if CLIFF:
    cr = np.random.RandomState(7)
    for side in 'LR':
        h = np.interp(np.arange(NS), np.arange(0, NS + 6, 6), cr.uniform(9, 24 if TRACK == 1 else 15, NS // 6 + 1)) + cr.uniform(-1.2, 1.2, NS)
        for a, b in CLIFF:
            for i in range(a, b + 1):
                e = min(1, .25 + (i - a) / 8) * min(1, .25 + (b - i) / 8)
                for k, u in (('c1', .34), ('c2', .68), ('c3', 1), ('c4', .9)): XS[i, KI[side + k], 2] = C[i, 2] * (.5 if k == 'c1' else 1) + h[i] * u * e
def cliff(i): return any(a <= i < b for a, b in CLIFF)
def tunnel(i): return any(a <= i < b for a, b in TUN)
GANTRY = {1, 110, 290, 400, 610, 720}
PADS = {60: 2, 100: 1, 185: 3, 250: 2, 330: 1, 385: 3, 440: 2, 500: 1, 560: 3, 640: 2, 700: 1, 770: 3}   # section: side
if TRACK == 1:
    GANTRY = {1, 340, 415, 720, 780}
    PADS = {40: 2, 105: 3, 165: 1, 225: 2, 300: 3, 350: 1, 420: 2, 500: 1, 555: 3, 630: 2, 705: 1, 760: 3}
if TRACK == 2:
    GANTRY = {1, 130, 250, 380, 480, 600, 730}
    PADS = {50: 1, 120: 3, 190: 2, 270: 1, 330: 3, 400: 2, 460: 3, 530: 1, 610: 2, 680: 3, 740: 1}
if TRACK == 3:
    GANTRY = {1, 90, 205, 330, 480, 610, 740}
    PADS = {55: 3, 112: 2, 180: 1, 240: 3, 310: 2, 370: 1, 450: 3, 510: 2, 590: 1, 660: 2, 720: 3, 780: 1}
if TRACK == 4:
    GANTRY = {1, 60, 190, 455, 588, 720}
    PADS = {45: 1, 95: 2, 160: 3, 225: 1, 290: 2, 345: 3, 400: 1, 470: 2, 525: 2, 575: 3, 625: 1, 690: 3, 750: 2}
def pad_at(i): return next((v for k, v in PADS.items() if k <= i < k + 4), 0)

def heard(i): return 1 if tunnel(i) else 2 if i in GANTRY else 0      # for the sound: in a tunnel, under a gantry

def yaw(v): return math.atan2(v[0], v[1])
def bend(s):
    d = yaw(tangent(s + 24)) - yaw(tangent(s + 2))
    return (d + math.pi) % (2 * math.pi) - math.pi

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
ROADM = set(ROAD) | {LINE, DASH, JOINT, PAD, *CHK}
def frame_ids(f):
    s = f * D; cam = at(s - 3.0); fw = tangent(s + 5.0)
    cam = cam + np.array([0, 0, CAMH])
    ya = yaw(fw); pit = math.atan2(fw[2], math.hypot(fw[0], fw[1])) * 0.8
    cy, sy, cp, sp = math.cos(ya), math.sin(ya), math.cos(pit), math.sin(pit)
    M = np.array([[cy, -sy, 0], [-sy * sp, -cy * sp, cp], [sy * cp, cy * cp, sp]])   # right, up, forward
    im = Image.new('L', (W * SS, H * SS), SKY[0]); dr = ImageDraw.Draw(im)
    def sx(x): return (W / 2 + x) * SS
    def syy(y): return (HORIZON - ROW0 - y) * SS
    def poly(p3, m):
        p3 = [list(q) for q in p3]
        if all(q[2] >= NEAR for q in p3): p = p3
        else:
            p = clip(p3)
            if len(p) < 3: return
        dr.polygon([(max(-4000, min(4000, sx(q[0] / q[2] * FX))), max(-4000, min(4000, syy(q[1] / q[2] * FY)))) for q in p], fill=m)
    hz = syy(math.tan(-pit) * FY)
    for k, up in enumerate(UPS):
        dr.rectangle([0, hz - up * SS, W * SS, hz], fill=SKY[k + 1])
    def skyx(h): return sx(math.tan(h) * FX)
    def ahead(h):
        d = (h - ya + math.pi) % (2 * math.pi) - math.pi
        return d if abs(d) < 1.2 else None
    if TRACK in (3, 4):
        st = random.Random(5)
        for _ in range(130 if TRACK == 3 else 90):
            d = ahead(st.uniform(0, 2 * math.pi)); u = st.uniform(6, 30)
            if d is not None: x, y = int(skyx(d) / SS) * SS, int((hz - u * SS) / SS) * SS; dr.rectangle([x, y, x + SS - 1, y + SS - 1], fill=STAR)
        for m, base, amp in ((AURORA[1], 13, 3.0), (AURORA[0], 15, 2.4)) if TRACK == 3 else ():
            up = []; dn = []
            for x in range(0, W * SS + 1, 6):
                a2 = ya + math.atan((x / SS - W / 2) / FX); c2 = base + amp * math.sin(2 * a2 + .6) + 1.3 * math.sin(9 * a2)
                t2 = max(0, 2.6 * math.sin(3 * a2 + base)) * (1.5 if m == AURORA[1] else .7)
                up.append((x, hz - (c2 + t2) * SS)); dn.append((x, hz - (c2 - t2) * SS))
            dr.polygon(up + dn[::-1], fill=m)
    if SUN:
        d = ahead(SUN[0])
        if d is not None: x = skyx(d); u = hz - SUN[1] * SS; dr.ellipse([x - SUN[2] * 1.5 * SS, u - SUN[2] * SS, x + SUN[2] * 1.5 * SS, u + SUN[2] * SS], fill=SUN[3])
    hp = []
    for x in range(0, W * SS + 1, 4):
        a = ya + math.atan((x / SS - W / 2) / FX)
        h = 3.2 + 1.8 * math.sin(3 * a + 1) + 1.4 * math.sin(7 * a) + .9 * math.sin(17 * a + 2) + .5 * math.sin(31 * a)
        if TRACK == 1: h = 1.5 + 3.2 * (math.sin(3 * a + 1) > .1) + 2.6 * (math.sin(5 * a) > .55) + .8 * (math.sin(14 * a) > 0)
        if TRACK == 2: h = 2.6 * math.sin(2 * a + 2) - .9 + .6 * math.sin(11 * a)
        if TRACK == 3: h = 2.4 + 3.4 * abs((a * 2.2) % 1 - .5) * 2 + 2.6 * abs((a * 5.1 + .3) % 1 - .5) + 1.2 * abs((a * 11.3) % 1 - .5)
        if TRACK == 4: h = .8 + 3.2 * (math.sin(23 * a) > .2) * (math.sin(5 * a + 1) > -.3) + 2.4 * (math.sin(41 * a + 1) > .6) + 1.6 * (math.sin(61 * a) > .5)
        hp.append((x, hz - max(h, .4 if TRACK != 2 else 0) * SS))
    dr.polygon(hp + [(W * SS, hz + 2), (0, hz + 2)], fill=HILL)
    dr.rectangle([0, hz, W * SS, H * SS], fill=GROUND[0])
    if GM:
        y0 = max(0, int(math.ceil(hz)) + 1)
        if y0 < H * SS:
            yy, xx = np.mgrid[y0:H * SS, 0:W * SS]
            vx = ((xx + .5) / SS - W / 2) / FX; vy = (HORIZON - ROW0 - (yy + .5) / SS) / FY
            d3 = vx[..., None] * M[0] + vy[..., None] * M[1] + M[2]
            t = cam[2] / np.maximum(-d3[..., 2], 1e-4)
            gx = ((cam[0] + d3[..., 0] * t - G0[0]) / GC).astype(int); gy = ((cam[1] + d3[..., 1] * t - G0[1]) / GC).astype(int)
            good = (gx >= 0) & (gy >= 0) & (gx < GS[0]) & (gy < GS[1]) & (t < 900)
            g2 = np.where(good, GMAP[np.clip(gy, 0, GS[1] - 1), np.clip(gx, 0, GS[0] - 1)], GROUND[0]).astype(np.uint8)
            im.paste(Image.fromarray(g2), (0, y0))
    # everything far to near
    items = []
    i0 = int(math.floor((s - 3.0) / SL)); nseg = int(FAR / SL)
    idx = np.arange(i0 - 1, i0 + nseg + 1) % NS
    V = (XS[idx] - cam) @ M.T
    for j in range(nseg + 1): items.append((j * SL, 0, j))
    for c, w, h, sd, kd in BLD:
        v = M @ np.array([c[0] - cam[0], c[1] - cam[1], 0 - cam[2]])
        if v[2] < w * 1.5 or v[2] > FAR or abs(v[0]) > v[2] * 1.1 + w: continue
        items.append((float(np.hypot(c[0] - cam[0], c[1] - cam[1])), 1, (c, w, h, sd, kd)))
    items.sort(key=lambda t: -t[0])
    for dist, kind, o in items:
        if kind:
            c, w, h, sd, kd = o
            if kd != 'bld':
                base = M @ np.array([c[0] - cam[0], c[1] - cam[1], -cam[2]])
                def bb(pts, m): poly([(base[0] + x, base[1] + y * cp, base[2]) for x, y in pts], m)     # facing the camera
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
        if a[KI['el'], 2] < NEAR and b[KI['el'], 2] < NEAR and a[KI['er'], 2] < NEAR and b[KI['er'], 2] < NEAR: continue
        def q(k0, k1, m): poly([a[KI[k0]], a[KI[k1]], b[KI[k1]], b[KI[k0]]], m)
        alt = (i // 2) & 1; tn = tunnel(i)
        if cliff(i) and not tn:
            if TRACK == 1:          # flat layers of rock, with a shadowed crack now and then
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
        elif not tn: q('gl', 'ol', SKIRT); q('gr', 'or', SKIRT)
        if tn:
            q('t0', 't1', TW[alt]); q('t4', 't5', TW[alt]); q('t1', 't2', TC[alt]); q('t3', 't4', TC[alt]); q('t2', 't3', TC[1])
            q('w0', 'w1', RAIL[0]); q('w2', 'w3', RAIL[0])
            if i % 4 < 2: q('l0', 'l1', LAMP)
        q('el', 'er', ROAD[0]); q('el', 'll', LINE if (i & 3) < 3 else RAIL[1]); q('lr', 'er', LINE if (i & 3) < 3 else RAIL[1])
        if i % 8 == 0: poly([a[KI['ll']], a[KI['lr']], a[KI['lr']] * .86 + b[KI['lr']] * .14, a[KI['ll']] * .86 + b[KI['ll']] * .14], JOINT)
        pd = pad_at(i)
        if i == 1:
            for k in range(8):
                A = lambda v, u: v[KI['el']] * (1 - u) + v[KI['er']] * u
                for h in (0, 1):
                    L = lambda u, t: A(a, u) * (1 - t) + A(b, u) * t
                    poly([L(k / 8, h * .3), L((k + 1) / 8, h * .3), L((k + 1) / 8, h * .3 + .3), L(k / 8, h * .3 + .3)], CHK[(k + h) & 1])
        if (i & 3) < 2: q('d0', 'd1', DASH)
        if pd:
            l, rr = KI['p%d0' % pd], KI['p%d1' % pd]; mid = lambda v: (v[l] + v[rr]) / 2
            poly([a[l], a[rr], b[rr], b[l]], PAD)
            c = a * .45 + b * .55                                   # a yellow arrowhead on red
            poly([a[l], mid(c), a[rr], mid(b)], LINE)
        if not tn:
            q('el', 'ml', WALL); q('mr', 'er', WALL); q('ml', 'ol', RAIL[alt]); q('mr', 'or', RAIL[alt])
        g = i in GANTRY
        if g or tunnel(i) and not tunnel(i - 1):
            for n0, n1 in (('0', '1'), ('1', '2'), ('2', '3'), ('3', '4'), ('4', '5')):
                poly([a[KI['t' + n0]], a[KI['a' + n0]], a[KI['a' + n1]], a[KI['t' + n1]]], ARCH2 if g and n0 in '13' else ARCH)
    a = np.asarray(im)
    # ---- race data
    mx, my, mask = [], [], 0
    for k, g in enumerate(KNOTS):
        p = M @ (at(s + SHIPZ - 3.0 + g * D) - cam)
        x, y = p[0] / p[2] * FX, HORIZON - p[1] / p[2] * FY
        mx.append(max(-127, min(127, round(x)))); my.append(max(0, min(100, round(y))))
        px, py = int((W / 2 + x) * SS), int((y - ROW0) * SS)
        if 0 <= px < W * SS and any(0 <= q < H * SS and a[q, px] in ROADM for q in range(py - 3, py + 4)): mask |= 1 << k
    sec = int((s + SHIPZ - 3.0) / SL) % NS
    meta = bytes([v & 255 for v in mx] + my + [mask & 255, mask >> 8, int(BEND[f]) & 255, pad_at(sec), heard(sec)]).ljust(32, b'\0')
    return a, meta

def frame(f):
    """-> 64x128 array of VZ colour codes, race data"""
    a, meta = frame_ids(f)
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
    if '--heard' in sys.argv:       # only that byte, into a film already rendered
        b = bytearray(open(sys.argv[-1], 'rb').read())
        for f in range(N): b[f * 2048 + 12 * 128 + 126] = heard(int((f * D + SHIPZ - 3.0) / SL) % NS)
        open(sys.argv[-1], 'wb').write(b); sys.exit()
    if '--film' in sys.argv: b = film(); open(sys.argv[-1], 'wb').write(b); sys.exit()
    if '--preview' in sys.argv:
        a0 = int(os.environ.get('FROM', 0)); a1 = int(os.environ.get('TO', N)); fs = [int(a0 + i * (a1 - a0) / 20) for i in range(20)]
        sheet = Image.new('RGB', (5 * 260, 4 * 196))
        for k, f in enumerate(fs):
            pp, me = frame(f)
            sheet.paste(Image.fromarray(RGB[pp]).resize((256, 192), 0), (k % 5 * 260, k // 5 * 196))
        sheet.save(sys.argv[-1])
        d2 = np.linalg.norm(C[:, None, :2] - C[None, :, :2], axis=2); far = np.abs(np.subtract.outer(np.arange(NS), np.arange(NS))); far = np.minimum(far, NS - far)
        b2 = abs(BEND); print('track', TRACK, 'scale %.2f' % (np.ptp(C[:, 0]) / np.ptp([p[0] for p in CP])), 'closest approach %.0f m' % d2[far > 25].min(), 'mean bend %.1f' % b2.mean(), 'over 11: %d%%' % (100 * (b2 > 11).mean()), 'slope %.2f' % abs(T[:, 2]).max())

