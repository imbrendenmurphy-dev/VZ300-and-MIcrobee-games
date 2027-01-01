"""The music while we play: records every tune in its own place, walking and standing (build/t/m/play_TUNE.wav), and compares what is heard with what is written: how many of the notes sound, how well they are in tune, how even the beat is, and how many pictures are late.   py tests/blips.py [name ...]"""
import subprocess, sys, wave, re, numpy as np; sys.path.insert(0, 'tools'); from concurrent.futures import ThreadPoolExecutor
import tunes as T; Q = {}; exec(open('tests/music.py').read().split('def length')[0], Q); HEAD = Q['B'] + ['poke muson 0'] + Q['LAND']
LANDAT = dict(vale=(330, 640), wood=(300, 330), moor=(900, 130), marsh=(700, 640), head=(1560, 440), coast=(1930, 660), ash=(330, 640), stare=(1500, 760), fair=(330, 640), march=(1500, 700), empty=(330, 640), bones=(1500, 700)); AGE = dict(ash=1, stare=1, fair=2, march=2, empty=3, bones=3, hearth=2, lamp=2)
def script(n, secs, w):
    a = AGE.get(n, 0); s = HEAD + ['poke quest 7', 'poke ages 3', 'poke lifemax 8', 'poke hlife 8']
    if n in ('ear', 'lung', 'heart', 'hand', 'dream'): s += ['poke goto %d' % (['ear', 'lung', 'heart', 'hand', 'dream'].index(n) + 1), 'frames 90']
    else:
        room = {'house': 0, 'hearth': 0, 'cave': 16, 'lamp': 16}.get(n); x, y = LANDAT.get(n, (0, 0))
        if room is not None: d = [d for d in np.load('build/indoors.npz')['doors'].tolist() if d[4] == room][0]; x, y = d[0], d[1] + 12
        s += ['poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % (y & 255), 'poke hy+1 %d' % (y >> 8), 'frames 60'] + ['tap RETURN 8', 'frames 60'] * [0, 2, 1, 3][a] + (['down Q', 'frames 40', 'up Q', 'frames 60'] if room is not None else [])
    s += ['poke muson 1', 'poke bon %d' % (n == 'boss'), 'until TUNESEQ 60', 'tmark nfields', 'wav ' + w]
    for i in range(max(1, round(secs / 4))): s += ['poke hlife 8', 'down ' + ('COMMA', 'M')[i % 2], 'frames 60', 'up ' + ('COMMA', 'M')[i % 2], 'frames 140']
    return s + ['wavend', 'peek tunecur', 'tstats', 'peek errors', 'snow']
def run(n):
    w = 'build/t/m/play_%s.wav' % n; sp, o = T.steps(n); secs = min(32, max(12, len(o) * sp / 50.18)); p = 'build/t/pl_%s.txt' % n; c = script(n, secs, w); i = c.index('tmark nfields'); open(p, 'w').write('\n'.join(c[:i] + ['watch $%04X $%04X' % (BLP, BLP), 'watch $%04X $%04X' % (0x7808, 0x7809)] + c[i:]) + '\n')
    t = subprocess.run(['../VZonPC/vzemu.exe', p], stdout=-1, stderr=-2, text=True).stdout
    cur = re.search(r'tunecur \w+: (\w\w)', t); late = re.search(r' 2:([\d.]+)%', t); err = re.search(r'errors \w+: (\w\w)', t)
    if not cur or T.NAMES[int(cur[1], 16) - 1] != n: return '%-7s IS NOT WHAT IS PLAYED THERE: %s' % (n, cur and T.NAMES[int(cur[1], 16) - 1])
    ev = [(int(f) * 70680 + int(l) * 228 + int(q), int(a, 16), int(v, 16), pc) for a, v, pc, f, l, q in re.findall(r'write (\w+)=(\w+) pc=\w+ (\S+) .*?frame (\d+) line (\d+) t (\d+)', t)]
    seq = data = T.data(n)[2][:-1]; at = []; played = []                                  # each step as the player takes it: its place, then when its blip begins (blp is cleared)
    k = None; lost = 0
    for x, a, v, pc in ev:
        if a == 0x7808: k = (v, x)
        if a == BLP and v == 0 and k and pc[:3] != 'sfx': at.append((k[0], x)); k = None
        elif a == 0x7808 and k and 0: lost += 1
    idx = [(v - (T.const()['T_STEPS'] + 1 & 255)) & 255 for v, _ in at]; run_ = 0; tm = []; prev = None
    for i, (v, x) in zip(idx, at):
        if prev is not None: run_ += (i - prev) % len(data)
        prev = i; tm.append((run_, x))
    A = np.array(tm, float); st = sp * 70680; dev = A[:, 1] - A[:, 0] * st; dev = (dev - np.median(dev)) / 3546.9
    want = sum(1 for v in data if v & 127) / len(data) * (A[-1, 0] + 1); got = sum(1 for i in idx if data[i] & 127); return '%-7s %3.0f%% of its notes and drums played; half of them within %2.0f ms of the beat, nine in ten within %2.0f; %5.1f%% of pictures on time; errors %s' % (n, 100 * got / max(1, want), np.median(np.abs(dev)), np.percentile(np.abs(dev), 90), float(late[1]), err[1])
def samples():
    """how long a sample takes, all told, against what tools/tunes.py reckons with"""
    c = script('house', 4, 'build/t/m/x.wav'); i = c.index('tmark nfields'); open('build/t/pl_x.txt', 'w').write('\n'.join(c[:i] + ['watch $6800 $6800', 'frames 80']) + '\n'); t = subprocess.run(['../VZonPC/vzemu.exe', 'build/t/pl_x.txt'], stdout=-1, stderr=-2, text=True).stdout
    x = [int(f) * 70680 + int(l) * 228 + int(q) for a, f, l, q in re.findall(r'write 6800=\w+ pc=(\w+) .*?frame (\d+) line (\d+) t (\d+)', t) if 0x7800 <= int(a, 16) < 0x7A00]; g = np.diff(x); g = g[(g > 135) & (g < 900)]; k = [v for v in g]
    return 'a sample takes %.1f T, reckoned %.1f: %.0f cents' % (np.mean(k), 3546900 / T.RATE, 1200 * np.log2(3546900 / T.RATE / np.mean(k)))
BLP = int(re.search(r'^(\w+) blp$', open('build/main.sym').read(), re.M | re.I)[1], 16)
if __name__ == '__main__':
    print(samples()); N = sys.argv[1:] or [n for n in T.NAMES if n != 'home']
    with ThreadPoolExecutor(6) as ex: [print(l, flush=True) for l in ex.map(run, N)]
