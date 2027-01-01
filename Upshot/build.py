#!/usr/bin/env python3
"""py build.py [zip] : release/UPSHOT.VZ, UPSHOT.DAT.   py build.py code : only the program and its tables, into the UPSHOT.DAT that is there.
UPSHOT.DAT in units of 2K: 0 magic and boot.asm, 2 main.asm, 7 test pattern, 8 the player (reel.asm), 10 its tables for each output, 13 the two copies of the scores,
15 a game's waves for each output, 18 front.asm, 22 the tables, 13 each: lists, rules and sounds (4), distance map (7), its ball (2); 61 fx.asm, 62 its dots; 64 the films with sound (tools/show.py), then the pictures.
A picture: 56 rows x 32 bytes, at 1792 its camera (camera() below), at 1809 what comes and goes (tools/Rast.cs), at 2041 the latch byte."""
import os,sys,subprocess,zlib,math,pickle,re
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'tools')
import mkzip,render,show,sound,effects,scorefont,loading,gauge,fxdots,moments; from table import *
VZ='../../VZonPC/tools/'; UNIT=2048; BSECS=7; MAINU,MAINN,PATU,PLAYU,R_BOOK,BOOKU,WAVEU,FRONTU,FRONTN,TABU,TABN,SDFN,SPRN,FILMU=2,5,7,8,10,13,15,18,4,22,4,7,2,64; FXU=61; STEP=TABN+SDFN+SPRN; DATA=0xA000; TORG=0xB400; SPR=0xF000; YO=2      # every y in the Z80 is 2 more
GL="0123456789 +-%/.,ABCDEFGHIJKLMNOPQRSTUVWXYZ:!"
GF=dict(zip(GL,"""75557 26227 71747 71717 55711 74717 74757 71122 75757 75717 00000 02720 00700 51245 11244 00002 00024
75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 75573 75655 74717 72222
55557 55552 55775 55255 55222 71247 02020 22202""".split()))
glyph=lambda ch:[sum((0 if int(d)>>k&1 else 2)<<(2*k+2) for k in (2,1,0))|2 for d in GF[ch]]
text=lambda s:'db '+','.join(str(GL.index(c)) for c in s)+',$FF'
def zasm(src,out): subprocess.check_call([sys.executable,VZ+'zasm.py',src,'-o','build/%s.bin'%out,'--sym','build/%s.sym'%out],stdout=open('build/asm.log','w')); return open('build/%s.bin'%out,'rb').read()
symbols=lambda n:{p[1]:int(p[0],16) for p in (l.split() for l in open('build/%s.sym'%n)) if len(p)>=2}
w16=lambda v:(int(round(float(v)))&0xFFFF).to_bytes(2,'little'); fx=lambda v:int(round(v*256))
U=lambda v:int(round(v*655.36))                             # units a second -> the Z80's speed: 65536ths of a unit a step
dist=lambda d:np.clip(np.round(d*128),-127,127).astype(np.int8).tobytes()
def camera(p):
    """tx, ty, distance (half), up (half), then eighths: f x y z, r x y, u x y z (127 = 1, u two thirds), and which row of the size table"""
    f,r,u,_=basis(p); D=p[2]; k=0 if D<=22 else 1 if D<=44 else 2; q=(1,.5,.25)[k]; c=lambda v:max(-127,min(127,round(v*q*128)))&255
    return w16(p[0]*256)+w16((p[1]+YO)*256)+w16((D+f[2]*R)*q*128)+w16(u[2]*R*q*128*2/3)+bytes([c(f[0]),c(f[1]),c(f[2]),c(r[0]),c(r[1]),c(u[0]*2/3),c(u[1]*2/3),c(u[2]*2/3),k*32])
RAD=(1.4,3.3,5,6,7); FRAMES=6
def rim(r):
    """a ball's outline: how far its box reaches from the middle, which dots of it are the ball"""
    hw=math.ceil(r-.5); ry=r*2/3; hr=max(1,round(ry-.2)); y,x=np.mgrid[-hr:hr+1,-hw:hw+1]; return hw,hr,ry,(x/r)**2+(y/ry)**2<=1.08
dots=lambda e:(e[:,0::4]<<6|e[:,1::4]<<4|e[:,2::4]<<2|e[:,3::4]).astype(np.uint8).tobytes()
def places(g,w,back):
    """a picture at each of the four places in a byte"""
    o=b''
    for s in range(4): e=np.full((g.shape[0],w*4),back); e[:,s:s+g.shape[1]]=g; o+=dots(e)
    return o
def shade(r):
    """what is seen of a ball's shadow, a little to the right and lower: in a box that begins where the ball's does"""
    hw,hr,ry,on=rim(r); y,x=np.mgrid[-hr:hr+5,-hw:hw+7]; in_=lambda u,v,a,c:(u/a)**2+(v/c)**2<=1.08; q=in_(x-max(1,round(r*.5)),y-max(1,round(r*.3)),max(.9,r*.95),max(.7,r*.62))&~in_(x,y,r,ry); return q&((x+y)%2==0) if r>2 else q      # chequered: the floor shows through
def both(r):
    """the biggest: how large a box holds ball and shadow"""
    j,i=np.nonzero(shade(r)); on=rim(r)[3]; return max(on.shape[0],j.max()+1),max(on.shape[1],i.max()+1)
def balls(t):
    """six sizes x six turns x four places in a byte; 0 around it.  First a table: bytes across, rows, half width, half height, where, bytes of one picture.  Then the same for what is seen of
    their shadows, a little to the right and lower: as they look on the bare floor"""
    cols=t.BALL; tab=sh=dat=b''; at=SPR+16*len(RAD)
    for r in RAD:
        hw,hr,ry,on=rim(r); rows,n=on.shape
        if r==RAD[-1]: rows,n=both(r)
        w=(n+3+3)//4; tab+=bytes([w,rows,hw,hr])+w16(at+len(dat))+w16(w*rows)
        for k in range(FRAMES):
            a=math.pi*k/FRAMES; g=np.zeros((rows,n),int)
            for j,i in zip(*np.nonzero(on)):
                x,y=(i-hw)/r,-(j-hr)/ry; z=math.sqrt(max(0,1-x*x-y*y)); b=y*math.cos(a)+z*math.sin(a); c=0
                if r>2:
                    if abs(b)<.27 or abs(x)>.88: c=1
                    elif x*.6-y*.7>.62: c=2
                    if (x+.35)**2+(y-.4)**2<.05: c=0
                g[j,i]=cols[c]
            if r==RAD[-1]: g[shade(r)[:rows,:n]]=t.SHADE
            dat+=places(g,w,0)
    for r in RAD:
        if r==RAD[-1]: sh+=bytes(8); continue                    # (it is in the ball's own pictures)
        hw,hr,ry,on=rim(r); q=shade(r)
        j,i=np.nonzero(q); y0,y1,x0,x1=j.min(),j.max(),i.min(),i.max(); q=q[y0:y1+1,x0:x1+1]; w=(x1-x0+1+6)//4; sh+=bytes([w,len(q),(hw-x0)&255,(hr-y0)&255])+w16(at+len(dat))+w16(w*len(q)); dat+=places(np.where(q,t.SHADE,t.FLOORC),w,t.FLOORC)
    assert len(tab+sh+dat)<=SPRN*UNIT,len(tab+sh+dat); return tab+sh+dat
def common(t):
    """what every table needs, at the same places in each"""
    out=bytearray(); sy={}
    def put(n,b,align=1): out.extend(bytes(-len(out)%align)); sy[n]=DATA+len(out); out.extend(b)
    put('PERS',bytes(min(255,round(2400/(i/8))) if i>8 else 255 for i in range(256)),256)
    x,y=np.meshgrid(np.arange(18)*.25-1,np.arange(18)*.25-2); put('FLIPM',b''.join(dist(flipper(x,y,k)) for k in range(FPOS)))
    size=lambda i,q:min(range(len(RAD)),key=lambda k:abs(RAD[k]-90*q/((i+.5)))) ; put('SIZES',bytes(size(i,q) for q in (1,.5,.25) for i in range(32)))
    m=b''; L=[]
    for r in RAD+RAD[-1:]:
        on=rim(r)[3]
        if r==RAD[-1]: q=np.zeros(both(r),bool); q[:on.shape[0],:on.shape[1]]=on; on=q|shade(r)[:q.shape[0],:q.shape[1]] if len(L)==len(RAD) else q
        L.append(len(m)); m+=places(np.where(on,0,3),(on.shape[1]+6)//4,3)
    put('MASKS',m); put('MATS',b''.join(w16(sy['MASKS']+k) for k in L)); put('KEYF',bytes(sum(3<<s for s in (0,2,4,6) if (b>>s&3)!=t.FLOORC) for b in range(256)),256); c=cover(t); assert len(c)<=512; put('COVER',c.ljust(512,b'\0'))
    assert len(out)<=TORG-DATA,len(out); return bytes(out).ljust(TORG-DATA,b'\0'),sy
def cover(t):
    k='%08x'%zlib.crc32(open('tools/table.py','rb').read()); f='build/%s.cover'%t.KEY
    if not os.path.exists(f) or open(f,'rb').read(8).decode()!=k: open(f,'wb').write(k.encode()+t.cover())
    return open(f,'rb').read()[8:]
BUMP=dict(U_LX=5,U_LY=2,U_LUP=6,U_HX=9,U_HY=3,U_HUP=9)          # pushing the table, units a second: a tap (sideways, and up with it; up alone), and what a shove adds
def rules(t,at,rows,base,C,len_):
    """a table's lists (as source) and its own code, assembled at TORG"""
    qb=lambda v:round(v*4)&255; ii={k:i for i,k in enumerate(t.IDS)}; L=[]; w=lambda *v:' dw '+','.join(str(x) for x in v); b=lambda *v:' db '+','.join(str(x) for x in v)
    ry=[fx(v+YO) for v in t.RTY]; L+=[' org TORG',w('t_name','objs','bars','ramps','flips','cups','mags','crows',-round(t.GRAV*6.5536),fx(t.CAMY[1]+YO),*ry,at['FLYU'],at['FALLU'],at['DOORU']),b(base&255,base>>8&255,base>>16,0,t.LATCH,t.DIV+YO,ii['kick1'],0)]
    L+=[' jp '+k for k in 'newt tick bar ramp cup obj mag goal'.split()]+[' assert $==TORG+64',w('sfxs','place','rush'),b(t.SHADE*85,t.FLOORC*85),' jp bump',w(len_)]
    o=[(x,y,r,1) for x,y,r in t.BUMPERS]+[(x,y,r,5) for x,y,r in t.COILS]+([(4.5,9.4,2.15,2),(2*CX-4.5,9.4,2.15,3)] if t.SLINGS else [])
    L.append('objs:'); L+=[b(qb(x),qb(y+YO),math.ceil((q+R)*4+.7),k) for x,y,q,k in o]+[b(255)]
    L+=['bars:',b(len(t.BARS))]+[b(qb(y+YO),qb(x0-.4),round((x1-x0+.8)*4)+1)+'\n'+w(fx(y+YO))+'\n'+b(int(k!='door'),ii[k]) for k,(x0,x1,y) in t.BARS.items()]
    P=[railpath(p,.8) for p in t.RAILS]; L.append('ramps:')
    for k,p in enumerate(P): L+=[w(fx(t.RAILS[k][0][0]-1),fx(t.RAILS[k][0][1]+YO-.3),'path%d'%k),b(len(p),k),w(U(t.EXITS[k][0]),U(t.EXITS[k][1]))]
    L+=[w(0,'$FFFF'),'flips:',b(len(t.flips))]
    for x,y,d in t.flips: lo=(0 if d>0 else 9) if y==FY else int(x-1 if d>0 else x-FLEN-1); L+=[b(int(y+YO)-3,lo,9 if d>0 and y==FY else 12 if y==FY else 6,int(d>0)),w(fx(y+YO),fx(x if d>0 else 2*CX-x))]
    L+=['cups:',b(len(t.SAUCERS))]+[b(int(y+YO)-1)+'\n'+w(fx(x),fx(y+YO)) for x,y in t.SAUCERS]
    L+=['mags:',b(len(t.MAGNETS))]+[b(int(y+YO)-1)+'\n'+w(fx(x),fx(y+YO))+'\n'+b(k,ii[next(n for n in t.lamps if t.lamps[n][:2]==(x,y))]) for x,y,k in t.MAGNETS]
    L+=['crows:']+[w(a)+'\n'+b(m|(n>1)<<7) for a,m,n in rows]
    for k,p in enumerate(P): L+=['path%d:'%k]+[w(fx(x),fx(y+YO),fx(z)) for x,y,z in p]
    L.append('t_name: '+text(t.NAME.center(18)))
    X={'ID_'+k.upper():i for i,k in enumerate(t.IDS)}; X.update(U_CUP=U(9),GRAVP=round(t.GRAV*6.5536),GRAV0=round(2*6.5536),WAIT=75,WIND=U(.55),U_THROW=U(38),U_BX=U(5),U_AX=U(8),U_AY=U(11),U_POST=U(20),HITS=3,**{k:U(v) for k,v in BUMP.items()},**{'SND_'+k.upper():effects.ID.index(k)+1 for k in ('nudge','shove','warn','tilt','ride')},**{k:at[k] for k,_ in moments.FILMS[t.KEY]},**{'N'+k:moments.N[k] for k,_ in moments.FILMS[t.KEY]})
    if t.KEY=='mars': (xa,ya),(xb,yb)=t.SAUCERS[:2]; X.update(XA=fx(xa),YA=fx(ya+YO),XB=fx(xb),YB=fx(yb+YO))
    src=re.sub(r'(?m)txt "(.*)"$',lambda m:text(fit(m[1])),open('src/%s.asm'%t.KEY).read()+open('src/bump.asm').read()+open('src/moment.asm').read())
    own=set(re.findall(r'(?m)^(\w+):',src+'\n'+'\n'.join(L)+'\n'+effects.source(t.KEY))); ex=symbols('main'); X.update({k:v for k,v in ex.items() if '.' not in k and k.lower() not in {n.lower() for n in own} and k not in X})
    open('build/r_%s.asm'%t.KEY,'w').write('\n'.join('%s equ %d'%kv for kv in X.items())+'\n'+'\n'.join(L)+'\n'+src+'\n'+effects.source(t.KEY)); m=zasm('build/r_%s.asm'%t.KEY,'r_'+t.KEY); assert len(m)<=TABN*UNIT-(TORG-DATA),len(m); print('%s: rules and lists %d of %d bytes'%(t.NAME,len(m),TABN*UNIT-(TORG-DATA))); return m
def fit(v): assert len(v)<=18,v; return v.center(18)
def strips():
    """the films with sound, strip by strip: n x 2048"""
    sound.strips(); F=show.films([f for f in show.FILMS]); out={}
    for nm,fs,turn in show.STRIPS: out[nm]=sound.units(nm,[(q[1],q[2],tuple(q[3])) for q in fs],turn,np.concatenate([show.pack(F[q[0]]).reshape(-1,1792) for q in fs]),np.concatenate([show.marks(q[0]) for q in fs]))
    return out
def book(k):
    """a copy of the scores (front.asm) as they are to begin with"""
    N=('ACE ZIP KIT TAZ OLI','VEX NOVA ROY MAX ZOE','IVY SKY FIN JAX PIP'); d=bytearray()
    for t in range(3):
        for q,nm in enumerate(N[t].split()): d+=bytes(int(c) for c in '%06d'%((100000,75000,50000,30000,15000)[q]))+bytes(ord(c)-65 for c in nm[:3])
    b=bytearray(510); b[:8]=b'UPSHOTSV'; b[8]=k; b[9]=1; b[10:10+139]=bytes(d)+bytes([0,0,0,0]); a=0x17; c=0x5A
    for x in b: a=(a+x)&255; c=(a+c)&255; c=(c<<1|c>>7)&255
    return bytes(b)+bytes([a,c])
def pattern():
    b=bytearray(b'UPSHOT01'); x=0xACE1
    while len(b)<UNIT: x^=(x<<7)&0xFFFF; x^=x>>9; x^=(x<<8)&0xFFFF; b.append(x&255)
    return bytes(b)
def main():
    code='code' in sys.argv; T=[t() for t in TABLES]; P=[pickle.load(open('build/%s.pkl'%t.KEY,'rb')) for t in T] if code else [render.one(t) for t in T]
    coms=[common(t) for t in T]; sy=coms[0][1]; assert all(c[1]==sy for c in coms); pat=pattern(); a=b=0
    for x in pat: a=(a+x)&255; b=(b+a)&255; b=(b<<1|b>>7)&255
    S_=strips(); off={}; u=FILMU
    for nm,d in S_.items(): off[nm]=u; u+=len(d)
    PICU=u+(u&1); at=lambda f:sum(32*q[2] for q in show.STRIPS[0][1][:[q[0] for q in show.STRIPS[0][1]].index(f)])
    ident=zlib.crc32(b''.join(open(f,'rb').read() for f in ['build.py','tools/table.py','tools/Rast.cs','tools/effects.py','tools/fxdots.py','tools/moments.py','tools/gauge.py','tools/loading.py','tools/ways.py','tools/show.py','tools/music.py','tools/six.py','tools/sound.py']+sorted('src/'+f for f in os.listdir('src'))))&0xFFFF
    assert FILMU>=FXU+2 and FXU>=TABU+STEP*len(T); C=dict(sy); C.update(SQ=0x6400,PLAYU=PLAYU,R_BOOK=R_BOOK,BOOKU=BOOKU,WAVEU=WAVEU,FXU=FXU,FRONTU=FRONTU,FRONTN=FRONTN,ATTRU=off['ATTR'],ATTRN=len(S_['ATTR']),TITLEAT=at('title'),SCOREAT=at('scores'),NAMEU=off['NAME'],NAMEN=len(S_['NAME']),OUTU=off['OUT0'],OUTN=len(S_['OUT0']),JACKU=off['JACK0'],JACKN=len(S_['JACK0']),IDENT=ident,PATU=PATU,PATSUM=b<<8|a,TABU=TABU,TABN=TABN,TABSTEP=STEP,TABLES=len(T),SDFN=SDFN,SPRN=SPRN,TORG=TORG,RAILU=4,GKICK=4+gauge.PULLS+1,NFLY=NFLY,NDOOR=NDOOR,NFALL=NFALL,ZN=ZN,
        FXP=fx(FX),FYP=fx(FY+YO),MIRX=fx(2*CX),LANEX=fx(18.2),CAMX0=fx(CAMX[0]),CAMX1=fx(CAMX[1]),CAMY0=fx(7.5+YO),
        NROW=round((CAMX[1]-CAMX[0])*NEARX)+1,GRAV=round(18*6.5536),U_CAP=U(42),U_BUMP=round(U(20)*256/126),U_SL1=U(13),U_SL2=U(8),U_KICK=U(36),U_SAVE=U(40),U_PUL0=U(26),U_PULL=round(U(18)/44),U_NINE=U(9))
    open('build/const.inc','w').write(''.join('%s equ %d\n'%(k,v) for k,v in C.items()))
    S=dict(s_panel='000000 BALL 3 ',s_pull='PULL THE STICK DOWN, LET GO',s_pick='LEFT, RIGHT: ANOTHER TABLE')
    S.update({k:fit(v) for k,v in dict(s_demo='DEMO: PRESS FIRE',s_over='GAME OVER',s_kick='KICKBACK',s_save='SAVED',s_tilt='TILT',s_last='LAST BALL',s_jackpot='JACKPOT! 50,000',s_again='AGAIN, FOR MORE').items()})
    open('build/data.inc','w').write('font: db %s\n'%','.join(str(x) for ch in GL for x in glyph(ch))+''.join('%s: %s\n'%(k,text(v)) for k,v in S.items())+effects.fxv())
    m=zasm('src/main.asm','main'); print('program %d of %d bytes'%(len(m),0x2400)); assert len(m)<=0x2400; f=[n*n//4 for n in range(512)]; m=m.ljust(0x2400,b'\0')+bytes(v&255 for v in f)+bytes(v>>8 for v in f); assert len(m)==MAINN*UNIT
    def part(src,inc,syms,at,size,extra=''):
        open('build/%s.inc'%inc,'w').write(''.join('%s equ %d\n'%(k,v) for n in syms for k,v in symbols(n).items() if '.' not in k)+extra); x=zasm('src/%s.asm'%src,src); print('%s %d of %d bytes'%(src,len(x),size)); assert len(x)<=size; return x
    player=part('reel','r_main',['main'],0xC000,0xC00); tk=symbols('reel')['tk']
    fxm=part('fx','r_main',['main'],0xCC00,UNIT); dots_=fxdots.data(0xCC00+len(fxm),UNIT-len(fxm)); print('dots %d, %d bytes of 960'%tuple(map(len,dots_))); fxm+=dots_[0]; assert both(RAD[-1])[0]-rim(RAD[-1])[3].shape[0]==2
    db=lambda b:' db '+','.join(map(str,b)); fi='midfont:'+''.join(db(scorefont.pack(scorefont.small_(c)))+'\n' for c in scorefont.CH)+'bigfont:'+''.join(db(scorefont.pack(scorefont.big(c)))+'\n' for c in scorefont.CH[:28])
    fi+=''.join('%s: %s\n'%(k,text(v.center(32))) for k,v in dict(s_show='FIRE: PLAY    T: SOUND OUTPUT',s_name='KEYS: , AND . THEN Z',s_out='KEYS: , AND . THEN Z').items()); open('build/front.inc','w').write(fi)
    front=part('front','r_play',['main'],0xA000,FRONTN*UNIT,''.join('%s equ %d\n'%(k,v) for k,v in symbols('reel').items() if k in ('tk','cn')))
    base=PICU; blocks=[]
    for t,(pos,at,rows) in zip(T,P):
        x,y=np.meshgrid(np.arange(82)*.25,np.arange(int((t.H+YO+1)*4))*.25-YO); low=dist(t.solid(x,y)); assert len(low)<=SDFN*UNIT; blocks.append((coms[T.index(t)][0]+rules(t,at,rows,base,C,len(pos)),low,balls(t))); base+=len(pos)+gauge.N
    n=base-PICU; total=base+(base&1); screen=lambda t:','.join(str(ord(c)&63) for c in t.center(32)[:32]); msg=lambda t:','.join(str(ord(c)&63) for c in t)+',0'
    B=dict(s_title='U P S H O T',s_load='LOADING ...',s_ecard='THE CARD DID NOT READ WELL',s_efrag='UPSHOT.DAT: COPY IT AGAIN',s_eold='UPSHOT.DAT IS ANOTHER VERSION')
    open('build/boot.inc','w').write('UNITS equ %d\nRES equ $4000\nRESU equ %d\nRESN equ %d\nIDENT equ %d\n'%(total//2,MAINU,MAINN,ident)+''.join('%s: db %s\n'%(k,screen(t)) for k,t in B.items())+'picture: db %s\n'%','.join(map(str,loading.squeezed())))
    boot=zasm('src/boot.asm','boot'); assert len(boot)<=BSECS*512 and total//2<65535
    open('build/stub.inc','w').write('PSECS equ %d\nPSIZE equ %d\nPSUM equ %d\ne_file: db %s\ne_card: db %s\ne_old: db %s\n'%(BSECS,len(boot),sum(boot)&255,msg('NO UPSHOT.DAT'),msg('CARD READ ERROR'),msg('WRONG UPSHOT.DAT')))
    zasm('src/stub.asm','stub'); assert os.path.getsize('build/stub.bin')+24<=512; subprocess.check_call([sys.executable,VZ+'mkvz.py','build/stub.bin','release/UPSHOT.VZ','0x7B00','UPSHOT'])
    h=bytearray(FILMU*UNIT); h[:8]=b'UPSHOT01'; h[512:512+len(boot)]=boot
    bk=[book(k) for k in (0,1)]
    for u,x in [(MAINU,m),(PATU,pat),(PLAYU,player),(FRONTU,front),(FXU,fxm),(FXU+1,dots_[1])]+[(R_BOOK+k,sound.tables(k)) for k in range(3)]+[(WAVEU+k,effects.pages(k)[:UNIT]) for k in range(3)]+[(BOOKU+k,bk[k]) for k in (0,1)]+[(TABU+STEP*k+d,x) for k,q in enumerate(blocks) for d,x in zip((0,TABN,TABN+SDFN),q)]: h[u*UNIT:u*UNIT+len(x)]=x
    if code:
        with open('release/UPSHOT.DAT','r+b') as f: assert os.path.getsize('release/UPSHOT.DAT')==total*UNIT; f.write(h); [f.write(d.tobytes()) for d in S_.values()]
    else:
        short=0
        with open('release/UPSHOT.DAT','wb') as f:
            f.write(h); [f.write(d.tobytes()) for d in S_.values()]; f.write(bytes(PICU*UNIT-f.tell()))
            for t,(pos,at,rows) in zip(T,P):
                cams={}; pic=np.memmap('build/%s.bin'%t.KEY,np.uint8,'r').reshape(-1,UNIT); assert len(pic)==len(pos); rest,plun=gauge.pictures(pic[:4],t.KEY); pos=pos+pos[:4]+pos[:1]*(gauge.N-4)
                for a in range(0,len(pos),8192):
                    q=np.array(pic[a:a+8192])
                    if a==0: q[:4]=rest
                    if a+8192>=len(pic): q=np.concatenate([q,plun])
                    for i in range(len(q)):
                        v,p,_=pos[a+i]
                        if p not in cams: cams[p]=np.frombuffer(camera(p),np.uint8)
                        q[i,1792:1809]=cams[p]
                        if v%1000>3: q[i,1808]=255
                        else:
                            e=1809
                            while q[i,e]!=255: e+=2+int(q[i,e+1])
                            q[i,1808]&=254; short+=e<1920; q[i,1808]|=e<1920
                    q[:,2041]=t.LATCH; f.write(q.tobytes())
            f.write(bytes(total*UNIT-f.tell())); print('%d pictures need no last quarter'%short)
    print('UPSHOT.DAT %.1f MB, %d pictures'%(total*UNIT/1e6,n))
    if 'zip' in sys.argv: mkzip.make('release/UPSHOT-sd.zip','UPSHOT',['release/UPSHOT.VZ','release/UPSHOT.DAT','GUIDE.TXT'])
if __name__=='__main__': main()
