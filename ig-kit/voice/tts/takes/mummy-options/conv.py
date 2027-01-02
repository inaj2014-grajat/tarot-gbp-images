import sys; sys.path.insert(0,'..')
from fit import rd,segs,words,SR
import numpy as np, json, subprocess
from scipy.io import wavfile
def show(k):
    y=rd(k+'.wav'); S=segs(y); return y,S
for k in('T1','T2'): print(k,[(round(a,2),round(b,2)) for a,b in show(k)[1]])
# every take cut into its spoken pieces by hand from the measured pauses
cut={'A1':[(.15,1.44),(2.35,4.02),(5.09,8.88),(10.04,11.22)],'B1':[(.06,1.6),None,(4.75,9.15),(10.49,11.66)],'B2':[(.15,1.71),(2.3,4.1),(5.03,8.58),(9.48,10.59)],'C2':[(.22,1.91),(2.67,4.31),(5.48,9.11),(9.93,11.02)]}
json.dump(cut,open('cut.json','w'))
T,TS=show('T1')
def piece(y,a,b):
    z=y[int(max(0,a-.04)*SR):int((b+.08)*SR)].copy(); n=int(.02*SR); z[:n]*=np.linspace(0,1,n); z[-n:]*=np.linspace(1,0,n); return z
def tight(z,gap=.35):   # long pauses inside a line come down to natural ones
    h=441; e=20*np.log10(np.sqrt((z[:len(z)//h*h].reshape(-1,h)**2).mean(1))+1e-5); on=e>e.max()-38; out=[];run=0
    for i,o in enumerate(on):
        run=0 if o else run+1
        if run<=gap*100: out.append(z[i*h:(i+1)*h])
    return np.concatenate(out)
rms=lambda z:np.sqrt((z[np.abs(z)>.02]**2).mean())
if len(TS)==3:
  t=[piece(T,*s) for s in TS]
  for name,k in(('A','A1'),('B','B2'),('C','C2')):
    y=rd(k+'.wav'); m=[tight(piece(y,*s)) for s in cut[k]]; g=np.zeros(int(.3*SR)); G=rms(np.concatenate(t))/rms(np.concatenate(m)); m=[x*G for x in m]
    z=np.concatenate([t[0],g,m[0],g,t[1],g,m[1],g,t[2],g,m[2],g,m[3]]); z=z/np.abs(z).max()*.9
    wavfile.write(f'mummy-{name}.wav',SR,(z*32767).astype('int16')); print(name,round(len(z)/SR,1),'s')
