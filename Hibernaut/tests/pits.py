"""Slag: from which pools is there no way back out, with every power but the second wind and the breaker, and with all of them?   py tests/pits.py"""
import sys; sys.path.insert(0,'tools'); sys.path.insert(0,'tests')
import numpy as np, prove as Pv
from world import *
import world
SL=[5]
class F: pass
for r in range(8):
  for w in (0,1):
    c=REG[r].cells(w).copy(); m=np.isin(c,SL) if SL else c==5
    seen=np.zeros_like(m)
    for y in range(c.shape[0]):
      x=0
      while x<c.shape[1]:
        if m[y,x] and not (y and m[y-1,x]):
          x1=x
          while x1<c.shape[1] and m[y,x1]: x1+=1
          b=y
          while b+1<c.shape[0] and m[b+1,x]: b+=1
          q=REG[r]; k=F(); k.__dict__.update(q.__dict__); c2=c.copy(); c2[y:b+1,x:x1]=0; k.cells=lambda *a:c2; REG[r]=k; out=[]
          try:
            for nm,pw in (('arc..coat',0b0001111111),('all',1023)):
              for pname,p in ((nm,pw),):
                S=Pv.reach(r,w,p,tuple(range(len(q.walls))),[((x+x1)//2,b+1),(x+1,b+1),(x1-2,b+1)],True)
                rows=np.nonzero(S.any(1))[0]; cols=np.nonzero(S.any(0))[0]; out.append((pname,'OUT' if cols.min()<x-2 or cols.max()>x1+2 else 'TRAP top row %d'%(rows.min()//4)))
          finally: REG[r]=q
          if any('TRAP' in o[1] for o in out) or len(sys.argv)>1: print(NAMES[r],'lit' if w else 'cold','x',x,x1,'y',y,b,out,flush=True)
          x=x1
        else: x+=1
