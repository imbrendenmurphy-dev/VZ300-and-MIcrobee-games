"""Makes a jr that does not reach a jp, in the engine and in every overlay"""
import subprocess, re, sys, glob, os
for src in ['src/main.asm'] + sorted(glob.glob('src/ov_*.asm')):
    n = os.path.basename(src)[:-4]
    for _ in range(60):
        o = subprocess.run([sys.executable, '../VZonPC/tools/zasm.py', src, '-o', 'build/%s.bin' % n, '--sym', 'build/%s.sym' % n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout; m = re.search(r'([^\s:]*\w+\.asm):(\d+): (?:relative jump|\S+ out of range)', o)
        if not m: print(n, o.strip()[-300:]); break
        f, k = 'src/' + m[1].replace('\\', '/').split('/')[-1], int(m[2]); L = open(f, encoding='utf8').read().split('\n'); L[k - 1] = re.sub(r'\bjr\b', 'jp', L[k - 1]); open(f, 'w', encoding='utf8', newline='\n').write('\n'.join(L))
