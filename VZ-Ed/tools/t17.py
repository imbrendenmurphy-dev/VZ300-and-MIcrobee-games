"""VZ-ED 1.0 tests: *bold* and _underline_.

    py t17.py            all parts
    py t17.py rule       the styles of random texts on the screen = a Python model of the rule
    py t17.py split      the beam code: every line region is exactly 162 T, changes on their columns
    py t17.py out        PDF (fonts, underlines, no marks) and printer (Epson codes or as typed)
    py t17.py ui         menu items, undo, settings, BASIC, menus over styled text
"""
import sys, random, re; sys.path.insert(0, '.')
from harness import *
import shot
from t9 import check, FAILS, w16, buffer, scr, keys, dos, sym
from t11 import machine, open_t, title
import t12
from t12 import menu_pick, readf, layout
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'testout', '')

def styles(text):
    """the rule: [(style, is a mark)] for every character"""
    out = []
    for line in text.split('\n'):
        st = 0; n = len(line); res = []
        an = lambda c: c.isascii() and c.isalnum()
        at = lambda i: line[i] if 0 <= i < n else '\n'
        closes = lambda i: ord(at(i - 1)) > 32 and not an(at(i + 1))
        for i, c in enumerate(line):
            if c not in '*_': res.append((st, 0)); continue
            bit = 1 if c == '*' else 2
            if st & bit:
                if closes(i): res.append((st, 1)); st ^= bit
                else: res.append((st, 0))
                continue
            p, q = at(i - 1), at(i + 1)
            if p != c and not an(p) and q != c and ord(q) > 32 and any(line[j] == c and closes(j) for j in range(i + 2, min(n, i + 252))):
                st |= bit; res.append((st, 1))
            else: res.append((st, 0))
        out += res + [(0, 0)]
    return out[:-1]

def words(rng, n):
    W = ['*bold*', '_under_', '*_both_*', '_*both*_', 'a', '5 * 3', 'my_file', '*', '_', '**', '__', '*two words*', '_two words_', '(*x*)', '*no', 'no*',
         'word', 'longer', '*a* _b_', '*open _mixed* up_', 'x*y*z', '*a b*c d*', '"_q_",', '\n', '\n', '\n\n']
    t = ''
    while len(t) < n: t += rng.choice(W) + rng.choice([' ', ' ', ' ', '', '.'])
    return t[:n]

def sty_check(m):
    """the bitmaps at STY against the model, using where VZ-ED put the rows"""
    t = buffer(m)[0]; st = styles(t) + [(0, 0)]; rows = m.z.mem[sym['docrows']]
    for r in range(rows):
        s0 = w16(m, sym['SRS'] + 2 * r); n = m.z.mem[sym['SRP'] + r]
        for c in range(32):
            b = sum(((m.z.mem[sym['STY'] + k + 4 * (r + 1) + c // 8] >> (7 - c % 8)) & 1) << (k // 64) for k in (0, 64))
            w = st[s0 + c][0] if c < n else 0
            if b != w: return 'row %d column %d: %d, expected %d in %r' % (r, c, b, w, t[max(0, s0 + c - 25):s0 + c + 15])

def part_rule():
    print('== the styles on the screen')
    for seed in range(8):
        rng = random.Random(seed); text = words(rng, 1500); wrap = seed & 1; style = (seed >> 1) & 1 and 2
        if seed >= 6: text = text.replace('\n', ' ')[:900]              # one long line
        m = machine([('T.TXT', text.encode())], bank=seed % 3 > 0); open_t(m)
        if wrap: keys(m, [('CTRL', 'W'), ('WAIT', 5)])
        if style: keys(m, [('CTRL', 'D'), ('WAIT', 60)] * style)
        err = None; n = 0; some = 0
        for k in range(22):
            mv = rng.choice([('CTRL', 'SPACE'), ('CTRL', 'C'), ('CTRL', ','), ('CTRL', 'X'), ('CTRL', 'R'), ('CTRL', 'Z'), ('CTRL', 'B'), ('CTRL', 'T'), 'A', ('SHIFT', ':'), ('CTRL', ':'), ('CTRL', 'SPACE')])
            keys(m, [mv, ('WAIT', 45)], extra=5)
            if m.stop: err = 'stopped: %s' % m.stop; break
            err = sty_check(m); n += 1; some += m.z.mem[sym['stany']] != 0
            if err: err = 'after %r: %s' % (mv, err); break
        check(err is None and some, 'seed %d: wrap %d, display %d: %d screens = the model (%d with styles) %s' % (seed, wrap, style, n, some, err or ''))

def part_split():
    print('== the beam code')
    m = machine([('T.TXT', b'plain')]); z = m.z; ovl = open('../out/VZED.OVL', 'rb').read()
    s12 = {l.split()[1]: int(l.split()[0], 16) for l in open('../out/ovl_split.sym')}
    z.mem[0x9200:0x9500] = ovl[12 * 3072 + 0x900:12 * 3072 + 0xC00]
    rng = random.Random(3); worst = 0; err = None; longest = 0
    for k in range(400):
        cols = []
        while len(cols) < 32: cols += [len(cols) == 0 and rng.randrange(2) or (cols and 1 - cols[-1] or 0)] * rng.choice([1, 2, 3, 3, 4, 5, 8, 15] if k % 4 else [2, 3])
        cols = cols[:32]
        if k == 0: cols = [0] * 32
        if k == 1: cols = [1] * 32
        want = cols[:]; want[0] = want[1]
        for i in range(1, 32):
            if want[i] != want[i - 1] and (i == 31 or want[i + 1] != want[i]): want[i] = want[i - 1]
        for i in range(4): z.mem[s12['sg4'] + i] = sum(cols[8 * i + b] << (7 - b) for b in range(8))
        z.mem[s12['sgp']] = 0; z.mem[s12['sgp'] + 1] = 0x89
        z.sp = 0xF700; z.mem[0xF700] = 0x34; z.mem[0xF701] = 0xF0; z.pc = s12['sg_reg']
        while z.pc != 0xF034: z.step()
        longest = max(longest, (z.mem[s12['sgp']] | z.mem[s12['sgp'] + 1] << 8) - 0x8900)
        z.pc = z.de(); z.iy = 0xF034; z.sethl(0x6800); z.setde(0x1000); t0 = z.t; ev = []; old = z.wr
        def wr(a, v): ev.append((z.t, a, v))
        z.wr = wr
        while z.pc != 0xF034: z.step()
        z.wr = old; T = z.t - t0 - 4          # (jp (iy): this Z80 counts 4 of its 8 T)
        if T != 162: err = '%d T for %r' % (T, cols); break
        if any(not 0x6800 <= a < 0x7000 for _, a, _ in ev): err = 'write outside the latch'; break
        runs = [c for c in range(32) if c == 0 or want[c] != want[c - 1]]        # a change at the start of every run
        if [v >> 4 for _, _, v in ev[:-1]] != [want[c] for c in runs]: err = '%r: wrong changes' % want; break
        off = max(abs(t - t0 - 7 - 4 * c) for (t, _, _), c in zip(ev, runs))
        lens = [b - a for a, b in zip(runs, runs[1:] + [32])]
        if all(n > 2 or not want[c] for n, c in zip(lens, runs)): worst = max(worst, off)     # (marks and a letter: 3 or more)
        if off > 16: err = '%r: %d T off' % (want, off); break
        if ev[-1][2] != 0 or abs(ev[-1][0] - t0 - 7 - 128) > 16: err = 'not green again after column 31'; break
    check(err is None, '400 random lines: 162 T each, changes on their columns (real styles at most %d T = %d dots off), at most %d bytes %s' % (worst, 2 * worst, longest, err or ''))

TXT = 'Plain line.\nThis is *bold* and _under line_ and *_both (x)_*.\n*All bold*\n_All under_\n5 * 3 * 2 my_file_x\n' + 'word ' * 14 + '*bold over the end of the line here* and on.\nEnd *no close\n'

def stream_lines(data):
    """[[(text, bold, underlined)...]] from a one-page PDF's contents"""
    body = re.search(rb'stream\n(.*?)\nendstream', data, re.S).group(1).decode('latin1')
    assert body.startswith('BT /F1 10 Tf 12 TL 50 812 Td\n') and body.endswith('ET'), body
    un = lambda s: re.sub(r'\\(.)', r'\1', s); lines = []; S_ = r'\(((?:\\.|[^\\)])*)\)'
    for l in body[body.index('\n') + 1:-2].split('\n')[:-1]:
        mm = re.fullmatch(S_ + "'", l)
        if mm: lines.append([(un(mm.group(1)), 0, 0)] if mm.group(1) else []); continue
        assert l.startswith('T*'), l
        l = l[2:]; b = 0; segs = []
        while l:
            mm = re.match(r'/F([12]) 10 Tf', l)
            if mm: b = int(mm.group(1)) - 1; l = l[mm.end():]; continue
            mm = re.match(S_ + 'Tj', l)
            if mm: segs.append((un(mm.group(1)), b, 0)); l = l[mm.end():]; continue
            mm = re.match(r'\[\((_+)\)(\d+)' + S_ + r'\]TJ', l)
            assert mm and int(mm.group(2)) == 600 * len(mm.group(1)) and len(un(mm.group(3))) == len(mm.group(1)), l
            segs.append((un(mm.group(3)), b, 1)); l = l[mm.end():]
        assert b == 0, 'bold left on'
        lines.append(segs)
    return lines

def model_lines(text):
    st = styles(text); p = 0; out = []
    for ln in layout(text):
        segs = []
        for c, (s, mk) in zip(ln, st[p:p + len(ln)]):
            if mk: segs.append(None); continue
            if segs and segs[-1] and segs[-1][1:] == (s & 1, s >> 1): segs[-1] = (segs[-1][0] + c,) + segs[-1][1:]
            else: segs.append((c, s & 1, s >> 1))
        out.append([x for x in segs if x]); p += len(ln) + (text[p + len(ln):p + len(ln) + 1] == '\n')
    return out
def flat(lines): return [[(c, b, u) for t, b, u in l for c in t] for l in lines]

def part_out():
    print('== PDF and printer')
    texts = [TXT] + [words(random.Random(s), 1200) for s in (11, 12, 13)]
    for k, text in enumerate(texts):
        m = machine([('T.TXT', text.encode())]); open_t(m); keys(m, [('CTRL', 'B'), ('WAIT', 30)] if k & 1 else [])
        menu_pick(m, 4, wait=300)
        d = readf(m, '/T.PDF'); err = None
        try:
            if flat(stream_lines(d)) != flat(model_lines(text)): err = 'differs'
        except Exception as e: err = repr(e)
        import shutil, subprocess
        open(S + 'styles%d.pdf' % k, 'wb').write(d or b'')
        if shutil.which('pdftotext'):
            r = subprocess.run(['pdftotext', S + 'styles%d.pdf' % k, '-'], capture_output=True)
            if r.returncode or r.stderr.strip(): err = err or 'pdftotext: %r' % r.stderr[:100]
        check(err is None, 'PDF %d (%d bytes): fonts, underlines, marks left out = the model; pdftotext reads it %s' % (k, len(d or b''), err or ''))
        menu_pick(m, 5, wait=40)
        check('EPSON STYLES' in title(m) and not m.prn, 'print %d asks EPSON STYLES? %r' % (k, title(m)))
        keys(m, ['Y', ('WAIT', 300)], extra=100)
        want = b''
        for l in flat(model_lines(text)):
            cb = cu = 0
            for c, b, u in l + [('', 0, 0)]:
                if b != cb: want += b'\x1bE' if b else b'\x1bF'
                if u != cu: want += b'\x1b-' + bytes([u])
                cb, cu = b, u; want += c.encode()
            want += b'\r\n'
        check(bytes(m.prn) == want + b'\f', 'Y: Epson codes on and off in the right places, no marks (%d bytes)' % len(m.prn))
        m.prn.clear(); menu_pick(m, 5, wait=40); keys(m, ['N', ('WAIT', 300)], extra=100)
        check(bytes(m.prn) == ''.join(l + '\r\n' for l in layout(text)).encode() + b'\f', 'N: as typed, marks and all')
        m.prn.clear(); menu_pick(m, 5, wait=40); keys(m, [('CTRL', 'Q'), ('WAIT', 50)], extra=50)
        check(not m.prn, 'CTRL+Q: nothing printed')

def part_ui():
    print('== menus, undo, settings, BASIC')
    def pick(m, menu, item, wait=40):
        m.z.mem[sym['menusel']] = menu
        keys(m, [('CTRL', 'I'), ('WAIT', 30)] + [('CTRL', 'SPACE'), ('WAIT', 4)] * item + ['RET', ('WAIT', wait)], extra=30)
    t0 = 'one two three\nfour\n'
    for bank in (True, False):
        m = machine([('T.TXT', t0.encode())], bank=bank); open_t(m)
        for item, mk in ((6, '*'), (7, '_')):
            keys(m, [('CTRL', 'T')] + [('CTRL', ',')] * 4 + [('CTRL', 'K')] + [('CTRL', ',')] * 3 + [('WAIT', 5)], extra=5)
            pick(m, 1, item)
            check(buffer(m)[0] == t0.replace('two', mk + 'two' + mk) and m.z.mem[sym['stany']] and m.z.mem[sym['selon']] == 0, 'EDIT menu puts %s round the marked word %r' % (mk, buffer(m)[0][:20]))
            keys(m, [('CTRL', '-'), ('WAIT', 40)], extra=20)
            check(buffer(m)[0] == t0 and m.z.mem[sym['stany']] == 0, 'one undo takes both marks out, no style left')
    pick(m, 1, 6); check('MARK A BLOCK' in title(m) and buffer(m)[0] == t0, 'nothing marked: says so')
    keys(m, [('CTRL', 'T')] + list(text_for('*hi* ')) + [('WAIT', 60)], extra=40)
    check(m.z.mem[sym['splld']] == 2 and 0x9200 <= m.z.pc < 0x9500 or m.z.mem[sym['splld']] == 2, 'typed *hi*: the orange display is running (PC $%04X)' % m.z.pc)
    n0 = m.frame; keys(m, list(text_for('and more text')) + [('WAIT', 10)], extra=10)
    check(buffer(m)[0].startswith('*hi* and more text'), 'typing goes on normally over it')
    pick(m, 3, 7); check('ORANGE STYLES OFF' in title(m) and m.z.mem[sym['splon']] == 0, 'VIEW > ORANGE STYLES: off')
    keys(m, [('CTRL', 'S'), ('WAIT', 150), ('CTRL', 'Q'), ('WAIT', 60)], extra=200)
    cfg = readf(m, '/VZED.CFG'); check(cfg is not None and cfg[7] & 8, 'VZED.CFG: off (%r)' % cfg)
    check(readf(m, '/T.TXT') == ('*hi* and more text' + t0).encode(), 'the file has the marks as typed')
    from basic import vzfile
    prog = open('basicrom/rom1.bin', 'rb').read()
    m = machine([('T.VZ', vzfile(b'T'.ljust(17, b'\0'), prog))]); open_t(m); keys(m, list(text_for('5 rem *bold* x\n')) + [('WAIT', 60)], extra=30)
    check(m.z.mem[sym['basmode']] == 1 and '*BOLD*' in buffer(m)[0].upper() and m.z.mem[sym['stany']] == 0, 'a BASIC program has no styles')
    # big small clipboard: no orange, nothing hurt
    big = '*bold* text\n' + 'x' * 60 + '\n'
    m = machine([('T.TXT', (big * 60).encode())], bank=False); open_t(m)
    keys(m, [('CTRL', 'K')] + [('CTRL', 'C'), ('WAIT', 12)] * 3 + [('CTRL', 'J'), ('WAIT', 60)], extra=30)
    n = w16(m, sym['cliplen']); t = buffer(m)[0]; c0 = buffer(m)[1]
    keys(m, [('CTRL', 'T'), ('WAIT', 60), ('CTRL', 'P'), ('WAIT', 40)], extra=30)
    check(buffer(m)[0] == t[:n] + t, 'small clipboard (%d bytes) survives the orange display' % n)

if __name__ == '__main__':
    parts = {'rule': part_rule, 'split': part_split, 'out': part_out, 'ui': part_ui}
    for p in (sys.argv[1:] or ['split', 'rule', 'out', 'ui']): parts[p]()
    print('\n%d FAILED' % len(FAILS) if FAILS else '\nall passed')
    sys.exit(1 if FAILS else 0)
