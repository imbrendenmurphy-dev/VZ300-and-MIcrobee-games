"""0.9.16: the curls lie as the wind blows.  A sailor who steers for them and one who holds straight on, the wind held steady: from behind they lie dead ahead; against us they lead from one side
to the other, and that is much the quicker; on a course that is a good slant already they lie ahead.   py tests/wind.py"""
import sys,math; sys.path[:0]=['tools','tests']
import voyage as V, whole as W
from polish import end,put
from concurrent.futures import ThreadPoolExecutor
S=V.S; a=V.SY['sea']; sg=lambda b:(lambda v:v-65536 if v>32767 else v)(b[0]|b[1]<<8)
def one(j):
    way,wind=j; H=20; r=W.Run('good'); r.begin((13,25),(16,255),(11,31)); r.do('poke $%X 0'%(S+10),'poke $%X 0'%(S+18)); r.go('BOAT'); r.tap('FIRE'); r.waitfor('sea'); r.run(150)
    w=H+wind&255; p0x,p0y=2600,2000; put(r,2600,2000 if wind<100 else 2000,H); r.do('poke $%X %d'%(a['wd'],w),'poke $%X %d'%(a['wto'],w),'poke $%X 0'%(a['GUST']+8),'poke $%X 1'%(a['GUST']+9),'poke $%X 0'%a['chain']); T=(round(p0x+1800*math.sin(H*math.pi/128)),round(p0y+1800*math.cos(H*math.pi/128))); r.do(*['poke $%X %d'%(a['TARG']+i,v) for i,v in enumerate((T[0]&255,T[0]>>8,T[1]&255,T[1]>>8))])
    pos=lambda:(lambda b:((b[1]|b[2]<<8),(b[4]|b[5]<<8)))(r.peek(a['bx'],6)); p0=pos(); t0=r.t; tr=[]; top=0; ch=0; caught=0; was=0; unseen=0; new=0
    while r.t-t0<2000:
        r.do('poke $%X 200'%(a['wtime']+1)); g=r.peek(a['GUST'],9); hd=r.peek(a['hd']+1)[0]; c=r.peek(a['chain'])[0]; ang=sg(g[4:6]); q=math.dist(pos(),p0)
        off=(hd-H+128)%256-128; tr.append(off); ch+=c
        if g[8] and not was: new+=1; unseen+=abs(ang)>126
        if was and not g[8] and sg(g[6:8])<30: caught+=1
        was=g[8]; aim=ang if way=='curls' and g[8] else (0 if way=='curls' else -off*4)
        k=set() if abs(aim)>70 else {'FIRE'}
        if aim>8: k|={'RIGHT'}
        if aim<-8: k|={'LEFT'}
        r.hold(k); r.run(4)
        if r.where()!='sea': break
    p=pos(); h=H*math.pi/128; made=(p[0]-p0[0])*math.sin(h)+(p[1]-p0[1])*math.cos(h); side=sum(1 for x,y in zip(tr,tr[1:]) if (x>12)!=(y>12) or (x<-12)!=(y<-12))
    if way=='curls' and wind==128: r.do('screen build/t/wind.png 2')
    end(r); return (way,wind,made,min(tr),max(tr),unseen,caught,new),'%-8s wind %3d deg: %4d units made good in %d s; heading %d..%d deg; curls caught %d of %d, %d came up out of sight; %s'%(way,wind*360//256,made,(r.t-t0)//50,min(tr)*360//256,max(tr)*360//256,caught,new,unseen,''.join('L' if x<-12 else 'R' if x>12 else '.' for x in tr[::12]))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: q=list(ex.map(one,[(w,d) for d in (0,64,96,128) for w in ('curls','straight')]))
    for _,t in q: print(t)
    D={v[:2]:v[2:] for v,_ in q}; c=lambda d:D['curls',d]
    assert all(v[3]==0 for (w,_),v in D.items() if w=='curls'),'a curl out of sight'
    assert c(0)[2]-c(0)[1]<12 and c(96)[2]-c(96)[1]<24 and c(64)[2]-c(64)[1]<48,'to and fro without need'
    assert c(128)[1]<-20 and c(128)[2]>20 and c(128)[0]>1.8*D['straight',128][0] and c(0)[0]>1.2*c(128)[0]; print('all of it done')
