"""Is the screen RIGHT? Runs the game in uBonPC, stops after a frame has been
put on show, and compares screen, colour-bank and PCG memory with what the
level's cell map says each cell must be (cells under sprites left out).

As a module: check(disk, symdir, steps, tag) -> a dict per '@' in steps
(a list of ubemu commands; '@' = run on to the end of the next e_present and
check there). Dumps go to <work>/<tag> and are overwritten by the next run."""
import os, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMU = os.environ.get('UBEMU', str(Path.home() / 'Documents/Microbee/uBonPC/ubemu.exe'))
WORK = ROOT / 'shots' / 'ubcheck'
VOFF = (0, 3, 7)
HUDBUF, SCRSH, CELLMAP = 0x9540, 0xA800, 0xD000


def symbols(d):
    s = {}
    for f in ('map.sym', 'main.sym'):
        for l in open(Path(d) / f):
            m = re.match(r'(\S+): equ 0x(\w+)', l)
            if m:
                s[m.group(1)] = int(m.group(2), 16)
    return s


def verify(ram, vid, S):
    u = lambda a: ram[a - 0x8000]                      # block 0 is the upper window
    w = lambda a: u(a) | u(a + 1) << 8
    cgm, mp = ram[7 * 0x8000:8 * 0x8000], ram[5 * 0x8000:6 * 0x8000]
    scr, att, col, pcg = vid[:2048], vid[2048:4096], vid[4096:6144], vid[6144:]
    start, cx, cr, ph = w(S['sstart']), w(S['camcell']), u(S['camrow']), u(S['phase'])
    h, vi = ph & 3, ph >> 2

    def glyph(bank, code):
        o = bank * 2048 + (code & 127) * 16
        return bytes(pcg[o:o + 10])

    def cell(x, r):
        return u(S['cg_below']) if r >= 32 and 'cg_below' in S else cgm[x * 32 + r] if r < 32 and x * 32 < 0x8000 else 0

    def row(g, y):
        return mp[0x3000 + y * 256 + g]

    bad, where = {}, []
    for r in range(24):
        for c in range(40):
            a = (start + 40 * (r + 1) + c) & 2047
            if u(CELLMAP + a):
                continue                               # a sprite is on it
            x, R = cx + c, cr + r
            q = (cell(x, R), cell(x + 1, R), cell(x, R + 1), cell(x + 1, R + 1))
            fl = mp[0x6E00 + (scr[a] & 127)]
            if fl & 0x80 and not u(S['mono']) and col[a] & 15 == 11 and 'STARREC' in S:
                blank = ram[4 * 0x8000 + 0x7800 + 28:][:4]     # a buried star's picture: no earth or tunnel
                q = tuple(0 if g in blank else g for g in q)
            want = bytearray()
            for y in range(10):
                s = y + VOFF[vi]
                L, Rr = (row(q[0], s), row(q[1], s)) if s < 10 else (row(q[2], s - 10), row(q[3], s - 10))
                want.append(((L << 2 * h) | (Rr >> (8 - 2 * h))) & 255 if h else L)
            n = []
            if scr[a] != u(SCRSH + a):
                n.append('code')                       # not what the engine thinks it put there
            if att[a] != ph:
                n.append('bank')
            if not n and bytes(want) != glyph(att[a], scr[a]):
                n.append('shape')                      # the wrong picture
            if not n and col[a] != mp[0x7800 + (ph >> 1) * 256 + (ph & 1) * 128 + (scr[a] & 127)]:
                n.append('colour')
            for k in n:
                bad[k] = bad.get(k, 0) + 1
            if n:
                where.append((c, r, '+'.join(n)))
    for c in range(40):
        a = (start + c) & 2047
        if scr[a] != u(HUDBUF + c):
            bad['hudcode'] = bad.get('hudcode', 0) + 1
        if att[a] != 12:
            bad['hudbank'] = bad.get('hudbank', 0) + 1
    d = {k: u(S[k]) for k in ('ovf_count', 'miss_count', 'perf_late', 'nslots', 'nload', 'nflip', 'nmend') if k in S}
    cnt = {}                                           # cells on show by slot
    for r in range(24):
        for c in range(40):
            k = u(SCRSH + ((start + 40 * (r + 1) + c) & 2047)) & 127
            cnt[k] = cnt.get(k, 0) + 1
    cnt.pop(0, None)
    d.update(bad=bad, where=where, cam=(cx, cr, ph), most=max(cnt.values(), default=0), free=127 - len(cnt))
    return d


def check(disk, symdir, steps, tag='x'):
    S = symbols(symdir)
    stop = S['e_present'] + 6                          # its last instruction, after M_SHOW
    tmp = WORK / tag
    tmp.mkdir(parents=True, exist_ok=True)
    n, cmds = 0, ['disk %s' % disk]
    for c in steps:
        if c == '@':
            cmds += ['until $%04X' % stop, 'dumpram %s/r%d' % (tmp.as_posix(), n), 'dumpvideo %s/v%d' % (tmp.as_posix(), n)]
            n += 1
        else:
            cmds.append(c)
    # ubemu splits on spaces: keep the paths relative to the project
    txt = '\n'.join(cmds).replace(ROOT.as_posix() + '/', '')
    (tmp / 'script.txt').write_text(txt + '\n')
    r = subprocess.run([EMU, str(tmp / 'script.txt')], cwd=ROOT, capture_output=True, text=True)
    out = [verify((tmp / ('r%d' % i)).read_bytes(), (tmp / ('v%d' % i)).read_bytes(), S) for i in range(n)]
    return out, r


def show(res):
    for i, d in enumerate(res):
        print(i, 'cam', d['cam'], d['bad'] or 'ok', 'ovf', d['ovf_count'], 'miss', d['miss_count'], d['where'][:3])
