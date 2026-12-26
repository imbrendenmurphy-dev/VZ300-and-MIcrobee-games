"""The title's music: a marble hops along the letters of PLUMMET, and every landing chinks.

Made for a speaker that plays only -1, 0 and +1, at about 31,000 steps a second (tools/kernel.py says when).  Nothing is rounded, so
nothing fizzes: a note is a narrow pulse up and, half a turn later, one down; its loudness is their width, so it can die away to
nothing, as glass does.   py tools/chimes.py OUT.wav   writes it as the speaker plays it."""
import sys
import numpy as np
PIC = 141360/3546894.; STEP = 3*PIC; FS = 3546894/114.                    # a step (a sixteenth) is three pictures: 125 beats a minute
NOTE = [1046.5,1174.7,1318.5,1568.,1760.,2093.,2349.3]                    # P L U M M E T
#         hopper            beat              bass              extras: d drip, b bubbles, t a small marble let fall and bouncing
BARS = [('0.......3.......','................','................','..d.....t.......'),
        ('4.......2.......','................','................','..d.....d..d....'),
        ('0..2..4...3.2...','K...K...K...K...','................','..............d.'),
        ('3..4..5...4.3...','K.H.K.H.K.H.K.HH','................','........t.......'),
        ('0..2..4...3.2...','K.HhS.H.K.HhS.H.','C.....C.G.....C.','.......d........'),
        ('3..4..5...6.5...','K.HhS.H.K.HhS.HH','A.....A.E.....A.','............b...'),
        ('5..4..3...4.3...','K.HhS.H.KKHhS.H.','F.....F.c.....F.','.......d......d.'),
        ('2..3..1...2.4...','K.HhS.H.K.HhS.SS','G.....G.d.....G.','........t.......'),
        ('0.4.2.4.3.5.4.5.','K.HhS.HhKKHhS.Hh','C.C.....G.G...C.','..............d.'),
        ('6..5..4...5.4.3.','K.HhS.HhK.HhS.HH','A.A.....E.E...A.','...........d....'),
        ('2.......1.......','................','................','..b..d..b..b.d..'),
        ('0.1.2.3.4.5.6...','K...K...K.K.KKKK','................','................')]
N = len(BARS)*48                                                          # pictures
FALL = N-30                                                               # it rolls off the T
MORE = None                                                               # tools/guide.py: more sounds
def hops(): return [(b*48+3*s, int(c)) for b,B in enumerate(BARS) for s,c in enumerate(B[0]) if c != '.']         # (picture, letter)
def extras(k): return [b*48+3*s for b,B in enumerate(BARS) for s,c in enumerate(B[3]) if c == k]
def bounces():                                                            # a marble let fall: the times between its bounces shrink
    o = []
    for p in extras('t'):
        t = 0.; d = 9.; L = []
        while d > 1.2: L.append(p+t); t += d; d *= .72
        o.append(L)
    return o
def snap(f): n = FS/f; return FS/(round(n*2)/2)
def rnd(k): k = (k.astype(np.int64)*2654435761+12345) & 0xFFFFFFFF; k ^= k>>15; k = k*2246822519 & 0xFFFFFFFF; return k>>13 & 1
BASS = dict(C=130.8,A=110.,F=87.3,G=98.,E=82.4,c=130.8,d=146.8)
def render(t):
    A = np.zeros(len(t),np.int8); B = A.copy()
    def cut(t0,d): i,j = np.searchsorted(t,(t0,t0+d)); return slice(i,j), t[i:j]-t0
    def tone(v,t0,d,f,w):                                                 # w = how wide the pulses are, 0 to 1
        c,q = cut(t0,d)
        if not len(q): return
        if callable(f): g = np.linspace(0,d,300); y = f(g); ph = np.interp(q,g,np.r_[0,np.cumsum((y[1:]+y[:-1])/2*np.diff(g))])
        else: ph = q*f
        ph = ph%1; w = w(q)/2; v[c] = np.where(ph<w,1,np.where((ph>=.5)&(ph<.5+w),-1,0))
    def noise(v,t0,d,rate,w0):                                            # grains: thinner and thinner
        c,q = cut(t0,d); k = np.floor(q*rate); on = q*rate-k < w0*(1-q/d); v[c] = np.where(on, rnd(k+int(t0*1000)*977)*2-1, 0)
    def chink(t0,f,s=1.):                                                 # glass on glass: the note, and for a moment two sharper ones over it
        tone(A,t0,.17*s+.03,snap(f),lambda q: .9*s*np.exp(-q/(.05*s+.01)))
        tone(B,t0,.022,snap(f*2.76),lambda q: .8*np.exp(-q/.010)); tone(B,t0+.022,.03,snap(f*2),lambda q: .3*np.exp(-q/.012))
    P = lambda p: p*PIC
    for b,(_,beat,bass,_) in enumerate(BARS):
        T0 = b*16*STEP
        for s in range(16):
            u = T0+s*STEP
            if bass[s] != '.': tone(B,u,.21,snap(BASS[bass[s]]),lambda q: .75*np.exp(-q/.09))
    for p in extras('b'):                                                 # bubbles: a handful, each a quick rise
        for k,(o,f) in enumerate(((0,300),(2,420),(3.5,350),(5.5,560),(7,480),(9,700))): tone(B,P(p+o),.055,lambda q,f=f: f*2.3**(q/.055),lambda q: .75*np.sin(np.pi*np.clip(q/.055,0,1))**.6)
    for p in extras('d'):                                                 # a drip: down a little, then up, and a smaller one after it
        for o,f,w in ((0,900,.8),(3,1250,.4)): tone(B,P(p+o),.06,lambda q,f=f: f*(1+1.5*np.clip(q/.05,0,1)**2),lambda q,w=w: w*np.exp(-q/.03))
    for b,(_,beat,_,_) in enumerate(BARS):
        for s,c in enumerate(beat):
            u = (b*16+s)*STEP
            if c == 'K': tone(B,u,.075,lambda q: 52+190*np.exp(-q/.014),lambda q: 1-.5*q/.075)
            if c == 'S': noise(B,u,.05,9000,.9); tone(A,u,.018,820,lambda q: .8-30*q)
            if c in 'Hh': noise(A,u,.022 if c == 'H' else .010,15500,.75 if c == 'H' else .5)
    for L in bounces():
        for k,p in enumerate(L): chink(P(p),2637*(1+.012*k),.55*.86**k+.08)
    for p,l in hops(): chink(P(p),NOTE[l])
    if MORE: MORE(tone,noise,chink,P,A,B)
    if FALL: tone(A,P(FALL),P(N-3-FALL),lambda q: 1900*np.exp(-q/.42),lambda q: .5*np.exp(-q/1.2))     # over the edge: down and down
    y = np.clip(A+B,-1,1); y[(t<.03)|(t>P(N-2))] = 0; return y.astype(np.int8)
if __name__ == '__main__':
    import wave; t = np.arange(int(N*PIC*FS))/FS; y = render(t); g = np.arange(int(N*PIC*44100))/44100; c = np.r_[0,np.cumsum(y)]/FS; e = np.r_[t,t[-1]+1/FS]; v = np.diff(np.interp(np.r_[g,g[-1]+1/44100],e,c))*44100
    w = wave.open(sys.argv[1],'wb'); w.setparams((1,2,44100,0,'NONE','')); w.writeframes((v*15000).astype('<i2').tobytes()); w.close(); print('%.1f s' % (N*PIC))
