"""The films' camera work: pictures of the circuits from anywhere, with craft in them.
GW_TRACK=t py tools/shots.py NAME frames out.npy      py tools/shots.py --look out.png NAME ...  (a contact sheet)
A shot is a function of t (0-1) and k (the picture) -> camera, craft.  Distances in metres along the track, from u."""
import math, os, sys, subprocess, zlib
import numpy as np
V = 4.8                                 # metres a picture at top speed
TRACKS = ['NEON', 'CANYON', 'SUNSET', 'POLAR', 'HARBOUR', 'ORBIT', 'TEMPLE', 'INFERNO', 'SKYWAY', 'DEEP', 'SOLAR', 'NOVA', 'STEEL', 'DUNES', 'DATA']
SHOTS = {}
def shot(track):
    def f(fn): SHOTS[fn.__name__] = (TRACKS.index(track), fn); return fn
    return f
def place(u):
    return rg.fine(u) * rg.FINE
def P(s, x=0., y=0.): return rg.at(s) + rg.rightat(s) * x + rg.upat(s) * y
def eye(pos, target, up=(0, 0, 1.), roll=0):
    fw = rg.unit(np.asarray(target) - pos); up = np.asarray(up, float); rt = rg.unit(np.cross(fw, up)); u2 = np.cross(rt, fw)
    c, s = math.cos(roll), math.sin(roll); rt, u2 = rt * c + u2 * s, u2 * c - rt * s
    return pos, np.stack([rt, u2, fw])
def ship(pilot, s, x=0., y=.75, bank=None, flame=1., k=0, yaw=0., swap=False, size=1.):
    """a craft on the road at s, x metres off its middle"""
    f, r, u = rg.tangent(s), rg.rightat(s), rg.upat(s)
    if bank is None: bank = math.radians(np.clip(rg.BEND[int(s / rg.D) % rg.N] * 1.8, -26, 26))
    c, q = math.cos(bank), math.sin(bank); r2 = r * c - u * q; u2 = u * c + r * q
    c, q = math.cos(yaw), math.sin(yaw); f2 = f * c + r2 * q; r3 = r2 * c - f * q
    t = craft.TEAM[pilot]; mouths = [(-.66, .06), (.66, .06)] if t == 0 else [(0, .11)] if t == 1 else [(0, .08), (-.82, -.02), (.82, -.02)]; F = []
    if flame:
        for i, (a, b) in enumerate(mouths):
            w = .2 if not (t == 2 and i) else .1; L = flame * (.5 + .3 * ((k * 7 + i * 3) % 4) / 3)
            for m, g, l in (('R', 1.2, 1.0), ('Y', .7, .62)): F += [([(a - w * g, b, -1.06), (a + w * g, b, -1.06), (a, b, -1.06 - L * l)], m), ([(a, b - w * g, -1.06), (a, b + w * g, -1.06), (a, b, -1.06 - L * l)], m)]
    # lit and shaded sides
    L = np.array([-.45, .85, -.3]); L = L / np.linalg.norm(L); H = []
    for pts, m in craft.HULLS[t]:
        p = np.array(pts); n = np.cross(p[1] - p[0], p[2] - p[0]); nn = np.linalg.norm(n)
        if nn < 1e-9: continue
        n = n / nn * (1 if n @ (p.mean(0) - [0, .05, .1]) > 0 else -1); H.append((pts, 'D' if m == 'H' and n @ L < -.05 else m))
    return (P(s, x, y + .12 * math.sin(k * .35 + pilot)), np.stack([r3, u2, f2]) * size, craft.colours(pilot, swap), H, F)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t

# ================================================================ the attract film
@shot('ORBIT')
def deep(t, k):                         # high over the ring road, the world below: down towards it
    s = place(1.2) + k * V * .55; a = P(s + 60, 60, 0); pos = P(s, mix(70, 9, ease(t)), mix(60, 6, ease(t)))
    return eye(pos, P(s + mix(45, 12, ease(t)), 0, 0), roll=mix(.5, 0, ease(t))), [ship(1, s + 26, 0, k=k), ship(4, s + 18, 2, k=k), ship(0, s + 11, -2, k=k)], .9
@shot('ORBIT')
def flyby(t, k):                        # beside the road as three go by, slowly
    s0 = place(3.0); c = P(s0, 4.2, 1.5); lead = s0 - 30 + k * V * .3; a = P(lead - 3, 0, .8)
    return eye(c, a + (0, 0, .3)), [ship(1, lead, .2, k=k), ship(0, lead - 8, -2.0, k=k), ship(2, lead - 15, 1.2, k=k)], .95
@shot('NEON')
def neon(t, k):                         # low behind, swinging round to the side
    s = place(1.6) + k * V; a = ease(t * 1.3); x = 2.2 * math.sin(k * .06)
    return eye(P(s - 6.2 + 3.4 * a, x + 4.2 * a, 2.0 - .5 * a), P(s + 3 - 2 * a, x, .9), rg.upat(s), roll=.10 * math.sin(k * .06)), [ship(0, s, x, k=k), ship(3, s + 9, -2.2, k=k), ship(5, s + 17, 1.8, k=k)], .85
@shot('CANYON')
def canyon(t, k):
    s = place(8.7) + k * V; return eye(P(s - 7, 0, 3.6), P(s + 5, 0, .7), rg.upat(s)), [ship(2, s, -1.6, k=k), ship(1, s + 5, 1.8, k=k)], .9
@shot('SUNSET')
def coast(t, k):                        # looking back at them, the sun behind
    s = place(12.9) + k * V; return eye(P(s + 7, 1.8, 1.7), P(s - 5, -.2, 1.0), rg.upat(s)), [ship(4, s, .6, k=k), ship(5, s - 6, -2, k=k), ship(3, s - 12, 1.5, k=k)], .9
@shot('POLAR')
def polar(t, k):
    s = place(10.6) + k * V; return eye(P(s - 6, 1.6, 2.2), P(s + 6, 0, .9), rg.upat(s), roll=.08), [ship(3, s, 1.0, k=k, swap=True), ship(0, s + 7, -1.6, k=k, swap=True)], .9
@shot('HARBOUR')
def harbour(t, k):                      # from beside the bridge
    s = place(8.6) + k * V; return eye(P(s - 7, 8.5, 5.2), P(s + 5, 0, .8)), [ship(5, s, -1, k=k), ship(2, s + 8, 1.8, k=k), ship(1, s + 15, -1.5, k=k)], .9
@shot('TEMPLE')
def temple(t, k):
    s = place(13.1) + k * V; return eye(P(s + 6.5, -2.0, 2.6), P(s - 4, .2, .9), rg.upat(s)), [ship(1, s, 1.0, k=k, swap=True), ship(4, s - 5.5, -1.8, k=k, swap=True)], .9
@shot('INFERNO')
def inferno(t, k):
    s = place(1.5) + k * V; return eye(P(s - 5.5, -1.8, 1.6), P(s + 7, .6, 1.5), rg.upat(s), roll=-.12), [ship(2, s, -1.0, k=k), ship(3, s + 7, 1.6, k=k)], .85
@shot('NEON')
def loop(t, k):                         # the loop from outside
    s0 = place(16.45); mid = P(s0 - 1, 0, 0) + (0, 0, 27.); r = rg.rightat(s0 - 20) * [1, 1, 0]; f = rg.tangent(s0 - 20) * [1, 1, 0]; lead = s0 - 20 + k * V * .62
    return eye(mid + r * mix(100, 74, t) - f * mix(62, 6, t) + (0, 0, mix(-19, -8, t)), mid), [ship(0, lead, -1.4, bank=0, k=k, size=2.1), ship(1, lead - 18, 1.2, bank=0, k=k, size=2.1), ship(2, lead - 36, -.6, bank=0, k=k, size=2.1)], .95, 120
@shot('NEON')
def over(t, k):                         # and from the craft going round it
    s = place(16.45) - 40 + k * V * .8; return eye(P(s - 6.5, 0, 2.6), P(s + 7, 0, .8), rg.upat(s - 3)), [ship(0, s, 0, bank=0, k=k), ship(1, s + 9, 1.4, bank=0, k=k)], .8
@shot('ORBIT')
def roll(t, k):                         # through the corkscrew
    s = place(3.9) - 30 + k * V; return eye(P(s - 6.5, 0, 2.4), P(s + 8, 0, .8), rg.upat(s - 4)), [ship(4, s, 0, bank=0, k=k), ship(0, s + 9, 1.8, bank=0, k=k)], .8
@shot('CANYON')
def duel(t, k):                         # side by side, touching
    s = place(10.0) + k * V; g = abs(math.sin(k * math.pi / 24)); a, b = ship(1, s + .6, .2 - 1.6 * g, bank=.3 - .5 * (1 - g), k=k), ship(0, s, 2.6 + .5 * g, bank=.25 - .4 * g, k=k)
    return eye(P(s + 8.5, 3.6 - 3.4 * t, 2.5), P(s - 1.5, 1.2, .8), rg.upat(s), roll=.08), [a, b], .95
@shot('NEON')
def boost(t, k):                        # turbo: the camera falls behind
    v = V * (1 + .6 * ease(t * 2)); s = place(13.6) + k * v; return eye(P(s - mix(5.0, 9.5, ease(t * 1.5)), 0, 2.0), P(s + 9, 0, 1), rg.upat(s)), [ship(0, s, .8 * math.sin(k * .09), flame=1 + 1.4 * ease(t * 3), k=k)], mix(1.0, .62, ease(t * 1.4))
@shot('NEON')
def finish(t, k):                       # over the line, slowly
    s0 = rg.LAP; lead = s0 - 27 + k * V * .27; c = P(s0 + 9, 3.6, 1.3)
    return eye(c, P(min(lead, s0 + 6), .4, 1.0)), [ship(0, lead, 1.0, k=k), ship(1, lead - 5, -1.8, k=k), ship(3, lead - 13, 1.2, k=k)], .95

# ---- the new circuits
@shot('SOLAR')
def solar(t, k):                        # out of the tunnel, and the whole sky is a sun
    s = place(4.35) + k * V * 1.05; e = ease(t * 1.2); x = 1.6 * math.sin(k * .05)
    return eye(P(s - 7.5 + 2 * e, x * .6 - 2.5 * e, 2.6 - 1.1 * e), P(s + 7, x * .5, 1.4 + 1.5 * e), rg.upat(s), roll=mix(.22, -.2, t)), [ship(0, s, x, k=k), ship(1, s + 10, -1.8, k=k), ship(4, s + 19, 1.6, k=k), ship(3, s + 28, -.6, k=k)], .8
@shot('SOLAR')
def corona(t, k):                       # its great loop against the sun
    s0 = place(8.45); mid = P(s0 - 1, 0, 0) + (0, 0, 46.); d = np.array([.85, .53, 0]); q = np.array([d[1], -d[0], 0]); lead = s0 - 10 + k * V * .85
    return eye(mid - d * mix(118, 84, t) + q * mix(-44, 30, t) + (0, 0, mix(-34, -14, t)), mid + (0, 0, 4)), [ship(i, lead - 22 * i, (-1.4, 1.2, -.4, 1.5)[i], bank=0, k=k, size=2.6) for i in range(4)], .95, 150
@shot('SKYWAY')
def skyway(t, k):                       # over the clouds, sweeping from one side to the other
    s = place(6.6) + k * V * .9; e = ease(t); return eye(P(s - mix(14, 9, e), mix(17, -15, e), mix(9, 3.2, e)), P(s + 5, 0, 1.0), roll=mix(-.2, .25, e)), [ship(5, s, 1.2, k=k), ship(3, s + 7, -1.7, k=k), ship(0, s + 13, .8, k=k), ship(2, s + 21, -1, k=k)], .85
@shot('DEEP')
def abyss(t, k):                        # out of a tube over the reef
    s = place(8.5) - 40 + k * V; return eye(P(s - 7, 1.0 * math.sin(k * .05), 2.8 + .8 * t), P(s + 7, 0, .9), rg.upat(s), roll=.14 * math.sin(k * .07)), [ship(3, s, -1.2, k=k), ship(4, s + 8, 1.7, k=k), ship(1, s + 17, -.6, k=k)], .8
@shot('NOVA')
def gate(t, k):                         # towards the dying star
    s = place(1.0) + k * V; x = 1.8 * math.sin(k * .07); return eye(P(s - 6.5, x * .5, 2.4), P(s + 8, x * .3, 2.4), rg.upat(s), roll=.2 * math.sin(k * .07 + 1)), [ship(1, s, x, k=k), ship(0, s + 8, -1.4, k=k), ship(5, s + 17, 1.6, k=k)], .8
@shot('NOVA')
def spin(t, k):                         # through a roll with it
    s = place(12.4) - 30 + k * V; return eye(P(s - 6.5, 0, 2.4), P(s + 8, 0, .8), rg.upat(s - 4)), [ship(1, s, -.6, bank=0, k=k), ship(2, s + 9, 1.6, bank=0, k=k)], .8
@shot('STEEL')
def steel(t, k):
    s = place(8.6) + k * V; return eye(P(s + 6.5, 1.8, 2.0), P(s - 5, -.2, .9), rg.upat(s), roll=-.12), [ship(2, s, .6, k=k), ship(1, s - 6, -1.7, k=k), ship(4, s - 12, 1.4, k=k)], .85
@shot('DUNES')
def dunes(t, k):
    s = place(1.0) + k * V; return eye(P(s - 7, 1.8, 2.6), P(s + 6, 0, 1.0), rg.upat(s), roll=.12), [ship(3, s, .8, k=k, swap=True), ship(0, s + 7, -1.5, k=k, swap=True), ship(5, s + 14, 1.2, k=k, swap=True)], .85
@shot('DATA')
def core(t, k):                         # low, between the blocks
    s = place(10.5) + k * V * 1.05; x = 2.0 * math.sin(k * .06); return eye(P(s - 5.2, x * .8, 1.5), P(s + 8, x * .3, 1.2), rg.upat(s), roll=.16 * math.sin(k * .06 + .5)), [ship(4, s, x, flame=1.5, k=k), ship(3, s + 10, -1.6, k=k)], .72

# ================================================================ how to race
def chase(s, x, up=3.0, back=6.5, zoom=.85): return eye(P(s - back, x * .7, up * .9), P(s + 8, x * .5, .8), rg.upat(s)), zoom
@shot('SUNSET')
def intro(t, k):
    s = place(1.2) + k * V; v, z = chase(s, 0); return v, [ship(0, s, 1.0 * math.sin(k * .05), k=k), ship(1, s + 14, 2, k=k), ship(3, s + 22, -2, k=k)], z
@shot('SUNSET')
def steer(t, k):
    s = place(4.4) + k * V * .9; a = 2 * math.pi * k / 64; x = 2.7 * math.sin(a); v, z = chase(s, x * .4); return v, [ship(0, s, x, bank=.55 * math.cos(a), yaw=.22 * math.cos(a), k=k)], z
@shot('NEON')
def lane(t, k):
    s = -36 + k * V * .62; x = mix(1.6, -2.3, ease((k - 4) / 22)); v, z = chase(s, x * .5, 3.4); return v, [ship(0, s, x, k=k)], z
@shot('CANYON')
def turbo(t, k):
    e = ease((k - 60) / 14) * (1 - ease((k - 150) / 12)); s = place(20.9) + k * V + max(0, k - 60) * V * .22; v, z = chase(s, 0, 2.6, 6 + 3 * e, .85 - .2 * e); return v, [ship(0, s, .8 * math.sin(k * .05), flame=.8 + 1.6 * e, k=k)], z
@shot('NEON')
def slip(t, k):
    s = place(8.0) + k * V * 1.05; g = ease((k - 104) / 26); d = mix(15, 7.4, ease(k / 70)) - 24 * ease((k - 104) / 70); x = -.8 - 0 * g + 3.0 * g; v, z = chase(s, x * .4, 3.2, 7); return v, [ship(0, s, x, bank=.4 * math.sin(math.pi * g), flame=1 + 1.4 * g, k=k), ship(1, s + d, -.8, k=k)], z
@shot('INFERNO')
def pads(t, k):
    i = [q for q in sorted(rg.PADS) if q > rg.LANE1][1]; s = i * rg.SL - 230 + k * V; x = {1: -1.9, 2: 0, 3: 1.9}[rg.PADS[i]]; on = s > i * rg.SL; s += max(0, s - i * rg.SL) * .22; v, z = chase(s, x * .6, 3.4); return v, [ship(0, s, x * ease(k / 30), flame=2 if on else 1, k=k)], z
@shot('POLAR')
def walls(t, k):
    s = place(1.2) + k * V * .85; b = max(0, math.sin(2 * math.pi * k / 64)); x = 3.75 * b; v, z = chase(s, x * .5); return v, [ship(0, s, x - .3 * (x > 3.6) * (k % 3), bank=.5 * b, k=k, swap=True)], z
@shot('TEMPLE')
def rival(t, k):
    s = place(8.2) + k * V; d = 4 - 8 * t; return eye(P(s + 7.5, .5, 2.2), P(s - 4, 0, .9), rg.upat(s)), [ship(0, s, 1.6, k=k, swap=True), ship(4, s + d, -1.6, k=k, swap=True)], .85
@shot('INFERNO')
def ready(t, k):
    s = place(9.2) + k * V; v, z = chase(s, 0, 2.6); return v, [ship(0, s, 1.2, k=k), ship(1, s + 5, -2.0, k=k), ship(2, s + 14, 1.8, k=k), ship(3, s + 22, -1.5, k=k)], z

def one(a):
    name, n, k = a; v, c, z, *q = SHOTS[name][1](k / max(1, n - 1), k); return rg.frame(k, view=v, craft=c, zoom=z, clear=q[0] if q else 22)[0]
def key(name, n):
    here = os.path.dirname(os.path.abspath(__file__)); src = open(__file__).read(); i = src.index('\ndef %s(' % name); body = src[i:].split('\n@shot')[0].split('\ndef one')[0]; head = src[:src.index('# ====')]
    b = head + body + ''.join(open(os.path.join(here, f)).read() for f in ('render_game.py', 'tracks.py', 'craft.py')); return 'build/shots/%s_%d_%08x.npy' % (name, n, zlib.crc32(b.encode()))
def get(want):
    """[(name, pictures)] -> {name: array}; rendered in parallel, kept in build/shots"""
    os.makedirs('build/shots', exist_ok=True); todo = [(a, n, key(a, n)) for a, n in dict(want).items()]; ps = []
    for a, n, f in todo:
        if not os.path.exists(f):
            print('filming', a, n); ps.append(subprocess.Popen([sys.executable, 'tools/shots.py', a, str(n), f], env={**os.environ, 'GW_TRACK': str(SHOTS[a][0]), 'OMP_NUM_THREADS': '1'}))
            while sum(p.poll() is None for p in ps) >= 6: ps[[p.poll() is None for p in ps].index(True)].wait()
    for p in ps: assert p.wait() == 0
    return {a: np.load(f) for a, n, f in todo}
if __name__ == '__main__':
    if sys.argv[1] == '--look':
        from PIL import Image
        names = sys.argv[3:]; g = get([(n.split(':')[0], int(n.split(':')[1])) for n in names]); m = 8; im = Image.new('RGB', (m * 132, len(names) * 100)); import tracks
        PAL = np.array([[(0x30, 0xD2, 0), (0xC1, 0xE5, 0), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)], [(0xBF, 0xC8, 0xAD), (0x41, 0xAF, 0x71), (0xC8, 0x4E, 0xF0), (0xD4, 0x7F, 0)]], np.uint8)
        for y, n in enumerate(names):
            a = g[n.split(':')[0]]; p = PAL[tracks.T[SHOTS[n.split(':')[0]][0]]['colours']]
            for x in range(m): im.paste(Image.fromarray(p[a[int(x * (len(a) - 1) / (m - 1))]]).resize((128, 96), 0), (x * 132, y * 100))
        im.resize((im.width * 3 // 2, im.height * 3 // 2), 0).save(sys.argv[2]); sys.exit()
    import render_game as rg, craft
    rg.HORIZON = 37; rg.YY = rg.HORIZON - rg.ROW0 - (np.arange(rg.H * rg.SS)[:, None] + .5) / rg.SS + rg.XX * 0; rg.VY = (rg.YY / rg.FY)[..., None]      # look at the middle
    name, n, f = sys.argv[1], int(sys.argv[2]), sys.argv[3]; np.save(f + '.tmp.npy', np.stack([one((name, n, k)) for k in range(n)])); os.replace(f + '.tmp.npy', f)
