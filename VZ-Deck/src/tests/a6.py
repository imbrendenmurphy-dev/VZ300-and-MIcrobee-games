from run import *
import sys,os,shutil
C='sdspc 64|sdpart 32768'
def rm(f): return lambda d: os.remove(d+'/card/'+f)
def old(d): shutil.copy(S+'/../src/VZ-Deck/release/VZDOS.VZ',d+'/card/VZDOS.VZ')
def many(d):
    for i in range(230): open(f'{d}/card/GAMES/Z{i:03}.DAT','wb').write(b'x')
def junk(d): open(d+'/card/SYS/DECK.CFG','wb').write(b'MY OWN FILE, NOT VZ-DECKS'.ljust(2048,b'#'))
w=sys.argv[1]
if w=='p':   # remembered after power-off
    a=T('per1','vz300',C); a.a[3]='writeback'+a.a[3]
    a.key('SPACE RETURN',60).key('F',14).key('G H',16).key('RETURN',30).key('V',60).see('fav','ADDED').key('T',60).do('frames 120').key('RETURN',400).do('frames 100').do('sdcheck')
    check([a],1)
    def keep(d): shutil.rmtree(d+'/card'); shutil.copytree(S+'/w/per1/card',d+'/card')
    b=T('per2','vz300',C,keep); b.see('last','/GAMES/','GHOSTR').shot('b').key(',',60).see('fav','GHOSTR','/GAMES/').key(',',50).see('rec','GHOSTR').key(', ,',50).see('set','DARK RED')
    c=T('per3','vz200',C,keep); c.key(',',60).key('V',80).see('drop','DROPPED',no=('GHOSTR',)).key(',',50).key('RETURN',500).do('regs')
    check([b,c],2)
    print(open(S+'/w/per1/card/SYS/DECK.CFG','rb').read(700)[:16], len(open(S+'/w/per1/card/SYS/DECK.CFG','rb').read()))
if w=='c':
    o=T('olddos','vz300','sdspc 64',old); o.key('SPACE RETURN',60).key('SPACE SPACE SPACE V',60).see('old','NOT SAVED').do('sdcheck')
    n=T('nocfg','vz200',C,rm('SYS/DECK.CFG')); n.key('SPACE RETURN',60).key('SPACE SPACE SPACE V',60).see('no','NOT SAVED').key(',',50).see('fav','ARGOSY').do('sdcheck')
    j=T('junkcfg','vz300',C,junk); j.key('SPACE RETURN',60).key('SPACE SPACE SPACE V',60).see('no','NOT SAVED').do('sdcheck').do('sdwrites')
    f=T('far','vz300','sdspc 64|sdfileat 0x50000 DECK|sdpart 32768'); f.key('SPACE RETURN',60).key('SPACE SPACE SPACE V',80).see('ok','ADDED TO').do('sdcheck').do('sdwrites').key('SPACE SPACE SPACE SPACE SPACE RETURN',400).do('sdcheck')
    check([o,n,j,f],4)
    for q in('junkcfg','far'): print(q,[l for l in open(f'{S}/w/{q}/log.txt').read().split('\n') if 'sdwrites' in l or 'DECK' in l or 'free space' in l][:6])
if w=='t':
    ts=[]
    for n,ft,tb in(('L312',71136,64),('L308',70224,60),('L262',59736,14),('L400',91200,62)):
        t=T(n,'vz300',f'fieldt {ft}|topborder {tb}|sdspc 64'); pic=56+tb
        t.do(f'linelog {pic+48}').do('frames 12').do('linelog off').shot('s').do('dump x.bin'); ts.append(t)
    check(ts,4)
    import collections
    for t in ts:
        d=f'{S}/w/{t.a[0]}/'; m=open(d+'x.bin','rb').read(); c=collections.Counter(l.split('latch:')[1].strip() for l in open(d+'log.txt') if l.startswith('line '))
        print(t.a[0],'measured',m[0x7D08]|m[0x7D09]<<8,'lines; split',dict(c),'text at %02X00'%m[0xF214])
if w=='m':
    ts=[T('many','vz300','sdspc 8|sdlfn on',many)]; ts[0].key('SPACE RETURN',160).see('240','/GAMES/','1/24').do('down A').do('frames 2').do('up A').key('F',14).key('Z 2 2 9',20).see('find','Z229').shot('f').key('RETURN',20).key('S',200).see('sort','Z229').do('down Z').do('frames 200').do('up Z').do('frames 30').see('end','242/242')
    j=T('joynav','vz200',C+'|joyif split'); 
    def jj(n,h): return f'joy {n} {h}\nframes 4\njoy {n} FF\nframes 20'
    j.do(jj(0,'FD')).do('joy 0 EF').do('frames 5').do('joy 0 FF').do('frames 60').see('open','/GAMES/').do(jj(0,'F7')).do('frames 40').see('tab','FAVOURITES').do(jj(0,'FB')).do('frames 40').see('back','/GAMES/'); ts.append(j)
    l=T('bas','vz300',C); l.key('B',200).do('watch $6800 $6FFF').do('tap Q 6').do('frames 20').do('watch off').do('type PRINT 7*6\\r').do('frames 60').do('text'); ts.append(l)
    c=T('cli','vz200',C); c.key('C',150).do('type DIR\\r').do('frames 100').do('text'); ts.append(c)
    check(ts,4)
    print([x for x in open(S+'/w/bas/log.txt').read().split('\n') if 'write 68' in x][:2]); print(open(S+'/w/bas/log.txt').read()[-500:]); print(open(S+'/w/cli/log.txt').read()[-600:])
