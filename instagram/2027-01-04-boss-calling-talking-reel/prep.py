# Trim the clips, animate the night still, and lower the flatmate in the share corner so her bubble clears the button.
# Order: prep.py, endcard_corner.py (base and lean), mix.py, hfreel.py, audit_reel.py
import numpy as np,cv2,subprocess
from PIL import Image
from rembg import remove,new_session
CUT={'close':(.75,3.2),'vanish':(.60,2.8),'sofa':(.60,4.15)}
for k,(a,d) in CUT.items():
    subprocess.run(f'ffmpeg -y -v error -ss {a} -i {k}.mp4 -t {d} -vf scale=1080:1920:flags=lanczos,setsar=1 -an -r 24 -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p t-{k}.mp4'.split(),check=True)
    subprocess.run(f'ffmpeg -y -v error -ss {a} -i {k}.mp4 -t {d} -vn -ac 1 -ar 44100 a-{k}.wav'.split(),check=True)
# share corner
b=np.array(Image.open('tara-endcard.jpg')).astype(int); l=np.array(Image.open('tara-endcard-lean.jpg')).astype(int)
d=cv2.GaussianBlur(np.abs(l-b).max(2).astype('uint8'),(5,5),0); m=(d>26).astype('uint8'); m[:,400:]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((17,17),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m); m=(lab==1+st[1:,4].argmax()).astype('uint8')
c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=cv2.drawContours(np.zeros_like(m),c,-1,1,-1)
PAD=lambda a:np.pad(a,((0,0),(4,4),(0,0)),'edge')  # fill the 4 px side slivers
S=93; M=np.float32([[1,0,0],[0,1,S]]); a=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),(3,3),0)
a2=cv2.warpAffine(a,M,(768,1376))[:,:,None]; l2=cv2.warpAffine(l.astype(np.float32),M,(768,1376),borderMode=cv2.BORDER_REPLICATE)
Image.fromarray(PAD(np.clip(l2*a2+b*(1-a2),0,255).astype('uint8'))).save('end-photo-lean.png'); Image.fromarray(PAD(b.astype('uint8'))).save('end-photo.png')
# night shot: message buzz, screen glow, one breath in, one long sigh
W,H,F,D=1080,1920,24,2.8
im=np.array(Image.open('tara-night-laptop.jpg').resize((W,H),Image.LANCZOS))
fg=(np.array(remove(Image.fromarray(im),session=new_session('isnet-anime'),only_mask=True))>128).astype('uint8')
fg[:, :560]=0; n,lab,st,_=cv2.connectedComponentsWithStats(fg); fg=(lab==1+st[1:,4].argmax()).astype('uint8'); print('figure',st[1+st[1:,4].argmax()])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
k=cv2.GaussianBlur(cv2.dilate(fg,np.ones((9,9),np.uint8)).astype(np.float32),(15,15),0)
r=np.clip((1335-yy)/(1335-1190),0,1); w=k*r*r*(3-2*r); w[1640:1850,800:1040]=0
glow=np.exp(-(((xx-755)/230)**2+((yy-1130)/250)**2)); glow[1640:1850,800:1040]=0; g=glow[:,:,None]*np.float32([150,195,255])
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p t-night.mp4'.split(),stdin=subprocess.PIPE)
sm=lambda z:(lambda c:c*c*(3-2*c))(min(max(z,0),1))
for i in range(round(D*F)):
    t=i/F; q=sm((t-.95)/.5)-1.3*sm((t-1.5)/.95)+.3*sm((t-2.45)/.45)
    dy=11*q; dx=1.6*np.sin(2*np.pi*11*t)*(1 if .1<t<.45 else 0)
    f=cv2.remap(im,xx+w*np.float32(dx),yy+w*np.float32(dy),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    A=.02 if t<.1 else .02+.17*min((t-.1)/.12,1)*(.6+.4*np.exp(-max(t-.4,0)/.7))
    f=np.clip(f+(255-f)*(g/255)*A,0,255).astype('uint8'); assert np.array_equal(f[1660:1840,820:1020],im[1660:1840,820:1020])
    p.stdin.write(f.tobytes())
    if i in (0,int(1.45*F),int(2.4*F)): Image.fromarray(f).resize((540,960)).save(f'/home/claude/n{i}.jpg')
p.stdin.close();p.wait()
