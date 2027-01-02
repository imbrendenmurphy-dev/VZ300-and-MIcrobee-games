"""The films with recorded sound: does the machine play what was made?  Records some seconds at several places of the title's round (and the opening), from the speaker or
the cassette socket, finds the place in what tools/sound.py made, and says second by second how much of it is that (dB over what is not, 0.2 to 4 kHz), how shrill it is to
16 kHz (-10 dB and lower is well), pictures left out, card errors, snow.
py tests/sound.py [seconds in, ...]    LISTEN=cassette    CARD='sdspc 64|sdlat 6000 500' for another card"""
import subprocess, os, re, sys, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); import sound as S
SDK = os.environ.get('CARD', 'sdspc 64|sdlat 6000 500|sdspi 13').split('|'); SEC = 6; EAR = os.environ.get('LISTEN', 'speaker'); R = 44100
def one(j):
    name, strip, at, press = j; f = 'build/t/s_%s_%s' % (EAR[0], name); c = ['sdsave off', 'sdstrict on', *SDK, 'sd release', 'sym build/main.sym', 'crash', 'vz release/HADAL.VZ', 'until reel.shown 900', 'listen ' + EAR]
    if EAR != 'speaker': c += ['tap T 4', 'until reel.shown 300', 'frames 40', 'tap A 4', 'until reel.shown 300', 'frames 40', 'tap SPACE 4', 'until reel.shown 300']
    if press: c += ['frames 60', 'down SPACE', 'frames 6', 'up SPACE', 'until reel.shown 100']
    c += ['frames %d' % (at * 50 + 1), 'snowreset', 'peek rlate 1', 'wav %s.wav' % f, 'frames %d' % (SEC * 50), 'wavend', 'peek rlate 1', 'snow', 'peek errors 1']; open(f + '.txt', 'w').write('\n'.join(c) + '\n')
    o = subprocess.run(['../VZonPC/vzemu.exe', f + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; w = wave.open(f + '.wav'); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)[::w.getnchannels()]
    y = np.load('build/snd_%s.npz' % strip)['cod']; a = max(0, int((at - 3) * S.FS)); z = S.played(y[a:a + int((SEC + 12) * S.FS)], S.SPEAKER if EAR == 'speaker' else S.SOCKET); z = np.append(0, np.cumsum(z)); t = np.arange(int((len(z) - 1) / 9 / S.FS * sr)) * 9 * S.FS / sr; q = np.interp(t, np.arange(len(z)), z); s = np.diff(q)
    if EAR != 'speaker': s = S.taped(s, sr)
    s = s - s.mean(); L = 1 << 20; r = []; n = sr
    for i in range(0, len(x) - n, n):
        k = x[i:i + n] - x[i:i + n].mean(); c_ = np.fft.irfft(np.fft.rfft(s, L) * np.conj(np.fft.rfft(k, L)), L)[:len(s) - n]; p = int(np.argmax(abs(c_))); N = E = 0; m = sr // 10
        for u in range(0, n - m, m):                                                       # (a little early or late is no noise: put right for every tenth of a second)
            H = np.hanning(m); g = np.fft.rfftfreq(m, 1 / sr); b = (g > 200) & (g < 4000); U = np.fft.rfft(k[u:u + m] * H)[b]; V = np.fft.rfft(s[p + u:p + u + m] * H)[b]; T = np.arange(-60, 60) / sr / 4; h = (np.exp(-2j * np.pi * g[b][None] * T[:, None]) * U * V.conj()).sum(1).real; e = int(np.argmax(abs(h))); V = V * np.exp(2j * np.pi * g[b] * T[e]); G = h[e] / (abs(V) ** 2).sum(); N += (abs(G * V) ** 2).sum(); E += (abs(U - G * V) ** 2).sum()
        r.append(10 * np.log10(N / E))
    pk = [int(v.split()[-1], 16) for v in re.findall(r'(?m)^(?:rlate|errors) \w+: (.*)', o)]; f0 = lambda v: ' '.join('%.0f' % e for e in v)
    return '%-5s %s: as made, over what is not, dB: %s   sharp: %s dB   left out %s, errors %d; %s' % (name, EAR, f0(r), f0(S.edge(x, sr)), pk[:2], pk[2], re.findall('snow: .*', o)[-1][:50])
if __name__ == '__main__':
    P = [int(v) for v in sys.argv[1].split(',')] if len(sys.argv) > 1 else [2, 50, 70, 110, 190]; J = [('t%d' % p, 'ATTR', p, 0) for p in P] + ([('open', 'OPEN', 3, 1)] if len(sys.argv) < 2 else [])
    with ThreadPoolExecutor(5) as ex: print('\n'.join(ex.map(one, J)))
