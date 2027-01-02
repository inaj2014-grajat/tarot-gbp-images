import numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
K=sys.argv[1]; SR=44100; D=[2.4,4.0,4.3,4.3,2.9]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(18); x=np.zeros(N)
def rd(f): subprocess.run(f'ffmpeg -y -v error -i {f}.mp4 -vn -ac 1 -ar 44100 a-{f}.wav'.split(),check=True); return wavfile.read(f'a-{f}.wav')[1]/32768
i=lambda s:int(s*SR)
def squeeze(y,a,b,sp):                                 # shorten a silent gap a..b by sp, matching prep.py
    r=i(.02); g=y[i(a):i(a)+i((b-a)/sp)].copy(); k=np.linspace(0,1,r); g[:r]*=k; g[-r:]*=k[::-1]; return np.concatenate([y[:i(a)],g,y[i(b):]])
def fade(y,a=.02,b=.05): n=len(y); return y*np.interp(np.arange(n)/SR,[0,a,n/SR-b,n/SR],[0,1,1,0])
who,eat,bride,phone=map(rd,('who','eat','bride','phone'))
for y,at,lvl in ((fade(who[i(.1):i(2.75)],.02,.3),.06,.13),(fade(eat[i(.5):i(4.36)],.05,.08),C[1]+.05,.13),(fade(bride[i(.5):i(4.95)],.05,.15),C[2]+.05,.13),(fade(phone[i(.37):i(4.9)],.05,.3),C[3]+.05,.125)):
    e=np.convolve(y**2,np.ones(2205)/2205,'same'); y=y*(lvl/np.sqrt(e[e>e.max()*.05].mean())); j=i(at); y=y[:N-j]; x[j:j+len(y)]+=y
def add(y,at,g): j=int(at*SR); n=min(len(y),N-j); x[j:j+n]+=y[:n]*g
hz=lambda m:440*2**((m-69)/12)
def key(m,d): q=np.arange(int(d*SR))/SR; f=hz(m); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
def pluck(f,d,b=.5):
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for q in range(L): y[q]=buf[q%p]; buf[q%p]=b*(buf[q%p]+buf[(q+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.18)
def buzz(d): q=np.arange(int(d*SR))/SR; w=sum(np.sin(2*np.pi*172*h*q+h)/h**.6 for h in range(1,9)); return w/abs(w).max()*np.minimum(1,np.minimum(q,d-q)/.012)
def thump(g,at,f=72): q=np.arange(int(.16*SR))/SR; add((np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*430*q)*np.exp(-q/.012))*np.exp(-q/.05)*np.minimum(1,q/.004),at,g)
def paper(d,at,g): n=int(d*SR); q=np.arange(n)/SR; z=sosfilt(butter(2,[1800,7000],'band',fs=SR,output='sos'),rng.normal(0,1,n)); add(z*np.sin(np.pi*q/d)**2*(.5+.5*np.sign(np.sin(2*np.pi*23*q))),at,g)
def ping(at,g,f=1900):                                                     # steel lid
    q=np.arange(int(.5*SR))/SR; add(sum(np.sin(2*np.pi*f*r*q)*np.exp(-q*(9+5*k))/(k+1) for k,r in enumerate((1,1.48,2.21,2.9)))*np.minimum(1,q/.002),at,g)
paper(.3,.02,.03); paper(.35,1.6,.022)                                       # the flower strings move as she parts them
ping(C[1]-.05,.03,2100); ping(C[1]+2.0,.035,1750); ping(C[1]+3.75,.02,2300)  # plates and spoons at the buffet
for at in (.05,.5,1.25,1.5,1.85): thump(.02,C[2]+at,160)                     # thumb on the phone
beat=60/108/2; pat=[62,None,66,69,None,71,69,None,66,None,64,62,None,57,None,59]; tune=np.zeros(N); q=.02; n=0
while q<C[3]-.75:                                                            # playful plucks under the hiding; they stop when Meera finds it
    k=pat[n%16]
    if k: y=pluck(hz(k),.5); j=int(q*SR); y=y[:N-j]; tune[j:j+len(y)]+=y
    q+=beat; n+=1
V=[(.2,1.55)]+[(C[1]+a,C[1]+b) for a,b in((.2,1.5),(2.05,3.4))]+[(C[2]+a,C[2]+b) for a,b in((.1,1.2),(2.2,3.55))]
duck=np.full(N,.105)
for a,b in V: duck=np.minimum(duck,np.interp(t,[a-.12,a,b,b+.15],[.105,.05,.05,.105]))
duck*=np.interp(t,[0,C[3]-.75,C[3]-.3,C[3]],[1,1,.3,0]); tune/=abs(tune).max(); x+=tune*duck
def breath(at,d,g,lo=700,hi=3800): n=int(d*SR); q=np.arange(n)/SR; add(sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(0,1,n))*np.sin(np.pi*q/d)**2,at,g)
for k,at in ((57,.0),(64,.03),(65,1.1),(60,2.45),(69,2.6),(62,3.85),(65,3.9)): add(key(k,2.3),C[3]+at,.04)   # soft piano, left open
breath(C[3]+2.72,.24,.03,1200,5000)                                          # her little breath before the confession
subprocess.run([sys.executable,'-I',K+'/music.py',f'{C[-1]:.2f}',f'{C[4]-.6:.2f}','m.wav','71'],check=True,capture_output=True)
m=wavfile.read('m.wav')[1].astype(float)/32768; m=m.mean(1) if m.ndim>1 else m; m=np.pad(m,(0,max(0,N-len(m))))[:N]; w=slice(i(C[4]),i(C[4]+3)); m/=np.sqrt((m[w]**2).mean()); x+=m*np.interp(t,[0,C[4]-.9,C[4],C[4]+.4,C[4]+2.7,C[-1]],[0,0,.035,.075,.075,0])
rm=np.convolve(rng.normal(0,1,N),np.ones(60)/60,'same'); x+=rm/rm.std()*np.interp(t,[0,C[4],C[4]+.5],[.004,.004,.0015])
n=int(.12*SR); q=np.arange(n)/SR; add(np.sin(2*np.pi*(520*q-900*q*q))*np.exp(-q/.03)*np.minimum(1,q/.003),C[4]+1.1,.16)
x/=max(1,abs(x).max()/.95); wavfile.write('mix.wav',SR,(np.stack([x,x],1)*32767).astype('int16'))
I=lambda f:float([l for l in subprocess.run(f'ffmpeg -i {f} -af ebur128=peak=true -f null -'.split(),capture_output=True,text=True).stderr.splitlines() if 'I:' in l][-1].split()[1])
g=-14-I('mix.wav')
for _ in range(4):
    subprocess.run(['ffmpeg','-y','-v','error','-i','mix.wav','-af',f'volume={g}dB,alimiter=limit=0.82:attack=2:release=60:level=false','sound.wav'],check=True); e=-14-I('sound.wav'); g+=e
    if abs(e)<.15: break
print('final LUFS',I('sound.wav'),'gain',round(g,1))
y=wavfile.read('sound.wav')[1][:,0]/32768
for nme,c in zip(('1-2','2-3','3-4','4-end'),C[1:5]): print(nme,[round(20*np.log10(np.sqrt((y[i(c+o):i(c+o+.05)]**2).mean())+1e-6)) for o in np.arange(-.4,.45,.05)])
