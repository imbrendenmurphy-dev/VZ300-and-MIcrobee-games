"""UPSHOT's own tunes, for the band of six.py.  A bar is 32 pictures (16 sixteenths, 125 beats a minute).  Few parts: a tune to hum, a bass, a broken chord, drums.
Tunes: (chord, notes as name:sixteenths, r a rest).  Everything is in reach of everybody's whistle: A4 to G5."""
from six import *
N_={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n): return N_[n[0]]+n.count('#')-n[1:].count('b')+12*(int(n[-1])+1)
def chord(c):
    r=N_[c[0]]+(c[1:2]=='#')-(c[1:2]=='b'); t=c[2:] if c[1:2] in ('#','b') else c[1:]; b=36+r; b-=12*(b>45); return b,sorted(57+(r+q-57)%12 for q in {'':(0,4,7),'m':(0,3,7),'7':(4,7,10),'s':(0,5,7)}[t])
L=lambda s:[(c.strip(),m.strip()) for c,m in (q.split('|') for q in s.strip().split('\n'))]
HOOK=L("""D | A4:2 D5:4 A4:2 F#5:4 E5:2 D5:2
C | E5:6 C5:2 G4:4 r:4
G | B4:2 D5:4 B4:2 G5:4 F#5:2 D5:2
D | E5:2 F#5:6 D5:4 r:4
D | A4:2 D5:4 A4:2 F#5:4 E5:2 D5:2
C | E5:6 C5:2 G5:4 E5:4
G | D5:3 B4:3 G4:2 A4:3 C#5:3 E5:2
D | D5:6 r:2 D5:2 D5:2 r:4""")
LIFT=L("""Bm | F#5:6 D5:2 B4:4 D5:4
G | G5:6 D5:2 B4:6 r:2
D | F#5:6 D5:2 A4:4 D5:4
A | E5:10 r:2 E5:2 F#5:2
G | G5:6 F#5:2 D5:4 B4:4
D | F#5:6 E5:2 D5:4 A4:4
Em | E5:3 G5:3 E5:2 D5:3 E5:3 G5:2
A7 | A4:2 C#5:2 E5:2 G5:2 E5:4 A4:4""")
MINE=L("""G | G4:2 A4:2 B4:2 D5:2 E5:4 D5:4
G | B4:2 D5:2 B4:2 A4:2 G4:6 r:2
C | E5:2 G5:2 E5:2 D5:2 C5:4 E5:4
G | D5:2 B4:2 G4:2 A4:2 B4:6 r:2
G | G4:2 A4:2 B4:2 D5:2 E5:4 D5:4
Em | G5:2 E5:2 D5:2 B4:2 E5:6 r:2
D7 | F#5:2 E5:2 D5:2 A4:2 C5:4 A4:4
G | G4:4 D5:2 B4:2 G4:4 r:4""")
MARS=L("""Em | E5:8 B4:4 G4:4
Em | F#5:6 E5:2 B4:8
C | G5:8 E5:4 C5:4
D | F#5:6 D5:2 A4:8
Em | E5:3 G5:3 B4:2 E5:3 G5:3 F#5:2
C | E5:8 G4:4 C5:4
Am | A4:4 C5:4 E5:4 G5:4
B | F#5:8 D#5:6 r:2""")
BLIZ=L("""Am | E5:2 r:2 A4:2 C5:2 E5:2 r:2 D5:2 C5:2
G | B4:2 r:2 G4:2 B4:2 D5:4 B4:4
F | C5:2 r:2 A4:2 C5:2 F5:2 r:2 E5:2 D5:2
E | E5:4 B4:4 G#4:4 B4:4
Am | E5:2 r:2 A4:2 C5:2 E5:2 r:2 D5:2 C5:2
G | D5:2 r:2 B4:2 D5:2 G5:4 D5:4
F | C5:2 D5:2 E5:2 F5:2 G5:4 F5:4
E7 | E5:4 D5:4 B4:4 G#4:4""")
NAME=L("""D | F#4:2 A4:2 D5:4 A4:2 D5:2 F#5:4
G | G5:4 D5:4 B4:4 D5:4
A | E5:2 C#5:2 A4:4 C#5:2 E5:2 G5:4
D | F#5:6 E5:2 D5:4 r:4
Bm | D5:2 F#5:2 B4:4 D5:2 F#5:2 B4:4
G | G5:4 F#5:2 E5:2 D5:4 B4:4
A7 | C#5:2 E5:2 G5:4 E5:2 C#5:2 A4:4
D | D5:4 F#5:2 A4:2 D5:4 r:4""")
DR=dict(rock=('K..k..K...K.....','....S.......S..s','h.h.h.h.h.h.h.hh'),train=('K.......K.......','..s.S.s...s.S.ss','h...h...h...h...'),half=('K.....k...K.....','........S.......','h...h...h...h...'),soft=('K.......K.......','....s.......s...','hhhhhhhhhhhhhhhh'),none=('','',''),four=('K...K...K...K...','....S.......S...','..h...h...h...h.'),fill=('K...K...K..K..K.','....S..S..S.SSSS','h.h.h.h.........'))
BS=dict(rock='1.1.15.1.1.15.8.'.replace('15','1.'),drive='1.1.1.1.5.5.8.5.',two='1.....5.1.....5.'.replace('1.....5.','1...5...'),half='1.....1...5...8.',soft='1...5...8...5...')
def play(h,t0,bars,drums='rock',bass='drive',lead='lead',arp=.18,second=0,echo=True):
    for b,(c,mel) in enumerate(bars):
        at=lambda q:t0+(16*b+q)*S16; r,ch=chord(c); dr=DR[drums if b%8!=7 or drums in ('none','soft') else 'fill']; q=0
        for w in mel.split():
            n,d=w.split(':'); d=int(d)
            if n!='r':
                m=midi(n)
                if lead=='lead': h.lead(at(q),d*S16,m,echo=echo)
                elif lead=='bell': h.bell(at(q),m,k=.1+.03*d)
                elif lead=='pluck': h.note(7,at(q),min(.3,d*S16*.9),m,fall(.42,.1,.07))
                elif lead=='glide': h.add(7,at(q),d*S16*.95,(lambda q_,m=m:hz(m-2.5*np.exp(-q_/.05)+.28*np.sin(TAU*5.2*q_)*np.clip(q_*3,0,1))),.3); echo and h.note(1.4,at(q)+4*S16,.25,m,.14)
                if second and d>=4: below=[x for x in [z+12*o for z in ch for o in (-1,0,1)] if x<m-2]; h.second(at(q),d*S16,max(below),second)
            q+=d
        for q,x in enumerate(BS[bass] if bass else ''):
            if x in '158': h.bass(at(q),S16*(2 if bass!='half' else 3.5),r+{'1':0,'5':7,'8':12}[x] if r+7<53 else r)
        if arp:
            A=[ch[0],ch[1],ch[2],ch[1]]
            for q in range(0,16,1 if lead!='bell' else 2): h.pick(at(q),A[q%4 if lead!='bell' else q//2%4]+(12 if lead=='bell' else 0),arp*(1 if q%4==0 else .75),S16*.8)
        for q in range(16):
            k,s,t=[(v[q] if v else '.') for v in dr]
            if k in 'Kk': h.kick(at(q),1 if k=='K' else .5)
            if s in 'Ss': h.snare(at(q),1 if s=='S' else .4)
            if t=='h': (h.shaker if drums=='soft' else h.hat)(at(q),1.4 if q%4==0 else .8)
BAR=16*S16
def piece(name,bars,fx=()):
    """a film's sound: what it plays from its first picture on, and its effects: (picture, name of a Band's sound, what it wants)"""
    h=Band(); B=lambda b,q=0:(16*b+q)*S16
    if name=='intro':                                       # the plunger is pulled, the ball goes up, the six letters come down on the beat
        for b in range(4):
            for q in range(0,16,2): h.bass(B(b,q),2*S16,38 if b<2 else 41 if b==2 else 43,.3+.04*b)
            for q in range(16): h.pick(B(b,q),(62,65,69,65)[q%4]+(0,0,3,5)[b] if b else 62,.13+.02*b); b>1 and q%2==0 and h.hat(B(b,q))
            b and [h.kick(B(b,q)) for q in (0,8)]
        for k,(c,ms) in enumerate((('D',(62,66,69)),('D',(62,66,69)),('G',(62,67,71)),('G',(62,67,71)),('A',(64,69,73)),('A',(64,69,76)))): at=B(4,k*4); h.stab(at,ms,.34,.22); h.bass(at,3*S16,chord(c)[0]); h.kick(at); h.snare(at,.5+.1*k); h.lead(at,3*S16,(69,69,71,74,76,78)[k],echo=False)
        for q in range(8): h.snare(B(5,8+q),.3+.08*q)
    elif name=='title': play(h,0,HOOK,second=.16); play(h,8*BAR,LIFT,bass='drive',second=.18)
    elif name=='mine': play(h,0,MINE[:bars],'train','two','pluck',arp=.15); [h.clink(B(b,q),84,.25) for b in range(bars) for q in (6,14) if b%2]
    elif name=='mars': play(h,0,MARS[:bars],'half','half','glide',arp=.15)
    elif name=='bliz': play(h,0,BLIZ[:bars],'soft','soft','bell',arp=.14)
    elif name=='howto': play(h,0,HOOK[:3]+[HOOK[7]],'four','drive','pluck')
    elif name=='scores': play(h,0,LIFT[:4]+HOOK[4:]+LIFT[4:6]+[('G',HOOK[6][1]),HOOK[7]],second=.16)
    elif name=='name': play(h,0,NAME,'four','two',second=.15)
    elif name=='out':                                       # for choosing the output: a low, a middle and a high tone, and the tune
        for k,m in enumerate((45,62,79)): h.note(9,B(0,4*k),3.4*S16,m,.5,2)
        play(h,BAR,HOOK[:2]+[HOOK[7]],second=.16)
    elif name[:4]=='jack':                                  # a fanfare on the hook
        for k,(q,m,d) in enumerate(((0,69,2),(2,74,2),(4,78,4),(8,76,2),(10,78,2),(12,79,4),(16,78,3),(19,76,3),(22,74,2),(24,76,4),(28,73,4),(32,74,12))): h.lead(B(0,q),d*S16,m,echo=k>8); h.second(B(0,q),d*S16,m-(5 if m in (74,79) else 4 if m!=78 else 4),.22)
        for b,cs in enumerate((('D','G'),('G','A'),('D','D'))):
            for j,c in enumerate(cs):
                r,ch=chord(c); [h.bass(B(b,8*j+q),2*S16,r+(12 if q==6 else 0)) for q in (range(0,8,2) if b<2 else (0,))]; [h.pick(B(b,8*j+q),ch[q%3],.18) for q in range(8 if b<2 else 4)]
        [h.kick(B(b,q)) for b in range(2) for q in (0,4,8,12)]; [h.snare(B(b,q)) for b in range(2) for q in (4,12,14)]; h.crash(0); h.crash(B(2))
        {'jackmine':lambda:h.rumble(B(1,8),2.6,.4),'jackmars':lambda:(h.whoosh(B(1),2.4,.8),h.rise(B(1),2.4,45,79,.5)),'jackbliz':lambda:[h.bell(B(1,q),(76,79,74,78,71,76)[q%6],.25,.06) for q in range(0,20,3)]}[name]()
    for t,f,*a in fx: getattr(h,f)(t*P,*a)
    return h.ev
