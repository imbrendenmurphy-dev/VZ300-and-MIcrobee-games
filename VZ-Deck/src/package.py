"""release/ -> VZ-DECK-2.0.zip, to be unzipped straight onto the root of the card (VZDOS.VZ and SHELL.VZ go on first)"""
import os,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=os.path.join(R,'release'); fs=[]
for b,_,f in os.walk(D): fs+=[os.path.relpath(os.path.join(b,x),D).replace('\\','/') for x in f]
first=['VZDOS.VZ','SHELL.VZ','README.TXT']; fs=first+sorted((f for f in fs if f not in first),key=lambda f:(f.startswith('MUSIC'),f))
with zipfile.ZipFile(os.path.join(R,'VZ-DECK-2.0.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.write(os.path.join(D,f),f); print(os.path.getsize(os.path.join(D,f)),f)
