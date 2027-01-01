"""What fills the screen for a moment when the ball is caught (25 pictures a second, in the table's own file; src/main.asm `moment`).  Each is painted dot by dot, 56 x 128, colours 0-3.
   py tools/moments.py -> build/moments_KEY.png"""
import math,numpy as np
import lettering
YY,XX=np.mgrid[0:56,0:128]; PI=math.pi; CH=(XX+YY)%2==0; U0,V0=XX+.5,(YY+.5)
sm=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1)); blank=lambda c:np.full((56,128),c)
def star(a,x,y,r,n,turn,c,inner=.5):
    """a burst with n points"""
    u,v=U0-x,(V0-y)*1.5; t=np.arctan2(v,u)+turn; w=abs((t*n/(2*PI))%1-.5)*2; a[np.hypot(u,v)<r*(inner+(1-inner)*w)]=c
def chunk(a,x,y,r,turn,c,edge):
    """a broken piece: a square turned"""
    u,v=U0-x,(V0-y)*1.5; p,q=u*math.cos(turn)+v*math.sin(turn),v*math.cos(turn)-u*math.sin(turn); d=np.maximum(abs(p),abs(q)*1.3); a[d<r]=edge; a[d<r-1.6]=c
# ---------------------------------------------------------------- the Mine: down the shaft, into the dynamite, and up again
BANG=34
def shaft():
    out=[]; r=np.random.RandomState(4); F=[(r.uniform(0,2*PI),r.uniform(1.2,4),r.uniform(2,5),r.uniform(-.5,.5),i%3) for i in range(34)]
    def walls(z0,cx,cy):
        u,v=(U0-cx)/1.5,(V0-cy)*1.5; q=np.maximum(abs(u),abs(v)); z=44/np.maximum(q,.8); k=(z+z0)%2.; a=np.where(abs(u)>abs(v),3,np.where(CH,3,2)); a[z>9]=2
        w=.42; a[k<w]=3; a[(k<w)&(k>w-.13)]=0; a[(k<.1)]=2; a[(abs(abs(u)-abs(v))<q*.07)&(z<9)]=0                       # timber, its edge, and the corners
        t=(z+z0)%.5; L=(abs(abs(u)-q*.30)<q*.045)|((abs(u)<q*.30)&(t<.13)); a[L&(v<0)&(abs(v)>=abs(u))&(z<7)]=1; return a    # the ladder
    for i in range(BANG):
        cx,cy=64+6*math.sin(i*.17),28+3*math.sin(i*.23+1); a=walls(i*.34,cx,cy); u=i/(BANG-1); g=max(0,(u-.45)/.55)
        if g: # the bottom comes nearer, and what is on it
            s=3+19*g*g; a[(abs(U0-cx)<s*1.5)&(abs(V0-cy)<s/1.5)]=2
            for q in (-1,0,1): m=(abs(U0-cx-q*s*.5)<s*.2)&(abs(V0-cy-1)<s*.42); a[m]=3; a[m&(abs(V0-cy-1)<s*.07+.3)]=0; a[m&(U0-cx-q*s*.5<-s*.08)&CH]=1
            star(a,cx+s*.25,cy-s*.5,3.5+i%3*1.5,5,i*.9,1)
        lettering.ball(a,cx+15*math.sin(i*.33)*(1-.5*u),cy+6*math.cos(i*.41)*(1-.5*u),20-11*u,i*.6,(1,3,0)); out.append(a)
    for i in range(10):                                                                                                  # bang
        a=blank((1,3,0,3,2,2,2,2,2,2,2,2,2,2)[i]); R=12+i*9
        if i<11: star(a,64,28,R*1.25,11,i*.25,3); star(a,64,28,R,9,-i*.3,1,.6); star(a,64,28,R*.62,8,i*.4,0,.6)
        if i>3: m=np.hypot(U0-64,(V0-28)*1.5)<(i-3)*8; a[m]=np.where(CH&(i<9),3,2)[m]
        for t,sp,s,w,c in F: chunk(a,64+math.cos(t)*sp*i*3.4,28+math.sin(t)*sp*i*2.3,s+i*.35,i*w+t,(3,2,3)[c],0)
        out.append(a)
    for i in range(16):                                                                                                  # and it is blown up again, towards us
        a=walls(8-i*.6,64,28); u=i/15
        for t,sp,s,w,c in F[::2]: chunk(a,64+math.cos(t)*(20+sp*i*4.5),28+math.sin(t)*(13+sp*i*3),s+i*.5,i*w+t,3,0)
        star(a,64,28,26*(1-u)+5+i%2*4,9,i*.5,1); lettering.ball(a,64+9*math.sin(i*.5),28+4*math.sin(i*.37),5+34*u*u,-i*.7,(1,3,0)); out.append(a)
    return out
# ---------------------------------------------------------------- Red Planet: from one crater to the other; and the third time, where nothing weighs anything
def hole(a,cx,cy,z0,tw,c):
    u,v=U0-cx,(V0-cy)*1.5; q=np.hypot(u,v); z=40/np.maximum(q,.8); t=np.arctan2(v,u)/(2*PI); s=(t*5+z*.45*tw+z0)%1; k=(z*1.1+z0*2)%1
    a[:]=np.where(s<.5,c[0],c[1]); a[(s<.5)&(s>.38)]=c[2]; a[(k<.16)&(q>7)]=c[1]; a[((s>.5)&(s<.62))&CH]=c[2]; a[q<4.5]=c[1]; return q
def crater():
    out=[]
    for i in range(30):
        a=blank(3); u=i/29; cx,cy=64+13*math.sin(i*.16),28+6*math.sin(i*.21+.6); q=hole(a,cx,cy,-i*.13,1,(3,2,0)); e=sm((u-.62)/.38)
        if e: R=3+85*e*e; a[q<R+3]=0; m=q<R; a[m]=3; a[m&(((XX*2+YY*5)%23)<2)]=2                                            # the way out: the ground again
        w=i*.5; o=16*(1-e); lettering.ball(a,cx+o*1.2*math.cos(w),cy+o*.7*math.sin(w),9+10*abs(1-2*u)+6*e,i*.7,(1,0,0)); out.append(a)
    return out
def nogravity():
    out=[]; r=np.random.RandomState(9); S=[(r.randint(128),r.randint(56),1+k%3) for k in range(44)]; Q=[(r.uniform(0,128),r.uniform(4,50),r.uniform(2.5,5.5),r.uniform(-.13,.13),r.uniform(.25,.8)) for _ in range(9)]
    for i in range(48):
        a=blank(2); u=i/47
        for x,y,s in S: X=int(x-i*s*.5)%128; a[y,X]=(1,0)[s&1]; s==3 and a.__setitem__((y,(X+1)%128),1)
        px,py,R=98-i*.5,20+i*.08,13; U,V=U0-px,(V0-py)*1.5; q=np.hypot(U,V); W,H=U*.95+V*.3,V*.95-U*.3; ring=np.hypot(W,H*3.3); rg=(ring<24)&(ring>17)
        m=q<R; a[m]=3; a[m&(np.sin(H*.9+1)>.55)]=np.where(CH,0,3)[m&(np.sin(H*.9+1)>.55)]; a[m&(U*.7-V*.7<-R*.62)]=0; b=rg&~(m&(H<0)); a[b]=np.where(ring<20.5,1,0)[b]; a[rg&(ring>20)&(ring<20.9)&b]=2
        for x,y,s,w,sp in Q: chunk(a,(x-i*sp*2.2)%150-11,y+3*math.sin(i*.07+x),s,w*i+x,3,0)
        lettering.ball(a,20+68*u,41-34*math.sin(u*PI*.8),8+9*math.sin(u*PI),i*.23,(1,0,0)); out.append(a)
    return out
# ---------------------------------------------------------------- Blizzard: inside the whirlwind; and the ice breaks
def whirl():
    out=[]; r=np.random.RandomState(6); S=[(r.randint(128),r.randint(56),2+k%4) for k in range(50)]
    for i in range(34):
        a=blank(0); a[YY<46]=1; a[(YY<46)&(YY>33+3*np.sin(XX*.11+1))]=np.where(CH,0,1)[(YY<46)&(YY>33+3*np.sin(XX*.11+1))]
        u=i/33; by=49-47*sm(u); w=lambda y:5+(54-y)*.66; c=lambda y:64+7*np.sin(y*.09+i*.45)*(54-y)/40; th=i*.62; R=6.5+2.5*math.sin(th)
        bx=c(by)+w(by)*.95*math.cos(th); draw=lambda:lettering.ball(a,bx,by,R+3*u,i*.8,(3,2,3))
        if math.sin(th)<0: draw()
        e=(U0-c(V0))/w(V0); m=(abs(e)<1)&(YY<54); t=np.arcsin(np.clip(e,-1,1))/PI; s=(t*1.6+V0*.085-i*.3)%1; M=m&((s<.34)|(abs(e)>.93)); a[M]=0; a[m&(s>=.34)&(s<.44)]=2; d=m&(s>.72)&CH; a[d]=0
        if math.sin(th)>=0: draw()
        for x,y,s in S: X=int(x+i*s*1.7)%128; a[int(y+2*math.sin(i*.3+x))%56,X:X+2]=0
        for k in range(7): X=64+math.cos(i*.8+k*.9)*(12+k*2); a[50+k%4:52+k%4,int(X):int(X)+3]=2
        out.append(a)
    return out
def shatter():
    out=[]; r=np.random.RandomState(2); P=[(x,y) for y in range(7,56,14) for x in range(8,128,16)]; T=[(r.uniform(-.25,.25),r.uniform(.6,1.5)) for _ in P]
    for i in range(44):
        a=blank(1)
        t=np.arctan2((V0-34)*1.5,U0-64); i>24 and a.__setitem__(CH&((t*5/PI+i*.05)%1<.4),0); a[YY>48]=0                # behind it: the tower, shining
        for y0,y1,w0,w1,c in ((14,50,7,11,2),(9,15,11,11,3),(3,9,1,8,2)): f=(V0-y0)/(y1-y0); m=(f>=0)&(f<1)&(abs(U0-64)<w0+(w1-w0)*f); a[m]=c; a[m&(abs(U0-64)>w0+(w1-w0)*f-1.5)]=0
        a[(abs(U0-64)<3)&(YY>19)&(YY<26)]=3; a[(abs(U0-64)<3)&(YY>31)&(YY<38)]=3; i//3%2 and star(a,64,12,13,8,0,0,.3)
        g=max(0,i-12)
        for (x,y),(w,sp) in sorted(zip(P,T),key=lambda q:q[1][1]):
            f=(.05*g+.011*g*g)*sp; X,Y=x+(x-64 or 5)*f,y+(y-28)*f*.9+.03*g*g-g*.2; s=1+g*.03*sp; c,n=math.cos(w*g),math.sin(w*g); U,V=U0-X,(V0-Y)*1.143; p,q=(U*c+V*n)/s,(V*c-U*n)/s; m=(abs(p)<8)&(abs(q)<8)
            a[m]=0; k=m&(abs(p)<6.6)&(abs(q)<6.4); a[k]=np.where(((p+q)%16>12.5),0,1)[k]; a[m&((p>6.6)|(q>6.4))]=2
        if i<13:                                                                                                          # cracks run out from where it was hit
            for k in range(11):
                x,y,d=64.,28.,k*2*PI/11+.2; rr=np.random.RandomState(k)
                for q in range(int(i*6.5)):
                    if q%7==0: e=d+rr.uniform(-.8,.8)
                    x+=math.cos(e); y+=math.sin(e)/1.5
                    if 0<=x<127 and 0<=y<56: a[int(y),int(x):int(x)+2]=2
            i<4 and star(a,64,28,6+5*i,9,i*.3,3)
        out.append(a)
    return out
FILMS=dict(mine=[('SHAFTU',shaft)],mars=[('CRATERU',crater),('NOGRAVU',nogravity)],bliz=[('WHIRLU',whirl),('SHATTERU',shatter)]); N=dict(SHAFTU=60,CRATERU=30,NOGRAVU=48,WHIRLU=34,SHATTERU=44)
def all_(key):
    o=[]
    for n,f in FILMS[key]: q=f(); assert len(q)==N[n]; o+=q
    return o
if __name__=='__main__':
    from PIL import Image
    C=np.array([(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],np.uint8); C2=np.array([(255,235,215),(0,200,170),(220,60,200),(240,110,40)],np.uint8)
    for k in FILMS:
        L=all_(k); S=L[::len(L)//24][:24]; o=Image.new('RGB',(6*260,(len(S)+5)//6*172)); [o.paste(Image.fromarray((C2 if k=='bliz' else C)[a]).resize((256,168),0),(q%6*260,q//6*172)) for q,a in enumerate(S)]; o.save('build/moments_%s.png'%k)
