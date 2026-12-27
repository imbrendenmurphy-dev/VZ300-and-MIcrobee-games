"""Six voices on a speaker with three places: how clear are they?  What the player gives, against the exact sum of the six, A-weighted, 90 Hz to 9 kHz; the drums, which have the speaker to
themselves, left out.  The same for the tape socket (two places).  And how many voices sound, how loud.   py tests/weigh.py
(The orchestra of 1.2 and 1.3 was -13 dB out of the speaker, -5 to -8 out of the socket: a hiss, where this is a slight roughness of a few notes)"""
import numpy as np, sys, os; from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import speaker as S, score as M, voices as V
def off(a, y):
    f = np.fft.rfftfreq(len(a), 1 / S.FS); w = np.where((f > 90) & (f < 9000), S.aw(f), 0); A, B = (np.fft.rfft(v - v.mean()) * w for v in (a, y)); g = (A.conj() @ B).real / (abs(A) ** 2).sum(); return 10 * np.log10((abs(B - g * A) ** 2).sum() / (abs(g * A) ** 2).sum())
def one(part):
    n = dict(M.LENGTHS, test=V.LONG)[part]; s = M.play([(part, n)], []); y = s.finish(); r = off(s.sum, np.clip(s.sum, -1, 1)); v = s.used[:, :s.n].sum(0).mean(); lost = len(s.lost); s.finish(True); t = off(s.sum, np.clip(s.sum, 0, 1))
    bad = r > -14 or t > -9 or lost > .05 * len(s.ev); return bad, '%s %-9s speaker %.1f dB, socket %.1f dB; voices sounding %.1f, loudness %.2f, notes without a voice %d of %d' % ('WRONG' if bad else 'ok   ', part, r, t, v, y.std(), lost, len(s.ev))
if __name__ == '__main__':
    with Pool(4) as p:
        for b, r in p.imap(one, ['test'] + list(M.LENGTHS)): print(r, flush=True)
