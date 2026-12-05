"""ub.py - drives ubemu.exe: run(commands) -> its output; sheet(files, path) puts several screenshots on one sheet"""
import subprocess, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]; EMU = ROOT.parent / 'Microbee/uBonPC/ubemu.exe'; OUT = ROOT / 'tests/out'; OUT.mkdir(exist_ok=True)
SYM = {l.split(':')[0]: int(l.split('0x')[1], 16) for l in (ROOT / 'build/tiger.sym').read_text().split('\n') if ':' in l}
BOOT = ['disk release/TIGER.DS8', 'sym build/tiger.sym', 'crash', 'typeat A> tiger' + chr(92) + 'r', 'seconds 34']


def a(name, off=0): return '$%04X' % (SYM[name] + off)
def poke(name, v, off=0): return ('poke %s %d' if SYM[name] >= 0x8000 else 'pokeb 2 %s %d') % (a(name, off), v)


def run(cmds, boot=True, name='script'):
    p = OUT / (name + '.ube'); p.write_bytes(('\n'.join((BOOT if boot else []) + cmds) + '\n').encode())
    r = subprocess.run([str(EMU), str(p)], cwd=ROOT, capture_output=True, text=True); return r.stdout + r.stderr


def sheet(files, path, cols=3, crop=(40, 80, 680, 540)):
    ims = [Image.open(OUT / f).crop(crop) for f in files]; w, h = ims[0].size
    m = Image.new('RGB', (cols * (w + 6), (len(ims) + cols - 1) // cols * (h + 6)), (60, 60, 60))
    for k, i in enumerate(ims): m.paste(i, (k % cols * (w + 6), k // cols * (h + 6)))
    m.save(OUT / path)
