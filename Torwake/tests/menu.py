"""The game waits (W): wherever it is opened, does everything go on as it was; does EXIT GAME ask first, and lead to the books with nothing written; does W there show the opening film again, with the sound where it was sent?   py tests/menu.py   pictures: build/t/menu_*.png"""
import subprocess, re, wave, numpy as np; from concurrent.futures import ThreadPoolExecutor
HEAD = ['sdsave off', 'sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'joyif split', 'crash $7800', 'sd release', 'vz release/TORWAKE.VZ', 'until OV_TITLE 3000', 'poke muson 0', 'frames 60']; GAME = HEAD + ['tap SPACE 8', 'frames 60'] * 4
W, F, A, Q = ['tap W 6', 'frames 25'], ['tap SPACE 6', 'frames 40'], ['tap A 6', 'frames 8'], ['tap Q 6', 'frames 8']; EXIT = W + A * 3 + F; BACK = 'screen build/t/menu_%s.png'
STATE = ['peek hx 4', 'peek hlife', 'peek dbits 20', 'peek opened 40', 'peek bhp', 'peek bon', 'peek ovcur', 'peek sheet', 'peek age', 'peek quest', 'peek got']; SOL = ['frames 20', 'until play.frame 20', 'peek $E800 2048', 'peek sblok 4']
def deep(k): return ['poke quest 7', 'poke ages 3', 'poke lifemax 8', 'poke hlife 8', 'poke got 15', 'poke seen 15', 'poke goto %d' % k, 'frames 150']
J = {}
def same(name, setup, press):                                                          # the same place without and with the menu
    J[name] = (GAME + setup + ['poke hinv 0'] + SOL + STATE + press + ['frames 30'] + SOL + STATE, lambda g, r: all(len(v) == 2 and v[0] == v[1] for k, v in g.items() if k != 'E800' and not (name[:4] in ('lung', 'hand') and k in ('hx', 'hlife', 'sblok'))) and solid(g))     # (the wind and the fingers do not wait for us)
def solid(g):
    """what is solid, in each of the four blocks that says it is there, both times"""
    a, b = (np.array(v).reshape(2, 32, 2, 16) for v in g['E800']); s, t = g['sblok']; assert any(t); return all((a[i >> 1, :, i & 1] == b[i >> 1, :, i & 1]).all() for i in range(4) if s[i] and s[i] == t[i])
NEAR = ['poke hx 74', 'poke hx+1 1', 'poke hy 100', 'poke hy+1 2', 'frames 40']
for n, s in dict(land=NEAR, ear=deep(1), lung=deep(2), heart=deep(3), hand=deep(4), dream=deep(5)).items():
    same(n + ', go on', s, W + A * 2 + F); same(n + ', W again', s, W + W); same(n + ', the note', s, W + F * 2); same(n + ', satchel', s, W + A + F * 2); same(n + ', stays', s, EXIT + F)
    J[n + ', exit'] = (GAME + s + EXIT + [BACK % n, *A, 'poke sfxpri 0', *F, 'frames 60', 'peek ovcur', 'peek slot', 'peek fslot', 'peek errors', BACK % (n + '2')] + F * 3 + ['frames 60', 'peek dung', 'peek quest', 'peek inside'], lambda g, r, n=n: g['ovcur'] == [[0]] and g['slot'] == [[0]] and g['errors'] == [[0]] and g['dung'] == [[(['land', 'ear', 'lung', 'heart', 'hand', 'dream']).index(n)]] and g['quest'] == [[7 * (n != 'land')]])     # (going in there wrote the book)
J['a test, exit'] = (HEAD + F + ['tap D 8', 'frames 8', 'tap E 8', 'frames 8', 'tap V 8', 'frames 20', 'down SPACE', 'until play.frame 600', 'up SPACE', 'frames 40'] + EXIT + A + F + ['frames 60', 'peek ovcur', 'peek slot', BACK % 'test'], lambda g, r: g['ovcur'] == [[0]] and g['slot'] == [[0]])
J['the bird'] = (GAME + NEAR + ['poke got 8', 'poke seen 15'] + W + ['tap RETURN 6', 'frames 40', BACK % 'bird', 'peek bpick'], lambda g, r: g['bpick'] == [[4]])
ARM = {l.split()[1]: l.split()[0] for l in open('build/film.sym') if len(l.split()) == 2}['arm']
for m, n in (('speaker', 0), ('cassette', 1), ('both', 2)):
    for ear in ('speaker', 'cassette'):
        c = [x for x in HEAD if x != 'poke muson 0'] + ['until $%s 400' % ARM, 'frames 30', 'tap SPACE 6', 'until OV_TITLE 400', 'frames 60', 'tap S 6', 'frames 60'] + ['tap A 6', 'frames 20'] * n + ['tap W 6', 'until OV_TITLE 400', 'frames 90', 'peek $%04X' % 0]
        J['film again, %s, heard at the %s' % (m, ear)] = (c[:-1] + [BACK % ('b_' + m), 'tap W 6', 'until $%s 400' % ARM, 'peek fclip', 'listen ' + ear, 'wav build/t/menu_%s_%s.wav' % (m, ear), 'frames 400', 'wavend', 'peek errors'], lambda g, r, m=m, ear=ear: g['fclip'] == [[0]] and (loud('build/t/menu_%s_%s.wav' % (m, ear)) > 200) == (m in (ear, 'both')))
def loud(f): w = wave.open(f); d = np.frombuffer(w.readframes(-1), '<i2').astype(float); n = w.getframerate() // 20; b = d[:len(d) // n * n].reshape(-1, n); v = b.std(1)[6:]; return 1000 * (v > 200).mean()                       # (after the last click of the books)
def go(k):
    c, ok = J[k]; f = 'build/t/menu_%s.txt' % re.sub(r'\W+', '_', k); open(f, 'w').write('\n'.join(c) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', f], stdout=-1, stderr=-2, text=True).stdout; g = {}
    for a, b, v in re.findall(r'^(\S+?)(?: (\w+))?: ((?:[0-9A-F]{2} ?)+)$', r, re.M): g.setdefault(a.strip('$').upper() if a.startswith('$') else a, []).append([int(x, 16) for x in v.split()])
    try: good = ok(g, r) and 'CRASH' not in r and 'NOT reached' not in r
    except Exception as e: good = False; r += repr(e)
    return k, good, r[-300:], {a: v for a, v in g.items() if a != 'E800' and (len(v) < 2 or v[0] != v[1])}
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as e:
        for k, ok, r, g in e.map(go, J): print('%-45s%s' % (k, ' OK' if ok else ' BAD %s %s' % (g, r)))
