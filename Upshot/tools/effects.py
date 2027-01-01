"""What is heard in a game: no tune, but layers of sounds (src/sound.asm): great events; what the ball hits; the machine (flippers, nudges); and the place itself, now and then.
Only one is heard at a time: a hit holds up what was going on, which then goes on.  Everything heard is also seen (src/fx.asm).  Each table has all of its own.  Steps of 20 ms.
A sound: 'q 24' square, t1 to t4 softer and softer, n noise, '- 3' rest.  TONES ARE GIVEN AS LENGTHS, in ticks of 1/4618 s, 4 at least: a wave that is a whole number of ticks long
sounds clean, any other like a scratch.  Lengths 30 24 20 15 12 10 are a major chord and its octave (then 6 5 4), 24 20 16 12 10 8 6 5 4 a minor one.  Noise only where something
breaks.  Several of a kind: one is picked at random.   py tools/effects.py -> build/fx_KEY.wav, every sound of a table, then ten seconds of the place"""
import numpy as np
RATE=3546900/768; WV=dict(q=0,n=1,h=2,t1=3,t2=4,t3=5,t4=6,w=7); WIDTH={3:1/3,4:1/6,5:1/11,6:1/22}
ID='launch flip wall sling target bump lost saved nudge rail opens big bonus spare lock blow down ready over tally last hum shove warn tilt ride pull pull2 pull3 full'.split()
VOICE=dict(launch=(0,3),lost=(0,6),saved=(0,5),opens=(0,8),big=(0,9),bonus=(0,7),spare=(0,0),pull=(0,2),pull2=(0,2),pull3=(0,2),full=(0,2),lock=(0,7),blow=(0,8),ready=(0,1),over=(0,9),last=(0,7), wall=(1,1),sling=(1,3),target=(1,5),bump=(1,4), flip=(2,2),down=(2,1),nudge=(2,3), rail=(3,3),tally=(3,2),hum=(3,1),shove=(2,5),warn=(0,4),tilt=(0,6),ride=(0,5))
W_=('q','t1','t2','t3','t4'); LEAST=dict(q=4,t1=4,t2=6,t3=10,t4=20)                       # softer than that and as high is not to be had
def t(w,n):
    while n<LEAST[w]: w=W_[W_.index(w)-1]
    return '%s %d'%(w,n)
def notes(ns,w='t1',k=3,tail=True):
    """a run of notes, k steps each, dying away"""
    i=W_.index(w); return ' '.join(t(W_[min(4,i+q)] if tail else w,n) for n in ns for q in range(k))
def slide(a,b,n,w='t2'):
    """from length a to length b"""
    return ' '.join(t(w,round(a*(b/a)**(q/(n-1)))) for q in range(n))
def bell(n,k=6,m=None,w=1):
    """two notes in quick turn, dying away"""
    m=m or max(4,round(n/2)); return ' '.join(t(W_[min(4,w+q//2)],m if q%2 else n) for q in range(k))
MINE=dict(
 launch=[slide(44,10,10,'t1')],flip=['q 47 t2 62','q 42 t2 58'],down=['t3 40'],wall=['t1 12 t3 16','t1 14 t3 20'],
 sling=['q 8 q 12 t1 18 t2 26','q 9 q 14 t1 20 t2 28'],target=['q 6 q 5 t1 6 t1 5 t2 6','q 8 q 6 t1 8 t1 6 t2 8'],
 bump=['q 10 q 5 q 10 t1 5 t2 10 t3 10','q 12 q 6 q 12 t1 6 t2 12 t3 12','q 8 q 4 q 8 t1 4 t2 8 t3 16'],
 lost=[slide(12,80,16,'q')+' t1 88 t2 92'],saved=[notes((15,12,10,6,5),'q',2)+' '+bell(6,8,5)],nudge=['q 74 t1 86'],shove=['q 60 q 96 q 72 q 108 t1 84 t2 112'],warn=['q 15 q 15 - 2 q 15 q 15'],tilt=[slide(24,110,22,'q')+' - 3 q 112 q 112 t1 112'],ride=[slide(10,64,58,'t1')],rail=['t3 24','t3 28','t3 22'],
 opens=[' '.join('q %d'%(66+4*(k%2)) for k in range(12))+' - 2 '+notes((30,24,20,15,12,10),'q',3)+' '+bell(6,12,5)],big=[notes((15,12,10,6,5),'q',2)+' '+notes((6,5,4),'q',2)+' '+bell(5,14,4,0)],
 bonus=[notes((15,12,10,6),'t1',2)+' '+bell(6,6,5)],spare=['- 1'],pull=['t1 52 t2 48'],pull2=['t1 40 t2 36'],pull3=['t1 30 t2 27'],full=['q 24 q 12 t1 24 t1 12 t2 24 t2 12'],lock=['q 26 q 36 - 4 t1 15 - 2 t1 15 - 2 q 12'],
 blow=['n 3600 q 60 n 2600 q 72 n 1900 q 80 n 1300 q 88 n 900 t1 92 q 96 t1 100 t2 104 t2 108 t3 112 - 4 '+notes((20,15,12,10),'t1',2)],
 ready=['t2 16 t2 10 t3 10'],over=[notes((12,15,20,24),'q',5)+' '+notes((30,40),'t1',6)],tally=['t2 6','t2 5'],last=[bell(24,8,12)+' - 4 '+bell(24,10,12)],hum=['t3 48'],
 place=['- 7 t2 8 t2 6 - 3 t3 12','- 7 t2 10 t2 8 - 3 t3 16','- 7 t2 6 t2 6 - 3 t3 10'],rush=['t1 88 t2 96','t1 78 t2 90'])
MARS=dict(
 launch=[slide(52,6,14,'t1')],flip=['q 24 t2 36','q 21 t2 34'],down=['t3 30'],wall=['t1 8 t3 12','t1 7 t3 10'],sling=['q 5 q 8 t1 6 t2 9'],target=[slide(4,14,7,'q')],
 bump=['q 5 q 8 q 12 t1 5 t1 8 t2 12','q 4 q 6 q 10 t1 4 t1 6 t2 10','q 6 q 10 q 15 t1 6 t1 10 t2 15'],
 lost=[slide(6,60,18,'q')+' t2 66 t3 72'],saved=[slide(20,5,8,'t1')+' '+bell(5,8,4)],nudge=['q 66 t1 78'],shove=['q 48 q 84 q 60 q 96 t1 72 t2 104'],warn=['q 12 q 12 - 2 q 12 q 12'],tilt=[slide(16,100,22,'q')+' - 3 q 100 q 100 t1 100'],ride=[' '.join(slide(30-4*k,12-k,8,'t1') for k in range(5))],rail=['t3 12'],
 opens=[slide(48,16,14,'q')+' '+notes((24,20,16,12,10,8),'q',3)+' '+bell(6,12,4)],big=[slide(40,4,12,'q')+' '+notes((12,8,6,4),'q',2)+' '+bell(5,12,4,0)],bonus=[notes((16,12,8,6),'t1',2)+' '+bell(6,8,4)],
 spare=['- 1'],pull=[slide(36,28,4)],pull2=[slide(28,20,4)],pull3=[slide(20,14,4)],full=['q 10 q 16 t1 10 t1 16 t2 10 t2 16'],lock=[slide(5,40,10,'t1')+' - 2 '+slide(40,5,10,'t1')],blow=[slide(24,8,10,'t1')],ready=['t2 12 t2 8 - 2 t2 8'],
 over=[slide(8,48,26,'q')+' t2 52 t3 56'],tally=['t2 6','t2 7'],last=[' - 3 '.join(['q 8 q 8 q 12 q 12']*3)],hum=[slide(44,36,5,'t2')+' '+slide(36,44,5,'t2')],
 place=['t2 8 t2 8 - 4 t3 10 - 5 t4 20','t2 12 t2 12 - 4 t3 12 - 5 t4 24'],rush=[slide(20,10,8,'t2'),slide(24,12,8,'t2')])
BLIZ=dict(
 launch=[slide(36,6,13,'t1')],flip=['q 32 t2 44','q 29 t2 40'],down=['t3 36'],wall=['t2 6 t3 10','t2 7 t3 12'],sling=['q 4 q 6 t1 4 t1 6 t2 8'],
 target=['n 3800 q 4 n 2900 t1 5 t1 4 t1 6 t2 7 t2 9','n 3800 q 5 n 2900 t1 4 t1 6 t1 5 t2 8 t2 10'],bump=[bell(8,9,5,0),bell(10,9,6,0),bell(12,9,8,0),bell(6,9,4,0)],
 lost=[slide(5,40,18,'t1')+' t2 48 t3 56 t4 64'],saved=[notes((12,8,6,5),'t1',2)+' '+bell(5,8,4)],nudge=['q 60 t1 72'],shove=['q 52 q 90 q 64 q 100 t1 76 t2 108'],warn=['q 10 q 10 - 2 q 10 q 10'],tilt=[slide(20,104,22,'q')+' - 3 q 104 q 104 t1 104'],ride=[' '.join(slide(40-6*k,28-5*k,6,'t2')+' '+slide(28-5*k,36-6*k,5,'t2') for k in range(5))],rail=['t3 14','t3 12','t3 10'],
 opens=['n 3800 t1 5 n 3000 t1 6 n 2300 t1 8 t2 10 - 3 '+notes((20,16,12,10),'t1',3)+' '+bell(6,14,4)],big=['n 3800 q 30 '+bell(6,10,4,0)+' '+bell(8,10,5,0)+' '+bell(5,14,4,0)],bonus=[notes((10,8,6,5),'t1',2)+' '+bell(5,8,4)],
 spare=['- 1'],pull=['t2 26 t2 24'],pull2=['t2 20 t2 18'],pull3=['t2 15 t2 14'],full=['q 8 q 12 t1 8 t1 12 t2 8 t2 12'],lock=[slide(24,6,10,'t2')],blow=[slide(20,11,12,'t2')+' '+slide(11,14,8,'t2')+' '+slide(14,10,8,'t2')+' '+slide(10,24,18,'t2')],ready=['t2 8 t2 6'],
 over=[notes((8,10,12,16),'t1',5)+' '+bell(24,10,12)],tally=['t2 6'],last=[bell(8,8,6)+' - 4 '+bell(8,10,6)],hum=['t3 20'],
 place=['t2 6 - 1 t3 10 - 1 t2 6','t2 7 - 1 t2 6 - 1 t3 10'],rush=['t2 6 - 1 t2 8 - 1 t2 6','t2 8 - 1 t2 6 - 1 t2 10'])
SETS=dict(mine=MINE,mars=MARS,bliz=BLIZ)
def words(s):
    """-> 16 bits a step: how far round the wave each 768 T (noise: 32 times that), the wave in the lowest three; n: rest n steps; 0: the end"""
    v=s.split(); o=[]
    for k,x in zip(v[::2],v[1::2]):
        if k=='-': o.append(int(x)); continue
        w=WV[k]; f=float(x)
        if k!='n':
            assert f==int(f) and f>=4,(k,x,s)
            while f<LEAST[W_[w-2 if w else 0]]: w=w-1 if w>3 else 0                  # too narrow to be had that high: the next louder
        st=f/256/RATE*65536*32 if k=='n' else 65536/f; o.append(min(65535,max(256,round(st)))&0xFFF8|w)
    return o+[0]
def waves():
    x=np.arange(256)/256; r=np.random.default_rng(5).random(256); W=[(x<.5,x<.5),(r<.5,r<.5),(r<.84,r<.16)]+[(abs(x-.75)>=WIDTH[k]/2,abs(x-.25)<WIDTH[k]/2) for k in (3,4,5,6)]+[(r<.93,r<.07)]; out=[]
    for a,b in W: a,b=a.copy(),b.copy(); a[0]=True; b[0]=False; out.append(a.astype(int)+b)      # 0 down, 1 at rest, 2 up; they begin at rest
    return out
def pages(out):
    """the eight waves as latch bytes, for either set of colours: 4K.  The VZ300's cassette socket is high or low only, so down is rest there and up is twice as far"""
    lv=np.array(((0x28,8,9),(8,8,14),(0x28,8,15))[out]); return b''.join((lv[w]^c).astype(np.uint8).tobytes() for c in (0,16) for w in waves())
def source(key):
    """a table's sounds, as source: for each of ID how many kinds and where; then the place's, in peace and in a rush"""
    S=SETS[key]; L=['sfxs: dw '+','.join('f_'+i for i in ID),'place: db %d'%len(S['place'])+'\n dw '+','.join('p_%d'%k for k in range(len(S['place']))),'rush: db %d'%len(S['rush'])+'\n dw '+','.join('r_%d'%k for k in range(len(S['rush'])))]; dw=lambda s:' dw '+','.join(map(str,words(s)))
    for i in ID: L+=['f_%s: db %d'%(i,len(S[i]))+'\n dw '+','.join('f_%s%d'%(i,k) for k in range(len(S[i])))]+['f_%s%d:%s'%(i,k,dw(s)) for k,s in enumerate(S[i])]
    return '\n'.join(L+['p_%d:%s'%(k,dw(s)) for k,s in enumerate(S['place'])]+['r_%d:%s'%(k,dw(s)) for k,s in enumerate(S['rush'])])+'\n'
fxv=lambda:'fxv: db '+','.join(str(VOICE[i][0]<<6|VOICE[i][1]) for i in ID)+'\n'+''.join('F_%s equ %d\n'%(i.upper(),k+1) for k,i in enumerate(ID))
def play(ws,n=92):
    W=waves(); y=[]; ph=0
    for w in ws:
        if w==0: break
        if w<256: y.append(np.zeros(n*w)); ph=0; continue
        k=w&7; st=(w&0xFFF8)>>(5 if k in (1,2,7) else 0); y.append(W[k][((ph+st*np.arange(1,n+1)).astype(int)&65535)>>8]-1.); ph=(ph+st*n)%65536
    return np.concatenate(y)
if __name__=='__main__':
    import wave
    for key,S in SETS.items():
        rng=np.random.default_rng(1); y=[q for i in ID for s in S[i] for q in (play(words(s)),np.zeros(2000))]
        for k in rng.integers(0,len(S['place']),14): y+=[play(words(S['place'][k])),np.zeros(int(rng.uniform(500,2200)))]
        y=np.concatenate(y); w=wave.open('build/fx_%s.wav'%key,'w'); w.setparams((1,2,4618,0,'NONE','')); w.writeframes((y*14000).astype(np.int16).tobytes()); w.close(); print(key,sum(2*len(words(s)) for v in S.values() for s in v),'bytes, %.0f s'%(len(y)/RATE))
