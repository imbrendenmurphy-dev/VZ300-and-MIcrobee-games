#!/usr/bin/env python3
"""Automated checks of the built game in the C emulator (emu/vzemu.c).

  python3 tests/run.py          all checks (about a minute)
  python3 tests/run.py --quick  skip the ten-minute demo speed run

Builds the emulator with gcc if it is missing.  Run build.py first.
This proves the program logic; it does NOT prove the real VZ300 (see CLAUDE.md).
"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXE = os.path.join(ROOT, 'emu', 'vzemu.exe' if os.name == 'nt' else 'vzemu')
GAME = os.path.join(ROOT, 'build', 'FISTICUF.VZ')
SD = os.path.join(ROOT, 'build', 'sd')
SYM = {}
fails = []


def check(name, ok, detail=''):
    print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, detail))
    if not ok:
        fails.append(name)


def emu(fields, script=None, sd=SD, log=None, env=None):
    """run; returns (memory $AE00-$AFFF at the end, stderr log lines)"""
    with tempfile.TemporaryDirectory() as t:
        dump = os.path.join(t, 'v.bin')
        a = [EXE, GAME, '-S', sd, '-f', str(fields), '-d', 'AE00:200:' + dump]
        if script:
            a += ['-i', os.path.join(HERE, 'scripts', script)]
        e = dict(os.environ)
        if log:
            e['VZ_LOGPC'] = log
        r = subprocess.run(a, cwd=t, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        mem = open(dump, 'rb').read()
    return mem, [l for l in r.stdout.split('\n') if l.startswith('LOG')]


def var(mem, name):
    return mem[SYM[name] - 0xAE00]


def main():
    if not os.path.exists(EXE):
        subprocess.check_call(['gcc', '-O2', '-w', '-o', EXE, os.path.join(ROOT, 'emu', 'vzemu.c'), '-lm'])
    for l in open(os.path.join(ROOT, 'build', 'FISTICUF.sym')):
        p = l.split()
        SYM[p[1]] = int(p[0], 16)

    m, _ = emu(200)
    check('starts, loads the title arena and two fighters',
          var(m, 'err_code') == 0 and var(m, 'stage_cur') == 0 and var(m, 'slot_a') == 0 and var(m, 'slot_b') == 1)

    m, _ = emu(800, 'tour.txt')
    check('world tour: pick Dusty, first fight is Flick at his home',
          var(m, 'tour_on') == 1 and var(m, 'slot_a') == 1 and var(m, 'slot_b') == 0 and var(m, 'stage_cur') == 0)

    m, _ = emu(800, 'versus.txt')
    check('two players: different fighters load', var(m, 'two_player') == 1 and var(m, 'slot_a') == 0
          and var(m, 'slot_b') == 6, 'slot_b=%d' % var(m, 'slot_b'))

    # both fighters' states each tick: F_ST is byte 5 of each 64-byte record
    _, log = emu(2700, 'finisher.txt', log='%04X:AE00:46' % SYM['frame_end'])
    seen = set()
    for l in log:
        b = [int(x, 16) for x in l.split(':')[1].split()]
        seen |= {(1, b[5]), (2, b[69])}
    st = lambda n: SYM[n]
    check('finisher: loser dizzy, move performed, loser launched',
          (2, st('ST_DIZZY')) in seen and (1, st('ST_FIN')) in seen and (2, st('ST_FLY')) in seen)

    with tempfile.TemporaryDirectory() as t:
        for f in os.listdir(SD):
            if f not in ('FISTCUF7.DAT',):
                shutil.copy(os.path.join(SD, f), t)
        m, _ = emu(800, 'versus.txt', sd=t)
        check('a missing SD file is reported, not a crash', var(m, 'err_code') == 1 and var(m, 'in_dos') == 0)

    if '--quick' not in sys.argv:
        _, a = emu(30000, log='%04X:AE00:1' % SYM['slow_hit'])
        _, b = emu(30000, log='%04X:AE00:1' % SYM['frame_end'])
        pc = 100.0 * len(a) / max(1, len(b))
        check('speed: ten minutes of demo, slow ticks under 5%', len(b) > 10000 and pc < 5,
              '%d of %d = %.1f%%' % (len(a), len(b), pc))
    print('ALL OK' if not fails else '%d FAILED' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
