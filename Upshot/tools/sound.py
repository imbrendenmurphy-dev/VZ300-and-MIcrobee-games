"""The sound of the films, streamed off the card with the pictures (six.py, music.py); HADAL's player (../../VZshmup_VZ300/SOUND-PLAYER.md, "Six voices with a film that fills the screen").
1,024 looks a picture of three fields, 17,129 a second, each look two pulses of a third and two thirds of it: four steps, evenly spaced, as many as voices are high.  Nothing is
rounded, so there is no hiss.  `edge` stops the build if it is shrill.    py tools/sound.py [strip ...] -> build/snd_*.wav"""
import numpy as np,sys,wave,os,zlib
import six as X, music as M
FS,P,WPER=X.FS,X.P,X.WPER; LEAD=3
def aw(f): f2=np.maximum(f,1)**2; return 12194**2*f2**2/((f2+20.6**2)*np.sqrt((f2+107.7**2)*(f2+737.9**2))*(f2+12194**2))*1.259*(f<16000)
def edge(y,fs,sec=2.,at=4000):
    """for every 2 s: what is above 4 kHz (to 16 kHz) against what is below, A-weighted, dB"""
    n=int(sec*fs); n-=n%4096; f=np.fft.rfftfreq(n,1/fs); w=aw(f)**2; r=[]
    for i in range(0,len(y)-n+1,n):
        x=y[i:i+n]; e=abs(np.fft.rfft((x-x.mean())*np.hanning(n)))**2*w
        if x.std()>.1*np.std(y): r.append(10*np.log10(e[f>=at].sum()/e[f<at].sum()))
    return np.array(r)
SPEAKER=np.array([(-1,-1),(0,0),(0,1),(1,1)]); SOCKET=np.array([(0,0),(1,0),(0,1),(1,1)])      # the two pulses for no voice, one, two, three
played=lambda y,book=SPEAKER:np.repeat(book[np.asarray(y)].reshape(-1),np.tile([3,6],len(y))).astype(float)
def taped(x,fs): n=1<<int(np.ceil(np.log2(len(x)))); F=np.fft.rfft(x,n); return np.fft.irfft(F/(1+1j*np.fft.rfftfreq(n,1/fs)/2950),n)[:len(x)]      # behind the VZ300's socket: 10K, 470 ohms, 0.12 uF
def mix(nm,films,turn):
    """films: (sound, bars, effects) -> how many voices are high, 1,024 looks a picture"""
    key='%08x'%zlib.crc32(repr((films,turn)).encode()+b''.join(open('tools/'+f,'rb').read() for f in ('six.py','music.py','sound.py'))); f='build/snd_%s.npz'%nm
    if os.path.exists(f) and str(np.load(f)['key'])==key: return np.load(f)['y']
    ev=[]; p=0
    for s,b,fx in films: ev+=[(w,at+p*P,*r) for w,at,*r in M.piece(s,b,fx)]; p+=32*b
    y=X.render(ev,p*WPER,turn)
    if not turn: y[-LEAD*WPER:]=0
    fs=FS*9; e=[]; et=[]; w=wave.open('build/snd_%s.wav'%nm,'w'); w.setparams((1,2,51387,0,'NONE',''))
    for i in range(0,len(y),40*17129): z=y[i:i+40*17129]; x=played(z); e=np.append(e,edge(x,fs)); et=np.append(et,edge(taped(played(z,SOCKET),fs),fs)); w.writeframes((x.reshape(-1,3).mean(1)*20000).astype(np.int16).tobytes())
    w.close(); print('sound %-6s %4.0f s; sharp against the rest: speaker %.1f dB, worst 2 s %.1f; cassette %.1f, worst %.1f; three or more voices high %.0f%% of the time'%(nm,len(y)/FS,np.median(e),e.max(),np.median(et),et.max(),100*(y==3).mean()),flush=True)
    assert np.median(e)<-10 and np.median(et)<-10 and e.max()<-7,'the films would sound shrill: see the top of tools/sound.py'
    np.savez_compressed(f,y=y,key=key); return y
def tables(out):
    """a unit with the tables for an output (0 the speaker, 1 the cassette socket, 2 both): byte -> latch, for each of its four looks the two pulses"""
    b=np.arange(256); sp=np.array([0x28,8,9])[SPEAKER+1] if out!=1 else np.full((4,2),8); lv=sp|(SOCKET*6 if out else 0); return b''.join(lv[b>>2*k&3,j].astype(np.uint8).tobytes() for k in range(4) for j in range(2))
def units(nm,films,turn,img,marks):
    """img: pictures x 1792; marks: pictures x 4 bits.  256 bytes of sound after each: that of the picture LEAD further on.  A page is gone through four times; byte 0's lowest bits are the marks"""
    n=len(img); c=mix(nm,films,turn).reshape(n,4,256); c=np.concatenate([c[LEAD:],c[:LEAD] if turn else np.zeros((LEAD,4,256),np.uint8)]); c[:,:,0]=c[:,:,0]&2|marks; b=c[:,0]|c[:,1]<<2|c[:,2]<<4|c[:,3]<<6; return np.concatenate([img.reshape(n,1792),b],1).astype(np.uint8)
def strips(names=()):
    import show; from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: [q.result() for q in [ex.submit(mix,nm,[(q[1],q[2],tuple(q[3])) for q in films],turn) for nm,films,turn in show.STRIPS if not names or nm in names]]
if __name__=='__main__': strips(sys.argv[1:])
