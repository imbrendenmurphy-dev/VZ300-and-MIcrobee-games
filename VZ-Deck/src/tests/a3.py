from run import *
import re
t=[]
for m in('vz300','vz200'):
    x=T('band_'+m,m,'sdspc 64|sdlfn on'); x.do('frames 60')
    for l in(166,180,200): x.do(f'linelog {l}').do('frames 9').do('linelog off')
    x.key('SPACE',30).shot('b1').do('linelog 166').do('down SPACE').do('frames 30').do('linelog off').shot('b2').do('up SPACE').do('frames 40').do('regs'); t.append(x)
check(t,2)
for m in('vz300',):
    for l in open(f'{S}/w/band_{m}/log.txt'):
        if l.startswith('line '): print(l.strip()[:130])
