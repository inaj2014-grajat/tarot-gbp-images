import numpy as np, subprocess
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sr=48000;n=11*sr;t=np.arange(n)/sr;g=np.random.default_rng(3)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
fade=np.clip((t-2.75)/.6,0,1); fade=fade**2*(3-2*fade)
L=[]
for ch in range(2):
    room=bp(g.normal(0,1,n),80,500)*.012
    r=bp(g.normal(0,1,n),500,7000)*.05*(1+.12*np.sin(2*np.pi*.23*t+ch))
    imp=np.zeros(n); k=g.integers(0,n,900); imp[k]=g.uniform(.1,1,900)**3
    ker=np.exp(-np.arange(1500)/220)*np.sin(2*np.pi*1900*np.arange(1500)/sr)
    tick=np.convolve(imp,ker)[:n]*.16
    u=np.clip((t-5.7)/2.9,0,1); car=bp(g.normal(0,1,n),250,2600)*np.sin(np.pi*u)**2*.13*((1-u) if ch==0 else u*.3+.7)
    L.append(room+fade*(r+tick)+car)
x=np.stack(L,1)
for at,f,a in((3.3,293.66,.10),(4.6,349.23,.08),(5.9,440,.08),(7.9,392,.08),(9.1,349.23,.09),(9.12,220,.08)):
    i=int(at*sr);m=n-i;q=np.arange(m)/sr
    v=sum(w*np.sin(2*np.pi*f*h*q)*np.exp(-q*(1.1+.7*h)) for h,w in((1,1),(2,.5),(3,.22),(4,.1)))*np.minimum(q/.012,1)
    x[i:]+=(v*a)[:,None]
x*=np.clip((11-t)/.5,0,1)[:,None]
wavfile.write('a.wav',sr,(x/np.abs(x).max()*.5).astype(np.float32))
