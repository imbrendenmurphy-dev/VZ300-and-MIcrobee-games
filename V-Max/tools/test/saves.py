"""py tools/test/saves.py   saving: what reaches the card, and what happens when something is wrong with it."""
import os, shutil, subprocess, hashlib
V = '../../VZonPC/vzemu.exe'; new = open('build/VMAXSAVE.DAT', 'rb').read(); bad = 0
DAT = ['VMAX%d.DAT' % i for i in (1, 2, 3, 4, 5)]
def digest(f): return hashlib.md5(open(f, 'rb').read()).hexdigest()
def card(name, save):
    d = 'build/sd_' + name; os.makedirs(d, exist_ok=True)
    for f in DAT + ['VMAX.VZ']:
        if not os.path.exists(d + '/' + f) or digest(d + '/' + f) != digest('release/' + f): shutil.copyfile('release/' + f, d + '/' + f)
    p = d + '/VMAXSAVE.DAT'
    if save is None:
        if os.path.exists(p): os.replace(p, 'build/moved_save.bin')
    else: open(p, 'wb').write(save)
    return d
def run(d, setup=(), lines=()):
    L = [*setup, 'sd ' + d, 'sym build/extra.sym', 'sym build/glide.sym', 'sdlat 6000 500', 'vz %s/VMAX.VZ' % d, 'until title 2500', 'crash', 'frames 60', *lines, 'peek errors', 'sdwrites', 'frames 60']
    open('build/saves.txt', 'w').write('\n'.join(L) + '\n')
    r = subprocess.run([V, 'build/saves.txt'], capture_output=True, text=True); o = (r.stdout + r.stderr).split('\n'); P = {}; W = []
    for l in o:
        if l.startswith('  '): W.append(l.strip())
        elif not l.startswith('SD card') and ': ' in l and len(l.split(':')[0].split()) == 2 and len(l.split(':')[0].split()[1]) == 4: P.setdefault(l.split()[0], []).append([int(x, 16) for x in l.split(':')[1].split()])
        if 'CRASH' in l or 'Unhandled' in l: P['crash'] = [[l]]
    return P, W
TRIAL = ['tap , 6', 'frames 20', 'tap , 6', 'frames 30', 'tap RETURN 6', 'frames 80', 'peek ghtime 2', 'tap RETURN 6', 'frames 500', 'down Q', 'frames 100', 'poke pdist $D0', 'poke pdist+1 7', 'frames 60', 'poke pdist 0', 'poke pdist+1 5', 'frames 900']
QUIT = ['up Q', 'tap R 6', 'frames 150', 'tap , 6', 'frames 10', 'tap RETURN 6', 'frames 20', 'tap RETURN 6', 'frames 20', 'tap M 6', 'frames 20', 'tap RETURN 6', 'frames 350', 'peek saveok', 'peek ghdirty', 'peek newrec', 'peek ghtime 2', 'peek recs 40', 'peek initials 3']
def case(name, what, ok, P, W, d, changed):
    global bad
    same = all(digest(d + '/' + f) == digest('release/' + f) for f in DAT + ['VMAX.VZ']); extra = sorted(os.listdir(d))
    good = ok and same and 'crash' not in P and all('VMAXSAVE.DAT sector' in w and int(w.split('sector ')[1].split()[0]) < 7 for w in W)
    bad += not good; print('%-4s %-42s writes: %s; other files untouched: %s; %s' % ('ok' if good else 'BAD', name, ', '.join(w.replace('VMAXSAVE.DAT ', '') for w in W) or 'none', same, what))
rd = lambda d: open(d + '/VMAXSAVE.DAT', 'rb').read()
for nm, setup in (('SDHC', ()), ('standard-capacity card', ('sdtype sc',)), ('slow writer, second read loop', ('sdwbusy 900000', 'sdspi 15')), ('well-used card', ('sdfrag 1',)) , ('VZ200', ('machine vz200', 'banks200'))):
    if nm == 'well-used card': setup = ('sdfrag 80',)
    d = card('a', new); P, W = run(d, setup, TRIAL + ['frames 1500'] * ('slow' in nm) + QUIT); t = P['ghtime'][-1]; r = P['recs'][0]
    P2, W2 = run(d, setup, TRIAL[:7] + ['peek recs 40', 'peek initials 3'])
    case(nm, 'ghost and records back after power off: %s' % (P2['ghtime'][0] == t and P2['recs'][0] == r), P['saveok'] == [[1]] and P['ghdirty'] == [[0]] and t != [255, 255] and P2['ghtime'][0] == t and P2['recs'][0] == r and P2['initials'] == P['initials'] and len(W) == 2 and not W2 and len(rd(d)) == 4096, P, W, d, 1)
good = rd(d)
P, W = run(d, ('sdwfail 2',), TRIAL + ['poke ghtime $FF', 'poke ghtime+1 $FF', 'frames 300', 'peek lap', 'frames 1'] + ['poke pdist $D0', 'poke pdist+1 7', 'frames 40'] + QUIT); case('two writes refused, then accepted', 'saved on a retry: %s' % (P['ghdirty'] == [[0]]), P['ghdirty'] == [[0]], P, W, d, 1)
d = card('a', new); P, W = run(d, ('sdwfail 99',), TRIAL + QUIT); case('card refuses every write', 'file unchanged: %s, ghost kept in memory: %s' % (rd(d) == new, P['ghtime'][-1] != [255, 255]), rd(d) == new and P['ghdirty'] == [[1]], P, W, d, 0)
d = card('b', None); P, W = run(d, (), TRIAL + QUIT); case('no save file', 'plays on: %s' % (P['saveok'] == [[0]]), not W and P['saveok'] == [[0]] and P['ghtime'][-1] != [255, 255], P, W, d, 0)
junk = bytes((i * 7 + i // 256) & 255 for i in range(4096)); d = card('a', junk); P, W = run(d, (), TRIAL + QUIT); case('another file with that name', 'file unchanged: %s' % (rd(d) == junk), not W and rd(d) == junk, P, W, d, 0)
short = new[:1024]; d = card('a', short); P, W = run(d, (), TRIAL + QUIT); case('save file cut short', 'file unchanged: %s' % (rd(d) == short), not W and rd(d) == short, P, W, d, 0)
# the newer copy of the records half written
torn = bytearray(good); newer = max((0, 1), key=lambda s: good[s * 512 + 8]); torn[newer * 512 + 30:newer * 512 + 512] = bytes(482); d = card('a', bytes(torn)); P, W = run(d, (), ['peek recs 40', 'peek saveok']); case('power lost during the last save', 'goes back to the copy before: %s' % (P['recs'][0] == list(good[(1 - newer) * 512 + 10:(1 - newer) * 512 + 50])), P['recs'][0] == list(good[(1 - newer) * 512 + 10:(1 - newer) * 512 + 50]) and P['saveok'] == [[1]], P, W, d, 0)
torn = bytearray(good); torn[2 * 512 + 40] ^= 1; d = card('a', bytes(torn)); P, W = run(d, (), TRIAL[:7]); case('a damaged ghost', 'ignored: %s' % (P['ghtime'][0] == [255, 255]), P['ghtime'][0] == [255, 255], P, W, d, 0)
# the place it would write to changes while playing: another card
for nm, n in (('card swapped (a film there)', -3000), ('card swapped (the FAT there)', -38000)):
    d = card('a', new); P, W = run(d, (), ['peek savelba 4']); at = P['savelba'][0]; at = at[0] | at[1] << 8; x = max(33, at + n)
    P, W = run(d, (), TRIAL + ['poke savelba %d' % (x & 255), 'poke savelba+1 %d' % (x >> 8)] + QUIT); case(nm, 'refuses: %s' % (P['saveok'] == [[0]]), not W and P['saveok'] == [[0]] and rd(d) == new, P, W, d, 0)
print('FAILED: %d' % bad if bad else 'all good')
