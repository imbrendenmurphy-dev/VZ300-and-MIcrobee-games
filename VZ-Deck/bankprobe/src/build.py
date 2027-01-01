"""py build.py -> ../release/BANKPROB.VZ"""
from asm import assemble
c,y=assemble(open('bankprob.asm').read(),0x8000); assert 0x8000+len(c)<=y['V'],hex(len(c))
open('../release/BANKPROB.VZ','wb').write(b'  \0\0'+b'BANKPROB'.ljust(17,b'\0')+b'\xf1'+bytes([0,0x80])+c); print(len(c),'bytes')
