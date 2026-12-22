"""checkvoice.py game.wav [CLIP...]: is each announcer clip in a recording made by VZonPC?  (match 0-1, and when)"""
import sys, wave, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice import OUT, FS, OVER, filt
from speaker import play27
def rd(fn):
    w = wave.open(fn); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
    if w.getnchannels() == 2: x = x[::2]
    return x, w.getframerate()
g, r = rd(sys.argv[1]); g = filt(g, r, 200, 3500)
for n in sys.argv[2:] or open(os.path.join(OUT, 'voices.txt')).read().split():
    b = np.frombuffer(open(os.path.join(OUT, n + '.vox'), 'rb').read(), np.uint8); v = play27(b[:-512].astype(int), OVER)
    v = np.interp(np.arange(0, len(v), FS / r), np.arange(len(v)), v); v = filt(v, r, 200, 3500)
    m = 1 << int(np.ceil(np.log2(len(g) + len(v)))); c = np.fft.irfft(np.fft.rfft(g, m) * np.conj(np.fft.rfft(v, m)), m)[:len(g)]
    e = np.concatenate([[0], np.cumsum(g * g)]); q = np.minimum(np.arange(len(g)) + len(v), len(g))
    c = np.abs(c) / np.sqrt((e[q] - e[:len(g)] + 1e-3 * e[-1]) * (v * v).sum()); i = c.argmax()
    print('%-8s %.2f at %.2f s' % (n, c[i], i / r))
