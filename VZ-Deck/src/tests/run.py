"""run.py: runs scenarios in parallel.  each: name, machine, config, steps, sdsave"""
import sys,os,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__)); EMU=S+'/../vzp/vzemu.exe'
def run(a):
    name,mach,cfg,steps=a[:4]; cfgf=a[4] if len(a)>4 else None; d=f'{S}/w/{name}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(S+'/card',d+'/card')
    for f in('SHELL.VZ','SYS/PLAYMID.VZ','SYS/PLAYMOD.VZ','SYS/DECK.CFG'): shutil.copy(S+'/../v2/out/'+f,d+'/card/'+f)
    if cfgf: cfgf(d)
    L=['machine '+mach]+[c for c in cfg.split('|') if c]+['sd card','rom auto']+([] if 'writeback' in steps else ['sdsave off'])+[x for x in steps.replace('writeback','').split('\n') if x.strip()]
    open(d+'/s.txt','w').write('\n'.join(L)+'\n')
    try: o=subprocess.run([EMU,'s.txt'],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=100).stdout
    except subprocess.TimeoutExpired: o='TIMEOUT'
    open(d+'/log.txt','w').write(o); return name,o
def runall(jobs,n=4):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(run,jobs))
def k(key,wait=14): return f'tap {key} 4\nframes {wait}\n'
def scr(f,full=False):
    m=open(f,'rb').read(); base=0x7000 if full else 0x7200; o=[]
    for r in range(16 if full else 12):
        o.append(''.join('#' if b&0x80 else (lambda c:chr(c+64) if c<32 else chr(c))(b&63) for b in m[base+32*r:base+32*r+32]))
    return o
class T:
    """a script with named checkpoints: t.see('name','TEXT') checks the text rows at that point"""
    def __init__(s,name,mach,cfg='sdspc 64|sdpart 32768',cf=None,boot=430): s.a=[name,mach,cfg,f'frames {boot}\n' if boot else '',cf]; s.c=[]; s.n=0
    def do(s,x): s.a[3]+=x+'\n'; return s
    def key(s,ks,w=14):
        for q in ks.split(): s.a[3]+=k(q,w)
        return s
    def see(s,label,*want,full=False,no=()): s.n+=1; s.a[3]+=f'dump c{s.n}.bin\n'; s.c.append((s.n,label,want,full,no)); return s
    def shot(s,f): return s.do(f'screen {f}.png 2')
def check(ts,n=4,verbose=False):
    bad=0
    for t,(name,o) in zip(ts,runall([tuple(t.a) for t in ts],n)):
        d=f'{S}/w/{name}/'; r=[]
        for i,l,want,full,no in t.c:
            try: rows=scr(d+f'c{i}.bin',full)
            except Exception as e: r.append(f'   {l}: NO DUMP'); continue
            tx='\n'.join(rows); miss=[w for w in want if w not in tx]+['(not) '+w for w in no if w in tx]
            if miss or verbose: r.append(f'   {l}: '+('missing '+repr(miss) if miss else 'ok')+'\n      '+'\n      '.join(rows))
            bad+=bool(miss)
        sd=[x for x in o.split('\n') if 'sdcheck' in x or 'WARN' in x or 'crash' in x.lower() or x.startswith('  ') and 'sdcheck' in o and 'lost' in x]
        print(f'{name}: {len(t.c)} checks',('; '.join(sd)),'' if 'done at' in o else 'NO DONE LINE: '+o[-200:]); [print(x) for x in r]
    print('ALL OK' if not bad else f'{bad} BAD')
