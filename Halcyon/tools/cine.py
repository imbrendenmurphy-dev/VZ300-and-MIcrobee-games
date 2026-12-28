"""The films: pictures (scenes.py) and sound (score.py), kept in build/cine.npz until they change.   py tools/cine.py: how clean the sound is, and build/t/film_NAME.wav"""
import numpy as np, os, sys, hashlib
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel, score, score2, scenes, scenes2, arrive, lamp
FILMS = scenes2.ATTRACT + scenes.FILMS + scenes2.FILMS + lamp.FILMS + arrive.FILMS       # first those the title shows, and the start
R = 124800
def clips(): return [(n, c) for n, _, c in FILMS]
def _one(k): i, f = k; _, fn, n = FILMS[i]; I, c = fn(f, n); I = I.astype(np.uint8); return (I[:, 0::4] << 6 | I[:, 1::4] << 4 | I[:, 2::4] << 2 | I[:, 3::4]).tobytes(), (np.ones(64, np.uint8) * np.asarray(c, np.uint8)).astype(np.uint8).tobytes()
def pictures():
    key = hashlib.md5(b''.join(open('tools/%s.py' % n, 'rb').read() for n in ('scenes', 'scenes2', 'lamp', 'art', 'arrive', 'isles', 'isles_a', 'isles_b', 'world')) + open('concept/mocks.py', 'rb').read()).hexdigest(); fn = 'build/cine.npz'
    if os.path.exists(fn):
        z = np.load(fn)
        if str(z['key']) == key: return z['p'], z['c']
    with Pool(6) as p: o = p.map(_one, [(i, f) for i, (_, _, n) in enumerate(FILMS) for f in range(n)], 12)
    P = np.frombuffer(b''.join(a for a, _ in o), np.uint8).reshape(-1, 2048); C = np.frombuffer(b''.join(b for _, b in o), np.uint8).reshape(-1, 64); np.savez_compressed(fn, p=P, c=C, key=key); return P, C
def sound(k, i):
    n = FILMS[i][2]; t, end = reel.times(k, n); f = t.ravel(); g = np.diff(np.append(f, end)); q = np.round(score.render(FILMS[i][0], f + g / 2)).astype(int); return f, q, end
def edge(q, t, end):
    """how far what lies over 4 kHz (to 16) is under the rest, as the ear weighs it, dB; and the wave as the speaker makes it"""
    e = np.append(t, end); c = np.concatenate([[0], np.cumsum(q * np.diff(e))]); g = np.arange(int(end * R) + 1) / R; k = np.clip(np.searchsorted(e, g, 'right') - 1, 0, len(q) - 1); w = np.diff(c[k] + (g - e[k]) * q[k]) * R
    S = np.abs(np.fft.rfft(w - w.mean())) ** 2; f = np.fft.rfftfreq(len(w), 1 / R); s = f * f; S *= (12194 ** 2 * s * s / ((s + 20.6 ** 2) * np.sqrt((s + 107.7 ** 2) * (s + 737.9 ** 2)) * (s + 12194 ** 2))) ** 2; return 10 * np.log10(S[f <= 4000].sum() / S[(f > 4000) & (f < 16000)].sum()), w
def _snd(a): k, i = a; t, q, end = sound(k, i); return q, end, edge(q, t, end)[0], score.render.left
def body(k):
    P, C = pictures(); o = [[], [], []]; a = 0; bad = []
    with Pool(6) as p: S = p.map(_snd, [(k, i) for i in range(len(FILMS))], 1)
    for (n, _, c), (q, end, d, h) in zip(FILMS, S):
        print('film %-9s %4.1f s, over 4 kHz %.1f dB under the rest%s' % (n, end, d, '; what the harmony leaves out %.0f dB under' % h if n in score2.HARMONY else '')); (d < 10 or n in score2.HARMONY and h < 12) and bad.append(n)
        for w, b in enumerate(reel.ways(q)): o[w].append(reel.stream(k, P[a:a + c], C[a:a + c], b.reshape(c, -1)))
        a += c
    assert not bad, 'too shrill, or the harmony does not fit: %s' % bad; return b''.join(sum(o, []))
if __name__ == '__main__':
    import pickle, wave; k = pickle.load(open('build/kernel.pkl', 'rb'))[1]
    for i, (n, _, _) in enumerate(FILMS):
        t, q, end = sound(k, i); d, w = edge(q, t, end); w = w[:len(w) // 3 * 3].reshape(-1, 3).mean(1); f = wave.open('build/t/film_%s.wav' % n, 'wb'); f.setparams((1, 2, R // 3, 0, 'NONE', '')); f.writeframes((w * 12000).astype('<i2').tobytes()); f.close(); print('%-9s %.1f dB   silent %.0f%%' % (n, d, 100 * (q == 0).mean()))
