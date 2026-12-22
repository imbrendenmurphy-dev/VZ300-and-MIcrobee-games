"""The films between the title pages, for VMAX0.DAT: the attract film, how to race, the pilots.
py tools/film.py [NAME ...]    makes build/NAME.png (a contact sheet) and build/NAME.wav to look at and listen to.
A picture is 1/25 s; a bar of the title tune is 48 pictures, of the standings' tune 64."""
import threading
import math, os, subprocess, sys, wave, zlib
import numpy as np
from PIL import Image
import craft, hangar, letters, shots, synth, tracks, sfx
from sfx import SR
CLK = 3546894.0; PIC = 141360 / CLK
C = {'G': 0, 'Y': 1, 'B': 2, 'R': 3}
ONE = threading.Lock()
def quantise(k, K, npk, pcm):
    """62.5 kHz sound -> -1, 0, +1 at every latch write (VZANITY's noise-shaping search), cached"""
    exe = os.path.abspath('build/quant.exe')
    with ONE:           # several films ask at once; one compiles
        if not os.path.exists(exe): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-platform:x64', r'-out:build\quant.exe', '-r:System.Numerics.dll', r'tools\Quant.cs'])
    lat = np.array(k.lat, np.int64); t = np.append((lat[None] + np.arange(npk)[:, None] * K.PACKET).ravel(), npk * K.PACKET).astype(np.int32)
    need = int(npk * K.PACKET / CLK * SR) + 200; pcm = np.concatenate([pcm, np.zeros(max(0, need - len(pcm)))]).astype(np.float32)
    beam = '16' if os.environ.get('QUICK') else '64'; n = 'build/q%08x' % zlib.crc32(t.tobytes() + pcm.tobytes() + beam.encode() + b'4.5 2')
    if not os.path.exists(n):
        t.tofile(n + '_t'); pcm.tofile(n + '_i'); subprocess.check_call([exe, n + '_i', n + '_t', n + '_o', beam, '2500', '1', '4.5', '2']); os.remove(n + '_t'); os.remove(n + '_i'); os.replace(n + '_o', n)
    return np.fromfile(n, np.int8).reshape(npk, len(k.lat))
def pack(a): return ((a[:, 0::4] << 6) | (a[:, 1::4] << 4) | (a[:, 2::4] << 2) | a[:, 3::4]).astype(np.uint8).tobytes()

# ================================================================ drawing
def put(a, g, x, y):
    """lettering or a picture of letters, clipped"""
    h, w = g.shape; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(128, x + w), min(64, y + h)
    if x1 <= x0 or y1 <= y0: return
    q = g[y0 - y:y1 - y, x0 - x:x1 - x]
    for c, v in C.items(): a[y0:y1, x0:x1][q == c] = v
_art = {}
def art(s, h=13, most=122, **k):
    q = (s, h, most, tuple(sorted(k.items())))
    if q not in _art: _art[q] = letters.fit(s, most, h, **k)
    return _art[q]
def slam(a, s, k, n, y=6, **o):
    """a title that rushes in from the right, holds, and rushes off to the left, with streaks.  k of n pictures"""
    if not 0 <= k < n: return
    g = art(s, **o); x = (128 - g.shape[1]) / 2 + (128 * (1 - k / 5) ** 2 if k < 5 else (k % 2 == 0) * (k < 8) if k < n - 4 else -(k - n + 5) ** 2 * 9)
    if k < 6 or k >= n - 4:
        for r in range(1, g.shape[0], 3): a[max(0, y + r), max(0, int(x)) if k < 6 else 0:128 if k < 6 else max(0, int(x) + g.shape[1])] = C['Y']
    title(a, g, x, y)
BAND = [0]
def title(a, g, x, y):
    """on a leaning plate where the colours are buff, cyan, magenta and orange: it would be lost otherwise"""
    x, y = int(round(x)), int(round(y))
    if BAND[0]:
        for j in range(-2, g.shape[0] + 2):
            if 0 <= y + j < 64: o = (g.shape[0] - j) * 3 // 10; a[y + j, max(0, x - 5 + o):max(0, x + g.shape[1] + 1 + o - 3)] = C['R' if j in (-2, g.shape[0] + 1) else 'B']
        g = np.where(g == 'Y', 'G', g)
    put(a, g, x, y)
def say(a, s, y, col='Y', paper='B', x=None):
    """small letters on a strip"""
    x = (128 - 4 * len(s)) // 2 if x is None else x; a[max(0, y - 1):y + 6, max(0, x - 2):x + 4 * len(s) + 1] = C[paper]; b = np.full((64, 134), 9, np.uint8); hangar.small(b, x, y, s, col); m = b[:, :128] < 9; a[m] = b[:, :128][m]
def key(a, x, y, s, down):
    w = 4 * len(s) + 5; a[y:y + 9, x:x + w] = C['Y']; a[y + 1:y + 8, x + 1:x + w - 1] = C['Y' if down else 'B']
    if not down: a[y + 9:y + 10, x:x + w] = C['B']
    b = np.full((64, 134), 9, np.uint8); hangar.small(b, x + 3, y + 2, s, 'B' if down else 'Y'); m = b[:, :128] < 9; a[m] = b[:, :128][m]; return x + w + 3
def gauge(a, v, y=57, x=70):
    a[y:y + 6, x:x + 52] = C['B']; a[y, x:x + 52] = a[y + 5, x:x + 52] = C['Y']; a[y:y + 6, x] = a[y:y + 6, x + 51] = C['Y']; a[y + 1:y + 5, x + 1:x + 1 + int(50 * max(0, min(1, v)))] = C['G' if v > .25 else 'R']
def flash(a, k, n=2):
    if k < n: a[(np.add.outer(np.arange(64), np.arange(128)) % (k + 2)) == 0] = C['Y']
yy, xx = np.mgrid[0:64, 0:128]
def rays(k, a, cy=24, c='R'):
    ang = np.degrees(np.arctan2((yy - cy) * 1.5, xx - 64)) + k * 1.1; r = np.hypot((xx - 64) * .8, (yy - cy) * 1.2); a[(ang % 24 < 12) & ((xx + yy) % 2 == 0) & (r > 10)] = C[c]
def streaks(k, a, seed=3, n=26, c='G'):
    r = np.random.RandomState(seed)
    for i in range(n):
        y, l, v = r.randint(0, 64), r.randint(8, 40), r.randint(5, 13); x = (r.randint(0, 200) - k * v) % 200 - 40; a[y, max(0, x):max(0, x + l)] = C[c]
def logo(z):
    """V-MAX at any size"""
    w, h = max(4, 19 * z), max(6, round(23 * z)); q = ('logo', round(z, 2))
    if q not in _art: _art[q] = letters.art('V-MAX', w, h, face='YYYYGGG', drop='R', tx=max(1.5, 5 * z), ty=max(1.5, 4 * z), slant=.42, gap=2)
    return _art[q]

def clear(v):
    """a voice for a small speaker: no rumble, more of what makes words clear (1.5 to 4 kHz), every syllable about as loud as the next"""
    if not v.any(): return v
    v = sfx.filt(v, 260, 4500); v = v + 1.3 * sfx.filt(v, 1500, 4000)
    for n, p in ((2600, .55), (700, .25)): e = np.sqrt(sfx.box(v ** 2, n)); v = v * (e > .004) / (e + .05 * e.max()) ** p
    return np.tanh(v / np.sort(abs(v))[-len(v) // 400] * 1.5) * .92
class Film:
    def __init__(f, name): BAND[0] = 0; f.name = name; f.pics = []; f.sets = []; f.cues = []; f.voice = []
    def n(f): return len(f.pics)
    def add(f, a, st=0): f.pics.append(a); f.sets.append(st)
    def shot(f, name, n, over=None):
        a = SH[name]; st = tracks.T[shots.SHOTS[name][0]]['colours']; at = f.n()
        for k in range(n):
            p = a[k].copy(); BAND[0] = st
            if over: over(p, k)
            f.add(p, st)
        return at
    def cue(f, pic, y, g=1.0): f.cues.append((pic, y, g))
    def say(f, pic, text, voice='Hazel', rate=0, pitch=.88, g=1.0): f.voice.append((pic, sfx.say(text, voice, rate, pitch), g, text))
    def sound(f, song, order, lead=1.0):
        sec = f.n() * PIC; x = synth.play(song, order, sec, lead) * .5; v = np.zeros(len(x)); m = np.zeros(len(x)); end = 0
        for p, y, g in f.cues:
            i = int(p * PIC * SR); y = y[:max(0, len(x) - i)]; x[i:i + len(y)] += y * g
        for p, y, g, t in sorted(f.voice, key=lambda q: q[0]):
            i = int(p * PIC * SR)
            if i < end or i + len(y) > len(x): print('  %s: "%s" at %d overlaps or runs out (free from %d, ends %d of %d)' % (f.name, t, p, end / SR / PIC, (i + len(y)) / SR / PIC, f.n()))
            y = y[:max(0, len(x) - i)]; v[i:i + len(y)] += y * g; m[i:i + len(y)] = 1; end = i + len(y)
        # the music, then the voices well above it: what matters of both is below 4.5 kHz, all this speaker does cleanly
        m = np.clip(sfx.box(m, 9000) * 1.6, 0, 1); x = sfx.filt(x, 80, 4600); lv = np.sqrt(sfx.box(x ** 2, 9000)); x = x / (lv + .10) ** .55 * .74
        x = x * (1 - .80 * m) + clear(v); f.pcm = np.clip(sfx.filt(np.tanh(x * 1.35), 60, 5000) * 1.04, -1, 1); k = int(.12 * SR); f.pcm[-k:] *= np.linspace(1, 0, k); f.v = v; return f
    def out(f): return f.name, [pack(a) for a in f.pics], f.sets, f.pcm
def hum(n, f0=70, f1=95, g=.35):
    """engines"""
    d = n * PIC; t = sfx.T(d); f = f0 + (f1 - f0) * t / d; ph = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * ph * k * dd + k) / k ** .8 for k in range(1, 9) for dd in (1, 1.013)); return sfx.fade(sfx.filt(x, 60, 1500) * (1 + .3 * np.sin(2 * np.pi * 11 * t)), .1, .1) * g
def zoom(dur=.7, f0=900, f1=260, g=.8):
    """one goes past"""
    t = sfx.T(dur); q = t / dur; f = f1 + (f0 - f1) / (1 + np.exp((q - .5) * 16)); ph = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * ph * k) / k for k in range(1, 7)) * .5 + sfx.noise(dur, 400, 3500) * .9; return sfx.fade(x * np.exp(-((q - .5) * 4.2) ** 2), .02, .05) * g
def riser(n, g=.5):
    d = n * PIC; t = sfx.T(d); q = t / d; ph = np.cumsum(80 * 12 ** q) / SR; return (sfx.noise(d, 600, 5000) * q ** 2 + np.sin(2 * np.pi * ph) * q * .5) * g

WANT = [('deep', 96), ('flyby', 48), ('neon', 48), ('gate', 72), ('solar', 72), ('loop', 72), ('over', 48), ('canyon', 24), ('coast', 24), ('polar', 24), ('skyway', 72), ('abyss', 72), ('duel', 72), ('spin', 48), ('corona', 72),
        ('harbour', 24), ('temple', 24), ('inferno', 24), ('steel', 24), ('dunes', 24), ('core', 48), ('boost', 72), ('finish', 48),
        ('intro', 64), ('steer', 128), ('lane', 128), ('turbo', 192), ('slip', 192), ('pads', 128), ('walls', 128), ('rival', 128), ('ready', 128)]
# ================================================================ the attract film
def attract():
    """no words until the name: only speed, places and light, cut to the tune"""
    f = Film('attract'); F1 = lambda p, k: flash(p, k)
    f.shot('deep', 96); f.cue(0, hum(96, 45, 80, .5)); f.cue(36, riser(60))
    a = f.shot('flyby', 48, F1); f.cue(a, sfx.crash(1.0), .7); [f.cue(a + q, zoom(.8, 800 - 90 * i, 240)) for i, q in enumerate((10, 19, 27))]
    def fly(name, n, over=F1, f0=70, f1=95, g=.35):
        a = f.shot(name, n, over); f.cue(a, sfx.whoosh(.45), .8); f.cue(a, hum(n, f0, f1, g)); return a
    fly('neon', 48); a = fly('gate', 72, f0=60, f1=110); f.cue(a, sfx.crash(1.2), .5)
    a = fly('solar', 72, None, 80, 120); f.cue(a + 14, sfx.shimmer(2.0, .5))
    a = fly('loop', 72, f0=80, f1=130); a = f.shot('over', 48); f.cue(a, hum(48, 90, 140, .5))
    for n in ('canyon', 'coast', 'polar'): fly(n, 24, None)
    a = fly('skyway', 72, None); f.cue(a + 20, sfx.shimmer(1.6, .4, 79)); fly('abyss', 72, None, 50, 70)
    a = f.n()                                                                   # faces, two to a beat of the drum
    for i in range(6):
        for k in range(8):
            p = np.full((64, 128), C['B'], np.uint8); L = craft.colours(i); hot = L['H'] if L['H'] != 'B' else 'Y'; rays(k * 2 + i * 9, p, 30, 'R' if hot != 'R' else 'G'); b = np.full((hangar.H, 128), 9, np.uint8); hangar.helmet(b, 40 if i % 2 else 88, 27, i, i % 3); m = b < 9; sl = int((1 - min(1, k / 3)) * 60 - max(0, k - 3) * 2) * (-1 if i % 2 else 1)
            m2 = np.roll(m, sl, 1); p[4:4 + hangar.H][m2] = np.roll(b, sl, 1)[m2]; streaks(k + i * 8, p, 4, 10, hot); f.add(p)
        f.cue(a + i * 8, sfx.thud(.6), .8); f.cue(a + i * 8, sfx.whoosh(.2), .5)
    a = fly('duel', 72, f0=85, f1=90); [f.cue(a + q, sfx.clank(.5)) for q in (0, 24, 48)]
    a = fly('spin', 48, None); f.cue(a, sfx.whoosh(1.6), .6)
    a = fly('corona', 72, None, 50, 90, .5); f.cue(a, sfx.shimmer(2.5, .5, 67))
    for n in ('harbour', 'temple', 'inferno', 'steel', 'dunes'): keep = SH[n]; SH[n] = keep[4:]; fly(n, 12 if n in ('harbour', 'temple') else 16, None); SH[n] = keep
    fly('core', 48, None, 90, 150)
    a = f.shot('boost', 72, lambda p, k: streaks(k, p, 5, 6 + k // 5, 'Y')); f.cue(a, sfx.whoosh(1.2), 1.2); f.cue(a, hum(72, 90, 220, .6))
    a = f.n(); names = ['neon', 'gate', 'coast', 'solar', 'abyss', 'spin', 'inferno', 'core']; f.cue(a, riser(48), 1.1)            # all of it once more, faster and faster
    for i, (n, l) in enumerate(zip(names, (8, 8, 7, 6, 6, 5, 4, 4))): keep = SH[n]; SH[n] = keep[10:]; a = f.shot(n, l); SH[n] = keep; f.cue(a, sfx.whoosh(.15), .5)
    a = f.shot('finish', 48, F1); f.cue(a, sfx.crash(.8), .6); [f.cue(a + q, zoom(.7, 700 - 80 * i, 220)) for i, q in enumerate((14, 21))]; f.cue(a + 20, riser(28))
    a = f.n()
    for k in range(144):
        p = np.full((64, 128), C['B'], np.uint8); rays(k, p); streaks(k, p); z = 1.0 if k > 9 else [.12, .2, .32, .46, .62, .8, 1.0, 1.12, 1.06, 1.02][k]; g = logo(z); y = 23 - g.shape[0] / 2 + (k in (7, 9)); x = 64 - g.shape[1] / 2
        put(p, g, x, y + (5 if k > 9 else 0))
        if 30 < k % 64 < 46 and k > 9:                                          # light runs across it
            c = (k % 64 - 30) * 9 - 10; m = (abs(xx + yy * .6 - c - 14) < 4) & ((p == C['Y']) | (p == C['G'])); p[m] = C['R']
        if k == 6: flash(p, 0)
        if k > 52 and k % 24 < 17: put(p, art('PRESS RETURN', 9, 100), 14, 50)
        f.add(p)
    f.cue(a + 6, sfx.crash(1.6), 1.0); f.cue(a + 6, sfx.thud(2.0)); f.say(a + 14, 'V Max!', rate=-3); f.say(a + 72, 'Are you ready?', rate=0)
    I = [(0, 'p'), (2, 'pa')]; tune = [(b, 'lbpad!' if b in (0, 4, 8, 12) else 'lbpad') for b in range(16)]
    print('attract: %d pictures, %.2f bars' % (f.n(), f.n() / 48))
    return f.sound('title', I + tune + [(4, 'lbpad!'), 5, 6, 7, (8, 'lbpad!'), 9, (12, 'lbpad!'), 13, 14, (15, 'lbp!')]).out()

# ================================================================ how to race
def race():
    f = Film('race'); B = 64
    def head(p, s, k, n): slam(p, s, k, n, 1, h=10, most=104)
    a = f.shot('intro', B, lambda p, k: slam(p, 'HOW TO RACE', k - 4, 58, 6, h=14)); f.say(a + 12, 'How to race.'); f.cue(a, hum(B))
    def o(p, k):
        flash(p, k); head(p, 'STEER', k, 128); c = math.cos(2 * math.pi * k / 64); x = key(p, 4, 53, 'M', c < -.3); key(p, x, 53, ',', c > .3); x = key(p, 94, 53, 'Q', True); key(p, x, 53, 'A', False); say(p, 'GO', 47, x=95); say(p, 'BRAKE', 47, x=106); say(p, 'OR JOYSTICK', 56, x=33)
    a = f.shot('steer', 2 * B, o); f.say(a + 4, 'Steer with M and comma. Q to go, A to brake.', rate=2); f.cue(a, hum(2 * B))
    def o(p, k): flash(p, k); head(p, 'RECHARGE', k, 128); gauge(p, .15 + .85 * max(0, k - 26) / 80); say(p, 'POWER', 57, x=46)
    a = f.shot('lane', 2 * B, o); f.say(a + 4, 'Racing uses power. After the line, ride the striped lane to recharge.', rate=2); f.cue(a, hum(2 * B)); f.cue(a + 26, sfx.shimmer(3.0, .5))
    def o(p, k):
        on = 58 <= k < 156; flash(p, k); head(p, 'TURBO', k, 192); key(p, 4, 53, 'W', on); gauge(p, .95 - .7 * max(0, min(98, k - 58)) / 98); say(p, 'POWER', 57, x=46)
        if on: streaks(k, p, 5, 14, 'Y')
    a = f.shot('turbo', 3 * B, o); f.say(a + 14, 'Hold W for turbo.'); f.say(a + 78, 'You will fly. But it burns power, fast.', rate=1); f.cue(a, hum(58)); f.cue(a + 58, sfx.whoosh(1.0), 1.3); f.cue(a + 58, hum(98, 110, 190, .55)); f.cue(a + 156, hum(36))
    def o(p, k):
        flash(p, k); head(p, 'SLIPSTREAM', k, 192)
        if 44 < k < 104:
            for i in range(8): q = (k * 3 + i * 9) % 26; y = 34 + q; w = 3 + q // 2; p[y, 64 - 22 + i * 6 - (3 - i) * q // 9: 64 - 22 + i * 6 - (3 - i) * q // 9 + 2] = C['Y']
            say(p, 'TOW', 57, x=58)
    a = f.shot('slip', 3 * B, o); f.say(a + 4, 'Tuck in close behind a rival, and the slipstream pulls you along.', rate=1); f.say(a + 116, 'Then swing out, and pass.', rate=1); f.cue(a, hum(3 * B, 80, 120)); f.cue(a + 104, sfx.whoosh(.9), 1.0)
    def o(p, k): flash(p, k); head(p, 'BOOST', k, 128)
    a = f.shot('pads', 2 * B, o); f.say(a + 4, 'Hit the arrows, for a free boost.', rate=1); f.cue(a, hum(2 * B)); f.cue(a + 49, sfx.whoosh(1.0), 1.4); f.cue(a + 49, sfx.shimmer(1.0, .5, 76))
    def o(p, k):
        flash(p, k); head(p, 'WALLS HURT', k, 128); h = math.sin(2 * math.pi * k / 64) > .93; v = .9 - .3 * (k > 13) - .35 * (k > 77); gauge(p, v); say(p, 'POWER', 57, x=46)
        if h:
            r = np.random.RandomState(k)
            for i in range(22): p[36 + r.randint(-9, 10), min(127, 88 + r.randint(-12, 16))] = C['YR'[i & 1]]
    a = f.shot('walls', 2 * B, o); f.say(a + 26, 'Walls cost you speed, and power.', rate=1); f.cue(a, hum(2 * B)); [f.cue(a + q, sfx.crash(.6), .9) for q in (13, 77)]
    def o(p, k):
        flash(p, k); head(p, 'RIVALS', k, 128)
        if k > 70 and k % 16 < 12: put(p, art('+2', 14, 40), 84, 44)
    a = f.shot('rival', 2 * B, o); f.say(a + 4, 'In a championship, beat your rival, for two extra points.', rate=1); f.cue(a, hum(2 * B)); f.cue(a + 70, sfx.chime([72, 76, 79], .8), .5)
    def o(p, k):
        flash(p, k); slam(p, 'READY?', k - 4, 124, 3, h=14, most=90)
        if k > 40 and k % 24 < 17: title(p, art('PRESS RETURN', 11, 116), 6, 49)
    a = f.shot('ready', 2 * B, o); f.say(a + 10, 'Now show them how it is done.', rate=0); f.cue(a, hum(2 * B, 80, 150))
    o = [(b % 8, 'lbpad!' if b in (1, 3, 5, 8, 11, 13, 15, 17) else 'lbpad') for b in range(19)]; o[0] = (0, 'bpad'); return f.sound('stand', o, .9).out()

# ================================================================ the pilots
SPOKEN = ['Jinx, the new face.', 'Vega, the champion.', 'Rook, built like a wall.', 'Kite, as smooth as silk.', 'Juno, all turbo.', 'Moss, always behind you.']
CAST = [('Zira', 1, 1.12), ('Hazel', 0, 1.0), ('Zira', -2, .74), ('Hazel', 0, 1.16), ('Zira', 3, 1.28), ('Hazel', -2, .76)]
def pilots():
    f = Film('pilots'); a = f.n()
    for k in range(48):
        p = np.full((64, 128), C['B'], np.uint8); rays(k, p, 31); streaks(k, p); slam(p, 'THE PILOTS', k - 2, 46, 23, h=17); f.add(p)
    f.say(a + 10, 'Meet the pilots.'); f.cue(a, sfx.whoosh(.5), 1.0)
    for i in range(6):
        a = f.n(); L = craft.colours(i); hot = L['H'] if L['H'] != 'B' else 'Y'; name = hangar.INFO[i][0]
        for k in range(144):
            p = np.full((64, 128), C['B'], np.uint8)
            if k < 76:              # the craft on its turntable, its figures growing
                q = PG[i][(k + 6) % hangar.TURNS].copy(); w = min(30, max(0, (k - 8) * 2)); q[27:57, 25 + w:55] = np.where(np.isin(q[27:57, 25 + w:55], (0, 3)), 2, q[27:57, 25 + w:55]); p[4:4 + hangar.H] = q
                if k < 6: p[:] = np.roll(p, int(128 * (1 - k / 6) ** 2), 1); streaks(k, p, 9, 30, 'Y')
            else:                   # what they have to say
                j = k - 76; p[((xx + yy * 2 + k) % 34 < 10) & ((xx + yy) % 2 == 0)] = C['R' if hot != 'R' else 'G']; b = np.full((hangar.H, 128), 9, np.uint8); hangar.helmet(b, 27, 27 + (j // 3 % 2 if 8 < j < 40 else 0), i, 0); m = b < 9; p[4:4 + hangar.H][m] = b[m]
                put(p, art(name, 14, 66, face=(hot, hot, 'Y' if hot != 'Y' else 'G')), 58, 8); t = hangar.SAYS[i][0]
                p[29:47, 54:128] = C['Y']; p[35:41, 50:54] = C['Y']; p[37:39, 47:50] = C['Y']; c = max(0, (j - 4) * 1.1)
                for r, l in enumerate(t): l2 = l[:int(max(0, c - r * len(t[0])))]; hangar.small(p, 57, 32 + 7 * r, l2, 'B')
                flash(p, j, 2)
            f.add(p)
        f.cue(a, sfx.whoosh(.35), .9); f.cue(a + 76, sfx.thud(1.2)); f.say(a + 7, SPOKEN[i], rate=1); v, r, pt = CAST[i]
        f.say(a + 80, ' '.join(hangar.SAYS[i][0]).capitalize().replace(' i ', ' I ').replace('there. i', 'there. I'), v, r + 3, pt)
    a = f.n()
    for k in range(96):
        p = np.full((64, 128), C['B'], np.uint8); rays(k, p, 24); streaks(k, p)
        for i in range(6):                                                      # all six
            g = np.array([list(r) for r in GR[i]]); put(p, g, 4 + (i % 3) * 42 + (1 if i > 2 else 0) * -2, 24 + (i // 3) * 17 + 2 * math.sin(k * .2 + i) - 40 * max(0, 1 - k / 10) ** 2 * (1 if i % 2 else -1))
        slam(p, 'WHO ARE YOU?', k - 6, 86, 4, h=13); f.add(p)
    f.say(a + 20, 'Which one, are you?'); f.cue(a, sfx.crash(1.0), .6)
    o = [(b % 8, 'lbpad!' if b % 4 == 0 else 'lbpad') for b in range(21)]; o[0] = (0, 'bpad!'); return f.sound('win', o, .9).out()

SH = PG = GR = None
FILMS = dict(attract=attract, race=race, pilots=pilots)
def films(names=('attract', 'race', 'pilots')):
    global SH, PG, GR
    use = dict(attract=WANT[:23], race=WANT[23:], pilots=[]); SH = shots.get([w for n in names for w in use[n]])
    if 'pilots' in names: PG = [[hangar.pilot_page(p, k) for k in range(hangar.TURNS)] for p in range(6)]; GR = [craft.paint(craft.draw(craft.HULLS[craft.TEAM[p]], 38, 17, 13, cy=10), craft.colours(p)) for p in range(6)]
    return [FILMS[n]() for n in names]
if __name__ == '__main__':
    PAL = np.array([[(0x30, 0xD2, 0), (0xC1, 0xE5, 0), (0x4C, 0x3A, 0xB4), (0x9A, 0x32, 0x36)], [(0xBF, 0xC8, 0xAD), (0x41, 0xAF, 0x71), (0xC8, 0x4E, 0xF0), (0xD4, 0x7F, 0)]], np.uint8)
    for name, pics, sets, pcm in films(sys.argv[1:] or tuple(FILMS)):
        m = 10; q = range(0, len(pics), 12); im = Image.new('RGB', (m * 131, (len(q) + m - 1) // m * 99))
        for i, p in enumerate(q):
            b = np.frombuffer(pics[p], np.uint8).reshape(64, 32); a = np.stack([b >> 6, b >> 4 & 3, b >> 2 & 3, b & 3], 2).reshape(64, 128); im.paste(Image.fromarray(PAL[sets[p]][a]).resize((128, 96), 0), (i % m * 131, i // m * 99))
        im.save('build/%s.png' % name); w = wave.open('build/%s.wav' % name, 'wb'); w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes((pcm * 32000).astype(np.int16).tobytes()); w.close(); print(name, len(pics), 'pictures', '%.1f s' % (len(pics) * PIC))
