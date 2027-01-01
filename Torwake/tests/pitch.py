"""Is the tune in tune?  py tests/pitch.py x.wav [lowest highest]: the pitches it holds longest"""
import sys, wave, numpy as np; w = wave.open(sys.argv[1]); r = w.getframerate(); d = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())[:, 0].astype(float); n = int(r * .0797); out = {}
N = 'A A# B C C# D D# E F F# G G#'.split()
for i in range(0, len(d) - n * 2, n):
    s = d[i:i + n]; s = s - s.mean()
    if s.std() < 50: continue
    f = np.abs(np.fft.rfft(s * np.hanning(n), 1 << 17)); hz = np.fft.rfftfreq(1 << 17, 1 / r); m = (hz > 85) & (hz < 580); p = hz[m][f[m].argmax()]; k = 12 * np.log2(p / 440); out.setdefault(round(k), []).append(100 * (k - round(k)))
for k, v in sorted(out.items()): print('%-3s%d  %3d times  %+4.0f cents (spread %.0f)' % (N[k % 12], 4 + (k + 9) // 12, len(v), np.median(v), np.std(v)))
