import numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
K=sys.argv[1]; SR=44100; D=[3.2,2.8,3.4,4.95,2.9]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(23); x=np.zeros(N)
def rd(f): subprocess.run(f'ffmpeg -y -v error -i {f}.mp4 -vn -ac 1 -ar 44100 a-{f}.wav'.split(),check=True); return wavfile.read(f'a-{f}.wav')[1]/32768
i=lambda s:int(s*SR)
def squeeze(y,a,b,sp):                                 # shorten a silent gap a..b by sp, matching prep.py
    r=i(.02); g=y[i(a):i(a)+i((b-a)/sp)].copy(); k=np.linspace(0,1,r); g[:r]*=k; g[-r:]*=k[::-1]; return np.concatenate([y[:i(a)],g,y[i(b):]])
def fade(y,a=.02,b=.05): n=len(y); return y*np.interp(np.arange(n)/SR,[0,a,n/SR-b,n/SR],[0,1,1,0])
nice=rd('nice'); fear=squeeze(rd('fear'),1.2,2.45,1.4); tw=rd('twist')
for y,at,lvl in ((fade(rd('ask')[i(.5):i(3.5)]),0,.12),(fade(nice[i(.15):i(1.38)]),C[1],.13),(fade(nice[i(2.58):i(3.9)]),C[1]+1.25+5/24,.13),(fade(fear[i(.15):i(3.62)]),C[2],.13),(fade(tw[i(.3):i(3.75)],.05,.2),C[3]+1.27+.25,.12)):
    e=np.convolve(y**2,np.ones(2205)/2205,'same'); y=y*(lvl/np.sqrt(e[e>e.max()*.05].mean())); j=i(at); y=y[:N-j]; x[j:j+len(y)]+=y
def add(y,at,g): j=int(at*SR); n=min(len(y),N-j); x[j:j+n]+=y[:n]*g
hz=lambda m:440*2**((m-69)/12)
def key(m,d): q=np.arange(int(d*SR))/SR; f=hz(m); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
def pluck(f,d,b=.5):
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for q in range(L): y[q]=buf[q%p]; buf[q%p]=b*(buf[q%p]+buf[(q+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.18)
def buzz(d): q=np.arange(int(d*SR))/SR; w=sum(np.sin(2*np.pi*172*h*q+h)/h**.6 for h in range(1,9)); return w/abs(w).max()*np.minimum(1,np.minimum(q,d-q)/.012)
add(buzz(.24),.03,.09); add(buzz(.24),.34,.09)          # his text lands
for m,at in ((50,.02),(57,.75),(58,2.3)): add(key(m,1.9),at,.055)            # low, uneasy
beat=60/104/2; pat=[50,None,53,None,57,None,56,None,50,None,53,58,None,57,None,None]; tune=np.zeros(N); q=C[1]-.1; n=0
while q<C[2]+.6:                                                             # nosy, tiptoe tune while they play detective
    m=pat[n%16]
    if m: y=pluck(hz(m),.45); j=int(q*SR); y=y[:N-j]; tune[j:j+len(y)]+=y
    q+=beat; n+=1
tune/=abs(tune).max(); x+=tune*np.interp(t,[C[1]-.15,C[1]+.1,C[1]+1.0,C[1]+1.2,C[1]+1.45,C[1]+2.3,C[1]+2.6,C[2]+.2,C[2]+.9],[0,.05,.05,.12,.05,.05,.12,.05,0])
for at,g in ((1.1,.05),(1.32,.035),(1.75,.06),(1.97,.04),(2.95,.055),(3.17,.04)): q=np.arange(int(.16*SR))/SR; add((np.sin(2*np.pi*72*q)+.5*np.sin(2*np.pi*430*q)*np.exp(-q/.012))*np.exp(-q/.05)*np.minimum(1,q/.004),C[2]+at,g*1.6)   # heartbeat while she waits
add(key(70,1.6),C[2]+1.15,.028); add(key(69,1.6),C[2]+1.6,.028)
add(buzz(.24),C[3]+.02,.085); add(buzz(.24),C[3]+.33,.085)                   # his answer
for m,at in ((62,.45),(66,.62),(69,.79),(74,.96)): add(key(m,1.5),C[3]+at,.04)   # it sounds like good news
for m,at in ((65,2.95),(62,3.45),(57,4.4)): add(key(m,2.0),C[3]+at,.036)     # but it doesn't land
br=np.convolve(rng.normal(0,1,int(.55*SR)),np.ones(9)/9,'same'); q=np.arange(len(br))/SR; add(br*np.sin(np.pi*q/.55)**2,C[3]+3.1,.028)   # her breath out
subprocess.run([sys.executable,'-I',K+'/music.py',f'{C[-1]:.2f}',f'{C[4]-.6:.2f}','m.wav','57'],check=True,capture_output=True)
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
