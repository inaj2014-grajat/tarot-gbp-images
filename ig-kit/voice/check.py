import numpy as np,json,sys,parselmouth,warnings; warnings.filterwarnings('ignore')
from scipy.io import wavfile
from scipy.signal import resample_poly
from resemblyzer import VoiceEncoder,normalize_volume
SR=44100; rd=lambda f:wavfile.read(f)[1]/32768; M=json.load(open('map.json')); E=VoiceEncoder('cpu',verbose=False); em={}
def env(y): h=441; n=len(y)//h; return 20*np.log10(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1))+1e-5)
def onoff(y): e=env(y); t=np.where(e>e.max()-25)[0]; return t[0]/100,t[-1]/100
for who,src,outs in(('T','lines-tara',['vc-tara']),('M','lines-meera',[o for o in('vc-meera-clone','vc-meera-saved') if __import__('os').path.exists(o+'.wav')])):
    a=rd(src+'.wav')
    for o in [src]+outs:
        b=rd(o+'.wav'); print(o,round(len(b)/SR,2))
        for c,s,e,p in M[who]:
            x=a[int(p*SR):int((p+e-s)*SR)]; lo=max(0,int((p-.1)*SR)); y=b[int(p*SR):int((p+e-s)*SR)]
            ex,ey=env(x),env(y); ex=ex-ex.mean(); ey=ey-ey.mean(); n=min(len(ex),len(ey)); lag=max(range(-15,16),key=lambda k:np.corrcoef(ex[15:n-15],ey[15+k:n-15+k])[0,1])
            q=parselmouth.Sound(y,SR).to_pitch(.01,110,550).selected_array['frequency']; q=q[q>0]; st=12*np.log2(q/np.median(q))
            z=resample_poly(y,160,441).astype('float32'); em[(who,o,c)]=E.embed_utterance(np.tile(normalize_volume(z,-30),3))
            print('  ',c,'lag %d ms'%(lag*10),'start/end src',onoff(x),'out',onoff(y),'pitch %d sd %.1f'%(np.median(q),st.std()))
def s(A,B): v=[float(em[i]@em[j]) for i in A for j in B if i!=j]; return round(np.mean(v),2),round(min(v),2)
g=lambda o:[k for k in em if k[1]==o]
for o in dict.fromkeys(k[1] for k in em): print(o,'same voice across lines',s(g(o),g(o)))
for m in('lines-meera','vc-meera-clone','vc-meera-saved'):
    if g(m): print(m,'v Tara',s(g(m),g('lines-tara' if m=='lines-meera' else 'vc-tara')))
