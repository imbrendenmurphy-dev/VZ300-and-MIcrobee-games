#!/usr/bin/env python3
"""INTERNATIONAL FISTICUFFS! automated checks, in the shared emulator (../VZonPC/vzemu.exe).

  py tests/run.py            everything, four at a time (about a minute)
  py tests/run.py cards      only the checks whose name contains "cards"
  py tests/run.py --levels   how often a button-masher wins rounds at each level (a table; --levels 1: only Normal, half a minute)
  py tests/run.py --balance  CPU against CPU, every pair, at HARD (a table, not a pass or fail)
"""
import os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE)
EMU = os.path.join('..', 'VZonPC', 'vzemu.exe'); OUT = os.path.join('build', 'test'); os.makedirs(OUT, exist_ok=True)
SYM = {l.split()[1]: int(l.split()[0], 16) for l in open('build/FISTICUF.sym') if len(l.split()) > 1}
P1, P2 = SYM['p1'], SYM['p2']
X, FACE, ST, HP, WINS, CPU, COMBO = 1, 4, 5, 8, 19, 20, 62
BOOT = ['joyif split', 'sd build/sd', 'sym build/FISTICUF.sym', 'quiet', 'crash', 'vz build/sd/FISTICUF.VZ']
FILM = ['frames 100', 'tap J1FIRE 6', 'frames 70']                      # skip the film


def pk(tag, a, n=1): return ['print @%s' % tag, 'peek $%X %d' % (a, n)]
def poke(a, v): return ['poke $%X $%X' % (a, v)]
def wait(name, v, n=900): return ['untilmem $%X $%X %d' % (SYM[name] if isinstance(name, str) else name, v, n)]


def run(name, lines, pre=()):
    fn = os.path.join(OUT, name + '.txt'); open(fn, 'w').write('\n'.join(list(pre) + lines) + '\n')
    r = subprocess.run([EMU, fn], capture_output=True, text=True); o = r.stdout + r.stderr
    open(os.path.join(OUT, name + '.log'), 'w').write(o); v = {}; tag = None
    for l in o.splitlines():
        m = re.search(r'@(\w+)', l)
        if m: tag = m[1]; continue
        if tag:
            q = re.findall(r'\b[0-9A-Fa-f]{2}\b', l.split(':', 1)[-1])
            if q: v[tag] = [int(h, 16) for h in q]; tag = None
    return r.returncode, v, o


# from the title to the first bell of a one-player fight, the other fighter standing still
def to_fight(two=False, right=0):
    s = ['tap J1DOWN 4', 'frames 10'] if two else []
    s += ['tap J1FIRE 4', 'frames 90'] + ['tap J1RIGHT 4', 'frames 20'] * right + ['tap J1FIRE 4', 'frames 90']
    s += ['tap J1RIGHT 4', 'frames 20', 'tap J1FIRE 4'] if two else ['tap J1FIRE 6', 'frames 30', 'tap J1FIRE 6']
    return s + wait('ov_cur', 1, 1200) + wait(P1 + ST, 11) + wait(P1 + ST, 0, 1200)
def still(): return poke(P2 + CPU, 0)
def close(d=0x34):                                                       # nose to nose in the middle of the street
    x = 0x1A0; return poke(P1 + X, x & 255) + poke(P1 + X + 1, x >> 8) + poke(P2 + X, (x + d) & 255) + poke(P2 + X + 1, (x + d) >> 8)


# ---------------------------------------------------------------- the checks: each returns [(what, ok, detail)]
CARDS = {'plain': [], 'big': ['sdspc 32', 'sdpart 8192', 'sdfileat 1835008 FIST'], 'standard': ['sdtype sc'], 'fat16': ['sdfat 16', 'sdtype sc'],
         'slow': ['sdlat 6000 500', 'sdspi 13'], 'slower': ['sdlat 40000 3000'], 'pieces': ['sdfrag 3'], 'f304': ['fieldt 70500'], 'f313': ['fieldt 71364']}


def t_card(k):
    o = BOOT[:1] + CARDS[k] + BOOT[1:]
    s = (FILM if k != 'pieces' else ['frames 120']) + ['screen %s/card_%s.png' % (OUT, k)] + pk('ov0', SYM['ov_cur']) + to_fight() + pk('st', P1 + ST) + pk('ov', SYM['ov_cur']) + pk('hp', P1 + HP) + ['frames 200', 'screen %s/card_%s_f.png' % (OUT, k)]
    rc, v, _ = run('card_' + k, s, o)
    return [('card: ' + k, rc == 0 and v.get('ov0') == [0] and v.get('ov') == [1] and v.get('st') == [0], '%s rc %d' % (v, rc))]


def t_missing():
    d = tempfile.mkdtemp(dir=OUT); shutil.copy('build/sd/FISTICUF.VZ', d)
    rc, v, o = run('missing', ['frames 100', 'text'], ['joyif split', 'sd ' + d.replace('\\', '/'), 'vz %s/FISTICUF.VZ' % d.replace('\\', '/')]); shutil.rmtree(d)
    return [('no FISTDATA.DAT: says so', 'NO FISTDATA' in o, '')]


def t_moves():
    a = FILM + to_fight() + still() + ['frames 10']
    a += close() + ['down J1RIGHT', 'frames 3', 'tap J1ARM 3', 'frames 8'] + pk('t1', P1 + ST) + ['frames 50'] + pk('h1', P2 + HP) + ['up J1RIGHT', 'frames 100']
    a += poke(P2 + HP, 96) + close() + ['down J1LEFT', 'frames 3', 'tap J1ARM 3', 'frames 8'] + pk('t2', P1 + ST) + ['frames 50', 'up J1LEFT', 'frames 60'] + pk('h2', P2 + HP) + pk('x1', P1 + X, 2) + pk('x2', P2 + X, 2) + ['frames 60']
    # a combo: two jabs, the second before the first one's stun is over
    a += poke(P2 + HP, 96) + close() + ['frames 6'] + ['tap J1FIRE 3', 'frames 9'] * 5 + pk('co', SYM['co_buf'], 9) + pk('h3', P2 + HP)
    rc, v, _ = run('moves', a, BOOT)
    x1, x2 = [v[k][0] + 256 * v[k][1] for k in ('x1', 'x2')]
    return [('throw: forwards', v['t1'] == [17] and v['h1'][0] == 96 - 13, str((v['t1'], v['h1']))), ('throw: over the shoulder', v['t2'] == [17] and v['h2'][0] == 83 and x2 < x1, str((v['t2'], v['h2'], x1, x2))),
            ('combo is called', b'HITS' in bytes(v['co']), '%s, strength %d' % (bytes(v['co']), v['h3'][0])), ('moves: no crash', rc == 0, '')]


def t_ko():
    a = FILM + to_fight() + still() + ['frames 10'] + close() + poke(P2 + HP, 1) + pk('pal0', SYM['latch']) + ['wav %s/ko.wav' % OUT, 'tap J1FIRE 3', 'frames 20'] + pk('st', P2 + ST) + ['frames 60', 'screen %s/ko.png' % OUT] + wait(P1 + ST, 10, 300) + ['frames 90', 'screen %s/perfect.png' % OUT] + pk('w', P1 + WINS) + pk('pal', SYM['latch']) + ['frames 60', 'wavend']
    rc, v, _ = run('ko', a, BOOT)
    q = clips(OUT + '/ko.wav', 'KO', 'PERFECT', 'DRAW')
    return [('knock-out, and a perfect round', rc == 0 and v['st'] == [9] and v['w'] == [1], str(v)), ('the palette comes back after the flash', (v['pal'][0] ^ v['pal0'][0]) & 0x10 == 0, str((v['pal0'], v['pal']))), ('announcer: K.O. and PERFECT, not DRAW', min(q['KO'], q['PERFECT']) > .8 > q['DRAW'], str(q))]


def t_finisher():
    # one round up, a last jab leaves them dizzy; down, forward, A+B
    a = FILM + to_fight() + still() + end_round(1) + next_round() + still() + ['frames 10'] + close() + poke(P2 + HP, 1) + ['tap J1FIRE 3', 'frames 4'] + wait(SYM['fin_msg'], 1, 60) + ['frames 6', 'down J1DOWN', 'frames 8'] + pk('dz', P2 + ST) + ['screen %s/fin1.png' % OUT]
    a += ['up J1DOWN', 'frames 5', 'tap J1RIGHT 5', 'frames 3', 'down J1FIRE', 'down J1ARM', 'frames 4', 'up J1FIRE', 'up J1ARM', 'frames 8'] + pk('fin', P1 + ST) + ['frames 60', 'screen %s/fin2.png' % OUT, 'frames 60', 'screen %s/fin3.png' % OUT] + wait('ov_cur', 0, 900) + ['frames 200', 'screen %s/fin4.png' % OUT]
    rc, v, _ = run('finisher', a, BOOT)
    return [('finisher: dizzy, then the move', rc == 0 and v['dz'] == [SYM['ST_DIZZY']] and v['fin'] == [SYM['ST_FIN']], str(v))]


def clips(wav, *names):
    r = subprocess.run([sys.executable, 'tools/checkvoice.py', wav] + list(names), capture_output=True, text=True).stdout
    return {l.split()[0]: float(l.split()[1]) for l in r.splitlines()}


def t_film(gap):
    # the whole film on a card that waits between sectors: no black borders (the 6847 in text mode as a field ends:
    # BPM saw it on the real machine, 22 Dec 2026), and then the title screen says the name
    from PIL import Image
    n = 0; a = ['frames 100']; f = OUT + '/film%d_' % gap
    for i in range(40): a += ['frames %d' % (1 if i % 4 else 21), 'screen %s%d.png 1 border' % (f, i)]
    a += wait('film_all', 0xFF, 2500) + ['wav %sv.wav' % f, 'frames 160', 'wavend'] + pk('ov', SYM['ov_cur'])
    rc, v, _ = run('film%d' % gap, a, BOOT[:1] + (['sdlat 6000 %d' % gap] if gap else []) + BOOT[1:])
    for i in range(40):
        im = Image.open('%s%d.png' % (f, i)).convert('RGB'); n += sum(im.getpixel((160, 5))) < 60 or sum(im.getpixel((160, 237))) < 60
    q = clips(f + 'v.wav', 'TITLE', 'CHAMP')
    return [('film, %d T between sectors: borders stay lit' % gap, rc == 0 and n == 0, '%d black of 40' % n), ('   and then the title is spoken cleanly', q['TITLE'] > .8 > q['CHAMP'], str(q))]


def t_voice(k, opts):
    a = FILM + to_fight()[:-6] + ['wav %s/voice_%s.wav' % (OUT, k), 'frames 700', 'wavend']
    rc, v, _ = run('voice_' + k, a, BOOT[:1] + opts + BOOT[1:]); q = clips('%s/voice_%s.wav' % (OUT, k), 'R1', 'FIGHT', 'N1', 'DRAW')
    return [('voices, %s card' % k, rc == 0 and min(q['R1'], q['FIGHT'], q['N1']) > .8 > q['DRAW'], str(q))]


def t_nojoy(k):
    # no joystick interface: its ports read $FF, the port's own number, noise or zeros.  The film must play to its end and
    # the keyboard must work (BPM's real VZ300 skipped the film, 23 Dec 2026)
    a = wait('film_all', 0xFF, 1400) + pk('film', SYM['film_all']) + ['frames 150', 'tap SPACE 4', 'frames 90', 'tap SPACE 4', 'frames 90', 'tap SPACE 6', 'frames 30', 'tap SPACE 6']
    a += wait('ov_cur', 1, 1200) + wait(P1 + ST, 11) + wait(P1 + ST, 0, 1200) + still() + poke(P2 + X, 0x80) + poke(P2 + X + 1, 2) + ['frames 60'] + pk('rest', SYM['p1_cur']) + pk('x0', P1 + X, 2) + ['down D', 'frames 20', 'up D'] + pk('x1', P1 + X, 2) + ['frames 20', 'tap F 3', 'frames 3'] + pk('hit', P1 + ST)
    rc, v, _ = run('nojoy_' + k, a, ['joyif ' + k] + BOOT[1:])
    x0, x1 = [v[q][0] + 256 * v[q][1] for q in ('x0', 'x1')]
    b = ['frames 300', 'tap SPACE 6', 'frames 90'] + pk('all', SYM['film_all']) + pk('ov', SYM['ov_cur']) + wait('idle_ticks', 40, 300) + pk('idle', SYM['idle_ticks'])
    rc2, w, _ = run('nojoy2_' + k, b, ['joyif ' + k] + BOOT[1:])
    return [('no joystick (%s): the film plays, the keys work' % k, rc == 0 and v['film'] == [255] and v['rest'] == [0] and x1 > x0 and v['hit'] == [SYM['ST_ATK']], str(v)),
            ('   and a key still skips the film', rc2 == 0 and w['all'] == [0] and w['idle'] == [40], str(w))]


def t_dos(k):
    # the machine's real ROM and VZDOS (they belong to VZonPC, and are not in this folder)
    d = tempfile.mkdtemp(dir=OUT)
    for f in ('../VZonPC/roms/VZDOS.VZ', 'build/sd/FISTICUF.VZ', 'build/sd/FISTDATA.DAT'): shutil.copy(f, d)
    # (not cluster 1835008 itself: VZDOS cannot find any file whose cluster number ends in 0000 or 0001 hex)
    big = ['sdspc 32', 'sdpart 8192', 'sdfileat 1835100 FIST'] if k == 'big' else []; c = d.replace('\\', '/')
    a = ['frames 400'] + ['tap J1FIRE 6', 'frames 80', 'screen %s/dos_%s.png' % (OUT, k)] + pk('ov', SYM['ov_cur']) + to_fight() + pk('st', P1 + ST) + pk('ov1', SYM['ov_cur']) + ['dos']
    rc, v, o = run('dos_' + k, a, ['joyif split'] + big + ['sd ' + c, 'rom auto', 'sym build/FISTICUF.sym', 'frames 300', 'vz %s/FISTICUF.VZ' % c]); shutil.rmtree(d)
    return [('real VZDOS: ' + k, 'real VZDOS' in o and v['ov'] == [0] and v['ov1'] == [1] and v['st'] == [0], str(v))]


def t_escape():
    # player 2 presses B as they are taken hold of
    a = FILM + to_fight(two=True) + ['frames 10'] + close() + ['down J1RIGHT', 'frames 3', 'tap J1ARM 3', 'frames 2'] + pk('s', P2 + ST) + ['tap J2ARM 4', 'up J1RIGHT', 'frames 50'] + pk('h', P2 + HP) + pk('s2', P2 + ST)
    rc, v, _ = run('escape', a, BOOT)
    return [('throw: escaped with B', rc == 0 and v['s'] == [18] and v['h'][0] == 96, str(v))]


def end_round(win):                                                       # time up with one side ahead
    a, b = (P1, P2) if win == 1 else (P2, P1)
    return poke(a + HP, 0x60) + poke(b + HP, 0x20) + poke(SYM['round_time'], 1)
def next_round(): return wait(P1 + ST, 11, 600) + wait(P1 + ST, 0, 600)


def t_tour():
    a = FILM + to_fight(); shots = []
    for n in range(8):
        a += pk('pos%d' % n, SYM['tour_pos']) + pk('who%d' % n, SYM['sel_p2']) + still()
        if n == 2: a += end_round(2) + next_round() + still() + end_round(2) + wait('ov_cur', 0, 900) + ['frames 200', 'tap J1FIRE 8', 'frames 60'] + pk('sc_lost', SYM['score'], 2) + ['tap J1FIRE 6'] + wait('ov_cur', 1, 1500) + wait(P1 + ST, 11) + wait(P1 + ST, 0, 1200) + pk('again', SYM['tour_pos']) + still()
        a += end_round(1) + next_round() + still() + end_round(1) + wait('ov_cur', 0, 900) + ['frames 260', 'tap J1FIRE 8', 'frames 140', 'tap J1FIRE 8', 'frames 60'] + pk('sc%d' % n, SYM['score'], 2)
        if n < 7: a += ['tap J1FIRE 6', 'frames 40', 'tap J1FIRE 6', 'frames 40', 'tap J1FIRE 6'] + wait('ov_cur', 1, 1500) + wait(P1 + ST, 11) + wait(P1 + ST, 0, 1200)
    a += ['frames 500', 'screen %s/ending1.png' % OUT, 'frames 700', 'screen %s/ending2.png' % OUT, 'frames 1000', 'screen %s/ending3.png' % OUT, 'frames 700', 'screen %s/ending4.png' % OUT] + pk('hi', SYM['hiscore'], 2)
    rc, v, _ = run('tour', a, BOOT)
    sc = [v['sc%d' % n][0] * 256 + v['sc%d' % n][1] for n in range(8)]
    return [('tour: eight fights, all different, the ringmaster last', [v['pos%d' % n][0] for n in range(8)] == list(range(8)) and [v['who%d' % n][0] for n in range(8)] == list(range(1, 9)), str([v['who%d' % n][0] for n in range(8)])),
            ('tour: a lost fight is fought again', v['again'] == [2], ''), ('tour: its points go back', v['sc_lost'] == v['sc1'], str((v['sc_lost'], v['sc1']))),
            ('tour: the score climbs to a new best', sc == sorted(sc) and sc[0] > 0 and v['hi'] == v['sc7'], ' '.join('%04X00' % q for q in sc)), ('tour: no crash', rc == 0, '')]


def t_versus():
    a = FILM + to_fight(two=True) + pk('cpu', P2 + CPU) + ['tap J2LEFT 20', 'tap J2FIRE 4', 'frames 100'] + end_round(2) + next_round() + end_round(2) + wait('ov_cur', 0, 900) + ['frames 400', 'screen %s/versus.png' % OUT] + pk('res', SYM['match_res']) + ['tap J1FIRE 8', 'frames 30', 'tap J1FIRE 8'] + wait('ov_cur', 1, 1500) + pk('ov', SYM['ov_cur'])
    rc, v, _ = run('versus', a, BOOT); return [('two players, and a rematch', rc == 0 and v['cpu'] == [0] and v['res'] == [1] and v['ov'] == [1], str(v))]


def t_keys():
    # the controls picture: from the menu (on to the test, and back), and in the attract loop; then a lost fight: KICK (key G) is the way out
    three = ['tap S 4', 'frames 10'] * 3
    a = FILM + three + ['tap F 4', 'frames 60', 'screen %s/keys_menu.png' % OUT] + pk('c0', SYM['ct_on']) + ['tap F 4', 'frames 40', 'screen %s/keys_test.png' % OUT] + pk('c1', SYM['ct_on']) + ['tap RETURN 4', 'frames 90'] + pk('c2', SYM['ct_on'])
    a += three + ['tap F 4', 'frames 60', 'tap G 4', 'frames 90'] + pk('back', SYM['menu_pos'])
    a += poke(SYM['idle_ticks'], 0x20) + poke(SYM['idle_ticks'] + 1, 1) + ['until $%X 300' % SYM['att_keys'], 'frames 60', 'snowreset', 'frames 100', 'print snow controls', 'snow', 'screen %s/keys_attract.png' % OUT, 'tap SPACE 4', 'frames 100'] + pk('dm', SYM['demo_on']) + poke(SYM['idle_ticks'], 0) + wait('idle_ticks', 40, 300) + pk('idle', SYM['idle_ticks'])
    rc, v, o1 = run('keys', a, BOOT)
    b = FILM + to_fight() + still() + end_round(2) + next_round() + still() + end_round(2) + wait('ov_cur', 0, 900) + ['snowreset', 'frames 200', 'tap F 8', 'frames 60', 'print snow result', 'snow', 'screen %s/keys_lost.png' % OUT, 'tap G 6', 'frames 100', 'screen %s/keys_title.png' % OUT] + poke(SYM['idle_ticks'], 0) + wait('idle_ticks', 40, 300) + pk('idle', SYM['idle_ticks'])
    rc2, w, o2 = run('keys2', b, BOOT)
    return [('controls: from the menu, and on to the test', rc == 0 and v['c0'] == [0] and v['c1'] == [1] and v['c2'] == [0] and v['back'] == [0], str(v)), ('controls: in the attract loop, a key goes back', v['dm'] == [0] and v['idle'] == [40], ''),
            ('no snow on the controls and result screens', 'snow: 0 ' in o1 and 'snow: 0 ' in o2, ''),
            ('a lost fight: KICK goes to the menu', rc2 == 0 and w['idle'] == [40], str(w))]


def t_pause():
    # the pause words in front of the fighters: the banner is the same picture with them hidden.  Then RETURN goes on
    from PIL import Image
    f = OUT + '/pause%d.png'; a = FILM + to_fight() + still() + ['frames 10'] + close() + ['frames 4', 'down W', 'frames 22', 'tap RETURN 4', 'up W', 'frames 20', 'screen %s 1' % (f % 0)]
    a += poke(P1 + SYM['F_HIDE'], 1) + poke(P2 + SYM['F_HIDE'], 1) + ['frames 20', 'screen %s 1' % (f % 1)] + poke(P1 + SYM['F_HIDE'], 0) + poke(P2 + SYM['F_HIDE'], 0) + ['frames 10'] + pk('t0', SYM['tcount']) + ['tap RETURN 4', 'frames 80', 'screen %s 1' % (f % 2)] + pk('t1', SYM['tcount']) + pk('m', SYM['msg_on'])
    a += ['tap RETURN 4', 'frames 20', 'tap Q 4'] + wait('ov_cur', 0, 300) + pk('ov', SYM['ov_cur'])
    rc, v, _ = run('pause', a, BOOT); p, q = [Image.open(f % i).convert('RGB') for i in (0, 1)]; h = p.height / 64; b = (0, int(16 * h), p.width, int(37 * h))
    return [('pause: the words are in front of the fighters', p.crop(b).tobytes() == q.crop(b).tobytes() and p.tobytes() != q.tobytes(), ''), ('pause: RETURN goes on, Q quits', rc == 0 and v['m'] == [0] and v['t0'] != v['t1'] and v['ov'] == [0], str(v))]


def t_first():
    # the first demonstration after power-on, from every starting point the random numbers can have (boot.asm: $A500 + R):
    # not always the same, but always two different fighters in a green, yellow, blue and red arena.  Later ones may be anywhere
    a = FILM + ['frames 60'] + poke(SYM['idle_ticks'], 0x20) + poke(SYM['idle_ticks'] + 1, 1) + ['until $%X 300' % SYM['att_keys'], 'frames 440', 'snap s']
    for k in range(128): a += ['restore s'] + poke(SYM['seed'], k) + poke(SYM['seed'] + 1, 0xA5) + ['until $%X 200' % SYM['fight_it']] + pk('a%d' % k, SYM['sel_p1']) + pk('b%d' % k, SYM['sel_p2']) + pk('d%d' % k, SYM['demo_on'])
    rc, v, _ = run('first', a, BOOT); r = [(v['a%d' % k][0], v['b%d' % k][0]) for k in range(128)]
    return [('first demo fight: varies, always a main-colour arena', rc == 0 and all(v['d%d' % k] == [1] for k in range(128)) and all(p != q and q in (0, 1, 4, 5) for p, q in r) and len(set(r)) > 14, '%d different fights' % len(set(r)))]


def t_attract():
    a = ['frames 1150'] + pk('film', SYM['att_n']) + wait('demo_on', 1, 1300) + pk('demo', SYM['demo_on']) + wait('ov_cur', 1, 900)
    for i in range(5): a += ['frames 300'] + pk('d%d' % i, SYM['demo_on']) + pk('s%d' % i, SYM['slow_ticks'], 2) + pk('t%d' % i, SYM['round_time']) + pk('q%d' % i, P1 + ST)
    a += wait('demo_on', 0, 12000) + ['frames 150', 'screen %s/film_again.png' % OUT] + pk('st', SYM['stage_cur'])
    rc, v, _ = run('attract', a, BOOT); worst = 0
    for i in range(5):
        if v['d%d' % i] != [1]: break
        el = (60 - v['t%d' % i][0]) * 25
        if el > 200: worst = max(worst, (v['s%d' % i][0] + 256 * v['s%d' % i][1]) / el)
    return [('attract: film, title, demo, film again', rc == 0 and v['demo'] == [1] and v['st'] == [255], str((v['demo'], v['st']))), ('speed: late ticks under 5%', worst < .05, '%.1f%%' % (100 * worst))]


def t_soak(seed):
    a = FILM + to_fight(right=seed % 8, two=seed % 2 == 1) + ['rand 7000 %d J1UP,J1DOWN,J1LEFT,J1RIGHT,J1FIRE,J1ARM,J2UP,J2DOWN,J2LEFT,J2RIGHT,J2FIRE,J2ARM' % seed] + pk('ov', SYM['ov_cur'])
    rc, v, o = run('soak%d' % seed, a, BOOT); return [('random fingers, seed %d' % seed, rc == 0 and v.get('ov') in ([0], [1]), '')]


def levels():
    """how hard it is for somebody just hitting buttons: rounds won and lost against everybody, at each level"""
    def one(q):
        lv, sd = q; a = FILM + poke(SYM['opt_diff'], lv) + to_fight(right=sd % 8)
        a += ['rand 250 %d J1RIGHT,J1LEFT,J1DOWN,J1FIRE,J1ARM' % sd]
        for i in range(26): a += pk('a%d' % i, P1 + WINS) + pk('b%d' % i, P2 + WINS) + ['rand 250 %d J1RIGHT,J1LEFT,J1DOWN,J1FIRE,J1ARM' % (sd * 100 + i)]
        rc, v, _ = run('lev_%d_%d' % q, a, BOOT)
        best = (0, 0)
        for i in range(26):
            w = (v['a%d' % i][0], v['b%d' % i][0]); best = max(best, w, key=sum)
            if 2 in w: break
        return lv, best
    t = [[0, 0] for _ in range(3)]; want = [int(x) for x in sys.argv[1:] if x in '012'] or range(3)
    with ThreadPoolExecutor(6) as ex:
        for lv, (a, b) in ex.map(one, [(l, s) for l in want for s in range(1, 13)]): t[lv][0] += a; t[lv][1] += b
    for n, (a, b) in zip(('EASY', 'NORMAL', 'HARD'), t): a + b and print('%-7s rounds won %2d lost %2d  %3d%%' % (n, a, b, 100 * a / max(1, a + b)))


def balance():
    names = 'FLICK DUSTY NIKOS HANA AMUN SIGRUN LUPE RAVI SABLE'.split()
    def one(p):
        i, j = p; a = FILM + poke(SYM['idle_ticks'], 0xF0) + poke(SYM['idle_ticks'] + 1, 1) + ['until $%X 900' % SYM['fight_it']] + poke(SYM['sel_p1'], i) + poke(SYM['sel_p2'], j) + poke(SYM['sel_stage'], j) + ['poke $%X $%X' % (SYM['seed'], 17 + i * 9 + j)]
        a += wait('ov_cur', 1) + wait('ov_cur', 0, 14000) + pk('w1', P1 + WINS) + pk('w2', P2 + WINS)
        rc, v, _ = run('bal_%d%d' % p, a, BOOT); return i, j, v.get('w1', [0])[0], v.get('w2', [0])[0], rc
    pairs = [(i, j) for i in range(9) for j in range(9) if i != j]
    half = [p for p in pairs if (p[0] < p[1]) == ((p[0] + p[1]) % 2 == 0)]
    if '--half' in sys.argv: pairs = half
    if '--half2' in sys.argv: pairs = [p for p in pairs if p not in half]
    win = [[0, 0] for _ in range(9)]
    with ThreadPoolExecutor(5) as ex:
        for i, j, a, b, rc in ex.map(one, pairs): win[i][0] += a; win[i][1] += b; win[j][0] += b; win[j][1] += a; rc and print('CRASH', names[i], names[j])
    for n, (a, b) in zip(names, win): print('%-7s rounds won %2d lost %2d  %3d%%' % (n, a, b, 100 * a / max(1, a + b)))


def main():
    if '--balance' in sys.argv: return balance()
    if '--levels' in sys.argv: return levels()
    want = [a for a in sys.argv[1:] if a[0] != '-']
    jobs = [('tour', t_tour, ()), ('attract', t_attract, ()), ('versus', t_versus, ()), ('keys', t_keys, ()), ('pause', t_pause, ()), ('first', t_first, ()), ('moves', t_moves, ()), ('escape', t_escape, ()), ('ko', t_ko, ()), ('finisher', t_finisher, ())] + [('film %d' % g, t_film, (g,)) for g in (0, 500, 2500)] + [('voice ' + k, t_voice, (k, o)) for k, o in (('ideal', []), ('strict', ['sdspi 13', 'sdlat 6000 500']), ('slow', ['sdlat 6000 6000']))] + [ ('dos plain', t_dos, ('plain',)), ('dos big', t_dos, ('big',)), ('missing', t_missing, ())]
    jobs += [('cards ' + k, t_card, (k,)) for k in CARDS] + [('nojoy ' + k, t_nojoy, (k,)) for k in ('off', 'bus', 'noise', 'zeros')] + [('soak %d' % s, t_soak, (s,)) for s in (1, 2, 5, 8)]
    jobs = [j for j in jobs if not want or any(w in j[0] for w in want)]; t = time.time(); bad = 0

    def go(j):
        try: return j[1](*j[2])
        except Exception as e: return [(j[0], False, 'the check itself failed: %r' % e)]
    with ThreadPoolExecutor(4) as ex:
        for rs in ex.map(go, jobs):
            for what, ok, d in rs: print('%-4s %s   %s' % ('ok' if ok else 'FAIL', what, d if (d and (not ok or len(d) < 90)) else '')); bad += not ok
    print('%s   (%.0f s)' % ('ALL OK' if not bad else '%d FAILED' % bad, time.time() - t)); sys.exit(bool(bad))


if __name__ == '__main__': main()
