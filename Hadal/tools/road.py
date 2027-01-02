"""A secret: the whales' road, which only the sonar opens (stages.HIDE).  Nothing here hurts.  py tools/road.py -> build/road.png"""
from scene import *
import film as F
MILES = (1, 4); LEN = 376
def whale(a, cx, cy, s, t, k=1.):
    """s its size, swimming to the right"""
    x, y = (X - cx) / s, (Y - cy) * 1.5 / s; bend = .08 * np.sin(x * 2.2 - t * .09) * np.clip(-x, 0, 2); y = y - bend; b = np.where(x > 0, .52 * np.sqrt(np.clip(1 - (x / 1.25) ** 2, 0, 1)), .52 * np.clip(1 + x / 2.3, 0, 1) ** 1.15); m = (np.abs(y) < b) & (x > -2.25) & (x < 1.25)
    fl = (np.abs(x + 2.3 - .12 * np.abs(y / .5)) < .22) & (np.abs(y) < .55 + .25 * np.sin(t * .09)); fin = (x > .05 - .7 * (y - .2)) & (x < .45 - .6 * (y - .2)) & (y > .2) & (y < .95 + .2 * np.sin(t * .07)); m = m | fl | fin
    t_ = np.clip(.62 - y * .75 + .1 * (fbm(x * 5 + 20, y * 6) - .5), .06, 1) * k; t_ = np.where((y > .12) & (x > .1) & (np.sin(y * 34) > .2), .15, t_); rimmed(a, m, t_, int(-cx), int(-cy)); e = np.hypot(X - cx - .82 * s, (Y - cy - .02 * s) * 1.5); a[m & (e < 1.7)] = 2; a[m & (e < .8)] = 1
def one(m, i):
    p = i / 2; a = dark(); a[:] = ramp(np.clip(.26 - Y / 260 + F.rays(p, .42), 0, 1), X, Y)
    for k in range(46): q = (k * 37 + i * (.5 + k % 3 * .4)) % 150; x = 140 - q; y = 6 + (k * 23) % 42 + 2 * np.sin(i * .08 + k); a[int(y), int(np.clip(x, 0, 126)):int(np.clip(x, 0, 126)) + 2] = 1 if k % 4 == 0 else 0      # small fry
    for cx, cy, s, v, t0 in ((4, 15, 13, .45, 0), (112, 40, 10, .1, 30), (-150, 38, 17, .85, 60), (-190, 16, 22, .75, 90)): whale(a, cx + v * i, cy + 2.5 * np.sin(i * .035 + t0), s, i + t0, .8 if s < 14 else 1.)
    x = X[0] + i; f = 52.5 + 2.4 * (fbm(x / 14, 5) - .5); s = Y > f; rimmed(a, s, np.clip(.9 - (Y - f) * .14, .1, 1), i)
    8 < i < 90 and text(a, 'THE WHALE ROAD', None, 8, 1); 40 < i < 90 and text(a, 'THEY HEARD YOU', None, 17, 0); fade(a, 1 - smooth(0, 7, i), i); fade(a, smooth(LEN - 8, LEN - 1, i), i); return a.astype(np.uint8), s, int(m == 4), NONE
if __name__ == '__main__': r = [one(1 if i < 190 else 4, i) for i in range(6, LEN, 13)]; png([q[0] for q in r], [q[2] for q in r], 'build/road.png', 7, 1)
