"""Ilse Varr's head as a solid thing, lit by whatever burns near it; the crown; for the films of the endings.  Her face looks along -z.  One unit is half her head's width."""
from ray import *
def _face(jaw, smile):
    def f(p):
        x = np.abs(p[:, 0]); q = np.stack([x, p[:, 1], p[:, 2]], 1)
        d = ball_(q, (0, .32, .12), (.86, .98, 1.0)); d = melt(d, ball_(q, (0, -.42, -.18), (.60, .72, .72)), .28); d = melt(d, ball_(q, (0, -.98 - .10 * jaw, -.52), (.23, .19, .22)), .24)             # skull, jaw, chin
        d = melt(d, ball_(q, (.44, -.16, -.62), (.24, .22, .22)), .22); d = melt(d, rod(q, (.12, .33, -.86), (.52, .34, -.70), .075, .05), .12)          # cheekbones, brows
        d = cut(d, ball_(q, (.35, .12, -.99), (.25, .15, .22)), .13); d = melt(d, rod(q, (0, .18, -.86), (0, -.24, -1.10), .055, .095), .10); d = melt(d, ball_(q, (.09, -.27, -.98), (.075, .06, .08)), .06)      # sockets, nose
        m = -.56 + smile * .28 * x; y = q[:, 1] - m; r = np.stack([x, y, q[:, 2]], 1); d = melt(d, ball_(r, (0, .045 + .03 * jaw, -.85), (.23, .052, .12)), .05); d = melt(d, ball_(r, (0, -.055 - .16 * jaw, -.84), (.19, .062, .12)), .05)
        if jaw: d = cut(d, ball_(r, (0, -.05 - .04 * jaw, -.92), (.17, .02 + .085 * jaw, .14)), .03)
        return melt(d, rod(q, (0, -.7, .15), (0, -1.9, .25), .36, .42), .16)
    return f
def _hair(p, back=0.):
    x = p[:, 0]; q = np.stack([np.abs(x), p[:, 1], p[:, 2]], 1); d = ball_(q, (0, .48, .26), (1.02, 1.02, 1.05)); d = melt(d, rod(q, (.84, .3, .10 + .24 * back), (1.0, -.9, -.02 + .5 * back), .27, .29), .2); d = melt(d, rod(q, (1.0, -.9, -.02 + .5 * back), (.90, -2.6, -.05 + .6 * back), .29, .36), .2); d = melt(d, rod(q, (.3, .2, .9), (.4, -2.2, .7), .6, .7), .2)
    d = cut(d, ball_(q, (0, -.10, -.92), (.74, 1.02, .80)), .05); d = cut(d, ball_(q, (0, -1.3, -.95), (.62, 1.2, .70)), .05); d = np.maximum(d, -(q[:, 2] + .60 - .5 * np.maximum(0, .2 - q[:, 1]))) if False else d; return d + .024 * np.sin(_strand(p))
def _strand(p): k = np.clip((p[:, 1] - .2) / .5, 0, 1); return k * np.arctan2(p[:, 0], p[:, 2] + .3) * 13 + (1 - k) * (p[:, 0] * 24 - np.sign(p[:, 0]) * p[:, 1] * 1.4 + p[:, 2] * 5)
def head(v, c, M=None, k=1., look=(0, 0), lid=1., jaw=0., smile=0., glare=0., flame=None, warm=1, back=0.):
    """look: where her eyes go; lid: how open; glare: how red they are; flame: where a light is that shows in them"""
    c = np.asarray(c, float); M = np.eye(3) if M is None else M; loc = lambda p: (p - c) @ M / k; F = _face(jaw, smile)
    def skin(q, P):
        p = loc(P); x, y, z = abs(p[:, 0]), p[:, 1], p[:, 2]; a = np.full(len(p), .98); h = np.full(len(p), float(warm)); e = np.zeros(len(p)); m = z < -.55
        lip = m & (x < .24) & (abs(y - (-.56 + smile * .28 * x) + .01 + .05 * jaw) < .11 + .10 * jaw - .20 * x * (1 + jaw)); h[lip] = 1; a[lip] = 0; e[lip] = .5
        if jaw > .1: q_ = m & ((x / .15) ** 2 + ((y + .61 + .04 * jaw) / (.02 + .07 * jaw)) ** 2 < 1); a[q_] = .02
        else: a[lip & (abs(y - (-.56 + smile * .28 * x)) < .022)] = 0; e[lip & (abs(y - (-.56 + smile * .28 * x)) < .022)] = 0
        b = m & (abs(y - (.43 + .10 * np.minimum(x, .42) - .5 * np.maximum(0, x - .42) - .12 * (glare > 0) * (.45 - x))) < .035) & (x > .13) & (x < .60); a[b] = .12; return a, h, e
    v.solid(lambda p: F(loc(p)) * k, c, 2.1 * k, skin, 56, .005 * k)
    v.solid(lambda p: _hair(loc(p), back) * k, c, 2.6 * k, lambda q, P: (np.where(np.sin(_strand(loc(P))) > -.62, .34, 0), np.ones(len(P)), np.where(np.sin(_strand(loc(P))) > -.62, .5, 0)), 48, .01 * k)
    for s in (-1, 1): v.ball(c + M @ V(s * .36, .11, -.66) * k, .24 * k, M, lambda q, P: (np.full(len(q), .9), np.full(len(q), float(warm)), np.zeros(len(q))))
    v.eyes = c, M, k, look, lid, glare, flame
def eyes(v, p):
    """drawn over the finished picture, dot by dot: that small they cannot be left to light and pattern"""
    c, M, k, look, lid, glare, flame = v.eyes; X = PX.reshape(H * SS, W * SS)[::SS, ::SS] + .25; Y = PY.reshape(H * SS, W * SS)[::SS, ::SS] + .25; d = (np.stack([(X - W / 2) / (W / 2), -(Y - H / 2) * 1.5 / (W / 2), np.full(X.shape, v.f)], -1) @ v.B); ln = np.linalg.norm(d, axis=-1); her = (v.id.reshape(H * SS, W * SS)[::SS, ::SS] >= 0); near = v.t.reshape(H * SS, W * SS)[::SS, ::SS]
    for s in (-1, 1):
        e = c + M @ V(s * .36, .10, -.90) * k; n = M @ V(s * .30, 0, -1); g = d @ n; t = (e - v.o) @ n / np.where(abs(g) < 1e-6, 1e-6, g); q = (v.o + d * t[..., None] - e) @ M / k; u = q[..., 0] * s; w = q[..., 1]                      # u: outwards
        if (e - v.o) @ n > 0: continue
        seen = her & (t > 0) & (t * ln < near + .30 * k); r = u / .23; up = .150 * lid * (1 - r * r) + .012 * u / .23 - .05 * glare * (.5 - r); dn = -.085 * min(1., lid * 1.3) * (1 - r * r); o = seen & (abs(r) < 1) & (w < up) & (w > dn); line = seen & (abs(r) < 1.12) & (abs(w - np.maximum(up, dn)) < .034 * (1 + .3 * lid)) & ~o
        x = q[..., 0] - .085 * look[0]; y = w - .02 - .05 * look[1]; i = o & ((x / .105) ** 2 + (y / .125) ** 2 < 1); pu = o & ((x / .046) ** 2 + (y / .062) ** 2 < 1) if glare < .05 else o & ((x / .026) ** 2 + (y / .115) ** 2 < 1); p[o] = LT; p[i] = HOT if glare > .05 else MD; p[pu] = DK; p[line] = DK
        if flame is not None: z = o & (((x - flame[0]) / .034) ** 2 + ((y - flame[1]) / .07) ** 2 < 1); p[z] = LT
        elif glare < .05: z = i & (abs(x + .055) < .022) & (abs(y - .06) < .028); p[z] = LT
    return p
def crown(v, c, M=None, k=1., lit=0, t=0):
    M = np.eye(3) if M is None else M; c = np.asarray(c, float); g = lambda q, P: (np.where(np.mod(np.arctan2(q[:, 0], q[:, 2]) * 2.55, 1) < .2, .5, 1.), np.zeros(len(q)), np.full(len(q), .12)); v.cone(c, .98 * k, 1.04 * k, .30 * k, M, g)
    for i in range(10):
        a = i * math.pi / 5; q = c + M @ V(math.sin(a) * 1.02, .28, -math.cos(a) * 1.02) * k; h = (.62 if i % 2 == 0 else .36) * k; v.cone(q, .20 * k, .03 * k, h, M, .95); v.ball(q + M @ V(0, h + .05 * k, 0), .085 * k, None, lambda q, P: (np.ones(len(q)), np.ones(len(q)), np.full(len(q), .5)))
        if lit > i: fire(v, q + M @ V(0, h + .1 * k, 0), .30 * k, t + i * 7)
def fire(v, c, k, t, hot=1):
    """a flame: a hot drop with a light heart"""
    s = math.sin(t * .9) * .10 + math.sin(t * 2.1) * .05; h = 1 + .12 * math.sin(t * 1.3); x, y, z = v.dot(c); u = v.f / max(z, .05) * W / 2 * k
    if z < .05: return
    a = (PX - x) / u; b = (y - PY) * 1.5 / u; m = (b > -.18) & (b < 1.5 * h) & (v.t > z); w = .34 * np.sqrt(np.clip((b + .18) / .5, 0, 1)) * np.clip(1 - (b - .3) / (1.5 * h - .3), 0, 1) ** .8; f = m & (abs(a - s * b * b) < w); i = m & (abs(a - s * b * b) < w * .5) & (b < .85 * h)
    v.t[f] = z; v.id[f] = 9999; v.a[f] = 0; v.h[f] = hot; v.e[f] = .5; v.e[i] = 1.; v.n[f] = 0
if __name__ == '__main__':
    from keep3d import sheet; import time; t0 = time.time(); o = []
    for i, (yaw, q, lamp, z) in enumerate(((0, {}, (-1.6, .2, -3), 3.3), (.6, dict(look=(-.8, 0)), (1.2, -.6, -2.6), 3.3), (-math.pi / 2, dict(lid=.7), (1.7, -.5, -.4), 3.6), (0, dict(glare=1, smile=1, lid=.9), (0, -1.6, -2.2), 3.0), (-.45, dict(jaw=.5, lid=1.1, look=(.6, 0)), (-1.5, .4, -2.4), 3.3), (0, dict(glare=1, smile=.6), (1.2, -1.2, -2.5), 4.6))):
        v = View((0, -.1, -z), (0, -.1 + .4 * (i == 5), 0), 1.35); M = rot(0, yaw, 0); head(v, (0, 0, 0) if i != 2 else (-.8, 0, 0), M, **q); i == 5 and crown(v, (0, .95, .1), rot(-.1), 1, 9)
        if i == 2: fire(v, (1.5, -.9, 0), .45, 3)
        L = v.light(.05, [], [(lamp, 1.9, 2.6)], rim=.1); o.append((eyes(v, v.seen(L, 1.)), 0))
    print((time.time() - t0) / 6); sheet(o, 'build/look_ilse.png', 3); from PIL import Image; Image.open('build/look_ilse.png').resize((786 * 2, 676), 0).save('build/look_ilse.png')
