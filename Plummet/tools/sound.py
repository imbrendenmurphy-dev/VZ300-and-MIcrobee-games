"""How loud and how high the recording is, five times a second.   py tools/sound.py FILE.wav"""
import sys,wave,numpy as np
w=wave.open(sys.argv[1]); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())[:,0].astype(float); n=r//5
for k in range(len(a)//n):
    s=a[k*n:(k+1)*n]; s=s-s.mean(); f=np.abs(np.fft.rfft(s*np.hanning(n)))[4:]; print(f'{k/5:.1f}:{s.std():.0f}'+(f'/{(f.argmax()+4)*5}Hz' if s.std()>100 else ''),end='  ' if k%10<9 else '\n')
