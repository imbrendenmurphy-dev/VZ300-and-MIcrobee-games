"""py tests/botrun.py GAMES SEED... : every skill at every table, with and without bumping the table, six at a time; then both reports"""
import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
G,S=sys.argv[1],sys.argv[2:]; SK=('expert','good','casual','beginner'); J=[(b,k,t,s) for s in S for k in SK for t in (1,2,0) for b in '10']
def f(j):
    b,k,t,s=j; p=subprocess.run([sys.executable,'tests/bots.py','play',k,str(t),G,s],env=dict(os.environ,BUMP=b),capture_output=True,text=True); open('build/t/botlog%s_%s_%d_%s.txt'%(b,k,t,s),'w').write(p.stdout+p.stderr); return j,p.returncode
with ThreadPoolExecutor(6) as ex: bad=[r for r in ex.map(f,J) if r[1]]
print('failed:',bad)
for b in '10': print('\n=== %s bumping'%('with' if b=='1' else 'without')); print(subprocess.run([sys.executable,'tests/bots.py','report',*S],env=dict(os.environ,BUMP=b),capture_output=True,text=True).stdout)
