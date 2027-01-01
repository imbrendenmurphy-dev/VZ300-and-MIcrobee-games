"""The bird's 64 flights, each asked for in a running game as a player would: does the right film play, every picture as painted and never late, and do we stand at the lookout afterwards, in the same age, with the same picture that the film ended on?   py tests/rides.py [AGE ...]
   py tests/rides.py quiet: with the music off (the short flight without a film).   Pictures: build/t/f/rides_AGE.png"""
import subprocess, sys, re, numpy as np; sys.path[:0] = ['tools', 'tests']
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import cine, cuts as Q, scenes8 as R, paint as P
CL = [n for n, _ in cine.clips()]; st = np.cumsum([0] + [n for _, n in cine.clips()]); CARD = ('plain', 'slow', 'fat16', 'vz200'); ORDER = (0, 2, 1, 3)
def parse(r):
    """-> [(name, bytes)] of every peek"""
    o = []
    for l in r.split('\n'):
        m = re.match(r'^(?:(\$?\w+) )?(?:\d+ -> )?\$?([0-9A-F]{4}):((?: [0-9A-F]{2})+)', l)
        if not m: continue
        b = bytes.fromhex(m[3].replace(' ', ''))
        if o and m[1] is None and int(m[2], 16) == o[-1][0] + len(o[-1][1]): o[-1] = (o[-1][0], o[-1][1] + b)
        else: o.append((int(m[2], 16), b))
    return o
LOOK = (20, 97, 160, 211, 283)
def run(job):
    a, quiet = job; L = 'build/t/f/rides_%d%s' % (a, 'q' if quiet else ''); s = Q.start(CARD[a]) + [Q.TOP, 'poke quest 7', 'poke got 15', 'poke lifemax 8', 'poke hlife 8', 'poke ages 3', 'poke seen 15', 'frames 20', *Q.at(1650, 700), 'frames 60']
    for _ in range(ORDER.index(a)): s += ['tap RETURN 6', 'frames 120']
    s += ['poke muson %d' % (not quiet), 'snowreset']; W = [(i, j) for i in range(4) for j in range(4)][::5 if quiet else 1]
    for i, j in W:
        t = P.TOWERS[i]; s += [Q.TOP, 'poke hlife 8', *Q.at(t[0] + 8 - 16 * (i & 1), t[1] + 14), 'frames 30', Q.TOP, 'poke hlife 8', 'poke goto 100', 'frames 30'] + ['tap Q 6', 'frames 8'] * (4 - j) + ['down SPACE', 'frames 6', 'up SPACE']
        if not quiet:
            s += [Q.ARM, 'until $%X 200' % Q.film['arm']]; at = 0
            for q in LOOK: s += ['frames %d' % (q - at), 'peek $7000 2048'] + (['screen %s_%d%d_%d.png' % (L, i, j, q)] if i != j and j == (i + 1) % 4 else []); at = q
            s += ['until $%X 400' % Q.film['cend'], 'peek $%X 2' % Q.film['stalls'], 'peek fclip', 'peek $7000 1792', 'until play.frame 500', 'until play.frame 20']
        else: s += ['until play.frame 500', 'until play.frame 20', 'peek $D000 2', 'peek fclip', 'peek $7000 1792']
        s += ['peek $7000 1792', 'peek hx 4', 'peek age', 'peek ovcur', 'peek css', 'peek errors']
    s += ['down M', 'frames 30', 'up M', 'peek hx 2', 'snow']; open(L + '.txt', 'w').write('\n'.join(s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', L + '.txt'], stdout=-1, stderr=-2, text=True).stdout; open(L + '.log', 'w').write(r)
    o = parse(r); k = 0; out = []; bad = [l for l in r.split('\n') if 'NOT reached' in l or 'CRASH' in l]; n = len(LOOK) if not quiet else 0; worst = 0
    for i, j in W:
        g = o[k:k + n + 9]; k += n + 9; e = []; x, y = P.TOWERS[j][0], P.TOWERS[j][1] + 8
        if len(g) < n + 9: bad.append('ended early'); break
        if not quiet:
            c = CL.index('ride_%d%d%d' % (a, i, j)); late = 0
            for q, (_, v) in zip(LOOK, g):
                v = np.frombuffer(v, np.uint8); d = {f: (v[:1408] != PI[st[c] + f][:1408]).sum() + min((v[1408:] != PI[st[c] + u][1408:]).sum() for u in (f, max(0, f - 1))) for f in range(max(0, q // 2 - 20), min(R.N, q // 2 + 3))}; b = min(d, key=d.get); late = max(late, q // 2 - b); d[b] and e.append('picture %d: %d bytes wrong' % (q // 2, d[b]))
            g[n][1] != b'\0\0' and e.append('stalls ' + g[n][1].hex()); late > 3 and e.append('%d late' % late); g[n + 1][1][0] != c and e.append('another film: %s' % CL[g[n + 1][1][0]])
            a_, b_ = (np.frombuffer(g[n + z][1], np.uint8) for z in (2, 3)); worst = max(worst, int((a_ != b_).sum()))
        h = g[-5][1]; h = (h[0] | h[1] << 8, h[2] | h[3] << 8); h != (x, y) and e.append('we stand at %s, not %s' % (h, (x, y)))
        for (_, v), w, nm in zip(g[-4:], (a, 1, 16 * (a & 1), 0), ('age', 'overlay', 'css', 'errors')): v[0] != w and e.append('%s %d' % (nm, v[0]))
        e and bad.append('%d to %d: %s' % (i, j, ', '.join(e)))
    # (our own looks at the screen count as snow where they fall inside the picture: so once more without them)
    open(L + '_s.txt', 'w').write('\n'.join(l for l in s if not l.startswith(('peek $7000', 'screen'))) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', L + '_s.txt'], stdout=-1, stderr=-2, text=True).stdout
    sn = re.search(r'snow: (\d+)', r)
    return 'age %d %-5s %-9s %2d flights: %s; the picture after differs from the last one in %d bytes at most; %s' % (a, CARD[a], 'no music' if quiet else '', len(W), 'OK' if not bad else 'BAD ' + ' | '.join(bad), worst, sn and sn[0])
if __name__ == '__main__':
    quiet = 'quiet' in sys.argv; ages = [int(v) for v in sys.argv[1:] if v.isdigit()] or range(4); PI = None if quiet else cine.pictures()[0]
    with ThreadPoolExecutor(4) as e:
        for o in e.map(run, [(a, quiet) for a in ages]): print(o, flush=True)
    if not quiet:
        for a in ages:
            im = [Image.open('build/t/f/rides_%d_%d%d_%d.png' % (a, i, (i + 1) % 4, q)).convert('RGB') for i in range(4) for q in LOOK]; w, h = im[0].size; sh = Image.new('RGB', (w * 5, h * 4)); [sh.paste(x, (k % 5 * w, k // 5 * h)) for k, x in enumerate(im)]; sh.save('build/t/f/rides_%d.png' % a)
