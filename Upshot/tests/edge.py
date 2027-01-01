"""py tests/edge.py : the emulator's own recordings (build/w, unfiltered; made by tests/sound.sh): A-weighted power from 4 to 16 kHz against the rest, for every 2 s, in dB.
The films have to be 10 under (median); what a game sounds like is listed beside them."""
import sys,glob,wave,numpy as np
sys.path.insert(0,'tools'); from sound import edge
bad=0
for f in sorted(glob.glob('build/w/*.wav')):
    w=wave.open(f); fs=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())[:,0].astype(float); e=edge(x,fs)
    n=int(.02*fs); r=np.sqrt(np.maximum(0,np.array([x[i:i+n].var() for i in range(0,len(x)-n,n)]))); ok=np.median(e)<=-10; film='game' not in f; bad+=film and not ok
    print('%-22s %3.0f s  median %6.1f  worst %6.1f  quiet %3.0f%%  rms %5.0f %s'%(f[8:].replace('\\','/'),len(x)/fs,np.median(e),e.max(),100*(r<.1*r.max()).mean(),x.std(),'' if ok else '<- over -10'))
sys.exit(bad>0)
