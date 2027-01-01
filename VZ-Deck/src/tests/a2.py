from run import *
ts=[]
for m in('vz300','vz200'):
    t=T('ui_'+m,m,cfg='sdspc 64|sdpart 32768|sdlfn on',boot=0); t.do('frames 60').do('linelog 166')
    for i in range(1,7): t.do('frames 30').shot(f'boot{i}')
    t.do('linelog off').do('frames 200').see('root','FILES','DEMOS','GAMES','FOLDER - RETURN')
    t.key('SPACE RETURN',50).see('games','/GAMES/','ARGOSY','..').shot('games')
    t.key('F',14).key('G H',16).see('find','FIND:GH','GHOSTR').key('RETURN',40).see('lfn','GHOST RUSH DELUXE EDITION').shot('lfn')
    t.key('V',60).see('fav','ADDED TO FAV').key('S',50).see('sortdate','NEWEST FIRST').key('S',50).see('sortsize','BIGGEST').shot('size').key('S',50)
    t.key(',',60).see('faves','GHOSTR','/GAMES/').shot('faves').key(',',50).see('recent','NOTHING PLAYED').key(', ,',50).see('setup','LIGHT GREEN','AUTOMATIC','ICON TABS').shot('setup')
    t.key('RETURN',60).see('theme','DARK RED').shot('red').key('RETURN',60).see('theme2','LIGHT RED').shot('lred').key('RETURN RETURN',60).key('SPACE RETURN',60).see('out','CASSETTE').key('RETURN RETURN RETURN',60)
    t.key('SPACE SPACE RETURN',50).see('full','FULL LIST',full=True).key(',',60).see('fullfiles','/GAMES/','ARGOSY','SKINK',full=True).shot('full')
    t.key('L',60).see('back','/GAMES/').key('H',30).see('help','PARENT FOLDER',full=True).shot('help').key('SPACE',40).see('back2','/GAMES/')
    t.key('U',50).see('up','MUSIC','2/').do('frames 120').do('sdcheck').do('regs'); ts.append(t)
check(ts)
