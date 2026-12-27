"""Where the sound goes: O at the title, the three pages and what each plays, really out of the speaker or the tape socket and nowhere else; the game and the films likewise; that it is
remembered in the saved game, also in one written by 1.1.   py tests/output.py [part ...]"""
import sys, os, re, wave, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bot, menus
from concurrent.futures import ThreadPoolExecutor
ok = menus.ok; O = {l.split()[1]: int(l.split()[0], 16) for l in open('build/ov_sound.sym') if len(l.split()) == 2}; NAME = ('speaker', 'cassette', 'both')
SPK, TAP = 0x21, 0x06; W = re.compile(r'write 68\w\w=(\w\w)'); ROOM = lambda z: 'reached' in z('until controls 100') and bytes(z.peek('$E000', 6)) == open('build/ov_sound.bin', 'rb').read()[:6]
def busy(z, f):
    """which bits of the latch move, from now on, in f fields"""
    z('watch 0x6800 0x6FFF'); o = z('frames %d' % f); z('watch off'); v = [int(a, 16) for a in W.findall(o)]; m = 0
    for a, b in zip(v, v[1:]): m |= a ^ b
    return m, len(v)
right = lambda m, k: bool(m & SPK) == (k != 1) and bool(m & TAP) == (k != 0)
def rms(f): w = wave.open(f); x = np.frombuffer(w.readframes(-1), np.int16).astype(float)[::w.getnchannels()]; n = len(x); return x[n // 5:], w.getframerate()      # (a recorder settles first)
def pitch(x, sr): X = abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)))); return np.fft.rfftfreq(len(x), 1 / sr)[int(np.argmax(X))]
def page(k):
    """one setting: its page, its four tests, a film and the game with it"""
    r = []; z = bot.VZ(); z.title(); z('tap O 5'); z('frames 60'); r.append(ok(ROOM(z), 'O at the title: the page')); [z.tap('R', 4, 30) for _ in range(k)]; r.append(ok(z.peek('sndout')[0] == k, NAME[k])); z.shot('o_page%d' % k)
    for row, (nm, f) in enumerate((('one long tone', 120), ('eight notes', 130), ('noises', 90))):
        r.append(ok(z.peek('sndrow')[0] == row, 'row %d' % row)); q = 'build/t/o_%d_%d' % (k, row); z('wav %s.wav' % q); z('taperec mean %s_t.wav' % q); z('down S'); z('frames 2'); z('up S'); z('frames 4'); m, n = busy(z, f - 6); z('taperecend'); z('wavend'); x, sr = rms(q + '.wav'); y, st = rms(q + '_t.wav'); a, b = x.std(), y.std()
        r.append(ok(right(m, k) and (a > 200) == (k != 1) and (b > 200) == (k != 0), '%s: bits %02X, %d writes; speaker %.0f, tape socket %.0f' % (nm, m, n, a, b)))
        if row == 0: v, s = (y, st) if k == 1 else (x, sr); p = pitch(v[:s], s); r.append(ok(abs(p - 440) < 5, 'at %.0f Hz' % p))
        z('until controls 200'); z('frames 80'); z.tap('D', 4, 8)
    q = 'build/t/o_%d_3' % k; z.tap('F', 4, 40); r.append(ok('reached' in z('until $%X 200' % bot.SHOW['asked_']) and z.show('rkind')[0] == 0, 'the orchestra')); z('frames 200'); z.shot('o_orch%d' % k); z('wav %s.wav' % q); z('taperec mean %s_t.wav' % q); z('frames 250'); z('taperecend'); z('wavend'); m, n = busy(z, 5); x, _ = rms(q + '.wav'); y, _ = rms(q + '_t.wav')
    r.append(ok(right(m, k) and (x.std() > 200) == (k != 1) and (y.std() > 200) == (k != 0), 'bits %02X; speaker %.0f, tape socket %.0f' % (m, x.std(), y.std())))
    if k: import speaker as S; z('listen cassette'); z('wav %s_l.wav' % q); z('frames 250'); z('wavend'); z('listen speaker'); y, fs = rms(q + '_l.wav'); e = S.edge(y - y.mean(), fs); r.append(ok(e.max() < -9, 'out of the tape socket as a VZ300 has it (bit 2 alone), over 4 kHz: %.1f dB' % e.max()))
    z.tap('F', 6, 60); r.append(ok(ROOM(z) and z.peek('sndout')[0] == k, 'a key: the page again')); z('tap E 5'); z('frames 60'); r.append(ok('reached' in z('until $%X 200' % bot.SHOW['asked_']) and z.show('rmsg')[0] == 0, 'E: the title')); m, _ = busy(z, 5); r.append(ok(right(m, k), 'the title: bits %02X' % m))
    z('poke saved 0'); z.tap('F', 6, 70); z.tap('F', 6, 120); z.tap('F', 6, 60); z.tap('F', 6, 60); m, n = busy(z, 200); r.append(ok(right(m, k) and z.peek('hlife')[0] > 0, 'the tune in the game: bits %02X, %d writes' % (m, n))); z('watch 0x6800 0x6FFF'); o = ''; [o := o + (z.step('F', 4), z('frames 20'))[1] for _ in range(4)]; z('watch off'); v = [int(a, 16) for a in W.findall(o)]; m = 0
    for a, b in zip(v, v[1:]): m |= a ^ b
    r.append(ok(right(m, k), 'her sabre: bits %02X' % m)); r.append(ok(z.peek('errors')[0] == 0, 'errors %d' % z.peek('errors')[0])); z.p.kill(); return r
def kept():
    r = []; d = menus.card(5); z = menus.on(d); z.begin(); z.put(240, 120); z('poke wax 77'); z.put(700, 176); z.goto(736); z('frames 60'); menus.off(z); f = d + '/TENEBRAE.DAT'; at = menus.SAVES * 512
    n = 10 + bot.SYM['svout'] - bot.SYM['sv0']; b = open(f, 'rb').read(); r.append(ok(any(b[at + 512 * i + n] == 0 for i in (0, 1)), 'a game as 1.1 writes it (the byte is 0)'))
    z = menus.on_title(d); r.append(ok(z.peek('sndout')[0] == 0 and z.peek('saved')[0] == 1, 'it finds it: the speaker')); z('tap O 5'); z('frames 60'); z.tap('L', 4, 30); z.tap('L', 4, 30); r.append(ok(z.peek('sndout')[0] == 1, 'to the left: both, the tape socket')); z('tap E 5'); z('frames 90'); menus.off(z)
    z = menus.on_title(d); m, _ = busy(z, 5); r.append(ok(z.peek('sndout')[0] == 1 and right(m, 1), 'switched off and on: still the tape socket, bits %02X' % m)); z.tap('F', 6, 100); r.append(ok(z.word('wax') == 77 and z.peek('hlife')[0] > 0 and z.peek('sndout')[0] == 1, 'and the game goes on: wax %d' % z.word('wax'))); z.goto(690); z('frames 20'); z.goto(736); z('frames 60'); menus.off(z)
    z = menus.on_title(d); r.append(ok(z.peek('sndout')[0] == 1, 'a coffin keeps it, too')); r.append(ok(z.peek('errors')[0] == 0, 'errors %d' % z.peek('errors')[0])); z.p.kill(); return r
PARTS = {'speaker': lambda: page(0), 'cassette': lambda: page(1), 'both': lambda: page(2), 'kept': kept}
def run(n):
    try: return n, PARTS[n]()
    except BaseException: import traceback; return n, ['WRONG  ' + traceback.format_exc()[-600:]]
if __name__ == '__main__':
    sys.path.insert(0, 'tools')
    with ThreadPoolExecutor(4) as p:
        for n, r in p.map(run, sys.argv[1:] or PARTS): print('== ' + n); print('\n'.join(r), flush=True)
