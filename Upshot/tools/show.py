"""The films with recorded sound: the attract show, the page for a name, the three sound outputs, the jackpots.  16.7 pictures a second, 128 x 56 dots of 4 colours; 32 pictures a bar (music.py).
py tools/show.py [film ...] -> build/show_*.png, a sheet of each"""
import sys,os,subprocess,zlib,math,inspect,numpy as np
sys.path.insert(0,'tools')
from table import *; from lettering import *; import lettering as Lt,ways,fxdots; from ways import spline,pchip
GL="0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
GF=dict(zip(GL,"""75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
def small(a,s,x,y,c=0,bg=None):
    """the panel's letters, as they are; x None: in the middle"""
    if x is None: x=64-len(s)*2
    if bg is not None: a[max(0,y-1):y+6,max(0,x-1):x+len(s)*4]=bg
    for i,ch in enumerate(s):
        for r,d in enumerate(GF[ch]):
            for k in range(3):
                if int(d)>>(2-k)&1 and 0<=y+r<56 and 0<=x+i*4+k<128: a[y+r,x+i*4+k]=c
SRC=open('tools/show.py').read(); YY,XX=np.mgrid[0:56,0:128]
blank=lambda c=2:np.full((56,128),c)
ease=lambda u:sm(u)
# ---------------------------------------------------------------- the tables themselves, traced (Rast.cs)
def trace(t,maps,poses,nm):
    import render; render.raster(); b='build/show_'+nm; f=open(b+'.maps','wb'); i4=lambda *v:f.write(np.array(v,np.int32).tobytes()); i4(len(maps),MH,len(MN),M['LINE'],0)
    for n in MN: q=t.mats[n]; i4(M[SIDE.get(n,n)],q[0],q[1] if len(q)>1 else 0,q[2] if len(q)>1 else 0)
    i4(t.mats['WALL'][0],t.mats['WSIDE'][0],len(t.RAILS))
    for k,r in enumerate(t.RAILS):
        p=railpath(r,.12).astype(np.float32); lo=hi=-1
        if k in t.LOOPS: mid=int(p[:,2].argmax()); lo,hi=mid-45,mid+45
        i4(lo,hi,len(p)); f.write(p.tobytes())
    i4(0)
    for h,m in maps: f.write(h.tobytes()); f.write(m.tobytes())
    bd,gr=t.far(); f.write(np.float32(t.H+.8).tobytes()); f.write(bd.tobytes()); f.write(gr.tobytes()); f.close()
    np.array([(c,)+tuple(v)+(u,) for c,v,u in poses],np.float32).tofile(b+'.poses'); subprocess.run([os.path.abspath('build/Rast.exe'),b+'.maps',b+'.poses',b+'.bin'],check=True,capture_output=True)
    q=np.fromfile(b+'.bin',np.uint8).reshape(-1,2048)[:,:1792].reshape(-1,56,32); [os.remove(b+e) for e in ('.maps','.poses','.bin')]; a=np.zeros((len(q),56,128),int)
    for i in range(4): a[:,:,i::4]=q>>(6-2*i)&3
    return a
def tour(t,caps,nm,n=192):
    """the ball on its way over the table (ways.py), the camera after it; whatever it strikes goes off"""
    pts,ev=ways.way(t); w=spline(pts,n); ro=ways.rolled(w); M_=[]
    for z in range(6): m=t.base(z%3); t.flippers(m,0); [t.bar(m,k) for k in t.BARS if k!='post']; z>2 and [t.lamp(m,k,'LON') for k in t.lamps]; M_.append(m)
    P=ways.eye(t,w); hit={q[0] for q in ev if q[1] in (4,5,7)}
    for i in range(n):                                      # it jolts when something great is struck
        k=min([i-h for h in hit if 0<=i-h<5],default=9)
        if k<5: p=list(P[i]); p[0]+=(.3,-.3,.2,-.15,.1)[k]; p[2]*=(.93,.95,.97,.98,.99)[k]; P[i]=tuple(p)
    a=trace(t,M_,[(i//3%3+3*(i//4%2),P[i],NOCUT) for i in range(n)],nm); ink,bk=(0,2) if t.LATCH==9 else (3,0)
    for i in range(n):
        ways.paint(t,a[i],P[i],w,i,ev,ro[i])
        for s,t0,t1 in caps: t0<=i<t1 and small(a[i],s,None,49,ink,bk)
    return a
# ---------------------------------------------------------------- the show
def bulbs(a,i,c=(1,3)):
    """lights round the edge, running with the beat"""
    P=[(x,0) for x in range(2,128,6)]+[(125,y) for y in range(4,54,5)]+[(x,54) for x in range(122,0,-6)]+[(0,y) for y in range(50,2,-5)]
    for k,(x,y) in enumerate(P): a[y:y+2,x:x+3]=c[0] if (k-i//4)%4==0 else c[1]
def logo(a,i,show=99,shine=None,y=12):
    m=chrome(a,'UPSH_T',63,y,2.75,3.7,8.4,2.4,slant=.12,lift=lambda k:k*1.5,show=show,shine=shine)
    return m
LOGO_O=(94.,0.)
def rays(a,i,c=3,cx=64,cy=28,w0=14):
    for s in range(18): an=s*math.pi/9+i*.03; d=(XX-cx)*math.sin(an)-(YY-cy)*1.5*math.cos(an); w=(XX-cx)*math.cos(an)+(YY-cy)*1.5*math.sin(an); a[(abs(d)<w*.06)&(w>w0)]=c
def tunnel(i,z,c=(2,3,0,1),sway=1.):
    """into a turning tube of panels, hoops and lights; z = how far in"""
    cx,cy=64+14*sway*math.sin(i*.09),28+7*sway*math.sin(i*.13+1); X,Y=XX+.5-cx,(YY+.5-cy)*1.5; q=np.hypot(X,Y); d=900/np.maximum(q,1)/12; an=np.arctan2(Y,X)+i*.035+d*.12*sway; dep=d*1.6+z; seg=np.floor(an/(2*math.pi)*12).astype(int); a=np.where((seg+np.floor(dep/2).astype(int))%2==0,c[0],c[1]); a[(dep%4<.5)]=c[2]
    l=(seg%3==0)&(dep%4>1.6)&(dep%4<2.6); a[l]=c[3]; far=q<9; a[far]=c[0]; a[(q<13)&~far&(bay()<.5)]=c[0]; return a,cx,cy
def streaks(a,i,cx,cy,n=16,c=(1,0)):
    for k in range(n):
        an=k*2.4+.3; u=((i*.045+k*.37)%1)**2; r0,r1=12+80*u,14+98*u
        for r in np.arange(r0,r1,.7):
            x,y=int(cx+r*math.cos(an)),int(cy+r*math.sin(an)/1.5)
            if 0<=x<128 and 0<=y<56: a[y,x]=c[k%2]
MARK=None
def mark():
    """the title's letters by themselves (9 nothing), and which letter each dot is of"""
    global MARK
    if MARK is None:
        g=blank(9); logo(g,0); w=np.full((56,128),9)
        for k in range(6):
            q=blank(9); chrome(q,'UPSH_T',63,12,2.75,3.7,8.4,2.4,slant=.12,lift=lambda z:z*1.5,show=k+1); w[(q!=9)&(w==9)]=k
        MARK=g,w
    return MARK
def letter(a,k,scale,dx=0.,dy=0.):
    """letter k of the title, so many times as large, about its own middle"""
    g,w=mark(); ys,xs=np.where(w==k); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; u=np.round((XX-cx-dx)/scale+cx).astype(int); v=np.round((YY-cy-dy)/scale+cy).astype(int); ok=(u>=0)&(u<128)&(v>=0)&(v<56); q=np.full((56,128),9); q[ok]=np.where(w[v[ok],u[ok]]==k,g[v[ok],u[ok]],9); m=q!=9; a[m]=q[m]; return cx,cy
def intro():
    """the plunger; up it goes, through the tube; the letters come down one by one"""
    out=[]; spin=0
    for i in range(192):
        a=blank()
        if i<68:
            sc=0 if i<64 else (i-64)*9; jig=(i%2)*(1.4 if i>40 else 0)
            for s in (-1,1):
                e=64+s*(30+(YY)*.28); m=(s*(XX-e)>0); a[m&(s*(XX-e)<5)]=0; a[m&(s*(XX-e)>=5)]=3; h=(YY-sc)%22; a[m&(s*(XX-e)>=8)&(h<4)]=1 if i//4%2 or i<16 else 0; a[m&(s*(XX-e)>=5)&(s*(XX-e)<7)]=2
            for k in range(3): yy=(k*26+sc-i*(i>16))%78-12; h=abs(XX-64)*.55+yy; a[(YY>h)&(YY<h+4)&(abs(XX-64)<15)]=0 if (i//4+k)%3==0 else 3
            cy=30+ease(i/56)*9+jig if i<64 else 39-(i-63)*13; spin+=.03+i*.002; py=min(cy,45)+13
            if i<64:
                a[(abs(XX-64)<15)&(YY>=py)&(YY<py+4)]=1; a[(abs(XX-64)<15)&(YY>=py+3)&(YY<py+4)]=3
                for k in range(8): yy=py+4+k*(56-min(py,54))/8; a[(abs(XX-64)<9-(k%2)*2)&(YY>=yy)&(YY<yy+1.2)]=0
            ball(a,64,cy,17,spin)
            if i in (64,66): a=3-a
        elif i<128:                                         # through the tube, faster and faster
            u=(i-68)/60; a,cx,cy=tunnel(i,(i-68)*.35+14*u*u,sway=min(1,u*3)); streaks(a,i,cx,cy); spin+=.5; rr=17-4*math.sin(u*3.1)+1.5*math.sin(i*.5); bx,by=128-cx,56-cy+4
            m=((XX-bx-4)/rr)**2+((YY-by-3)*1.5/rr)**2<1; a[m&((XX+YY)%2==0)]=2; ball(a,bx,by,rr*.8,spin)
            if i>=120: d=np.hypot(XX-cx,(YY-cy)*1.5); a[d<(i-119)*9]=1
        else:                                               # a letter a beat: each falls in from in front, and sparks fly
            k=(i-128)//8; u=(i-128)%8; rays(a,i); order=(0,1,2,3,5); j=(1.,-1.,.5,0)[u] if u<4 and i>=128 and k<6 else 0
            g=blank(9)
            for n in range(5):
                at=n*8+(8 if n==4 else 0)
                if i-128>=at:
                    v=i-128-at; sc=(4.2,2.7,1.7,1.)[min(v,3)]; cx,cy=letter(g,order[n],sc,0,j)
            a=np.where(g!=9,g,a)
            for n in range(5):
                at=n*8+(8 if n==4 else 0); v=i-128-at-3
                if 0<=v<10: g,w=mark(); ys,xs=np.where(w==order[n]); fxdots.burst(a,7,v,xs.mean(),ys.mean(),(1,0),1.3)
            v=i-128-32                                     # the ball comes for the O
            if v>=0:
                f=min(1,v/6); rr=10.4+26*(1-f); ball(a,LOGO_O[0]-50*(1-f),LOGO_O[1]+17.5+40*(1-f)**2-(abs(math.sin((v-6)*math.pi/8))*6*math.exp(-(v-6)/9) if v>6 else 0),rr,i*.35)
                0<=v-6<10 and fxdots.burst(a,5,v-6,LOGO_O[0],LOGO_O[1]+17.5,(0,1),1.4)
            if u==0 and k<7: a=3-a if k in (0,6) else np.where(a==2,1,a)
            if i>=184: bulbs(a,i)
        out.append(a)
    return out
def pinned():
    """balls let fall on the title: they bounce about among its letters as if those were bumpers -> for each picture [(x, y, turn)], [(x, y)] where one has just struck"""
    from math import hypot
    g,w=mark(); rng=np.random.RandomState(12); S=(w!=9); YS,XS=np.where(S); B=[]; out=[]; r=4.6; ob,oc=LOGO_O[0],LOGO_O[1]+17.5
    for i in range(128):
        hits=[]
        if i in (2,18,34,42,50,58): B.append([(104,64,92,78,121,98)[len(B)],(42,42,42,42,40,42)[len(B)],(-.9,1.2,.8,.9,-.6,-1.)[len(B)],(-3.4,-3.,-3.2,-2.8,-3.4,-3.)[len(B)],0.])
        for b in B:
            for _ in range(6):
                b[3]+=.16/6*1.5; b[0]+=b[2]/6; b[1]+=b[3]/6; b[4]+=b[2]*.03
                d=np.hypot(XS-b[0],(YS-b[1])*1.5); k=int(d.argmin()) if len(d) else 0; q=[(d[k],XS[k],YS[k],.8)]; q.append((hypot(b[0]-ob,(b[1]-oc)*1.5)-10.4,ob+(b[0]-ob)*.5,oc+(b[1]-oc)*.5,1.1))
                for dist,x,y,e in q:
                    if dist<r:
                        nx,ny=b[0]-x,(b[1]-y)*1.5; l=hypot(nx,ny) or 1; nx,ny=nx/l,ny/l; vn=b[2]*nx+b[3]*1.5*ny
                        b[0]+=nx*(r-dist); b[1]+=ny*(r-dist)/1.5
                        if vn<0:
                            b[2]-=(1+e)*vn*nx; b[3]-=(1+e)*vn*ny/1.5; v=hypot(b[2],b[3]*1.5)
                            if v>4: b[2]*=4/v; b[3]*=4/v
                            vn<-.9 and hits.append((x,y))
                if b[0]<r+3: b[0]=r+3; b[2]=abs(b[2])
                if b[0]>125-r: b[0]=125-r; b[2]=-abs(b[2])
                if b[1]<r/1.5: b[1]=r/1.5; b[3]=abs(b[3])
                if b[1]>43-r/1.5: b[1]=43-r/1.5; b[3]=-2.5-rng.rand(); b[2]+=rng.uniform(-.8,.8)
        out.append(([(b[0],b[1],b[4]) for b in B],hits))
    return out
TEXT=('THREE PINBALL TABLES','PRESS FIRE TO PLAY','THE HIGHEST SCORES ARE KEPT','KEY T: SOUND OUTPUT')
def title():
    """four scenes of four bars: balls bounce off the letters; they circle the title over a floor that runs to the horizon; the title in the tube; fireworks, and it bursts"""
    out=[]; G,W_=mark(); PB=pinned(); H_=[(i,x,y) for i,(_,h) in enumerate(PB) for x,y in h]; rng=np.random.RandomState(2)
    FW=[(384+8*k,7 if k%2 else 5,rng.randint(14,114),rng.randint(6,40)) for k in range(14)]
    for i in range(512):
        sc=i//128; q=i%128; a=blank(); txt=TEXT[i//64%2] if sc in (0,2) else TEXT[1] if q<64 else TEXT[2+(sc==3)]
        if sc==0:
            if q<12: rays(a,i)
            a=np.where(G!=9,G,a); balls_,_=PB[q]
            for at,x,y in H_:                               # the letter struck lights up
                if 0<=q-at<3: k=W_[min(55,max(0,int(y))),min(127,max(0,int(x)))]; k!=9 and a.__setitem__((W_==k)&(G!=2),0 if (q-at)%2==0 else 1)
            ball(a,LOGO_O[0],LOGO_O[1]+17.5,10.4,i*.12)
            for at,x,y in H_: fxdots.burst(a,2,q-at,x,y,(1,0),1.2)
            for x,y,t in balls_: ball(a,x,y,4.6,t)
            bulbs(a,i)
        elif sc==1:
            hz=25; d=np.maximum(YY-hz,.3); u=(XX-64)*9/d+math.sin(q*.05)*6; v=60/d*1.0+q*.5; f=((np.floor(u/6)+np.floor(v))%2==0); stars(a,i,26); a=np.where(YY>hz,np.where(f,3,2),a); a[hz]=0; a[(YY>hz)&(d<2.5)]=3
            g=blank(9); z=.82+.1*math.sin(q*.1)
            M=Lt.moved(G+1,0,0)-1; uu=np.round((XX-63)/z+63).astype(int); vv=np.round((YY-20-2*math.sin(q*.13))/z+24).astype(int); ok=(uu>=0)&(uu<128)&(vv>=0)&(vv<56); g[ok]=M[vv[ok],uu[ok]]
            R=[(64+50*math.sin(k*math.pi/3+q*.07),math.cos(k*math.pi/3+q*.07),k) for k in range(6)]
            def one(x,c,k):
                s=1+.32*c; y=30+9*c-abs(math.sin(q*math.pi/16+k*math.pi/2))*(7-2*c); fy=33+12*c; m=((XX-x)/(6*s))**2+((YY-fy)/(2.2*s))**2<1; a[m&((XX+YY)%2==0)]=2; return y,6.2*s
            for x,c,k in R:
                if c<0: y,rr=one(x,c,k); ball(a,x,y,rr,q*.25+k)
            a=np.where(g!=9,g,a); ball(a,63+(LOGO_O[0]-63)*z,20+2*math.sin(q*.13)+(17.5-24)*z,10.4*z,i*.12)
            for x,c,k in sorted(R,key=lambda z_:z_[1]):
                if c>=0: y,rr=one(x,c,k); ball(a,x,y,rr,q*.25+k)
        elif sc==2:
            a,cx,cy=tunnel(i,i*.45); streaks(a,i,cx,cy,10); g=blank(9); amp=1.6+1.2*math.sin(q*.05)
            sh=np.round(amp*np.sin(XX*.07+q*.25)).astype(int); vv=YY-sh; ok=(vv>=0)&(vv<56); g[ok]=G[vv[ok],XX[ok]]; a[Lt.grown(g!=9)]=2; a=np.where(g!=9,g,a); ball(a,LOGO_O[0],LOGO_O[1]+17.5+amp*math.sin(LOGO_O[0]*.07+q*.25),10.4,i*.3)
        else:
            stars(a,i,30); q<100 and i//8%4==3 and rays(a,i,c=3)
            for at,k,x,y in FW: fxdots.burst(a,k,(i-at)//2,x,y,(1,0) if k==5 else (0,1),1.9)
            if q<112: a=np.where(G!=9,G,a); m=(G!=9)&(G!=2)&(abs(XX+YY*1.2-(q*4%220-20))<4); a[m]=0; ball(a,LOGO_O[0],LOGO_O[1]+18-abs(math.sin(i*math.pi/8))*1.6,10.4,i*.12)
            else:                                           # it flies to pieces
                t=q-111; ys,xs=np.where((G!=9)&(G!=2)); r=np.random.RandomState(7); vx=(xs-64)*.09+r.uniform(-1,1,len(xs)); vy=(ys-26)*.07+r.uniform(-1.4,.5,len(xs)); x=np.round(xs+vx*t).astype(int); y=np.round(ys+vy*t+.09*t*t).astype(int); ok=(x>=0)&(x<128)&(y>=0)&(y<56)&(r.rand(len(xs))>t/22); a[y[ok],x[ok]]=G[ys[ok],xs[ok]]; ball(a,LOGO_O[0]+(64-LOGO_O[0])*min(1,t/10),LOGO_O[1]+17.5+10*min(1,t/10),10.4+t*t*.28,i*.3)
        small(a,txt,None,46,1 if txt==TEXT[1] and i//8%2 else 0,2)
        if q in (0,1) and i: a=3-a if q==0 else np.where(a==2,1,a)
        out.append(a)
    return out
def stars(a,i,n=40,c=(1,0)):
    r=np.random.RandomState(9)
    for k in range(n): x,y,s=r.randint(128),r.randint(56),1+k%3; a[y,(x-i*s//4)%128]=c[k%2]
def setting(k,i):
    """what stands behind a name"""
    if k==0:
        a=blank(); e=np.hypot((XX-64)/1.15,(YY-30)*1.7)+5*np.sin(np.arctan2(YY-30,XX-64)*7)+2.5*np.sin(np.arctan2(YY-30,XX-64)*17+1); a[e>58]=3; a[(e>58)&(e<60.5)]=0
        for q,(x,y) in enumerate(((8,10),(118,14),(12,46),(114,47),(26,3),(101,52))):
            d=abs(XX-x)+abs(YY-y)*1.5; a[d<4]=1; (i//4+q)%6==0 and a.__setitem__((d<8)&((abs(XX-x)<1)|(abs(YY-y)<1)),0)
        return a
    if k==1:
        a=blank(); stars(a,i); u,v=XX-10-i//12,(YY-10)*1.5; q=np.hypot(u,v); w=u*.94+v*.34; h=v*.94-u*.34; ring=np.hypot(w,h*3.4); a[q<12]=3; a[(ring<19)&(ring>14)]=1; a[(q<9)&~((ring<19)&(ring>14)&(h>0))]=3; a[(q<9)&(u+v<-5)]=0; d=np.hypot(XX-112,(YY-76)*1.5); a[d<46]=3; a[(d<46)&(d>44)]=0; return a
    a=blank(3); a[YY>46+2*np.sin(XX*.09)]=0
    for x,b,h in ((9,52,26),(26,54,18),(119,52,28),(103,54,17)):
        for z in range(3): y0=b-h+z*h*.27; m=(YY>=y0)&(YY<y0+h*.46)&(abs(XX-x)<(YY-y0)*.55+1); a[m]=2; a[m&(YY<y0+h*.14)]=0
    r=np.random.RandomState(3)
    for q in range(60): x,y=r.randint(128),r.randint(56); a[(y+i*(1+q%2)//2)%56,(x+int(3*math.sin(i*.1+q)))%128]=0
    return a
def name_of(k,a,i,y=None,grow=1.,small_=False):
    if small_:
        if k==0: flat(a,'THE MINE',64,2,1.75,1.75,6.4,1.3,c=(1,2))
        if k==1: flat(a,'RED PLANET',64,2,1.7,1.7,5.0,1.2)
        if k==2: flat(a,'BLIZZARD',64,2,1.75,1.75,6.4,1.3,c=(0,2))
        return
    if k==0: wood(a,'THE',64,4,3.2,2.8,8,2.2); wood(a,'MINE',64,29,4,3.3,9,2.6)
    if k==1: f=lambda q:not (i<20 and (q*7+i//2)%5==0) and not (40<i<46 and q==3); tube(a,'RED',60,6,3.6,2.6,9,1.9,on=f); tube(a,'PLANET',64,31,3,2.6,7,1.7,on=f)
    if k==2: ice(a,'BLIZZARD',64,14,2.25,3.9,6.6,1.9,grow=grow)
def card(k):
    """64 pictures of a table's name"""
    out=[]
    for i in range(64):
        a=setting(k,i); g=blank(9); name_of(k,g,i,grow=min(1,i/40)*1.2)
        if k==0:                                            # the planks fall into place
            dy=0 if i>=8 else -int((8-i)**2*.9); g=Lt.moved(g+1,0,dy)-1; g[g<0]=9
        if k==2 and i<10: g=np.where(bay()<(i+1)/10,g,9)
        out.append(np.where(g!=9,g,a))
    return out
def mine(): return card(0)+list(tour(Mine(),(('RIDE THE CART',8,92),('THREE BUMPERS',98,156),('BLAST THE SHAFT OPEN',160,192)),'mine'))
def mars(): return card(1)+list(tour(Mars(),(('WELLS THAT PULL',28,96),('HIT THE SAUCER',100,136),('REACH THE LAUNCH PAD',142,192)),'mars'))
def bliz(): return card(2)+list(tour(Blizzard(),(('LOOP THE LOOP',8,68),('BREAK THE ICE',76,126),('HIT THE TOWER',140,192)),'bliz'))
def howto():
    way=lambda i:(0,0) if i<96 else (-1,0) if 2<=i%32<8 else (1,0) if 12<=i%32<18 else (0,1) if 22<=i%32<28 else (0,0)        # which way the table is pushed
    t=Mine(); b=t.base(); mp=[]
    for v in range(4): m=copy(b); t.flippers(m,v); mp.append(m)
    pose=(CX,8.4,17,.9,0); pl=(15.5,7,15,.75,-.1); seq=[]
    for i in range(128): k=i//32; u=i%16; v=(1 if u in range(4,9) else 0) if k==0 else (2 if u in range(4,9) else 0) if k==1 else 0; j=way(i); seq.append((v,(pose[0]-.6*j[0],pose[1]-.6*j[1])+pose[2:] if k!=2 else pl,NOCUT))
    A=trace(t,mp,seq,'howto'); out=[]; W=(('FIRE OR Z','LEFT FLIPPER'),('ARM OR M','RIGHT FLIPPER'),('DOWN OR SPACE, LET GO','SHOOT THE BALL'),('LEFT, RIGHT, UP OR , . L','TAP: BUMP   HOLD: SHOVE'))
    for i in range(128):
        a=A[i]; k=i//32; u=i%16; p=seq[i][1]
        if k<2: d=1 if k==0 else -1; f=sm((u-4)/9) if u>=4 else 0; x=CX-d*1.5; y=6.6+9*f if u>=4 else 6.6+1.5*(4-u)/4; sx,sy,dd=project(p,x,y,R); ball(a,sx,sy,R*F/dd/2,i*.5)
        if k==2: f=max(0,(i%32-18)/10); sx,sy,dd=project(p,19.1,2.4+16*f*f,R); ball(a,sx,sy,R*F/dd/2,i*.5*(f>0))
        a[40:]=2; a[39]=0; small(a,W[k][0],None,42,1); small(a,W[k][1],None,49,0)
        a[2:25,2:31]=2; a[2:25,1]=a[2:25,31]=a[1,1:32]=a[25,1:32]=0                        # the joystick, and what the hand does
        on0=k==0 and 4<=u<9; on1=k==1 and 4<=u<9; dx,dy=(0,0) if k<2 else (0,4 if i%32<18 else 0) if k==2 else (5*way(i)[0],-4*way(i)[1])
        for x,o in ((7,on0),(26,on1)): d=np.hypot(XX-x,(YY-8)*1.5); a[d<4.2]=1 if o else 3; a[(d<4.2)&(d>3.2)]=0
        a[(abs(XX-16.5)<9)&(YY>17)&(YY<23)]=3
        for q in range(12): x,y=16.5+dx*q/11,19-q*.9+dy*q/11*.8; a[int(y),int(x)-1:int(x)+2]=0
        d=np.hypot(XX-16.5-dx,(YY-9-dy*.8)*1.5); a[d<4]=1; out.append(a)
    return out
def scores():
    out=[]
    for k in range(3):
        bg=setting(k,0); g=blank(9); name_of(k,g,0,small_=True); top=blank(2 if k<2 else 2); base=3 if k==2 else 2
        for i in range(128):
            a=blank(2); s=setting(k,i); a[:15]=s[:15] if k!=2 else 3; a[:,:14]=s[:,:14]; a[:,114:]=s[:,114:]; a=np.where(g!=9,g,a); a[14:,14:114]=2; a[14,13:115]=0; a[14:,13]=a[14:,114]=0
            if k==2:
                r=np.random.RandomState(3)
                for q in range(26): x,y=r.randint(128),r.randint(15); y=(y+i*(1+q%2)//2)%15; a[y,x]=0 if a[y,x]==3 else a[y,x]
            out.append(a)
    return out
def name():
    out=[]; r=np.random.RandomState(5); C=[(r.randint(128),r.randint(56),r.randint(1,4),k%3) for k in range(44)]
    g=blank(9); flat(g,'NEW HIGH SCORE',63,3,1.2,1.75,4.1,1.05)
    for i in range(256):
        a=blank()
        for x,y,v,c in C: yy=(y+i*v*56//256)%56; a[yy,(x+(i//4+c)%2)%128]=(0,1,3)[c]
        a=np.where(g!=9,g,a); a[19:42,34:94]=2; a[19,34:94]=a[41,34:94]=0; a[19:42,34]=a[19:42,93]=0
        small(a,'UP, DOWN: LETTER   FIRE: NEXT',None,48,0,2); bx=8+abs((i*2)%224-112); ball(a,bx,45-abs(math.sin(i*math.pi/16))*9 if 0 else 15+0,0.1,0); out.append(a)
    return out
def vz200(a,x0,y0=19):
    """the computer, from a little above: light case, badge, slats at the back on the right, four staggered rows of brown keys in a dark well"""
    for r in range(22):
        h=25+r*3//22; y=y0+r; a[y,x0-h:x0+h]=1
        if r in (0,): a[y,x0-h:x0+h]=0
        if r>=20: a[y,x0-h:x0+h]=3 if r==21 else 0
        a[y,x0-h]=a[y,x0+h-1]=0
    small(a,'VZ200',x0-22,y0+1,2)
    for x in range(x0+4,x0+23,2): a[y0+1:y0+5,x]=3
    a[y0+7:y0+20,x0-24:x0+24]=2
    for r in range(4):
        x=x0-23+(0,1,2,0)[r]
        for n in range(11 if r<3 else 10): a[y0+8+r*3:y0+10+r*3,x+n*4:x+n*4+3]=3; a[y0+8+r*3,x+n*4]=1
    a[y0+17:y0+19,x0+17:x0+23]=3
LEAD=[(63,19),(63,17),(67,16),(74,17),(80,20),(81,25),(79,31),(83,35),(89,33)]
def lead():
    """the cassette lead's dots: out of the back of the case at the right, over and down to the loudspeaker"""
    P=np.array(LEAD,float); u=np.arange(len(P)); t=np.linspace(0,len(P)-1,400); o=[]
    for x,y in zip(pchip(u,P[:,0],t),pchip(u,P[:,1],t)):
        q=(int(round(x)),int(round(y)))
        if q not in o: o.append(q)
    return o
def out(k):
    res=[]; L=lead()
    for i in range(128):
        a=blank(); g=blank(9); flat(g,'SOUND',64,2,1.9,1.75,5.6,1.25); a=np.where(g!=9,g,a); sp,ta=k!=1,k!=0; x0=64 if k==0 else 42
        def waves(cx,cy,w):
            for q in range(3): rr=3+(i*.7+q*6)%18; e=np.hypot(XX-cx,(YY-cy)*1.5); z=(w*(XX-cx)>abs(YY-cy)*1.3)&(abs(e-rr)<.8)&(YY>17)&(YY<42); a[z]=0 if rr<12 else 3
        if sp: waves(x0-27,30,-1); k==0 and waves(x0+27,30,1)
        if ta:
            waves(107,30,1); a[20:40,88:107]=1; a[20:40,88]=a[20:40,106]=a[20,88:107]=a[39,88:107]=0; d=np.hypot(XX-97,(YY-32.5)*1.5); a[d<8]=2; a[d<(5 if i%4<2 else 4)]=3; d=np.hypot(XX-97,(YY-24.5)*1.5); a[d<3]=2
        vz200(a,x0)
        if ta:
            for n,(x,y) in enumerate(L): a[y,x]=1 if (n-i)%8<3 else 3
            a[18:20,62:65]=0
        small(a,('INTERNAL SPEAKER','CASSETTE SOCKET','SPEAKER AND CASSETTE SOCKET')[k],None,43,1); small(a,'LEFT, RIGHT: CHANGE  FIRE: KEEP',None,50,0); res.append(a)
    return res
def jack(k):
    t=(Mine,Mars,Blizzard)[k](); q,_,at=t.maps(); pos,to,_=t.poses(at); F_=[pos[to['FALLU']+min(NFALL-1,round(i*(NFALL-1)/63))] for i in range(64)]; use=sorted({p[0] for p in F_}); A=trace(t,[q[u] for u in use],[(use.index(p[0]),p[1],p[2]) for p in F_],'jack%d'%k); res=[]
    c=(1,3,0,2) if k<2 else (3,2,0,1); g=blank(9); chrome(g,'JACKPOT',62,17,2.3,3.5,7.4,2.1,slant=.1,lift=lambda q:2*math.sin(q),c=c)
    for i in range(96):
        if i<16 or i>=72:
            a=blank(2 if k<2 else 0) if i<16 else A[min(63,i-16)].copy() if i<80 else A[63].copy()
            for s in range(18): an=s*math.pi/9+i*.05; d=(XX-64)*math.sin(an)-(YY-28)*1.5*math.cos(an); w=(XX-64)*math.cos(an)+(YY-28)*1.5*math.sin(an); (i<16 or i>=80) and a.__setitem__((abs(d)<w*.06)&(w>14),3 if k<2 else 1)
            dy=-int(max(0,5-i)**2*1.5) if i<16 else int(max(0,78-i)**2); gg=Lt.moved(g+1,0,dy)-1; gg[gg<0]=9; a=np.where(gg!=9,gg,a); i%8<4 and i>80 and bulbs(a,i,(1,3) if k<2 else (3,2))
            if i in (5,6): a=a^1
        else: a=A[i-16]
        res.append(a)
    return res
FILMS=dict(intro=intro,title=title,mine=mine,mars=mars,bliz=bliz,howto=howto,scores=scores,name=name,out0=lambda:out(0),out1=lambda:out(1),out2=lambda:out(2),jackmine=lambda:jack(0),jackmars=lambda:jack(1),jackbliz=lambda:jack(2))
# ---------------------------------------------------------------- the strips: (film, its sound, bars, effects (picture, name, what it wants)), do they go round
TOUR=dict(mine=[(64+34,'whoosh',.5)]+[(64+40+4*q,'clink',79+q%3*2,.2) for q in range(11)]+[(64+t,'bump',k) for k,t in enumerate((127,132,142,148))]+[(64+98,'zap',300,900,.1),(64+172,'clink',88),(64+184,'crash',.7)],
 mars=[(64+32+16*q,'zap',500,240,.3) for q in range(4)]+[(64+t,'zap',1400,300,.18) for t in (112,128)]+[(64+145,'bump',1),(64+172,'rise',.9,60,80)],
 bliz=[(64+24,'whoosh',1.6),(64+100,'clink',88),(64+114,'clink',90),(64+130,'rise',.45,60,84),(64+146,'bump',0),(64+162,'bump',2),(64+178,'bump',3)])
STRIPS=[('ATTR',[('intro','intro',6,[(40+2*q,'hiss',3,.03,900,700,.2) for q in ()]+[(0,'roll',3.2,.16),(64,'bump',0),(65,'crash',.8,.5),(66,'rise',3.4,50,81,.6),(166,'crash',1.)]),('title','title',16,[(0,'crash',1.),(128,'crash',.8),(256,'crash',.8),(384,'crash',.8),(496,'whoosh',.9)]),('mine','mine',8,TOUR['mine']),('mars','mars',8,TOUR['mars']),('bliz','bliz',8,TOUR['bliz']),
  ('howto','howto',4,[(t+4,'bump',k) for k,t in ((0,0),(0,16),(1,32),(1,48))]+[(82,'whoosh',.5)]),('scores','scores',12,[(128*q,'coin') for q in range(3)])],False),
 ('NAME',[('name','name',8,[])],True)]+[('OUT%d'%k,[('out%d'%k,'out',4,[])],True) for k in range(3)]+[('JACK%d'%k,[('jack'+t,'jack'+t,3,[])],False) for k,t in enumerate(('mine','mars','bliz'))]
def film(n):
    """a film's pictures (n x 56 x 128 colours), kept until something it is made of changes"""
    key='%08x'%zlib.crc32(b''.join(open('tools/'+f,'rb').read() for f in ('lettering.py','table.py','Rast.cs','ways.py','fxdots.py'))+(SRC[:SRC.index('# ---------------------------------------------------------------- the show')]+''.join(inspect.getsource(f) for f in {'scores':(scores,setting,name_of),'mine':(mine,card,setting,name_of),'mars':(mars,card,setting,name_of),'bliz':(bliz,card,setting,name_of),'title':(title,logo,bulbs,rays,tunnel,streaks,mark,pinned,stars),'intro':(intro,logo,rays,tunnel,streaks,mark,letter,bulbs)}.get(n,(globals()[n.rstrip('012') if n[:3]=='out' else 'jack' if n[:4]=='jack' else n],)+((vz200,lead) if n[:3]=='out' else ())))).encode()); f='build/film_%s.npz'%n
    if os.path.exists(f):
        z=np.load(f)
        if str(z['key'])==key: return z['a']
    a=np.array(FILMS[n]()).astype(np.uint8); assert a.max()<4,n; np.savez_compressed(f,a=a,key=key); return a
def films(ns):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: return dict(zip(ns,ex.map(film,ns)))
pack=lambda a:(a[:,:,0::4]<<6|a[:,:,1::4]<<4|a[:,:,2::4]<<2|a[:,:,3::4]).astype(np.uint8)
def marks(n):
    """for each picture: the other colours?, and what is written on it: 1 to 3 a table's scores, 4 the name"""
    k=32*next(b for _,fs,_ in STRIPS for f,_,b,_ in fs if f==n); m=np.zeros((k,4),np.uint8)
    if n in ('bliz','jackbliz'): m[:,0]=1
    if n=='scores': m[256:,0]=1; p=1+np.arange(k)//128; m[:,1],m[:,2]=p&1,p>>1
    if n=='name': m[:,3]=1
    return m
if __name__=='__main__':
    from PIL import Image
    C=np.array([(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],np.uint8); C2=np.array([(255,235,215),(0,200,170),(220,60,200),(240,110,40)],np.uint8); ns=sys.argv[1:] or list(FILMS)
    for n,a in films(ns).items():
        k=min(len(a),24); ix=[round(i*(len(a)-1)/(k-1)) for i in range(k)]; m=marks(n); o=Image.new('RGB',(6*260,(k+5)//6*172)); [o.paste(Image.fromarray((C2 if m[j,0] else C)[a[j]]).resize((256,168),0),(q%6*260,q//6*172)) for q,j in enumerate(ix)]; o.save('build/show_%s.png'%n); assert len(a)==len(m),(n,len(a))
