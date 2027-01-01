"""Is the tune to be heard?  For every note of the lead: does its pitch stand out, in what the speaker really plays, against what is a semitone and a tone away?  And how much of the notes was left out for want of voices."""
import sys; sys.path.insert(0,'tools')
import numpy as np, music as M, sound as S, wave
from six import *
bad=tot=0
for nm,t0,bars in (('ATTR',6*M.BAR,M.HOOK),('ATTR',14*M.BAR,M.LIFT),('ATTR',22*M.BAR,M.MINE),('ATTR',30*M.BAR,M.MARS),('ATTR',38*M.BAR,M.BLIZ),('NAME',0,M.NAME)):
    y=S.played(np.load('build/snd_%s.npz'%nm)['y']); fs=S.FS*9; n=b=0
    for k,(c,mel) in enumerate(bars):
        q=0
        for w in mel.split():
            a,d=w.split(':'); d=int(d); at=t0+(16*k+q)*S16; q+=d
            if a=='r': continue
            i=int((at+.01)*fs); x=y[i:i+int(min(.9*d*S16,.35)*fs)]; x=(x-x.mean())*np.hanning(len(x)); t=np.arange(len(x))/fs; e=lambda m:abs((x*np.exp(-2j*np.pi*hz(m)*t)).sum())
            m=M.midi(a); off=max(e(m+z) for z in (-2.5,2.5)) if d<3 else max(e(m-1.5),e(m+1.5)); n+=1; b+=e(m)<1.5*off
    print(nm,'%2d notes, %d do not stand out'%(n,b))
