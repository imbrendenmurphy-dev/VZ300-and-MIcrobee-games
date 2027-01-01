"""Films in the middle of the game: each is started inside a running game, to its end or ended by fire; does the game stand afterwards exactly where it stood?  And the three endings, with words and all, back to the title.   py tests/cuts.py [name ...]
Pictures: build/t/f/cuts.png"""
import subprocess, sys, re, os; sys.path[:0] = ['tools', 'tests']
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import cine
CL = [n for n, _ in cine.clips()]; sy = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; film = {l.split()[1]: int(l.split()[0], 16) for l in open('build/film.sym') if len(l.split()) == 2}; ARM = 'until $%X 500' % film['start']; BOOK = sy['sv1'] - sy['sv0']
CARDS = dict(plain=['sdspc 64', 'sdlat 6000 500', 'sdspi 13'], slow=['sdspc 64', 'sdfrag 8', 'sdlat 12000 900', 'fieldt 71364'], fat16=['sdfat 16', 'sdspc 64', 'sdtype sc', 'sdlat 6000 500', 'fieldt 70500'], vz200=['machine vz200', 'sdlat 6000 500', 'fieldt 70650'])
def start(card): return ['sdsave off', 'sdstrict on', 'sym build/main.sym', *CARDS[card], 'crash $7800', 'joyif split', 'sd release', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 60'] + ['tap A 6', 'frames 12'][:0] + ['frames 60'] + ['tap SPACE 8', 'frames 90'] * 4
def at(x, y): return ['poke hx %d' % (x & 255), 'poke hx+1 %d' % (x >> 8), 'poke hy %d' % (y & 255), 'poke hy+1 %d' % (y >> 8)]
TOP = 'until play.frame 20'; PEEK = [TOP, 'peek sv0 %d' % BOOK, 'peek hx 4', 'peek age', 'peek inside', 'peek dung', 'peek ovcur', 'peek slot', 'peek css', 'peek errors']
def job(j):
    name, card, cutoff = j; i = CL.index(name); L = 'build/t/f/cut_%s_%s%s' % (name, card, cutoff or ''); s = start(card); end = [ARM] + (['frames %d' % cutoff, 'down SPACE'] if cutoff else []) + ['until resume 3000', 'up SPACE']
    lull = name in ('ear', 'lung', 'heart', 'hand', 'dream'); last = name in ('sleep', 'gently', 'badly'); d = i - CL.index('ear') + 1
    s += [TOP, 'poke quest %d' % (2 if name == 'glass' else 7), 'poke got 15', 'poke lifemax 7', 'poke hlife 7', 'poke ages 3', 'poke notes %d' % ((1 << d) - 1 if lull else 31 if last else 0), 'poke planted 5', 'frames 20', 'poke muson 1', 'snowreset']
    if lull: s += [TOP, 'poke goto %d' % d, 'frames 300', *PEEK, 'poke newpart %d' % d, 'poke goto 255', *end, 'until message 500', 'frames 60', 'until present 20', *PEEK[1:], 'screen %s.png' % L, 'tap SPACE 6', 'frames 40', TOP, 'peek newpart', 'peek goto']
    elif last:
        s += [TOP, 'poke goto 200', 'frames 200', 'tap SPACE 6', 'frames 60'] + ['tap A 6', 'frames 12'] * (i - CL.index('sleep')) + ['screen %s_q.png' % L, 'tap SPACE 6', 'frames 60', 'tap SPACE 6', *end, 'until message 500', 'frames 60', 'screen %s.png' % L] + ['tap SPACE 6', 'frames 60', 'down SPACE', 'until OV_TITLE 400', 'up SPACE', 'peek fclip', 'peek errors']
    else: s += [TOP, *at(330, 384), 'frames 60', TOP, 'poke edge 1', *PEEK, 'screen %s_q.png' % L, TOP, 'poke goto %d' % (128 + i), *end, 'until play.frame 500', *PEEK[1:], 'frames 30', 'screen %s.png' % L, 'down M', 'frames 40', 'up M', 'peek hx 2']
    s += ['snow', 'sdhits']; open(L + '.txt', 'w').write('\n'.join(s) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', L + '.txt'], stdout=-1, stderr=-2, text=True).stdout; open(L + '.log', 'w').write(r)
    v = {}; [v.setdefault(m[1], []).append(m[2].strip()) for m in re.finditer(r'^(\w+)(?: \d+ ->)? [0-9A-F]{4}:((?: [0-9A-F]{2})+)', r, re.M)]; bad = [l for l in r.split('\n') if 'NOT reached' in l or 'CRASH' in l]
    for k in ('sv0', 'hx', 'age', 'inside', 'dung', 'ovcur', 'slot', 'css'):
        a = v.get(k, [])[:2]
        if last or len(a) < 2: (not last) and bad.append(k + '?'); continue
        if lull: continue                                                                # (we have gone out meanwhile)
        a[0] != a[1] and bad.append('%s was %s is %s' % (k, *a))
    if lull and (v['dung'][:2] != ['%02X' % d, '00'] or v['ovcur'][1] != '01' or v['newpart'] != ['00'] or v['goto'] != ['00']): bad.append('not out: %s' % {k: v[k] for k in ('dung', 'ovcur', 'newpart', 'goto')})
    if lull:
        a, b = (bytes.fromhex(x.replace(' ', '')) for x in v['sv0'][:2]); o = sy['restin'] - sy['sv0']; df = [k for k in range(BOOK) if a[k] != b[k]]; df != [o] and bad.append('changed in the book: %s' % df)
    e = set(v.get('errors', [])) - {'00'}; return '%-7s %-6s %-9s %s; %s' % (name, card, 'cut @%d' % cutoff if cutoff else 'whole', 'OK' if not bad and not e else 'BAD ' + ' | '.join(bad) + str(e or ''), ', '.join(re.sub(r' \(first.*| video.*|commands ', '', l) for l in r.split('\n') if l.startswith(('snow:', 'commands'))))
NEW = CL[5:15]; want = [n for n in NEW if len(sys.argv) < 2 or n in sys.argv[1:]]; J = [(n, 'plain', 0) for n in want] + [(n, c, 0) for c in ('slow', 'fat16', 'vz200') for n in want[::3]] + [(n, 'plain', q) for q in (12, 77, 171) for n in want]
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as e:
        for o in e.map(job, J): print(o, flush=True)
    f = [p for n in want for p in ('build/t/f/cut_%s_plain%s.png' % (n, q) for q in ('_q', '')) if os.path.exists(p)]; im = [Image.open(p).convert('RGB') for p in f]; w, h = im[0].size; sh = Image.new('RGB', (w * 5, h * -(-len(im) // 5))); [sh.paste(x, (k % 5 * w, k // 5 * h)) for k, x in enumerate(im)]; sh.save('build/t/f/cuts.png')
