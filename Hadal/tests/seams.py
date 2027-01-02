"""which joins cut a thing in two?  for each, how much of something solid lies across the seam, over its whole passage, and which nearby starting/ending step is clear"""
import sys, os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,"tools"); import numpy as np
from concurrent.futures import ProcessPoolExecutor
import reel as R
def cost(m,c,s,end):
    t=0; lo,hi=R.WIN[m][c]
    for q in range(4,62,3):
        p=s-R.IN+q if end else s+q
        a,z,_,_=R.raw(m,c,p); x=128-2*q
        if x<2 or x>125: continue
        if end: f=z[12:44,x-2:x]            # the old scene's things reaching the seam
        else: f=z[12:44,x:x+2]
        # leave out what hangs from floor or ceiling only at its base
        t=max(t,int(f.any(1).sum()))
    return t
def job(a):
    if a[:2]==(2,'f'): return a,0
    try: return a,cost(*a)
    except (ValueError,IndexError): return a,99
if __name__=='__main__':
    S=[]
    for m,L in enumerate(R.FLOW):
        for k,q in enumerate(L):
            n=q[1:-2] if q[0] in('fork','dark') else q[:1]
            if k: S.append((m,n,q[-2],False))
            if k<len(L)-1: S.append((m,n,q[-1],True))
    with ProcessPoolExecutor(6) as ex:
        r=dict(ex.map(job,[(m,c,s,e) for m,n,s,e in S for c in n],chunksize=3)); bad=[x for x in S if max(r[x[0],c,x[2],x[3]] for c in x[1])>3]
        r.update(ex.map(job,[(m,c,s+d,e) for m,n,s,e in bad for c in n for d in range(-16,24,4) if d],chunksize=4))
    print(len(S),'ends,',len(bad),'cut something')
    for m,n,s,e in bad: print(m+1,''.join(n),'end' if e else 'start',s,{d:max(r[m,c,s+d,e] for c in n) for d in range(-16,24,4)})
