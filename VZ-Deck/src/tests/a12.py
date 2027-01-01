"""UTILS tab, VZ-ED round trip, themes"""
from run import *
import run,sys; run.EMU=S+'/../vznew/vzemu.exe'
C='sdspc 64|sdpart 32768'; w=sys.argv[1]; ts=[]
Q='down CTRL\nframes 4\ndown Q\nframes 6\nup Q\nup CTRL\nframes 300'
def th(n): 
    def f(d):
        p=d+'/card/SYS/DECK.CFG'; b=bytearray(open(p,'rb').read()); b[8]=n; open(p,'wb').write(b)
    return f
def nocfg(d): os.remove(d+'/card/SYS/DECK.CFG')
if __name__=="__main__" and w=="th":
    for n in range(4): t=T(f'th{n}','vz300',C,th(n),boot=0); t.do('frames 320').shot('boot').do('frames 110').key(', , ,',50).shot('ut').see('u','UTILITIES','VZ-ED TEXT','1/  7').key(',',50).see('s','SETUP','1/  9').shot('set').key(',',50).see('f','GAMES'); ts.append(t)
    check(ts,4)
if __name__=="__main__" and w=="ed":
    for m in('vz300','vz200'):
        t=T('ut_'+m,m,C,nocfg if m=='vz200' else None); t.key('M M',50).see('ut','UTILITIES').key('SPACE',20).key('.',20).key('RETURN',300).shot('ed').do('type HELLO VZ').do('frames 30')
        t.do(Q).shot('q').key('N',10).do('frames 300').shot('back').see('back','UTILITIES','1/  7').do('sdcheck')
        t.key('E',300).do('frames 30').do(Q).see('back2','UTILITIES').key(', ,',60).see('files','DEMOS').key('SPACE RETURN',60).key('E',300).do(Q).see('back3','/GAMES/').do('sdcheck'); ts.append(t)
    check(ts,2)
if __name__=="__main__" and w=="mus":
    t=T('ut_mus','vz300',C); t.key('M M',50).key('SPACE',20).key('RETURN',80).see('mus','/MUSIC/','ACIDBAT2').key('M M M',50).see('rec','RECENTLY').key('P',80).see('mus2','/MUSIC/'); ts.append(t)
    def nom(d): shutil.rmtree(d+'/card/MUSIC'); os.remove(d+'/card/SYS/PLAYTXT.VZ')
    t=T('ut_nom','vz200',C,nom); t.key('M M',50).key('P',90).see('no','UTILITIES','NO FOLDER CALLED').key('E',60).see('noed','NEEDS PLAYTXT').key('V F S',40).see('ok','UTILITIES').key(', ,',50).see('files','GAMES'); ts.append(t)
    t=T('ut_all','vz300',C); t.key('M M SPACE SPACE RETURN',60).shot('j').key('RETURN',60); ts.append(t)
    t=T('ut_bas','vz200',C); t.key('M M',50).key('SPACE SPACE SPACE SPACE',20).key('RETURN',200).do('text'); ts.append(t)
    check(ts,4); print(open(S+'/w/ut_bas/log.txt').read()[-250:])
