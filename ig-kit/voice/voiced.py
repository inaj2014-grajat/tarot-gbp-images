"""Put each character's converted lines back into the clip audio at their original times. Usage: voiced.py OUTDIR tara.wav meera.wav"""
import numpy as np,json,sys
from scipy.io import wavfile
SR=44100; O,T,Mw=sys.argv[1:4]; rd=lambda f:wavfile.read(f)[1]/32768; M=json.load(open('map.json')); LAG=.025; C={c:rd(c+'.wav') for c in('who','eat','bride','phone')}; S={c:y.copy() for c,y in C.items()}
for w,f in(('T',T),('M',Mw)):
    v=rd(f)
    for c,a,b,p in M[w]:
        i,n=int(a*SR),int((b-a)*SR); n=min(n,len(S[c])-i); j=int((p+LAG)*SR); y=v[j:j+n]; x=C[c][i:i+n]; act=lambda z:np.sqrt(np.mean(np.sort(z**2)[-len(z)//2:])); y=y*act(x)/act(y)
        r=int(.02*SR); k=np.ones(n); k[:r]=np.linspace(0,1,r); k[-r:]=np.linspace(1,0,r); S[c][i:i+n]=S[c][i:i+n]*(1-k)+y*k
for c,y in S.items(): wavfile.write(f'{O}/a-{c}.wav',SR,(np.clip(y,-1,1)*32767).astype('int16'))
