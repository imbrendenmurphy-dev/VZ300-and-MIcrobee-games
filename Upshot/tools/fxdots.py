"""The dots that are seen when something is heard (src/fx.asm), in the game and, with burst(), in the films.  KINDS[k][age] = [(across, down, colour 0 or 1)], in dots of the picture.
py tools/fxdots.py -> build/fx.png"""
import math,random
T=2*math.pi; E=.5                                            # a ring on the floor is half as high as it is wide
def fly(seed,n,ages,v0,v1,g=.0,up=0.,every=2,y0=0):
    """n bits thrown out, falling again; fewer of them at the end"""
    r=random.Random(seed); P=[(T*(i+r.random()*.7)/n,r.uniform(v0,v1)) for i in range(n)]; out=[]
    for a in range(ages):
        t=a+1; f=[]
        for i,(an,v) in enumerate(P):
            if a>=ages*.6 and i%2: continue
            d=v*t*(1-.35*t/ages); f.append((d*math.cos(an),y0+d*math.sin(an)*.6-up*t+g*t*t,i%2))
        out.append(f)
    return out
def ring(rs,n,y0=0,turn=.2,c=lambda i,a:i%2): return [[(r*math.cos(T*i/n+a*turn),y0+r*E*math.sin(T*i/n+a*turn),c(i,a)) for i in range(n)] for a,r in enumerate(rs)]
def plus(A,B): return [a+b for a,b in zip(A,B)]+(A[len(B):] if len(A)>len(B) else B[len(A):])
KINDS=[
 fly(1,6,3,4.5,6,up=.6),                                                                      # 1 a wall
 fly(2,8,5,5,7.5,up=1),                                                                       # 2 a sling
 fly(3,9,6,4,8,g=.55,up=3.4),                                                                # 3 a target: splinters
 ring((17,22,27,31,34),13,-4,.1,lambda i,a:a%2),                                              # 4 a bumper: a ring goes out
 fly(5,13,9,3.5,6.5,g=.22,up=1.8),                                                           # 5 something great
 ring((9,14,19,23,26,28),10,0,.35),                                                           # 6 something good
 plus(fly(7,14,9,4,8.5,g=.2,up=1.4),[[] for _ in range(3)]+ring((12,20,28),9,0,.1)),        # 7 dynamite
 ring((25,22,19,16,13,10,7,5),7,0,.0),                                                        # 8 a pull: a ring closes (it goes round and round)
 [[(r*math.cos(T*(i/5+a/8)),r*E*math.sin(T*(i/5+a/8))-1,i%2) for i,r in enumerate((11,13,15,17,19))] for a in range(8)],       # 9 held: it whirls
 [[(0,-26+7*a,0),(0,-24+7*a,0)] for a in range(4)]+ring((4,8,12,15),9),                       # 10 the Mine: a drop falls
 ring((3,7,11,15,19,22),9,0,.0,lambda i,a:0),                                                 # 11 Red Planet: a signal
 [[(x*r,y*r*.67,i%2) for i,(x,y) in enumerate(((1,0),(-1,0),(0,1),(0,-1)))]+([(0,0,0)] if r<5 else []) for r in (2,4,7,5,3,1)]]      # 12 Blizzard: ice glitters
def data(at,room,at2=0xE400,room2=0x3C0):
    """-> what goes behind the program at `at`, what goes to at2: there the lists first, then as many of the dots as fit, the others behind the program"""
    q=lambda f:[(round(x)&255,round(y),c) for o in range(3) for x,y,c in f[o::3] if -32<=round(y)<32]; fr=[[bytes([len(q(f))]+[v for x,y,c in q(f) for v in (x,(y+32)<<2|c)]) for f in k] for k in KINDS]
    # (every third dot first: it may be cut short)
    n=len(KINDS)*2; where=[]; lists=b''; L=b''; a=b''; b=b''; head=n+sum(1+2*len(k) for k in KINDS)
    for k in fr:
        L+=(at2+n+len(lists)).to_bytes(2,'little'); lists+=bytes([len(k)])
        for f in k:
            if len(a)+len(f)<=room: p=at+len(a); a+=f
            else: p=at2+head+len(b); b+=f
            lists+=p.to_bytes(2,'little')
    b=L+lists+b; assert len(b)<=room2,(len(a),len(b)); return a,b
def burst(a,k,age,x,y,cols=(1,0),scale=1.):
    """picture `age` of kind k (1 ...) into the picture a"""
    if not 0<=age<len(KINDS[k-1]): return
    for dx,dy,c in KINDS[k-1][age]:
        u,v=int(round(x+dx*scale)),int(round(y+dy*scale))
        if 0<=v<a.shape[0] and 0<=u<a.shape[1]: a[v:v+2,u:u+2]=cols[c]
if __name__=='__main__':
    import numpy as np; from PIL import Image; C=np.array([(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],np.uint8); n=max(map(len,KINDS)); o=np.full((len(KINDS)*57,n*81),2)
    for k in range(len(KINDS)):
        for a in range(len(KINDS[k])): q=np.full((56,80),2); burst(q,k+1,a,40,30); o[k*57:k*57+56,a*81:a*81+80]=q
    Image.fromarray(C[o]).resize((o.shape[1]*2,o.shape[0]*3),0).save('build/fx.png'); print([len(x) for x in data(0xD020,0xD400-0xD020)],'bytes')
