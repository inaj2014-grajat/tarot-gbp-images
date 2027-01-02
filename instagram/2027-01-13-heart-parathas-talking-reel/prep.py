"""Shot videos for "The heart parathas": trims, Flow's stray sparkles and ghost hand removed, free smile-to-sad phone shot, soft dissolves. Flow's own mark is never touched."""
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
def joke():
    j=rd('joke'); return j[:3]+tween(j[2],j[14],5)+j[14:]                 # Meera's blink on the first frames is bridged
def bluff():
    b=rd('bluff'); med=np.median(np.stack(b[::4]),0).astype('uint8')
    a=np.maximum(ss((yy-935)/40),ss((xx-598)/22)*ss((740-yy)/20))          # nothing moves here except sparkles: cabinets, legs, wall on the right
    a*=1-ss((1.25-np.hypot((xx-600)/42,(yy-1160)/42))/.25)*1.0           # Flow's own mark stays as it is in the clip
    a=a[...,None]; o=[(g*(1-a)+med*a).round().astype('uint8') for g in b]
    h=(ss((1-np.abs(xx-232)/108)/.2)*ss((yy-668)/14)*ss((752-yy)/8))[...,None]   # a third hand grew above the tiffin in frames 60 to 80
    for i in range(59,82): z=(i-58)/24; c=o[58]*(1-z)+o[82]*z; o[i]=(o[i]*(1-h)+c*h).round().astype('uint8')
    return pick(o,.35,2.2)+pick(o,2.2,2.9,1.4)+pick(o,2.9,5)
def truth():
    t=rd('truth'); return pick(t,.3,1.85)+pick(t,1.85,3.2,1.4)+pick(t,3.2,5)
def phone():
    def st(f): g=cv2.imread(f+'.png'); g=cv2.resize(g,(round(g.shape[1]*H/g.shape[0]),H),interpolation=cv2.INTER_LANCZOS4); p=W-g.shape[1]; return np.pad(g,((0,0),(p//2,p-p//2),(0,0)),'edge')
    A,B=st('smile'),st('sad'); Y,X=np.mgrid[0:H,0:W].astype('float32')
    f=(ss((1-np.hypot((X-522)/175,(Y-820)/235))/.25))[...,None]; B=(A*(1-f)+B*f).round().astype('uint8')     # only the face changes
    mid=tween(A,B,11); body=ss((1500-Y)/330)*ss((Y-400)/80)*ss((1-np.abs(X-545)/390)/.25); o=[]
    for i in range(110):
        t=i/F; g=A if t<1.4 else mid[int((t-1.4)*F)] if t<1.4+11/F else B
        l=np.interp(t,[0,.7,1.35,1.75,2.3,3.1,4.5],[0,5,1,7,-4,-5,-3])          # breathes in on the news, then sinks
        o.append(cv2.remap(g,X,Y+np.float32(l)*body,cv2.INTER_CUBIC,borderMode=1))
    return o
LEN=dict(joke=2.85,bluff=4.0,phone=3.25,truth=4.05); DIS=dict(bluff=6,phone=9,truth=11); SH=dict(joke=DY,bluff=0,phone=DY,truth=DY); prev=None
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
# Meera's cutout for the end card: a low threshold, because her rust kurta is close to the wood behind it
e,l=[cv2.imread(f).astype(int) for f in('end-base.png','end-lean.png')]; d=cv2.GaussianBlur(np.abs(l-e).max(2).astype('uint8'),(5,5),0); m=(d>11).astype('uint8'); m[:,760:]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(25,25))); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),'uint8')); n,L,st,_=cv2.connectedComponentsWithStats(m); m=(L==1+int(np.argmax(st[1:,4]))).astype('uint8')
inv,I,s2,_=cv2.connectedComponentsWithStats(1-m)
for q in range(1,inv):
    if s2[q,4]<2500: m[I==q]=1
cv2.fillPoly(m,[np.array([(0,940),(172,940),(172,1215),(150,1225),(118,1219),(60,1183),(0,1165)])],0)  # the plant stays in the room; only Meera moves
m[1480:1590,402:]=0  # a crumb of counter beside the braid
cv2.imwrite('who-mask.png',cv2.GaussianBlur(m*255,(5,5),0))
