"""py tools/test/bot.py [track 1-15 ...] [champ]   Plays a race with a simulated driver: sees the state as it was LAG checks ago, 12 looks a second."""
import subprocess,sys,random
from boot import BOOT
V='../../VZonPC/vzemu.exe'
AHEAD=110; GAIN=.45; WIDE=22
sys.path.insert(0,'tools'); import tracks as T_
CUPS=[[t+1 for t in c] for _,c in T_.CUPS]
def pads(track,k=23):
    f=open('build/film%d.bin'%(track-1),'rb').read()
    return [f[p*2048+k//2*128+126+k%2] for p in range(len(f)//2048)]
def play(skill,seed,shots=False,extra='',track=1,rounds=1,mute=False,trial=0,boost=False,setup=(),level=0,rec=None,charge=.75,post=(),early=(),log=None,cup=0,pilot=0,turbo=0,remark=False):
    rnd=random.Random(seed)
    sym={l.split()[1]:int(l.split()[0],16) for l in open('build/glide.sym') if len(l.split())==2}
    p=subprocess.Popen([V,'-i'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    def do(*c):
        out=[]
        for x in c:
            p.stdin.write(x+'\n'); p.stdin.flush()
            b=''
            while True:
                l=p.stdout.readline()
                if not l: raise SystemExit('emulator stopped: '+b)
                if l.strip()=='.': break
                b+=l
            out.append(b)
        return out
    do(*early,'sdsave off','sd release','sym build/crew.sym','sym build/extra.sym','sym build/glide.sym','sdlat 6000 500',*([extra] if extra else []),'crash','vz release/VMAX.VZ',*BOOT,'frames %d'%(60+seed*7),*(['tap , 6','frames 20']*(2 if trial else rounds>1)),*(['poke level %d'%level]),*(['video %s.vid'%rec[0],'wav %s.wav'%rec[0],'frames %d'%rec[1]] if rec else []),'tap RETURN 6','frames 40','poke pilot %d'%pilot,'tap RETURN 6','frames 30',*(['tap , 6','frames 30']*(cup if rounds>1 else track-1)),*(['frames %d'%rec[2]] if rec else []),'tap RETURN 6','frames 20',*(['poke sound 0'] if mute else []),*setup,'snowreset','tmark nfields')
    lo=sym['racevars']; 
    def pk(n,c): return [int(x,16) for x in do('peek %s %d'%(n,c))[0].split(':')[1].split()]
    s8=lambda v:v-256 if v>127 else v
    slip=0; slipk=set(); keys=set(); hist=[]; walls=0; n=0; ranks=[]
    def setk(want):
        for k in list(keys-want): do('up '+k)
        for k in want-keys: do('down '+k)
        keys.clear(); keys.update(want)
    track=CUPS[cup][0] if rounds>1 else track; pad=pads(track); lane=pads(track,25); low=[]; wasout=0; champ=''; lastlap=lastck=0; oldgt=65535; best={}; trace={}; errs=[]; laps=[]
    while n<4600*rounds:
        n+=1
        R=pk('racevars',29); g=lambda nm,o=0:R[sym[nm]-lo+o]
        st=g('state'); plat=s8(g('plat')); spd=g('pspd')|g('pspd',1)<<8; steer=s8(g('steer'))
        if st==2:
            if rounds==1:
                if rec: setk(set()); do('frames %d'%rec[3],'wavend','videoend')
                break
            setk(set()); do('frames 20'); rk=pk('racevars',28)[sym['rank']-lo]
            if remark: champ+=' {'+' '.join(do('tstats')[0].split())+'}'
            champ+=' %s: place %d, %.1f s |'%('NCSPHOTIrdsnwgk'[pk('track',1)[0]],rk,(g('clock')|g('clock',1)<<8)/50)
            do('poke newrec 0','frames 330','tap RETURN 6','frames 70')
            if shots: do('screen build/c%d.png 2'%pk('round',1)[0])
            if pk('round',1)[0]==5:
                do('tap RETURN 6','frames 140','screen build/pod%d_%d.png 2'%(level,seed)); champ+=' cups won %s'%pk('wins',3); break
            do('tap RETURN 6','frames 60',*(['screen build/card%d_%d.png 2'%(seed,pk('round',1)[0])] if shots else []),*(['tap RETURN 6','frames 40'] if pk('grudge',1)[0] else []),'tap RETURN 6','frames 30',*(['frames 20','tmark nfields'] if remark else [])); pad=pads(pk('track',1)[0]+1); lane=pads(pk('track',1)[0]+1,25); hist.clear(); slip=0; continue
        if trial:
            lp=g('lap'); ck=g('clock')|g('clock',1)<<8; at=(g('pfrac')|g('pdist')<<8|g('pdist',1)<<16)/256
            if lp!=lastlap:
                gt=pk('ghtime',2); gt=gt[0]|gt[1]<<8
                if lastlap: laps.append('%.2f'%(lastck/50)); 
                if lastlap and gt!=oldgt: best=trace; 
                oldgt=gt; trace={}; lastlap=lp
                if lp>trial: break
            if lp: trace[ck]=(at,plat); lastck=ck
            if lp and ck in best and ck>4:
                q=pk('rivals',6); ga=(q[0]|q[1]<<8|q[2]<<16)/256; errs.append((abs(ga-best[ck][0]),abs(s8(q[5])-best[ck][1])))
        b=s8(pk('bend',1)[0]); m=pk('meta',24); riv=pk('rivals',80)
        tgt=0
        for i in range(5):
            q=riv[i*16:i*16+16]; gp=q[10]|q[11]<<8; gp-=65536*(gp>32767)
            if 0<gp<110 and abs(s8(q[5])-(plat))<WIDE and skill>.4: tgt=s8(q[5])+(26 if s8(q[5])<0 else -26)
        if boost and pad and tgt==0:            # somebody who knows where the boost pads are
            at=g('pdist')|g('pdist',1)<<8
            for k in range(0,AHEAD,2):
                v=pad[(at+k)%len(pad)]
                if v: tgt=(v-2)*23; break
        pw=pk('power',2)[1]; low.append(pw); (log is not None and log.append((g('pdist')|g('pdist',1)<<8,pw,spd,plat))); wasout+=pw==0 and spd<=600
        at=(g('pdist')|g('pdist',1)<<8)%len(pad)
        if pw<charge*255 and not trial:                 # wants power, and the lane is near
            for k in range(0,60,2):
                v=lane[(at+k)%len(lane)]
                if v: tgt=(v-2)*31; break
        tgt+=rnd.gauss(0,(1-skill)*14)
        hist.append((plat,b,steer,spd,tgt)); pl,bb,_,sp,tg=hist[max(0,len(hist)-1-(1 if skill>.6 else 2))]
        want=set()
        err=tg-pl-steer*1.2; need=bb*(sp/16)/72            # steering that holds the line
        u=need+err*GAIN-steer
        if u>2: want.add(',')
        elif u<-2: want.add('M')
        if not(abs(bb)>12 and sp>700 and abs(pl)>30 and skill>.3): want.add('Q')
        # human error: now and then the wrong thing, or nothing, for a moment; the timid lift in bends
        if slip>0: slip-=1; want=slipk
        elif rnd.random()<(1-skill)*.10: slip=rnd.randint(2,6); slipk=set(rnd.choice((['M','Q'],[',','Q'],['Q'],['M'],[',']))) 
        if turbo and 'Q' in want and abs(bb)<9 and pw>255*turbo: want=want|{'W'}
        if abs(bb)>7 and rnd.random()<(1-skill)*.5: want=want-{'Q','W'}
        setk(want)
        if abs(plat)>=44: walls+=1
        if n%25==0: ranks.append(g('rank'))
        if shots and n in (150,400,700,1000): do('screen build/t%d_%d.png 2'%(track,(150,400,700,1000).index(n)))
        do('frames 4')
    if rounds>1:
        t=do('tstats','peek errors','crash')
        print('championship, skill %.1f seed %d:%s points VEGA ROOK KITE JUNO MOSS YOU %s\n   %s | %s'%(skill,seed,champ,pk('points',6),t[0].strip().split('\n')[0],t[1].strip()),flush=True)
        p.stdin.close(); p.wait(); return
    if trial:
        if rec: do('wavend','videoend')
        setk(set()); t=do('tstats','tap R 6','frames 60','peek saveok','peek ghdirty','peek newrec','sdwrites','peek errors','crash')
        print('trial, track %d skill %.1f seed %d: laps %s; ghost against the lap it replays, %d looks: along %.2f mean %.2f worst (pictures), across %.1f mean %d worst (of 90)\n   %s'%(track,skill,seed,' '.join(laps),len(errs),sum(e[0] for e in errs)/max(1,len(errs)),max([e[0] for e in errs]+[0]),sum(e[1] for e in errs)/max(1,len(errs)),max([e[1] for e in errs]+[0]),' | '.join(' '.join(x.split('\n')).strip() for x in [t[0].split('\n')[0]]+t[3:])),flush=True)
        p.stdin.close(); p.wait(); return
    rv=pk('rivals',80); gaps=sorted((((rv[i*16+1]|rv[i*16+2]<<8)+rv[i*16]/256)-((g('pdist')|g('pdist',1)<<8)+g('pfrac')/256))/74 for i in range(5)); gaps=[round(-x,1) for x in gaps[::-1]]
    setk(set()); clk=g('clock')|g('clock',1)<<8; be=g('best')|g('best',1)<<8
    rep=('%s'%(rec[0]+' ' if rec else '')+'track %d '%track+'skill %.1f seed %d: state %d place %d time %.1f best lap %.1f, at the wall %d%% of looks, places %s'%(skill,seed,st,g('rank'),clk/50,be/50,100*walls//n,''.join(map(str,ranks)))+' power lowest %d%%, out for %.1f s'%(100*min(low)//255,wasout*.08))
    if shots: do('frames 30','frames 200','screen build/t%d_4.png 2'%track)
    t=do('tstats','snow','peek errors',*post,'crash')
    print(rep+'\n   rivals finish (s after the player): %s | '%gaps+' | '.join(x.strip().split('\n')[0] for x in t[:3]))
    p.stdin.close(); p.wait()
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    if 'champ' in sys.argv:
        with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a: play(*a), [(k,s,s==5,'',1,4) for k,s in ((1,1),(.8,3),(.8,4),(.6,5),(.6,6),(.4,7),(.4,8),(.2,9),(.2,10))]))
        sys.exit()
    if 'trial' in sys.argv:
        with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a: play(*a[:5],trial=5), [(k,s,s==3 and t==2,'',t) for t in range(1,16) for k,s in ((1,1),(.8,3),(.5,6))]))
        sys.exit()
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a: play(*a), [(k,s,s==3,'',t) for t in ([int(a) for a in sys.argv[1:]] or list(range(1,16))) for k,s in ((1,1),(.8,3),(.6,5),(.6,6),(.4,7),(.2,9))]))
