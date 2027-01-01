"""The game's own lettering.  Nothing here is a small font made larger.
SIGNS: a hand-drawn alphabet for each table's headboard (sawn planks; a broken neon tube; ice with icicles), dot by dot.
field(): letters as strokes, and how far every dot is from them: every large word of the films is carved out of that, each table in its own way (wood, tube, ice, chrome).
py tools/lettering.py -> build/letters.png"""
import numpy as np
W,H=128,56
_mine=dict(T='###### #.##.# #.##.# ..##.. ..##.. ..##.. ..##.. .####.',H='##..## ##..## ##..## ###### ###### ##..## ##..## ##..##',E='###### ##...# ##.#.. ####.. ####.. ##.#.. ##...# ######',M='#....# ##..## ###### ###### #.##.# #....# #....# ##..##',I='#### .##. .##. .##. .##. .##. .##. ####',N='##..## ##..## ###.## ###### ###### ##.### ##..## ##..##')
_mars=dict(R='####. #...# ....# #...# ####. #.#.. #..#. #...#',E='.#### #.... ..... ####. #.... ..... #.... .####',D='####. #...# ....# ....# #...# #...# #...# ####.',P='####. #...# ....# #...# ####. ..... #.... #....',L='#.... #.... #.... ..... #.... #.... #.... .####',A='.###. #...# #...# #...# ##### ..... #...# #...#',N='####. #...# #...# ....# #...# #...# #...# #...#',T='##### ..... ..#.. ..#.. ..#.. ..#.. ..#.. ..#..')
_bliz=dict(B='#####. ##..## ##..## #####. ##..## ##..## #####. .#.#..',L='##.... ##.... ##.... ##.... ##.... ##.... ###### .#.#.#',I='## ## ## ## ## ## ## .#',Z='###### ....## ...##. ..##.. .##... ##.... ###### .#..#.',A='..##.. .####. ##..## ##..## ###### ##..## ##..## .#...#',R='#####. ##..## ##..## #####. ##.##. ##..## ##..## .#...#',D='#####. ##..## ##..## ##..## ##..## ##..## #####. ..#.#.')
SIGNS=dict(mine=_mine,mars=_mars,bliz=_bliz)
def sign(key,name):
    """a table's name, 8 rows high"""
    a=[]
    for c in name:
        if c==' ': a.append(np.zeros((8,2),bool)); continue
        a+=[np.array([[q=='#' for q in r] for r in SIGNS[key][c].split()]),np.zeros((8,1),bool)]
    return np.concatenate(a[:-1],1)
# ---------------------------------------------------------------- strokes, on a box 4 wide and 6 high
ST={k:[[(int(p[0]),int(p[1])) for p in s.split('-')] for s in v.split(',')] for k,v in dict(
A='00-04-16-36-44-40,02-42',B='00-06-36-45-44-33-03,33-42-41-30-00',C='45-36-16-05-01-10-30-41',D='00-06-26-44-42-20-00',E='40-00-06-46,03-33',F='00-06-46,03-33',G='45-36-16-05-01-10-30-41-43-23',H='00-06,40-46,03-43',I='00-06',J='46-41-30-10-01',K='00-06,46-03-40',L='06-00-40',
M='00-06-23-46-40',N='00-06-40-46',O='10-01-05-16-36-45-41-30-10',P='00-06-36-45-44-33-03',Q='10-01-05-16-36-45-41-30-10,22-40',R='00-06-36-45-44-33-03,23-40',S='45-36-16-05-04-13-33-42-41-30-10-01',T='06-46,26-20',U='06-01-10-30-41-46',V='06-20-46',W='06-00-23-40-46',X='00-46,06-40',Y='06-23-46,23-20',Z='06-46-00-40').items()}
ST.update({k:[[(int(p[0]),int(p[1])) for p in s.split('-')] for s in v.split(',')] for k,v in {'0':'10-01-05-16-36-45-41-30-10','1':'14-26-20','2':'05-16-36-45-44-00-40','3':'05-16-36-45-44-33-42-41-30-10-01,13-33','4':'30-36-02-42','5':'46-06-03-33-42-41-30-10-01','6':'45-36-16-05-01-10-30-41-42-33-03','7':'06-46-10','8':'13-04-05-16-36-45-44-33-13-02-01-10-30-41-42-33','9':'01-10-30-41-45-36-16-05-04-13-43','!':'26-23,20-20',"'":'26-25','-':'13-33','.':'20-20','?':'05-16-36-45-44-23-22,20-20'}.items()})
adv=lambda c:0 if c=='I' else 2 if c==' ' else 4
def width(t,cw,gap): return sum(adv(c)*cw+gap for c in t)-gap
def field(t,cx,top,cw,ch,gap,slant=0.,square=True,lift=None,turn=None,X=None,Y=None):
    """how far every dot is from the strokes of t, in dots across (a dot is 2 wide and 3 high).  cw, ch: dots for one step of the box; lift(k): rows up for letter k.  Also which letter, and how high in it (0 to 1)"""
    if X is None: Y,X=np.mgrid[0:H,0:W]+.5
    d=np.full(X.shape,99.); who=np.full(X.shape,-1); x0=cx-width(t,cw,gap)/2
    for k,c in enumerate(t):
        if c not in ' _':
            up=lift(k) if lift else 0; v=(top-up+6*ch-Y)*1.5; u=X-x0-slant*v; S=ST[c]; ox=2 if c in "1!'." else 0
            if turn: a=turn(k); uu,vv=u-2*cw,v-4.5*ch; u,v=uu*np.cos(a)+vv*np.sin(a)+2*cw,-uu*np.sin(a)+vv*np.cos(a)+4.5*ch
            for s in S:
                for p,q in zip(s,s[1:]):
                    ax,ay,bx,by=(p[0]-(ox-0)*(c in "1!'.")*0)*cw,p[1]*ch*1.5,q[0]*cw,q[1]*ch*1.5; dx,dy=bx-ax,by-ay; l=dx*dx+dy*dy
                    w=np.clip(((u-ax)*dx+(v-ay)*dy)/l,0,1) if l else 0.; e,f=u-ax-w*dx,v-ay-w*dy
                    r=np.maximum(abs(e),abs(f)) if square and (dx==0 or dy==0) else np.hypot(e,f); m=r<d; d=np.where(m,r,d); who=np.where(m,k,who)
        x0+=adv(c)*cw+gap
    lv=np.zeros(X.shape)
    for k in range(len(t)): up=lift(k) if lift else 0; lv=np.where(who==k,(Y-(top-up))/(6*ch),lv)
    return d,who,lv
ss=lambda f,n=3:None
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
def bay(a=0): return np.tile(BAY,(H//4+1,W//4+1))[a:a+H,a:a+W]+1/32
def tone(a,m,v,ramp):
    """where m: between the colours of the ramp by v (0 to 1), chequered"""
    q=np.clip(v,0,.9999)*(len(ramp)-1); i=np.minimum((q+bay()).astype(int),len(ramp)-1); a[m]=np.array(ramp)[i][m]
def grown(m,n=1):
    for _ in range(n): q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]; m=q
    return m
def moved(m,dx,dy):
    q=np.zeros_like(m); h,w=m.shape
    if abs(dy)>=h or abs(dx)>=w: return q
    q[max(0,dy):min(h,h+dy),max(0,dx):min(w,w+dx)]=m[max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]; return q
# ---------------------------------------------------------------- the styles
def chrome(a,t,cx,top,cw,ch,gap,r,slant=.16,lift=None,turn=None,shine=None,show=99,c=(1,3,0,2),depth=2):
    """the game's own: leaning, chequered from yellow to red with a horizon, standing out to the lower left.  c: light, dark, rim, behind"""
    d,who,lv=field(t,cx,top,cw,ch,gap,slant,True,lift,turn); ok=who<show; m=(d<r)&ok; o=(d<r+.9)&ok; deep=np.zeros_like(m)
    for k in range(1,depth+1): deep|=moved(m,-k,k)
    a[grown(deep|o)]=c[3]; a[deep]=c[1]; a[o]=c[3]; top_=lv<.5
    tone(a,m&top_,lv/.5,[c[2],c[0],c[0]]); tone(a,m&~top_,(lv-.5)/.5,[c[1],c[1],c[0]])
    if shine is not None: y,x=np.mgrid[0:H,0:W]; a[m&(abs(x+y*1.2-shine)<2.2)]=c[2]
    return m
def flat(a,t,cx,top,cw,ch,gap,r,lift=None,show=99,c=(1,3)):
    """plain: round strokes in one colour, and the shadow the ball has, a little to the right and lower.  For everything but the title and the jackpot"""
    d,who,lv=field(t,cx,top,cw,ch,gap,0,False,lift); m=(d<r)&(who<show); a[moved(m,1,1)]=c[1]; a[m]=c[0]; return m
def wood(a,t,cx,top,cw,ch,gap,r,lift=None,show=99,seed=1):
    """sawn planks, nailed together"""
    rng=np.random.RandomState(seed); d,who,lv=field(t,cx,top,cw,ch,gap,0,True,lift); y,x=np.mgrid[0:H,0:W]; jag=rng.rand(W)*.9; m=(d<r-jag[x]*.5*((lv<.05)|(lv>.95)))&(who<show); a[grown(grown(m)|moved(m,1,1)|moved(m,2,2))]=2; a[moved(m,1,1)|moved(m,2,2)]=3; a[m]=1
    grain=((y+(np.sin(x*.35+who*2)*1.2).astype(int))%3==0)&(rng.rand(H,W)<.45); a[m&grain]=3; e=m&~moved(m,0,1); a[e]=0; nail=(d<.8)&((abs(lv-.02)<.05)|(abs(lv-.97)<.05)); a[m&nail&(x%4==0)]=2; return m
def tube(a,t,cx,top,cw,ch,gap,r,lift=None,on=None,c=(1,0,3,2)):
    """a glowing glass tube: a bright heart, a soft edge.  on(k): is letter k alight?  c: heart, light, glow, behind"""
    d,who,lv=field(t,cx,top,cw,ch,gap,.12,False,lift); lit=np.ones(d.shape,bool) if on is None else np.array([on(k) for k in range(len(t))]+[False])[who]
    halo=(d<r*3.1)&(d>=r+.6)&lit; a[halo]=np.where(bay()[halo]<(1-(d[halo]-r)/(2.1*r))*.55,c[2],a[halo]); a[(d<r+1.2)]=c[3]; a[(d<r)]=np.where(lit,c[0],c[2])[d<r]; a[(d<r*.38)&lit]=c[1]; return d<r
def ice(a,t,cx,top,cw,ch,gap,r,lift=None,show=99,grow=1.,seed=3,c=(1,2,0,3)):
    """blocks of ice with snow on top and icicles below.  (colours of the other set)  c: body, shade, snow, rim"""
    rng=np.random.RandomState(seed); d,who,lv=field(t,cx,top,cw,ch,gap,0,True,lift); m=(d<r)&(who<show); drip=np.zeros_like(m); L=(rng.rand(W)**2*6*grow).astype(int)
    for x in range(W):
        for y in np.where(m[:-1,x]&~m[1:,x])[0]:
            if L[x] and x%2: drip[y+1:y+1+L[x],x]=True
    a[grown(m|drip)]=c[1]; y,x=np.mgrid[0:H,0:W]; tone(a,m,np.clip(lv*1.1,0,1),[c[2],c[0],c[0],c[1]]); a[drip]=c[0]; cap=m&~moved(m,0,2); cap|=moved(m,0,-1)&~m&((x*7+who*3)%5>0); a[cap]=c[2]; a[m&((x-y*2+who*5)%17==0)]=c[2]; return m
def ball(a,cx,cy,r,turn=0.,c=(1,3,0),rim=2,only=None):
    """the pinball, r dots across its half, striped, turned by so much"""
    y,x=np.mgrid[0:H,0:W]+.5; u,v=(x-cx)/r,(cy-y)*1.5/r; q=u*u+v*v; m=q<1
    if only is not None: m&=only
    z=np.sqrt(np.maximum(0,1-q)); b=v*np.cos(turn)+z*np.sin(turn); e=(q<(1+1.4/r)**2)&~m
    if rim is not None: a[e if only is None else e&only]=rim
    s=np.clip(.55-.5*u+.55*v,0,1); k=(s+bay()*.35)>.72; a[m]=c[0]; a[m&(abs(b)<.2)]=c[1]; a[m&((u*.6-v*.7)>.62)]=c[1] if r<9 else np.where(bay()<.6,c[1],c[0])[m&((u*.6-v*.7)>.62)]; a[m&k]=c[2]; a[m&((u+.38)**2+(v-.42)**2<.05)]=c[2]; return m
if __name__=='__main__':
    from PIL import Image
    C=np.array([(0x30,0xD2,0),(0xC1,0xE5,0),(0x4C,0x3A,0xB4),(0x9A,0x32,0x36)],np.uint8); C2=np.array([(255,235,215),(0,200,170),(220,60,200),(240,110,40)],np.uint8); P=[]
    a=np.full((H,W),2); chrome(a,'UPSHOT',62,17,2.9,4.0,8.6,2.5,slant=.13,lift=lambda k:k*1.7); P.append((a,C))
    a=np.full((H,W),2); wood(a,'THE',64,4,3.2,2.8,8,2.2); wood(a,'MINE',64,29,4,3.3,9,2.6); P.append((a,C))
    a=np.full((H,W),2); tube(a,'RED',64,6,3.6,2.6,9,1.9); tube(a,'PLANET',64,31,3,2.6,7,1.7); P.append((a,C))
    a=np.full((H,W),3); ice(a,'BLIZZARD',64,15,2.25,3.8,6.6,1.9); P.append((a,C2))
    a=np.full((H,W),2); chrome(a,'JACKPOT',62,17,2.3,3.5,7.4,2.1,slant=.1,lift=lambda k:2*np.sin(k)); P.append((a,C)); a=np.full((H,W),2); ball(a,40,28,24,.5); ball(a,90,28,10,1.5); P.append((a,C))
    o=Image.new('RGB',(3*520,2*350)); [o.paste(Image.fromarray(p[a]).resize((512,336),0),(k%3*520,k//3*350)) for k,(a,p) in enumerate(P)]; o.save('build/letters.png')
