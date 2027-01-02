"""Is silence silent?  Records the stretch of each output's test screen that says SILENCE, and the music after it: how loud silence is under the music (A-weighted, 100 Hz to 16 kHz),
and how often the output moves in it.  Silence must not move the output at all.   py tests/silence.py"""
import subprocess, os, sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import sound as S
def one(j):
    k, ear = j; f = 'build/t/quiet%d%s' % (k, ear[0]); c = ['sdsave off', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'sd release', 'sym build/main.sym', 'vz release/HADAL.VZ', 'until reel.shown 900', 'listen ' + ear, 'frames 30', 'tap T 4', 'until reel.shown 300'] + ['frames 40', 'tap A 4', 'until reel.shown 300'] * k
    c += ['frames 342', 'watch 0x6800 0x6FFF', 'frames 3', 'watch off', 'wav %s_q.wav' % f, 'frames 36', 'wavend', 'frames 40', 'wav %s_m.wav' % f, 'frames 150', 'wavend', 'screen %s.png 1' % f]; open(f + '.txt', 'w').write('\n'.join(c) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; import re; v = [int(x, 16) for x in re.findall(r'write 68\w\w=(\w\w)', o)]; bits = 0x21 if ear == 'speaker' else 6; mv = sum((a ^ b) & bits != 0 for a, b in zip(v, v[1:])); r = []
    for q in 'qm':
        w = wave.open('%s_%s.wav' % (f, q)); fs = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)[::w.getnchannels()]; g = np.fft.rfftfreq(len(x), 1 / fs); e = abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)))) ** 2 * S.aw(g) ** 2; r.append(e[(g > 100) & (g < 16000)].sum() / len(x) ** 2)
    return mv, '%-8s setting heard at the %-8s: silence %s; it moves %d times in %d writes' % (('speaker', 'cassette', 'both')[k], ear, '%.0f dB under the music' % (10 * np.log10(r[1] / r[0])) if r[0] > 1e-9 * r[1] else 'is silent', mv, len(v))
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, [(0, 'speaker'), (1, 'cassette'), (2, 'speaker'), (2, 'cassette')]))
    print('\n'.join(t for _, t in R)); print('all well' if not any(m for m, _ in R) else 'WRONG: silence moves the output')
