"""Rainy night look for a Tara still (approved by Rajat, 2 Jan 2027; CONTENT_RULES.md section 25).
Run from this folder: python3 rain.py && python3 snd.py, then join v.mp4 and a.wav (README.md).
For a new still change: the picture path, panes and occ (glass and whatever stands in front of it, traced by hand),
T and cat (who breathes), pool and the ell() lights, wall, and the sweep times. Keep the Flow mark assert.
cv2.remap needs float32 maps: float64 maps silently scramble the picture."""
import pathlib
import numpy as np, cv2, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
R=str(pathlib.Path(__file__).resolve().parents[2])+'/'
W,H,FPS=1080,1920,24; BEF,AFT=3.0,8.0; XF=.5
im=Image.open(R+'instagram/2026-12-26-2am-replay-bubble-reel/tara-2am-window.jpg').convert('RGB')
sc=min(W/im.width,H/im.height); nw,nh=round(im.width*sc),round(im.height*sc); ox,oy=(W-nw)//2,(H-nh)//2
pic=np.array(im.resize((nw,nh),3)); pic=cv2.copyMakeBorder(pic,oy,H-nh-oy,ox,W-nw-ox,cv2.BORDER_REPLICATE).astype(np.float32)
S=lambda x,y:(x*sc+ox,y*sc+oy); C=lambda x,y:S(380+x/3,360+y/3)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def poly(ps,soft=1.0):
    m=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(m,[np.int32([(a*16,b*16) for a,b in p])],255,cv2.LINE_AA,4)
    return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft)
def ell(cx,cy,rx,ry,p=1.5):
    cx,cy=S(cx,cy); return np.exp(-(((xx-cx)/(rx*sc))**2+((yy-cy)/(ry*sc))**2)*p)
# ---- masks
panes=poly([[C(x,y) for x,y in q] for q in ([(277,233),(647,233),(649,1168),(279,1168)],[(697,236),(1041,236),(1035,1168),(697,1168)])],.7)
occ=poly([[C(x,y) for x,y in q] for q in (
 [(200,895),(250,903),(292,940),(318,1000),(325,1060),(321,1100),(325,1152),(303,1180),(200,1200)],
 [(903,822),(927,960),(917,1100),(885,1100),(882,960)],[(838,882),(877,960),(892,1100),(860,1100),(843,980)],
 [(788,948),(837,1000),(884,1100),(850,1100),(812,1030)],[(982,882),(980,950),(942,1100),(913,1100),(928,980)],
 [(1015,962),(992,1030),(952,1100),(922,1100),(948,1030)],[(812,1092),(995,1092),(980,1240),(830,1240)])],1)
glass=(panes*(1-np.clip(occ*1.3,0,1)))[...,None]
fx,fy=900,1745 # Flow mark: untouched box, effects ease off around it
d=np.sqrt(np.maximum(np.maximum(820-xx,xx-1040),0)**2+np.maximum(np.maximum(1640-yy,yy-1850),0)**2)
K=np.clip(d/260,0,1); K=(K*K*(3-2*K))[...,None]
# ---- breathing
T=poly([[S(x,y) for x,y in [(420,655),(470,665),(490,710),(484,765),(478,800),(490,830),(515,950),(510,1010),(330,1010),(322,900),(335,820),(352,780),(358,720),(380,675)]]],14)
ty,wy=S(0,800)[1],S(0,1000)[1]; rp=np.clip((wy-yy)/(wy-ty),0,1); T=T*rp*rp*(3-2*rp)
cx,cy=S(565,950); cat=np.clip(1-np.sqrt(((xx-cx)/95)**2+((yy-cy)/100)**2),0,1)**.8
def warp(f,t):
    dy=3.2*(1-np.cos(2*np.pi*t/3.2))/2*T+2.4*(1-np.cos(2*np.pi*(t/2.4+.3)))/2*cat
    return cv2.remap(f.astype(np.float32),xx,(yy+dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# ---- light
r=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H*.55)/(H*.62))**2); vig=(1-.2*np.clip((r-.55)/.45,0,1))[...,None]
before=pic*(1-(1-vig)*K)
warm=np.array([1.0,.84,.60],np.float32); cool=np.array([.66,.84,1.12],np.float32)
pool=np.clip(ell(60,900,330,330)+.9*ell(425,840,130,230)+.35*ell(560,950,110,110),0,1)[...,None]
grade=(cool*.86)*(1-pool)+1.0*pool
grade=grade*(1+warm*(.20*ell(60,880,300,300)+.30*ell(445,735,75,85)+.24*ell(420,900,110,170))[...,None])
lampdim=(1-.16*ell(20,880,80,90,1))[...,None]
grade*=lampdim*(1-.28*np.clip((r-.45)/.55,0,1))[...,None]
grade=1+(grade-1)*K
wall=poly([[S(x,y) for x,y in [(-10,-10),(780,-10),(780,760),(500,760),(480,670),(430,640),(360,690),(350,800),(200,720),(-10,730)]]],10)
wall=wall*(1-.8*panes)
FALL=np.clip((yy-120)/520,0,1)**1.2
def sweep(t):  # one car passes, 3.0-5.2 s
    u=(t-3.0)/2.2
    if not 0<u<1: return 0,0
    e=np.sin(np.pi*u)**1.3; x0=1150-1350*(u*u*(3-2*u)); q=(xx-x0)+.35*(yy-500)
    return e*(np.exp(-(q/260)**2)), e
# ---- rain
rng=np.random.default_rng(7); gx0,gy0=C(270,225); gx1,gy1=C(1045,1172); gh=gy1-gy0; gw=gx1-gx0
N=150; rx=rng.uniform(-60,gw+60,N); ry=rng.uniform(0,1,N); dep=rng.uniform(0,1,N)**1.5
run=[(rng.uniform(.03,.97),rng.uniform(0,5),rng.uniform(3.5,6.5),rng.uniform(0,6)) for _ in range(7)]
beads=[(gx0+rng.uniform(0,gw),gy0+rng.uniform(0,gh),rng.uniform(1.1,2.3)) for _ in range(110)]
bm=np.zeros((H,W),np.uint8)
for a,b,c in beads: cv2.circle(bm,(int(a*16),int(b*16)),int(c*16),255,-1,cv2.LINE_AA,4)
bm=bm.astype(np.float32)/255*0
city=cv2.GaussianBlur(pic,(0,0),1.6)
def rain(t,car):
    far=np.zeros((H,W),np.uint8); L=np.zeros((H,W),np.uint8)
    for i in range(N):
        ln=22+38*dep[i]; sp=620+760*dep[i]; y=(ry[i]*(gh+120)+sp*t)%(gh+120)-60; x=rx[i]-.13*y
        cv2.line(L,(int((gx0+x)*16),int((gy0+y)*16)),(int((gx0+x-.13*ln)*16),int((gy0+y+ln)*16)),int(70+120*dep[i]),1,cv2.LINE_AA,4)
    a=L.astype(np.float32)/255*.55+bm
    for x,o,per,ph in run:   # drops that run, pause and run again down the glass
        u=((t+o)%per)/per; u=u+.045*np.sin(2*np.pi*u*3); yb=gy0+u*gh*1.1; xb=gx0+x*gw
        M=np.zeros((H,W),np.uint8); pts=[(int((xb+2.5*np.sin(yy_/23+ph))*16),int(yy_*16)) for yy_ in np.linspace(yb-85,yb,12)]
        for j in range(11): cv2.line(M,pts[j],pts[j+1],int(15+85*j/10),2,cv2.LINE_AA,4)
        cv2.circle(M,pts[-1],int(1.9*16),150,-1,cv2.LINE_AA,4); a=np.maximum(a,M.astype(np.float32)/255*.75)
    col=np.array([150,178,208],np.float32)+car*np.array([70,45,0],np.float32)
    o=city*np.array([.95,1.12,1.3],np.float32)*1.15+np.array([3,7,13],np.float32)+car*np.array([16,13,8],np.float32)
    a=np.clip(a,0,.8)[...,None]; return o*(1-a)+col*a
G=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*3.2 for _ in range(14)]
def after(t,k):
    car,e=sweep(t); f=pic*grade; f=f*(1-glass)+rain(t,e*.8)*glass
    if e: f=f*(1+(.8*car*wall*FALL)[...,None]*np.array([1.05,.95,.78],np.float32)*K)+(5*car*wall*FALL)[...,None]*K
    f=warp(f,t); return np.clip(f+G[k%14]*K,0,255)
font=ImageFont.truetype(glob.glob(R+'ig-kit/fonts/**/Lato-Bold.ttf',recursive=True)[0],40)
def label(f,s,a):
    p=Image.fromarray(f.astype(np.uint8)); o=Image.new('RGBA',p.size); dr=ImageDraw.Draw(o); w=dr.textlength(s,font=font)
    dr.rounded_rectangle((70,290,70+w+56,364),37,fill=(248,240,222,int(235*a))); dr.text((98,302),s,font=font,fill=(50,32,20,int(255*a)))
    return np.array(Image.alpha_composite(p.convert('RGBA'),o).convert('RGB'))
if __name__=='__main__':
    bx=(slice(1640,1850),slice(820,1040)); src=pic[bx]
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
    for k in range(int((BEF+AFT)*FPS)):
        T0=k/FPS; t=T0-BEF; m=np.clip((t+XF/2)/XF,0,1); m=m*m*(3-2*m)
        f=warp(before,T0)*(1-m) if m<1 else 0
        if m>0: f=f+after(max(t,0) if t>=0 else t+0,k)*m
        assert np.abs(f[bx]-src).max()<.01,'Flow mark changed'
        g=label(f,'Before' if t<0 else 'After',1)
        if k in(24,24*4,int(24*7.1),24*9): Image.fromarray(g).save(f'f{k}.png')
        ff.stdin.write(g.tobytes())
    ff.stdin.close(); ff.wait()
