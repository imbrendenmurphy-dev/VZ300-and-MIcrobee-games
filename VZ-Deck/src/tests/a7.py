from run import *
import run,sys; run.EMU=S+'/../vznew/vzemu.exe'
ts=[]
def t(n,m,pre,cfg='sdspc 64'):
    x=T('ram_'+n,m,cfg); x.key('SPACE',20).do('dump before.bin').do(pre); ts.append(x); return x
w=sys.argv[1]
if w=='a':
    for m,k in(('vz300','74'),('vz200','84')):
        x=t(m,m,'frames 1'); x.key('R',40).see('start','TESTING','PASS  1','LOADER ROM  10K','SPACE:NEW M:128K').shot('r0').do('frames 250').shot('r1').do('linelog 166').do('frames 400').do('linelog off').do('frames 140').shot('r2').do('frames 120').see('good',f'ALL {k}K OF RAM IS GOOD','V2.1     OK').shot('r3').key('X',80).see('back','DEMOS','FILES').do('dump after.bin').key('V',60).see('dos','ADDED').do('sdcheck')
if w=='b':
    if 1: pass
    t('stick','vz300','ramstick C234 5 0 1').key('R',990).see('bad','BAD C234 BANK 1 BITS 00100000','UPPER RAM 1 18K').shot('s').key('X',70).see('back','DEMOS')
    t('int','vz300','ramstick B1F0 0 1').key('R',600).see('bad','BAD B1F0 BITS 00000001').shot('s')
    t('line','vz200','ramline 12').key('R',500).see('ln','ADDRESS LINE A12 FAULT AT 4000').shot('s')
    t('bank','vz300','ramline 15').key('R',960).see('bk','BANKS ARE NOT SEPARATE').shot('s')
if w=='d':
    for m,a,h in(('vz300','56K','72K'),('vz200','76K','52K')):
        x=t('v_'+m,m,'frames 1'); x.key('R',300).key('M',30).see('128',f'REACHES {a}, {h} HIDDEN','TESTING...','M:MEMORY MAP').shot('v1').do('linelog 166').do('frames 300').do('linelog off').shot('v2').key('M',30).see('map','BASIC ROM','PASS  ','LOADER ROM').shot('v3').key('M',420).see('good','OF RAM IS GOOD',f'TOTAL                {a}     {h}').key('SPACE',40).see('new','TESTING...',no=('IS GOOD',)).key('M',30).see('map2','PASS  1').shot('v4').key('M',20).key('X',70).see('back','DEMOS').do('sdcheck')
    x=t('vbad','vz300','ramstick E234 5 0 1'); x.key('R',60).key('M',930).see('bad','BAD E234 BANK 1').shot('v').key('M',30).see('m','BAD E234','UPPER RAM 1').shot('m')
    x=t('vfull','vz200','frames 1'); x.key('L',60).key('R',60).key('M',60).see('v','STRIPED','76K',full=True).shot('v').key('M',300).see('m','VIDEO RAM','9000',full=True).shot('m').key('X',60).see('back','DEMOS',full=True)
if w=='c':
    x=t('setup','vz300','frames 1'); x.key('M M',50).see('set','UTILITIES','BASIC').key('SPACE SPACE SPACE',12).see('row','RAM TEST, MEMORY','4/  7').shot('set').key('RETURN',950).see('good','ALL 74K').key('SPACE',60).see('again','PASS  1','TESTING').key('X',60).see('back','RAM TEST')
    x=t('full','vz200','frames 1'); x.key('L',60).key('R',600).see('good','ALL 84K','UPPER RAM 1 28K',full=True).shot('full').key('X',60).see('back','DEMOS',full=True)
    x=T('ram_short','vz300','fieldt 59736|topborder 14|sdspc 64'); x.key('SPACE',20).key('R',60).do('linelog 118').do('frames 300').do('linelog off').do('frames 1400').see('good','ALL 74K').key('X',60).see('back','DEMOS'); ts.append(x)
    x=t('red','vz300','frames 1'); x.key('T T',60).key('R',500).shot('red')
check(ts,4)
import collections
for x in ts:
    d=f'{S}/w/{x.a[0]}/'; c=collections.Counter(l.split('latch:')[1].strip()[:30] for l in open(d+'log.txt') if l.startswith('line ')); print(x.a[0],dict(c),[l[:120] for l in open(d+'log.txt') if l.startswith('done')])
