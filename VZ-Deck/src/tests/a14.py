"""the release zip on an empty card, and the user's own SD folder (never written to)"""
import sys,os; from run import *
import run,zipfile; run.EMU='C:/Users/Owner/Documents/VZonPC/vzemu.exe'
def z(d): shutil.rmtree(d+'/card'); os.mkdir(d+'/card'); zipfile.ZipFile('C:/Users/Owner/Documents/VZDeck_VZ300/vzdeck-2.0/VZ-DECK-2.0.zip').extractall(d+'/card')
c=lambda k,w=90:f'down CTRL\nframes 4\ndown {k}\nframes 6\nup {k}\nup CTRL\nframes {w}'
ts=[]
for m in('vz300','vz200'):
    t=T('zip_'+m,m,'sdspc 64|sdpart 32768',z); t.a[3]='writeback'+t.a[3]
    t.see('root','SYS','SHELL','VZDOS').key('P',80).see('mus','/MUSIC/','PT3').key('U',60).key('E',300).do('type HELLO').do('frames 20').do(c('S')).do('type NOTE').do('frames 30').do('tap RETURN 6').do('frames 200').do(c('H',150)).shot('help').do(c('Q',60)).do(c('Q',300)).see('back','NOTE','TXT').key('F',14).key('N O',16).key('RETURN',30).key('RETURN',300).shot('re').do(c('Q',300)).see('back2','NOTE').do('sdcheck'); ts.append(t)
if __name__=='__main__':
    check(ts,2)
    for m in('vz300','vz200'): print(open(f'{S}/w/zip_{m}/card/NOTE.TXT','rb').read())
