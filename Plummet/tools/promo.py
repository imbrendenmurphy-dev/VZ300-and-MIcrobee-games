"""The pictures and films for publishing: showcase/ and video/.  Needs the recordings in build/promo (py tools/promo.py record).
py tools/promo.py record | stills | gif | video        moments picked below are fields of those recordings: look again after changing the game"""
import sys, os, zlib, glob, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
P = 'build/promo/'; O = 'showcase/'
def fields(fn, want=None):                                  # -> (k, picture 256 x 192) for the fields wanted
    b = zlib.decompress(open(P+fn+'.vid','rb').read(),-15); w,h = int.from_bytes(b[6:8],'little'),int.from_bytes(b[8:10],'little'); p = 10; k = 0; pal = [0]*768; last = None; n = w*h; x,y = (w-256)//2,(h-192)//2
    while b[p] != 255:
        if b[p] == 2: pal[b[p+1]*3:b[p+1]*3+3] = b[p+2:p+5]; p += 5; continue
        if b[p] == 1: last = p+1; p += 1+n
        else: p += 1
        if want is None or k in want:
            i = Image.frombytes('P',(w,h),b[last:last+n]); i.putpalette(pal); yield k, i.convert('RGB').crop((x,y,x+256,y+192))
        k += 1
def index(fn, out, step=50, first=0, last=10**9, cols=12):
    fs = [(k,i) for k,i in fields(fn,range(first,min(last,20000),step))]; S = Image.new('RGB',(cols*164,-(-len(fs)//cols)*124)); d = ImageDraw.Draw(S)
    for n,(k,i) in enumerate(fs): S.paste(i.resize((160,120)),(n%cols*164,n//cols*124)); d.text((n%cols*164+3,n//cols*124+2),str(k),fill='white',stroke_width=1,stroke_fill='black')
    S.save(out)
# name: (recording, field)
STILLS = {'attract_01_title':('rec',1165),'attract_02_bubbles':('rec',1655),'attract_03_know_your_floors':('rec',1840),'attract_04_slopes':('rec',1970),'attract_05_belts':('rec',2180),'attract_06_goo':('rec',2425),'attract_07_water':('rec',2565),
 'attract_08_hollows':('rec',2740),'attract_09_ice':('rec',2945),'attract_10_glass':('rec',3100),'attract_11_bouncers':('rec',3335),'attract_12_red_floors':('rec',3475),'attract_13_flails':('rec',3720),'attract_14_lifts':('rec',3930),
 'attract_15_pipes':('rec',4175),'attract_16_now_you_try':('rec',4245),'attract_17_demonstration':('rec',4500),
 'game_01_choose_a_course':('x0',100),'game_02_the_steps':('c0',126),'game_03_beetle':('c0',2100),'game_04_red_floors':('c0',2226),'game_05_into_the_pipe':('c0',714),'game_06_the_ride':('c0',756),'game_07_the_mill_goo':('c1',336),'game_08_flails':('c1',1176),
 'game_09_the_swell':('c2',126),'game_10_ponds':('c2',378),'game_11_the_bowl':('c2',462),'game_12_rolling_downhill':('c2',1260),'game_13_glasshouse':('c3',168),'game_14_glass':('c3',546),'game_15_glasshouse_beetle':('c3',1638),
 'game_16_upside_down':('c4',336),'game_17_bouncers':('c4',2646),'game_18_domes':('c4',1008),'game_19_the_long_drop':('c5',504),'game_20_a_soft_landing':('c5',1302),'game_21_night':('c5',2520),'game_22_the_last_bowl':('c5',3024),'game_23_top_five':('x0',825)}
# recording, from, to
CLIPS = [('rec',1150,1250),('c0',90,230),('c0',2060,2190),('c2',650,900),('c1',300,400),('c1',1110,1240),('c2',90,240),('c2',340,470),('c3',430,560),('c3',1600,1700),('c4',310,430),('c5',440,600),('c5',2480,2590),('c5',2960,3070),('rec',1580,1660)]
def grab(want):                                             # {(recording, field)} -> pictures
    out = {}
    for fn in sorted({f for f,_ in want}):
        for k,i in fields(fn,{k for f,k in want if f == fn}): out[fn,k] = i
    return out
def stills():
    os.makedirs(O,exist_ok=True); [os.remove(f) for f in glob.glob(O+'*.png')]; g = grab(set(STILLS.values()))
    for n,m in STILLS.items(): g[m].resize((768,576),0).quantize(16).save(O+n+'.png',optimize=True)
    for kind,cols in (('attract',4),('game',4)):
        ns = [n for n in STILLS if n.startswith(kind)]; S = Image.new('RGB',(cols*260-4,-(-len(ns)//cols)*196-4))
        for k,n in enumerate(ns): S.paste(g[STILLS[n]],(k%cols*260,k//cols*196))
        S.quantize(16).save(O+kind+'_sheet.png',optimize=True)
def gif(step=4, wide=512):
    want = [(f,k) for f,a,b in CLIPS for k in range(a,b,step)]; g = grab(set(want)); cols = []; out = []; t = []
    for m in want:
        im = g[m]
        for _,c in im.getcolors(256): cols += [c] if c not in cols else []
        if out and out[-1].tobytes() == im.tobytes(): t[-1] += step*20
        else: out.append(im); t.append(step*20)
    pal = Image.new('P',(1,1)); pal.putpalette((sum(map(list,cols),[])+[0]*768)[:768]); fr = [i.quantize(palette=pal,dither=0).resize((wide,wide*3//4),0) for i in out]
    fr[0].save(O+'showcase.gif',save_all=True,append_images=fr[1:],duration=t,loop=0,optimize=False,disposal=1); print('showcase.gif',len(fr),'pictures',sum(t)/1000,'s',len(cols),'colours',os.path.getsize(O+'showcase.gif')/1e6,'MB')
def video(out, scale, bits):                                # the attract sequence from switching on, with the VZ's own borders and sound
    b = zlib.decompress(open(P+'rec.vid','rb').read(),-15); p,n = 10,0; w,h = int.from_bytes(b[6:8],'little'),int.from_bytes(b[8:10],'little')
    while b[p] != 255: k = b[p]; p += {0:1,1:1+w*h,2:5}[k]; n += k != 2
    r = wave.open(P+'rec.wav'); x = np.frombuffer(r.readframes(r.getnframes()),np.int16).astype(float); m = n*960; y = np.interp(np.arange(m)*len(x)/m,np.arange(len(x)),x); y -= y[0]; k = np.exp(-2*np.pi*6/48000); z = np.empty(m); a = q = 0.
    for i,v in enumerate(y.tolist()): a = k*(a+v-q); q = v; z[i] = a
    z *= 26000/abs(z).max(); t = P+'%d' % scale; o = wave.open(t+'.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(np.repeat(z.astype(np.int16),2).tobytes()); o.close()
    Image.new('RGB',(w*scale,h*scale)).save(t+'.png'); open(t+'.plan','w').write('%srec.vid|0|%d|%s.png|0|0\n' % (P,n,t)); s = open('../FoxForce5_VZ300/tools/video.cs').read(); assert '2200000' in s; open(t+'.cs','w').write(s.replace('2200000',str(bits)))
    exe = os.path.abspath(t+'.exe'); subprocess.run([os.environ['WINDIR']+r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe','-nologo','-optimize+','-out:'+exe,'-r:System.Drawing.dll',t.replace('/','\\')+'.cs'],check=True)
    subprocess.run([exe,t+'.plan',t+'.wav',out],check=True,stdout=subprocess.DEVNULL); print(out,n,'fields',n/50,'s',w*scale,h*scale,os.path.getsize(out)/1e6,'MB')
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'index': index(sys.argv[2],sys.argv[3],*map(int,sys.argv[4:]))
    if w == 'record':
        for q in [subprocess.Popen(['../VZonPC/vzemu.exe',f]) for f in sorted(glob.glob('tests/promo/*.txt'))]: q.wait()
    if w == 'stills': stills()
    if w == 'gif': gif()
    if w == 'video': video('video/PLUMMET-attract.mp4',4,7000000)
    if w == 'small': video('video/PLUMMET-attract-small.mp4',2,1300000)
