import cv2,numpy as np,subprocess
from PIL import Image
W,H,F=1080,1920,24
def rd(f):
    c=cv2.VideoCapture(f);o=[]
    while True:
        k,g=c.read()
        if not k:return o
        o.append(g)
offer,ask,trip,cat=[rd(f+'.mp4') for f in('clip1-offer','clip2-ask','clip3-trip','clip4-sure')]
up=lambda g:cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4)
idx={'offer':[.15+i/F for i in range(200)],'trip':[.7+i/F for i in range(200)],'cat':[.5+i/F for i in range(200)]}
def askt(t): return .6+t if t<1.65 else (2.25+(t-1.65)*1.35 if t<1.65+.7/1.35 else 2.95+t-1.65-.7/1.35)
idx['ask']=[askt(i/F) for i in range(200)]
LEN=[('offer',offer,3.0),('ask',ask,3.2),('trip',trip,2.4),('cat',cat,5.2)]; DIS={'ask':.45,'trip':.25,'cat':.45}
sm=lambda z:z*z*(3-2*z); prev=None
for k,fr,d in LEN:
    n=round(d*F); g=lambda i:fr[min(int(round(idx[k][i]*F)),len(fr)-1)]
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p t-{k}.mp4'.split(),stdin=subprocess.PIPE); m=round(DIS.get(k,0)*F)
    for i in range(n+1):
        f=up(g(i))
        if prev and i<m: a=sm((i+1)/(m+1)); f=cv2.addWeighted(f,a,prev[min(i,len(prev)-1)],1-a,0)
        if i==0 or (k!='offer' and i==m): cv2.imwrite(f'still-{k}.jpg',f)
        p.stdin.write(f.tobytes())
    p.stdin.close();p.wait(); prev=[up(g(n+i)) for i in range(12)]
cv2.imwrite('end-from.png',prev[2])
for a,b in(('end-base-src','end-photo'),('end-lean-src','end-photo-lean')):
    im=Image.open(a+'.png').convert('RGB'); print(a,im.size); Image.fromarray(np.pad(np.array(im),((0,0),(4,4),(0,0)),'edge')).save(b+'.png')
