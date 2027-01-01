from run import *
import run,sys,shutil; run.EMU=S+'/../vznew/vzemu.exe'
B='C:/Users/Owner/Documents/VZDeck_VZ300/bankprobe/release/BANKPROB.VZ'
ts=[]
def t(n,m,pre,w=900):
    x=T('bp_'+n,m,'sdspc 64',lambda d: shutil.copy(B,d+'/card/')); x.key('SPACE',20).key('F',14).key('B A N',16).key('RETURN',30).do(pre).key('RETURN',60).shot('a').do(f'frames {w}').shot('b'); ts.append(x); return x
if sys.argv[1]=='a':
    x=t('plain','vz300','frames 1'); x.see('none','D1 U0','D0 U1','ALL 16384','UNKNOWN MEMORY:  00000','OTHER BANKS: 00000','NO HIDDEN RAM FOUND',full=True).do('tap R 8').do('frames 900').see('again','NO HIDDEN RAM FOUND',full=True).do('tap X 8').do('frames 500').see('back','FILES','DEMOS').key('SPACE RETURN',60).key('SPACE SPACE SPACE V',60).see('dos','ADDED TO').do('sdcheck')
    x=t('v200','vz200','frames 1',100); x.see('no','FOR A VZ300',full=True).do('tap X 8').do('frames 500').see('back','DEMOS')
    for n,c,res in(('hid55','37 5 hidden','55=21 58=01 4000 NEW RAM'),('hid58','3A 2 hidden','55=01 58=05 4000 NEW RAM')):
        x=t(n,'vz300','bankbit '+c); x.see('found','D? U0','UNKNOWN MEMORY:  08192','SOMETHING NEW',full=True).do('tap T 8').do('frames 300').see('test',res,'PHOTO',full=True).shot('c').do('tap X 8').do('frames 500').see('back','DEMOS').do('sdcheck')
if sys.argv[1]=='b':
    for n,c,res in(('mov','37 6 moved','55=41 58=01 4000 KNOWN, MOVED'),('open','3A 7 open','55=01 58=81 4000 NOT RAM')):
        x=t(n,'vz300','bankbit '+c); x.see('found','SOMETHING NEW',full=True).do('tap T 8').do('frames 300').see('test',res,full=True).shot('c').do('tap X 8').do('frames 500').see('back','DEMOS').do('sdcheck')
check(ts,4)
for x in ts: print(x.a[0],[l[:110] for l in open(f'{S}/w/{x.a[0]}/log.txt') if l.startswith('done')])
