# Lift the kitchen pitch without changing timing, so lips stay in sync (Praat overlap-add)
import parselmouth,numpy as np; from parselmouth.praat import call
s=parselmouth.Sound('a-kitchen.wav'); m=call(s,'To Manipulation',.01,120,500); pt=call(m,'Extract pitch tier'); n=call(pt,'Get number of points')
P=[(call(pt,'Get time from index',i),call(pt,'Get value at index',i)) for i in range(1,n+1)]
q=[(t,f) for t,f in P if .1<t<1.75]; o=[(t,f) for t,f in P if 2.45<t<3.0]
mq=np.median([f for _,f in q]); mo=np.median([f for _,f in o]); new=call('Create PitchTier','x',0,s.duration)
for t,f in P:
    if .1<t<1.75: g=mq*2**(np.clip(12*np.log2(f/mq)*1.55+(3.5*max(0,(t-1.2)/.4) if t<1.65 else 3.5),-7,9)/12)
    elif 2.45<t<3.0: u=(t-2.5)/.42; g=mo*2**((3.2-6.2*np.clip(u,0,1)+.35*np.sin(2*np.pi*6*t))/12)
    else: g=f
    call(new,'Add point',t,float(g))
call([new,m],'Replace pitch tier'); call(m,'Get resynthesis (overlap-add)').save('a-kitchen-lift.wav','WAV')
def r(w,a,b):
    p=parselmouth.Sound(w).to_pitch(.01,110,600);t=p.xs();f=p.selected_array['frequency'];f=f[(t>=a)&(t<=b)&(f>0)];z=12*np.log2(f/np.median(f));return round(np.percentile(z,90)-np.percentile(z,10),1)
for w in ('a-kitchen.wav','a-kitchen-lift.wav'): print(w,'question',r(w,.1,1.65),'no',r(w,2.48,2.95))
