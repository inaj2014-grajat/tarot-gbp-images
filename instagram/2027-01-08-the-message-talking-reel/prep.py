import cv2,numpy as np,subprocess
from PIL import Image
W,H,F,DY=1080,1920,24,130
def rd(f):
    c=cv2.VideoCapture(f);o=[]
    while True:
        k,g=c.read()
        if not k:return o
        o.append(g)
ask,nice,fear,twist=[rd(f+'.mp4') for f in('ask','nice','fear','twist')]
# remove the tear drop Flow drew on Tara's cheek in shot 3
X0,X1,Y0,Y1=199,233,447,489
for i,g in enumerate(fear):
    r=g[Y0:Y1,X0:X1].astype(int); bg=cv2.medianBlur(g[Y0-20:Y1+20,X0-20:X1+20],31)[20:-20,20:-20].astype(int)
    m=(np.abs(r-bg).max(2)>9).astype('uint8')
    if i<24: m[:]=0
    m=cv2.dilate(m,np.ones((5,5),'uint8')); full=np.zeros(g.shape[:2],'uint8'); full[Y0:Y1,X0:X1]=m*255
    if m.any(): fear[i]=cv2.inpaint(g,full,5,cv2.INPAINT_TELEA)
# Flow scatters stray sparkles on the empty table in shot 3; restore clean table there, never touching Flow's own mark
ys,xs=np.mgrid[0:1280,0:720]; w=np.clip(1.6-np.hypot((xs-275)/55,(ys-1159)/42),0,1)[...,None]; clean=np.median(np.stack(fear[:30:3]),0)
fear=[(g*(1-w)+clean*w).round().astype('uint8') for g in fear]
def up(g):
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4)          # slide the scene down so bubbles clear the hair
    return np.vstack([cv2.flip(g[:DY],0),g[:H-DY]])
def seg(fr,a,b,sp=1):
    n=round((b-a)/sp*F); return [up(fr[min(int(round((a+i*sp/F)*F)),len(fr)-1)]) for i in range(n)]
DI=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); GX,GY=np.meshgrid(np.arange(W,dtype='float32'),np.arange(H,dtype='float32'))
def join(a,b,m):                                                       # m in-between frames that move from a's last pose to b's first, no double faces
    A,B=a[-1],b[0]; ga,gb=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in(A,B)]; fab,fba=DI.calc(ga,gb,None),DI.calc(gb,ga,None); k=[]
    for i in range(m):
        z=(i+1)/(m+1); z=z*z*(3-2*z); p=cv2.remap(A,GX+z*fba[...,0],GY+z*fba[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=cv2.remap(B,GX+(1-z)*fab[...,0],GY+(1-z)*fab[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); f=cv2.addWeighted(p,1-z,q,z,0); c=cv2.addWeighted(A,1-z,B,z,0); v=np.clip((GY-960)/80,0,1)[...,None]; k.append((f*(1-v)+c*v).round().astype('uint8'))
    return a+k+b
sm=lambda z:z*z*(3-2*z)
S={'ask':seg(ask,.5,4.0),
 'nice':join(seg(nice,.15,1.4),seg(nice,2.58,4.0),5),
 'fear':seg(fear,.15,1.2)+seg(fear,1.2,2.45,1.4)+seg(fear,2.45,4.0),
 'twist':join(seg(twist,4.25,5.52),seg(twist,.3,6.0),6)}
LEN=dict(ask=3.2,nice=2.8,fear=3.4,twist=4.95); DIS=dict(nice=6,fear=6,twist=7); prev=None
for k,fr in S.items():
    n=round(LEN[k]*F); m=DIS.get(k,0); print(k,len(fr),n)
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p t-{k}.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(n+1):
        f=fr[min(i,len(fr)-1)]
        if prev and i<m: a=sm((i+1)/(m+1)); f=cv2.addWeighted(f,a,prev[min(i,len(prev)-1)],1-a,0)
        if i==(0 if k=='ask' else m): cv2.imwrite(f'still-{k}.jpg',f)
        p.stdin.write(f.tobytes())
    p.stdin.close();p.wait(); prev=[fr[min(n+i,len(fr)-1)] for i in range(12)]
cv2.imwrite('end-from.png',prev[2])
for a,b in(('base','end-photo'),('lean','end-photo-lean')):
    im=Image.open(a+'.png').convert('RGB'); print(a,im.size); Image.fromarray(np.pad(np.array(im),((0,0),(4,4),(0,0)),'edge')).save(b+'.png')
