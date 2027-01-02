"""Shot videos for "The wedding invite": trims, one stray sparkle removed, soft dissolves. Flow's own mark is never touched."""
import cv2, numpy as np, subprocess, gc
W,H,F,DY=1080,1920,24,130
def rd(f):
    c=cv2.VideoCapture(f+'.mp4');o=[]
    while True:
        k,g=c.read()
        if not k:return o
        o.append(g)
ss=lambda z:(lambda c:c*c*(3-2*c))(np.clip(z,0,1)); yy,xx=np.mgrid[0:1280,0:720].astype('float32')
DI=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def tween(A,B,m):
    h,w=A.shape[:2]; GX,GY=np.meshgrid(np.arange(w,dtype='float32'),np.arange(h,dtype='float32')); ga,gb=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in(A,B)]; fab,fba=DI.calc(ga,gb,None),DI.calc(gb,ga,None); k=[]
    for i in range(m):
        z=float(ss((i+1)/(m+1))); p=cv2.remap(A,GX+z*fba[...,0],GY+z*fba[...,1],1,borderMode=1); q=cv2.remap(B,GX+(1-z)*fab[...,0],GY+(1-z)*fab[...,1],1,borderMode=1); k.append(cv2.addWeighted(p,1-z,q,z,0))
    return k
pick=lambda fr,a,b,sp=1:[fr[min(int(round((a+i*sp/F)*F)),len(fr)-1)] for i in range(round((b-a)/sp*F))]
def up(g,dy):
    if g.shape[0]!=H: g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4)
    return np.vstack([cv2.flip(g[:dy],0),g[:H-dy]]) if dy else g
def who(): return pick(rd('who'),.04,2.9)
def eat(): return pick(rd('eat'),.45,5)
def bride():
    b=rd('bride'); k=(ss((1-np.hypot(xx-273,yy-1098)/46)/.35))[...,None]      # a sparkle blinks on Tara's kurta from 1.6 to 2.8 s
    for i in range(37,69): z=(i-36)/33; c=b[36]*(1-z)+b[69]*z; b[i]=(b[i]*(1-k)+c*k).round().astype('uint8')
    return pick(b,.45,5)
def phone(): return pick(rd('phone'),.32,4.58)                              # her mouth opens again after this, with no words
LEN=dict(who=2.4,eat=4.0,bride=4.3,phone=4.3); DIS=dict(eat=6,bride=6,phone=7); SH=dict(who=DY,eat=0,bride=0,phone=DY); prev=None
for k in LEN:
    fr=globals()[k](); n=round(LEN[k]*F); m=DIS.get(k,0); print(k,len(fr),n)
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p t-{k}.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(n+1):
        f=up(fr[min(i,len(fr)-1)],SH[k])
        if prev and i<m: a=float(ss((i+1)/(m+1))); f=cv2.addWeighted(f,a,prev[min(i,len(prev)-1)],1-a,0)
        if i==m: cv2.imwrite(f'still-{k}.jpg',f)
        p.stdin.write(f.tobytes())
    p.stdin.close();p.wait(); prev=[up(fr[min(n+i,len(fr)-1)],SH[k]) for i in range(12)]; del fr; gc.collect()
cv2.imwrite('end-from.png',prev[2])
for a,b in(('base','end-photo'),('lean','end-photo-lean')):
    im=cv2.imread(a+'.png'); cv2.imwrite(b+'.png',np.pad(im,((0,0),(4,4),(0,0)),'edge'))
for a,b in(('end-photo','end-base'),('end-photo-lean','end-lean')):  # full-size end card pictures, placed like the ".ph" rule in shots.json (top 96, height 1936)
    im=cv2.imread(a+'.png'); im=cv2.resize(im,(round(im.shape[1]*1936/im.shape[0]),1936),interpolation=cv2.INTER_LANCZOS4); x=(im.shape[1]-1080)//2; c=np.zeros((1920,1080,3),'uint8'); c[96:]=im[:1824,x:x+1080]; cv2.imwrite(b+'.png',c)
# Meera's cutout for the end card comes from end.py's mask
m=cv2.imread('end-mask.png',0); m=np.pad(m,((0,0),(4,4)),'edge'); m=cv2.resize(m,(round(m.shape[1]*1936/m.shape[0]),1936),interpolation=cv2.INTER_CUBIC); x=(m.shape[1]-1080)//2; c=np.zeros((1920,1080),'uint8'); c[96:]=m[:1824,x:x+1080]; cv2.imwrite('who-mask.png',c)
