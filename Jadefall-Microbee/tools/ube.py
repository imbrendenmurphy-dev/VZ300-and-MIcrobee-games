"""ube.py - run the built disk in uBonPC's ubemu with JADEFALL's symbols.
  go(cmds) boots, loads, begins a new game and runs the commands (one per line, or ; between)
  py tools/ube.py "frames 50; screen build/x.png" """
import os, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EMU = ROOT.parent / 'Microbee/uBonPC/ubemu.exe'
SYM = {}
NEW = 'tap SPACE 4\nframes 60\ntap SPACE 4\nframes 60\ntap SPACE 4\nframes 160\n'


def syms():
    SYM.clear()
    for l in (ROOT / 'build/jadefall.sym').read_text().splitlines():
        k, _, v = l.split(); SYM[k] = int(v, 16)
    return SYM


def low(script):
    """peek and poke the game's own block (2), whatever is mapped at 0000 at that moment"""
    def f(m):
        n = m.group(2).split('+')[0]; v = SYM.get(n)
        if v is None: v = int(n, 16 if n.startswith('0x') else 10)
        return m.group(1) + ('b 2 ' if v < 0x8000 else ' ') + m.group(2)
    return re.sub(r'(?m)^(peek|poke) (%s+)' % chr(92).join(('', 'S')), f, script)


def run(script, timeout=900):
    script = low(script.replace('; ', chr(10)).replace(';', chr(10)))
    f = ROOT / ('build/_run%d.txt' % os.getpid())
    f.write_bytes((script.replace(';', '\n') + '\n').encode())
    r = subprocess.run([str(EMU), str(f)], cwd=str(ROOT), capture_output=True, text=True, timeout=timeout)
    f.unlink()
    return r.stdout + r.stderr


def launch():
    return 'sym build/jadefall.sym\ndisk release/JADEFALL.DS8\ntypeat A> jadefall\\r\n'


def boot():
    syms()
    return launch() + 'until 0x%04X 4000\nframes 60\n' % SYM['menu_draw']


def peek(name, n=1, off=0): return 'peek 0x%04X %d\n' % (SYM[name] + off, n)


def go(cmds, start=True): return run(boot() + (NEW if start else '') + cmds)


if __name__ == '__main__':
    import sys
    print(go(' '.join(sys.argv[1:])))
