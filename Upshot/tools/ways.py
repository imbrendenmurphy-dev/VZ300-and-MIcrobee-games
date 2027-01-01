"""The ball's way over each table, for the films: the show's (show.py, 192 pictures, 16.7 a second) and the one while a table is being chosen (160 pictures, 25 a second, in the game's own pictures)."""
import math,numpy as np
import fxdots
T_=2*math.pi; N=192
def pchip(x,y,t):
    h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x)); m[1:-1]=np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0); m[0]=d[0]; m[-1]=d[-1]
    i=np.clip(np.searchsorted(x,t,'right')-1,0,len(h)-1); s=(np.clip(t,x[0],x[-1])-x[i])/h[i]; return y[i]*(1+2*s)*(1-s)**2+m[i]*h[i]*s*(1-s)**2+y[i+1]*s*s*(3-2*s)+m[i+1]*h[i]*s*s*(s-1)
def spline(P,n):
    """through the points (x, y, z, picture) -> n places"""
    P=np.array(P,float); t=np.arange(n); return np.stack([np.interp(t,P[:,3],P[:,k]) if k==2 else pchip(P[:,3],P[:,k],t) for k in range(3)],1)
def way(t):
    """-> points, and what happens: (picture, kind of fxdots, x, y or None: at the ball)"""
    import table; k=t.KEY
    if k=='mine':
        r=table.railpath(t.RAILS[0],.8); n=len(r); ride=[(x,y,z,40+44*j/(n-1)) for j,(x,y,z) in enumerate(r)][::3]+[(15.6,11.6,0,85)]; B=t.BUMPERS
        return [(7,8,0,0),(7.3,8.4,0,8),(4.1,12.5,0,34)]+ride+[(13.2,8.6,0,98),(11.6,8,0,104),(10.4,24.5,0,122),(10.3,28.6,0,127),(7.1,29.4,0,132),(8.4,27,0,137),(10.5,29.2,0,142),(6.9,29,0,148),(7.4,26.3,0,153),(12,20,0,166),(12.6,18.2,0,172),(8.4,17.9,0,182),(8.1,18.2,0,191)],\
               [(84,3,None,0),(98,2,None,0),(127,4)+B[1][:2],(132,4)+B[0][:2],(142,4)+B[1][:2],(148,4)+B[0][:2],(172,3,None,0),(184,7,8.1,19.8),(188,5,8.1,19.8)]
    if k=='mars':
        o=[(4.9+2.6*math.cos(a),21.6+2.6*math.sin(a),0,38+q*3.1) for q,a in enumerate(np.arange(-.6,8.2,.45))]
        return [(9,8,0,0),(7,11.6,0,14),(7,17,0,28)]+o+[(5.6,24,0,102),(8.6,24.5,0,112),(6.9,23,0,120),(9.6,24.4,0,128),(13.2,27.2,0,142),(14,27.9,0,146),(11.6,26.6,0,156),(9.3,26.4,0,170),(9.1,27.9,0,191)],\
               [(q,8,4.9,21.6) for q in range(30,96)]+[(112,3,None,0),(128,3,None,0),(146,4,15.3,29.2),(172,6,9.1,31),(182,5,9.1,31)]
    r=table.railpath(t.RAILS[0],.5); n=len(r); ride=[(x,y,z,26+38*j/(n-1)) for j,(x,y,z) in enumerate(r)][::2]+[(2.6,12.4,0,65)]
    return [(7.4,8.6,0,0),(5.4,13,0,22)]+ride+[(4.5,10.8,0,76),(6.6,8.6,0,84),(6.5,19.5,0,100),(7.6,17,0,106),(9.6,19.5,0,114),(9.3,16,0,122),(9.1,14.6,0,130),(9.1,14.6,0,138),(10.8,19,0,146),(11.5,24.2,0,156),(9.8,26.2,0,162),(11.7,24.8,0,170),(9.2,26.2,0,178),(7.2,24,0,191)],\
           [(66,6,None,0),(100,3,None,0),(114,3,None,0)]+[(q,9,None,0) for q in range(126,140)]+[(146,3,None,0),(156,4,13.8,25.6),(162,5,9.1,27),(170,4,13.8,25.6),(178,5,9.1,27),(190,4,4.4,25.6)]
def eye(t,w):
    """the camera after the ball"""
    n=len(w); c=w[0,:2].copy(); v=np.zeros(2); P=[]
    for i in range(n):
        k=min(n-1,i+4); v=v*.55+(w[k,:2]-c)*.1; c=c+v; p=list(t.near(min(max(c[0],4),15),min(max(c[1]+1.4,7.5),t.H-5))); p[2]*=1+.12*math.sin(i*.05); p[4]+=.16*math.sin(i*.037+1); P.append(tuple(p))
    return P
def paint(t,a,p,w,i,ev,turn):
    """the ball, its shadow and whatever goes off, into the picture a seen from p; i = which place of the way w"""
    import lettering,table; R,F=table.R,table.F; yy,xx=np.mgrid[0:56,0:128]; x,y,z=w[i]; sx,sy,d=table.project(p,x,y,0); r=R*F/d/2; cols=(1,0) if t.LATCH==9 else (3,2)
    m=((xx+.5-sx-r*.5)/r)**2+((yy+.5-sy-r*.1)*1.5/(r*.75))**2<1; a[m&((xx+yy)%2==0)]=t.SHADE; sx,sy,d=table.project(p,x,y,z+R); lettering.ball(a,sx,sy,R*F/d/2,turn,t.BALL,rim=None if t.LATCH==9 else 2)
    for q in ev:
        at,k,u,v=q
        if k in (8,9):                                      # those go on and on: one picture of each
            if at!=i: continue
            age=i%8
        else: age=i-at
        if not 0<=age<len(fxdots.KINDS[k-1]): continue
        if u is None: u,v=w[min(at,len(w)-1),:2] if k!=9 else w[i,:2]
        px,py,d=table.project(p,u,v,0); fxdots.burst(a,k,age,px,py,cols,min(1.,13/d))
        if k==8:                                            # dots run from the ball to what pulls
            for s in range(7): f=(s+i%4/4)/7; X,Y=int(sx+(px-sx)*f),int(sy+(py-sy)*f); 0<=X<127 and 0<=Y<55 and a.__setitem__((slice(Y,Y+2),slice(X,X+2)),cols[s%2])
def rolled(w): return np.concatenate([[0],np.cumsum(np.hypot(*np.diff(w[:,:2],axis=0).T))])*1.6
# ---------------------------------------------------------------- while a table is being chosen
HOLD,IN,OUT,SPEED=10,26,30,1.2
def places(t):
    import table; w=spline(way(t)[0],N); P=eye(t,w); n=table.NFLY; o=[]
    for i in range(n):
        k=min(N-1,max(0,int((i-HOLD-IN*.5)*SPEED))); e=table.sm((i-HOLD)/IN)*table.sm((n-4-i)/OUT); o.append((k,t.FAR if e==0 else table.mix(t.FAR,P[k],e)))
    return w,o
def fly(t,at):
    import table; return [(at['fly']+i//4%table.PHASES+table.PHASES*(i//5&1),p,table.NOCUT) for i,(_,p) in enumerate(places(t)[1])]
def alive(t,f,at):
    import table,moments; w,o=places(t); ev=way(t)[1]; ro=rolled(w); u0=4+len(t.RTY)*len(table.RTX)*table.ZN
    with open(f,'r+b') as h:
        for i,(k,p) in enumerate(o):
            h.seek((u0+i)*2048); b=np.frombuffer(h.read(1792),np.uint8).reshape(56,32); a=np.zeros((56,128),int)
            for q in range(4): a[:,q::4]=b>>(6-2*q)&3
            if p==t.FAR: t.stamp(a)
            paint(t,a,p,w,k,ev,ro[k]); h.seek((u0+i)*2048); h.write((a[:,0::4]<<6|a[:,1::4]<<4|a[:,2::4]<<2|a[:,3::4]).astype(np.uint8).tobytes())
        h.seek(at*2048)
        for a in moments.all_(t.KEY): b=h.tell(); h.write((a[:,0::4]<<6|a[:,1::4]<<4|a[:,2::4]<<2|a[:,3::4]).astype(np.uint8).tobytes()); h.seek(b+2048)
