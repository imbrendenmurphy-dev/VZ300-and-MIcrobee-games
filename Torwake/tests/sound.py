"""Where the sound comes out (src/ov_sound.asm): chosen with the keys, does each test, and the game's own music and effects, sound where it should and nowhere else?  Is it kept on the card?   py tests/sound.py [speaker|cassette|both|keep ...]
Records build/t/f/snd_*.wav; pictures of the screens in build/t/f/snd_*.png"""
import subprocess, sys, os, shutil, wave, numpy as np; from concurrent.futures import ThreadPoolExecutor
SY = {l.split()[1]: int(l.split()[0], 16) for l in open('build/main.sym') if len(l.split()) == 2}; OUT = SY['snd'] + 1; ARM = {l.split()[1]: int(l.split()[0], 16) for l in open('build/film.sym') if len(l.split()) == 2}['arm']; T = 'build/t/f/snd_'; os.makedirs('build/t/f', exist_ok=True)
HEAD = ['sdstrict on', 'sym build/main.sym', 'sdspc 64', 'sdlat 6000 500', 'sdspi 13', 'joyif split', 'crash $7800']; GO = ['until OV_TITLE 3000', 'snowreset', 'until $%X 400' % ARM, 'frames 30', 'tap SPACE 6', 'until OV_TITLE 400', 'frames 60', 'tap S 6', 'frames 60']
MODES = dict(speaker=(0, 0x21), cassette=(1, 0x06), both=(2, 0x27))
def emu(name, c):
    open(T + name + '.txt', 'w').write('\n'.join(c) + '\n'); r = subprocess.run(['../VZonPC/vzemu.exe', T + name + '.txt'], stdout=-1, stderr=-2, text=True).stdout; open(T + name + '.log', 'w').write(r); return r
def loud(f):
    w = wave.open(f); d = np.frombuffer(w.readframes(-1), '<i2').astype(float); r = w.getframerate(); b = d[:len(d) // (r // 20) * (r // 20)].reshape(-1, r // 20); return (b - b.mean(1, keepdims=True)).std(1)[1:]
def one(j):
    m, ear = j; n, bits = MODES[m]; L = T + m + '_' + ear; rec = lambda k, *c: ['listen ' + ear, 'wav %s_%s.wav' % (L, k), *c, 'wavend']; c = ['sdsave off', *HEAD, 'sd release', 'vz release/TORWAKE.VZ', *GO, 'screen %s_0.png' % L]
    c += ['tap A 6', 'frames 20'] * n + ['peek $%X' % OUT, *rec('voices', 'tap SPACE 6', 'frames 250'), 'screen %s_1.png' % L]
    for k, f in (('drums', 100), ('tune', 260), ('play', 300)): c += ['tap A 6', 'frames 20', *rec(k, 'tap SPACE 6', 'frames %d' % f)]
    c += ['tap A 6', 'frames 60', *rec('still', 'frames 60'), 'tap SPACE 6', 'until $%X 400' % ARM, *rec('film', 'frames 400'), 'tap SPACE 6', 'until OV_TITLE 400', 'until OV_TITLE 400', 'frames 60', 'screen %s_2.png' % L, 'tap RETURN 6', 'frames 30', 'tap %s 6' % 'AQQ'[n], 'frames 40', *rec('effect', 'tap %s 6' % 'QAA'[n], 'frames 30')]
    c += ['peek errors', 'snow']; r = emu(m + '_' + ear, c); o = []; ok = 'NOT reached' not in r and 'CRASH' not in r and 'snow: 0' in r
    for k in ('voices', 'drums', 'tune', 'play', 'still', 'film', 'effect'):
        v = loud('%s_%s.wav' % (L, k)); on = (v > 200).mean(); want = k != 'still' and ear in (m, 'both') or k != 'still' and m == 'both'; good = (on > .08) if want else v.max() < 60; ok &= bool(good); o.append('%s %3.0f%%%s' % (k, 100 * on, '' if good else ' BAD (max %.0f)' % v.max()))
    return 'set to %-8s listening to the %-8s: %s   %s' % (m, ear, ', '.join(o), 'OK' if ok else 'BAD ' + ' '.join(l for l in r.split('\n') if 'NOT' in l or 'CRASH' in l or l.startswith('snow'))[:200])
def keep(_):
    """on a card that can be written: chosen, kept, there again after switching off; then the other two"""
    d = 'build/t/card_snd'; shutil.rmtree(d, True); os.makedirs(d); [shutil.copy('release/' + f, d) for f in ('TORWAKE.VZ', 'TORWAKE.DAT')]; o = []; ok = True; at = 0x21
    for key, want in (('A', 0x06), ('A', 0x27), ('Q', 0x06), ('Q', 0x21)):
        r = emu('keep', [*HEAD, 'sd ' + d, 'vz %s/TORWAKE.VZ' % d, 'until OV_TITLE 3000', 'until $%X 400' % ARM, 'peek $%X' % OUT, 'frames 30', 'tap SPACE 6', 'until OV_TITLE 400', 'frames 60', 'tap S 6', 'frames 60', 'tap %s 6' % key, 'frames 30', 'tap RETURN 6', 'until OV_TITLE 400', 'frames 60', 'screen %skeep.png' % T, 'peek $%X' % OUT, 'snow'])
        v = [int(l.split(':')[1].split()[0], 16) for l in r.split('\n') if '%04X:' % OUT in l]; ok &= v[:2] == [at, want] and 'NOT' not in r and 'CRASH' not in r; o.append('%s' % ['%02X' % x for x in v]); at = want
    shutil.rmtree(d, True); return 'kept on the card: found and left %s   %s' % (' '.join(o), 'OK' if ok else 'BAD')
if __name__ == '__main__':
    w = sys.argv[1:] or [*MODES, 'keep']; J = [(one, (m, e)) for m in MODES if m in w for e in ('speaker', 'cassette')] + [(keep, 0)] * ('keep' in w)
    with ThreadPoolExecutor(4) as p:
        for o in p.map(lambda j: j[0](j[1]), J): print(o, flush=True)
