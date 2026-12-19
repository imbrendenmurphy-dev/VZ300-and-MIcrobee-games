"""Assemble the slideshow and append the frames: vz/WYRMMOCK.VZ"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
vzpc = r'C:\Users\Owner\Documents\VZonPC\tools'
order = ['title', 'road', 'gate', 'bridge', 'wyrm', 'fire']
src = os.path.join(here, 'vz', 'slides.asm')
binf = os.path.join(here, 'vz', 'slides.bin')
subprocess.check_call([sys.executable, os.path.join(vzpc, 'zasm.py'), src, '-o', binf, '--sym', os.path.join(here, 'vz', 'slides.sym')])
code = open(binf, 'rb').read()
data = b''.join(open(os.path.join(here, 'out', n + '.bin'), 'rb').read() for n in order)
full = os.path.join(here, 'vz', 'full.bin')
open(full, 'wb').write(code + data)
print('code', len(code), 'total', len(code + data), 'end $%04X' % (0x8000 + len(code + data)))
subprocess.check_call([sys.executable, os.path.join(vzpc, 'mkvz.py'), full, os.path.join(here, 'vz', 'WYRMMOCK.VZ'), '0x8000'])
