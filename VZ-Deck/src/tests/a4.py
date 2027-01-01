from run import *
ts=[]
x=T('band','vz300','sdspc 64|sdlfn on'); x.do('frames 60')
for l in(166,214,250): x.do(f'linelog {l}').do('frames 9').do('linelog off')
x.key('SPACE',30).shot('b1').key('RETURN',70).key('F',14).key('G H',16).key('RETURN',60).see('lfn','GHOST RUSH DELUXE EDITION').shot('b3').do('linelog 240').do('frames 12').do('linelog off').do('linelog 166').do('down SPACE').do('frames 30').do('linelog off').shot('b2').do('up SPACE').do('frames 40'); ts.append(x)
def joy(n,hexv): return f'joy {n} {hexv}\nframes 12\n'
y=T('joy','vz200','joyif sd'); y.key('J',80).see('start','NOTHING PRESSED','AS IT WAS').shot('j0')
y.do(joy(0,'FE')+joy(0,'FD')+joy(0,'FB')).see('part','GOOD SO FAR').shot('j1').do(joy(0,'F7')+joy(0,'EF')+joy(0,'FF')+joy(1,'EF')+joy(1,'FF')).see('all','ALL 6 CONTROLS','PAD 2: NOTHING')
y.do(joy(2,'F6')).shot('j2').do(joy(2,'FC')).see('opp','OPPOSITES').do(joy(2,'FF')).key('N',40).see('nojoy','OFF (NOJOY)','PAD 1: NOTHING').do(joy(0,'FE')+joy(0,'FF')).see('dead','PAD 1: NOTHING').key('J',40).see('joy','ON (JOY)').do(joy(0,'FE')+joy(0,'FF')).see('alive','GOOD SO FAR').do('joyshake 40').do('frames 60').see('noise','NOISY').shot('j3').do('joyshake 0').key('X',60).see('back','FILES','DEMOS').do('frames 100').do('sdcheck'); ts.append(y)
z=T('joy2','vz300','joyif zeros'); z.key('J',60).see('none','NOT THERE').key('X',60).see('back','DEMOS'); ts.append(z)
w=T('joy3','vz300','joyif split'); w.key('J',40).do('joy 0 EF').key('R',110).see('stuck','STUCK').do('joy 0 FF').key('X',50).see('back','DEMOS'); ts.append(w)
check(ts,4)
import collections
c=collections.Counter(l.split(' frame')[0]+' '+l.split('latch:')[1].strip()[:60] for l in open(S+'/w/band/log.txt') if l.startswith('line '))
for k in sorted(c): print(k,c[k])
