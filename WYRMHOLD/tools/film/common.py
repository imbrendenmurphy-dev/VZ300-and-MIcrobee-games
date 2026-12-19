"""What every scene shares: the clip record, poses, the hero with what he carries, camera tricks, stock sounds.

A clip's window opens after `win` pictures and closes after `wend` (255: at its end).  `moves` maps
moves (bits, may be combined) to the clip they cut to; any other move goes to `wrong` (None: ignored).
After its last picture a clip goes on to `miss` (DEATH: a life is lost, the scene replays).
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, '..')
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, '..', '..', 'mockup'))
import scenes
from core import Canvas, W, H, NAMES, XX, YY, ASPECT, text, quad_mask
from hero import Hero
import sfx, cast, sets, paint, letters

UP, DOWN, LEFT, RIGHT, FIRE = 1, 2, 4, 8, 16
MOVES = (UP, DOWN, LEFT, RIGHT, FIRE)
CHECKPOINT, REFILL = 4, 8
SWORD, SHIELD, RUBY, KEY, BLESS = 1, 2, 4, 8, 16
DEATH, IGN = 255, 254
FPS = 3546894.0 / 141360          # pictures a second (25.09)

# ---- the story clock.  Scenes are written in story time ("i"); every story unit is drawn as S pictures, so the
# whole film plays S times as long, with every move window and warning S times longer.  Loops over time use T(),
# cue times (Clip.at, win, wend) are story times.
S = float(os.environ.get('WYRM_STRETCH', '1.5'))
STEP = 1.0 / S


def T(a, b=None):
    """story times a..b, one for each picture"""
    if b is None:
        a, b = 0, a
    return [a + k * STEP for k in range(int(round((b - a) * S)))]


def P(t):
    """story time -> picture number"""
    return int(round(t * S))


def beat(i, n, ph=0):
    """True at the first picture of every n story units (the stretched 'i % n == ph')"""
    return math.floor((i - ph) / float(n)) != math.floor((i - ph - STEP) / float(n))


def jolt(i):
    """+1 / -1 on alternate pictures: camera shake"""
    return 1 if P(i) % 2 else -1


class Clip:
    def __init__(self, name, win=255, wend=255, moves=None, wrong=None, miss=DEATH, flags=0, give=0, test=0, alt=None,
                 share=None, signs=None, lead=None):
        self.name, self.moves, self.wrong, self.miss = name, moves or {}, wrong, miss
        self.win = win if win == 255 else P(win)      # (pictures from here on)
        self.wend = wend if wend == 255 else P(wend)
        self.flags, self.give, self.test, self.alt, self.share = flags, give, test, alt, share
        self.signs = signs              # None: a sign for each move the window takes; False: none; or a string 'LF'
        self.lead = P(letters.CUE_LEAD if lead is None else lead)
        self._snd = None
        self.frames = []
        self.cues = []                # (picture number, sound, gain)

    def add(self, cv):
        self.frames.append(cv.vzbytes())

    def sign_moves(self):
        if self.signs is False or self.win == 255 or self.share:
            return ''
        if self.signs:
            return self.signs
        out = ''
        for bits in self.moves:
            for ch, b in (('R', RIGHT), ('L', LEFT), ('U', UP), ('D', DOWN), ('F', FIRE)):
                if bits & b:
                    out += ch
                    break
        return out

    def paint_signs(self):
        """the move signs, painted into the pictures: they appear `lead` pictures before the window opens,
        throb while it is open, a bar under them running out with the time left"""
        mv = self.sign_moves()
        if not mv:
            return
        n = len(self.frames)
        w0, w1 = self.win, (n if self.wend == 255 else min(n, self.wend + 1))
        for p in range(max(0, w0 - self.lead), w1):
            cv = unbytes(self.frames[p])
            k = 1.0 if p >= w0 else min(1.0, (p - (w0 - self.lead) + 1) / 4.0)
            for m in mv:
                letters.cue(cv, m, k, p, p >= w0, 1.0 - (p - w0) / float(max(1, w1 - w0)))
            self.frames[p] = cv.vzbytes()
        self.cues.append((max(0, w0 - self.lead), lambda: sfx.chime([93, 100], .35, .22), 1.0))

    def borrow(self, src, p0, p1, gain=1.0):
        """pictures p0..p1 of another clip, with their sound"""
        at = len(self.frames)
        self.frames += src.frames[p0:p1]
        def snd(src=src, p0=p0, p1=p1):
            x = src.sound(1.0 / FPS, sfx.SR)
            return x[int(p0 / FPS * sfx.SR):int(p1 / FPS * sfx.SR)]
        self.cues.append((at, snd, gain))

    def at(self, t, fn, g=1.0):
        """a sound at story time t"""
        self.cues.append((t * S, fn, g))

    @property
    def n(self):
        """the clip's length so far, in story time"""
        return len(self.frames) * STEP

    def target(self, bit):
        for k, v in self.moves.items():
            if k & bit:
                return v
        return self.wrong if self.wrong is not None else IGN

    def record(self, sec, index):
        r = lambda n: n if n in (DEATH, IGN) else index[n]
        mv = [r(self.target(b)) for b in MOVES] if self.win != 255 else [IGN] * 5
        return [sec & 255, sec >> 8 & 255, sec >> 16 & 255, self.win, self.wend, self.flags, self.give, self.test,
                index[self.alt] if self.alt else 0] + mv + [r(self.miss), 0]

    def describe(self):
        w = '-' if self.win == 255 else '%d-%s' % (self.win, 'end' if self.wend == 255 else self.wend)
        mv = ' '.join('%s>%s' % (n, self.target(b)) for n, b in zip('UDLRF', MOVES) if self.target(b) != IGN) if self.win != 255 else ''
        extra = (' share ' + self.share if self.share else '') + (' if %d: %s' % (self.test, self.alt) if self.alt else '')
        return '%3d pics  window %-7s %s  miss>%s%s' % (len(self.frames), w, mv, 'DEATH' if self.miss == DEATH else self.miss, extra)

    def sound(self, packet_s, sr):
        if self._snd is None or self._snd[0] != (packet_s, sr, len(self.frames)):
            self._snd = ((packet_s, sr, len(self.frames)), self._sound(packet_s, sr))
        return self._snd[1]

    def _sound(self, packet_s, sr):
        dur = len(self.frames) * packet_s
        tr = sfx.Track(dur)
        for pic, fn, g in self.cues:
            y = fn() if callable(fn) else fn
            tr.put(pic * packet_s, y, g)
        x = tr.done(dur)
        n = int(round(dur * sr))
        return x[:n] if len(x) >= n else np.concatenate((x, np.zeros(n - len(x))))


def unbytes(b):
    """a picture's 2048 bytes back into a canvas"""
    a = np.frombuffer(b, np.uint8).reshape(H, W // 4)
    cv = Canvas('G')
    cv.px[:] = np.stack([(a >> 6) & 3, (a >> 4) & 3, (a >> 2) & 3, a & 3], -1).reshape(H, W)
    return cv


# ---------------------------------------------------------------- poses
def run_pose(ph):
    s, c = math.sin(ph), math.cos(ph)
    return dict(lean=16, head=4, hip_f=42 * s, kn_f=-12 - 60 * max(0, c), hip_b=-42 * s, kn_b=-12 - 60 * max(0, -c),
                sh_f=-50 * s, el_f=70, sh_b=50 * s, el_b=70, cape=60 + 10 * c, sword=None, mouth='shut', brow='brave')


def walk_pose(ph):
    s, c = math.sin(ph), math.cos(ph)
    return dict(lean=4, head=-4, hip_f=24 * s, kn_f=-8 - 25 * max(0, c), hip_b=-24 * s, kn_b=-8 - 25 * max(0, -c),
                sh_f=-25 * s, el_f=30, sh_b=25 * s, el_b=30, cape=35 + 5 * c, sword=None, mouth='shut', brow='brave')


CROUCH = dict(lean=35, head=-10, hip_f=75, kn_f=-110, hip_b=40, kn_b=-100, sh_f=-60, el_f=40, sh_b=-80, el_b=30, cape=40, sword=None, mouth='shut', brow='brave')
TAKEOFF = dict(lean=30, head=-15, hip_f=80, kn_f=-60, hip_b=-35, kn_b=-10, sh_f=140, el_f=-10, sh_b=-120, el_b=10, cape=80, sword=None, mouth='open', brow='brave')
AIR = dict(lean=30, head=10, hip_f=100, kn_f=-75, hip_b=-40, kn_b=-55, sh_f=115, el_f=-25, sh_b=-110, el_b=25, cape=100, sword=None, mouth='yell', brow='brave')
REACH = dict(lean=10, head=0, hip_f=70, kn_f=-20, hip_b=-20, kn_b=-70, sh_f=120, el_f=-10, sh_b=-140, el_b=20, cape=110, sword=None, mouth='yell', brow='scared')
LAND = dict(lean=40, head=-5, hip_f=70, kn_f=-110, hip_b=10, kn_b=-90, sh_f=60, el_f=30, sh_b=-160, el_b=20, cape=70, sword=None, mouth='open', brow='scared')
STAGGER = dict(lean=-15, head=-25, hip_f=20, kn_f=-20, hip_b=-30, kn_b=-30, sh_f=160, el_f=40, sh_b=-160, el_b=-40, cape=50, sword=None, mouth='open', brow='scared')
TEETER = dict(lean=28, head=-20, hip_f=18, kn_f=-6, hip_b=-26, kn_b=-20, sh_f=-150, el_f=-30, sh_b=160, el_b=30, cape=40, sword=None, mouth='open', brow='scared')
STAND = dict(lean=-4, head=-8, hip_f=12, kn_f=-4, hip_b=-12, kn_b=-4, sh_f=20, el_f=60, sh_b=-20, el_b=40, cape=35, sword=None, mouth='shut', brow='brave')
FLAIL = dict(lean=-30, head=-35, hip_f=40, kn_f=-70, hip_b=-20, kn_b=-90, sh_f=170, el_f=30, sh_b=-170, el_b=-30, cape=10, sword=None, mouth='yell', brow='scared')
SWORD_UP = dict(lean=-4, head=-12, sh_f=150, el_f=-20, sword=160, sh_b=-30, el_b=40, hip_f=28, kn_f=-6, hip_b=-22, kn_b=-8, cape=45, mouth='shut', brow='brave')
GUARD = dict(lean=8, head=-4, sh_f=95, el_f=-60, sword=40, sh_b=-40, el_b=50, hip_f=35, kn_f=-30, hip_b=-30, kn_b=-20, cape=50, mouth='shut', brow='scared')
DIVE = dict(lean=-70, head=-40, sh_f=-170, el_f=0, sword=None, sh_b=-150, el_b=10, hip_f=30, kn_f=-60, hip_b=-10, kn_b=-80, cape=150, mouth='yell', brow='scared')
DUCK = dict(lean=30, head=-10, sh_f=40, el_f=80, sword=None, sh_b=-20, el_b=90, hip_f=90, kn_f=-140, hip_b=70, kn_b=-140, cape=30, mouth='shut', brow='scared')


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    out = {}
    for key in set(p) | set(q):
        a, b = p.get(key), q.get(key)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            out[key] = lerp(a, b, k)
        else:
            out[key] = b if k > 0.5 else a
    if p.get('sword') is None or q.get('sword') is None:
        out['sword'] = q.get('sword') if k > 0.5 else p.get('sword')
    return out


def ease(k):
    return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, k)))


def ground(hx, pose, scale=1.1, floor=None):
    """hy that stands the hero's lowest foot on the floor line"""
    floor = scenes.BRIDGE_Y if floor is None else floor
    cv = Canvas('G')
    m = Hero(scale).draw(cv, 64, 20, pose, outline=False)      # (the height does not depend on x)
    rows = np.where(m.any(axis=1))[0]
    return 20 + (floor - 1 - rows.max())


def shake(cv, k):
    if k:
        cv.px[:] = np.roll(cv.px, k, 0)
    return cv


def fade(cv, lvl, colour='B'):
    if lvl > 0:
        cv.px[quad_mask(np.full((H, W), min(16, lvl * 16)))] = NAMES[colour]
    return cv


KNEEL = dict(lean=12, head=6, hip_f=85, kn_f=-85, hip_b=10, kn_b=-105, sh_f=40, el_f=40, sh_b=-20, el_b=40, cape=25, sword=None, mouth='shut', brow='brave')
DRINK = dict(lean=55, head=25, hip_f=90, kn_f=-95, hip_b=15, kn_b=-110, sh_f=70, el_f=30, sh_b=60, el_b=40, cape=20, sword=None, mouth='open', brow='brave')
CHOKE = dict(lean=-10, head=-25, hip_f=85, kn_f=-85, hip_b=10, kn_b=-105, sh_f=150, el_f=-150, sh_b=140, el_b=-140, cape=25, sword=None, mouth='yell', brow='scared')
LIE = dict(lean=95, head=0, hip_f=95, kn_f=-10, hip_b=85, kn_b=-20, sh_f=150, el_f=10, sh_b=120, el_b=20, cape=110, sword=None, mouth='open', brow='scared')
SLASH0 = dict(lean=-8, head=-10, sh_f=200, el_f=-30, sword=215, sh_b=-40, el_b=50, hip_f=30, kn_f=-10, hip_b=-25, kn_b=-10, cape=45, mouth='shut', brow='brave')
SLASH1 = dict(lean=22, head=0, sh_f=80, el_f=-5, sword=85, sh_b=-60, el_b=30, hip_f=50, kn_f=-30, hip_b=-30, kn_b=-10, cape=70, mouth='yell', brow='brave')
HOLDUP = dict(lean=-6, head=-15, sh_f=175, el_f=-5, sh_b=-30, el_b=40, hip_f=20, kn_f=-6, hip_b=-18, kn_b=-6, cape=50, sword=None, mouth='open', brow='brave')
TIPTOE = lambda ph: dict(walk_pose(ph), lean=14, head=-6, sh_f=60 + 15 * math.sin(ph), el_f=-70, sh_b=40, el_b=-60, cape=20, mouth='shut', brow='scared')
BLOCK = dict(lean=10, head=-4, sh_f=100, el_f=-80, sword=None, sh_b=-40, el_b=50, hip_f=35, kn_f=-30, hip_b=-30, kn_b=-20, cape=50, mouth='shut', brow='brave')
SNEER = dict(STAND if False else {}, )


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    out = {}
    for key in set(p) | set(q):
        a, b = p.get(key), q.get(key)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            out[key] = lerp(a, b, k)
        else:
            out[key] = b if k > 0.5 else a
    if p.get('sword') is None or q.get('sword') is None:
        out['sword'] = q.get('sword') if k > 0.5 else p.get('sword')
    return out


def ease(k):
    return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, k)))


def clamp01(k):
    return min(1.0, max(0.0, k))


def seg(i, a, b):
    """0..1 as i goes from a to b"""
    return clamp01((i - a) / float(b - a))


_ground = {}


def ground(hx, pose, scale=1.1, floor=None):
    """hy that stands the hero's lowest point on the floor line"""
    floor = scenes.BRIDGE_Y if floor is None else floor
    key = (tuple(sorted((k, round(v, 2) if isinstance(v, float) else v) for k, v in pose.items())), round(scale, 3))
    if key not in _ground:
        cv = Canvas('G')
        m = Hero(scale).draw(cv, 64, 20, pose, outline=False)
        rows = np.where(m.any(axis=1))[0]
        _ground[key] = 20 - (rows.max() if len(rows) else 20)
    return _ground[key] + floor - 1


def shake(cv, k):
    if k:
        cv.px[:] = np.roll(cv.px, k, 0)
    return cv


def fade(cv, lvl, colour='B'):
    if lvl > 0:
        cv.px[quad_mask(np.full((H, W), int(min(16, lvl * 16))))] = NAMES[colour]
    return cv


def hero(cv, x, floor, pose, s=1.1, face=1, rim=None, hold=None, glow_sword=False, t=0, y=None, shieldon=False):
    """The hero, feet on `floor` (or hips at y), with what he holds in his front hand:
    'stone' (the Sunstone), 'ruby', 'key', 'potion'.  glow_sword: green fire on the enchanted blade."""
    hy = ground(x, pose, s, floor) if y is None else y
    sil = Hero(s).draw(cv, x, hy, pose, face=face, rim=rim)
    r = cast.Rig(x, hy, pose, s, face)
    hx, hy2 = r['hand_f']
    if glow_sword and pose.get('sword') is not None:
        tip = r.P(*r.A(pose['sword'], 13, *r.u['hand_f']))
        blade = Canvas.capsule(hx, hy2, tip[0], tip[1], 0.9 * s, 0.35 * s)
        cast.enchant(cv, blade, t)
    if shieldon:
        cast.shield(cv, hx + face * 1, hy2, 0.8 * s)
    if hold == 'stone':
        paint.sunstone(cv, hx + face * 0.5, hy2 - 2, t, 2.0 * s / 1.1, held=True)
    elif hold == 'ruby':
        cast.ruby_gem(cv, hx, hy2 - 1, 0.3, t)
    elif hold == 'key':
        cast.key(cv, hx + 2, hy2, 0.8)
    elif hold == 'potion':
        cast.potion(cv, hx, hy2 - 1)
    return sil


def fadein(cv, i, n=6):
    if i < n:
        fade(cv, 1 - i / float(n))
    return cv


def fadeout(cv, i, start, n=8):
    if i >= start:
        fade(cv, min(1, (i - start) / float(n)))
    return cv


def letterbox(cv, h=4):
    cv.px[:h] = NAMES['B']; cv.px[H - h:] = NAMES['B']
    return cv


# ---------------------------------------------------------------- stock sounds
def death_sting():
    x = sfx.brass([50, 53, 57], .7) * .8
    y = sfx.brass([49, 52, 56], 1.4) * .8
    return np.concatenate((x, y)) + np.concatenate((sfx.timp(38, .7), sfx.timp(33, 1.4)))


def win_sting():
    return sfx.melody(sfx.THEME_SHORT, .3) * .8


def item_sting():
    a, b = sfx.harp([62, 66, 69, 74, 78], .07, 1.4), sfx.shimmer(1.2, .5, 86)
    n = max(len(a), len(b))
    return np.pad(a, (0, n - len(a))) + np.pad(b, (0, n - len(b)))


def footsteps(clip, pics, g=.8):
    for p in pics:
        clip.at(p, sfx.thud, g)


def bed(clip, n, kind):
    """a scene's ambience under the whole clip"""
    d = n * S / FPS + .5
    if kind == 'night':
        clip.at(0, lambda: sfx.wind(d) * .5)
    elif kind == 'dungeon':
        clip.at(0, lambda: sfx.wind(d) * .25)
        for k in range(0, int(n), 23):
            clip.at(k + 7, sfx.drip, .35)
    elif kind == 'abyss':
        clip.at(0, lambda: sfx.wind(d) * .45)
        clip.at(0, lambda: sfx.rumble(d) * .35)
    elif kind == 'lair':
        clip.at(0, lambda: sfx.rumble(d) * .3)
        clip.at(0, lambda: sfx.breath(min(d, 3.0)) * .4)
    elif kind == 'garden':
        clip.at(0, lambda: sfx.water(d) * .6)
        for k in range(0, int(n), 17):
            clip.at(k + 3, sfx.drip, .3)
    elif kind == 'ghost':
        clip.at(0, lambda: sfx.wind(d) * .4)
        clip.at(0, lambda: sfx.choir([50, 57], d, 'o') * .12)


def walk(x0, x1, n, fn=None):
    """n poses and positions walking from x0 to x1, with the picture numbers of the footfalls"""
    fn = fn or walk_pose
    out, steps = [], []
    for i in range(n):
        k = i / max(1, n - 1)
        ph = i * math.pi / 5
        out.append((lerp(x0, x1, k), fn(ph)))
        if i % 5 == 0: steps.append(i * STEP)
    return out, steps
