"""py tools/test/saves.py   saving: what reaches the card, and what happens when something is wrong with it."""
import os, shutil, subprocess, hashlib, sys
from boot import BOOT
V = '../../VZonPC/vzemu.exe'; new = open('build/VMAXREC.DAT', 'rb').read(); bad = 0
DAT = ['VMAX%s.DAT' % i for i in '0123456789ABCDEFP']
PRE = sys.argv[1] if len(sys.argv) > 1 else ''
if not PRE:
    ps = [subprocess.Popen([sys.executable, __file__, g], stdout=subprocess.PIPE, text=True) for g in 'pqrstu']; o = [p.communicate()[0] for p in ps]
    print(''.join(o)); sys.exit(any(p.returncode or 'all good' not in x for p, x in zip(ps, o)))
def digest(f): return hashlib.md5(open(f, 'rb').read()).hexdigest()
def card(name, save):
    name = PRE + name
    d = 'build/sd_' + name; os.makedirs(d, exist_ok=True)
    for f in DAT + ['VMAX.VZ']:
        if not os.path.exists(d + '/' + f) or digest(d + '/' + f) != digest('release/' + f): shutil.copyfile('release/' + f, d + '/' + f)
    p = d + '/VMAXREC.DAT'
    if save is None:
        if os.path.exists(p): os.replace(p, 'build/moved_save.bin')
    else: open(p, 'wb').write(save)
    return d
def run(d, setup=(), lines=()):
    L = [*setup, 'sd ' + d, 'sym build/crew.sym', 'sym build/extra.sym', 'sym build/glide.sym', 'sdlat 6000 500', 'vz %s/VMAX.VZ' % d, *BOOT, 'crash', 'frames 60', *lines, 'peek errors', 'sdwrites', 'frames 60']
    open('build/saves_%s.txt' % PRE, 'w').write('\n'.join(L) + '\n')
    r = subprocess.run([V, 'build/saves_%s.txt' % PRE], capture_output=True, text=True); o = (r.stdout + r.stderr).split('\n'); P = {}; W = []
    for l in o:
        if l.startswith('  '): W.append(l.strip())
        elif not l.startswith('SD card') and ': ' in l and len(l.split(':')[0].split()) == 2 and len(l.split(':')[0].split()[1]) == 4: P.setdefault(l.split()[0], []).append([int(x, 16) for x in l.split(':')[1].split()])
        if 'CRASH' in l or 'Unhandled' in l: P['crash'] = [[l]]
    return P, W
TRIAL = ['peek pilot', 'tap , 6', 'frames 20', 'tap , 6', 'frames 30', 'tap RETURN 6', 'frames 60', 'tap , 6', 'frames 40', 'tap RETURN 6', 'frames 80', 'peek ghtime 2', 'tap RETURN 6', 'frames 500', 'down Q', 'frames 100', 'poke pdist $00', 'poke pdist+1 $0A', 'frames 60', 'poke pdist $30', 'poke pdist+1 7', 'frames 900']
QUIT = ['up Q', 'tap R 6', 'frames 150', 'tap , 6', 'frames 10', 'tap RETURN 6', 'frames 20', 'tap RETURN 6', 'frames 20', 'tap M 6', 'frames 20', 'tap RETURN 6', 'frames 350', 'peek saveok', 'peek ghdirty', 'peek newrec', 'peek ghtime 2', 'peek recs 80', 'peek initials 3']
def case(name, what, ok, P, W, d, changed):
    global bad
    same = all(digest(d + '/' + f) == digest('release/' + f) for f in DAT + ['VMAX.VZ']); extra = sorted(os.listdir(d))
    good = ok and same and 'crash' not in P and all('VMAXREC.DAT sector' in w and int(w.split('sector ')[1].split()[0]) < 16 for w in W)
    bad += not good; print('%-4s %-42s writes: %s; other files untouched: %s; %s' % ('ok' if good else 'BAD', name, ', '.join(w.replace('VMAXREC.DAT ', '') for w in W) or 'none', same, what))
rd = lambda d: open(d + '/VMAXREC.DAT', 'rb').read()
for nm, setup in (('SDHC', ()), ('standard-capacity card', ('sdtype sc',)), ('slow writer, second read loop', ('sdwbusy 900000', 'sdspi 15')), ('well-used card', ('sdfrag 1',)) , ('VZ200', ('machine vz200', 'banks200'))):
    if nm not in {'p': ('SDHC', 'standard-capacity card'), 'q': ('slow writer, second read loop',), 'r': ('well-used card', 'VZ200'), 's': ('SDHC',), 't': (), 'u': ()}[PRE]: continue
    if nm == 'well-used card': setup = ('sdfrag 80',)
    d = card('a', new); P, W = run(d, setup, TRIAL + ['frames 1500'] * ('slow' in nm) + QUIT); t = P['ghtime'][-1]; r = P['recs'][0]
    P2, W2 = run(d, setup, TRIAL[:12] + ['peek recs 80', 'peek initials 3'])
    case(nm, 'ghost, records and pilot back after power off: %s' % (P2['ghtime'][0] == t and P2['recs'][0] == r and P2['pilot'][0] == [1]), P['saveok'] == [[1]] and P['ghdirty'] == [[0]] and t != [255, 255] and P2['ghtime'][0] == t and P2['recs'][0] == r and P2['initials'] == P['initials'] and P2['pilot'][0] == [1] and len(W) == 2 and not W2 and len(rd(d)) == 8192, P, W, d, 1)
if PRE == 'p':
    good = rd(d)
    P, W = run(d, ('sdwfail 2',), TRIAL + ['poke ghtime $FF', 'poke ghtime+1 $FF', 'frames 300', 'peek lap', 'frames 1'] + ['poke pdist $00', 'poke pdist+1 $0A', 'frames 40'] + QUIT); case('two writes refused, then accepted', 'saved on a retry: %s' % (P['ghdirty'] == [[0]]), P['ghdirty'] == [[0]], P, W, d, 1)
    d = card('a', new); P, W = run(d, ('sdwfail 99',), TRIAL + QUIT); case('card refuses every write', 'file unchanged: %s, ghost kept in memory: %s' % (rd(d) == new, P['ghtime'][-1] != [255, 255]), rd(d) == new and P['ghdirty'] == [[1]], P, W, d, 0)
if PRE == 't':
    d = card('b', None); P, W = run(d, (), TRIAL + QUIT); case('no save file', 'plays on: %s' % (P['saveok'] == [[0]]), not W and P['saveok'] == [[0]] and P['ghtime'][-1] != [255, 255], P, W, d, 0)
    junk = bytes((i * 7 + i // 256) & 255 for i in range(8192)); d = card('a', junk); P, W = run(d, (), TRIAL + QUIT); case('another file with that name', 'file unchanged: %s' % (rd(d) == junk), not W and rd(d) == junk, P, W, d, 0)
    short = new[:1024]; d = card('a', short); P, W = run(d, (), TRIAL + QUIT); case('save file cut short', 'file unchanged: %s' % (rd(d) == short), not W and rd(d) == short, P, W, d, 0)
if PRE == 's':
    good = rd(d)
    # the newer copy of the records half written
    torn = bytearray(good); newer = max((0, 1), key=lambda s: good[s * 512 + 8]); torn[newer * 512 + 30:newer * 512 + 512] = bytes(482); d = card('a', bytes(torn)); P, W = run(d, (), ['peek recs 80', 'peek saveok']); case('power lost during the last save', 'goes back to the copy before: %s' % (P['recs'][0] == list(good[(1 - newer) * 512 + 10:(1 - newer) * 512 + 90])), P['recs'][0] == list(good[(1 - newer) * 512 + 10:(1 - newer) * 512 + 90]) and P['saveok'] == [[1]], P, W, d, 0)
    torn = bytearray(good); torn[2 * 512 + 40] ^= 1; d = card('a', bytes(torn)); P, W = run(d, (), TRIAL[:12]); case('a damaged ghost', 'ignored: %s' % (P['ghtime'][0] == [255, 255]), P['ghtime'][0] == [255, 255], P, W, d, 0)
if PRE == 'q':
    # the place it would write to changes while playing: another card
    for nm, n in (('card swapped (a film there)', -3000), ('card swapped (the FAT there)', -38000)):
        d = card('a', new); P, W = run(d, (), ['peek savelba 4']); at = P['savelba'][0]; at = at[0] | at[1] << 8; x = max(33, at + n)
        P, W = run(d, (), TRIAL + ['poke savelba %d' % (x & 255), 'poke savelba+1 %d' % (x >> 8)] + QUIT); case(nm, 'refuses: %s' % (P['saveok'] == [[0]]), not W and P['saveok'] == [[0]] and rd(d) == new, P, W, d, 0)
if PRE == 'u':
    # the last two tracks keep their ghosts in one sector
    def trial(back, at, again): return TRIAL[:11] + ['tap M 6', 'frames 40'] * back + ['frames 60', 'peek track', *TRIAL[12:16], 'poke pdist %d' % (at & 255), 'poke pdist+1 %d' % (at >> 8), 'frames 60', 'poke pdist $30', 'poke pdist+1 %d' % again, 'frames 900']
    d = card('a', new); A, W = run(d, (), trial(1, 2160, 5) + QUIT); B, W2 = run(d, (), trial(2, 1760, 4) + QUIT)
    look = lambda n: TRIAL[:11] + ['tap M 6', 'frames 50'] * n + ['frames 60', 'peek track', 'peek ghtime 2', 'peek ghbuf 2', 'frames 1']
    a, w3 = run(d, (), look(1)); b, w4 = run(d, (), look(2)); r = rd(d)
    print('     ', A['track'], A['ghtime'][-1], B['track'], B['ghtime'][-1], '->', a['track'], a['ghtime'], b['track'], b['ghtime'], W, W2)
    case('two short tracks share a sector', 'both ghosts back: %s' % (a['ghtime'][0] == A['ghtime'][-1] and b['ghtime'][0] == B['ghtime'][-1]), A['track'] == [[14]] and B['track'] == [[13]] and a['ghtime'][0] == A['ghtime'][-1] != [255, 255] and b['ghtime'][0] == B['ghtime'][-1] != [255, 255] and a['ghtime'] != b['ghtime'] and len(r) == 8192, B, W + W2, d, 1)
    n = max((0, 1), key=lambda s: r[s * 512 + 8]); case('records of tracks 14 and 15', 'both kept', r[n * 512 + 96:n * 512 + 100] == b'VMX2' and r[n * 512 + 150:n * 512 + 152] != b'\xff\xff' and r[n * 512 + 160:n * 512 + 162] != b'\xff\xff', B, [], d, 0)
print('FAILED: %d' % bad if bad else 'all good')
