from run import *
t=T('mod12','vz300','sdspc 64|sdpart 32768'); t.key('SPACE SPACE RETURN',60).key('SPACE',8).do('frames 20').key('RETURN',260).do('tap RETURN 12').do('frames 200').see('return','/MUSIC/','2/  8').do('sdcheck'); check([t],1)
