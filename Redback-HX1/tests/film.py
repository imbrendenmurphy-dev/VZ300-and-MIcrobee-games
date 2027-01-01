# py tests/film.py   build/t/film.vid + film.wav (from tests/film.txt) -> concept/REDBACK.mp4.  The encoder wants 48 kHz stereo and one more second of sound than picture
import os,wave,subprocess,numpy as np
from PIL import Image
Image.new('RGB',(1280,960)).save('build/t/plate.png')
w=wave.open('build/t/film.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float); n=int(len(a)*48000/r); fields=int(len(a)/r*49.86)
b=np.interp(np.arange(n)*r/48000,np.arange(len(a)),a); b=np.concatenate([b,np.full(48000,b[-1])]).astype('<i2')
o=wave.open('build/t/film48.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(b,2).tobytes()); o.close(); print(fields,'fields')
open('build/t/plan.txt','w').write('build/t/film.vid|0|%d|build/t/plate.png|10|25\n'%(fields-5))
print(subprocess.run([os.path.abspath('build/video.exe'),'build/t/plan.txt','build/t/film48.wav','concept/REDBACK.mp4'],capture_output=True,text=True,timeout=900))
