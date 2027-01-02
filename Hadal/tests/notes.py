"""Is every note of the films' music heard, on the speaker and out of the cassette socket?  Follows each written note: how strong its pitch is in what the output gives, against
that note played alone on the speaker (0 dB: nothing lost).  Also which notes a drum or an effect covers, and what of the loudness is lost to the socket's filter.
py tests/notes.py [FILM ...]"""
import os, sys, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import song as M, sound as S, cine
FS = M.FS; at = lambda t: int(round(t * M.P * FS)); db = lambda v: 20 * np.log10(max(v, 1e-9))
def heard(x, f, a, b):
    """how strong pitch f is in x (nine values a look) between looks a and b"""
    k = np.arange(a * 9, b * 9); w = np.hanning(len(k)); return abs((x[k] * w * np.exp(-2j * np.pi * f * k / (FS * 9))).sum()) / w.sum() * 2
L = dict(cine.CLIPS); L['name'] = 400; L['test'] = 552; keep = []; r0 = M.Song.render
def render(s, N=None): keep.append(s); return r0(s, N)
M.Song.render = render; tot = [0, 0, 0, 0]; worst = []; lost = {1: [], 0: []}
for c in sys.argv[1:] or M.PLAY:
    n = L[c]; N = at(n); y = M.piece(c, n, 0, S.cues(c, n), N); s = keep[-1]; out = (S.played(y), S.taped(S.played(y, S.SOCKET * 2. - 1), FS * 9)); own = np.zeros((3, N + 1), bool)
    for t, d, w, _ in s.hit: own[1 if w in ('k', 's', 'b', 'w', 'u', 'z') or w[0] == 't' else 2][at(t):at(t + d)] = True
    cnt = cov = weak0 = weak1 = 0
    for v, ch in enumerate((sorted(s.ch[0]), s.line(1), s.line(2))):
        lead = v == 0
        for i, q in enumerate(ch):
            a = at(q[0]); b = min(at(q[0] + q[1]), at(ch[i + 1][0]) - 60 if i + 1 < len(ch) else N, N)
            if b - a < 200: print('  %s: note %s at %.0f only %d looks long' % (c, q[2], q[0], b - a)); cov += 1; cnt += 1; continue
            cnt += 1
            if not lead and own[v][a:b].mean() > .5: cov += 1; continue                       # a drum is in its place, on purpose
            u, w = M.whole(FS / M.hz(q[2] - M.DOWN)); f = FS * w / u; one = M.Song(n); one.ch[v] = [q]; z = S.played(r0(one, N)[a:b]); al = heard(z, f, 0, b - a); e = [db(heard(o, f, a, b) / al) for o in out]
            lim = -9 if lead else -6; weak0 += e[0] < lim; weak1 += e[1] < lim; lost[int(lead)].append(e[1] - e[0]); worst.append((round(e[1], 1), round(e[0], 1), c, q[2], round(q[0])))
    tot = [p + q for p, q in zip(tot, (cnt, cov, weak0, weak1))]; print('%-8s %4d notes, %3d under a drum or effect; less than half as strong as alone: speaker %d, cassette %d' % (c, cnt, cov, weak0, weak1), flush=True)
print('ALL: %d notes, %d covered, weak on the speaker %d, on the cassette %d' % tuple(tot))
for k, w in ((1, 'tune'), (0, 'bass and third voice')): v = np.array(lost[k]); print('%s, cassette against speaker, dB: middle %.1f, most lost %.1f' % (w, np.median(v), v.min()))
print('weakest (cassette dB, speaker dB, film, note, when):', sorted(worst)[:8])
