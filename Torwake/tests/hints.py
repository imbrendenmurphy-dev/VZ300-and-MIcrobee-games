"""What to do next: at every stage of the story, and inside the five places, does W show the right note (and a map only while it is of use)?  And a book opened again?   py tests/hints.py   pictures: build/t/hints.png"""
import subprocess, re, os, sys, shutil; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
src = open('build.py', encoding='utf8').read(); NEXT = eval(src[src.index('NEXT = [') + 7:src.index("    T.update({'m_next%d'")]); GL = re.search(r'^GL = (.*?)(?:#|$)', src, re.M); GL = eval(GL[1]) if GL else __import__('build').GL
HEAD = ['sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'crash $7800', 'joyif split']
START = ['until OV_TITLE 3000', 'poke muson 0', 'frames 60', 'tap SPACE 8', 'frames 60']
def run(n, c):
    f = 'build/t/hint_%s.txt' % n; open(f, 'w').write('\n'.join(c) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=-1, stderr=-2, text=True).stdout; assert 'CRASH' not in r, r[-500:]; return r
def said(r): 
    o = []
    for m in re.findall(r'^TXB \w+: (.*)', r, re.M): b = bytes.fromhex(m.replace(' ', '')); o.append(''.join('|' if v == 0xFE else GL[v] if v < len(GL) else '?' for v in b[:b.index(255)]) if 255 in b else '')
    return o
def stage(i):
    q, notes, place = (i, 0, 0) if i < 7 else (7, (1 << i - 7) - 1, 0) if i < 13 else (7, (1 << i - 13) - 1, i - 12); P = 'build/t/hint_%d' % i
    c = ['sdsave off'] + HEAD + ['sd release', 'vz release/TORWAKE.VZ'] + START + ['tap SPACE 8', 'frames 60'] * 3 + ['poke quest %d' % q, 'poke notes %d' % notes, 'poke ages 3', 'poke hlife 4'] + (['poke goto %d' % place, 'frames 150', 'peek dung'] if place else [])
    c += ['poke TXB 255', 'tap W 6', 'frames 40', 'tap SPACE 6', 'frames 40', 'peek TXB 102', 'screen %s_a.png' % P, 'tap SPACE 6', 'frames 40', 'peek TXB 102', 'screen %s_b.png' % P, 'tap SPACE 6', 'frames 40', 'peek hx 4', 'down A', 'frames 30', 'up A', 'peek hx 4', 'peek errors']
    r = run(i, c); t = said(r); mapped = place == 0 and q in (1, 3, 5); h = re.findall(r'^hx \w+: (.*)', r, re.M); ok = (t[1] == NEXT[i] and t[0] == '') if mapped else t[0] == NEXT[i]
    return i, ok and h[0] != h[1] and (not place or 'dung' in r), t, h
with ThreadPoolExecutor(5) as e: o = list(e.map(stage, range(18)))
for i, ok, t, h in o: print('%2d %s %s' % (i, 'OK ' if ok else 'BAD', '' if ok else (t, h)))
W = [Image.open('build/t/hint_%d_%s.png' % (i, 'b' if i in (1, 3, 5) else 'a')).convert('RGB') for i in range(18)]; w, h = W[0].size
D = 'build/t/hintcard'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D); [shutil.copy('release/TORWAKE.' + x, D) for x in ('VZ', 'DAT')]; B = HEAD + ['sd ' + D, 'vz %s/TORWAKE.VZ' % D] + START
rest = ['poke hx 164', 'poke hx+1 1', 'poke hy 82', 'poke hy+1 2', 'frames 20', 'down Q', 'frames 6', 'up Q', 'tap SPACE 8', 'frames 230', 'tap SPACE 8', 'frames 60', 'tap SPACE 8', 'frames 30']
run('save', B + ['tap SPACE 8', 'frames 60'] * 3 + ['poke quest 2'] + rest); r = run('open', B + ['tap SPACE 8', 'frames 60', 'peek TXB 102', 'screen build/t/hint_open.png', 'tap SPACE 6', 'frames 40', 'peek hx 4', 'down A', 'frames 30', 'up A', 'peek hx 4', 'screen build/t/hint_on.png'])
h2 = re.findall(r'^hx \w+: (.*)', r, re.M); print('opened again', 'OK' if said(r)[0] == NEXT[2] and h2[0] != h2[1] else ('BAD', said(r), h2)); shutil.rmtree(D)
W += [Image.open('build/t/hint_%s.png' % n).convert('RGB') for n in ('open', 'on')]; a = Image.new('RGB', (5 * (w + 4), 4 * (h + 4)))
for i, q in enumerate(W): a.paste(q, (i % 5 * (w + 4), i // 5 * (h + 4)))
a.save('build/t/hints.png')
