# Order: prep.py, endcard_corner.py (base, lean), mix.py, hfreel.py, audit_reel.py
import numpy as np,cv2,subprocess
from PIL import Image
from rembg import remove,new_session
sh=lambda c:subprocess.run(c,shell=True,check=True)
W,H,F=1080,1920,24; V='-r 24 -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p'; S='scale=1080:1920:flags=lanczos,setsar=1'
sh(f'ffmpeg -y -v error -ss 0.8 -i hook.mp4 -t 2.75 -vf {S} -an {V} r-hook.mp4')
# kitchen: only the silent pause after her laugh (3.0-4.1 s) runs slightly faster; 0.4 s extra at the end for the dissolve
sh(f'ffmpeg -y -v error -i kitchen.mp4 -filter_complex "[0:v]trim=0.25:3,setpts=PTS-STARTPTS[a];[0:v]trim=3:4.1,setpts=(PTS-STARTPTS)/1.375[b];[0:v]trim=4.1:5.9,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3,fps=24,{S}[v];[0:a]atrim=0.05:3,asetpts=PTS-STARTPTS[d];[0:a]atrim=3:4.1,asetpts=PTS-STARTPTS,atempo=1.375[e];[0:a]atrim=4.1:6,asetpts=PTS-STARTPTS[f];[d][e][f]concat=n=3:v=0:a=1[s]" -map "[v]" {V} r-kitchen.mp4 -map "[s]" -ac 1 -ar 44100 a-kitchen.wav')
for k in ('hook','reveal'): sh(f'ffmpeg -y -v error -i {k}.mp4 -vn -ac 1 -ar 44100 a-{k}.wav')
# reveal: clear the stray sparkles Flow scattered around; Flow's own mark keeps its box untouched
c=cv2.VideoCapture('reveal.mp4'); fr=[]
while True:
    ok,f=c.read()
    if not ok: break
    fr.append(f)
fr=np.stack(fr); y0=1000; low=fr[:,y0:]; med=np.median(low,0).astype(np.uint8); keep=np.zeros(med.shape[:2],bool); gy,gx=np.mgrid[y0:1280,0:720]; keep[(abs(gx-600)+abs(gy-1160))<=28]=True
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 24 -i - -vf {S} {V} r-reveal.mp4'.split(),stdin=subprocess.PIPE); n=0
for i in range(7,7+round(4.2*24)):
    f=fr[min(i,len(fr)-1)].copy(); L=f[y0:]; d=(L.astype(int)-med).min(2); m=(d>14).astype(np.uint8); m[keep]=0; m[:1075-y0,290:400]=0   # her moving elbow is not a speck
    k,lab,st,_=cv2.connectedComponentsWithStats(m); g=np.zeros_like(m)
    for j in range(1,k):
        if 6<st[j,4]<2600 and st[j,2]<75 and st[j,3]<75: g[lab==j]=1
    g=cv2.dilate(g,np.ones((9,9),np.uint8)); g[keep]=0; n+=g.any(); a=cv2.GaussianBlur(g.astype(np.float32),(7,7),0); a[keep]=0; a=a[:,:,None]
    f[y0:]=(L*(1-a)+med*a).astype(np.uint8); p.stdin.write(f.tobytes())
p.stdin.close();p.wait(); print('frames cleaned',n)
# end card: fill the 4 px side slivers
for a,b in (('plumber-endcard','end-photo'),('plumber-endcard-lean','end-photo-lean')): Image.fromarray(np.pad(np.array(Image.open(a+'.jpg')),((0,0),(4,4),(0,0)),'edge')).save(b+'.png')
# end card: whole-person mask, because her black hair disappears against the dark wall
L=Image.open('end-photo-lean.png').convert('RGB'); L=L.resize((round(L.width*1920/L.height),1920)); cv=Image.new('RGB',(W,H)); cv.paste(L,((W-L.width)//2,50))
wm=(np.array(remove(cv,session=new_session('isnet-anime'),only_mask=True))).astype(np.uint8); b=(wm>128).astype(np.uint8); b[:,600:]=0; b[1390:]=0   # hair only; the picture comparison handles the rest
k,lab,st,_=cv2.connectedComponentsWithStats(b); j=1+st[1:,4].argmax(); print('flatmate',st[j]); wm[cv2.dilate((lab==j).astype(np.uint8),np.ones((5,5),np.uint8))==0]=0; Image.fromarray(wm).save('who-mask.png')
# night: chime, screen glow, one breath and a long sigh, two drips
D=3.2; im=np.array(Image.open('plumber-kitchen-alone.jpg').resize((W,H),Image.LANCZOS))
fg=(np.array(remove(Image.fromarray(im),session=new_session('isnet-anime'),only_mask=True))>128).astype('uint8'); fg[:,560:]=0
k,lab,st,_=cv2.connectedComponentsWithStats(fg); fg=(lab==1+st[1:,4].argmax()).astype('uint8'); print('figure',st[1+st[1:,4].argmax()])
dm=np.zeros((H,W),np.uint8); dm[1532:1618,905:950]=1; bright=(im.max(2)>95).astype(np.uint8)*dm; bright=cv2.dilate(bright,np.ones((9,9),np.uint8)); im=cv2.inpaint(im,bright,5,cv2.INPAINT_TELEA)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); kk=cv2.GaussianBlur(cv2.dilate(fg,np.ones((9,9),np.uint8)).astype(np.float32),(15,15),0)
r=np.clip((1400-yy)/(1400-1230),0,1); w=kk*r*r*(3-2*r)
glow=np.exp(-(((xx-300)/230)**2+((yy-1130)/250)**2))+.6*np.exp(-(((xx-420)/150)**2+((yy-1370)/150)**2)); glow[1640:1860,790:1050]=0; g=np.clip(glow,0,1)[:,:,None]*np.float32([150,195,255])
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - {V} r-night.mp4'.split(),stdin=subprocess.PIPE); sm=lambda z:(lambda c:c*c*(3-2*c))(min(max(z,0),1))
for i in range(round(D*F)):
    t=i/F; q=sm((t-.9)/.5)-1.3*sm((t-1.45)/.9)+.3*sm((t-2.35)/.35); f=cv2.remap(im,xx,yy+w*np.float32(11*q),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    A=.02 if t<.35 else .02+.17*min((t-.35)/.12,1)*(.6+.4*np.exp(-max(t-.65,0)/.7)); f=np.clip(f+(255-f)*(g/255)*A,0,255).astype('uint8')
    for t0 in (.55,1.95):
        u=t-t0
        if -.35<u<.17:
            y=1528 if u<0 else 1528+int(3000*u*u); s=1 if u>=0 else (u+.35)/.35
            if y<1612: cv2.ellipse(f,(927,y),(max(2,int(6*s)),max(2,int(10*s))),0,0,360,(168,196,206),-1,cv2.LINE_AA)
    assert np.array_equal(f[1660:1840,820:1020],im[1660:1840,820:1020]); p.stdin.write(f.tobytes())
p.stdin.close();p.wait()

# soft cuts: the first moments of each shot dissolve out of the running end of the shot before it
LEN={'hook':2.45,'reveal':3.7,'night':2.75,'kitchen':4.9}; DIS={'reveal':.25,'night':.5,'kitchen':.4,'end':.4}
def rd(f):
    c=cv2.VideoCapture(f); o=[]
    while True:
        k,g=c.read()
        if not k: return o
        o.append(g)
prev=None
for k in LEN:
    fr=rd(f'r-{k}.mp4'); n=round(LEN[k]*F)
    p=subprocess.Popen(f't-{k}.mp4'.join([f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - {V} ','']).split(),stdin=subprocess.PIPE)
    m=round(DIS.get(k,0)*F)
    for i in range(n+1):
        f=fr[min(i,len(fr)-1)]
        if prev and i<m: a=sm((i+1)/(m+1)); f=cv2.addWeighted(f,a,prev[min(i,len(prev)-1)],1-a,0)
        p.stdin.write(f.tobytes())
    p.stdin.close();p.wait(); prev=fr[n:]; print(k,'tail frames',len(prev))
cv2.imwrite('end-from.png',prev[min(3,len(prev)-1)])
