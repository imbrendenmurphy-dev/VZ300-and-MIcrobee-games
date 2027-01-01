"""boot screen in every scheme; VZ-ED's files in SYS, in the root, both, neither"""
from run import *
import run,sys; run.EMU=S+'/../vznew/vzemu.exe'
C='sdspc 64|sdpart 32768'; w=sys.argv[1]; ts=[]
Q='down CTRL\nframes 4\ndown Q\nframes 6\nup Q\nup CTRL\nframes 300'
ctl=lambda k:f'down CTRL\nframes 4\ndown {k}\nframes 6\nup {k}\nup CTRL\nframes 90'
from a12 import th
if w=='boot':
    for n in range(4):
        t=T(f'bo{n}','vz300',C,th(n),boot=0)
        for f in(120,160,200,240): t.do('frames 40' if f>120 else 'frames 120').shot(f'f{f}')
        ts.append(t)
    check(ts,4)
def mv(*fs):
    def f(d):
        for x in fs: shutil.move(d+'/card/SYS/'+x,d+'/card/'+x)
    return f
def nosys(d): mv(*os.listdir(d+'/card/SYS'))(d); os.rmdir(d+'/card/SYS')
OLDP='C:/Users/Owner/Documents/VZEd_VZ300/release/'
def both(d): shutil.copy(OLDP+'VZED.OVL',d+'/card/VZED.OVL')
def noovl(d): os.remove(d+'/card/SYS/VZED.OVL')
def oldcfg(d): open(d+'/card/VZED.CFG','wb').write(b'VZED\x01\x00\x00\x05')   # dark green, in the root
def oldall(d):
    for f in('PLAYTXT.VZ','VZED.OVL'): shutil.copy(OLDP+f,d+'/card/SYS/'+f)
    mv('VZED.OVL')(d)
def sysfile(d): nosys(d); open(d+'/card/SYS','wb').write(b'x'*600)
if w in('c1','c2'):
    L=[('sys','vz300',None,1),('root','vz200',nosys,0),('ovroot','vz300',mv('VZED.OVL'),1),('both','vz200',both,1)] if w=='c1' else [('oldcfg','vz300',oldcfg,0),('oldall','vz300',oldall,9),('sysfile','vz200',sysfile,0),('noovl','vz200',noovl,9)]
    for n,m,cf,where in L:
        t=T('ed_'+n,m,C,cf); t.a[3]='writeback'+t.a[3]
        t.key('E',300).do(ctl('D')).do(ctl('S')).do('type ABC').do('frames 30').shot('sv').do('tap RETURN 6').do('frames 150').shot('a').do(Q).do('frames 200').shot('b').key('E',300).do('frames 30').shot('c').do('sdcheck'); ts.append(t)
    check(ts,4)
    for n,m,cf,where in L:
        d=f'{S}/w/ed_{n}/card'; o=[os.path.relpath(os.path.join(b,f),d).replace('\\','/') for b,_,fs in os.walk(d) for f in fs if f.startswith(('VZED.CFG','ABC'))]; print(n,o,[open(d+'/'+x,'rb').read(12) for x in o])
