"""VZ-ED 0.9 tests: light / dark green text, marked text drawn right, Save As as an overlay,
and the hi-res detection on a VZ without a mod (the hi-res style itself is checked in
vzemu with `gfx aus` / `gfx ger`: this harness has no hi-res mod).

    py t16.py
"""
import sys; sys.path.insert(0, '.')
from harness import *
import shot
from t9 import check, FAILS, w16, buffer, scr, keys, dos, sym
from t11 import machine, open_t, title
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'testout', '')
TXT = b'abc DEF\r\nsecond line\r\n'

def vram_row(m, r): return list(m.z.mem[0x7000 + 32 * r:0x7000 + 32 * r + 8])
def readf(m, path):
    fs = FS(m.card.sec); p, f = fs.check()
    return fs.readfile(*f[path], fs.fat()) if path in f else None

def main():
    m = machine([('T.TXT', TXT)]); open_t(m)
    check(m.z.mem[sym['hires']] == 0, 'no hi-res mod found on a normal VZ')
    keys(m, [('CTRL', 'B'), ('WAIT', 5)], extra=5)
    row = vram_row(m, 1)
    # light green (default): small letters inverse ($40 set), capitals normal (style 0: capitals the other way round)
    check(row[0] == 0x41 and row[1] == 0x42 and row[3] == 0x60 and row[4] == 0x04, 'light green by default: %s' % [hex(x) for x in row])
    shot.save(m, S + 's_light.png')
    m.z.mem[sym['menusel']] = 3
    keys(m, [('CTRL', 'I'), ('WAIT', 20)] + [('CTRL', 'SPACE'), ('WAIT', 3)] * 6 + ['RET', ('WAIT', 30)], extra=20)
    row = vram_row(m, 1)
    check('DARK GREEN' in title(m) and row[0] == 0x01 and row[4] == 0x44, 'VIEW > LIGHT/DARK: dark green %s %r' % ([hex(x) for x in row], title(m)))
    shot.save(m, S + 's_dark.png')
    # CTRL+D: 3 styles and back (no hi-res mod)
    keys(m, [('CTRL', 'D'), ('WAIT', 5)] * 3, extra=10)
    check(m.z.mem[sym['dstyle']] == 0, 'CTRL+D three times: back to the first style (no hi-res style without a mod)')
    # marked text: the cells the cursor passed show as marked, not as the cursor
    keys(m, [('CTRL', 'T'), ('CTRL', 'K'), ('CTRL', ','), ('CTRL', ','), ('CTRL', ','), ('WAIT', 10)], extra=10)
    row = vram_row(m, 1)
    check(all(b < 0x80 for b in row[:3]), 'marked letters drawn as letters (not cursor blocks): %s' % [hex(x) for x in row[:4]])
    keys(m, [('CTRL', 'K'), ('WAIT', 5)])
    # dark is saved in VZED.CFG and comes back
    keys(m, [('CTRL', 'Q'), ('WAIT', 60)], extra=200)
    cfg = readf(m, '/VZED.CFG')
    check(cfg is not None and cfg[7] & 4, 'quit: VZED.CFG says dark green (%r)' % cfg)
    m2 = machine([('T.TXT', TXT)]);
    c = Card(spc=8)
    m2 = None
    from t11 import dos as d2, ed as e2, OVL
    c.addfile(2, 'VZDOS.VZ', d2); c.addfile(2, 'SHELL.VZ', e2); c.addfile(2, 'T.TXT', TXT); c.addfile(2, 'VZED.OVL', OVL); c.addfile(2, 'VZED.CFG', cfg); c.finish()
    m2 = VZ(d2[24:], c, maxlba=max(c.sec) + 5000); m2.run(0x4004, frames=160)
    check(m2.z.mem[sym['tpol']] == 0, 'started again: dark green from VZED.CFG')
    # Save As (now overlay slot 10): a new name, then cancelled
    m = machine([('T.TXT', TXT)]); open_t(m)
    keys(m, [('CTRL', 'A'), ('WAIT', 30)] + [('CTRL', ':')] * 12 + list(text_for('NEW.TXT')) + ['RET', ('WAIT', 120)], extra=60)
    check(readf(m, '/NEW.TXT') == TXT and title(m).startswith('SAVED') and bytes(m.z.mem[sym['fname']:sym['fname'] + 11]) == b'NEW     TXT',
          'SAVE AS NEW.TXT: saved, the name changes %r' % title(m))
    keys(m, list(text_for('x')) + [('CTRL', 'A'), ('WAIT', 30), ('CTRL', 'Q'), ('WAIT', 20)], extra=20)
    check(m.z.mem[sym['modified']] == 1 and readf(m, '/NEW.TXT') == TXT, 'SAVE AS, CTRL+Q: nothing saved')
    keys(m, [('CTRL', 'A'), ('WAIT', 30)] + [('CTRL', ':')] * 12 + list(text_for('T')) + ['RET', ('WAIT', 30)], extra=20)
    check('REPLACE FILE' in title(m), 'SAVE AS an existing other file asks REPLACE FILE? %r' % title(m))
    keys(m, ['N', ('WAIT', 20)], extra=20)
    check(readf(m, '/T.TXT') == TXT and m.z.mem[sym['modified']] == 1, '... N: nothing saved')

if __name__ == '__main__':
    main()
    print('\n%d FAILED' % len(FAILS) if FAILS else '\nall passed')
    sys.exit(1 if FAILS else 0)
