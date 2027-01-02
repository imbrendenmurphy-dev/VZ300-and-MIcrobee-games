import sys,collections,numpy as np; sys.path.insert(0,'tests'); import ticks as T
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: R=list(ex.map(T.one,(0,2,3,5)))
rows=[];ys=[];names=[]
for L in R:
    cur=collections.Counter(); 
    for x,y in zip(L,L[1:]):
        d=y[2]-x[2]
        if not 0<d<20000: cur.clear(); cur['bad']=1; continue
        w=T.who(y)
        if T.SY['flip.on']<=y[1]<T.SY['blit_ret']:
            if x[3]==y[3] and y[3] and not cur['bad'] and len(cur)>10: rows.append(cur); q=(y[4]-x[4]-x[3]*d/512+32768)%65536-32768; ys.append(q/y[3])
            cur=collections.Counter(); continue
        if w not in('read','blit') and 'wait' not in w: cur[w]+=1
K=sorted({k for r in rows for k in r if len({q[k] for q in rows})>1}); X=np.array([[1]+[r[k] for k in K] for r in rows],float); Y=np.array(ys)
print(len(Y),'mean %.2f sd %.2f'%(Y.mean(),Y.std()))
c=np.linalg.solve(X.T@X+3*np.eye(X.shape[1])*(np.arange(X.shape[1])>0),X.T@Y)
print('left sd %.2f'%(Y-X@c).std(),'const %.2f'%c[0])
for i in np.argsort(-abs(c[1:])*X[:,1:].std(0))[:14]: print('%6.2f each, sd %.2f  %s'%(c[1+i],X[:,1+i].std(),K[i]))
print(' '.join('%.0f'%v for v in ys[:80]))
