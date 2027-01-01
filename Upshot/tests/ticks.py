"""In a game: where is the speaker left alone too long?  A tick is due every 768 T.  Logs every write to the latch with who made it, in demonstrations of the three tables: the gaps
by the two places at their ends, what part of the time they take, and whether logic, reading and copying agree about the speed (the pitch of a note).   py tests/ticks.py"""
import subprocess,re,bisect,collections,sys,numpy as np
S=sorted((int(l.split()[0],16),l.split()[1]) for l in open('build/main.sym') if len(l.split())==2 and int(l.split()[0],16)>=0x4000); S=[q for q in S if q[1] not in ('codeend',)]; A=[a for a,_ in S]; SY={n:a for a,n in S}; H=open('tests/head.txt').read()
LINE=re.compile(r'write 68\w\w=(\w\w) pc=(\w+) \S* frame (\d+) line (\d+) t (\d+) BC=(\w+) DE=(\w+) HL=(\w+) ST=(\w+) (\w+)')
def near(a):
    if a>=0x9000: return 'read'
    if a>=0x8000: return 'copy'
    k=bisect.bisect_right(A,a)-1; return '%s+%d'%(S[k][1],a-S[k][0])
TK=(SY['tickcode'],SY['tickn']+40)
def who(w): pc,st,s2=w[1],w[3],w[4]; return near(s2) if SY['tickm']<=pc<SY['tickm']+9 else near(st) if TK[0]<=pc<TK[1] else near(pc)
P=[]
for t in range(3):
    f='build/t/k%d'%t; open(f+'.txt','w').write(H+'frames 20\nuntil PLAYER 6000\nframes 30\ntap Z 8\nframes 90\ntap %d 8\nframes 60\npoke demo 1\nframes 320\n'%(t+1)+'watch 0x6800 0x6FFF regs\nframes 90\nwatch off\nframes 200\n'*4); P.append(f)
from concurrent.futures import ThreadPoolExecutor
run=lambda f:subprocess.run(['../../VZonPC/vzemu.exe',f+'.txt'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout
with ThreadPoolExecutor(3) as ex: OUT=list(ex.map(run,P))
g=collections.Counter(); n=collections.Counter(); tot=bad=0; R=collections.defaultdict(list); big=0
for t in range(3):
    L=[((int(c)*310+int(d))*228+int(e),int(p,16),int(v,16),int(st,16),int(s2,16)) for v,p,c,d,e,_,_,_,st,s2 in LINE.findall(OUT[t])]
    for x,y in zip(L,L[1:]):
        d=y[0]-x[0]
        if not 0<d<40000: continue
        a,b=who(x),who(y); tot+=d; big=max(big,d); R['read' if b=='read' else 'copy' if b=='copy' else 'logic'].append(d)
        if d>1150 or d<380: k=a+' -> '+b; g[k]+=abs(d-768); n[k]+=1; bad+=abs(d-768)
print('ticks every '+', '.join('%s %.0f T (middle %.0f)'%(k,np.mean(v),np.median(v)) for k,v in R.items())+'; out of step %.1f%% of the time, longest %d'%(100*bad/tot,big))
for k,v in g.most_common(int(sys.argv[1]) if len(sys.argv)>1 else 22): print('  %5.2f%% %4d x %6d  %s'%(100*v/tot,n[k],v//n[k],k))
