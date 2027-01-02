"""Fit a freshly spoken line to the lips: each word is stretched (Praat PSOLA, pitch kept) to land where the clip's mouth says it."""
import json,sys,numpy as np,parselmouth
from parselmouth.praat import call
from pocketsphinx import Decoder
from scipy.io import wavfile
from scipy.signal import resample_poly
SR=44100; rd=lambda f:wavfile.read(f)[1]/32768
def words(y,s):
    d=Decoder(samprate=16000,lm=None,bestpath=False); d.set_align_text(s); d.start_utt(); d.process_raw((np.clip(np.pad(resample_poly(y,160,441),1600),-1,1)*32767).astype('int16').tobytes(),full_utt=True); d.end_utt(); g=d.seg()
    return [(w.start_frame/100-.1,(w.end_frame+1)/100-.1) for w in g if w.word[0]!='<'] if g else []
def segs(y):
    h=441; e=20*np.log10(np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1))+1e-5); on=e>e.max()-38; S=[];s=None;q=0
    for i,o in enumerate(list(on)+[False]*60):
        if o: s=i if s is None else s; q=0
        elif s is not None:
            q+=1
            if q>45: S.append((s/100,(i-q+1)/100)); s=None;q=0
    return [g for g in S if g[1]-g[0]>.25]
T=["it's a candle","i think i have two","who invited my ex","then why is he eating","she can't stand him","i never deleted him"]
M=["why do i smell cake","with flour on your nose","forty boxes of what","but you have a job","maybe he came for you","did the bride call him","you did you invited your whole phone"]
# clip, search window in the clip, room until (latest the line may run)
P={T[0]:('candle',.35,1.6,1.95),T[1]:('job',2.3,3.7,3.85),T[2]:('who',.2,1.75,2.2),T[3]:('eat',2.4,3.95,4.2),T[4]:('bride',2.62,4.2,4.4),T[5]:('phone',3.1,4.55,4.75),
   M[0]:('smell',1.0,2.6,2.9),M[1]:('candle',2.15,3.9,4.15),M[2]:('boxes',1.05,2.95,3.2),M[3]:('job',.3,1.6,2.1),M[4]:('eat',.55,2.0,2.35),M[5]:('bride',.5,1.85,2.0),M[6]:('phone',.35,2.95,3.1)}
SLOW={T[0]:.82,T[1]:.80}
D=lambda c:('../b20/' if c in('candle','job','smell','boxes') else '../')+c+'.wav'
def fit(y,s):
    c,a,b,lim=P[s]; x=rd(D(c))[int(a*SR):int(b*SR)]; tw=[(a+p,a+q) for p,q in words(x,s)]; sw=words(y,s)
    if not sw or not tw: return None
    n=len(y)/SR; on=[max(0,w[0]) for w in sw]; off=[w[1] for w in sw]; on[0]=0; off[-1]=n; to=[w[0] for w in tw]; end=tw[-1][1]; cur=to[0]; R=[]
    for i in range(len(on)):
        d=off[i]-on[i]; gap=(on[i+1]-off[i]) if i+1<len(on) else 0; nxt=to[i+1] if i+1<len(on) else end
        r=np.clip((nxt-cur-min(gap,.06))/d,SLOW.get(s,.70),1.25); R.append((on[i],off[i],r)); cur+=d*r; g2=max(0,min(nxt-cur,.5)) if i+1<len(on) else 0
        if gap>.02: gr=np.clip(max(g2,.02)/gap,.05,1.6); R.append((off[i],on[i+1],gr)); cur+=gap*gr
    snd=parselmouth.Sound(y,SR); m=call(snd,'To Manipulation',.01,110,550); t=call('Create DurationTier','d',0,n)
    for p,q,r in R:
        if q-p>.004: call(t,'Add point',p+.001,float(r)); call(t,'Add point',q-.001,float(r))
    call([m,t],'Replace duration tier'); z=call(m,'Get resynthesis (overlap-add)').values[0]; over=to[0]+len(z)/SR-lim
    return c,to[0],z,dict(natural=round(n,2),lips=round(end-to[0],2),fitted=round(len(z)/SR,2),over=round(over,2),speed=[round(float(1/r),2) for p,q,r in R if (p in on)],late=round(cur-end,2))
if __name__=='__main__':
    for f in('riyaT1','riyaT2','kanikaT1','kanikaT2','meeraM1','meeraM2','riyaM1','riyaM2'):
        y=rd(f+'.wav'); L=T if f[-2]=='T' else M; print(f)
        for s,(a,b) in zip(L,segs(y)):
            o=fit(y[int(max(0,a-.02)*SR):int((b+.02)*SR)],s); print('  ',s,'|',o[3] if o else 'NO ALIGN')
