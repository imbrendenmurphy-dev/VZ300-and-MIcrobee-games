"""The ships.  Units: a fox fighter is about 5 wide.  +z is the nose."""
import math
import numpy as np
from r3d import Mesh
HULL, RED, DARK, GRN = 'RGY', 'BRY', 'BR', 'BGY'
SWAP1 = {'RGY': 'OCW', 'BRY': 'MOW', 'BR': 'MO', 'BGY': 'MCW', 'Y': 'W', 'R': 'O', 'G': 'C', 'B': 'M', 'YRB': 'WOM'}     # the same ships in colour set 1


def fox(mat=HULL, mark='R'):
    """a fox's head from behind: two ears for tail fins, a long snout, one big burner"""
    m = Mesh()
    m.face([(0, .1, 5), (.9, .1, 1.4), (0, .75, .8)], mat).face([(0, .1, 5), (0, -.35, 1), (.9, .1, 1.4)], mat)          # snout
    m.face([(0, .75, .8), (.9, .1, 1.4), (1, .2, -1.8), (0, .85, -1.6)], mat)                                            # back
    m.face([(0, -.35, 1), (0, -.4, -1.8), (1, .2, -1.8), (.9, .1, 1.4)], mat)
    m.face([(.9, .1, 1.2), (3.1, -.35, -1.9), (3, -.3, -2.6), (1, .15, -1.8)], mat, .1)                                   # wing
    m.face([(2.5, -.2, -1.2), (3.1, -.35, -1.9), (3, -.3, -2.6), (2.3, -.12, -2.2)], mark, .2)                            # its tip
    m.face([(.55, .6, -.2), (1.55, 2.3, -2.2), (1.05, .4, -2)], mat, .15)                                                 # ear
    m.face([(.72, .62, -.75), (1.34, 1.75, -1.98), (.98, .5, -1.8)], mark, .2)
    m.mirror()
    m.face([(0, .78, .9), (.35, .52, 1.6), (0, .42, 2.5), (-.35, .52, 1.6)], 'B', 1)                                      # canopy
    m.tube(-1.9, .75, -2.3, .55, 6, 'BR', 0, .2, cap='Y')
    return m.build()


def starling():
    """a drone: a V of two feathers and an eye"""
    m = Mesh()
    m.face([(0, 0, 1.6), (2.3, .7, -1.2), (.4, 0, -.4)], 'BRY', .1).face([(0, 0, 1.6), (.4, 0, -.4), (0, -.4, -.2)], 'BR', .3)
    m.mirror(); m.face([(-.3, .1, .5), (.3, .1, .5), (.3, -.35, .6), (-.3, -.35, .6)], 'Y', 1); return m.build()


def shrike():
    """an interceptor: a hooked beak between two long scythes"""
    m = Mesh()
    m.face([(0, -.5, 3.2), (.6, .1, .6), (0, .6, .4)], 'BRY', .1).face([(0, .6, .4), (.6, .1, .6), (.5, .1, -1.6), (0, .5, -1.8)], 'BRY', .1).face([(0, -.5, 3.2), (0, -.4, -1.5), (.6, .1, .6)], 'BR', .2)
    m.face([(.5, .1, .6), (2.4, 1.1, -.6), (2.2, .9, -1.4), (.5, .1, -1)], 'BRY', .15)
    m.face([(2.4, 1.1, -.6), (3.3, -.9, 2.2), (2.2, .9, -1.4)], 'RY', .2)
    m.mirror(); m.face([(-.25, .35, .9), (.25, .35, .9), (0, .05, 1.7)], 'G', 1); return m.build()


def rook():
    """a bomber: a castle with wings"""
    m = Mesh(); m.box(-1.5, -.9, -2, 1.5, .9, 2, 'BRY', 0, 'RY'); m.box(-1.9, .9, -1.2, -.9, 1.7, -.2, 'RY'); m.box(.9, .9, -1.2, 1.9, 1.7, -.2, 'RY'); m.box(-.5, .9, -1.2, .5, 1.7, -.2, 'RY')
    m.box(-4.4, -.2, -1, -1.5, .3, 1, 'BRY', .1); m.box(1.5, -.2, -1, 4.4, .3, 1, 'BRY', .1); m.box(-4.8, -1, -1.6, -4.1, .8, 1.8, 'RY'); m.box(4.1, -1, -1.6, 4.8, .8, 1.8, 'RY')
    m.face([(-.9, .5, 2.05), (.9, .5, 2.05), (.6, 0, 2.05), (-.6, 0, 2.05)], 'G', 1); m.face([(-.5, -.3, 2.05), (.5, -.3, 2.05), (.5, -.7, 2.05), (-.5, -.7, 2.05)], 'Y', 1); return m.build()


def talon():
    """the ace: three claws round a green eye"""
    m = Mesh(); m.tube(-1.6, .9, 1, .7, 6, 'BRY', cap='R')
    for i in range(3):
        a = math.pi / 2 + i * 2 * math.pi / 3; c, s = math.cos(a), math.sin(a); u, v = -s, c; P = lambda r, z, w=0: (c * r + u * w, s * r + v * w, z)
        m.face([P(.7, -1.2, -.4), P(.7, -1.2, .4), P(2.9, .2, .25), P(2.9, .2, -.25)], 'BRY', .2); m.face([P(2.9, .2, -.3), P(2.9, .2, .3), P(1.5, 4.2)], 'RY', .25)
    m.face([(-.4, .3, 1.05), (.4, .3, 1.05), (.4, -.3, 1.05), (-.4, -.3, 1.05)], 'G', 1); return m.build()


def heron(step=0.0):
    """a walker on two long legs; the feet are at y 0"""
    m = Mesh(); s = math.sin(step) * 1.5
    for x, k in ((-1.3, s), (1.3, -s)):
        m.face([(x - .3, 8, 0), (x + .3, 8, 0), (x + .25, 4.4, 1.2 + k * .5), (x - .25, 4.4, 1.2 + k * .5)], 'MOW', .2)
        m.face([(x - .25, 4.4, 1.2 + k * .5), (x + .25, 4.4, 1.2 + k * .5), (x + .3, 0, k), (x - .3, 0, k)], 'MOW', .2); m.box(x - .7, 0, k - .7, x + .7, .4, k + .9, 'MOW')
    m.box(-1.8, 7.6, -2, 1.8, 10, 1.8, 'MCW', .1, 'CW'); m.box(-.7, 9.4, 1.4, .7, 11.4, 2.8, 'MCW', .1, 'CW'); m.face([(-.5, 11.2, 2.8), (.5, 11.2, 2.8), (0, 10.2, 5.6)], 'CW', .3).face([(-.5, 11.2, 2.8), (0, 10.2, 5.6), (0, 9.8, 2.8)], 'MO', .3).face([(.5, 11.2, 2.8), (0, 9.8, 2.8), (0, 10.2, 5.6)], 'O', .3)
    m.face([(-3.2, 9.6, -2.6), (-1.8, 9.2, 1), (-1.8, 8, -1)], 'CW', .2).face([(3.2, 9.6, -2.6), (1.8, 8, -1), (1.8, 9.2, 1)], 'CW', .2); return m.build()


def turret(mat='BRY', eye='Y'):
    m = Mesh(); m.box(-1.2, 0, -1.2, 1.2, 1, 1.2, mat, .05, 'RY'); m.tube(-.8, .9, .8, .9, 6, mat, 0, 1.5, .1, cap=mat); m.box(-.6, 1.5, -2.6, -.25, 1.8, -.4, eye, 1); m.box(.25, 1.5, -2.6, .6, 1.8, -.4, eye, 1); return m.build()


def rock(seed, mat='MOW'):
    r = np.random.default_rng(seed); m = Mesh(); n, k = 7, 5; P = []
    for j in range(k + 1):
        t = math.pi * j / k; P.append([])
        for i in range(n):
            a = 2 * math.pi * (i + (j % 2) * .5) / n; R = r.uniform(.72, 1.15) if 0 < j < k else 1; P[-1].append((R * math.sin(t) * math.cos(a), R * math.cos(t) * .8, R * math.sin(t) * math.sin(a)))
    for j in range(k):
        for i in range(n): q = (i + 1) % n; m.face([P[j][i], P[j][q], P[j + 1][i]], mat); m.face([P[j][q], P[j + 1][q], P[j + 1][i]], mat)
    return m.build()


def carrier():
    """DEN MOTHER: the foxes' home.  About 60 long"""
    m = Mesh(); m.box(-4, -2, -28, 4, 2.4, 14, 'BGY', .05, 'GY'); m.face([(-4, 2.4, 14), (4, 2.4, 14), (1.2, .4, 27), (-1.2, .4, 27)], 'GY', .1); m.face([(4, 2.4, 14), (4, -2, 14), (1.2, -.6, 27), (1.2, .4, 27)], 'BGY', .1); m.face([(-4, 2.4, 14), (-1.2, .4, 27), (-1.2, -.6, 27), (-4, -2, 14)], 'BGY', .1); m.face([(-4, -2, 14), (-1.2, -.6, 27), (1.2, -.6, 27), (4, -2, 14)], 'BG')
    for x in (-3, 1): m.box(x, 2.4, -22, x + 2, 6.4, -14, 'BGY', .1, 'Y'); m.face([(x, 6.4, -22), (x + 2, 6.4, -22), (x + 1, 10, -24)], 'GY', .2)
    for s in (-1, 1): m.box(min(s * 4, s * 9), -1, -24, max(s * 4, s * 9), .6, -8, 'BGY', .05, 'RY'); m.box(min(s * 8, s * 11), -2.4, -27, max(s * 8, s * 11), 2, -5, 'BGY', .05, 'GY')
    for x in (-2, 2): m.tube(-28, 1.3, -30, 1.6, 6, 'BR', x, 0, cap='Y')
    return m.build()


def condor():
    """the dreadnought: a spread bird 220 long, seen whole"""
    m = Mesh(); m.box(-9, -6, -80, 9, 6, 60, 'BRY', 0, 'BRY')
    m.face([(-9, 6, 60), (9, 6, 60), (0, -4, 118)], 'BRY', .1).face([(9, 6, 60), (9, -6, 60), (0, -4, 118)], 'BR', .1).face([(-9, 6, 60), (0, -4, 118), (-9, -6, 60)], 'BR', .1)
    for s in (-1, 1):
        for i in range(4): z = 34 - i * 27; m.face([(s * 9, 2, z), (s * 9, 2, z - 25), (s * (74 - i * 9), -4 + i, z - 52 - i * 4), (s * (74 - i * 9), -4 + i, z - 44 - i * 4)], 'BRY', .05)
    for i, z in enumerate(range(-66, 40, 26)): m.box(-5, 6, z, 5, 12 + 4 * (i == 0), z + 14, 'BRY', .05, 'RY')
    for x in (-5, 5): m.tube(-80, 3.6, -86, 4.4, 8, 'BR', x, 0, cap='Y')
    return m.build()
