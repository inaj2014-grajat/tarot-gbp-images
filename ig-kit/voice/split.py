import numpy as np,parselmouth,json,subprocess
from scipy.io import wavfile
SR=44100
L=[('T','who',.22,1.72),('M','eat',.60,1.96),('T','eat',2.48,3.90),('M','bride',.55,1.80),('T','bride',2.0,4.95),('M','phone',.40,2.92),('T','phone',3.16,4.50)]
R={c:wavfile.read(c+'.wav')[1]/32768 for c in('who','eat','bride','phone')}
for c,a,b in(('bride',2.02,2.5),('bride',4.4,5.0),('eat',4.0,4.4),('eat',4.4,4.8)):
    y=R[c][int(a*SR):int(b*SR)]; p=parselmouth.Sound(y,SR).to_pitch(.01,110,550); q=p.selected_array['frequency']; print('extra',c,a,b,'voiced %.0f%%'%(100*(q>0).mean()),'pitch',int(np.median(q[q>0])) if (q>0).any() else 0,'dB %.0f'%(20*np.log10(np.sqrt((y**2).mean()))))
M={}
for w in 'TM':
    z=[np.zeros(int(.4*SR))];pos=.4;M[w]=[]
    for k,c,a,b in L:
        if k!=w: continue
        y=R[c][int(a*SR):int(b*SR)].copy();f=int(.02*SR);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f)
        M[w].append((c,a,b,round(pos,4)));z+=[y,np.zeros(int(.6*SR))];pos+=len(y)/SR+.6
    z=np.concatenate(z);z*=10**(-3/20)/abs(z).max();n={'T':'lines-tara','M':'lines-meera'}[w]
    wavfile.write(n+'.wav',SR,(z*32767).astype('int16'));print(n,round(len(z)/SR,2),M[w])
json.dump(M,open('map.json','w'))
