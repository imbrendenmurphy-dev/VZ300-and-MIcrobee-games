"""What the places two screens high are painted with (tall1.py to tall6.py; tall.py joins them): the tools of paint.py and scene.py made again for 112 rows, and what the miles share.
A scene's painter gets its own step p (two pictures, two dots of the nearest layer) and gives (dots, what is solid), or (dots, solid, colours)."""
import sys, types, os, numpy as np
from functools import lru_cache
import reel
HERE = os.path.dirname(os.path.abspath(__file__))
def made(name, src, *subs):
    if name in sys.modules: return sys.modules[name]
    s = open(os.path.join(HERE, src + '.py'), encoding='utf-8').read()
    for a, b in subs: assert a in s, (src, a); s = s.replace(a, b)
    m = types.ModuleType(name); m.__file__ = name; sys.modules[name] = m; exec(compile(s, name, 'exec'), m.__dict__); return m
made('paintT', 'paint', ('W, H = 128, 56', 'W, H = 128, 112')); S = made('sceneT', 'scene', ('from paint import *', 'from paintT import *'))
from sceneT import *
IN = reel.IN
def spots(m, c, sp=104, lead=0):
    """where the things in the way stand in a scene: evenly between the gate one comes in by and the gate one leaves by, never nearer than sp dots.  (To cross the whole height takes 47 dots of flight)"""
    s0, s1 = reel.WIN[m][c]; lo = 2 * s0 + 128 + lead if c != reel.FLOW[m][0][0] else 128 + lead; hi = 2 * s1; n = max(1, int((hi - lo) // sp) - 1); return [int(round(lo + (k + 1) * (hi - lo) / (n + 1))) for k in range(n)]
def width(m, c): return 2 * reel.WIN[m][c][1] + 160
# ---------------------------------------------------------------- worlds painted once
def painted(s, t=None, order=(2, 0, 1), rough=1., dim=1.):
    x, y = grid(s.shape[1], s.shape[0]); r = np.clip(relief(s, x, y, None, rough), .12, 1); r = r if t is None else np.where(t >= 0, t, r); return np.where(s, ramp(np.clip(r * dim, 0, 1), x, y, order), 255).astype(np.uint8)
def cut(w, ox): return w[:, np.clip(np.arange(W) + int(ox), 0, w.shape[1] - 1)]
def lay_in(a, w, ox): b = cut(w, ox); s = b != 255; a[grow(s) & ~s] = 2; a[s] = b[s]; return s
def blank(n): x, y = grid(n, H); return x, y, np.zeros((H, n), bool), np.full((H, n), -1., np.float32)
def floor(x, base, amp, seed): return base - amp * (fbm(x / 23, seed) - .5) * 2 - 2.4 * (fbm(x / 6, seed + 9) - .5) * 2
def plates(x, y, w=18, h=11): return .5 - .32 * ((x % w < 1) | ((y + 6 * (x // w % 2)) % h < 1)) + .4 * ((x % w == 3) & (y % 4 == 1))
# ---------------------------------------------------------------- the water
def water(p, top=.2, k=.3, order=(2, 0, 1)): a = dark(); r = k * np.clip(np.sin((X + Y * .9) / 15 + p * .03) + .6 * np.sin((X + Y * .9) / 6.3 - p * .021) - .5, 0, 1) * np.clip(1 - Y / 84, 0, 1); a[:] = ramp(np.clip(top - Y / 420, 0, 1) + r, X, Y, order); return a
SN = [(np.random.default_rng(70 + i).integers(0, 256), np.random.default_rng(170 + i).integers(0, 240), (.5, 1, 1, 2, 2, 3)[i % 6], i * 1.7) for i in range(96)]
def snow(a, p, n=70, vy=.15, c=0):
    for x, y, s, f in SN[:n]:
        xx, yy = int((x - p * s) % 160) - 16, int((y + p * vy * s + 1.5 * np.sin(p * .05 + f)) % 116) - 2
        if 0 <= xx < W and 0 <= yy < H and a[yy, xx] == 2: a[yy, xx] = c
def bubbles(a, p, n, v, c=1):
    for i in range(int(n)):
        x, y = int((i * 53.7 - p * v * (1 + i % 3 * .5)) % 150) - 10, int((i * 47.3 - p * .7) % 114) - 2; e = np.abs(np.hypot((X - x) / 1.3, Y - y) - i % 3) < .6; a[e] = c
def behind(a, p, k=1.1, order=(2, 0, 1), cut_=.42, far=21., top=.32): v = fbm((X + p) / far, Y / 13); a[:] = np.where(a == 2, ramp(np.clip((v - cut_) * k, 0, top), X + p, Y, order), a)
def sat(m, a, t, ox=0, oy=0, order=(2, 0, 1)): rimmed(a, m, np.clip(t, .08, 1), ox, oy, order)
def ground(a, p, s, base=105, amp=3, seed=3, top=None, order=(2, 0, 1)):
    """the floor, and a roof if there is one; -> with it"""
    x = X + 2 * p; f = floor(x[0], base, amp, seed); m = Y > f; d = Y - f
    if top is not None: c = floor(x[0], top, amp, seed + 20); m2 = Y < c; d = np.where(m2, c - Y, d); m = m | m2
    rimmed(a, m, np.clip(.92 - .05 * d + .6 * (fbm(x / 5, Y / 4) - .5) - .2 * (d > 1.4), .1, 1), 2 * p, 0, order); return s | m
# ---------------------------------------------------------------- the gates between the scenes: a wall, and the ways through it (middle row, half its height)
def gate(a, s, xb, holes, order=(2, 0, 1)):
    u = X - xb; g = np.exp(-(u / 19) ** 4); n = fbm(u / 7 + 40, Y / 9 + 8) - .5; d = np.min([np.abs(Y - r) - h for r, h in holes], 0); w = 60 * (1 - g); m = (g > .04) & (d + 6 * n > w); t = .3 + .55 * np.clip(1 - (d - w) / 7, 0, 1) + .5 * (fbm(u / 5, Y / 4 + 20) - .5) - .012 * u; rimmed(a, m, np.clip(t, .08, 1), -int(xb), 0, order); return s | m
def embers(a, p, n, v=1., c=1):
    for i in range(n):
        x, y = (i * 37.3 - p * 2) % 150 - 10 + 2 * np.sin(p * .1 + i), (i * 23.7 - p * (.5 + i % 3 * .4) * v) % 116 - 2
        if 0 <= x < W and 0 <= y < H and a[int(y), int(x)] == 2: a[int(y), int(x)] = c
def room(mod, p, upper=None, tone=.45, order=(2, 0, 1)):
    """the last scene: its lower half is the picture the fight goes on with, and that one is as it was.  Above it rock, or what `upper` paints; nobody sees it for long"""
    q = p if p % 1 else int(p); a5, s5, *_ = mod.one('b', max(0, q)); a, s = dark(), nosol()
    if upper: upper(a, p)
    if s5[0].mean() > .5: m = Y < 56; lay(a, m, np.clip(tone + .7 * (fbm((X + 2 * p) / 7, Y / 5) - .5), .08, 1), 2 * p, 0, order); s |= m
    a[56:] = a5; s[56:] = s5; return a, s
