"""py tools/look.py [key ...] : a sheet of samples of each table -> build/look_KEY.png"""
import sys;sys.path.insert(0,'tools')
import render; from table import *; from PIL import Image
C=np.array([(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],np.uint8); C2=np.array([(255,235,215),(0,200,170),(220,60,200),(240,110,40)],np.uint8)
def im(u,on=lambda i:True,pal=C):
    u=u.copy(); t=1809
    while u[t]!=255:
        i,n,lo,hi,w,h=[int(v) for v in u[t:t+6]]
        a=lo+hi*256; q=t+6; rep=back=last=0
        if on(i):
            for k in range(h):
                if w: u[a:a+w]^=u[q:q+w]; q+=w
                else:
                    b=a
                    if rep: rep-=1; q=last
                    elif 32<u[q]<64: rep=int(u[q])-33; back=q+1; q=last
                    else: back=0
                    last=q
                    while u[q]:
                        c=int(u[q]); q+=1; m=c&63
                        if c>127: u[b:b+m]^=u[q:q+m]; q+=m
                        elif c>63: u[b:b+m]^=u[q]; q+=1
                        b+=m
                    q+=1
                    if back and not rep: q=back
                a+=32
        t+=n+2
    b=u[:1792].reshape(56,32); a=np.zeros((56,128),np.uint8)
    for i in range(4): a[:,i::4]=b>>(6-2*i)&3
    return Image.fromarray(pal[a]).resize((256,168),0)
def sel(t,pos):
    p,at,rows=pos; L=[0]
    def nr(x,y,v,ph=0): a,m,n=rows[round((y-7.5)*8)]; return a+(ph if n>1 else 0)*73*(1,2,2,4)[m]+round((x-5)*8)*(1,2,2,4)[m]+(0,v&1,v>>1,v)[m]
    for y,x in ((8,9),(10,6),(12.5,12),(15,9),(16,5.5),(18,12),(20,8),(22,6),(22,13),(25,9),(28,6),(30,11)): L.append(nr(x,y,1 if y%4 else 0))
    L+=[4+12*7+k for k in (0,3,5,7,9)]+[at['FLYU']+k for k in (20,45,90)]+([at['DOORU']+k for k in (12,28,45)] if t.DOOR else [])+[at['FALLU']+k for k in (10,30,55,80,95)]
    print(t.NAME,len(p),'pictures',at,'rows by flippers seen',[sum(m==k for _,m,_ in rows) for k in range(4)],'moving',sum(n>1 for _,_,n in rows)); L=[nr(x,y,0,ph) for x,y in ((9,14),(12.5,21.5),(6,21.5),(9,24),(12,28),(6,29.5)) for ph in range(3)]; return L
def sheet(t):
    render.write(t,sel); U=np.fromfile('build/%s_look.bin'%t.KEY,np.uint8).reshape(-1,2048); n=len(U); o=Image.new('RGB',(6*260,(n+5)//6*172)); [o.paste(im(u,pal=C2 if t.LATCH&16 else C),(k%6*260,k//6*172)) for k,u in enumerate(U)]; o.save('build/look_%s.png'%t.KEY)
if __name__=='__main__': [sheet(T()) for T in TABLES if len(sys.argv)<2 or T.KEY in sys.argv[1:]]
