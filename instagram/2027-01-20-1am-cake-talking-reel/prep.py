"""Shot videos for "1 AM cake": trims, stray sparkles removed, soft dissolves. Flow's own mark is never touched."""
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
    if not dy: return g
    X=np.arange(W); return np.vstack([np.stack([g[6][np.clip((X-1.62*k).round().astype(int),0,W-1)] for k in range(dy+6,0,-1)]),g[6:H-dy]])   # wall and door lines run on upwards at their own slant
def smell():
    """Starts after both her eyes close for a moment. Flow scattered sparkles over the door: each frame is compared with its neighbours lined up on the door
    (the camera creeps in), and only the sparkles are repainted. Flow's own mark, and everything else, stays as it is in the clip."""
    s=rd('smell')[16:80]; X0=530; yc,xc=np.mgrid[0:1280,0:720-X0].astype('float32'); xc+=X0
    star=(np.abs(xc-600)/27)**.62+(np.abs(yc-1160)/27)**.62<1                         # Flow's mark
    near=np.hypot(xc-600,yc-1160)<34
    g=[cv2.cvtColor(f[:,X0:],cv2.COLOR_BGR2GRAY).astype('float32') for f in s]; em=np.zeros((1280,720-X0),'uint8'); em[:,40:]=255; em[960:]=0
    out=[]; W0=np.eye(2,3,dtype='float32')
    for i,f in enumerate(s):
        al=[]; 
        for j in range(i%3,len(s),3):
            if j==i: continue
            _,M=cv2.findTransformECC(g[i],g[j],W0.copy(),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,40,1e-4),em,5)
            q=s[j][:,X0:].astype('float32'); q[near]=np.nan
            al.append(cv2.warpAffine(q,M,(720-X0,1280),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(np.nan,)*3))
        with np.errstate(all='ignore'):
            import warnings; warnings.simplefilter('ignore'); med=np.nanmedian(np.stack(al),0)
        c=f[:,X0:].astype('float32'); med=np.where(np.isnan(med),c,med)
        d=(c-med); w=(d[...,0]>7)&(d.sum(2)>24)                                       # paler than its surroundings should be: blue rises most
        w=cv2.morphologyEx(w.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3),'uint8')); w[300:900,:75]=0; w[:,:8]=0      # not her hair
        w=cv2.dilate(w,cv2.getStructuringElement(2,(13,13))); w[star]=0; k=cv2.GaussianBlur(w*255,(5,5),0).astype('float32')/255; k[star]=0; k=k[...,None]
        r=f.copy(); r[:,X0:]=(c*(1-k)+med*k).round().astype('uint8'); out.append(r)
    return out
def candle(): return pick(rd('candle'),.38,4.02)
def boxes(): return pick(rd('boxes'),0,3.9)
def job(): return pick(rd('job'),.2,4.4)
LEN=dict(smell=2.35,candle=3.6,boxes=3.15,job=3.95); DIS=dict(candle=6,boxes=6,job=9); SH=dict(smell=110,candle=0,boxes=0,job=0); prev=None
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
