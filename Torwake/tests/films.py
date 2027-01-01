"""The films with sound (src/film.asm), each played from its beginning to its end on several cards: is every picture the one that was painted, is the card never late, no snow, and does the game come back?   py tests/films.py [film ...]
Records build/t/f/NAME.wav (and NAME_tape.wav, the cassette output) as well, and build/t/f/NAME.png, a sheet of the screen itself."""
import subprocess, sys, re, os, numpy as np; sys.path[:0] = ['tools']
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import cine
CL = cine.clips()[:cine.MAIN]; P, C = cine.pictures(); os.makedirs('build/t/f', exist_ok=True); st = np.cumsum([0] + [n for _, n in CL]); film = {l.split()[1]: int(l.split()[0], 16) for l in open('build/film.sym') if len(l.split()) == 2}
CARDS = dict(plain=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'], slow=['sdspc 64', 'sdfrag 8', 'sdlat 12000 900', 'fieldt 71364'], fat16=['sdfat 16', 'sdspc 32', 'sdtype sc', 'sdfrag 16', 'sdlat 6000 500', 'fieldt 70500'], late=['sdspc 64', 'sdfrag 1100', 'sdlat 6000 500', 'sdspi 13'], byte=['sdspc 64', 'sdtype sc', 'sdlat 6000 500'], vz200=['machine vz200', 'sdlat 6000 500', 'fieldt 70650'], tape=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'], both=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'])        # tape, both: the other two settings of where the sound comes out
OUT = next(int(l.split()[0], 16) for l in open('build/main.sym') if l.split()[1:] == ['snd']) + 1
def run(job):
    i, card = job; name, n = CL[i]; L = 'build/t/f/%s_%s' % (name, card); shots = list(range(9, n * 2 - 8, max(7, n * 2 // 40))) if card == 'plain' else list(range(40, n * 2 - 60, n * 2 // 8)); s = ['sdsave off', 'sdstrict on', 'sym build/main.sym', *CARDS[card], 'crash $7800', 'joyif split', 'sd release', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'until $8000 400', 'poke fclip %d' % i, *dict(tape=['poke $%X $06' % OUT, 'listen cassette'], both=['poke $%X $27' % OUT]).get(card, []), 'snowreset', 'until $%X 200' % film['arm']] + (['wav build/t/f/%s%s.wav' % (name, '' if card == 'plain' else '_tape')] if card in ('plain', 'tape') else []); at = 0
    for k, q in enumerate(shots): s += ['frames %d' % (q - at), 'peek $7000 2048'] + (['screen build/t/f/_%s%02d.png' % (name, k)] if card == 'plain' else []); at = q
    s += ['until $%X 400' % film['cend'], 'peek $%X 2' % film['stalls'], *(['wavend'] if card in ('plain', 'tape') else []), *(['snow', 'sdhits'] if 5 <= i < 12 else ['until OV_TITLE 400', 'frames 60', 'peek $D000 1', 'peek errors 1', 'snow', 'sdhits', 'peek fclip 1', 'peek age 1'])]; open(L + '.txt', 'w').write('\n'.join(s) + '\n')
    r = subprocess.run(['../VZonPC/vzemu.exe', L + '.txt'], stdout=-1, stderr=-2, text=True).stdout; open(L + '.log', 'w').write(r); pk = []; cur = None
    for l in r.split('\n'):
        m = re.match(r'(?:\S+ )?\$?([0-9A-F]{4}): ((?:[0-9A-F]{2} ?)+)', l)
        if m:
            if m[1] == '7000': cur = []; pk.append(cur)
            a = int(m[1], 16)
            if cur is not None and 0x7000 <= a < 0x7800: cur += [int(x, 16) for x in m[2].split()]
    bad = 0; lag = []
    for q, v in zip(shots, pk):
        v = np.array(v, np.uint8); e = {j: (v[:1408] != P[st[i] + j][:1408]).sum() + min((v[1408:] != P[st[i] + x][1408:]).sum() for x in (j, max(0, j - 1))) for j in range(max(0, q // 2 - 90), min(n, q // 2 + 3))}; best = max(j for j in e if e[j] == min(e.values())); d = e[best]; bad += d > 0; lag.append(q // 2 - best)
    if card == 'plain':
        im = [Image.open('build/t/f/_%s%02d.png' % (name, k)).convert('RGB') for k in range(len(shots))]; w, h = im[0].size; sh = Image.new('RGB', (w * 6, h * -(-len(im) // 6)))
        for k, x in enumerate(im): sh.paste(x, (k % 6 * w, k // 6 * h)); os.remove('build/t/f/_%s%02d.png' % (name, k))
        sh.save('build/t/f/%s.png' % name)
    g = lambda p: (re.search(p, r) or [0, '?'])[1]; back = 'until OV_TITLE: reached' in r[r.index('until $%X' % film['cend']):] if 'until $%X' % film['cend'] in r else False
    return '%-9s %-6s %2d pictures looked at, %d wrong; pictures behind at the end: %d; stalls %s; snow %s; ignored %s; back in the title: %s%s' % (name, card, len(pk), bad, lag[-1] if lag else -1, g(r'%04X: ((?:[0-9A-F]{2} ?){2})' % film['stalls']), g(r'snow: (\d+)'), g(r'block read: (\d+)'), '(see tests/cuts.py)' if 5 <= i < 12 else back, '  CRASH' if 'CRASH' in r else '')
want = [i for i, (n, _) in enumerate(CL) if len(sys.argv) < 2 or n in sys.argv[1:]]
with ThreadPoolExecutor(5) as e:
    for o in e.map(run, [(i, c) for c in CARDS for i in want]): print(o, flush=True)
