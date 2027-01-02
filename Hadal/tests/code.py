"""Only the program has changed: assembles it and lays it into release/HADAL.DAT where it is (seconds, not a minute).  Build properly before releasing."""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = ['.', 'tools']
import build as B
if __name__ == '__main__':
    m = B.zasm('src/main.asm', 'main'); sy = B.syms('main'); e, d = m[:0x2000], m[0x5000:]; assert len(d) <= B.NDATA * 2048 and sy['dataend'] <= 0xCC00; f = open('release/HADAL.DAT', 'r+b'); f.seek(B.MAINU * 2048); f.write(e); f.seek(B.DATAU * 2048); f.write(d); import re; f.seek(int(re.search(r'R_GAMEP +equ +(\d+)', open('build/const.inc').read())[1]) * 2048); f.write(m[0x8C00:0x9000] + m[0xA100:0xA300]); f.close(); print('engine to %04X, game %d' % (sy['WAVES0'] + 7 * 64, len(d)))
