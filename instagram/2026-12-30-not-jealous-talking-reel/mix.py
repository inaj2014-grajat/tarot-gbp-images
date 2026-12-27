import numpy as np,subprocess,sys
from scipy.io import wavfile
kit,out=sys.argv[1:3]; SR=44100; D=[1.95,4.05,3.2,3.3,4.4]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(7)
v=np.zeros(N)
for f,k in (('a-close.wav',0),('a-cafe.wav',1),(kit,3)):
    _,a=wavfile.read(f); a=a/32768; e=np.convolve(a**2,np.ones(2205)/2205,'same'); a=a*(.13/np.sqrt(e[e>e.max()*.05].mean()))
    i=int(C[k]*SR); n=min(len(a),N-i,int(D[k]*SR)); v[i:i+n]+=a[:n]*np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/400)
def pluck(f,d,b=.5):   # Karplus-Strong pizzicato
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for i in range(L): y[i]=buf[i%p]; buf[i%p]=b*(buf[i%p]+buf[(i+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.16)
hz=lambda m:440*2**((m-69)/12); tune=np.zeros(N)
def put(m,at,g=1,d=.4):
    y=pluck(hz(m),d); i=int(at*SR); n=min(len(y),N-i); tune[i:i+n]+=y[:n]*g
stop=C[1]+1.35; beat=60/124/2; pat=[(45,1),(None,0),(57,.7),(60,.6),(52,1),(None,0),(57,.7),(56,.6)]; i=0; x=0.02
while x<stop-.12:   # bouncy cafe tune, dead stop on the comic pause
    m,g=pat[i%8]
    if m: put(m,x,g)
    i+=1; x+=beat
for m,dt in ((57,0),(52,.17),(45,.34)): put(m,C[1]+3.32+dt,.9)   # little sting under her laugh
tune/=abs(tune).max()
subprocess.run([sys.executable,'-I','../../ig-kit/music.py',f'{C[-1]:.2f}',f'{C[4]:.2f}','m.wav','29'],check=True,capture_output=True)
_,m=wavfile.read('m.wav'); m=m.astype(float)/32768; m=m.mean(1) if m.ndim>1 else m; m=np.pad(m,(0,max(0,N-len(m))))[:N]
w=slice(int(C[4]*SR),int((C[4]+3)*SR)); m/=np.sqrt((m[w]**2).mean())
g=np.interp(t,[0,C[3]+2.95,C[3]+3.3,C[4]+.3,C[4]+3.5,C[-1]],[0,0,.03,.075,.075,0])
room=np.convolve(rng.normal(0,1,N),np.ones(60)/60,'same'); room/=room.std()
x=v+tune*.17+m*g+room*np.interp(t,[0,C[2]-.02,C[2],C[3],C[3]+.02],[.005,.005,.004,.004,.002])
from scipy.signal import lfilter,butter,sosfilt
from scipy.linalg import solve_toeplitz
def add(y,at,g):
    i=int((C[2]+at)*SR); x[i:i+len(y)]+=y*g
def bell(f,d): q=np.arange(int(d*SR))/SR; return sum(k*np.sin(2*np.pi*f*h*q)*np.exp(-q*r) for h,k,r in ((1,1,7),(2.01,.45,11),(3.02,.2,17)))*np.minimum(1,q/.002)
add(bell(1318.5,.5),.08,.085); add(bell(1760,.6),.19,.085)            # message chime
for s0 in (.12,.38):                                                    # buzz with upper harmonics, so a phone speaker can play it
    q_=np.arange(int(.2*SR))/SR; z=np.tanh(4*np.sin(2*np.pi*172*q_))*(1+.3*np.sin(2*np.pi*31*q_)); z=sosfilt(butter(2,[250,3200],'band',fs=SR,output='sos'),z)
    add(z*np.minimum(1,np.minimum(q_,q_[::-1])/.012),s0,.12)
# Tara's sigh: noise shaped by the voice-tract filter of her own real breath at the end of the kitchen clip
subprocess.run('ffmpeg -y -v error -ss 5.72 -i kitchen.mp4 -ac 1 -ar 16000 br.wav'.split(),check=True)
_,br=wavfile.read('br.wav'); br=br/32768; br=br-br.mean(); br=lfilter([1,-.6],1,br)*np.hanning(len(br)); ac=np.correlate(br,br,'full')[len(br)-1:][:19]; ac[0]*=1.001
lp=np.r_[1,-solve_toeplitz(ac[:18],ac[1:19])]
def breath(d,env,lo,hi):
    n=int(d*16000); y=lfilter([1],lp,rng.normal(0,1,n)); y=lfilter([1],[1,-.6],y); y=sosfilt(butter(2,[lo,hi],'band',fs=16000,output='sos'),y); y/=np.sqrt((y**2).mean()); u=np.linspace(0,1,n)
    y*=np.interp(u,*env)*(1+.12*np.interp(np.arange(n),np.arange(0,n,400),rng.normal(0,1,len(range(0,n,400)))))
    return np.interp(np.arange(int(d*SR))/SR,np.arange(n)/16000,y)
add(breath(.5,([0,.25,.8,1],[0,.55,1,0]),500,6500),1.03,.032)
add(breath(1.2,([0,.07,.22,.6,1],[0,1,.85,.3,0]),280,3800),1.6,.055)
def key(m_,d):
    q=np.arange(int(d*SR))/SR; f=hz(m_); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
for n_,at in ((69,.62),(72,.95),(64,2.35),(57,2.35)): add(key(n_,min(2.4,D[2]+.35-at)),at,.05)   # a few soft piano notes, leaving space for the breath
n=int(.12*SR); q=np.arange(n)/SR; i=int((C[4]+2.1)*SR); x[i:i+n]+=np.sin(2*np.pi*(520*q-900*q*q))*np.exp(-q/.03)*np.minimum(1,q/.003)*.16
x/=max(1,abs(x).max()/.95); wavfile.write('mix.wav',SR,(np.stack([x,x],1)*32767).astype('int16'))
# fixed gain + peak limiter only: automatic loudness riding was squashing the performance
r=subprocess.run('ffmpeg -i mix.wav -af ebur128 -f null -'.split(),capture_output=True,text=True).stderr; I=float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
subprocess.run(['ffmpeg','-y','-v','error','-i','mix.wav','-af',f'volume={-14-I}dB,alimiter=limit=0.82:attack=2:release=60:level=false',out],check=True); print(out,'was',I)
