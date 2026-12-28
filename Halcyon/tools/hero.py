"""Merrin, and the sword.   py tools/hero.py -> build/look_hero.png: every pose, and the walk and the blows as they are put together
Poses: for each way (d u l r) stand, step, step, wind-up, blow.  They lie in the second upper bank (HEROU).  The blade is drawn apart, at eight angles, and so is the arc it leaves in the air."""
import numpy as np, math
G, Y, B, R = 0, 1, 2, 3; K = dict(L=B, T=R, S=Y, C=G)
def fig(s, flip=False):
    q = s.split(); w = max(map(len, q)); assert all(len(r) == w for r in q), q; a = np.full((len(q), (w + 3) // 4 * 4), 255, np.uint8); o = (a.shape[1] - w) // 2
    for j, r in enumerate(q):
        for i, c in enumerate(r[::-1] if flip else r):
            if c != '.': a[j, o + i] = K[c]
    return a
HD = "...LLLL... .LLTTTTLL. LTTTTTTTTL LTSSTSSTTL LSLSSSLSSL .LSSSSSSL. "
HU = "...LLLL... .LLTTTTLL. LTTTTTTTTL LTTTTTTTTL LTTTTTTTTL .LLTTTTLL. "
HS = "..LLLLL... .LTTTTTLL. LTTTTTTTTL LTTTTSSSL. LTTSSSLSL. .LLSSSSSL. "
def mirror(s): return ' '.join(r[::-1] for r in s.split())
D1 = "LSLCCCCLL. LSLTTTTCSL .LLCCCCLL. .LSSLLSL.. .LLLL.LL.."
U1 = "LSLCCCCLL. LLLTTTTCSL .LCCCCCLL. ..LSLLSSL. ..LL.LLLL."
POSE = dict(
    d0=HD + ".LLCCCCLL. LSLCCCCLSL LSLTTTTLSL .LCCCCCCL. ..LSLLSL.. ..LLLLLL..", d1=HD + D1, d2=HD + mirror(D1),
    d3=HD + "LLLCCCCLL. SSCCCCCLSL LLLTTTTLSL .LCCCCCCL. .LSSLLSSL. .LLLLLLLL.", d4=HD + ".LLCCCCLL. LSCSSSSCSL .LTLSSLTL. LSSCCCCSSL LLLL..LLLL",
    u0=HU + ".LLCCCCLL. LSLCCCCLSL LSLTTTTLSL .LCCCCCCL. ..LSLLSL.. ..LLLLLL..", u1=HU + U1, u2=HU + mirror(U1),
    u3=HU + ".LLCCCCLLL LSLCCCCCSS LSLTTTTLLL .LCCCCCCL. .LSSLLSSL. .LLLLLLLL.", u4=HU + "LSLCCCCLSL .LCCCCCCL. .LTTTTTTL. LSSCCCCSSL LLLL..LLLL",
    s0=HS + "..LCCCCL.. ..LCSCCL.. ..LTSTTL.. ..LCCCCL.. ...LSSL... ...LLLL...", s1=HS + "..LCCCCLL. ..LCCSSSL. ..LTTTTL.. .LSSLLSSL. .LLL..LLL.", s2=HS + ".LLCCCCL.. LSSSCCCL.. .LLTTTTL.. ..LSSLSSL. ..LLL.LLL.",
    s3=HS + "LLLCCCCL.. SSSCCCCL.. LLLTTTTL.. .LCCCCCL.. .LSSLLSSL. .LLL..LLL.", s4=HS + "..LCCCCLLL ..LCCSSSSS ..LTTTTLLL .LSSCCSSL. LLLL..LLLL")
def pose(w, k): return fig(POSE[('s' if w in 'lr' else w) + str(k)], w == 'l')
POSES = [(w, k) for w in 'dulr' for k in range(5)]
CONCHER = fig("..LLLLL..... .LTTTTTL.... LTTTTTTTL... LTTTSSSLLLLL LTTSSLSLSSTL .LLSSSLSSTTL ..LSSSLSSTTL ..LCCLLLSSTL ..LCSSSSLLLL ..LTTTLLL... ..LCCCCL.... ...LSSL..... ...LLLL.....")
SHELL = fig("....LLLL.. ..LLSSTSL. LLSSSTTTSL LLSSSTTTSL LLSSSSTTSL ..LLLSSSL. .....LLL..")   # the same from the side, its mouth away from us
HOLD = fig("LSL....LSL LSLLLLLLSL " + HD.replace("...LLLL... ", "") + ".LCCCCCCL. ..LCCCCL.. ..LTTTTL.. .LCCCCCCL. ..LSLLSL.. ..LLLLLL..")
# ---- the blade from its hilt outwards: east, south-east, south; the others are these turned over.  A dot is 2 wide and 3 high
E_ = fig(".L.......... LTLLLLLLLLL. LTSSSSSSSSSL LTLLLLLLLLL. .L..........")
S_ = fig(".LLL. LTTTL .LSL. .LSL. .LSL. .LSL. .LSL. ..L..")
SE = fig(".LL........ LTTLL...... LTTSSLL.... .LLLSSSLL.. ...LLSSSSL. .....LLSSSL .......LLLL")
fl, up = (lambda a: a[:, ::-1]), (lambda a: a[::-1])
BLADE = [E_, SE, S_, fl(SE), fl(E_), up(fl(SE)), up(S_), up(SE)]                # clockwise on the screen, from the east
HAND = 9.; LONG = dict(x=24, y=24)                                                # how far from our middle the hilt is, units (half dots across)
def at(k):
    """where blade k goes: from our feet's middle to the middle of its lowest row"""
    a = k * math.pi / 4; b = BLADE[k]; w = [12, 12, 5, 12][k % 4]; h = b.shape[0]; mid = (8 + 11, 7 + 8.5, 7 + 12, 7 + 8.5)[k % 4]
    return round(math.cos(a) * mid / 2), round(-4 + math.sin(a) * mid / 3 + h / 2)
def arc(way, thin):
    """what the blade leaves in the air: a crescent 100 degrees wide.  -> the drawing, where its middle and foot go from our feet"""
    c = dict(r=0, d=90, l=180, u=270)[way]; x, y = np.meshgrid(np.arange(-20, 20), np.arange(-16, 16)); u, v = (x + .5) * 2, (y + .5) * 3; r = np.hypot(u, v); a = (np.degrees(np.arctan2(v, u)) - c + 180) % 360 - 180
    out = 33.; w = (6. if thin else 13.) * np.clip(1 - (np.abs(a) / 66) ** 2, 0, 1); m = (r < out) & (r > out - w) & (w > 1); I = np.full(m.shape, 255, np.uint8); I[m] = Y
    e = m & (r > out - 2.6); I[e] = B; f = m & (r < out - w * .6) & ~e; I[f & ((x + y) % 2 == 0)] = B; I[f & ((x + y) % 2 != 0)] = 255
    q = np.nonzero(m); y0, y1, x0, x1 = q[0].min(), q[0].max() + 1, q[1].min(), q[1].max() + 1; b = I[y0:y1, x0:x1]; W = (b.shape[1] + 3) // 4 * 4; o = np.full((b.shape[0], W), 255, np.uint8); p = (W - b.shape[1]) // 2; o[:, p:p + b.shape[1]] = b
    return o, x0 - 20 - p + W // 2, y1 - 16 - 4
ARC = [arc(w, t) for w in 'dulr' for t in (0, 1)]
SHD = fig("LLLLLL LTSSTL LSTTSL LTSSTL .LTTL. ..LL..")          # the shield: from the front, from the side
SHS = fig(".LL. LTSL LSTL LSTL LTSL .LL.")
SPARK = fig("L..L..L .L.S.L. ..SSS.. LSSSSSL ..SSS.. .L.S.L. L..L..L")
if __name__ == '__main__':
    import os; from PIL import Image
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); PAL = [(40, 210, 60), (240, 230, 90), (40, 50, 190), (190, 40, 40)]
    def put(I, a, x, y): y -= a.shape[0]; x -= a.shape[1] // 2; t = I[y:y + a.shape[0], x:x + a.shape[1]]; m = a != 255; t[m] = a[m]
    N = 9; I = np.zeros((4 * 34, N * 40), np.uint8); I[:, 160:] = 0; I[68:] = Y
    for j, w in enumerate('dulr'):
        base = j * 34 + 24; F = dict(d=2, u=6, l=4, r=0)[w]
        for i, k in enumerate((0, 1, 0, 2)): put(I, pose(w, k), 12 + i * 16, base)
        for i, (k, da, arc_) in enumerate(((3, 2, None), (3, 1, None), (4, 0, 0), (4, -1, 0), (4, -1, 1), (0, 0, None))):
            x = 92 + i * 44; b = (F + (da if w != 'r' else -da)) % 8; dx, dy = at(b)
            if w == 'u': put(I, BLADE[b], x + dx, base + dy)
            if arc_ is not None: q = ARC['dulr'.index(w) * 2 + arc_]; put(I, q[0], x + q[1], base + q[2])
            put(I, pose(w, k), x, base)
            if w != 'u' and i < 5: put(I, BLADE[b], x + dx, base + dy)
    im = np.array(PAL, np.uint8)[I]; Image.fromarray(np.repeat(np.repeat(im, 9, 0), 6, 1)[:, :6 * 360]).resize((1800, 1020), 0).save('build/look_hero.png')
