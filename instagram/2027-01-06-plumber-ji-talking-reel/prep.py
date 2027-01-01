# Order: prep.py, mix.py, hfreel.py, audit_reel.py
import numpy as np,cv2,subprocess
from PIL import Image
from rembg import remove,new_session
W,H,F=1080,1920,24; V='-r 24 -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p'
sm=lambda z:(lambda c:c*c*(3-2*c))(min(max(z,0),1))
def rd(f):
    c=cv2.VideoCapture(f); o=[]
    while True:
        k,g=c.read()
        if not k: return o
        o.append(g)
up=lambda f:cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4)
c1,c2,c3,c4=[rd(f'clip{i}.mp4') for i in (1,2,3,4)]
# clip 2: clear the stray sparkles Flow scattered; Flow's own mark (600,1160) is never touched
mk=slice(1160-40,1160+40),slice(600-40,600+40); n=0
for i,f in enumerate(c2):
    if i<50: continue
    keep=f[mk].copy(); m=np.zeros(f.shape[:2],np.uint8)
    for x,y,r in ((566,854,36),(622,716,38),(662,912,34)):
        roi=f[y-r:y+r,x-r:x+r].astype(int); lo=roi.min(2); base=np.median(lo); m[y-r:y+r,x-r:x+r]|=((lo>base+45)&(lo>120)).astype(np.uint8)
    if m.any(): c2[i]=cv2.inpaint(f,cv2.dilate(m,np.ones((7,7),np.uint8)),4,cv2.INPAINT_TELEA); n+=1
    c2[i][mk]=keep
print('sparkle frames cleaned',n)
cut=lambda c,a,b:[c[min(i,len(c)-1)] for i in range(round(a*F),round(b*F))]
# phone close-up: she breathes, the mark's box stays still
s=np.array(Image.open('tara-closeup.png').convert('RGB').resize((W,H),Image.LANCZOS))[:,:,::-1].copy()
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.sqrt(np.maximum(abs(xx-896)-60,0)**2+np.maximum(abs(yy-1739)-60,0)**2); w=np.clip(d/300,0,1)*np.clip((yy-350)/300,0,1)*np.clip((1000-xx)/200,0,1)
close=[]
for i in range(60):
    t=i/F; dy=5*np.sin(2*np.pi*t/2.6); g=cv2.remap(s,xx,yy+w*np.float32(dy),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); g[1679:1799,836:956]=s[1679:1799,836:956]; close.append(g)
S=[('ask',c1,.5,2.5,0),('panic',c1,3.0,3.2,0),('tap',c2,.5,2.75,.4),('balcony',c3,.7,2.4,.45),('close',close,0,.75,.4),('tara',c4,1.0,2.5,.25)]
prev=None
for k,c,a,L,D in S:
    # clip 2 holds its last clean frame before a new sparkle lands beside the mark
    src=cut(c,a,a+L+.6) if k!='tap' else (lambda q:q+[q[-1]]*40)(cut(c,a,3.0))
    fr=[f if f.shape[0]==H else up(f) for f in src]; n=round(L*F); m=round(D*F)
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - {V} t-{k}.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(n+1):
        f=fr[min(i,len(fr)-1)]
        if prev is not None and i<m: q=sm((i+1)/(m+1)); f=cv2.addWeighted(f,q,prev[min(i,len(prev)-1)],1-q,0)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); prev=fr[n:] or [fr[-1]]; cv2.imwrite(f'img-{k}.jpg',fr[0]); print(k,n,'tail',len(prev))
cv2.imwrite('end-from.png',prev[min(3,len(prev)-1)])
# end card
Image.open('end-empty.png').convert('RGB').save('end-photo.png'); L=Image.open('end-lean-src.png').convert('RGB'); L.save('end-photo-lean.png')
ck=[Image.open(f).convert('RGB') for f in ('end-photo.png','end-photo-lean.png')]; print('room drift',np.abs(np.array(ck[0]).astype(int)-np.array(ck[1]))[:, 450:].mean())
