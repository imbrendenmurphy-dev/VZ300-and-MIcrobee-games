"""Sound for the clips, made from nothing (62.5 kHz mono floats).  Instruments after VZANITY's tools/audio.py."""
import os, subprocess, wave
import numpy as np

SR = 62500
rng = np.random.default_rng(11)


def T(sec):
    return np.arange(int(sec * SR)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = np.ones(len(f))
    if lo: g *= 1 / (1 + (lo / f) ** 4) ** .5
    if hi: g *= 1 / (1 + (f / hi) ** 8) ** .5
    return np.fft.irfft(X * g, len(x))


def box(x, n):
    c = np.cumsum(np.concatenate((np.zeros(n // 2 + 1), x, np.zeros(n - n // 2)))); return (c[n:n + len(x)] - c[:len(x)]) / n


def fade(x, a=.005, r=.02):
    n = len(x); e = np.ones(n); ia = max(1, int(a * SR)); ir = max(1, int(r * SR))
    e[:ia] = np.linspace(0, 1, ia)[:n]; e[-ir:] *= np.linspace(1, 0, min(ir, n)); return x * e


class Track:
    def __init__(self, sec):
        self.x = np.zeros(int(sec * SR) + SR)

    def put(self, t, y, g=1.0):
        i = int(t * SR)
        if i >= len(self.x): return
        y = y[:len(self.x) - i]; self.x[i:i + len(y)] += y * g

    def done(self, sec, level=.10):
        x = self.x[:int(sec * SR)]
        x = filt(x, 110, 6500)
        lv = np.sqrt(box(x ** 2, 6000)); x = x / (lv + level) ** .45
        return np.clip(filt(np.tanh(x * 2.4) * .97, None, 7500), -1, 1)


# ---------------------------------------------------------------- instruments
def saw(n, dur, cut0=3000, cut1=900, det=.004, att=.02):
    t = T(dur); f = hz(n); x = np.zeros(len(t)); cut = cut1 + (cut0 - cut1) * np.exp(-t * 6)
    for d in (1 - det, 1 + det):
        for k in range(1, int(min(30, 6500 / f)) + 1):
            r = k * f / cut; x += np.sin(2 * np.pi * k * f * d * t + k * .7) / k / (1 + r ** 4)
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) * 30); return x * e * .5


def brass(notes, dur, g=1.0):
    """a chord of swelling saws: the fanfare"""
    t = T(dur); x = sum(saw(n, dur, 2600, 700, .006, .05) for n in notes) / len(notes) ** .6
    return x * (0.6 + 0.4 * np.minimum(1, t / .15)) * g


def tremolo(notes, dur, rate=13.0, g=.8):
    """strings sawing away: tension"""
    t = T(dur); x = sum(saw(n, dur, 1800, 1200, .01, .2) for n in notes) / len(notes) ** .6
    return x * (0.55 + 0.45 * np.abs(np.sin(np.pi * rate * t))) * g


def timp(n=40, dur=.7):
    t = T(dur); f = hz(n) * (1 + .3 * np.exp(-t * 40)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    x[:300] += rng.uniform(-.4, .4, 300) * np.linspace(1, 0, 300); return np.tanh(x * 1.8)


def roll(dur, n=40):
    t = T(dur); f = hz(n); x = np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.abs(np.sin(np.pi * 14 * t)))
    return x * np.minimum(1, t * 3) * .7


def thud(g=1.0):
    t = T(.12); f = 70 + 120 * np.exp(-t * 60); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    x[:200] += filt(rng.normal(0, 1, 200), 400, 3000) * .5; return x * g


def noise(dur, lo, hi):
    return filt(rng.normal(0, 1, int(dur * SR)), lo, hi)


def rumble(dur, g=1.0):
    t = T(dur); x = noise(dur, 30, 220) * 2.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 1.3 * t))
    return fade(x, .2, .4) * g


def wind(dur, g=1.0):
    t = T(dur); x = noise(dur, 250, 1100) * (0.5 + 0.5 * np.sin(2 * np.pi * .35 * t + 1) ** 2)
    return fade(x, .5, .5) * g


def crack(g=1.0):
    t = T(.18); x = noise(.18, 800, 6000) * np.exp(-t * 30); x += noise(.18, 60, 400) * np.exp(-t * 12) * 2; return x * g


def crash(dur=1.2, g=1.0):
    t = T(dur); x = noise(dur, 80, 3000) * np.exp(-t * 3) * 1.3
    for i in range(6):
        y = crack(.7); o = int(rng.uniform(0, dur * .7) * SR); x[o:o + len(y)] += y[:len(x) - o]
    return x * g


def whoosh(dur=.5, up=True, g=1.0):
    t = T(dur); n = rng.normal(0, 1, len(t)); out = np.zeros(len(t)); m = 7
    for i in range(m):
        b = filt(n, 250 * 1.45 ** i, 380 * 1.45 ** i); p = (i + .5) / m; q = t / dur if up else 1 - t / dur
        out += b * np.exp(-((q - p) * 4) ** 2)
    return fade(out * 1.5, .02, .1) * g


VOW = {'a': ((800, 1), (1200, .8), (2600, .45)), 'o': ((450, 1), (850, .6), (2500, .2)), 'e': ((500, 1), (1800, .6), (2600, .45)),
       'i': ((300, 1), (2300, .6), (3000, .4)), 'u': ((330, 1), (700, .5), (2400, .15)), 'h': ((600, .2), (1400, .2), (2600, .2))}


def voice(f0, f1, dur, v0='a', v1='a', rough=0.0, g=1.0):
    """a voice gliding from f0 to f1 Hz through formants: yells and screams"""
    t = T(dur); f = f0 * (f1 / f0) ** (t / dur) * (1 + .02 * np.sin(2 * np.pi * 6 * t))
    if rough: f = f * (1 + rough * filt(rng.normal(0, 1, len(t)), 20, 90) * 3)
    ph = np.cumsum(f) / SR; x = np.zeros(len(t)); m = np.minimum(1, t / dur * 1.5)
    for k in range(1, 40):
        fk = k * f
        gk = 0
        for (a, p), (b, q) in zip(VOW[v0], VOW[v1]):
            c = a + (b - a) * m; gk = gk + (p + (q - p) * m) * np.exp(-((fk - c) / (120 + c * .08)) ** 2)
        x += np.sin(2 * np.pi * k * ph) * (gk + .02) * (fk < 6000)
    x += noise(dur, 1500, 5000) * .15
    return fade(x, .02, .08) * g


def roar(dur=1.6, g=1.0):
    """the wyrm: a growl that opens into a roar"""
    t = T(dur); f = 55 * (1 + .5 * np.sin(np.pi * t / dur)) * (1 + .15 * filt(rng.normal(0, 1, len(t)), 10, 60) * 4)
    ph = np.cumsum(f) / SR; x = np.zeros(len(t))
    for k in range(1, 60):
        fk = k * f; c = 400 + 700 * np.sin(np.pi * t / dur)
        x += np.sin(2 * np.pi * k * ph + k) * (np.exp(-((fk - c) / 300) ** 2) + .08) / k ** .3 * (fk < 5000)
    x += noise(dur, 200, 2500) * 1.2 * np.sin(np.pi * t / dur)
    return fade(np.tanh(x * 1.2), .15, .3) * g


def breath(dur=1.5, g=1.0):
    t = T(dur); return noise(dur, 100, 900) * np.sin(np.pi * t / dur) ** 2 * g


def fire(dur=1.5, g=1.0):
    t = T(dur); x = noise(dur, 60, 3000) * 1.6 * (0.7 + 0.3 * filt(rng.normal(0, 1, len(t)), 2, 30) * 8)
    x += noise(dur, 2000, 6000) * .3 * (rng.random(len(t)) < .01)
    return fade(x, .08, .4) * g


def chime(notes, dur=1.2, g=1.0):
    t = T(dur); x = 0
    for i, n in enumerate(notes):
        tt = np.maximum(0, t - i * .08); x = x + np.sin(2 * np.pi * hz(n) * tt) * np.exp(-tt * 3) * (tt > 0)
        x = x + .3 * np.sin(2 * np.pi * hz(n) * 2 * tt) * np.exp(-tt * 5) * (tt > 0)
    return x * g


# ---------------------------------------------------------------- speech (Windows' own voices), cached in build/say
def say(text, voice='David', rate=-2, pitch=1.0):
    import re
    text = re.sub(r'(?i)wyrm', lambda m: 'Werm' if m.group()[0] == 'W' else 'werm', text)   # the voices spell 'wyrm' out
    d = os.path.abspath('build/say'); os.makedirs(d, exist_ok=True)
    key = '%s %d %s' % (voice, rate, text); fn = os.path.join(d, '%08x.wav' % (hash(key) & 0xFFFFFFFF))
    stable = os.path.join(d, ''.join(c for c in key if c.isalnum())[:60] + '.wav')
    if not os.path.exists(stable):
        ps = ('Add-Type -AssemblyName System.Speech\n$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo 22050, Sixteen, Mono\n'
              '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n'
              'try { $s.SelectVoice("Microsoft %s Desktop") } catch {}\n$s.Rate = %d; $s.SetOutputToWaveFile("%s", $f); $s.Speak("%s"); $s.Dispose()\n'
              % (voice, rate, stable, text))
        open(os.path.join(d, 'say.ps1'), 'w').write(ps)
        try:
            subprocess.check_call(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(d, 'say.ps1')])
        except Exception:
            return np.zeros(10)
    w = wave.open(stable); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    k = np.nonzero(np.abs(x) > .01)[0]
    if not len(k): return np.zeros(10)
    x = x[max(0, k[0] - 200):k[-1] + 1500]
    x = np.interp(np.arange(0, len(x), 22050 * pitch / SR), np.arange(len(x)), x)
    x = filt(x, 150, 5500); x = x + 1.0 * filt(x, 1300, 5000)
    e = box(np.abs(x), 1200); x = x / (e + .12 * e.max()) ** .6
    return np.tanh(x / np.abs(x).max() * 2.0)


# ---------------------------------------------------------------- the new cast's voices, the rooms' sounds
def howl(dur=1.6, g=1.0):
    t = T(dur); f = 330 + 260 * np.sin(np.pi * np.minimum(1, t / dur * 1.3)) ** 1.5
    ph = np.cumsum(f * (1 + .01 * np.sin(2 * np.pi * 5 * t))) / SR; x = np.zeros(len(t))
    for k in range(1, 12):
        x += np.sin(2 * np.pi * k * ph) * np.exp(-((k * f - 700) / 500) ** 2) / k ** .5
    return fade(x, .15, .5) * g


def growl(dur=0.8, g=1.0):
    t = T(dur); f = 95 * (1 + .25 * filt(rng.normal(0, 1, len(t)), 8, 40) * 4)
    ph = np.cumsum(f) / SR; x = np.zeros(len(t))
    for k in range(1, 40):
        x += np.sin(2 * np.pi * k * ph + k) * (np.exp(-((k * f - 600) / 300) ** 2) + .05) / k ** .2 * (k * f < 5000)
    x *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * t))
    return fade(np.tanh(x + noise(dur, 300, 2000) * .5), .03, .15) * g


def clank(g=1.0, pitch=1.0):
    t = T(.6); x = sum(np.sin(2 * np.pi * f * pitch * t) * np.exp(-t * d) for f, d in ((1180, 9), (1870, 11), (2650, 14), (3420, 18), (523, 7)))
    x[:400] += noise(.0064, 1000, 6000) * 2; return x * .5 * g


def rattle(dur=0.6, g=1.0):
    x = np.zeros(int(dur * SR))
    for i in range(int(dur * 40)):
        o = int(rng.uniform(0, dur - .03) * SR); y = noise(.025, 1200, 5000) * np.exp(-T(.025) * 200)
        x[o:o + len(y)] += y[:len(x) - o] * rng.uniform(.4, 1)
    return x * g


def cackle(g=1.0):
    out = []
    for i in range(6):
        out.append(voice(900 - i * 40, 700 - i * 40, .09, 'e', 'a', .1)); out.append(np.zeros(int(.035 * SR)))
    return np.concatenate(out) * g


def chomp(g=1.0):
    n = int(.2 * SR); x = np.zeros(n)
    for y in (crack(1.0), thud(1.4)):
        x[:min(n, len(y))] += y[:n]
    return x * g


def moan(dur=2.0, g=1.0):
    t = T(dur); return (voice(190, 140, dur, 'o', 'u', 0) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * t)) + wind(dur) * .4) * g


def drip(g=1.0):
    t = T(.15); f = 1900 * np.exp(-t * 9); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * g


def water(dur=2.0, g=1.0):
    t = T(dur); return fade(noise(dur, 900, 5000) * (0.6 + 0.4 * filt(rng.normal(0, 1, len(t)), 3, 25) * 6), .3, .3) * .5 * g


def shimmer(dur=1.5, g=1.0, base=84):
    x = np.zeros(int(dur * SR))
    for i, n in enumerate([0, 4, 7, 12, 16, 19, 24, 28]):
        y = chime([base + n], dur - i * .1) if dur - i * .1 > .1 else np.zeros(1)
        o = int(i * .1 * SR); x[o:o + len(y)] += y[:len(x) - o] * .5
    t = T(dur); x += noise(dur, 4000, 7500) * .15 * np.sin(np.pi * t / dur)
    return x * g


def choir(notes, dur=2.5, vowel='a', g=1.0):
    t = T(dur); x = sum(voice(hz(n), hz(n), dur, vowel, vowel, 0) for n in notes) / len(notes) ** .5
    return fade(x * np.minimum(1, t / .5), .3, .6) * g


def heart(g=1.0):
    a = thud(1.0); y = np.zeros(int(.5 * SR)); y[:len(a)] += a; y[int(.18 * SR):int(.18 * SR) + len(a)] += a * .7; return filt(y, None, 500) * 2 * g


def harp(notes, step=.09, dur=1.6, g=1.0):
    x = np.zeros(int((dur + step * len(notes)) * SR))
    for i, n in enumerate(notes):
        t = T(dur); f = hz(n); y = sum(np.sin(2 * np.pi * k * f * t) * np.exp(-t * (2.5 + k * 1.5)) / k for k in (1, 2, 3, 4))
        o = int(i * step * SR); x[o:o + len(y)] += y
    return x * .6 * g


def melody(tune, beat=.32, instr='brass', g=1.0):
    """tune: [(note or chord, beats)], played on brass with a timpani on each strong note"""
    out = []
    for n, b in tune:
        d = b * beat
        if n is None:
            out.append(np.zeros(int(d * SR))); continue
        notes = n if isinstance(n, (list, tuple)) else [n]
        y = brass(notes, d * 1.05) if instr == 'brass' else harp(notes, .0, d * 1.3)[:int(d * 1.05 * SR)]
        out.append(fade(y, .01, .04)[:int(d * SR)])
    return np.concatenate(out) * g


# the hero's theme (original): a rising call and an answer
THEME = [(50, 1), (57, 1), (62, 2), (60, .5), (62, .5), (64, 1), (65, 2), (64, 1), (62, 1), ([57, 62, 66], 3)]
THEME_SHORT = [(50, .5), (57, .5), ([62, 66], 1.5)]
LAMENT = [(62, 1.5), (60, .5), (58, 1), (57, 3)]
