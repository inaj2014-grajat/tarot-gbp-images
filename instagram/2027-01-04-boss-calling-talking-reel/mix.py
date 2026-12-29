import numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import lfilter,butter,sosfilt
SR=44100; D=[3.2,2.8,2.8,4.15,4.05]; C=np.cumsum([0]+D); N=int(C[-1]*SR); t=np.arange(N)/SR; rng=np.random.default_rng(11)
v=np.zeros(N)
for f,k in (('a-close.wav',0),('a-vanish.wav',1),('a-sofa.wav',3)):
    _,a=wavfile.read(f); a=a/32768; e=np.convolve(a**2,np.ones(2205)/2205,'same'); a=a*(.13/np.sqrt(e[e>e.max()*.05].mean()))
    i=int(C[k]*SR); n=min(len(a),N-i,int(D[k]*SR)); v[i:i+n]+=a[:n]*np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/400)
x=v.copy()
def add(y,at,g):
    i=int(at*SR); n=min(len(y),N-i); x[i:i+n]+=y[:n]*g
hz=lambda m:440*2**((m-69)/12)
def pluck(f,d,b=.5):
    p=int(SR/f); L=int(d*SR); y=np.zeros(L); buf=np.convolve(rng.uniform(-1,1,p),np.ones(3)/3,'same')
    for i in range(L): y[i]=buf[i%p]; buf[i%p]=b*(buf[i%p]+buf[(i+1)%p])*.992
    return y*np.exp(-np.arange(L)/SR/.16)
# sneaky tiptoe tune under the hook, dead stop on the vanish cut
beat=60/138/2; pat=[45,None,52,57,None,56,57,None,45,None,52,60,None,59,57,None]; tune=np.zeros(N); q=.02; i=0
while q<C[1]-.12:
    m=pat[i%16]
    if m: y=pluck(hz(m),.4); j=int(q*SR); tune[j:j+len(y)]+=y[:N-j]
    q+=beat; i+=1
tune[int((C[1]-.01)*SR):]=0
for m,dt in ((57,0),(52,.13)): y=pluck(hz(m),.4); j=int((C[1]+2.5+dt)*SR); n=min(len(y),int(C[2]*SR)-j); tune[j:j+n]+=y[:n]*.9*np.minimum(1,(n-np.arange(n))/600)
tune/=abs(tune).max(); x+=tune*.15
def buzz(at,g=.12):
    for s0 in (0,.26):
        q_=np.arange(int(.2*SR))/SR; z=np.tanh(4*np.sin(2*np.pi*172*q_))*(1+.3*np.sin(2*np.pi*31*q_)); z=sosfilt(butter(2,[250,3200],'band',fs=SR,output='sos'),z)
        add(z*np.minimum(1,np.minimum(q_,q_[::-1])/.012),at+s0,g)
def bell(f,d): q=np.arange(int(d*SR))/SR; return sum(k*np.sin(2*np.pi*f*h*q)*np.exp(-q*r) for h,k,r in ((1,1,7),(2.01,.45,11),(3.02,.2,17)))*np.minimum(1,q/.002)
def ring(at,d,g):   # the colleague's phone ringing
    n=int(d*SR); u=np.arange(n)/SR; w=np.where((u*16)%1<.5,1175,1480); y=np.sin(2*np.pi*np.cumsum(w)/SR); y=y+.35*np.sin(4*np.pi*np.cumsum(w)/SR); add(y*np.minimum(1,np.minimum(u,u[::-1])/.012),at,g)
ring(.0,.27,.07); ring(1.5,.42,.05); ring(2.25,.42,.05)
n=int(D[1]*SR); u=np.arange(n)/SR; ln=sosfilt(butter(2,[400,3000],'band',fs=SR,output='sos'),rng.normal(0,1,n)); ln/=ln.std(); add(ln*np.minimum(1,np.minimum(u,u[::-1])/.02),C[1],.006)   # open phone line
u=np.arange(int(.05*SR))/SR; add(np.sin(2*np.pi*1900*u)*np.exp(-u*90),C[1]+.02,.12)   # call picked up
add(bell(1318.5,.5),C[2]+.06,.085); add(bell(1760,.6),C[2]+.17,.085); buzz(C[2]+.1)
# chair: a small squeak that slows down as the chair stops turning
d=.8; n=int(d*SR); u=np.arange(n)/SR; f=np.interp(u,[0,.35,.8],[620,480,330]); rate=np.interp(u,[0,.8],[34,11]); st=(np.cumsum(rate)/SR)%1
sq=np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*2.03)/SR)+.25*np.sin(2*np.pi*np.cumsum(f*3.1)/SR); sq*=np.exp(-st*5)*np.interp(u,[0,.05,.3,.8],[0,1,.7,0]); add(sq,C[1]+.03,.05)
def breath(d,env,lo,hi):
    n=int(d*SR); y=rng.normal(0,1,n); y=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),y); o=np.zeros(n)
    for fc,bw,g in ((720,260,1),(1500,420,.7),(2700,700,.45)): o+=g*sosfilt(butter(1,[fc-bw/2,fc+bw/2],'band',fs=SR,output='sos'),y)
    o/=np.sqrt((o**2).mean()); u=np.linspace(0,1,n); return o*np.interp(u,*env)*(1+.12*np.interp(np.arange(n),np.arange(0,n,1100),rng.normal(0,1,len(range(0,n,1100)))))
add(breath(.45,([0,.25,.8,1],[0,.55,1,0]),500,6500),C[2]+.98,.03); add(breath(1.1,([0,.07,.22,.6,1],[0,1,.85,.3,0]),280,3800),C[2]+1.5,.055)   # one breath in, one long sigh
add(breath(.4,([0,.3,.8,1],[0,.6,1,0]),500,6500),C[3]+2.88,.022)   # her breath before "I don't know"
add(breath(.35,([0,.1,.4,1],[0,1,.6,0]),280,3800),C[3]+3.86-.02,.03)
def key(m,d):
    q=np.arange(int(d*SR))/SR; f=hz(m); return sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.6+.8*h))/h**1.5 for h in range(1,7))*np.minimum(1,q/.006)
for m,at in ((69,.62),(72,.95),(64,2.2),(57,2.2)): add(key(m,2.0),C[2]+at,.05)
subprocess.run([sys.executable,'-I','../../ig-kit/music.py',f'{C[-1]:.2f}',f'{C[4]:.2f}','m.wav','31'],check=True,capture_output=True)
_,m=wavfile.read('m.wav'); m=m.astype(float)/32768; m=m.mean(1) if m.ndim>1 else m; m=np.pad(m,(0,max(0,N-len(m))))[:N]
w=slice(int(C[4]*SR),int((C[4]+3)*SR)); m/=np.sqrt((m[w]**2).mean()); x+=m*np.interp(t,[0,C[4]-.35,C[4],C[4]+.3,C[4]+3.4,C[-1]],[0,0,.03,.075,.075,0])
room=np.convolve(rng.normal(0,1,N),np.ones(60)/60,'same'); room/=room.std(); x+=room*np.interp(t,[0,C[2]-.02,C[2],C[4],C[4]+.02],[.005,.005,.004,.004,.002])
n=int(.12*SR); q=np.arange(n)/SR; add(np.sin(2*np.pi*(520*q-900*q*q))*np.exp(-q/.03)*np.minimum(1,q/.003),C[4]+2.1,.16)
x/=max(1,abs(x).max()/.95); wavfile.write('mix.wav',SR,(np.stack([x,x],1)*32767).astype('int16'))
r=subprocess.run('ffmpeg -i mix.wav -af ebur128 -f null -'.split(),capture_output=True,text=True).stderr; I=float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
subprocess.run(['ffmpeg','-y','-v','error','-i','mix.wav','-af',f'volume={-14-I}dB,alimiter=limit=0.82:attack=2:release=60:level=false','sound.wav'],check=True); print('was',I)
_,y=wavfile.read('sound.wav'); y=y.mean(1)/32768; hp=sosfilt(butter(4,400,'high',fs=SR,output='sos'),y); L=lambda a:round(20*np.log10(np.sqrt((a**2).mean())+1e-9),1)
for k in range(5): s=slice(int(C[k]*SR),int(C[k+1]*SR)); print('shot',k+1,'full',L(y[s]),'above400',L(hp[s]))
print('sigh above400',L(hp[int((C[2]+1.55)*SR):int((C[2]+2.1)*SR)]),'buzz',L(hp[int((C[2]+.1)*SR):int((C[2]+.5)*SR)]))
