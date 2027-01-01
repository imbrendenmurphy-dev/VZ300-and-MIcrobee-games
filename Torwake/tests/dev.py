"""The hidden test menu, every line of it, with the keys: do we get where it says, does X bring us back to the same line, are the books left alone?   py tests/dev.py   picture: build/t/f/dev.png"""
import subprocess, sys, re, os, numpy as np; sys.path[:0] = ['tools', 'tests']
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import dev, cine
PG = dev.pages(cine.clips()[:cine.MAIN], np.load('build/indoors.npz')['doors'].tolist()); film = {l.split()[1]: int(l.split()[0], 16) for l in open('build/film.sym') if len(l.split()) == 2}; ov = {l.split()[1]: l.split()[0] for l in open('build/ov_title.sym') if len(l.split()) == 2}
HEAD = ['sdsave off', 'sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'joyif split', 'crash $7800', 'sd release', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'until $8006 400', 'frames 60', 'down SPACE', 'until OV_TITLE 400', 'up SPACE', 'frames 60', 'tap D 8', 'frames 8', 'tap E 8', 'frames 8', 'tap V 8', 'frames 20', 'snowreset']
MENU = 'untilmem ovcur 0 600\nuntil $%s 600' % ov['dev']        # (the title's overlay first: in another the same address is something else)
SEE = ['peek devpage 2', 'peek slot', 'peek age', 'peek dung', 'peek hx 4', 'peek quest', 'peek hlife', 'peek muson', 'peek errors']
def job(p):
    s = list(HEAD) + ['screen build/t/f/dev_m0.png'] * (p == 0); t, es = PG[p]; L = 'build/t/f/dev_%d' % p
    if p == 0: s += ['down W', 'until OV_TITLE 400', 'up W', 'until $8006 400', 'frames 60', 'down SPACE', 'until OV_TITLE 400', 'up SPACE', 'frames 60', 'tap D 8', 'frames 8', 'tap E 8', 'frames 8', 'tap V 8', 'frames 20', 'snowreset']
    s += ['tap COMMA 6', 'frames 8'] * p + ['screen %s_m.png' % L]
    if p == 1: s += ['tap RETURN 6', 'frames 8']
    for i, e in enumerate(es):
        if p >= dev.FILMS: s += ['down SPACE', 'until $8006 400', 'up SPACE', 'until $%X 200' % film['arm'], 'peek fclip', 'frames 90', 'screen %s_%d.png' % (L, i)] + (['until resume 1500'] if i == 1 else ['down SPACE', 'until resume 200', 'up SPACE']) + [MENU, 'frames 20']
        else: s += ['down SPACE', 'until play.frame 600', 'up SPACE', 'frames 12', 'until play.frame 20', *SEE, 'frames 60', *(['poke hlife 1', 'frames 8', 'peek hlife'] if p == 1 else []), 'screen %s_%d.png' % (L, i), 'down X', MENU, 'up X', 'frames 20']
        s += ['peek devpage 2', 'tap A 6', 'frames 8']
    s += ['screen %s_z.png' % L, 'snow', 'sdhits', 'down W', 'until OV_TITLE 400', 'up W', 'until $8006 400', 'frames 60', 'down SPACE', 'until OV_TITLE 400', 'up SPACE', 'frames 90', 'peek $%s 6' % ov['bookinfo'], 'peek slot']; open(L + '.txt', 'w').write('\n'.join(s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', L + '.txt'], stdout=-1, stderr=-2, text=True).stdout; open(L + '.log', 'w').write(r)
    bad = [l for l in r.split('\n') if 'NOT reached' in l or 'CRASH' in l]; V = [(m[1], bytes.fromhex(m[2].replace(' ', ''))) for m in re.finditer(r'^(\S+)(?: \d+ ->)? [0-9A-F]{4}:((?: [0-9A-F]{2})+)', r, re.M)]; get = lambda k: [v for n, v in V if n == k]
    dp = get('devpage'); n = len(es); want = [bytes((p, i)) for i in range(n) for _ in range(2 if p < dev.FILMS else 1)]; dp != want and bad.append('menu at %s' % [x.hex() for x in dp])
    if p < dev.FILMS:
        for i, e in enumerate(es):
            k, a, x, y, q, _, _, _, _, life, bx, by = e['v']; g = lambda s: get(s)[i]; h = g('hx'); X, Y = h[0] | h[1] << 8, h[2] | h[3] << 8
            got = (g('dung')[0], g('age')[0], g('quest')[0]); got != (k & 127, a, q) and bad.append('%s: %s' % (e['name'], got)); g('slot')[0] != (4 if p == 1 else 3) and bad.append('slot'); lx, ly = (bx, by) if k > 127 else (x, y) if not k else (X, Y); abs(X - lx) + abs(Y - ly) > 14 and bad.append('%s: stands at %d,%d not %d,%d' % (e['name'], X, Y, lx, ly))
        if p == 1: [v[0] != e['v'][9] and bad.append('hearts end') for v, e in zip(get('hlife')[1::2], es)]
        any(v[0] for v in get('errors')) and bad.append('errors')
    else: [v[0] for v in get('fclip')] != [e['v'][2] for e in es] and bad.append('films %s' % get('fclip'))
    b = [v for n, v in V if n == '$' + ov['bookinfo']]; b != [bytes(6)] and bad.append('books %s' % b); re.search(r'^snow: [1-9]', r, re.M) and bad.append(re.search(r'^snow:.*', r, re.M)[0]); return p, '%-28s %s' % (t, 'OK' if not bad else 'BAD ' + ' | '.join(bad))
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as e:
        for p, o in e.map(job, range(len(PG))): print(o, flush=True)
    f = ['build/t/f/dev_%d_%s.png' % (p, k) for p in range(len(PG)) for k in ['m', *range(len(PG[p][1]))]]; im = [Image.open(q).convert('RGB') for q in f if os.path.exists(q)]; w, h = im[0].size; sh = Image.new('RGB', (w * 7, h * -(-len(im) // 7))); [sh.paste(x, (k % 7 * w, k // 7 * h)) for k, x in enumerate(im)]; sh.save('build/t/f/dev.png'); print(len(im), 'pictures', sh.size)
