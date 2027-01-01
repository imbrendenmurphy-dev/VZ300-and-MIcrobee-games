"""Is what the speaker plays during the films what was written?  Compares tests/films.py's recordings with the score, second by second.   py tests/filmsound.py [tape]: the cassette output"""
import sys, wave, pickle, numpy as np; sys.path[:0] = ['tools']; import cine, reel, score; TAPE = 'tape' in sys.argv
k = pickle.load(open('build/kernel.pkl', 'rb'))[1]
for i, (n, c) in enumerate(cine.clips()[:cine.MAIN]):
    w = wave.open('build/t/f/%s%s.wav' % (n, '_tape' if TAPE else '')); r = w.getframerate(); d = np.frombuffer(w.readframes(-1), '<i2').reshape(-1, w.getnchannels())[:, 0].astype(float); t, q, end = cine.sound(k, i); g = np.arange(int(end * r)) / r; y = (score.cassette if TAPE else score.speaker)(q)[np.clip(np.searchsorted(t, g, 'right') - 1, 0, len(q) - 1)].astype(float)
    def fr(x): N = 2048; f = np.abs(np.fft.rfft(x[:len(x) // N * N].reshape(-1, N) * np.hanning(N), axis=1))[:, 3:400]; return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-3 * np.linalg.norm(f, axis=1).max() + 1e-9)
    if TAPE: F = np.fft.rfftfreq(len(y), 1 / r); y = np.fft.irfft(np.fft.rfft(y) * score.socket(F) * np.exp(-1j * np.arctan(F / 2950.)), len(y))        # (as a VZ300's socket gives it)
    best = max(range(0, 9000, 220), key=lambda o: (fr(d[o:o + r * 6])[:100] * fr(y[:r * 6])[:100]).sum()); a, b = fr(d[best:]), fr(y); m = min(len(a), len(b)); s = (a[:m] * b[:m]).sum(1); lv = np.linalg.norm(b[:m], axis=1) > .5
    print('%-9s %.1f s recorded, offset %3d ms: spectra agree %.2f (1 = the same), worst second %.2f' % (n, len(d) / r, best * 1000 / r, s[lv].mean(), min(s[j:j + 21][lv[j:j + 21]].mean() for j in range(0, m - 21, 21) if lv[j:j + 21].any())))
