"""the release zip unpacked over a VZ-DECK 1.0 card, then tidied as README.TXT says; all demo tunes; README.TXT in VZ-ED; keys held at power-on"""
from run import *
import run,zipfile,glob; run.EMU='C:/Users/Owner/Documents/VZonPC/vzemu.exe'
Z='C:/Users/Owner/Documents/VZDeck_VZ300/vzdeck-2.0/VZ-DECK-2.0.zip'; C='sdspc 64|sdpart 32768'
def z(d): shutil.rmtree(d+'/card'); os.mkdir(d+'/card'); zipfile.ZipFile(Z).extractall(d+'/card')
def over(tidy):
    def f(d):
        shutil.rmtree(d+'/card'); shutil.copytree(S+'/../pub/VZ-Deck/'+('release' if os.path.exists(S+'/../pub/VZ-Deck/release/DEMO.XM') else '1.0/release'),d+'/card'); zipfile.ZipFile(Z).extractall(d+'/card')
        if tidy: [os.remove(x) for x in glob.glob(d+'/card/PLAY*.VZ')+glob.glob(d+'/card/DEMO.*')]
    return f
ts=[]
for m in('vz300','vz200'):
    for n in(0,1): t=T(f'up{n}_'+m,m,C,over(n)); t.see('root','MUSIC','SYS',*(['README'] if n else []),no=('PLAYXM',) if n else ()).key('E',300).do('text').shot('ed'); ts.append(t)
    for i,e in enumerate(('PSG','PT3','S3M','VGM','XM')):
        t=T(f'tune{e}_'+m,m,C,z); t.key('P',60).see('mus','/MUSIC/','PSG','XM').key('SPACE '*(i+1)+'RETURN',50).key('SPACE RETURN',300).see('play','VZ-DECK 2.0','DEMO',full=True).do('tap RETURN 12').do('frames 250').see('back',f'/MUSIC/{e}/').do('sdcheck'); ts.append(t)
    t=T('held_b_'+m,m,C,z,boot=0); t.do('down B').do('frames 300').do('up B').do('frames 60').shot('s').do('type PRINT 7*6\\r').do('frames 40').do('text'); ts.append(t)
    t=T('held_s_'+m,m,C,z,boot=0); t.do('down SPACE').do('frames 300').do('up SPACE').do('frames 60').do('text'); ts.append(t)
check(ts,4)
for t in ts:
    if t.a[0].startswith('held') or t.a[0].startswith('up'): print('=',t.a[0],open(f'{S}/w/{t.a[0]}/log.txt').read()[-260:])
