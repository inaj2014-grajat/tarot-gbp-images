import numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=44100; D=[2.45,3.7,2.75,4.9,3.2]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(17); x=np.zeros(N)
# each clip's own sound starts a little before its picture and runs on after it, so no cut is a hole in the sound
for f,raw,at,pre,post in (('a-hook.wav',.8,0,.01,.6),('a-reveal.wav',.3,C[1],.25,.15),('a-kitchen.wav',.2,C[3],.2,.35)):
    _,a=wavfile.read(f); a=a/32768; e=np.convolve(a**2,np.ones(2205)/2205,'same'); a=a*(.13/np.sqrt(e[e>e.max()*.05].mean()))
    i0=int((raw-pre)*SR); a=a[i0:]; end={0:C[1]}.get(at,C[2] if f=='a-reveal.wav' else C[4])
    n=min(len(a),int((end-at+pre+post)*SR)); a=a[:n]*np.interp(np.arange(n)/SR,[0,pre+.02,n/SR-post,n/SR],[0,1,1,0]); j=int((at-pre)*SR); j0=max(j,0); a=a[j0-j:]; x[j0:j0+len(a)]+=a[:N-j0]
def add(y,at,g): i=int(at*SR); n=min(len(y),N-i); x[i:i+n]+=y[:n]*g
hz=lambda m:440*2**((m-69)/12)
def pluck(f,d,b=.5):
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for i in range(L): y[i]=buf[i%p]; buf[i%p]=b*(buf[i%p]+buf[(i+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.18)
# cheeky chai-stall tune under the hook, then it ducks and trails off under his answer
beat=60/116/2; pat=[50,None,57,62,None,60,57,54,50,None,57,63,None,62,57,None]; tune=np.zeros(N); q=.02; i=0
while q<C[1]+1.3:
    m=pat[i%16]
    if m: y=pluck(hz(m),.45); j=int(q*SR); tune[j:j+len(y)]+=y[:N-j]
    q+=beat; i+=1
tune/=abs(tune).max(); x+=tune*.14*np.interp(t,[0,C[1]-.1,C[1]+.35,C[1]+1.5],[1,1,.3,0])
def ring(at,d,g): n=int(d*SR); u=np.arange(n)/SR; w=np.where((u*14)%1<.5,988,1319); y=np.sin(2*np.pi*np.cumsum(w)/SR); y=y+.3*np.sin(4*np.pi*np.cumsum(w)/SR); add(y*np.minimum(1,np.minimum(u,u[::-1])/.012),at,g)
ring(0,.14,.05); ring(C[1]-.3,.55,.045)      # his phone rings, and still rings when we see who is calling
def bell(f,d): q=np.arange(int(d*SR))/SR; return sum(k*np.sin(2*np.pi*f*h*q)*np.exp(-q*r) for h,k,r in ((1,1,7),(2.01,.45,11),(3.02,.2,17)))*np.minimum(1,q/.002)
add(bell(1318.5,.5),C[2]+.3,.085); add(bell(1760,.6),C[2]+.41,.085)
def drip(at,g=.1):   # a water drop into a steel bucket
    u=np.arange(int(.35*SR))/SR; f=900+1500*(1-np.exp(-u*45)); add((np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*32)+.35*np.sin(2*np.pi*3150*u)*np.exp(-u*16))*np.minimum(1,u/.002),at,g)
drip(C[2]+.72); drip(C[2]+2.12)
def breath(d,env,lo,hi):
    n=int(d*SR); y=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(0,1,n)); o=np.zeros(n)
    for fc,bw,g in ((720,260,1),(1500,420,.7),(2700,700,.45)): o+=g*sosfilt(butter(1,[fc-bw/2,fc+bw/2],'band',fs=SR,output='sos'),y)
    o/=np.sqrt((o**2).mean()); u=np.linspace(0,1,n); return o*np.interp(u,*env)
add(breath(.45,([0,.25,.8,1],[0,.55,1,0]),500,6500),C[2]+.93,.03); add(breath(1.1,([0,.07,.22,.6,1],[0,1,.85,.3,0]),280,3800),C[2]+1.45,.055)
def key(m,d): q=np.arange(int(d*SR))/SR; f=hz(m); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
for m,at in ((62,-.1),(66,.8),(69,1.15),(62,2.35),(55,2.35)): add(key(m,1.8),C[2]+at,.05)
subprocess.run([sys.executable,'-I','../../ig-kit/music.py',f'{C[-1]:.2f}',f'{C[4]-.6:.2f}','m.wav','37'],check=True,capture_output=True)
_,m=wavfile.read('m.wav'); m=m.astype(float)/32768; m=m.mean(1) if m.ndim>1 else m; m=np.pad(m,(0,max(0,N-len(m))))[:N]
w=slice(int(C[4]*SR),int((C[4]+3)*SR)); m/=np.sqrt((m[w]**2).mean()); x+=m*np.interp(t,[0,C[4]-.9,C[4],C[4]+.4,C[4]+2.6,C[-1]],[0,0,.04,.075,.075,0])
room=np.convolve(rng.normal(0,1,N),np.ones(60)/60,'same'); room/=room.std(); x+=room*np.interp(t,[0,C[2]-.3,C[2]+.3,C[4],C[4]+.5],[.005,.005,.004,.004,.002])
n=int(.12*SR); q=np.arange(n)/SR; add(np.sin(2*np.pi*(520*q-900*q*q))*np.exp(-q/.03)*np.minimum(1,q/.003),C[4]+1.4,.16)
x/=max(1,abs(x).max()/.95); wavfile.write('mix.wav',SR,(np.stack([x,x],1)*32767).astype('int16'))
r=subprocess.run('ffmpeg -i mix.wav -af ebur128 -f null -'.split(),capture_output=True,text=True).stderr; I=float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
subprocess.run(['ffmpeg','-y','-v','error','-i','mix.wav','-af',f'volume={-14-I}dB,alimiter=limit=0.82:attack=2:release=60:level=false','sound.wav'],check=True); print('was',I)
