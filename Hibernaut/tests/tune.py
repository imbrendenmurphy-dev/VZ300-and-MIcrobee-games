"""py tests/tune.py [film ...]    does every note of the films' tune come through, at the speaker and at the cassette socket (a VZ300's: one bit, and a 2.95 kHz filter)?
For each note of the tune: how strong its own pitch (and the two partials above) is in what is really played, from its start to its end, against all that sounds with it.
A dip: how much weaker a note's weakest 60 ms are at the socket than at the speaker, each against its own middle.  In 1.8 notes fell 30 dB and were gone; more than 8 is WRONG."""
import os, sys, pickle
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['tools']
import filmscore as F, fizz
def notes(f):
    """-> start, length, pitch in Hz as it is played"""
    o = []
    for v, t0, d, hz in F.played_notes(f): o.append((t0, d, hz)) if v == 'l' else None
    return o
def check(f, lat, snd):
    T = (np.array(lat)[None] + np.arange(F.LEN[f])[:, None] * 141360).ravel() / F.CLK; end = F.LEN[f] * F.PIC; R = fizz.R; res = {}; N = notes(f)
    for out in (0, 1):
        y = fizz.played(snd[out].ravel(), T, end); Y = np.fft.rfft(y); q = np.fft.rfftfreq(len(y), 1 / R); Y *= (q > 60)
        if out: Y /= np.sqrt(1 + (q / 2950) ** 2)
        y = np.fft.irfft(Y, len(y)); o = []
        for t0, d, hz in N:
            i, n = int((t0 + .01) * R), int((d * .96 - .02) * R); x = y[i:i + n]; t = np.arange(len(x)) / R; w = max(2, round(n / R / .06)); a = []
            for p in np.array_split(np.arange(len(x)), w):                                # every 60 ms of it
                if len(p) < R / hz: continue
                h = np.hanning(len(p)); amp = [2 * abs((x[p] * h * np.exp(-2j * np.pi * hz * k * t[p])).sum()) / h.sum() for k in (1, 2, 3)]; a.append(np.sqrt(np.sum(np.square(amp)) / 2))
            a = np.array(a); o.append((t0, d, hz, 20 * np.log10(a.max() + 1e-6), 20 * np.log10(a.min() + 1e-6), 20 * np.log10(np.sqrt((a ** 2).mean()) / (np.sqrt((x ** 2).mean()) + 1e-9) + 1e-6)))
        res[out] = np.array(o)
    return res
if __name__ == '__main__':
    lat = pickle.load(open('build/lat.pkl', 'rb'))
    for f in sys.argv[1:] or ('intro', 'title', 'story', 'how', 'wake'):
        r = check(f, lat, np.load('build/snd_%s.npy' % f)); a, b = r[0], r[1]; dip = (a[:, 4] - np.median(a[:, 3])) - (b[:, 4] - np.median(b[:, 3])); o = np.argsort(-dip)[:3]; c = {}
        for v, *_ in F.played_notes(f): c[v] = c.get(v, 0) + 1
        print('%-6s %2d notes of the tune, %3.0f to %3.0f Hz; its share of the sound %.1f dB at the speaker, %.1f at the socket; dips at the socket: middle %.1f dB, worst %s  %s   (a second: %s)' % (f, len(a), a[:, 2].min(), a[:, 2].max(), np.median(a[:, 5]), np.median(b[:, 5]), np.median(dip), ' '.join('%.1f at %.1f s' % (dip[i], a[i, 0]) for i in o), 'WRONG' if dip.max() > 8 else 'ok', ' '.join('%s %.1f' % (v, n / (F.LEN[f] * F.PIC)) for v, n in c.items())), flush=True)
