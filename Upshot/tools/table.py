"""The tables: layout, colours, height maps for the renderer, distance maps for the ball, the camera at every place, the films.
Every table is a class of its own; what they share (flippers at the bottom, outer lanes, plunger lane, dome) is in Table."""
import numpy as np, math, lettering
R=.6; CX=9.1; S=12; Y0=-3; HIGHY=40; MW=24*S; MH=(HIGHY-Y0)*S; F=300.
MN='VOID FLOOR FLOOR2 LINE WALL WSIDE BUMP BSIDE BLIT LOFF LON TGT TSIDE HOLE FLIP FSIDE ART DARK RUB LAMP GOLD'.split(); M={n:i for i,n in enumerate(MN)}
SIDE=dict(WALL='WSIDE',BUMP='BSIDE',BLIT='BSIDE',TGT='TSIDE',LON='TSIDE',FLIP='FSIDE',RUB='WSIDE',HOLE='WSIDE',DARK='WSIDE',FLOOR2='WSIDE')
mir=lambda q:[(2*CX-x,y) for x,y in q]
arc=lambda cx,cy,a,b,t0,t1,n=16:[(cx+a*math.cos(t0+(t1-t0)*i/n),cy+b*math.sin(t0+(t1-t0)*i/n)) for i in range(n+1)]
PI=math.pi; FY,FX,FLEN,FR,REST,UP,FPOS=5.2,5.95,2.3,.28,-.48,.5,8
SLING=[(3.6,11.5),(3.6,8.8),(5.5,7.5)]; GUIDE=[(1.62,11.5),(1.62,7.4),(5.6,5.5)]; KICK=(.8,2*CX-.8)
sm=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1)); lerp=lambda a,b,u:a+(b-a)*u
def segd(x,y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    if dx*dx+dy*dy<1e-9: return np.hypot(x-a[0],y-a[1])
    u=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1); return np.hypot(x-a[0]-u*dx,y-a[1]-u*dy)
def flipper(x,y,k): a=REST+(UP-REST)*k/(FPOS-1); return segd(x,y,(0,0),(FLEN*math.cos(a),FLEN*math.sin(a)))-FR-R
def railpath(P,step):
    P=np.array(P,float); g=lambda k:P[min(max(k,0),len(P)-1)]; out=[]
    for i in range(1,len(P)):
        a,b,c,d=g(i-2),g(i-1),g(i),g(i+1); u=np.arange(0,1,.004)[:,None]; q=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3); q[:,2]=np.maximum(q[:,2],0); out.append(q)
    q=np.concatenate(out+[P[-1:]]); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); t=np.append(np.arange(0,s[-1]-.3,step),s[-1]); return np.stack([np.interp(t,s,q[:,k]) for k in range(3)],1)
X,Y=np.meshgrid((np.arange(MW)+.5)/S-2,(np.arange(MH)+.5)/S+Y0)
def inside(q):
    c=np.zeros(X.shape,bool); j=len(q)-1
    for i in range(len(q)):
        (x1,y1),(x0,y0)=q[i],q[j]
        if y1!=y0: c^=((y1>Y)!=(y0>Y))&(X<(x0-x1)*(Y-y1)/(y0-y1)+x1)
        j=i
    return c
def put(hm,w,z,n): hm[0][w]=z; hm[1][w]=M[n]
def disc(hm,x,y,r,z,n,i=0): d=np.hypot(X-x,Y-y); put(hm,(d<r)&(d>=i),z,n)
def line(hm,a,b,r,n): put(hm,segd(X,Y,a,b)<r,0,n)
def sectors(hm,x,y,r0,r1,n,turn,z,c,twist=0.):
    """n blades round a place, each half of its share; turn: in shares; twist: shares a unit outwards"""
    d=np.hypot(X-x,Y-y); t=np.arctan2(Y-y,X-x)/(2*PI)*n+turn+d*twist; put(hm,(d<r1)&(d>=r0)&(t%1<.5),z,c)
def arrow(hm,x,y,a,n):
    c,s=math.cos(a),math.sin(a); put(hm,inside([(x+u*c-w*s,y+u*s+w*c) for u,w in ((.8,0),(-.35,.52),(-.35,-.52))]),0,n)
copy=lambda hm:[hm[0].copy(),hm[1].copy()]
def basis(p):
    tx,ty,d,pi,ya=p; cy,sy,cp,sp=math.cos(ya),math.sin(ya),math.cos(pi),math.sin(pi); f=(sy*cp,cy*cp,-sp); r=(cy,-sy,0.); u=(sy*sp,cy*sp,cp); return f,r,u,(tx-f[0]*d,ty-f[1]*d,-f[2]*d)
def project(p,x,y,z):
    f,r,u,c=basis(p); q=(x-c[0],y-c[1],z-c[2]); dot=lambda a:sum(i*j for i,j in zip(a,q)); d=dot(f); return 64+dot(r)*F/d/2,28-dot(u)*F/d/3,d
def mix(a,b,z): q=[lerp(i,j,z) for i,j in zip(a,b)]; q[2]=math.exp(lerp(math.log(a[2]),math.log(b[2]),z)); return tuple(q)
BTOP=13; YO_=2
CAMX=(5,14); NEARX=NEARY=8; RTX=(5,7.25,9.5,11.75,14); ZN=12; NOCUT=999.; NFLY,NDOOR,NFALL=160,56,100; PHASES=3; SINK=8; CRUMB=50            # PHASES: what moves on a table is drawn so many times, in the rows from ALIVE up, if no more than two sets of flippers vary there; a map's number + 1000 x the phase
pocket=lambda x,y,w,h:[[(x-w,y),(x-w,y+h)]+arc(x,y+h,w,w,PI,0,12)+[(x+w,y)]]
class Table:
    H=36; DT=25.; DIV=22; LATCH=9; GRAV=18; SLINGS=True; BALL=(1,3,0)                # BALL: the colours of its body, stripe and shine
    WALLS=[]; BUMPERS=[]; COILS=[]; SAUCERS=[]; MAGNETS=[]; BARS={}; LAMPS={}; RAILS=[]; LOOPS={}; EXITS=[]; UPPER=[]; DOOR=None; FINALE='fall'; MATS={}; BARZ=.7
    # MAGNETS: x, y, kind (0 pulls, 1 catches).  UPPER: more flippers: x, y, side (1 left, -1 right).  LOOPS: rail -> which points are the loop
    def __init__(s):
        g2=(lambda q:q,mir); H,DT=s.H,s.DT; s.CAMY=(7.5,H-6.); s.RTY=(H-6.,H-10.,H-14.)
        s.walls=[([(0,-6),(0,DT)]+arc(10,DT,10,H-DT,PI,0,40)+[(20,-6)],1.7,.35),([(18.2,-6),(18.2,s.DIV)],1,.16)]+[(g(GUIDE),.9,.17) for g in g2]+s.WALLS
        if s.SLINGS: s.walls+=[(g(SLING+SLING[:1]),.9,.16) for g in g2]
        s.lamps=dict(s.LAMPS,kick1=(KICK[0],3.4,8),kick2=(KICK[1],3.4,8)); s.IDS=list(s.BARS)+list(s.lamps); s.flips=[(FX,FY,1),(2*CX-FX,FY,-1)]+s.UPPER; assert len(s.IDS)<=32
        s.mats=dict(dict(VOID=(2,),FLOOR=(2,),FLOOR2=(2,3,1),LINE=(0,),WALL=(0,),WSIDE=(3,),BUMP=(1,),BSIDE=(3,),BLIT=(3,1,2),LOFF=(3,),LON=(1,),LAMP=(0,),GOLD=(1,),TGT=(0,1,2),TSIDE=(0,),HOLE=(3,2,2),FLIP=(1,),FSIDE=(0,),ART=(2,0,1),DARK=(3,2,2),RUB=(0,1,2)),**s.MATS)
        # the wide view: the headboard's top at the picture's top, the table's near end at the bottom
        best=min(((abs(project((10,ty,d,.8,0),10,H+.8,BTOP)[1]-1)+abs(project((10,ty,d,.8,0),10,-.8,0)[1]-54.5),ty,d) for ty in np.arange(14,26,.25) for d in np.arange(50,88,.5))); s.FAR=(10,float(best[1]),float(best[2]),.8,0)
    # ---------------------------------------------------------------- what is seen only from far away: a headboard with its name, and the setting.  Colours 0-3; 16+a*4+b chequered; 255 nothing
    INK,FIELD,FRAME=1,3,0
    def scenery(s,g,x,y): pass
    EDGE=0
    def far(s):
        """the headboard (12 dots a unit, from x -8, z -4), its name in the table's own letters; and the ground"""
        bx,bz=np.meshgrid((np.arange(432)+.5)/12-8,(np.arange(204)+.5)/12-4); b=np.full(bx.shape,255,np.uint8); out,inn=s.board(bx,bz); b[((abs(bx-3)<.8)|(abs(bx-17)<.8))&(bz<2)&(bz>-.2)]=s.FRAME; b[out]=s.FRAME; b[inn]=s.FIELD
        w=lettering.sign(s.KEY,s.NAME); h,n=w.shape; u=((bx-10)/.54+n/2).astype(int); v=((11.1-bz)/.94).astype(int); ok=(u>=0)&(u<n)&(v>=0)&(v<h)&(bx>10-n*.27); b[ok&w[np.clip(v,0,h-1),np.clip(u,0,n-1)]]=s.INK
        gx,gy=np.meshgrid((np.arange(540)+.5)/6-35,(np.arange(660)+.5)/6-30); g=np.full(gx.shape,255,np.uint8); s.scenery(g,gx,gy); return b,g
    def board(s,x,z): return (abs(x-10)<17.3)&(z>1)&(z<BTOP),(abs(x-10)<16.6)&(z>2.2)&(z<BTOP-1)
    def stamp(s,a):
        """the name, dot by dot, on a wide picture (56 x 128 colours)"""
        P=[project(s.FAR,10,s.H+.8,z)[1] for z in (2.2,BTOP-1)]; w=lettering.sign(s.KEY,s.NAME); h,n=w.shape; top=round((P[0]+P[1])/2-h/2); x0=64-n//2; q=a[top-1:top+h+1,x0-2:x0+n+2]; q[:]=s.FIELD; q[1:-1,2:-2][w]=s.INK
    def cover(s):
        """from .5 to .5 units: may something that stands in front hide a part of the ball there?  Six bytes a row, the lowest bit first"""
        m=s.base(); [s.bar(m,k) for k in s.BARS if k!='door']; h=m[0]; ny=int((s.H+YO_)*2)+1; out=np.zeros((ny,48),bool); R3=[railpath(r,.25) for r in s.RAILS]
        for j in range(ny):
            for i in range(41):
                x,y=i*.5+.25,j*.5+.25-YO_
                if s.solid(np.float64(x),np.float64(y))<-.45: continue
                c=np.array(basis(s.near(min(max(x,CAMX[0]),CAMX[1]),min(max(y,s.CAMY[0]),s.CAMY[1])))[3]); hit=0
                for dx,z in ((0,.25),(-.4,.5),(.4,.5),(0,1.)):
                    p=np.array([x+dx,y,z]); v=c-p; t=np.linspace(.3,3.4,48)/np.linalg.norm(v); q=p+v*t[:,None]; a,b=((q[:,0]+2)*S).astype(int),((q[:,1]-Y0)*S).astype(int); ok=(a>=0)&(a<MW)&(b>=0)&(b<MH); hit+=bool((h[b[ok],a[ok]]>q[ok,2]).any())
                v=(c-np.array([x,y,.6]))/np.linalg.norm(c-np.array([x,y,.6]))
                for r in R3:
                    u=(r[:,2]-.6)/v[2]; hit+=bool((np.hypot(x+v[0]*u-r[:,0],y+v[1]*u-r[:,1])[r[:,2]>1.3]<1.3).any())
                out[j,i]=hit>0
        return np.packbits(out.reshape(ny,6,8),axis=2,bitorder='little').tobytes()
    def solid(s,x,y):
        d=np.full(np.broadcast(x,y).shape,99.)
        for p,_,_ in s.walls:
            for a,b in zip(p,p[1:]): d=np.minimum(d,segd(x,y,a,b)-.15)
        for a,b,r in s.BUMPERS+s.COILS: d=np.minimum(d,np.hypot(x-a,y-b)-r)
        return d-R
    def art(s,hm): pass
    ALIVE=43
    def moving(s,hm,q):
        """what moves, phase q of 3 (then it is as it was): every table's larger bumpers turn"""
        for x,y,r in s.BUMPERS:
            if r>=1: sectors(hm,x,y,r*.28,r*.74,3,q/3,1.5,'BSIDE')
    def base(s,q=0):
        hm=[np.zeros(X.shape,np.float32),np.zeros(X.shape,np.uint8)]
        tab=(X>0)&(X<20)&((Y<s.DT)|(((X-10)/10)**2+((Y-s.DT)/(s.H-s.DT))**2<1)); put(hm,tab,0,'FLOOR'); s.art(hm); s.floor(hm,q); hm[1][~tab]=M['VOID']
        put(hm,(X>18.2)&tab&(Y<s.DIV)&(Y%3<1.2),0,'ART'); put(hm,tab&(Y<1.4),0,'DARK')
        for x,y,k in s.MAGNETS: disc(hm,x,y,1.7,0,'LOFF',1.35); disc(hm,x,y,.55,0,'LOFF')
        for k in s.lamps: s.lamp(hm,k,'LOFF')
        for p,z,r in s.walls:
            for a,b in zip(p,p[1:]): put(hm,segd(X,Y,a,b)<r,z,'WALL')
        if s.SLINGS:
            for g in (lambda q:q,mir): put(hm,inside(g(SLING)),.9,'RUB')
        for x,y,r in s.BUMPERS: disc(hm,x,y,r,1.5 if r>.8 else 1,'BUMP'); r<1 and disc(hm,x,y,r*.62,1,'BLIT',r*.3)
        for x,y,r in s.COILS: disc(hm,x,y,r,2.1,'TGT'); disc(hm,x,y,r*.45,2.1,'BUMP')
        for x,y in s.SAUCERS: disc(hm,x,y,1.05,.25,'WALL'); disc(hm,x,y,.75,0,'HOLE')
        s.moving(hm,q); return hm
    def floor(s,hm,q): pass
    def lamp(s,hm,k,n):                                     # lit: arrows like the things to hit, round ones not, or they pass for the ball
        x,y,a=s.lamps[k]
        if n=='LON' and a in (0,8,9): n='LAMP'
        if a in (0,8,9): disc(hm,x,y,{0:.48,8:.62,9:.55}[a],0,n)
        else: arrow(hm,x,y,a,n)
    def flippers(s,hm,v):                                   # bit 0: the left ones are up, bit 1: the right ones
        for x,y,d in s.flips: a=UP if (v&1 if d>0 else v>>1) else REST; put(hm,segd(X,Y,(x,y),(x+d*FLEN*math.cos(a),y+FLEN*math.sin(a)))<.32,.85,'FLIP'); disc(hm,x,y,.16,.85,'FSIDE')
    def bar(s,hm,k,z=None): x0,x1,y=s.BARS[k]; put(hm,(X>x0)&(X<x1)&(abs(Y-y)<.25),(.8 if k=='door' else s.BARZ) if z is None else z,'LON' if k=='door' else 'TGT')
    def maps(s):
        """four maps for the flippers; then the things that come and go: (id, base map x4, its map x4, box); then the films' maps"""
        b=s.base(); out=[]; objs=[]
        for v in range(4): m=copy(b); s.flippers(m,v); out.append(m)
        for i,k in enumerate(s.IDS):
            if k in s.BARS: x0,x1,y=s.BARS[k]; box=(x0,y-.3,x1,y+.3,.8)
            else: x,y,a=s.lamps[k]; r=.7 if a in (0,8,9) else .95; box=(x-r,y-r,x+r,y+r,0)
            m=copy(out[0]); s.bar(m,k) if k in s.BARS else s.lamp(m,k,'LON'); objs.append((i,[0]*4,[len(out)]*4,box)); out.append(m)
        at=dict(fly=len(out)); B=[s.base(q) for q in range(PHASES)]
        for lit in (0,1):                                   # (the films that go over the table: phase by phase, then again with its lamps lit)
            for m in B: m=copy(m); s.flippers(m,0); [s.bar(m,k) for k in s.BARS]; lit and [s.lamp(m,k,'LON') for k in s.lamps]; out.append(m)
        at['phase']=len(out)
        for m in B[1:]:
            for v in range(4): n=copy(m); s.flippers(n,v); out.append(n)
        at['door']=len(out)
        if s.DOOR:
            for q in range(SINK):
                m=copy(out[0]); [s.bar(m,k) for k in s.BARS if k!='door']
                if q<SINK-1: s.bar(m,'door',.8*(1-q/(SINK-1)))
                out.append(m)
        at['fall']=len(out); rng=np.random.RandomState(5); cell=rng.rand(MH//24+1,MW//24+1)*9; w=np.kron(cell,np.ones((24,24)))[:MH,:MW]
        for q in range(CRUMB if s.FINALE!='launch' else 1):
            m=copy(out[0])
            if s.FINALE=='fall':                            # from the top down it falls apart
                front=s.H+3-q*(s.H+4)/CRUMB; g=np.maximum(0,Y-front+w-4); m[0][:]=np.where(g>0,np.maximum(0,m[0]-g*.35),m[0]); gone=(g>0)&(m[0]<=0)&(out[0][0]>0); m[1][gone]=M['DARK']; m[1][g>5]=M['VOID']; m[0][g>5]=0
            if s.FINALE=='freeze':                          # ice grows over everything from the edges in
                r=np.maximum(abs(X-CX)/10,abs(Y-s.H/2)/(s.H/2))*12+w*.35; ice=r>14-q*16/CRUMB; m[0][ice]=np.maximum(m[0],.25+w*.12)[ice]; m[1][ice]=M['WALL']
            out.append(m)
        return out,objs,at
    # ---------------------------------------------------------------- the camera
    NEAR,HIGH_,SWAY,TURN=(12.6,.74),(20,.95),.2,.05        # distance and tilt in the open and at the flippers, how far it swings, how much it looks along the ball's side
    def near(s,tx,ty):
        """close to the floor and swinging on the way up; higher and squarer where the flippers are, and a little at the top"""
        f=max(1-sm((ty-10)/9),.35*sm((ty-s.H+10)/4),*[.35*sm(1.6-np.hypot(tx-min(max(x+2*d,CAMX[0]),CAMX[1]),(ty-y-1.5)*.7)/4) for x,y,d in s.UPPER]); return tx,ty,lerp(s.NEAR[0],s.HIGH_[0],f),lerp(s.NEAR[1],s.HIGH_[1],f),(tx-CX)*lerp(s.TURN,.02,f)+lerp(s.SWAY,.02,f)*math.sin((ty-9.5)*PI/11)
    def sees(s,p):
        """bit 0: a left flipper may be in the picture, bit 1: a right one"""
        r=0
        for x0,y0,d in s.flips:
            if abs(p[1]-y0)>18 or r>>(d<0)&1: continue
            if any(-1<=x<129 and -1<=y<57 for a in range(0,7,2) for b in range(7) for z in (0,.85) for x,y,_ in [project(p,x0-.3*d+d*2.9*a/6,y0-1.5+3*b/6,z)]): r|=1 if d>0 else 2
        return r
    def poses(s,at):
        """every picture: (map, pose, where the rails stop); then where each kind begins, and each row's first picture and which flippers vary in it"""
        H=s.H; out=[(v,s.FAR,NOCUT) for v in range(4)]; to=dict(RAILU=len(out))
        for t in s.RTY:
            for x in RTX: n=s.near(x,t); out+=[(0,mix(n,s.FAR,sm((ZN-1-k)/ZN)),NOCUT) for k in range(ZN)]
        to['FLYU']=len(out)
        import ways; out+=ways.fly(s,at)                    # while it is being chosen: down to the ball, after it, and back
        to['DOORU']=len(out)
        if s.DOOR:
            x0,x1,y=s.BARS['door']; x=(x0+x1)/2
            for i in range(NDOOR):                          # up to the bar, round it while it sinks, and in
                u=i/(NDOOR-1); q=min(SINK-1,max(0,int((u-.3)/.35*SINK))); e=sm((u-.7)/.3); out.append((at['door']+q,(x+.5*math.sin(u*3),lerp(lerp(y-7,y-.5,sm(u/.35)),y+1.8,e),lerp(lerp(15,8.5,sm(u/.35)),6,e),lerp(.66,.8,e),s.DOOR*(.75-1.3*sm(u))),NOCUT))
        to['FALLU']=len(out)
        for i in range(NFALL):
            u=i/(NFALL-1)
            if s.FINALE=='fall': ty=lerp(H-4,8,u); sh=.25*math.sin(i*2.1); p=(at['fall']+min(CRUMB-1,int(u*CRUMB)),(CX+sh+2*math.sin(u*9),ty,lerp(15,20,u),lerp(.8,.7,u),.25*math.sin(u*7)+.02*math.sin(i*1.7)),H+1-u*(H+2))
            elif s.FINALE=='freeze': p=(at['fall']+min(CRUMB-1,int(u*CRUMB)),(CX,lerp(H-8,H*.45,sm(u)),lerp(13,H*1.7,sm(u)),lerp(.7,.95,u),.8*(1-sm(u))),NOCUT)
            else: e=u*u; p=(at['fall'],(CX+.12*math.sin(i*2.3)*(1-u),lerp(H-6,H*.5,sm(u)),lerp(12,175,e),lerp(.75,1.5,sm(u*1.3)),-5.5*e),NOCUT)     # off into the sky, turning
            out.append(p)
        import moments
        for n,_ in moments.FILMS[s.KEY]: to[n]=len(out); out+=[(at['fly'],s.FAR,NOCUT)]*moments.N[n]          # (painted afterwards: ways.alive)
        to['NEARU']=len(out); nx=(CAMX[1]-CAMX[0])*NEARX+1; ny=int((s.CAMY[1]-s.CAMY[0])*NEARY)+1; rows=[]
        for j in range(ny):
            ps=[s.near(CAMX[0]+i/NEARX,s.CAMY[0]+j/NEARY) for i in range(nx)]; m=0
            for p in ps[::6]: m|=s.sees(p)
            n=PHASES if m<3 and j>=s.ALIVE else 1; rows.append((len(out),m,n)); out+=[(v+1000*q,p,NOCUT) for q in range(n) for p in ps for v in ((0,),(0,1),(0,2),(0,1,2,3))[m]]
        assert len(out)<65536; return out,to,rows
# ================================================================ the tables
class Mine(Table):
    """An old-fashioned one: three bumpers, a bank of targets, a cart track, and a shaft behind a door."""
    NAME='THE MINE'; KEY='mine'; FLOORC=2; SHADE=3
    def board(s,x,z): e=17+.5*np.sign(np.sin(z*1.9)); return (abs(x-10)<e)&(z>1)&(z<BTOP)&(abs(z-7)>-1),(abs(x-10)<e-.7)&(z>2)&(z<BTOP-1)
    WALLS=[([(12,16.2),(18.2,17)],1,.18),([(0,15.6),(1.5,14.2)],1,.18)]+[(p,1,.18) for p in pocket(8.1,19.6,1.7,3)]; BUMPERS=[(5,28.3,1.3),(12.2,28.3,1.3),(8.6,31.2,1.3)]; SAUCERS=[(8.1,22)]
    BARS=dict(door=(6.65,9.55,19.6),d1=(12.5,13.8,15.6),d2=(14.3,15.6,15.6),d3=(16.1,17.4,15.6),post=(8.5,9.7,3.2)); DOOR=1
    LAMPS=dict(shaft=(8.1,17.6,1.57),cart=(3.9,12.3,1.75))
    RAILS=[[(3.5,14.2,0),(3.2,16.2,1.2),(2.2,19.5,2.7),(1.7,22.5,3.3),(3.2,25.2,3.4),(8.5,25.9,3.4),(14,25.2,3.3),(16.9,22.5,3.1),(17.3,18.8,2.5),(16.9,15.4,1.6),(15.7,12.4,.4),(15.6,11.6,0)]]; EXITS=[(0,-7)]
    def scenery(s,g,x,y):                                   # a cave: rock at both sides, and gold in it
        e=17+2.2*np.sin(y*.42)+1.4*np.sin(y*1.1+1); d=abs(x-10); g[d>e]=3; g[(d>e)&(d<e+1)]=0
        for a,b in ((-10.5,6),(-12,21),(-14,34),(31,1),(32,16),(33,29),(-13.5,48),(35,43)): q=abs(x-a)+abs(y-b)*.7; g[q<1.5]=1
    def floor(s,hm,q):                                      # a belt that carries sleepers up to the shaft; a winding wheel and its rope; gold that glints
        for x in (8,10.2): line(hm,(x,8.5),(x,15.5),.11,'ART')
        for y in np.arange(9,15.6,1.3): line(hm,(7.5,y+q*1.3/3-.43),(10.7,y+q*1.3/3-.43),.13,'ART')
        x,y,r=13.9,22.6,1.9; disc(hm,x,y,r,0,'LINE',r-.24); disc(hm,x,y,.42,0,'LINE')
        for k in range(3): t=(k+q/3)*PI/3; c,n=math.cos(t)*r,math.sin(t)*r; line(hm,(x-c,y-n),(x+c,y+n),.09,'LINE')
        line(hm,(x-.4,y+r),(9.9,y+r+.5),.07,'LINE')
        for k,(a,b) in enumerate(((3.3,20.6),(16.4,26.6),(5.6,33),(12.6,33.3),(4.4,23.2),(15.9,30.6))):
            u=(.75,.45,.2)[(k+q)%3]; put(hm,(abs(X-a)+abs(Y-b)<u),0,'GOLD')
class Mars(Table):
    """Low gravity.  Wells that pull, two craters joined to each other, a saucer that flies to and fro, a second flipper high on the left."""
    NAME='RED PLANET'; KEY='mars'; GRAV=9; DT=24.; DIV=20; SLINGS=False; BALL=(1,0,0); FINALE='launch'; SWAY=-.3; NEAR=(13.4,.7)
    ALIVE=109
    MATS=dict(FLOOR=(3,),FLOOR2=(3,2,1),LINE=(1,),WALL=(0,),WSIDE=(2,),BSIDE=(2,),BLIT=(1,3,2),LOFF=(2,),TSIDE=(2,),HOLE=(2,),FSIDE=(2,),ART=(3,2,1),DARK=(2,3,2),TGT=(1,),RUB=(0,1,2),GOLD=(0,))
    BUMPERS=[(16.2,23.2,1.5),(3.9,11,.65),(14.3,11,.65),(15.3,29.2,1.1)]; SAUCERS=[(15.5,16.4),(3,28.6),(9.1,31.4)]; MAGNETS=[(4.9,21.6,0),(13.3,21.6,0)]
    WALLS=[(p,1,.18) for p in pocket(9.1,29,1.7,3)]+[([(0,18.2),(1.6,16.9)],1,.18)]; UPPER=[(1.9,16.6,1)]
    BARS=dict(door=(7.65,10.55,29),u1=(3.4,5,25.4),u2=(8.3,9.9,25.4),u3=(13.2,14.8,25.4)); DOOR=-1
    LAMPS=dict(pad=(9.1,27.2,1.57),well1=(4.9,21.6,9),well2=(13.3,21.6,9))
    FIELD,FRAME=2,3; FLOORC=3; SHADE=2
    def board(s,x,z): q=np.maximum(abs(x-10)-12.5,0)/5.8; r=abs(z-7)/6; e=q**2+r**2; return (e<1)&(z>1)&(z<BTOP),(np.maximum(abs(x-10)-12.5,0)/5.2)**2+(r*1.2)**2<1
    def scenery(s,g,x,y):                                   # space: stars, and a world with a ring
        rng=np.random.RandomState(8)
        for k in range(46): a,b=rng.uniform(-33,53),rng.uniform(-10,75); g[(abs(x-a)<.32)&(abs(y-b)<.45)]=(1,0,1)[k%3]
        a,b=-13,33; u,v=x-a,(y-b)*.72; q=np.hypot(u,v); w=u*.94+v*.34; h=v*.94-u*.34; g[q<5]=255; ring=np.hypot(w,h*3.4); g[(ring<8.6)&(ring>6.6)]=1; g[(q<4)&~((ring<8.6)&(ring>6.6)&(h<0))]=0
        a,b=33.5,10; q=np.hypot(x-a,(y-b)*.72); g[q<2.6]=3
    def art(s,hm):
        for x,y,r in ((6,17.6,1.1),(12.4,18,.8),(16.2,24,1.2),(2.2,13,1),(11.6,10.6,.9),(6.9,11,.6),(9,23.6,1.2),(5.6,32.4,.8),(13,33,.7)): disc(hm,x,y,r,0,'ART'); disc(hm,x-.12*r,y+.12*r,r*.6,0,'FLOOR')
    def floor(s,hm,q):                                      # the wells turn, and lights run up to the launch pad
        for x,y,_ in s.MAGNETS: sectors(hm,x,y,.8,1.9,3,-q/3,0,'LOFF',.55)
        for x in (6.9,11.3):
            for k in range(6): disc(hm,x,23.3+k,.24 if (k-q)%3 else .33,0,'DARK' if (k-q)%3 else 'GOLD')
class Blizzard(Table):
    """Snow: a wall of ice to break, wind, a whirlwind that catches the ball, a loop, a tower, a second flipper on the right."""
    NAME='BLIZZARD'; KEY='bliz'; LATCH=0x19; DIV=21; BALL=(3,2,3); BARZ=.45; FINALE='freeze'; SWAY=.26; NEAR=(12.8,.68)
    ALIVE=109
    MATS=dict(VOID=(1,),FLOOR=(0,),FLOOR2=(0,1,1),LINE=(1,),WALL=(1,),WSIDE=(2,),BUMP=(3,),BSIDE=(2,),BLIT=(1,),LOFF=(1,),LON=(3,),LAMP=(2,),TGT=(1,),TSIDE=(2,),HOLE=(2,1,2),FLIP=(3,),FSIDE=(2,),ART=(0,1,1),DARK=(1,0,2),RUB=(1,0,2))
    BUMPERS=[(4.4,25.6,1.1),(13.8,25.6,1.1)]; COILS=[(9.1,28.2,1.3)]; MAGNETS=[(9.1,14.6,1)]; UPPER=[(16.3,16.4,-1)]
    WALLS=[([(18.2,18),(16.6,16.7)],1,.18),([(0,15.6),(1.5,14.2)],1,.18)]
    BARS={'b%d'%(i+1):(3.4+3*i,6.1+3*i,20.5) for i in range(4)}; LAMPS=dict(whirl=(9.1,14.6,9),loop=(5.5,11.9,1.6),tower=(9.1,25.4,1.57),gustl=(7.5,10.2,3.14),gustr=(10.7,10.2,0.01))
    RAILS=[[(5.3,13.7,0),(5.2,15.2,.4)]+[(5-.9*t/8,17+1.7*math.sin(t*PI/4),2.3-1.7*math.cos(t*PI/4)) for t in range(9)]+[(3.7,18.8,.9),(2.7,19.1,1.1),(2.1,17.6,1),(2.4,14.6,.5),(2.6,12.4,0)]]; LOOPS={0:(1.9,12.4)}; EXITS=[(0,-7)]
    INK,FIELD,FRAME=3,0,2; FLOORC=0; SHADE=1
    def board(s,x,z): o=(abs(x-10)<17)&(z>1.2-1.1*(np.sin(x*2.3)>.3))&(z<BTOP-.7+.6*np.sin(x*.9)); return o,(abs(x-10)<16.3)&(z>2.2)&(z<BTOP-1+.6*np.sin(x*.9))
    def scenery(s,g,x,y):                                   # snow all round, and fir trees
        d=abs(x-10); g[(d>13.5+1.5*np.sin(y*.3))|(y>52+3*np.sin(x*.25))]=0
        for a,b,h in ((-9,0,7),(-13,13,8),(-10.5,27,8),(-15,40,9),(29.5,2,7),(33,15,8),(30.5,28,8),(35,41,9)):
            for k in range(3): z=b+1.5+k*h*.26; t=(y-z)/(h*.42); g[(t>0)&(t<1)&(abs(x-a)<(1-t)*(3-k*.65))]=2
            g[(abs(x-a)<.45)&(y>b)&(y<b+1.6)]=3
    def floor(s,hm,q):                                      # flakes that turn, and the whirlwind
        for x,y,r in ((13.4,18,1.3),(4.9,31.2,1.4),(13.4,31.2,1.4),(4.2,22.8,1),(14.4,22.9,1)):
            for k in range(6):
                t=k*PI/3+.52+q*PI/9; c,n=math.cos(t),math.sin(t); line(hm,(x,y),(x+c*r,y+n*r),.1,'LINE')
                if r>1.1:
                    for e in (-.7,.7): line(hm,(x+c*r*.6,y+n*r*.6),(x+c*r*.6+math.cos(t+e)*.42,y+n*r*.6+math.sin(t+e)*.42),.08,'LINE')
        sectors(hm,9.1,14.6,.8,1.9,3,-q/3,0,'LINE',.55)
    def moving(s,hm,q):                                     # and the tower's light goes round
        Table.moving(s,hm,q); x,y,r=s.COILS[0]; sectors(hm,x,y,r*.45,r*.92,2,q/3,2.1,'FLIP')
TABLES=[Mine,Mars,Blizzard]
