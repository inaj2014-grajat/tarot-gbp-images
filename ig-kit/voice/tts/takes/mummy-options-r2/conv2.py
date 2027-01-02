import sys; sys.path[:0]=['..','/home/claude/asr']
import numpy as np,hear as h; from fit import rd,SR; from scipy.io import wavfile
def P(k,a,b):
    z=rd(k+'.wav')[int(max(0,a-.05)*SR):int((b+.1)*SR)].copy(); n=int(.02*SR); z[:n]*=np.linspace(0,1,n); z[-n:]*=np.linspace(1,0,n); return z
def tight(z,gap=.35):
    q=441; e=20*np.log10(np.sqrt((z[:len(z)//q*q].reshape(-1,q)**2).mean(1))+1e-5); on=e>e.max()-38; out=[];r=0
    for i,o in enumerate(on):
        r=0 if o else r+1
        if r<=gap*100: out.append(z[i*q:(i+1)*q])
    return np.concatenate(out)
rms=lambda z:np.sqrt((z[np.abs(z)>.02]**2).mean())
T=[P('T4',.08,2.18),P('T3',4.04,5.43),P('T3',6.68,8.5)]; LT=['Mummy, what are you hiding?','Another engineer for me?','Then who is it for?']
M={'B':[P('B1',.06,1.66),P('B1',2.07,3.61),tight(P('B1',4.75,9.15)),P('B1',10.49,11.66)],'C':[P('C1',.06,1.59),P('C1',2.01,3.68),tight(P('C1',4.87,9.4)),P('C1',10.72,11.81)]}
for z,t in zip(T,LT): print('Tara |',t,'| heard:',h.hear(z,SR),flush=True)
g=np.zeros(int(.3*SR))
for k,m in M.items():
    G=rms(np.concatenate(T))/rms(np.concatenate(m)); m=[x*G for x in m]
    for z,t in zip(m,['Nothing, beta.','It is not for you.','Me. Goa. I waited thirty years.','What are you waiting for?']): print(k,'|',t,'| heard:',h.hear(z,SR),flush=True)
    z=np.concatenate([T[0],g,m[0],g,T[1],g,m[1],g,T[2],g,m[2],g,m[3]]); z=z/np.abs(z).max()*.9; wavfile.write(f'mummy-{k}.wav',SR,(z*32767).astype('int16')); print(k,'whole %.1f s |'%(len(z)/SR),h.hear(z,SR),flush=True)
