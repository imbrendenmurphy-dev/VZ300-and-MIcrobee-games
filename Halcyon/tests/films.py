"""The films (src/film.asm) from beginning to end on four machines and cards: is every picture looked at the one that was painted, is the card never late, no snow, and how clean is the recorded sound?   py tests/films.py"""
import subprocess, sys, re, wave, numpy as np; sys.path[:0] = ['tools']
from concurrent.futures import ThreadPoolExecutor
import cine
CL = cine.clips(); P, C = cine.pictures(); st = np.cumsum([0] + [n for _, n in CL]); sym = lambda n: {l.split()[1]: int(l.split()[0], 16) for l in open('build/%s.sym' % n) if len(l.split()) == 2}
F = sym('film'); FCLIP = 0x7A02
CARDS = dict(plain=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'], slow=['sdspc 64', 'sdfrag 16', 'sdlat 12000 900', 'fieldt 71364'], fat16=['sdfat 16', 'sdspc 32', 'sdtype sc', 'sdfrag 32', 'sdlat 6000 500', 'fieldt 70500'], vz200=['machine vz200', 'sdspc 64', 'sdlat 6000 500', 'fieldt 70650'], both=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'], tape=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'])
WAY = dict(plain=0x21, slow=0x06, fat16=0x27, vz200=0x21, both=0x27, tape=0x06)                                                    # the speaker, the cassette socket, both
def run(job):
    i, card = job; name, n = CL[i]; L = 'build/t/f_%s_%s' % (name, card); shots = range(41, n * 2 - 60, 24); at = 0
    s = ['sdsave off', 'sdstrict on', *CARDS[card], 'crash $7800', 'sd release', 'vz release/HALCYON.VZ', 'until $%X 3000' % sym('land')['go_film'], 'until $8000 400', 'poke $%X %d' % (FCLIP, i), 'poke $7A07 $%X' % WAY[card], 'snowreset', 'until $%X 200' % F['arm'], ('taperec mean %s.wav' if WAY[card] == 6 else 'wav %s.wav') % L]
    for q in shots: s += ['frames %d' % (q - at), 'peek $7000 2048']; at = q
    s += ['until $%X 600' % F['cend'], 'peek $%X 2' % F['stalls'], 'taperecend' if WAY[card] == 6 else 'wavend', 'snow', 'sdhits']; open(L + '.txt', 'w').write('\n'.join(s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', L + '.txt'], stdout=-1, stderr=-2, text=True).stdout; open(L + '.log', 'w').write(r)
    pk = [bytes(int(v, 16) for v in m.split()) for m in re.findall(r':((?: [0-9A-Fa-f]{2})+)', r)]; pk = b''.join(pk); assert len(pk) == 2048 * len(shots) + 2, (name, card, len(pk), r[-400:]); pic = P[st[i]:st[i + 1]]; bad = 0; last = -1
    for k in range(len(shots)):         # the kernel draws a picture's top (44 rows) in one field and the rest in the other
        q = np.frombuffer(pk[k * 2048:k * 2048 + 2048], np.uint8); m = shots[k] // 2; bad += min((q[:1408] != pic[j][:1408]).sum() + min((q[1408:] != pic[x][1408:]).sum() for x in (j, max(0, j - 1))) for j in range(max(0, m - 12), min(len(pic), m + 5))) > 0
    w = wave.open(L + '.wav'); a = np.frombuffer(w.readframes(-1), np.int16).astype(float)[::w.getnchannels()]; q = w.getframerate(); sec = len(a) / q; a -= a.mean(); X = np.abs(np.fft.rfft(a)) ** 2; f = np.fft.rfftfreq(len(a), 1 / q); k = f * f; X *= (12194 ** 2 * k * k / ((k + 20.6 ** 2) * np.sqrt((k + 107.7 ** 2) * (k + 737.9 ** 2)) * (k + 12194 ** 2))) ** 2; w.close()
    return name, card, len(shots), bad, pk[-2] | pk[-1] << 8, sec, 10 * np.log10(X[f <= 4000].sum() / X[(f > 4000) & (f < 16000)].sum()), re.findall(r'snow: (\d+)', r)[-1], re.findall(r'multi-block read: (\d+)', r)[-1]
if __name__ == '__main__':
    ok = True
    with ThreadPoolExecutor(6) as ex:
        for n, c, k, bad, late, sec, d, snow, hits in ex.map(run, [(i, c) for i in range(len(CL)) for c in sys.argv[1:] or CARDS]): print('%-9s %-6s %2d pictures, %d wrong; card late %d times; %.1f s; sound %.1f dB; snow %s; card errors %s' % (n, c, k, bad, late, sec, d, snow, hits)); ok &= not (bad or late or d < 10 or snow != '0' or hits != '0')
    sys.exit(not ok)
