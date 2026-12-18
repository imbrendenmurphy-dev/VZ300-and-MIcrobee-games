#!/usr/bin/env python3
"""Z-AXIS build: graphics, levels -> assemble -> build/ZAXIS.VZ (+ the zone files)"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)

def run(*a):
    r = subprocess.run([sys.executable] + list(a), cwd=root)
    if r.returncode:
        sys.exit(r.returncode)

run(os.path.join(here, 'gfx.py'))
run(os.path.join(here, 'world.py'), *sys.argv[1:])
b = os.path.join(root, 'build')
run(os.path.join(here, 'zasm.py'), os.path.join(root, 'src', 'main.asm'), '-o', os.path.join(b, 'zaxis.bin'),
    '--sym', os.path.join(b, 'zaxis.sym'), '--lst', os.path.join(b, 'zaxis.lst'), '--start', '0x8000')
run(os.path.join(here, 'mkvz.py'), os.path.join(b, 'zaxis.bin'), os.path.join(b, 'ZAXIS.VZ'), '0x8000', 'Z-AXIS')
