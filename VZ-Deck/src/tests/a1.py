from run import *
C='sdspc 64|sdpart 32768'
s='frames 200\nscreen boot.png 2\nframes 130\nlinelog 166\nframes 5\nlinelog off\nscreen s1.png 2\ntext\n'+k('SPACE')+k('SPACE')+'screen s2.png 2\n'+k('RETURN',60)+'text\nscreen s3.png 2\nregs\n'
for n,o in runall([('b3','vz300',C,s),('b2','vz200',C,s)]): print('=====',n); print(o[-4200:] if n=='b3' else o[-700:])
