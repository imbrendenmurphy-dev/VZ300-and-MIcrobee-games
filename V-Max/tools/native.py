"""The films' sound, made for a speaker that can only play -1, 0 and +1 (the method of Fox Force Five and Superbikes).

Rounding a smooth mix to three levels leaves a constant shrill fizz, wherever it is pushed.  So nothing here is rounded: two
voices of +-1/2 add up to exactly what the speaker plays.  Loudness is a pulse's width; crashes are slow random steps; drums and
effects take a voice over for a moment.  Voice A has the tune, snare and crashes; voice B the bass, engines and what goes past.
Only the spoken lines go through the quantiser, alone: the band stops for them.

  a score: dict(pics, song, order, cues=[(picture, (effect, ...))], lines=[(first s, pcm)])
  render(score, t) -> levels at the times t      track(score, k, K, beam) -> levels at every latch write of a film"""
import os, subprocess, zlib
from concurrent.futures import ThreadPoolExecutor
import threading
import numpy as np
import music
CLK = 3546894.0; PIC = 141360 / CLK; FIELD = PIC / 2; SR = 62500; ONE = threading.Lock()
SHAPE = os.environ.get('SHAPE', 'p 5.5 .7 p 14 .38 p 14 .92 z 7 .7')      # where the hiss of speech may go: low to 13 kHz, lower still under 5
GAIN, WIDTH = [float(v) for v in os.environ.get('SPEECH', '2.2 .0003').split()]     # how hard a voice is driven; the bass that goes on under it, s a pulse
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def rnd(k): k = (k.astype(np.int64) * 2654435761 + 12345) & 0xFFFFFFFF; k ^= k >> 15; k = k * 2246822519 & 0xFFFFFFFF; return (k >> 13 & 1) - .5
class Mix:
    def __init__(s, t): s.t = t; s.a = np.zeros(len(t)); s.b = np.zeros(len(t))
    def cut(s, t0, d): i, j = np.searchsorted(s.t, (t0, t0 + d)); return slice(i, j), s.t[i:j] - t0
    def tone(s, v, t0, d, f, duty):
        """f, duty: numbers or functions of the time since the start"""
        c, q = s.cut(t0, d)
        if not len(q): return
        if callable(f): g = np.linspace(0, d, 600); ph = np.interp(q, g, np.concatenate([[0], np.cumsum((f(g)[1:] + f(g)[:-1]) / 2 * np.diff(g))]))
        else: ph = q * f
        v[c] = np.where(ph % 1 < (duty(q) if callable(duty) else duty), .5, -.5)
    def noise(s, v, t0, d, c0, c1, thin=0):
        """random steps, c0 a second going to c1"""
        c, q = s.cut(t0, d); r = np.log(c1 / c0) / d; k = c0 * (np.exp(r * q) - 1) / r; y = rnd(np.floor(k) + int(t0 * 1000) * 977)
        if thin: y = np.where((k % 1) < np.clip(1 - thin * q / d, .12, 1), y, -.5)
        v[c] = y
def pick(d, hi=.5, lo=.14, fall=.16): return lambda q: lo + (hi - lo) * np.exp(-q / fall)
# ---- effects: the names and lengths film.py uses
def hum(n, f0=70, f1=95, g=.35): return 'hum', n * PIC, f0, f1, g
def zoom(dur=.7, f0=900, f1=260, g=.8): return 'zoom', dur, f0, f1
def riser(n, g=.5): return 'riser', n * PIC
def crash(dur=1.2): return 'crash', dur
def whoosh(dur=.5): return 'whoosh', dur
def thud(g=1.0): return 'thud', g
def shimmer(dur=1.5, g=1.0, base=84): return 'shimmer', dur, base
def chime(notes, dur=1.2): return 'chime', tuple(notes)
def clank(g=1.0): return 'clank', g
def effect(m, t0, e, bassless):
    A, B, k = m.a, m.b, e[0]
    if k == 'hum':                                              # an engine, wherever the bass leaves room
        for a, b in bassless:
            a, b = max(a, t0), min(b, t0 + e[1])
            if b > a: m.tone(B, a, b - a, lambda q: e[2] + (e[3] - e[2]) * (q + a - t0) / e[1], lambda q: .10 + .30 * e[4] + .06 * np.sin(2 * np.pi * 5.5 * (q + a)))
    elif k == 'zoom': d = min(e[1], .55); m.tone(B, t0 + e[1] / 2 - d / 2, d, lambda q: e[3] + (e[2] - e[3]) / (1 + np.exp((q / d - .5) * 14)), lambda q: .05 + .43 * np.exp(-((q / d - .5) * 4) ** 2))
    elif k == 'riser': m.tone(A if e[1] < 2.2 else B, t0, e[1], lambda q: 90 * 11 ** (q / e[1]), lambda q: .07 + .4 * q / e[1])
    elif k == 'crash': d = .16 + .36 * e[1]; m.noise(A, t0, d, 5200, 260, .75); m.noise(B, t0 + .065, d * .5, 3000, 200)
    elif k == 'whoosh': d = min(.12 + .22 * e[1], .34); m.noise(B, t0 + .065, d, 1500, 6500, .85)
    elif k == 'thud':
        for v in (A, B): m.tone(v, t0, .09 + .04 * e[1], lambda q: 44 + 190 * np.exp(-q / .022), .5)
    elif k == 'clank': m.tone(B, t0 + .065, .10, 1180, lambda q: .4 * np.exp(-q / .04) + .03)
    else:
        notes = [e[2] + n for n in (0, 4, 7, 12, 16, 19, 24, 28)] if k == 'shimmer' else e[1]; notes = [n - 12 * (n > 96) for n in notes]; st = .055
        for i, n in enumerate(notes): m.tone(B, t0 + .065 + i * st, st if i < len(notes) - 1 else .22, hz(n), lambda q: .30 * np.exp(-q / .08) + .05)
def under(s, t):
    """the bass line as thin pulses, 0 or 1: what goes on under a voice.  It is exact, so it costs no hiss"""
    tempo, bass, bars = music.SONGS[s['song']]; st = tempo * FIELD; bp = bass.split(); y = np.zeros(len(t))
    if not WIDTH: return y
    for b, q in enumerate(s['order']):
        n, lay = q if isinstance(q, tuple) else (q, 'lbpad'); r = music.midi(bars[n % len(bars)][0]); i = 0
        while 'b' in lay and i < 16:
            k = 1
            while i + k < 16 and bp[i + k] == '.' and k < 3: k += 1
            if bp[i] != '.': f = hz(r + {'1': 0, '2': 12, '5': 7}[bp[i]]); a, c = np.searchsorted(t, ((b * 16 + i) * st, (b * 16 + i + k) * st - .01)); y[a:c] = ((t[a:c] - (b * 16 + i) * st) * f) % 1 < WIDTH * f
            i += k
    return y
def render(s, t):
    m = Mix(t); A, B = m.a, m.b; tempo, bass, bars = music.SONGS[s['song']]; st = tempo * FIELD; bp = bass.split(); drums = []; bassless = []
    for b, q in enumerate(s['order']):
        n, lay = q if isinstance(q, tuple) else (q, 'lbpad'); root, major, l, dr = bars[n % len(bars)]; r = music.midi(root); l = l.split(); dr = dr.split(); T0 = b * 16 * st; ch = [r + 24, r + 24 + (4 if major else 3), r + 31, r + 36]
        if 'b' not in lay:
            bassless.append((T0, T0 + 16 * st))
            if 'p' in lay: m.tone(B, T0, 16 * st, hz(r), lambda q: .10 + .14 * np.clip(q, 0, 1))
        free = [x == '-' or 'l' not in lay for x in l]
        for i in range(1, 16): free[i] |= l[i] == '.' and free[i - 1]
        for e in range(32):                                                     # the chord, wherever the tune rests
            if free[e // 2]: m.tone(A, T0 + e * st / 2, st / 2, hz(ch[(0, 1, 2, 3, 2, 1)[e % 6]]), lambda q: .20 - .13 * q / (st / 2))
        for i in range(16):
            if 'l' in lay and l[i] not in '.-':
                k = 1
                while i + k < 16 and l[i + k] == '.': k += 1
                d = k * st; f = hz(music.midi(l[i])); m.tone(A, T0 + i * st, d * .97, f, pick(d))
                if k >= 6:                                                      # long notes: the chord sparkles through their second half
                    for e in range(k, 2 * k): m.tone(A, T0 + i * st + e * st / 2, st / 2, hz(ch[e // 2 % 4] + 12) if e % 2 else f, .13)
            if 'b' in lay and bp[i] != '.':
                k = 1
                while i + k < 16 and bp[i + k] == '.' and k < 3: k += 1
                m.tone(B, T0 + i * st, k * st, hz(r + {'1': 0, '2': 12, '5': 7}[bp[i]]), lambda q: .10 + .34 * np.exp(-q / .11))
            if 'd' in lay and dr[i] != '.': drums.append((T0 + i * st, dr[i]))
        if '!' in lay: drums.append((T0, 'C'))
    for p, e in s['cues']:
        if e[0] == 'hum': effect(m, p * PIC, e, bassless)
    for t0, k in drums:
        if k == 'C': m.noise(A, t0 + .05, .30, 7000, 900, .8)
        elif k == 'S': m.noise(A, t0, .085, 7600, 2600, .5)
        elif k == 'H': m.noise(A, t0, .010, 9000, 8000)
        else:
            for v in (A, B): m.tone(v, t0, .065, lambda q: 46 + 170 * np.exp(-q / .018), .5)
    for p, e in s['cues']:
        if e[0] != 'hum': effect(m, p * PIC, e, bassless)
    # a voice alone would be +-1/2: the silent one is held at +1/2, a steady offset nobody hears
    y = np.where((A == 0) & (B != 0), .5, A) + np.where((B == 0) & (A != 0), .5, B); y[(t < .04) | (t > s['pics'] * PIC - .06)] = 0
    for t0, v in s['lines']: m = (t >= t0 - .03) & (t < t0 + len(v) / SR + .03); y[m] = under(s, t[m])
    return y.astype(np.int8)
def track(s, k, K, beam='64'):
    exe = os.path.abspath('build/quant_%08x.exe' % zlib.crc32(open('tools/Quant.cs', 'rb').read())); n = s['pics']
    with ONE:           # several films ask at once; one compiles
        if not os.path.exists(exe): subprocess.check_call([os.environ['WINDIR'] + r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe', '-nologo', '-optimize+', '-platform:x64', '-out:' + exe, '-r:System.Numerics.dll', r'tools\Quant.cs'])
    T = (np.array(k.lat, np.int64)[None] + np.arange(n)[:, None] * K.PACKET).ravel(); end = n * K.PACKET; t = T / CLK; gap = np.diff(np.append(T, end)) / CLK; q = render(s, t + gap / 2)
    def one(line):
        t0, y = line; i, j = np.searchsorted(t, (t0, t0 + len(y) / SR)); tt = (T[i:j + 1] - T[i]).astype(np.int32); g = (T[i:j] + 0.) / CLK + gap[i:j] / 2; bs = under(s, g); v = y * GAIN; v = np.where(abs(v) > .6, np.sign(v) * (.6 + .4 * np.tanh((abs(v) - .6) / .4)), v); x = np.append(np.clip(v + under(s, t[i] + np.arange(len(y)) / SR), -1, 1), np.zeros(400)).astype(np.float32); fn = 'build/s%08x' % zlib.crc32(tt.tobytes() + x.tobytes() + (beam + SHAPE).encode())
        if not os.path.exists(fn): tt.tofile(fn + '_t'); x.tofile(fn + '_i'); subprocess.check_call([exe, fn + '_i', fn + '_t', fn + '_o', beam, '2500', '1', '4.5', '2', SHAPE], stdout=subprocess.DEVNULL); os.remove(fn + '_t'); os.remove(fn + '_i'); os.replace(fn + '_o', fn)
        r = np.fromfile(fn, np.int8); c = np.maximum.reduceat(np.append(abs(y), np.zeros(-len(y) % 125)), np.arange(0, len(y), 125)); c = np.max([np.roll(c, d) for d in range(-6, 7)], 0); u = np.minimum(((t[i:j] - t[i]) * SR / 125).astype(int), len(c) - 1); return i, j, np.where(c[u] < .05, bs, r)     # true silence between words
    with ThreadPoolExecutor(3) as ex:
        for i, j, r in ex.map(one, s['lines']): q[i:j] = r
    import fizz
    e = end / CLK; g = (np.arange(int(e * fizz.R)) + .5) / fizz.R; z = fizz.seconds(fizz.played(q, t, e), render(s, g)); d = z[:, 0] - z[:, 1]; sp = [(a, a + len(y) / SR) for a, y in s['lines']]
    m = np.array([not any(a < i + 1 and b > i for a, b in sp) for i in range(len(d))]); print('  sound over fizz: %.0f dB, worst second %.0f (outside the %d spoken lines, %.0f of %.0f s)' % (np.median(d[m]), d[m].min(), len(sp), sum(b - a for a, b in sp), e))
    assert np.median(d[m]) > 12 and d[m].min() > 8, 'the film would sound shrill: see tools/native.py'
    return q.reshape(n, len(k.lat))
