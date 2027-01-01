"""Players of different skill at the real program (release/), with the same keys a person has.   py tests/bots.py learn | play SKILL TABLE GAMES SEED | report
A player sees the ball `see` s late, works out where it will be (straight on, with gravity, or rolling as it was), and presses when it thinks the ball will be where it wants it
on the flipper, `err` s off (normal).  aim: picks that place for the goal of the moment (learnt by trying: learn).  catch: how often it holds a slow ball first.  both: presses both
flippers.  miss: does not react at all.  nudge: how often it bumps the table when it sees the ball going
down the middle or an outer lane; shove: how often it holds on when a tap is not enough; feel: how far off it is about how much more the table puts up with (140 is a tilt); panic: bumps for no good reason.
BUMP=0 in the environment: nobody bumps (those games are kept apart).  lob: how steady its hand is on the plunger."""
import sys,os,re,math,json,subprocess,random,struct,collections
sys.path.insert(0,'tools')
SKILL=dict(beginner=dict(see=.32,err=.085,aim=0,catch=0,both=.5,miss=.2,nudge=.1,shove=.8,feel=50,panic=.03),
           casual  =dict(see=.27,err=.055,aim=0,catch=.05,both=.15,miss=.08,nudge=.3,shove=.5,feel=35,panic=.01),
           good    =dict(see=.22,err=.033,aim=.6,catch=.4,both=.03,miss=.03,nudge=.6,shove=.6,feel=22,panic=0),
           expert  =dict(see=.18,err=.018,aim=1,catch=.8,both=0,miss=.01,nudge=.85,shove=.8,feel=12,panic=0))
BUMP=os.environ.get('BUMP','1')!='0'
NM=('mine','mars','bliz'); CX=9.1; FX,FY,FLEN,REST,UP,YO=5.95,5.2,2.3,-.48,.5,2; DT=.04; G=(18,9,18)
UPPER=([],[(1.9,16.6,1)],[(16.3,16.4,-1)])
syms=lambda f:{l.split()[1]:int(l.split()[0],16) for l in open('build/%s.sym'%f) if len(l.split())==2}
S=syms('main'); RS=[syms('r_'+n) for n in NM]; BASE=S['state']; N=S['escapes']+1-BASE; DG=S['digits']-BASE
LEAD=float(os.environ.get('LEAD','.05'))
def ids(t):
    from table import TABLES
    return {k:i for i,k in enumerate(TABLES[t]().IDS)}
class Emu:
    def __init__(s):
        s.p=subprocess.Popen(['../../VZonPC/vzemu.exe','-i'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1<<16); s.down=set(); s.q=[]
        for l in open('tests/head.txt'): s.q.append(l.strip()) if l.strip() else None
        s.go()
    def go(s,*c):
        q=s.q+list(c); s.q=[]; s.p.stdin.write('\n'.join(q)+'\n'); s.p.stdin.flush(); out=[]; n=0
        while n<len(q):
            l=s.p.stdout.readline()
            if not l: raise SystemExit('emulator stopped, code %s: %s; was sent %s'%(s.p.wait(),'|'.join(out[-9:]),'; '.join(q[:9])))
            if l.strip()=='.': n+=1
            else: out.append(l.strip())
        return out
    def keys(s,want):
        for k in want-s.down: s.q.append('down '+k)
        for k in s.down-want: s.q.append('up '+k)
        s.down=set(want)
    def see(s,t):
        o=s.go('frames 1','until draw_ball 3','peek %s %d'%('state',N),'peek $7D00 32','peek %d 1'%RS[t].get('hits',BASE),'peek jackp 1'); H=[l for l in o if not l.startswith('until') and re.match(r'\S+ \w*:',l) or re.search(r': ([0-9A-F]{2}( |$))',l)]
        b=bytes(int(x,16) for x in re.findall(r'\b[0-9A-F]{2}\b',' '.join(l.split(':',1)[1] for l in H)))
        g=lambda n:b[S[n]-BASE]; w=lambda n:struct.unpack_from('<h',b,S[n]-BASE)[0]; r=dict(state=g('state'),x=w('px')/256,y=w('py')/256-YO,vx=w('vx')*25/16384,vy=w('vy')*25/16384)
        for k in 'pull saver tilted nudged balls mult filmn frz zoom escapes held fresh'.split(): r[k]=g(k)
        f=re.search(r'frame (\d+)',' '.join(o)); r['f']=int(f[1]) if f else 0; r['score']=int(''.join(str(x&15) for x in b[DG:DG+6])); r['on']=b[N:N+32]; r['hits']=b[N+32]; return r
def flip(x,y,f):
    """along a flipper at rest, and how far above it"""
    px,py,sd=f; u=(x-px)*sd; v=y-py; c,s=math.cos(REST),math.sin(REST); return u*c+v*s,-u*s+v*c-.88
class Player:
    def __init__(s,t,k,rnd,best=None):
        s.t=t; s.k=k; s.r=rnd; s.H=[]; s.F=[(FX,FY,1),(2*CX-FX,FY,-1)]+UPPER[t]; s.best=best; s.hold=[0,0]; s.new=[None]*3; s.cr=[0,0]; s.lob=rnd.uniform(28,43); s.nud=0; s.key=0; s.stats=collections.Counter(); s.mode=[None]*3; s.rest=0
    def guess(s,ahead):
        """where it thinks the ball is, `ahead` s from now"""
        d=max(0,round(s.k['see']/DT)); i=max(0,len(s.H)-1-d); o=s.H[i]; p=s.H[max(0,i-2)]; ax,ay=0,-G[s.t]; n=i-max(0,i-2)
        if n:
            bx,by=(o['vx']-p['vx'])/(n*DT),(o['vy']-p['vy'])/(n*DT)
            if abs(bx)<30 and abs(by)<30: ax,ay=bx,by
        T=(len(s.H)-1-i)*DT+ahead; return o['x']+o['vx']*T+ax*T*T/2,o['y']+o['vy']*T+ay*T*T/2,o['vx']+ax*T,o['vy']+ay*T
    lastflip=-999
    def act(s,o,stage,s_=None):
        """the keys for the next picture"""
        k=s.k; s.H.append(o); K=set()
        if o['state']==0:
            s.H=s.H[-1:]; s.mode=[None]*3; s.hold=[0,0]
            if o['zoom'] and o['pull']<min(42,s.lob): K.add('SPACE')
            elif o['pull']: s.lob=s.r.uniform(12,45) if not k['aim'] and not k['catch'] else s.r.gauss(35,7 if k['aim']<1 else 3)
            return K
        if o['state']!=1 or o['filmn']: return K
        for j,f in enumerate(s.F):
            side=0 if f[2]==1 else 1; lead=LEAD; m=s.mode[j]
            if j>1 and k['aim']==0 and k['err']>.07: continue
            x,y,vx,vy=s.guess(.0); a,h=flip(x,y,f); near=-.9<a<3.1 and -1<h<5 and vy<3
            if m is None:
                if near and vy<-.5:
                    m=s.mode[j]=dict(err=s.r.gauss(0,k['err']),miss=s.r.random()<k['miss'],both=s.r.random()<k['both'],catch=j<2 and s.r.random()<k['catch'],t=0,want=None); s.stats['approach']+=1
                    if s_ is not None: m['want']=s_
                    elif s.best and s.r.random()<k['aim'] and j<2: m['want']=s.best[side]
                else: continue
            m['t']+=1
            if m.get('held'):                                           # a ball held: wait for it to lie still, then let it roll
                spd=math.hypot(o['vx'],o['vy']); m['still']=m.get('still',0)+1 if spd<1.5 else 0
                if m['still']>=12: m.pop('held'); m['catch']=False; m['roll']=True; m['t']=0; m['want']=m['want'] or s.r.uniform(1,2.2); m['err']=s.r.gauss(0,k['err']); s.stats['caught']+=1; s.hold[side]=0
                elif m['t']>75 or not(-1.5<flip(o['x'],o['y'],f)[0]<3.2 and o['y']<f[1]+5): s.mode[j]=None; s.hold[side]=0
                else: s.hold[side]=2
                continue
            if m.get('done'):
                m['done']-=1
                if not m.get('ok') and o['vy']>12: m['ok']=True; s.stats['clean']+=1
                if m['done']<=0: s.mode[j]=None
                continue
            if m['miss'] and not m.get('roll'):
                if not near: s.mode[j]=None
                continue
            if m['catch'] and not m.get('roll'):
                x,y,vx,vy=s.guess(.2); a,h=flip(x,y,f)
                if h<.6 and -.9<a<2.2 and math.hypot(vx,vy)<8+14*k['catch']: m['held']=True; m['t']=0; s.hold[side]=2; continue
            x,y,vx,vy=s.guess(lead-m['err']); a,h=flip(x,y,f); hit=h<.3 and .25<a<2.9
            if hit and m['want'] and a<m['want'] and (vx*f[2]>-1 and abs(vy)<9): hit=False      # it is rolling down: not yet
            if hit:
                n=max(3,int(s.r.gauss(5,1))); s.hold[side]=max(s.hold[side],n); s.stats['flip']+=1; s.lastflip=len(s.H)
                if m['both']: s.hold[1-side]=max(s.hold[1-side],n)
                m['done']=n+3; continue
            x,y,_,_=s.guess(0); a,h=flip(x,y,f)
            if not(-1.2<a<3.3 and -1.5<h<6) or m['t']>90: s.mode[j]=None
        for j,c in enumerate('ZM'):
            if s.hold[j]>0: s.hold[j]-=1; K.add(c)
        if s.key: s.key-=1; K.add(s.nk); return K
        s.nud=max(0,s.nud-1)
        if not BUMP or s.nud or o['tilted']: return K
        sd=0; x,y,vx,vy=s.guess(0)                                              # which way it ought to go, and how fast
        if 11<y<14.5 and vy<-3 and (x<1.9 or x>16.3): sd=1 if x<CX else -1; need=4
        else:
            for q in range(1,10):
                T=q*DT; x,y,vx,vy=s.guess(T)
                if y<5.1: break
            d=abs(x-CX)
            if y<5.1 and vy<-3 and d<1.15 and s.guess(0)[1]>4.6: sd=1 if x>CX else -1; need=(1.3-d)/T; s.stats['gap']+=1
            elif k['panic'] and y<9 and vy<0 and s.r.random()<k['panic']: sd=s.r.choice((-1,1)); need=14*s.r.random()
        if sd:
            s.nud=12; hard=need>5 and s.r.random()<k['shove']
            if s.r.random()<k['nudge'] and o['nudged']+(110 if hard else 45)<s.r.gauss(130,k['feel']):
                s.stats['shove' if hard else 'bump']+=1; s.key=7 if hard else 1; s.nk='.' if sd>0 else 'COMMA'; s.key-=1; K.add(s.nk)
        return K
def stage(t,o,I):
    on=o['on']
    if t==0: return 2 if on[I['cart']] else 1 if not on[I['door']] else 0
    if t==1: return 1 if o['hits']>=3 else 0
    return 1 if not any(on[I['b%d'%i]] for i in (1,2,3,4)) else 0
GOAL=(('3 targets','into the shaft','ride the cart'),('saucer x 3','launch pad'),('4 ice blocks','tower x 3'))
# what a good shot for each goal passes: x0, x1, y0, y1
ZONE=([(12.3,17.4,13.9,15),(6.9,9.3,17.5,19.5),(2.9,4.2,13.2,15.5)],[(3.2,5.2,24,24.6),(8.1,10.1,24,24.6),(13,15,24,24.6),(8.1,10.1,27.5,28.9)],[(3.4,15.1,18.9,20),(7.6,10.6,25.3,26.8)])
def start(e,t):
    e.go('until PLAYER 6000','frames 60','tap Z 8','frames 90','tap %d 8'%(t+1),'frames 60')
def learn(t):
    """a ball held on each flipper, let roll and struck at different places: what does it pass on its way up?"""
    e=Emu(); start(e,t); R=[]; L=[]; I=ids(t)
    if t==2: TOW=['poke %d 0'%(0x7D00+I['b%d'%i]) for i in (1,2,3,4)]
    for side in (0,1):
        x=7 if side==0 else 2*CX-7; w=lambda n,v:['poke %s %d'%(n,int(v)&255),'poke %s+1 %d'%(n,int(v)>>8&255)]
        e.keys({'ZM'[side]}); e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke nocatch 250',*w('px',x*256),*w('py',9*256),*w('vx',0),*w('vy',0),'poke saver 250','frames 160'); o=e.see(t); e.go('snap H')
        for q in range(0,27):
            want=.6+q*.07
            for rep in range(2):
                e.q=['restore H','frames %d'%(2+rep)]+(TOW if t==2 and rep else ['poke %d 3'%RS[1]['hits'],'poke %d 0'%RS[1]['wells']]+['poke %d 0'%(0x7D00+I[k]) for k in ('u1','u2','u3')] if t==1 else []); p=Player(t,dict(SKILL['expert'],see=0,err=0,miss=0),random.Random(1)); p.mode[side]=dict(err=0,miss=False,both=False,catch=False,roll=True,t=0,want=want); path=[]; e.down={'ZM'[side]}
                for i in range(75):
                    o=e.see(t); path.append((o['x'],o['y'],o['vy'])); K=p.act(o,0); e.keys(K if p.stats['flip'] or i<60 else set())
                    if o['state']!=1 or (i>20 and o['y']<1): break
                up=[z for z in path if z[1]>8]; z=[any(a<=x<=b and c<=y<=d for x,y,_ in [(u[0]+(v[0]-u[0])*f/4,u[1]+(v[1]-u[1])*f/4,0) for u,v in zip(up,up[1:]) for f in range(4)]) for a,b,c,d in ZONE[t]]; L.append((side,round(want,2),z,round(max(z_[1] for z_ in path),1)))
    json.dump(L,open('build/t/learn%d.json'%t,'w'))
    for side in (0,1):
        for g in range(len(ZONE[t])): print(NM[t],'LR'[side],('left','middle','right','pad')[g] if t==1 else GOAL[t][g],' '.join('%.2f:%d'%(w,2*sum(l[2][g] for l in L[(g if t==2 else 0)::2 if t==2 else 1] if l[0]==side and l[1]==w)//(1 if t==2 else 2)) for w in sorted({l[1] for l in L})))
    print('   highest',' '.join('%s%.1f:%.0f'%('LR'[a],w,h) for a,w,_,h in L[::4]))
def best(t,sig):
    """for each goal and side: where to strike, and how often that works for someone `sig` s off (the ball rolls about 5 units a second there)"""
    L=json.load(open('build/t/learn%d.json'%t)); B=[]
    for g in range(len(ZONE[t])):
        r=[]
        for side in (0,1):
            W=sorted({l[1] for l in L}); v={w:sum(l[2][g] for l in (L[g::2] if t==2 else L) if l[0]==side and l[1]==w)/(1 if t==2 else 2) for w in W}; sm={w:sum(v[u]*math.exp(-((u-w)/(5*sig+.05))**2/2) for u in W)/sum(math.exp(-((u-w)/(5*sig+.05))**2/2) for u in W) for w in W}; r.append(max(sm,key=sm.get) if max(v.values()) else None)
        B.append(r)
    return B
def play(name,t,games,seed):
    k=SKILL[name]; rnd=random.Random(seed*1000+t*10+list(SKILL).index(name)); B=best(t,k['err']); I=ids(t); e=Emu(); start(e,t); out='build/t/bots%s_%s_%d_%d.json'%('' if BUMP else '0',name,t,seed); R=[]; e.go('frames %d'%rnd.randint(1,99)); e.go('snap G')
    for g in range(games):
        e.q.append('restore G'); e.q.append('frames %d'%rnd.randint(1,200)); e.down=set(); p=Player(t,k,rnd); o=e.see(t); balls=[]; b0=o; T=0; bt=0; r=dict(skill=name,table=t,drain=[],why=[],balls=[],saved=0,jackpots=0,goal=[0]*len(GOAL[t]),first=None,rides=0,x3=0,tilts=0,kick=0,escapes=0,cut=False); st=0; prev=o; low=None; reach=-999
        f0=quiet=o['f']; lf=f0
        while o['state']!=3 and o['f']-f0<45000:
            stg=stage(t,o,I)
            if stg!=st and o['mult']==prev['mult']:
                if stg==st+1: r['goal'][st]+=1
            st=stg; p.best=B[stg] if t!=1 else B[3] if stg else B[max([i for i,k in enumerate(('u1','u2','u3')) if o['on'][I[k]]]+[0])]; e.keys(p.act(o,stg)); prev=o; o=e.see(t)
            if o['score']!=prev['score'] or o['state']==0 and prev['state']==0 and o['pull']: quiet=o['f']
            if o['f']-quiet>3000:
                q=p.H[-400:]; print('STILL HERE',name,NM[t],seed,g,'state',o['state'],'keys',e.down,'mode',p.mode,p.hold,' '.join('%.1f,%.1f'%(z['x'],z['y']) for z in q[::20]),'zoom',o['zoom'],'pull',o['pull'],'film',o['filmn'],'v %.2f %.2f'%(o['vx'],o['vy']),'on',o['on'][:12].hex(' '),*[z for z in e.go('peek still 1','peek clear 1','peek nocatch 1','peek saver 1','peek held 2','peek tilted 1','peek hit 1','peek dist 2','peek nx 2','peek el 1','peek pace 1') if ':' in z],flush=True); e.go('screen build/v/still_%s_%d_%d_%d.png 2'%(name,t,seed,g)); r['stuck']=r.get('stuck',0)+1; quiet=o['f']
                if r['stuck']>1: break
            dt=(o['f']-lf)/50; lf=o['f']; T+=dt; bt+=dt*(prev['state']!=0 and not prev['filmn'])
            if o['mult']>prev['mult']: r['jackpots']+=1; r['goal'][-1]+=1; r['first']=r['first'] or round(T,1)
            if o['state']==1 and o['y']<4.2: low=o['x']
            if o['state']==1 and o['vy']<0 and not prev['y']<2:
                for f_ in p.F[:2]:
                    a_,h_=flip(o['x'],o['y'],f_)
                    if .25<a_<2.6 and h_<.5 and h_>-.6: reach=len(p.H)
            if o['state']==1 and o['vy']>10: reach=-999
            if prev['state']==1 and o['state']==2: r['rides']+=1
            if o['frz'] and not prev['frz']: r['x3']+=1
            if t==0 and prev['on'][I['post']] and not o['on'][I['post']]: r['post']=r.get('post',0)+1
            if o['tilted'] and not prev['tilted']: r['tilts']+=1
            if prev['state']!=0 and o['state'] in (0,3) and not o['fresh']:
                if o['balls']<prev['balls'] or o['state']==3: r['drain'].append('left' if low and low<2.6 else 'right' if low and low>15.6 else 'middle'); r['why'].append('struck badly' if len(p.H)-getattr(p,'lastflip',-999)<30 else 'missed' if len(p.H)-reach<45 else 'out of reach'); r['balls'].append(round(bt,1)); bt=0
                else: r['saved']+=1
        r.update(time=round(T,1),score=max(o['score'],prev['score']),cut=o['state']!=3,escapes=o['escapes'],stats=dict(p.stats)); R.append(r); json.dump(R,open(out,'w'))
        print(name,NM[t],g,'%ds'%r['time'],r['score'],'goals',r['goal'],'balls',r['balls'],r['drain'],r['why'],r['stats'],'esc',r['escapes'],'saved',r['saved'],'cut' if r['cut'] else '',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='learn': [learn(int(a)) for a in sys.argv[2:]]
    if sys.argv[1]=='all':                                              # all SEED GAMES [skills]: five at a time
        from concurrent.futures import ThreadPoolExecutor
        J=[(k,t) for t in (1,2,0) for k in (sys.argv[4:] or SKILL)]; f=lambda j:subprocess.run([sys.executable,'tests/bots.py','play',j[0],str(j[1]),sys.argv[3],sys.argv[2]])
        with ThreadPoolExecutor(5) as ex: list(ex.map(f,J))
    if sys.argv[1]=='report':
        import glob; sd=sys.argv[2:] or ['*']; R=[r for a in sd for f in glob.glob('build/t/bots%s_*_%s.json'%('' if BUMP else '0',a)) for r in json.load(open(f))]; med=lambda L:sorted(L)[len(L)//2] if L else 0
        for t in range(3):
            print('\n'+NM[t],'  goals:',', '.join(GOAL[t])); print('%-9s games  score: middle  lowest  highest | game s  ball s (middle) | %% of games with each goal     | jackpots a game, first after | balls lost middle/left/right | out of reach/missed/struck badly | x3  saved tilts stuck escapes cut bumps shoves a game'%'')
            for k in SKILL:
                q=[r for r in R if r['table']==t and r['skill']==k]
                if not q: continue
                n=len(q); d=collections.Counter(x for r in q for x in r['drain']); w=collections.Counter(x for r in q for x in r['why']); D=max(1,sum(d.values())); b=[x for r in q for x in r['balls']]; sc=[r['score'] for r in q]; f=[r['first'] for r in q if r['first']]
                print('%-9s %4d  %10d %9d %9d | %5d  %4.0f (%3.0f) | %-28s | %.1f  %s | %d/%d/%d%% | %d/%d/%d%% | %.1f %.1f %d %d %d %d | %.1f %.1f'%(k,n,med(sc),min(sc),max(sc),med([r['time'] for r in q]),sum(b)/max(1,len(b)),med(b),' '.join('%d%%'%(100*sum(r['goal'][g]>0 for r in q)/n) for g in range(len(GOAL[t]))),sum(r['jackpots'] for r in q)/n,'%d s'%med(f) if f else '-',*[100*d[x]/D for x in ('middle','left','right')],*[100*w[x]/D for x in ('out of reach','missed','struck badly')],sum(r['x3'] for r in q)/n,sum(r['saved'] for r in q)/n,sum(r['tilts'] for r in q),sum(r.get('stuck',0) for r in q),sum(r['escapes'] for r in q),sum(r['cut'] for r in q),sum(r['stats'].get('bump',0) for r in q)/n,sum(r['stats'].get('shove',0) for r in q)/n))
    if sys.argv[1]=='play': play(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
