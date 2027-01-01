"""py tests/bump.py : pushing the table: what each way does to a ball, by key and by stick; when it warns and when it tilts; and that a tilt costs the ball and no more"""
import sys; sys.path.insert(0,'tests')
from bots import *
from concurrent.futures import ThreadPoolExecutor
def one(t):
    O=[]; bad=[]; e=Emu(); start(e,t); I=ids(t); w=lambda n,v:['poke %s %d'%(n,int(v)&255),'poke %s+1 %d'%(n,int(v)>>8&255)]; v=lambda u:u*655.36
    e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke saver 0','poke nocatch 0','poke nudged 0','snap A')
    def put(x,y,vx,vy): return [*w('px',x*256),*w('py',(y+2)*256),*w('camx',min(14,max(5,x))*256),*w('camy',(max(7.5,y)+2)*256),*w('vx',v(vx)),*w('vy',v(vy))]
    def fly(keys,x=9.1,y=12,vy=0,n=9,k=(0,)):
        e.down=set(); e.go('restore A',*put(x,y,0,vy)); L=[]
        for i in range(n): e.keys(set(keys) if i in k else set()); L.append(e.see(t))
        e.keys(set()); return L
    X={0:(9.1,12),1:(9.1,12.5),2:(7,10.5)}[t]; f0=fly((),*X)
    for nm,K in (('left',('COMMA','J1LEFT')),('right',('.','J1RIGHT')),('up',('L','J1UP'))):
        for how,k in (('tap',(0,1)),('shove',range(9))):
            r=[]
            for key in K: L=fly((key,),*X,k=k); r.append((L[-1]['vx']-f0[-1]['vx'],L[-1]['vy']-f0[-1]['vy'],max(o['nudged'] for o in L)))
            O.append('%s %s: %+.1f across, %+.1f up, costs %d'%(nm,how,*r[0]))
            if max(abs(a-b) for a,b in zip(*r))>.6: bad.append('stick is not as key: %s %s %s'%(nm,how,r))
    def taps(n,gap,key='COMMA'):
        e.down=set(); e.go('restore A'); m=0
        for i in range(n):
            for j in range(gap): e.go(*put(X[0]+(i*gap+j)//20%2,X[1],0,0)); e.keys({key} if j<2 else set()); o=e.see(t); m=max(m,o['nudged'])
            if o['tilted']: return i+1
        return 0
    O.append('light bumps before a tilt: '+', '.join('%d pictures apart %s'%(g,taps(12,g) or 'never') for g in (5,15,25,40,60,90)))
    # shoved twice: dead flippers, no kickback, no saver; then all is well again
    e.down=set(); e.go('restore A','poke saver 250'); n=0
    for j in range(24): e.go(*put(*X,0,0)); e.keys({'.'} if j%12<9 else set()); o=e.see(t); n+=o['tilted'] and not n and j or 0
    if j==23 and not o['tilted']: bad.append('two shoves do not tilt')
    e.go('screen build/v/tilt%d.png 2'%t); e.keys({'Z','M'}); [e.see(t) for _ in range(6)]; fl=[int(z.split(':')[1].split()[0],16) for z in e.go('peek flipl 1','peek flipr 1') if ':' in z]
    if any(fl): bad.append('a flipper goes up in a tilt %s'%fl)
    e.go(*put(1.2,4,0,-9)); b=o['balls']; L=[]
    for _ in range(60):
        o=e.see(t); L.append(o)
        if o['state']!=1: break
    if o['state']!=0 or o['balls']!=b-1: bad.append('after a tilt: state %d, balls %d (were %d)'%(o['state'],o['balls'],b))
    e.keys(set()); o=e.see(t)
    if o['tilted']: bad.append('still tilted at the plunger')
    O.append('tilted: flippers %s, ball gone after %d pictures, then state %d, tilted %d'%(fl,len(L),o['state'],o['tilted'])); return NM[t],O,bad
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,range(3)))
    for n,O,b in R: print(n); [print('  ',x) for x in O]; print('   ','WRONG: '+'; '.join(b) if b else 'as it should be')
    sys.exit(any(r[2] for r in R))
