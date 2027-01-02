import numpy as np,json,sys,subprocess,os,warnings; warnings.filterwarnings('ignore')
import parselmouth
from scipy.io import wavfile
from scipy.signal import resample_poly
from fit import *
K='/home/claude/repo/ig-kit'; B='/home/claude/repo/instagram/'; R20=B+'2027-01-20-1am-cake-talking-reel'
TK={'kanika':'kanikaT1','riya':'riyaT1'}; MK={'meera':'meeraM1','riya':'riyaM1'}
act=lambda z:np.sqrt(np.mean(np.sort(z**2)[-len(z)//2:]))
def lines(f,L): y=rd(f+'.wav'); return {s:fit(y[int(max(0,a-.02)*SR):int((b+.02)*SR)],s) for s,(a,b) in zip(L,segs(y))}
def tone(y,n):                                           # room tone from the clip's own quietest half second
    w=int(.4*SR); k=min(range(0,len(y)-w,2205),key=lambda i:(y[i:i+w]**2).mean() if abs(y[i:i+w]).max()>0 else 9); q=y[k:k+w]; r=np.concatenate([q,q[::-1]]); return np.resize(r,n)
def clip(c,items):
    y=rd(D(c)); o=y.copy()
    for s,F in items:
        _,a,b,lim=P[s]; i,j=int(a*SR),int(b*SR); k=np.ones(j-i); r=int(.02*SR); k[:r]=np.linspace(0,1,r); k[-r:]=np.linspace(1,0,r); o[i:j]=o[i:j]*(1-k)+tone(y,j-i)*k
    for s,F in items:
        _,a,b,lim=P[s]; _,t0,z,_=F; z=z*act(y[int(a*SR):int(b*SR)])/act(z); f=int(.008*SR); z[:f]*=np.linspace(0,1,f); z[-f:]*=np.linspace(1,0,f); i=int(t0*SR); n=min(len(z),len(o)-i); o[i:i+n]+=z[:n]
    return o
E5=None
if __name__=='__main__':
    TL={k:lines(v,T) for k,v in TK.items()}; ML={k:lines(v,M) for k,v in MK.items()}
    for s in T[:2]: print(s,{k:TL[k][s][3] for k in TL})
    for n,t,m in(('V1','kanika','meera'),('V2','riya','meera'),('V3','kanika','riya')):
        o='c-'+n; os.makedirs(o,exist_ok=True); A={s:TL[t][s] for s in T}; A.update({s:ML[m][s] for s in M})
        for c,ss in(('smell',[M[0]]),('candle',[T[0],M[1]]),('boxes',[M[2]]),('job',[M[3],T[1]])): wavfile.write(f'{o}/a-{c}.wav',SR,(np.clip(clip(c,[(s,A[s]) for s in ss]),-1,1)*32767).astype('int16'))
        subprocess.run(['cp','../b20/out/mix.py',o]); l=subprocess.run(['python3','mix.py',K],cwd=o,capture_output=True,text=True).stdout.splitlines()[0]
        subprocess.run(f'ffmpeg -v error -y -i {R20}/reel.mp4 -i {o}/sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart {o}/reel.mp4'.split()); print(n,t,m,l)
    from resemblyzer import VoiceEncoder,normalize_volume
    E=VoiceEncoder('cpu',verbose=False); em=lambda z:E.embed_utterance(np.tile(normalize_volume(resample_poly(z,160,441).astype('float32'),-30),2))
    X={('T',k):[em(TL[k][s][2]) for s in T if TL[k][s]] for k in TL}; X.update({('M',k):[em(ML[k][s][2]) for s in M] for k in ML}); mm=lambda a,b:round(float(np.mean([p@q for p in a for q in b if p is not q])),2)
    print('same person across lines',{k:mm(v,v) for k,v in X.items()}); print('Tara v Meera',{(a[1],b[1]):mm(X[a],X[b]) for a in X if a[0]=='T' for b in X if b[0]=='M'})
    for k,L in list(TL.items())+list(ML.items()):
        r=[]
        for s,F in L.items():
            if F: q=parselmouth.Sound(F[2],SR).to_pitch(.01,110,550).selected_array['frequency']; q=q[q>0]; r.append((int(np.median(q)),round(float((12*np.log2(q/np.median(q))).std()),1)))
        print(k,'pitch, movement',r)
