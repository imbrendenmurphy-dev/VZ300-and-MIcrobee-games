"""Pictures and an animation for CONCEPT.md, drawn from build/pictures.bin the way the VZ would: card picture + marble + panel."""
import sys; sys.path.insert(0,'tools')
from table import *; from roll import play; from pack import picture; from PIL import Image
CARD = np.fromfile('build/pictures.bin',np.uint8).reshape(-1,2048); TAB = Table(1.)
F = dict(zip('0123456789ABCDEFGHIJKLMNOPRSTUVWY:.', '75557 26227 71747 71717 55711 74717 74757 71111 75757 75717 75755 65656 74447 65556 74647 74644 74557 55755 72227 11157 55655 44447 57755 65555 75557 75744 65655 74717 72222 55557 55552 55775 55222 02020 00002'.split()))
def text(a, s, x, y, c):
    for ch in s:
        for j,r in enumerate(F.get(ch,'00000')):
            for i in range(3):
                if int(r)>>(2-i)&1: a[y+j,x+i] = c
        x += 4
def frame(x, y, z, n, ph, t, msg='', left=3):
    b = CARD[picture(n,ph)][:1792].reshape(56,32); a = np.zeros((64,128),np.uint8); cam = Cam(n); p = np.array([x,y,z+1.])
    for i in range(4): a[:56,i::4] = b>>(6-2*i)&3
    g = float(ground(x,y,ph))
    if z > g+.3 and g > VOID:                               # in the air: its shadow on the floor shows where it will land
        sxx, syy = cam.project((x,y,g)); yy,xx = np.mgrid[0:56,0:128]; m = ((xx+.5-sxx)/3)**2+((yy+.5-syy)/1.4)**2 < 1; a[:56][m] = B
    bx, by = cam.project(p); cx, cy = int(np.floor(bx))-3, int(np.floor(by))-2; m = ball_mask(TAB,cam,p,ph)
    full = ball_mask(TAB,cam,p,ph,False)
    for r,row in enumerate(('.BBBBB.','BYYYYRB','BYYYRRB','BYRRRRB','.BBBBB.')):
        for k,ch in enumerate(row):
            Y_, X = cy+r, cx+k
            if ch != '.' and 0<=Y_<56 and 0<=X<128 and (m[Y_,X] or not full[Y_,X] and m[min(max(Y_,cy+1),55,cy+3) if cy+1<56 else 55, min(max(X,cx+1),cx+5,127)]): a[Y_,X] = 'GYBR'.index(ch)
    a[56:] = B; text(a,'1.THE STEPS',2,58,Y); s = max(0,30-t/25); text(a,f'{int(s):02}.{int(s*10)%10}',54,58,G if s>10 else R); a[59:62,76:110] = R; a[59:62,76:76+int(34*n/NCAM)] = G
    for k in range(left): a[59:62,115+k*4:118+k*4] = Y
    if msg: w = len(msg)*4+3; x0 = 64-w//2; a[2:11,x0:x0+w] = B; text(a,msg,x0+2,4,Y)
    return a
if __name__ == '__main__':
    f1, l1 = play(16.,5,2.,0); f2, l2 = play(9.,0,0.,0); print(f1.state,len(l1),f2.state,len(l2)); fr = []
    for k,l in enumerate(l1): fr.append(frame(*l,k,'',2))
    fr += [frame(*l1[-1],len(l1),'OVER THE EDGE',2)]*30
    n2 = len(fr)
    for k,l in enumerate(l2): fr.append(frame(*l,k,'',1))
    fr += [frame(*l2[-1],len(l2),'HOME',1)]*50
    def P(a,k): im = Image.fromarray(a.repeat(3*k,0).repeat(2*k,1),'P'); im.putpalette(PAL.ravel().tolist()); return im
    ims = [P(a,2) for a in fr]; ims[0].save('concept/play.gif',save_all=True,append_images=ims[1:],duration=40,loop=0,optimize=False)
    L = len(l2); pick = [n2+int(L*q) for q in (.02,.2,.4,.52,.68,.86)] if len(sys.argv)<2 else [int(q) for q in sys.argv[1:]]; S = Image.new('RGB',(3*396+12,2*300+12))
    for n,k in enumerate(pick): S.paste(pil(fr[min(k,len(fr)-1)]).resize((384,288),0),(12+n%3*396,12+n//3*300))
    S.save('concept/course.png')
    pk = list(range(4,len(fr)-40,len(fr)//24)); S = Image.new('RGB',(6*260,4*196))
    for n,k in enumerate(pk[:24]): S.paste(pil(fr[k]),(n%6*260,n//6*196))
    S.save('build/strip.png')
