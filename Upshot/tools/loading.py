"""The loading screen: 128 x 64, mode 1, shown by boot.asm while the rest comes off the card.   py tools/loading.py -> build/loading.png"""
import sys,math,numpy as np
sys.path.insert(0,'tools')
from lettering import *
import show
def picture():
    """the title over a fan of light; below it three bumpers, one for each table (a wagon wheel, a planet with its ring, a snowflake), and a small ball knocked about between them"""
    a=np.full((H,W),2); Y,X=np.mgrid[0:H,0:W]+.5; an=np.arctan2((Y-60)*1.5,X-64); a[((an*18/(2*math.pi)+.25)%1<.5)&(np.hypot(X-64,(Y-60)*1.5)>34)&(Y<49)]=3
    import moments; moments.star(a,95,32,15,11,.2,2,.6); moments.star(a,95,32,13,11,.2,0,.5)       # where it has just hit
    def cap(cx,cy,r=16.8):
        u,v=X-cx,(Y-cy)*1.5; d=np.hypot(u,v); q=np.arctan2(v,u); a[d<r+2]=2; a[d<r]=1; a[d<r-2.9]=2; return u,v,d,q
    u,v,d,q=cap(21,39); a[(abs(d-10.5)<1.6)|(d<3)]=0                                                 # the Mine: a wagon wheel
    for k in range(4): w=k*math.pi/4; a[(abs(u*math.sin(w)-v*math.cos(w))<.9)&(d<11)]=0
    u,v,d,q=cap(64,39); p=d<9.5; a[p]=3; a[p&(bay()<(-.1-(u+v)/12))]=1; f=v*.97+u*.24; e=np.hypot(u*.97-v*.24,f*3.2); m=(abs(e-13)<1.9)&~(p&(f<0)); a[grown(m)&p&(f>0)]=2; a[m&(d<15.6)]=0      # Red Planet
    u,v,d,q=cap(107,39)                                                                            # Blizzard: a snowflake
    for k in range(3):
        w=math.pi/2+k*math.pi/3; l=u*math.cos(w)+v*math.sin(w); n=abs(u*math.sin(w)-v*math.cos(w)); a[(n<1)&(abs(l)<12.5)]=0; a[(abs(n-(abs(l)-7))<.9)&(n<4.5)&(abs(l)<12)]=0
    ball(a,BX,BY,6.5,.5)
    flat(a,'UPSHOT',64,4,2.9,2.3,5.5,2.1,c=(2,2)); m=flat(a,'UPSHOT',64,3,2.9,2.3,5.5,2.1,c=(1,2)); a[grown(grown(m))&~m]=2; a[m&(Y<8)]=0
    o=np.full((64,128),2); o[:56]=a; o[55]=0; g=np.full((H,W),2); show.small(g,'LOADING',None,1,0); o[57:63]=g[1:7]; return o
BX,BY=87.5,28.5
def unit(): o=picture(); return (o[:,0::4]<<6|o[:,1::4]<<4|o[:,2::4]<<2|o[:,3::4]).astype(np.uint8).tobytes()
def squeezed():
    """unit() for boot.asm: n < 128: n + 1 bytes as they are; else: (n & 127) + 3 from as far back as the next byte says; 128, 0: the end"""
    d=unit(); n=len(d); best=[0]*(n+1); how=[None]*n
    for i in range(n-1,-1,-1):
        c=1<<30
        for k in range(1,min(128,n-i)+1):
            if best[i+k]+1+k<c: c=best[i+k]+1+k; how[i]=(0,k)
        for o in range(1,min(255,i)+1):
            l=0
            while l<130 and i+l<n and d[i+l]==d[i+l-o]: l+=1
            for k in range(3,l+1):
                if best[i+k]+2<c: c=best[i+k]+2; how[i]=(o,k)
        best[i]=c
    o=bytearray(); i=0
    while i<n:
        q,k=how[i]; o+=bytes([k-1])+d[i:i+k] if q==0 else bytes([125+k,q]); i+=k
    o+=bytes([128,0]); x=bytearray(); i=0                                # and back again
    while True:
        c=o[i]; i+=1
        if c<128: x+=o[i:i+c+1]; i+=c+1
        elif o[i]==0: break
        else:
            for _ in range((c&127)+3): x.append(x[-o[i]])
            i+=1
    assert bytes(x)==d; return bytes(o)
if __name__=='__main__':
    from PIL import Image
    C=np.array([(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],np.uint8); Image.fromarray(C[picture()]).resize((1024,768),0).save('build/loading.png'); print(len(squeezed()),'bytes')
