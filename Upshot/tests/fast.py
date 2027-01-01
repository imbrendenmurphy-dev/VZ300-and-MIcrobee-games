"""py tests/fast.py [TABLE SEED] : thousands of kicks, at up to 42 units a second any way, from wherever the ball has got to: does it ever get out of the table?"""
import sys,time; sys.path.insert(0,'tests')
from bots import *
if len(sys.argv)<2:
    P=[subprocess.Popen([sys.executable,sys.argv[0],str(t),str(s)]) for t in range(3) for s in (1,2)]; sys.exit(any([p.wait() for p in P]))
t,seed=int(sys.argv[1]),int(sys.argv[2]); rnd=random.Random(seed); e=Emu(); start(e,t); w=lambda n,u:['poke %s %d'%(n,int(u)&255),'poke %s+1 %d'%(n,int(u)>>8&255)]
pos=lambda x,y:[*w('px',x*256),*w('py',(y+2)*256),*w('camx',min(14,max(5,x))*256),*w('camy',(max(7.5,y)+2)*256)]
e.go('poke fresh 0','poke filmn 0','poke state 1','poke zoom 0','poke nocatch 250','poke saver 250',*pos(9.1,8),'snap A'); n=bad=0; T=time.time(); good=[(9.1,8)]; o=e.see(t); E0=o['escapes']
def trace(K):
    if not os.environ.get('TRACE'): return
    print(*[l for l in e.go('restore B',*K[:-1],'watch %d %d'%(S['px_f'],S['py']+1),'watch %d'%S['pace'],'watch %d'%S['clear'],'watch %d %d'%(S['vx'],S['vy']+1),K[-1],'watch off') if 'write' in l],sep='\n')
while time.time()-T<float(os.environ.get('SECS','60')):
    a=rnd.uniform(0,2*math.pi); v=rnd.uniform(24,42); p=(o['x'],o['y']); vx,vy=v*math.cos(a),v*math.sin(a)
    e.go('snap B'); K=[*w('vx',vx*655.36),*w('vy',vy*655.36),'poke nocatch 250','frames %d'%rnd.randint(6,16)]; e.go(*K); o=e.see(t); n+=1
    if o['escapes']!=E0: bad+=1; trace(K); print(NM[t],'out: from %.2f,%.2f going %.1f,%.1f'%(*p,vx,vy),flush=True)
    if o['escapes']!=E0 or o['state']!=1 or o['y']<3 or o['filmn'] or o['x']>17.5: q=rnd.choice(good); e.go('restore A',*pos(*q)); o=e.see(t)
    elif o['y']>6 and len(good)<400: good.append((o['x'],o['y']))
print(NM[t],n,'kicks,',bad,'got out'); sys.exit(bad>0)
