import numpy as np,cv2,subprocess
from PIL import Image
from rembg import remove,new_session
W,H,F,D=1080,1920,24,3.2
im=np.array(Image.open('mirror.jpg').resize((W,H),Image.LANCZOS)); s=new_session("isnet-anime")
m=(np.array(remove(Image.fromarray(im),session=s,only_mask=True))>128).astype('uint8'); n,l=cv2.connectedComponents(m)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); w=np.zeros((H,W),np.float32)
for c in range(1,n):
    ys,xs=np.where(l==c)
    if len(ys)<20000: continue
    print('fig',xs.min(),xs.max(),ys.min(),ys.max()); body=xs.mean()<560
    top,waist=(1480,1610) if body else (1460,1580)
    k=cv2.GaussianBlur(cv2.dilate((l==c).astype('uint8'),np.ones((13,13),np.uint8)).astype(np.float32),(31,31),0)
    r=np.clip((waist-yy)/(waist-top),0,1); w=np.maximum(w,k*r*r*(3-2*r))
w[1620:1850,800:1040]=0
glow=np.exp(-(((xx-790)/210)**2+((yy-1200)/260)**2)); glow[1620:1850,800:1040]=0
glow2=np.exp(-(((xx-500)/120)**2+((yy-1300)/170)**2))
g=np.clip(glow+.7*glow2,0,1)[:,:,None]*np.float32([150,195,255])
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p t-mirror.mp4'.split(),stdin=subprocess.PIPE)
for i in range(round(D*F)):
    t=i/F
    sm=lambda z:(lambda c:c*c*(3-2*c))(min(max(z,0),1)); b=sm((t-1.0)/.55)-1.25*sm((t-1.62)/1.05)+.25*sm((t-2.7)/.5)   # breath in, long breath out, shoulders sink a little lower than they started
    dy=11*b; dx=1.8*np.sin(2*np.pi*11*t)*(1 if .12<t<.5 else 0)   # buzz, then one slow sigh, both figures on the same clock
    f=cv2.remap(im,(xx+w*dx).astype(np.float32),(yy+w*dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a=0.02 if t<.12 else .02+.21*min((t-.12)/.12,1)*(0.62+.38*np.exp(-max(t-.4,0)/.7))   # screen wakes, face lights up, then settles
    f=np.clip(f+(255-f)*(g/255)*a,0,255).astype('uint8')
    assert np.array_equal(f[1640:1850,820:1040],im[1640:1850,820:1040]) or abs(f[1640:1850,820:1040].astype(int)-im[1640:1850,820:1040]).max()<1
    p.stdin.write(f.tobytes())
p.stdin.close();p.wait()
