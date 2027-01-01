"""The music while we play: every tune recorded in its own place (build/t/m/NAME.wav), running to and fro among the creatures: how many of its notes and drums sound, how long a blip lasts, how near the beat it begins, how many pictures are on time.
py tests/sound.py [name ...]     and tests/jingles.py for the others"""
import sys, re, os, numpy as np; sys.path.insert(0, 'tests'); sys.path.insert(0, 'tools')
if len(sys.argv) < 3:
    import subprocess, tunes as T; from concurrent.futures import ThreadPoolExecutor
    N = sys.argv[1:] or [n for n in T.NAMES if n[:5] not in ('opening', 'fight', 'home', 'title', 'openi')]
    with ThreadPoolExecutor(6) as ex: [print(o.stdout.strip()[-700:], flush=True) for o in ex.map(lambda n: subprocess.run([sys.executable, 'tests/sound.py', n, '1'], stdout=-1, stderr=-2, text=True), N)]
    sys.exit()
from ride import *; import wave; import tunes as T
BL = {l.split()[1]: int(l.split()[0], 16) for l in open('build/blip.sym') if len(l.split()) == 2}; n = sys.argv[1]; os.makedirs('build/t/m', exist_ok=True); w = n[-1] == '1' or n == 'race'; r = 7 if n == 'race' else T.PLACES.index(n[:-1]); q = REG[r]; sp, o = T.steps(n); seq = T.data(n)[2][:-1]
z = VZ(tag='snd_' + n); c = q.cradles[1]; z.begin((r, *c), 255 if w else 0, 1023, (), ()); assert z.peek('musong')[0] == T.NAMES.index(n) + 1, 'another tune: %d' % z.peek('musong')[0]
z.many(['watch $%04X $%04X' % (SYM['blp'], SYM['blp']), 'watch $7807 $7807', 'tbusy $%04X $%04X' % (BL['blplay'], BL['out']), 'tmark nfields', 'wav build/t/m/%s.wav' % n]); secs = max(8, min(20, len(o) * sp / 50)); k = L; out = []
for i in range(int(secs * 25 / 20)): z.poke(hlife=6, raceleft=60); z.hold(k); out.append(z('frames 40')); k = L + R_ - k
z.shot('end'); assert z.peek('region')[0] == r, 'gone elsewhere'; z('wavend'); st = z('tstats').splitlines()[0]; bz = [int(v) * .3985 for v in re.findall(r'p\d+:(\d+)%', z('tbusystats'))]
ev = [(int(f) * 70680 + int(l) * 228 + int(t), int(a, 16), int(v, 16), pc) for a, v, pc, f, l, t in re.findall(r'write (\w+)=(\w+) pc=(\w+) .*?frame (\d+) line (\d+) t (\d+)', '\n'.join(out))]
# each step the player takes, by its place in the tune; then the blip: from when blp is emptied to the last time the speaker is set before the sync
at = []; k_ = None; SEQ = SYM_ = T.const()['T_STEPS']
for x, a, v, pc in ev:
    if a == 0x7807 - 0: k_ = v if pc >= '7800' else None
    elif a == SYM['blp'] and v & 127 and pc.startswith('78') and k_ is not None: at.append([k_, x, v, 0])
    elif a == SYM['blp'] and v == 0 and BL['blplay'] <= int(pc, 16) < 0x7900 and at and not at[-1][3] and x - at[-1][1] < 3 * 70680: at[-1][3] = x
idx = [(k - (SEQ & 255) - 1) % 256 for k, *_ in at]; run = 0; prev = None; tm = []
for i, (_, x, v, p) in zip(idx, at): run += (i - prev) % len(seq) if prev is not None else 0; prev = i; tm.append((run, x, v, p))
some = [t for t in tm if t[2] & 127]; heard = [t for t in some if t[3]]; h = heard; dev = np.array([(b[1] and (b[3] - a[3]) - (b[0] - a[0]) * sp * 70680) for a, b in zip(h, h[1:])]) / 3546.9
raw = wave.open('build/t/m/%s.wav' % n); d = np.frombuffer(raw.readframes(-1), np.int16).reshape(-1, raw.getnchannels())[:, 0]
NM = sorted((v, k_) for k_, v in SYM.items() if '.' not in k_); near = lambda p: [k_ for v, k_ in NM if v <= p][-1]; why = {}
for t in at:
    if t[2] & 127 and not t[3]: w_ = [near(int(pc, 16)) for x, a, v, pc in ev if a == SYM['blp'] and t[1] < x <= t[1] + 9 * 70680][:1] or ['?']; why[w_[0]] = why.get(w_[0], 0) + 1
print('%-9s %3.0f%% of its notes and drums played; from one to the next: half within %2.0f ms of the beat, nine in ten within %2.0f; pictures on time %s errors %s, a blip lasts %s ms as a rule, one in ten over %.0f %s' % (n, 100 * len(heard) / max(1, len(some)), *np.percentile(np.abs(dev), (50, 90)), re.search(r'2:([\d.]+%)', st)[1], z('peek errors').strip()[-2:], '%.0f' % bz[0], bz[2], why))
z.p.kill()
