import numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
K=sys.argv[1]; SR=44100; D=[3.0,3.2,2.4,5.2,3.1]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(23); x=np.zeros(N)
CL=dict(offer='clip1-offer',ask='clip2-ask',trip='clip3-trip',sure='clip4-job')
def rd(f): subprocess.run(f'ffmpeg -y -v error -i {CL[f]}.mp4 -vn -ac 1 -ar 44100 a-{f}.wav'.split(),check=True); return wavfile.read(f'a-{f}.wav')[1]/32768
a=rd('ask'); i=lambda s:int(s*SR); room=a[i(2.35):i(2.35)+i(.7/1.35)]; r=i(.02); k=np.linspace(0,1,r); room[:r]*=k; room[-r:]*=k[::-1]
CAT=wavfile.read('clip4-voice.wav')[1]/32768  # Meera's line lifted by lift.py
ask=np.concatenate([a[:i(2.25)],room,a[i(2.95):]])
for y,raw,at,pre,post,end,lvl in ((rd('offer'),.15,0,.01,.5,C[1],.07),(ask,.6,C[1],.2,.08,C[2],.13),(rd('trip'),.7,C[2],.1,.4,C[3],.13),(CAT,.4,C[3],.2,.5,C[4],.13)):
    e=np.convolve(y**2,np.ones(2205)/2205,'same'); y=y*(lvl/np.sqrt(e[e>e.max()*.05].mean())); y=y[i(raw-pre):]; n=min(len(y),i(end-at+pre+post)); y=y[:n]*np.interp(np.arange(n)/SR,[0,pre+.02,n/SR-post,n/SR],[0,1,1,0]); j=i(at-pre); j0=max(j,0); y=y[j0-j:]; y=y[:N-j0]; x[j0:j0+len(y)]+=y
def add(y,at,g): j=int(at*SR); n=min(len(y),N-j); x[j:j+n]+=y[:n]*g
hz=lambda m:440*2**((m-69)/12)
def key(m,d): q=np.arange(int(d*SR))/SR; f=hz(m); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
def pluck(f,d,b=.5):
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for q in range(L): y[q]=buf[q%p]; buf[q%p]=b*(buf[q%p]+buf[(q+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.18)
def buzz(d): q=np.arange(int(d*SR))/SR; w=sum(np.sin(2*np.pi*172*h*q+h)/h**.6 for h in range(1,9)); return w/abs(w).max()*np.minimum(1,np.minimum(q,d-q)/.012)
add(buzz(.26),.04,.07); add(buzz(.26),.42,.07)
for m,at in ((62,.7),(65,1.15),(69,1.6),(74,2.35)): add(key(m,1.8),at,.05)          # wonder, unresolved
# cheeky tune while the secret comes out; it ducks under each line and trails off, never stops dead
beat=60/112/2; pat=[50,None,57,62,None,60,57,54,50,None,57,63,None,62,57,None]; tune=np.zeros(N); q=C[1]-.15; n=0
while q<C[3]+.1:
    m=pat[n%16]
    if m: y=pluck(hz(m),.45); j=int(q*SR); y=y[:N-j]; tune[j:j+len(y)]+=y
    q+=beat; n+=1
tune/=abs(tune).max(); x+=tune*np.interp(t,[C[1]-.2,C[1]+.1,C[1]+.3,C[1]+1.6,C[1]+1.8,C[1]+2.2,C[2]+.35,C[2]+.45,C[2]+1.75,C[2]+2.0,C[3],C[3]+.35],[0,.12,.05,.05,.12,.09,.09,.045,.045,.1,.06,0])
def clink(d=.5): q=np.arange(int(d*SR))/SR; return sum(g*np.sin(2*np.pi*f*q)*np.exp(-q*k) for f,g,k in ((2140,1,14),(3390,.6,18),(5210,.35,26),(1270,.4,12)))*np.minimum(1,q/.001)
add(clink(),C[1]+.12,.035); add(clink(),C[1]+.24,.02); add(clink(),C[1]+1.9,.022)
for m,at in ((57,.0),(64,1.35),(62,2.75),(65,4.35)): add(key(m,2.0),C[3]+at,.034)
subprocess.run([sys.executable,'-I',K+'/music.py',f'{C[-1]:.2f}',f'{C[4]-.6:.2f}','m.wav','41'],check=True,capture_output=True)
m=wavfile.read('m.wav')[1].astype(float)/32768; m=m.mean(1) if m.ndim>1 else m; m=np.pad(m,(0,max(0,N-len(m))))[:N]; w=slice(i(C[4]),i(C[4]+3)); m/=np.sqrt((m[w]**2).mean()); x+=m*np.interp(t,[0,C[4]-.9,C[4],C[4]+.4,C[4]+2.7,C[-1]],[0,0,.035,.075,.075,0])
rm=np.convolve(rng.normal(0,1,N),np.ones(60)/60,'same'); x+=rm/rm.std()*np.interp(t,[0,C[4],C[4]+.5],[.004,.004,.0015])
n=int(.12*SR); q=np.arange(n)/SR; add(np.sin(2*np.pi*(520*q-900*q*q))*np.exp(-q/.03)*np.minimum(1,q/.003),C[4]+1.15,.16)
x/=max(1,abs(x).max()/.95); wavfile.write('mix.wav',SR,(np.stack([x,x],1)*32767).astype('int16'))
I=lambda f:float([l for l in subprocess.run(f'ffmpeg -i {f} -af ebur128=peak=true -f null -'.split(),capture_output=True,text=True).stderr.splitlines() if 'I:' in l][-1].split()[1])
g=-14-I('mix.wav')
for _ in range(4):
    subprocess.run(['ffmpeg','-y','-v','error','-i','mix.wav','-af',f'volume={g}dB,alimiter=limit=0.82:attack=2:release=60:level=false','sound.wav'],check=True); e=-14-I('sound.wav'); g+=e
    if abs(e)<.15: break
print('final LUFS',I('sound.wav'),'gain',round(g,1))
y=wavfile.read('sound.wav')[1][:,0]/32768
for nme,c in zip(('1-2','2-3','3-4','4-end'),C[1:5]): print(nme,[round(20*np.log10(np.sqrt((y[i(c+o):i(c+o+.05)]**2).mean())+1e-6)) for o in np.arange(-.4,.45,.05)])
