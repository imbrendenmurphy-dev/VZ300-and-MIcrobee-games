"""py tests/true.py [games] : how long each picture really stays, by the emulator's clock, in play.  (The program's own count, nfields, misses a sync that passes while it is busy: do not trust it)"""
import subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
E='../../VZonPC/vzemu.exe'; H=open('tests/head.txt').read(); old='old' in sys.argv; n=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 8; tag='old' if old else 'new'
if old: H=H.replace('build/main.sym','build/t/old/build/main.sym').replace('sd release','sd build/before3').replace('release/UPSHOT.VZ','build/before3/UPSHOT.VZ')
PK=next((a[2:] for a in sys.argv if a.startswith('p=')),'')
def go(j):
    t,g=j; f='build/t/tr_%s%d%d'%(tag,t,g)
    open(f+'.txt','w').write(H+'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %d 8\nframes %d\npoke demo 1\n'%(t+1,60+g*17)+(PK+'\n' if PK else '')+'frames 700\ntmark nfields\n'+'poke demot+1 0\nframes 500\n'*8+'tstats\n')
    subprocess.run([E,f+'.txt'],stdout=open(f+'.log','w'),stderr=subprocess.DEVNULL); m=re.search(r'fields per frame:(.*)\((\d+) frames',open(f+'.log').read()); d={int(a):float(b) for a,b in re.findall(r'(\d+):([\d.]+)%',m[1])}; return t,int(m[2]),100-d.get(2,0)
with ThreadPoolExecutor(6) as ex: R=list(ex.map(go,[(t,g) for g in range(n) for t in range(3)]))
for t in range(3): q=[r for r in R if r[0]==t]; print(tag,'MINE MARS BLIZ'.split()[t],'longer than two fields %.1f%%'%(sum(r[1]*r[2] for r in q)/sum(r[1] for r in q)),['%.1f'%r[2] for r in q])
