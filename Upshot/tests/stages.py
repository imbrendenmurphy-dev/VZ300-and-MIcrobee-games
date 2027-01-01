"""py tests/stages.py : how long each part of a picture's work takes, in those that came in time and in those that came late (T states)"""
import sys,re,subprocess,collections,numpy as np
SY={l.split()[1]:int(l.split()[0],16) for l in open('build/main.sym') if len(l.split())==2}
N=['pend','high_','tick','pace','unitn','step1','nfields','how']; A={SY[n]:n for n in N}; lo,hi=min(A),max(A); H=open('tests/head.txt').read(); P=[]
ONLY=[int(a)-1 for a in sys.argv[1:]] or range(3)
for t in ONLY:
    open('build/t/g%d.txt'%t,'w').write(H+'until PLAYER 6000\nframes 60\ntap Z 8\nframes 90\ntap %d 8\nframes 60\npoke demo 1\nframes 320\n'%(t+1)+('watch 0x%X 0x%X\npoke demot+1 0\nframes 250\nwatch off\nframes 60\n'%(lo,hi))*(5 if len(ONLY)>1 else 9)); P.append(subprocess.Popen(['../../VZonPC/vzemu.exe','build/t/g%d.txt'%t],stdout=open('build/t/g%d.log'%t,'w'),stderr=subprocess.STDOUT))
[p.wait() for p in P]
for t in ONLY:
    L=[((int(c)*310+int(d))*228+int(e),A.get(int(a,16)),int(v,16)) for a,v,c,d,e in re.findall(r'write (\w{4})=(\w\w) pc=\w+.*? frame (\d+) line (\d+) t (\d+)',open('build/t/g%d.log'%t).read())]; L=[x for x in L if x[1]]
    R=[]; r=None
    for T,n,v in L:
        if n=='pend' and v==0: r=dict(t0=T,steps=0,how=[])
        elif r is None: continue
        elif n=='pace': r['steps']+=1; r['pv']=v
        elif n=='how': r['how'].append(v)
        elif n=='nfields': r['end']=T; r['late']=v>2; R.append(r); r=None
        elif n not in r: r[n]=T
    R=[r for r in R if all(k in r for k in ('high_','tick','unitn','step1')) and r['end']-r['t0']<400000]
    print(('MINE','MARS','BLIZ')[t],len(R),'late %.1f%%'%(100*np.mean([r['late'] for r in R])))
    for nm,f in (('in time',lambda r:not r['late']),('late',lambda r:r['late'])):
        q=[r for r in R if f(r)]
        if q: print('  %-8s'%nm,' '.join('%s %d/%d'%(l,np.mean(d),np.percentile(d,90)) for l,d in [(l,[r[b]-r[a] for r in q]) for l,a,b in (('read+patches','t0','high_'),('ball','high_','tick'),('update+plan','tick','unitn'),('ask','unitn','step1'),('all','t0','step1'))]),'rails %d%%'%(100*np.mean([4 in r['how'] or 3 in r['how'] for r in q])),'steps %.1f'%np.mean([r['steps'] for r in q]),'behind %d%%'%(100*np.mean([1 in r['how'] for r in q])))
