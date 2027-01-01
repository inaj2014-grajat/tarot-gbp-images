import numpy as np,subprocess,sys,os
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
KIT=os.environ['KIT']; SR=44100; D=[2.5,3.2,2.75,2.4,.75,2.5,2.9]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(23); x=np.zeros(N)
# each clip's own sound starts a little before its picture and runs on after it, so no cut is a hole in the sound
for f,raw,at,end,pre,post,g in (('a1.wav',.5,0,5.45,.01,.12,.13),('a2.wav',.5,C[2],C[3],.25,.35,.125),('a3.wav',.7,C[3],C[4],.3,.4,.11),('a4.wav',1.0,C[5],C[6],.5,.4,.13)):
    _,a=wavfile.read(f); a=a/32768; e=np.convolve(a**2,np.ones(2205)/2205,'same'); a=a*(g/np.sqrt(e[e>e.max()*.05].mean())); a=a[int((raw-pre)*SR):]
    n=min(len(a),int((end-at+pre+post)*SR)); a=a[:n]*np.interp(np.arange(n)/SR,[0,pre+.02,n/SR-post,n/SR],[0,1,1,0]); j=int((at-pre)*SR); j0=max(j,0); a=a[j0-j:]; x[j0:j0+len(a)]+=a[:N-j0]
def add(y,at,g): i=int(at*SR); n=min(len(y),N-i); x[i:i+n]+=y[:n]*g
hz=lambda m:440*2**((m-69)/12)
def pluck(f,d):
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for i in range(L): y[i]=buf[i%p]; buf[i%p]=.5*(buf[i%p]+buf[(i+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.18)
# tiptoe tune: cheeky while he lies, thins out as the secret gets closer, gone before the reveal
beat=60/108/2; pat=[45,None,52,None,57,None,56,55,45,None,52,None,58,57,None,None]; tune=np.zeros(N); q=.02; i=0
while q<C[3]+.4:
    m=pat[i%16]
    if m: y=pluck(hz(m+5),.45); j=int(q*SR); y=y[:N-j]; tune[j:j+len(y)]+=y
    q+=beat; i+=1
tune/=abs(tune).max(); x+=tune*np.interp(t,[0,.45,.7,2.4,2.55,3.1,3.3,5.5,5.8,7.3,7.5,8.2,C[3]+.4],[.13,.13,.07,.07,.12,.12,.06,.06,.13,.13,.05,.08,0])
def key(m,d): q=np.arange(int(d*SR))/SR; f=hz(m); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
for m,at,g in ((69,C[3]+.35,.035),(72,C[3]+.75,.03),(76,C[4]-.12,.045),(77,C[4]+.38,.045),(65,C[5]+1.15,.05),(69,C[5]+1.6,.045),(60,C[5]+1.6,.04)): add(key(m,1.9),at,g)
def breath(d,env,lo,hi):
    n=int(d*SR); y=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(0,1,n)); o=np.zeros(n)
    for fc,bw,g in ((720,260,1),(1500,420,.7),(2700,700,.45)): o+=g*sosfilt(butter(1,[fc-bw/2,fc+bw/2],'band',fs=SR,output='sos'),y)
    o/=np.sqrt((o**2).mean()); u=np.linspace(0,1,n); return o*np.interp(u,*env)
add(breath(.4,([0,.25,.8,1],[0,.55,1,0]),500,6500),C[4]+.12,.028)                      # she breathes in as the phone reaches her
add(breath(1.0,([0,.07,.22,.6,1],[0,1,.85,.3,0]),280,3800),C[5]+1.35,.05)             # her sigh as the smile fades
subprocess.run([sys.executable,'-I',KIT+'/music.py',f'{C[-1]:.2f}',f'{C[6]-.6:.2f}','m.wav','41'],check=True,capture_output=True)
_,m=wavfile.read('m.wav'); m=m.astype(float)/32768; m=m.mean(1) if m.ndim>1 else m; m=np.pad(m,(0,max(0,N-len(m))))[:N]
w=slice(int(C[6]*SR),N); m/=np.sqrt((m[w]**2).mean()); x+=m*np.interp(t,[0,C[6]-.9,C[6],C[6]+.4,C[6]+2.4,C[-1]],[0,0,.04,.075,.075,0])
room=np.convolve(rng.normal(0,1,N),np.ones(60)/60,'same'); room/=room.std(); x+=room*np.interp(t,[0,C[6],C[6]+.5],[.0045,.0045,.002])
n=int(.12*SR); q=np.arange(n)/SR; add(np.sin(2*np.pi*(520*q-900*q*q))*np.exp(-q/.03)*np.minimum(1,q/.003),C[6]+1.1,.16)
x/=max(1,abs(x).max()/.95); wavfile.write('mix.wav',SR,(np.stack([x,x],1)*32767).astype('int16'))
L=lambda f:float([l for l in subprocess.run(['ffmpeg','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.splitlines() if ' I:' in l][-1].split()[1]); I=L('mix.wav')
subprocess.run(['ffmpeg','-y','-v','error','-i','mix.wav','-af',f'volume={-14-I}dB,alimiter=limit=0.82:attack=2:release=60:level=false','sound.wav'],check=True); print('was',I,'now',L('sound.wav'))
