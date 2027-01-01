"""The plunger beside the table while all of it is in the picture: pull, and the spring is squeezed, the lamps climb; full, it rattles; let go, and it throws the ball out at the top.
Painted over the picture of the whole table, so it costs the game no time.   py tools/gauge.py -> build/gauge.png
A table's pictures: 0-3 at rest (by flippers), 4-25 pulled by 2 to 44, 26 full and rattling, then 8 x 3 let go (weak, middling, strong)."""
import math,numpy as np
import lettering,moments
X0,Y0,GW,GH=102,1,24,46; PULLS,KICKS,KICKN=22,3,8; N=4+PULLS+1+KICKS*KICKN; LAMPS=11; CX_=8.5
#         panel, edge, steel, steel's shade, dark, lamps from the bottom, ball
LOOK=dict(mine=(2,0,0,1,3,(0,1,3),(1,3,0)),mars=(2,0,0,1,3,(0,1,3),(1,3,0)),bliz=(2,1,0,1,3,(0,1,3),(3,0,3)))
def paint(a,key,d=0.,lit=(0,0),ball=True,up=0.,shake=0,flash=False,trail=False):
    """d: how far it is pulled (0 to 8 rows; less than 0: it springs over), lit: lamps from .. to, up: how far the ball has flown"""
    pan,edge,st,sh,dk,lc,bc=LOOK[key]; p=a[Y0:Y0+GH,X0:X0+GW]; y,x=np.mgrid[0:GH,0:GW]; corner=((x<1)|(x>=GW-1))&((y<1)|(y>=GH-1))
    p[~corner]=edge; p[(x>0)&(x<GW-1)&(y>0)&(y<GH-1)]=pan
    for k in range(LAMPS):                                  # wider and wider; the last three are the strong ones
        r=GH-5-4*k; w=3+round(k*.3); on=lit[0]<=k<lit[1]; c=lc[0 if k<4 else 1 if k<8 else 2]
        if flash and on: c=st if (k+shake)%2 else c
        q=p[r:r+3,GW-2-w:GW-2]
        if on: q[:]=c
        else: q[1,::2]=dk
    c=int(CX_); t=13+d; top=int(round(t)); low=32           # the tip, and the collar the spring stands on
    h=low-(top+2)
    p[top+2:low,c]=dk                                       # four coils: of each the front is seen, falling to the right, and the gap between two gets less and less
    for i in range(h):
        f=(i+.5)/h*4%1; r=top+2+i
        if h<14:
            if i%2==0 if h<10 else f<.5: p[r,c-6:c+7]=st
        elif f<.68: z=min(2,int(f/.68*3)); p[r,c-6+z*4-(z>0):c-6+z*4+5]=st
    p[top:top+2,c-5:c+6]=st; p[top+1,c-5:c+6]=sh
    p[low:low+2,c-6:c+7]=sh; p[low+1,c-6:c+7]=dk
    b=min(GH-5,int(round(low+3+d))); p[low+2:b,c-1:c+2]=st; p[low+2:b,c+1]=sh; s=c+shake; p[b:b+3,s-5:s+6]=lc[2] if key!='bliz' else 3; p[b,s-5:s+6]=sh
    if ball:
        by=Y0+top-3.6-up
        if trail:
            for r in range(max(0,int(by)+3),Y0+top): a[r,X0+c-2+r%2:X0+c+3:2]=sh
        if by>-4: lettering.ball(a,X0+c+.5,by,4.1,d*.5+up*.3,bc)
    return a
def over(far,key):
    """far: the four pictures of the whole table (56 x 128 colours) -> what they become, and the N of the plunger"""
    rest=[paint(f.copy(),key,ball=False) for f in far]; out=[paint(f.copy(),key) for f in far]; f=far[0]
    for k in range(1,PULLS+1): out.append(paint(f.copy(),key,k/PULLS*8,(0,k//2),flash=k==PULLS))
    out.append(paint(f.copy(),key,8,(0,LAMPS),shake=1,flash=True))
    for i in range(KICKN):
        for q,n in enumerate((4,7,11)):
            a=f.copy(); d=(-1,-2,-3,-1,1,0,-1,0)[i]*(.5,.75,1)[q]; u=(7,20,40,40,40,40,40,40)[i]*(.7,.85,1)[q]; paint(a,key,d,(min(n,i*2),min(LAMPS,n+i*2) if i*2<LAMPS else 0),u<22,u,flash=False,trail=i<2)
            if i==0: m=a.copy(); moments.star(m,X0+8.5,Y0+9,11,9,.3,LOOK[key][3],.45); w=(a==f)|(a==LOOK[key][0]); g=np.zeros_like(w); g[Y0+1:Y0+20,X0+1:X0+16]=True; a[w&g]=m[w&g]
            out.append(a)
    assert len(out)==N; return rest,out
def unpack(b): b=np.asarray(b).reshape(56,32); a=np.zeros((56,128),np.uint8); [a.__setitem__((slice(None),slice(i,None,4)),b>>(6-2*i)&3) for i in range(4)]; return a
def pack(a): a=a.astype(np.uint8); return (a[:,0::4]<<6|a[:,1::4]<<4|a[:,2::4]<<2|a[:,3::4]).ravel()
def pictures(pic,key):
    """pic: the table's first four pictures as they are in the file -> those four, and the N more (what comes and goes on the table stays as it is)"""
    rest,out=over([unpack(q[:1792]) for q in pic],key); R=np.array(pic[:4]); O=np.array([pic[k if k<4 else 0] for k in range(N)])
    for q,a in list(zip(R,rest))+list(zip(O,out)): q[:1792]=pack(a)
    return R,O
if __name__=='__main__':
    from PIL import Image
    PAL=np.array([[(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],[(0xC0,0xC8,0xB0),(0x40,0xAE,0x70),(0xC8,0x4E,0xF0),(0xD4,0x7F,0)]],np.uint8); L=[]
    for key in ('mine','mars','bliz'):
        r,o=pictures(np.memmap('build/%s.bin'%key,np.uint8,'r')[:8192].reshape(4,2048),key); P=PAL[int(key=='bliz')]
        for a in [r[0],o[0],o[9],o[17],o[25],o[26],o[29],o[32],o[35],o[38],o[41],o[44]]: L.append(P[unpack(a[:1792])])
    S=np.zeros((6*58,6*130,3),np.uint8)
    for k,a in enumerate(L): y,x=divmod(k,6); S[y*58:y*58+56,x*130:x*130+128]=a
    Image.fromarray(S).resize((1560,1044),0).save('build/gauge.png')
    C=[np.concatenate([L[t*12+k][:50,96:] for k in range(12)],1) for t in (0,2)]; Image.fromarray(np.concatenate(C)).resize((384*4,100*6),0).save('build/gauge2.png')
