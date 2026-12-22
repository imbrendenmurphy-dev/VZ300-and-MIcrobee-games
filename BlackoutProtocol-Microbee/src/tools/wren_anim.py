"""Agent Wren's animation, posed on a jointed skeleton and rendered to 24 x 24 sprites.

Angles are degrees from straight down; positive swings a limb forward (the way
Wren faces).  Knees flex backwards, elbows forwards.  Each pose is drawn 8x
oversized with thick limbs and round joints, the far-side limbs first and the
near-side limbs with a dark outline so overlapping limbs stay readable, then
box-filtered down to 24 x 24 and thresholded.

python tools/wren_anim.py   -> writes build/wren_preview.png
"""
import math
from PIL import Image, ImageDraw

S = 8                          # oversampling
W = H = 24
# segment lengths (pixels at 1x)
# A slim athletic woman seen from the side: small head, narrow waist, long legs.
HEAD_R, NECK, TORSO, THIGH, SHIN, FOOT = 2.2, 0.7, 5.9, 5.6, 5.5, 2.1
UARM, FARM = 3.9, 3.7
# limb widths at each end (they taper)
WID = dict(thigh=(2.7, 1.9), shin=(1.9, 1.3), foot=(1.5, 1.1), uarm=(1.7, 1.4), farm=(1.4, 1.1))
# the torso's depth going up from the hip: seat, waist, ribs, shoulders  (fraction, back, front)
TORSO_SHAPE = [(-0.10, 1.35, 0.95), (0.08, 1.45, 1.05), (0.38, 0.95, 1.0), (0.72, 1.2, 1.75), (0.95, 1.35, 1.25), (1.05, 0.7, 0.7)]

def vec(angle, length):
    a = math.radians(angle)
    return math.sin(a) * length, math.cos(a) * length          # +x forward, +y down

class Pose:
    def __init__(s, lean=0, hipA=0, kneeA=0, hipB=0, kneeB=0, shA=0, elA=0, shB=0, elB=0,
                 footA=90, footB=90, rot=0, ground=True, bob=0, head=0, dx=0, hair=(-20, -8)):
        s.__dict__.update(locals()); del s.__dict__['s']

def joints(p):
    """Skeleton points with the hip at the origin."""
    hip = (0.0, 0.0)
    tx, ty = vec(180 - p.lean, TORSO)                            # torso points up, leaning forward
    sh = (hip[0] + tx, hip[1] + ty)
    nx, ny = vec(180 - p.lean - p.head, NECK + HEAD_R)
    head = (sh[0] + nx, sh[1] + ny)
    out = dict(hip=hip, sh=sh, head=head)
    for side in 'AB':
        ha, ka, fa = getattr(p, 'hip' + side), getattr(p, 'knee' + side), getattr(p, 'foot' + side)
        x, y = vec(ha, THIGH); knee = (hip[0] + x, hip[1] + y)
        x, y = vec(ha - ka, SHIN); ankle = (knee[0] + x, knee[1] + y)
        x, y = vec(ha - ka + fa, FOOT); toe = (ankle[0] + x, ankle[1] + y)
        sa, ea = getattr(p, 'sh' + side), getattr(p, 'el' + side)
        x, y = vec(sa, UARM); elbow = (sh[0] + x, sh[1] + y)
        x, y = vec(sa + ea, FARM); hand = (elbow[0] + x, elbow[1] + y)
        out.update({'knee' + side: knee, 'ankle' + side: ankle, 'toe' + side: toe,
                    'elbow' + side: elbow, 'hand' + side: hand})
    if p.rot:                                                    # spin about the body's centre
        cx = sum(v[0] for v in out.values()) / len(out)
        cy = sum(v[1] for v in out.values()) / len(out)
        a = math.radians(p.rot); c, s_ = math.cos(a), math.sin(a)
        out = {k: (cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c) for k, (x, y) in out.items()}
    return out

def render(p):
    j = joints(p)
    xs = [v[0] for v in j.values()]; ys = [v[1] for v in j.values()]
    if p.ground:      # lowest point on the bottom row, centred on x = 12 + dx
        oy = (H - 0.6) - max(ys) - p.bob
    else:             # airborne: centre the whole figure
        oy = H / 2 - (min(ys) + max(ys)) / 2
    ox = W / 2 + p.dx - (j['hip'][0] if p.ground else (min(xs) + max(xs)) / 2)
    img = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(img)
    P = lambda q: ((q[0] + ox) * S, (q[1] + oy) * S)
    def limb(a, b, ws, col=255, outline=False, gap=0.8):
        w0, w1 = ws
        if outline: limb(a, b, (w0 + 2 * gap, w1 + 2 * gap), 0)
        n = 14
        for q in range(n + 1):
            f = q / n; w = w0 + (w1 - w0) * f; r = w * S / 2
            x, y = P((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    near_ok = not p.rot            # no outlines on the tucked spin
    def side(sd, near):
        o = near and near_ok
        limb(j['hip'], j['knee' + sd], WID['thigh'], outline=o, gap=0.45)
        limb(j['knee' + sd], j['ankle' + sd], WID['shin'], outline=o, gap=0.5)
        limb(j['ankle' + sd], j['toe' + sd], WID['foot'], outline=o, gap=0.4)
    def arm(sd, near):
        o = near and near_ok
        limb(j['sh'], j['elbow' + sd], WID['uarm'], outline=o, gap=0.5)
        limb(j['elbow' + sd], j['hand' + sd], WID['farm'], outline=o, gap=0.5)
    bx, by = j['hip']; sx, sy = j['sh']; hx, hy = j['head']
    ux, uy = (sx - bx) / TORSO, (sy - by) / TORSO               # up the spine
    nx, ny = -uy, ux                                            # forward (the way she faces)
    vx, vy = hx - sx, hy - sy; vl = math.hypot(vx, vy); vx /= vl; vy /= vl    # up through the head
    gx, gy = -vy, vx                                            # the way her face points
    arm('B', False); side('B', False)                           # far side
    hb = (hx - gx * 1.5 + vx * 0.5, hy - gy * 1.5 + vy * 0.5)   # ponytail: two segments from the back of the head
    q = hb
    for k, (ang, ln) in enumerate(zip(p.hair, (2.6, 2.7))):
        hv = vec(ang, ln); e = (q[0] + hv[0], q[1] + hv[1])
        limb(q, e, ((1.7, 1.7) if k == 0 else (1.7, 0.7)), outline=False); q = e
    pts = [(bx + ux * TORSO * f - nx * bk, by + uy * TORSO * f - ny * bk) for f, bk, fr in TORSO_SHAPE] + \
          [(bx + ux * TORSO * f + nx * fr, by + uy * TORSO * f + ny * fr) for f, bk, fr in reversed(TORSO_SHAPE)]
    d.polygon([P(q) for q in pts], fill=255)
    limb(j['sh'], (hx - vx * 1.2, hy - vy * 1.2), (2.3, 2.3))   # neck
    x, y = P(j['head']); r = HEAD_R * S
    d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    limb((hx - gx * 0.6 + vx * 0.7, hy - gy * 0.6 + vy * 0.7), (hx - gx * 0.9, hy - gy * 0.9), (3.1, 2.8))   # hair
    limb((hx + gx * 0.9 - vx * 0.9, hy + gy * 0.9 - vy * 0.9), (hx + gx * 1.5 - vx * 0.7, hy + gy * 1.5 - vy * 0.7), (1.9, 1.3))  # jaw, nose
    cut = lambda a, b, w: d.line([P(a), P(b)], fill=0, width=max(1, int(w * S)))
    cut((hx + gx * 0.2 + vx * 0.35, hy + gy * 0.2 + vy * 0.35), (hx + gx * 2.6 + vx * 0.35, hy + gy * 2.6 + vy * 0.35), 0.95)     # goggles
    if near_ok:
        c = (bx + ux * 1.6, by + uy * 1.6)                      # belt
        cut((c[0] - nx * 2.2, c[1] - ny * 2.2), (c[0] + nx * 2.2, c[1] + ny * 2.2), 0.6)
    side('A', True)
    if near_ok:                                                 # boot tops
        for sd in 'BA':
            kx, ky = j['knee' + sd]; ax, ay = j['ankle' + sd]; f = 0.55
            m = (kx + (ax - kx) * f, ky + (ay - ky) * f); l = math.hypot(ax - kx, ay - ky)
            px, py = -(ay - ky) / l, (ax - kx) / l
            cut((m[0] - px * 1.4, m[1] - py * 1.4), (m[0] + px * 1.4, m[1] + py * 1.4), 0.3)
    arm('A', True)                                              # near side
    small = img.resize((W, H), Image.BOX)
    bm = [[1 if small.getpixel((x, y)) >= 104 else 0 for x in range(W)] for y in range(H)]
    # tidy: fill pin-holes, drop lone pixels (they shimmer at 50 Hz)
    def n4(x, y): return sum(bm[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                             if 0 <= x + dx < W and 0 <= y + dy < H)
    for y in range(H):
        for x in range(W):
            k = n4(x, y)
            if not bm[y][x] and k >= 3: bm[y][x] = 1
            elif bm[y][x] and k == 0: bm[y][x] = 0
    return bm

# --------------------------------------------------------------- the moves
def run_pose(t):
    f = 2 * math.pi * t
    def leg(ph):
        hip = 30 * math.sin(ph)
        knee = 14 + 78 * max(0.0, math.cos(ph - 0.5)) ** 1.6
        foot = 92 - 25 * max(0.0, -math.sin(ph))
        return hip, knee, foot
    hA, kA, fA = leg(f); hB, kB, fB = leg(f + math.pi)
    return Pose(lean=11, hipA=hA, kneeA=kA, footA=fA, hipB=hB, kneeB=kB, footB=fB,
                shA=-34 * math.sin(f), elA=78 + 12 * math.cos(f),
                shB=34 * math.sin(f), elB=78 - 12 * math.cos(f),
                bob=1.3 * abs(math.sin(f)) - 0.3, head=-6)

STAND = Pose(lean=1, hipA=4, kneeA=4, hipB=-3, kneeB=3, shA=6, elA=14, shB=-4, elB=10)
TURN = Pose(lean=-6, hipA=18, kneeA=10, hipB=-12, kneeB=24, shA=-30, elA=40, shB=25, elB=40)
CROUCH = Pose(lean=34, hipA=64, kneeA=104, hipB=52, kneeB=100, shA=-40, elA=30, shB=-28, elB=30, footA=96, footB=96)
TAKEOFF = Pose(lean=22, hipA=34, kneeA=60, hipB=-22, kneeB=12, shA=150, elA=10, shB=135, elB=15, footB=60, ground=False)
def tuck(rot):
    return Pose(lean=30, hipA=124, kneeA=146, hipB=124, kneeB=146, shA=96, elA=40, shB=96, elB=40,
                footA=70, footB=70, head=22, rot=rot, ground=False)
OPEN = Pose(lean=8, hipA=46, kneeA=48, hipB=24, kneeB=40, shA=80, elA=20, shB=60, elB=25, ground=False)
LAND = Pose(lean=30, hipA=58, kneeA=96, hipB=40, kneeB=88, shA=55, elA=30, shB=40, elB=30, footA=96, footB=96)
FALL = Pose(lean=-4, hipA=14, kneeA=34, hipB=-8, kneeB=40, shA=150, elA=20, shB=165, elB=15, ground=False)
KNEEL = [Pose(lean=26, hipA=86, kneeA=92, hipB=-6, kneeB=96, footB=150, shA=78, elA=18, shB=62, elB=30, head=10),
         Pose(lean=30, hipA=86, kneeA=92, hipB=-6, kneeB=96, footB=150, shA=62, elA=42, shB=86, elB=14, head=16)]

# ------------------------------------------------ rotoscoped from Muybridge (1887)
# Joint angles read by hand off Eadweard Muybridge's Animal Locomotion (public domain;
# ref/, tools/trace.py makes the gridded enlargements).  Same conventions as above.
#
# Plate 60, "running at a half-mile gait", frames 1-5 of the side-on row.  Frames 6-10
# are the same with the legs and arms swapped, so the 10-frame loop is exact.
#             lean (hip, knee, foot) near   (hip, knee, foot) far   (sh, el) near (sh, el) far  bob
RUN_KEYS = [(12, (60, 64, 92),   (-45, 22, 135),  (-50, 78), (16, 62),  0.0),
            (10, (39, 19, 90),   (-38, 57, 140),  (-45, 80), (20, 66),  0.0),
            (8,  (22, 7, 92),    (-22, 102, 125), (-30, 88), (10, 72),  0.3),
            (5,  (4, 12, 120),   (20, 121, 100),  (-15, 86), (-5, 78),  0.6),
            (8,  (-11, 24, 135), (54, 144, 95),   (5, 80),   (-25, 80), 1.4)]
def run_key(k):
    lean, a, b, sa, sb, bob = RUN_KEYS[k % 5]
    if k >= 5: a, b, sa, sb = b, a, sb, sa
    return Pose(lean=lean, hipA=a[0], kneeA=a[1], footA=a[2], hipB=b[0], kneeB=b[1], footB=b[2],
                shA=sa[0], elA=sa[1], shB=sb[0], elB=sb[1], bob=bob, head=-6)
RUN_FRAMES = 10
# Plate 363, "running somersault", side-on rows 1 and 3 (12 frames).  rot = how far the
# whole body has turned forward (0 upright, 90 head first, 180 upside down).
SOM = [Pose(lean=8, hipA=5, kneeA=15, hipB=-3, kneeB=10, shA=20, elA=30, shB=10, elB=20, head=10),          # 1 stand
       Pose(lean=15, hipA=25, kneeA=35, hipB=22, kneeB=32, shA=35, elA=30, shB=25, elB=30, head=10),         # 2 dip
       Pose(lean=30, hipA=45, kneeA=60, hipB=40, kneeB=55, shA=50, elA=20, shB=40, elB=25, head=15,
            footA=100, footB=100),                                                                            # 3 crouch
       Pose(lean=0, rot=90, hipA=65, kneeA=6, hipB=60, kneeB=8, shA=80, elA=10, shB=72, elB=14,
            footA=140, footB=140, head=10, ground=False),                                                     # 4 dive
       Pose(lean=0, rot=112, hipA=87, kneeA=50, hipB=80, kneeB=60, shA=150, elA=20, shB=140, elB=25,
            footA=130, footB=130, head=15, ground=False),                                                     # 5 arch over
       Pose(lean=0, rot=160, hipA=95, kneeA=95, hipB=70, kneeB=110, shA=95, elA=35, shB=80, elB=40,
            footA=110, footB=110, head=20, ground=False),                                                     # 6 inverted, tucking
       Pose(lean=0, rot=227, hipA=70, kneeA=88, hipB=78, kneeB=95, shA=90, elA=5, shB=60, elB=40,
            footA=120, footB=120, head=10, ground=False),                                                     # 7 legs over
       Pose(lean=0, rot=282, hipA=60, kneeA=105, hipB=72, kneeB=112, shA=85, elA=10, shB=110, elB=30,
            footA=100, footB=100, head=5, ground=False),                                                      # 8 on the back
       Pose(lean=0, rot=321, hipA=45, kneeA=90, hipB=52, kneeB=96, shA=40, elA=60, shB=50, elB=55,
            footA=95, footB=95, head=0, ground=False),                                                        # 9 sitting up
       Pose(lean=8, hipA=87, kneeA=102, hipB=78, kneeB=98, shA=37, elA=67, shB=45, elB=60, footA=96, footB=96),  # 10 landing
       Pose(lean=5, hipA=75, kneeA=95, hipB=60, kneeB=80, shA=60, elA=40, shB=50, elB=45, footA=96, footB=96),   # 11 rising
       Pose(lean=20, hipA=84, kneeA=125, hipB=-10, kneeB=10, shA=70, elA=30, shB=60, elB=35)]                     # 12 striding out
def airborne(p):
    q = Pose(**{k: v for k, v in p.__dict__.items()}); q.ground = False; return q

FRAMES = {}
FRAMES['stand'] = [SOM[0]]
FRAMES['run'] = [run_key(k) for k in range(RUN_FRAMES)]
# turning on the spot: three in-betweens (body squares to the screen and back)
TURN_A = Pose(lean=2, hipA=10, kneeA=8, hipB=-6, kneeB=14, shA=-12, elA=30, shB=12, elB=28)
TURN_B = Pose(lean=-4, hipA=4, kneeA=16, hipB=-14, kneeB=8, shA=-30, elA=50, shB=30, elB=50, head=-4)
FRAMES['turn'] = [TURN_A, TURN, TURN_B]
# the game's vault slots: crouch, takeoff, 7 spin frames, opening out, landing
FRAMES['vault'] = [SOM[2], SOM[3], SOM[4], SOM[5], SOM[6], SOM[7], SOM[8], airborne(SOM[9]), airborne(SOM[10]),
                   airborne(SOM[11]), SOM[9]]
FALL2 = Pose(lean=6, hipA=30, kneeA=60, hipB=-16, kneeB=20, shA=120, elA=40, shB=175, elB=30, ground=False)
FRAMES['fall'] = [FALL, FALL2]                                  # arms and legs flailing
# searching: kneel, reach in, rummage (two), on a loop
KNEEL_REACH = Pose(lean=30, hipA=86, kneeA=92, hipB=-6, kneeB=96, footB=150, shA=96, elA=8, shB=70, elB=30, head=14)
KNEEL_DIG = Pose(lean=34, hipA=86, kneeA=92, hipB=-6, kneeB=96, footB=150, shA=80, elA=46, shB=100, elB=20, head=20)
FRAMES['search'] = KNEEL + [KNEEL_REACH, KNEEL_DIG]
# caught: an electric jolt (arched back, arms thrown out, twice), a slump, then flat
ZAP1 = Pose(lean=-16, hipA=-10, kneeA=10, hipB=14, kneeB=20, shA=150, elA=10, shB=-150, elB=20, head=-20)
ZAP2 = Pose(lean=-8, hipA=12, kneeA=22, hipB=-12, kneeB=8, shA=-140, elA=30, shB=160, elB=10, head=-10)
SLUMP = Pose(lean=48, hipA=90, kneeA=110, hipB=70, kneeB=120, shA=20, elA=10, shB=10, elB=10, head=40, footA=100, footB=100)
LIE = Pose(lean=0, rot=-88, hipA=6, kneeA=10, hipB=-4, kneeB=16, shA=10, elA=20, shB=-10, elB=30, head=10)
FRAMES['die'] = [ZAP1, ZAP2, SLUMP, LIE]

# her standing pose: weight on one leg, near arm loose at her side (held in front of the
# waist it read as a belly), far arm behind
SOM[0] = Pose(lean=1, hipA=2, kneeA=3, hipB=-7, kneeB=5, shA=-9, elA=12, shB=9, elB=16, head=2, hair=(-26, -10))
FRAMES['stand'] = [SOM[0]]
# the ponytail streams out behind as she runs, whips round in the somersault, flies up in a fall
for k, q in enumerate(FRAMES['run']):
    b = math.sin(4 * math.pi * k / 10); q.hair = (-78 - 14 * b, -62 - 30 * b)
for q, h in zip(FRAMES['turn'], ((-40, -20), (10, 15), (45, 25))): q.hair = h
VH = [(-35, -20), (-95, -80), (-120, -100), (-175, -150), (130, 160), (75, 100), (20, 45), (-30, 0), (-60, -30), (-85, -60), (-150, -170)]
for q, h in zip(FRAMES['vault'], VH): q.hair = h
FRAMES['fall'][0].hair, FRAMES['fall'][1].hair = (-160, 170), (-150, -165)
for k, q in enumerate(FRAMES['search']): q.hair = ((-20, -4), (-26, -8), (-14, 4), (-24, -6))[k]
for q, h in zip(FRAMES['die'], ((-130, -150), (-100, -80), (30, 10), (-75, -85))): q.hair = h

# The standing frame is drawn by hand: it's the one you look at most.
STAND_PIX = """
..XXXX....
.XXXXXX...
XXXXX.....
XXXX.XXX..
XXXXXXXX..
XX.XXXX...
XX..XX....
X..XXXX...
..XXXXXX..
..XX.XXX..
..XX.XXX..
..XX.XX...
..XX.XX...
...X......
...XXXXX..
...XXXXX..
...XX.XX..
...XX.XX..
..XXX.XX..
..XX..XX..
..XX..XX..
..........
..XX..XX..
..XXX.XXX.
"""
def pixels(text, x0=7):
    rows = text.split()
    return [[1 if 0 <= x - x0 < len(r) and r[x - x0] == 'X' else 0 for x in range(W)] for r in rows]

def all_frames():
    order = []
    for name in ('stand', 'run', 'turn', 'vault', 'fall', 'search', 'die'):
        for i, p in enumerate(FRAMES[name]):
            order.append((name, i, pixels(STAND_PIX) if name == 'stand' else render(p)))
    return order

if __name__ == '__main__':
    fr = all_frames()
    Z = 6; cols = 12; rows = (len(fr) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W + 4) * Z + 8, rows * (H + 6) * Z + 8), (25, 25, 60))
    for k, (name, i, bm) in enumerate(fr):
        ox = (k % cols) * (W + 4) * Z + 8; oy = (k // cols) * (H + 6) * Z + 8
        for y in range(H):
            for x in range(W):
                c = (255, 255, 255) if bm[y][x] else (0, 0, 0)
                for a in range(Z - 1):
                    for b in range(Z - 1):
                        sheet.putpixel((ox + x * Z + a, oy + y * Z + b), c)
    sheet.save('build/wren_preview.png'); print(len(fr), 'frames')
