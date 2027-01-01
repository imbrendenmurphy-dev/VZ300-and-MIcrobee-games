"""Six plain voices for the films' sound, and nothing that has to be rounded (the method and render() are HADAL's: VZshmup_VZ300/SOUND-PLAYER.md; the instruments are this game's).
Each is a pulse, high or low; loudness is how wide it is; a pitch lasts a whole number of looks (or a half, a third), so its edges do not flutter.  What is played is how many
are high just then, three at most: two pulses a look (69 and 138 T) give exactly these four steps."""
import numpy as np
WPER=1024; FS=WPER*3546900/(3*70680); P=3*70680/3546900; S16=2*P; TAU=2*np.pi; VOICES,TOP,THIN=6,80,.12        # a picture is 59.8 ms; a sixteenth is two: 125 beats a minute
hz=lambda m:440*2**((np.asarray(m,float)-69)/12)
def whole(p): return min(((max(1,round(p*q)),q) for q in (1,2,3)),key=lambda c:abs(c[0]/c[1]/p-1)+.0012*c[1])
def rnd(k): k=(k*2654435761+12345)&0xFFFFFFFF; k^=k>>15; k=k*2246822519&0xFFFFFFFF; k^=k>>13; return k/4294967296.
fall=lambda a,b,t:lambda q:b+(a-b)*np.exp(-q/t)
class Band:
    """weight (who gives way), when, how long, what, how wide, how many voices strong, kind"""
    def __init__(s): s.ev=[]
    def add(s,w,at,d,f,duty,amp=1,kind='t'): s.ev.append((w,at,d,f,duty,amp,kind))
    def note(s,w,at,d,m,duty,amp=1):
        while m>TOP: m-=12
        s.add(w,at,d,float(m),duty,amp,'n')
    def hiss(s,w,at,d,c0,c1,duty,amp=1): s.add(w,at,d,(c0,c1),duty,amp,'r')
    # ---- the band
    def lead(s,at,d,m,g=.4,echo=True):
        s.note(7,at,min(d*.92,d-.012),m,lambda q:(.17+.24*np.exp(-q/.09))*(g/.4)*(1+.22*np.sin(TAU*5.5*q)*np.clip(q*4-1,0,1)))
        if echo: s.note(1.4,at+3*S16,min(d*.8,.3),m,fall(.15,.12,.1))
    def second(s,at,d,m,g=.2): s.note(4.2,at,d*.9,m,fall(g,g*.7,.12))                 # under the tune
    def bell(s,at,m,g=.34,k=.16): s.note(6.5,at,k*3,m,fall(g,.05,k)); s.note(5.9,at,.035,m+12,.2)
    def bass(s,at,d,m,g=.45): s.note(6,at,d*.82,m,fall(g,.22,.11))
    def pick(s,at,m,g=.2,d=.1): s.note(3,at,d,m,fall(g,.12,.05))                       # the chords, broken up
    def stab(s,at,ms,g=.3,d=.16): [s.note(5+.1*k,at,d,m,fall(g,.14,.08)) for k,m in enumerate(ms)]
    def kick(s,at,g=1.): s.add(9,at,.1,lambda q:46+190*np.exp(-q/.016),fall(.5,.3,.06),2 if g>.6 else 1)
    def snare(s,at,g=1.): s.hiss(8,at,.05+.05*g,3300,1700,fall(.5*min(1,g),.15,.05)); s.add(8.2,at,.045,lambda q:330-2400*q,.4)
    def hat(s,at,g=1.): s.hiss(2,at,.012+.012*g,3600,3200,.4)
    def shaker(s,at,g=1.): s.hiss(2,at,.03*g,3400,2600,.2)
    # ---- what is heard besides
    def crash(s,at,g=1.,d=.7): s.hiss(7.4,at,d,3300,700,fall(.45*g,.05,d*.3)); s.add(9.2,at,.14,lambda q:42+180*np.exp(-q/.03),.45,2)
    def rise(s,at,d,a,b,g=.3): s.add(4.4,at,d,lambda q:hz(a+(b-a)*(q/d)**1.3),lambda q:.1+.4*g*(q/d))
    def whoosh(s,at,d,g=.4): s.hiss(3.4,at,d,500,3000,lambda q:.5*g*np.sin(np.pi*(q/d)**1.6))
    def clink(s,at,m=86,g=.3): s.note(7.8,at,.05,m-12,g); s.hiss(7.7,at,.012,3600,3000,.5); s.note(7.6,at+.03,.13,m-5,fall(g*.8,.1,.05))
    def bump(s,at,k=0): s.add(8.6,at,.1,lambda q:(520+90*k)*np.exp(-q/.07)+120,fall(.5,.2,.05),2); s.hiss(8.1,at,.02,3200,2400,.4)
    def zap(s,at,a=900,b=160,d=.16): s.add(7.9,at,d,lambda q:a*(b/a)**(q/d),fall(.4,.2,.08))
    def roll(s,at,d,g=.14): s.add(2.6,at,d,lambda q:58+22*np.sin(TAU*q*1.7),g)
    def rumble(s,at,d,g=.5): s.hiss(7.2,at,d,900,160,lambda q:g*(1-q/d)**.7); [s.add(8.8,at+k*.23+.07*(k%3),.12,lambda q,k=k:(90-4*k)*np.exp(-q/.08)+36,.45,2) for k in range(int(d/.23))]
    def coin(s,at): s.note(8.3,at,.06,71,.35); s.note(8.3,at+.06,.28,76,fall(.35,.05,.1))
def render(ev,n,turn=False):
    """events -> how many voices are high, 0 to 3, look by look; turn: what rings on after the end is heard at the beginning"""
    N=n+6*int(FS); y=np.zeros(N,np.int8); busy=np.zeros(N,np.int8); taken={}
    for w,at,d,f,duty,amp,kind in sorted(ev,key=lambda e:-e[0]):
        a,b=max(0,int(round(at*FS))),min(N,int(round((at+d)*FS)))
        if b-a<8: continue
        if kind=='n' and any(min(b,v)-max(a,u)>.5*(b-a) for u,v in taken.get(f,())): continue
        ok=busy[a:b]+amp<=VOICES
        if ok.mean()<.4: continue
        k=np.arange(b-a); q=k/FS; du=np.broadcast_to(duty(q) if callable(duty) else np.float64(duty),q.shape); du=np.where(du<.035,0,np.clip(du,THIN,.5))
        if kind=='n': taken.setdefault(f,[]).append((a,b)); u,v=whole(FS/hz(f)); per=u/v; on=(k*v%u)<v*np.maximum(1,np.round(du*per))
        elif kind=='r': r=np.log(f[1]/f[0])/d+1e-9; c=np.floor(f[0]*(np.exp(r*q)-1)/r).astype(np.int64); on=rnd(c+a*7)<du
        else: g=np.broadcast_to(f(q) if callable(f) else np.float64(f),q.shape); per=FS/g; on=(np.cumsum(1/per)%1)*per<np.maximum(1,np.round(du*per))
        on=on&(du>0)&ok; y[a:b]+=on.astype(np.int8)*amp; busy[a:b]+=(ok*amp).astype(np.int8)
    if turn: y[:N-n]+=y[n:]
    return np.minimum(y[:n],3).astype(np.uint8)
