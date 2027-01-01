"""card layouts: support files in SYS, in the root as before, or in both"""
from run import *
import run,sys; run.EMU=S+'/../vznew/vzemu.exe'
V='C:/Users/Owner/Documents/VZonPC/SD/'
C='sdspc 64|sdpart 32768'
def flat(d):
    for f in os.listdir(d+'/card/SYS'): shutil.move(d+'/card/SYS/'+f,d+'/card/'+f)
    os.rmdir(d+'/card/SYS')
def cfgth(f,th):
    b=bytearray(open(f,'rb').read()); b[8]=th; open(f,'wb').write(b)
def both(d):       # stale files in the root: all the players are junk and the settings are red
    for f in os.listdir(d+'/card/SYS'):
        if f!='DECK.CFG': open(d+'/card/'+f,'wb').write(b'  \0\0JUNK'.ljust(21,b'\0')+b'\xf1\0\xa0'+b'\x76'*600)
    shutil.copy(d+'/card/SYS/DECK.CFG',d+'/card/DECK.CFG'); cfgth(d+'/card/DECK.CFG',2)
def rootcfg(d): shutil.move(d+'/card/SYS/DECK.CFG',d+'/card/DECK.CFG')
def badcfg(d): rootcfg(d); open(d+'/card/SYS/DECK.CFG','wb').write(b'VZDECK20'+b'x'*90)
def shl(d): open(d+'/card/SYS/SHELL.VZ','wb').write(b'  \0\0JUNK'.ljust(21,b'\0')+b'\xf1\0\x80'+b'\x76'*600)
def none(d): shutil.rmtree(d+'/card/SYS')
def empty(d): none(d); os.mkdir(d+'/card/SYS')
def txt(d):
    open(d+'/card/MUSIC/AAA.TXT','wb').write(b'HELLO FROM THE SYS FOLDER\r\n')
def play(t,down=3): # DEMO.PSG, back, then a favourite
    t.key('SPACE SPACE RETURN',60)
    for _ in range(down): t.key('SPACE',8)
    return t.do('frames 20').key('RETURN',260).shot('play').see('plays',no=('/MUSIC/',),full=True).key('RETURN',200).see('return','/MUSIC/',f'{down+1}/  ')
def std(n,m,cf,saves=True,down=3):
    t=T('lay_'+n,m,C,cf,boot=0); t.do('frames 300').shot('boot').do('frames 130').see('root','DEMOS','GAMES','MUSIC'); play(t,down)
    t.key('V',60).see('save','ADDED TO' if saves else 'NOT SAVED').do('sdcheck'); return t
A={'a':[('new','vz300',None),('flat','vz300',flat),('both','vz200',both)],'b':[('rootcfg','vz300',rootcfg),('badcfg','vz200',badcfg),('shell','vz300',shl)]}
w=sys.argv[1]; ts=[]
if w in A: ts=[std(*a) for a in A[w]]
if w=='c':
    for n,cf in(('none',none),('empty',empty)):
        t=T('lay_'+n,'vz300',C,cf); t.key('SPACE SPACE RETURN',60).key('SPACE SPACE SPACE RETURN',60).see('no','NO PLAYER FOR').key('V',60).see('ns','NOT SAVED').do('sdcheck'); ts.append(t)
    t=T('lay_txt','vz300',C,txt); t.key('SPACE SPACE RETURN',60).key('SPACE RETURN',300).shot('ed').do('sdcheck'); t.do('down CTRL\nframes 4\ndown Q\nframes 6\nup Q\nup CTRL').do('frames 300').shot('back').see('back','/MUSIC/'); ts.append(t)
check(ts,3)
