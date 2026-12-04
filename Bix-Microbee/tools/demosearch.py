"""Try attract-demo recordings in uBonPC without rebuilding. Several to a run:
each is poked into demo_room and played by g_dtest (src/game.asm).

    py tools/demosearch.py            # every recording in tools/demo.py: how it ends
Used as a module: play([(stage, seq), ...]) -> a dict for each (x, y, state,
health, stars, lives, done, score), track(...) for the way there."""
import re, subprocess, sys, tempfile, os, threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import demo
EMU = os.environ.get('UBEMU', str(Path.home() / 'Documents/Microbee/uBonPC/ubemu.exe'))
DISK = os.environ.get('BIXDISK', 'build/BIX.DS8')
SYMS = os.environ.get('BIXSYM', 'build')
sym = {m.group(1): int(m.group(2), 16) for m in
       (re.match(r'(\S+): equ 0x(\w+)', l) for l in open(ROOT / SYMS / 'main.sym')) if m}
L, R, U, D, J = 1, 2, 4, 8, 16
VARS = (('frame', 1), ('ppx', 2), ('ppy', 1), ('pstate', 1), ('health', 1), ('nstars', 1), ('lives', 1), ('levdone', 1), ('onground', 1), ('score', 3))
WORK = ROOT / 'shots' / 'demo'


def encode(seq):
    b = []
    for k, n in seq:
        while n > 0:
            m = min(n, 255)
            b += [k, m]
            n -= m
    return b + [0xFF]


def peeks():
    return ['peekb 4 $%04X %d' % (sym[v], n) for v, n in VARS]


def parse(out):
    vals = [l.split(':', 1)[1].split() for l in out.splitlines() if l.startswith('block 4')]
    rows, nv = [], len(VARS)
    for k in range(0, len(vals) - nv + 1, nv):
        v = vals[k:k + nv]
        rows.append(dict(f=int(v[0][0], 16), x=int(v[1][1] + v[1][0], 16), y=int(v[2][0], 16), st=int(v[3][0], 16), hp=int(v[4][0], 16),
                         stars=int(v[5][0], 16), lives=int(v[6][0], 16), done=int(v[7][0], 16), ground=int(v[8][0], 16), score=int(''.join(v[9]))))
    return rows


def run(cmds):
    WORK.mkdir(parents=True, exist_ok=True)
    f = WORK / ('s%d.txt' % threading.get_ident())
    f.write_text('\n'.join(['disk ' + DISK, 'typeat A> BIX' + chr(92) + 'r', 'seconds 50'] + cmds) + '\n')
    return subprocess.run([EMU, str(f)], cwd=ROOT, capture_output=True, text=True).stdout


def start(stage, seq):
    data = encode(seq)
    assert len(data) <= demo.DEMO_ROOM
    return (['pokeb 4 $%04X %d' % (sym['demo_room'] + i, v) for i, v in enumerate(data)]
            + ['pokeb 4 $%04X %d' % (sym['demo_tstg'], stage), 'poke $%04X 0' % sym['nmend'], 'out $0B 0', 'out $50 $26', 'pc $%04X' % sym['g_dtest']])


def play(jobs):
    cmds = []
    for st, seq in jobs:
        cmds += start(st, seq) + ['untilmem $%04X 165 %d' % (sym['nmend'], 4 * sum(n for _, n in seq) + 500)] + peeks()
    rows = parse(run(cmds))
    assert len(rows) == len(jobs), (len(rows), len(jobs))
    return rows


def track(stage, seq, every=10, shots=None):
    cmds = start(stage, seq) + ['fields 170']
    for i in range(int(2.6 * sum(n for _, n in seq)) // every):
        cmds += ['fields %d' % every] + peeks()
        if shots:
            cmds.append('screen %s%03d.png 1 colour' % (shots, i))
    return parse(run(cmds))


if __name__ == '__main__':
    for (st, seq), r in zip(demo.DEMOS, play(demo.DEMOS)):
        print('stage %d-%d, %d frames: %s' % (st // 4 + 1, st % 4 + 1, sum(n for _, n in seq), r))
